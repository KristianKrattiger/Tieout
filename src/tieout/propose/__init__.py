"""Layer 2 Probabilistic Zone: Thin LLM provider clients (Gemini + Claude).

Strictly isolated under ``tieout.propose`` so ``tieout.verify`` remains 100%
pure, deterministic, and zero-LLM.
"""

from tieout.propose.providers import (
    DEFAULT_CLAUDE_MODEL,
    DEFAULT_GEMINI_MODEL,
    ClaudeProvider,
    GeminiProvider,
    LLMProvider,
    LLMProviderError,
    LLMResponse,
    extract_json_payload,
    load_provider_config,
)

__all__ = [
    "DEFAULT_CLAUDE_MODEL",
    "DEFAULT_GEMINI_MODEL",
    "ClaudeProvider",
    "GeminiProvider",
    "LLMProvider",
    "LLMProviderError",
    "LLMResponse",
    "extract_json_payload",
    "load_provider_config",
]
