"""Minimal, clean LLM provider abstraction for Gemini + Claude M2/M3 runs.

Strictly decoupled from ``tieout.verify`` (zero-LLM kernel). Supports:
- ``GeminiProvider`` via ``google-genai`` (``temperature=0``, JSON / JSON-schema mode).
- ``ClaudeProvider`` via ``anthropic`` (``temperature=0``, strict JSON / JSON-schema mode).
- Uniform ``LLMResponse`` dataclass with token counts and latency telemetry.
- Bounded exponential backoff (max 3 retries) on HTTP 429 and transient 5xx/529 errors.
"""

from __future__ import annotations

import json
import os
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal, Protocol

import anthropic
import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types

ProviderName = Literal["gemini", "claude"]
GeminiThinkingLevel = Literal["MINIMAL", "LOW", "MEDIUM", "HIGH"]

DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"
DEFAULT_CLAUDE_MODEL = "claude-haiku-4-5"

_RETRYABLE_STATUS_CODES: frozenset[int] = frozenset({429, 500, 502, 503, 504, 529})
_JSON_FENCE_RE = re.compile(r"^\s*```(?:json)?\s*([\s\S]*?)\s*```\s*$", re.IGNORECASE)


class LLMProviderError(RuntimeError):
    """Raised when an LLM provider call fails after retries or lacks credentials."""


@dataclass(frozen=True)
class LLMResponse:
    """Normalized telemetry and payload returned by any ``LLMProvider``."""

    provider: ProviderName
    model: str
    raw_text: str
    parsed_json: Any | None
    input_tokens: int
    output_tokens: int
    latency_ms: int


@dataclass(frozen=True)
class ProviderEnvStatus:
    """Sanitized environment readiness check (never stores or exposes raw keys)."""

    gemini_key_present: bool
    anthropic_key_present: bool
    gemini_model: str
    claude_model: str


class LLMProvider(Protocol):
    """Minimal synchronous completion protocol for Tieout proposer adapters."""

    provider: ProviderName
    model: str

    def generate(
        self,
        *,
        user_prompt: str,
        system_prompt: str | None = None,
        json_mode: bool = True,
        json_schema: dict[str, Any] | None = None,
        max_tokens: int = 4096,
    ) -> LLMResponse: ...


def load_provider_config() -> ProviderEnvStatus:
    """Load ``.env`` and inspect provider key presence + configured models (no secrets exposed)."""
    load_dotenv(override=False)
    gemini_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    anthropic_key = (os.getenv("ANTHROPIC_API_KEY") or "").strip()
    gemini_model = (os.getenv("TIEOUT_GEMINI_MODEL") or DEFAULT_GEMINI_MODEL).strip()
    claude_model = (os.getenv("TIEOUT_CLAUDE_MODEL") or DEFAULT_CLAUDE_MODEL).strip()
    return ProviderEnvStatus(
        gemini_key_present=bool(gemini_key),
        anthropic_key_present=bool(anthropic_key),
        gemini_model=gemini_model or DEFAULT_GEMINI_MODEL,
        claude_model=claude_model or DEFAULT_CLAUDE_MODEL,
    )


def extract_json_payload(raw_text: str) -> Any | None:
    """Parse JSON from ``raw_text``, stripping optional Markdown ````json`` fences."""
    cleaned = raw_text.strip()
    if not cleaned:
        return None
    m_fence = _JSON_FENCE_RE.match(cleaned)
    if m_fence:
        cleaned = m_fence.group(1).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback: locate outermost JSON object or array if minor wrapper prose leaked.
        first_obj = cleaned.find("{")
        last_obj = cleaned.rfind("}")
        if first_obj != -1 and last_obj > first_obj:
            try:
                return json.loads(cleaned[first_obj : last_obj + 1])
            except json.JSONDecodeError:
                pass
        first_arr = cleaned.find("[")
        last_arr = cleaned.rfind("]")
        if first_arr != -1 and last_arr > first_arr:
            try:
                return json.loads(cleaned[first_arr : last_arr + 1])
            except json.JSONDecodeError:
                pass
        return None


def _is_retryable_exception(exc: Exception) -> bool:
    if isinstance(exc, (httpx.TimeoutException, httpx.TransportError, ConnectionError, TimeoutError)):
        return True
    if isinstance(exc, anthropic.APIConnectionError | anthropic.APITimeoutError):
        return True
    if isinstance(exc, anthropic.APIStatusError):
        return exc.status_code in _RETRYABLE_STATUS_CODES
    if isinstance(exc, genai_errors.APIError):
        code = getattr(exc, "code", None)
        return isinstance(code, int) and code in _RETRYABLE_STATUS_CODES
    return False


