"""Offline unit tests for tieout.propose.providers (zero live network calls)."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import anthropic
import httpx
import pytest
from google.genai import errors as genai_errors
from google.genai import types as genai_types

from tieout.propose.providers import (
    ClaudeProvider,
    GeminiProvider,
    LLMProviderError,
    extract_json_payload,
)


def test_extract_json_payload_handles_raw_and_fenced_json() -> None:
    assert extract_json_payload('{"ok": true}') == {"ok": True}
    assert extract_json_payload('```json\n{"ok": true, "n": 2}\n```') == {"ok": True, "n": 2}
    assert extract_json_payload('Here is the JSON:\n{"ok": true}\nThanks.') == {"ok": True}
    assert extract_json_payload("not json at all") is None


def test_gemini_provider_parses_json_and_retries_429() -> None:
    attempts = {"n": 0}
    sleeps: list[float] = []

    class _FakeModels:
        def generate_content(self, **kwargs: Any) -> Any:
            attempts["n"] += 1
            assert kwargs["config"].temperature is None
            assert kwargs["config"].thinking_config.thinking_level == genai_types.ThinkingLevel.LOW
            assert kwargs["config"].response_mime_type == "application/json"
            if attempts["n"] < 3:
                raise genai_errors.APIError(
                    429,
                    {"error": {"message": "rate limited", "status": "RESOURCE_EXHAUSTED"}},
                )
            return SimpleNamespace(
                text='{"ok": true}',
                usage_metadata=SimpleNamespace(prompt_token_count=12, candidates_token_count=5),
            )

    fake_client = SimpleNamespace(models=_FakeModels())
    provider = GeminiProvider(
        model="gemini-3.8-flash",
        client=fake_client,  # type: ignore[arg-type]
        max_retries=3,
        base_delay_s=0.5,
        sleep_fn=sleeps.append,
    )
    resp = provider.generate(user_prompt="ping", json_mode=True)
    assert resp.provider == "gemini"
    assert resp.model == "gemini-3.8-flash"
    assert resp.parsed_json == {"ok": True}
    assert resp.input_tokens == 12
    assert resp.output_tokens == 5
    assert attempts["n"] == 3
    assert sleeps == [0.5, 1.0]


def test_claude_provider_parses_json_and_retries_503_but_not_400() -> None:
    attempts = {"n": 0}
    sleeps: list[float] = []

    def _status_err(status: int) -> anthropic.APIStatusError:
        req = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
        res = httpx.Response(status, request=req)
        return anthropic.APIStatusError(f"HTTP {status}", response=res, body=None)

    class _FakeMessages:
        def create(self, **kwargs: Any) -> Any:
            attempts["n"] += 1
            assert kwargs["temperature"] == 0.0
            if attempts["n"] == 1:
                raise _status_err(503)
            return SimpleNamespace(
                content=[SimpleNamespace(type="text", text='```json\n{"ok": true}\n```')],
                usage=SimpleNamespace(input_tokens=15, output_tokens=6),
            )

    fake_client = SimpleNamespace(messages=_FakeMessages())
    provider = ClaudeProvider(
        model="claude-haiku-4-5",
        client=fake_client,  # type: ignore[arg-type]
        max_retries=3,
        base_delay_s=0.25,
        sleep_fn=sleeps.append,
    )
    resp = provider.generate(user_prompt="ping", json_mode=True)
    assert resp.provider == "claude"
    assert resp.model == "claude-haiku-4-5"
    assert resp.parsed_json == {"ok": True}
    assert resp.input_tokens == 15
    assert resp.output_tokens == 6
    assert sleeps == [0.25]

    # Non-retryable 400 fails immediately with zero retries.
    bad_sleeps: list[float] = []

    class _BadMessages:
        def create(self, **kwargs: Any) -> Any:
            raise _status_err(400)

    bad_provider = ClaudeProvider(
        model="claude-haiku-4-5",
        client=SimpleNamespace(messages=_BadMessages()),  # type: ignore[arg-type]
        max_retries=3,
        sleep_fn=bad_sleeps.append,
    )
    with pytest.raises(LLMProviderError):
        bad_provider.generate(user_prompt="ping")
    assert bad_sleeps == []
