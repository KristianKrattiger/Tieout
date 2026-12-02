"""Connectivity & environment smoke check for Gemini + Claude M2/M3 providers.

Usage:
    python scripts/check_llm_env.py --dry-run   # offline check (imports, .env keys, models)
    python scripts/check_llm_env.py             # live minimal JSON ping {"ok": true}
"""

from __future__ import annotations

import argparse
import sys
from typing import Any

from tieout.propose import (
    ClaudeProvider,
    GeminiProvider,
    LLMProviderError,
    load_provider_config,
)

_PING_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {"ok": {"type": "boolean"}},
    "required": ["ok"],
    "additionalProperties": False,
}
_PING_PROMPT = 'Return strictly this JSON object and nothing else: {"ok": true}'


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify Tieout Gemini + Claude environment configuration and API connectivity."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Verify SDK imports, .env key presence, and model config without network calls.",
    )
    args = parser.parse_args(argv)

    cfg = load_provider_config()
    print("=== Tieout LLM Environment Check ===")
    print("  google-genai import : OK")
    print("  anthropic import    : OK")
    print(f"  GEMINI_API_KEY      : {'present' if cfg.gemini_key_present else 'missing'}")
    print(f"  ANTHROPIC_API_KEY   : {'present' if cfg.anthropic_key_present else 'missing'}")
    print(f"  TIEOUT_GEMINI_MODEL : {cfg.gemini_model}")
    print(f"  TIEOUT_CLAUDE_MODEL : {cfg.claude_model}")

    if args.dry_run:
        print("\nDry-run complete (no network calls made).")
        return 0

    all_ok = True
    print("\n=== Live Minimal JSON Ping ===")

    if not cfg.gemini_key_present:
        print("  [gemini] SKIPPED — GEMINI_API_KEY is missing in .env")
        all_ok = False
    else:
        try:
            gem = GeminiProvider(model=cfg.gemini_model, timeout_s=20.0, max_retries=2)
            resp = gem.generate(
                user_prompt=_PING_PROMPT,
                json_mode=True,
                json_schema=_PING_SCHEMA,
                max_tokens=256,
            )
            valid = isinstance(resp.parsed_json, dict) and resp.parsed_json.get("ok") is True
            status = "OK" if valid else f"UNEXPECTED_JSON ({resp.raw_text!r})"
            print(
                f"  [gemini] {status} | model={resp.model} | latency={resp.latency_ms}ms | "
                f"in_tok={resp.input_tokens} | out_tok={resp.output_tokens}"
            )
            if not valid:
                all_ok = False
        except LLMProviderError as exc:
            print(f"  [gemini] ERROR — {exc}")
            all_ok = False

    if not cfg.anthropic_key_present:
        print("  [claude] SKIPPED — ANTHROPIC_API_KEY is missing in .env")
        all_ok = False
    else:
        try:
            cl = ClaudeProvider(model=cfg.claude_model, timeout_s=20.0, max_retries=2)
            resp = cl.generate(
                user_prompt=_PING_PROMPT,
                json_mode=True,
                json_schema=_PING_SCHEMA,
                max_tokens=64,
            )
            valid = isinstance(resp.parsed_json, dict) and resp.parsed_json.get("ok") is True
            status = "OK" if valid else f"UNEXPECTED_JSON ({resp.raw_text!r})"
            print(
                f"  [claude] {status} | model={resp.model} | latency={resp.latency_ms}ms | "
                f"in_tok={resp.input_tokens} | out_tok={resp.output_tokens}"
            )
            if not valid:
                all_ok = False
        except LLMProviderError as exc:
            print(f"  [claude] ERROR — {exc}")
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