def _call_with_backoff[T](
    fn: Callable[[], T],
    *,
    max_retries: int = 3,
    base_delay_s: float = 1.0,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> T:
    """Execute ``fn`` with exponential backoff on HTTP 429 and transient 5xx errors."""
    attempt = 0
    while True:
        try:
            return fn()
        except Exception as exc:
            if attempt >= max_retries or not _is_retryable_exception(exc):
                raise
            delay = base_delay_s * (2**attempt)
            sleep_fn(delay)
            attempt += 1


class GeminiProvider:
    """Google Gemini provider using the official ``google-genai`` SDK (``thinking_level``)."""

    provider: ProviderName = "gemini"

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        thinking_level: GeminiThinkingLevel = "LOW",
        timeout_s: float = 90.0,
        max_retries: int = 3,
        base_delay_s: float = 1.0,
        client: genai.Client | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        load_dotenv(override=False)
        self.model = (model or os.getenv("TIEOUT_GEMINI_MODEL") or DEFAULT_GEMINI_MODEL).strip()
        self.thinking_level = thinking_level
        self.max_retries = max_retries
        self.base_delay_s = base_delay_s
        self._sleep_fn = sleep_fn

        if client is not None:
            self._client = client
        else:
            resolved_key = (api_key or os.getenv("GEMINI_API_KEY") or "").strip()
            if not resolved_key:
                raise LLMProviderError("GEMINI_API_KEY is missing; set it in .env or pass api_key.")
            self._client = genai.Client(
                api_key=resolved_key,
                http_options=genai_types.HttpOptions(timeout=int(timeout_s * 1000)),
            )

    def generate(
        self,
        *,
        user_prompt: str,
        system_prompt: str | None = None,
        json_mode: bool = True,
        json_schema: dict[str, Any] | None = None,
        max_tokens: int = 4096,
    ) -> LLMResponse:
        config_kwargs: dict[str, Any] = {
            "max_output_tokens": max_tokens,
            "thinking_config": genai_types.ThinkingConfig(
                thinking_level=getattr(genai_types.ThinkingLevel, self.thinking_level)
            ),
        }
        if system_prompt:
            config_kwargs["system_instruction"] = system_prompt
        if json_mode or json_schema is not None:
            config_kwargs["response_mime_type"] = "application/json"
        if json_schema is not None:
            config_kwargs["response_json_schema"] = json_schema

        config = genai_types.GenerateContentConfig(**config_kwargs)

        t0 = time.perf_counter()
        try:
            response = _call_with_backoff(
                lambda: self._client.models.generate_content(
                    model=self.model,
                    contents=user_prompt,
                    config=config,
                ),
                max_retries=self.max_retries,
                base_delay_s=self.base_delay_s,
                sleep_fn=self._sleep_fn,
            )
        except Exception as exc:
            raise LLMProviderError(f"Gemini request failed ({self.model}): {exc}") from exc
        latency_ms = int((time.perf_counter() - t0) * 1000)

        raw_text = (getattr(response, "text", None) or "").strip()
        usage = getattr(response, "usage_metadata", None)
        input_tokens = int(getattr(usage, "prompt_token_count", 0) or 0)
        output_tokens = int(getattr(usage, "candidates_token_count", 0) or 0)
        parsed = extract_json_payload(raw_text) if (json_mode or json_schema is not None) else None

        return LLMResponse(
            provider=self.provider,
            model=self.model,
            raw_text=raw_text,
            parsed_json=parsed,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms,
        )


class ClaudeProvider:
    """Anthropic Claude provider using the official ``anthropic`` SDK (``temperature=0``)."""

    provider: ProviderName = "claude"

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        timeout_s: float = 90.0,
        max_retries: int = 3,
        base_delay_s: float = 1.0,
        client: anthropic.Anthropic | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        load_dotenv(override=False)
        self.model = (model or os.getenv("TIEOUT_CLAUDE_MODEL") or DEFAULT_CLAUDE_MODEL).strip()
        self.max_retries = max_retries
        self.base_delay_s = base_delay_s
        self._sleep_fn = sleep_fn

        if client is not None:
            self._client = client
        else:
            resolved_key = (api_key or os.getenv("ANTHROPIC_API_KEY") or "").strip()
            if not resolved_key:
                raise LLMProviderError(
                    "ANTHROPIC_API_KEY is missing; set it in .env or pass api_key."
                )
            # Disable internal SDK retries so our bounded backoff policy controls retries uniformly.
            self._client = anthropic.Anthropic(
                api_key=resolved_key, max_retries=0, timeout=timeout_s
            )

    def generate(
        self,
        *,
        user_prompt: str,
        system_prompt: str | None = None,
        json_mode: bool = True,
        json_schema: dict[str, Any] | None = None,
        max_tokens: int = 4096,
    ) -> LLMResponse:
        effective_system = system_prompt or ""
        if json_mode and json_schema is None:
            json_guard = (
                "Return strictly valid JSON only, with no prose preamble, no trailing commentary, "
                "and no markdown code fences."
            )
            effective_system = f"{effective_system}\n\n{json_guard}".strip()

        kwargs: dict[str, Any] = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": 0.0,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        if effective_system:
            kwargs["system"] = effective_system
        if json_schema is not None:
            kwargs["output_config"] = {
                "format": {"type": "json_schema", "schema": json_schema}
            }

        t0 = time.perf_counter()
        try:
            response = _call_with_backoff(
                lambda: self._client.messages.create(**kwargs),
                max_retries=self.max_retries,
                base_delay_s=self.base_delay_s,
                sleep_fn=self._sleep_fn,
            )
        except Exception as exc:
            raise LLMProviderError(f"Claude request failed ({self.model}): {exc}") from exc
        latency_ms = int((time.perf_counter() - t0) * 1000)

        text_chunks = [
            block.text
            for block in getattr(response, "content", [])
            if getattr(block, "type", None) == "text" and getattr(block, "text", None)
        ]
        raw_text = "\n".join(text_chunks).strip()
        usage = getattr(response, "usage", None)
        input_tokens = int(getattr(usage, "input_tokens", 0) or 0)
        output_tokens = int(getattr(usage, "output_tokens", 0) or 0)
        parsed = extract_json_payload(raw_text) if (json_mode or json_schema is not None) else None

        return LLMResponse(
            provider=self.provider,
            model=self.model,
            raw_text=raw_text,
            parsed_json=parsed,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms,
        )
