"""Layer 2 Probabilistic Zone: Ledger Renderer, LLM Proposers, D_only Runner & Redaction Baseline.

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
from tieout.propose.redaction_baseline import (
    RedactedClaimRecord,
    RedactionBaselineResult,
    run_gate_v21_redaction_baseline,
    split_sentences,
)
from tieout.propose.render import (
    RenderedLedger,
    render_ledger_for_proposer,
    render_local_repair_context,
)
from tieout.propose.runner import (
    PROPOSAL_JSON_SCHEMA,
    REPAIR_SYSTEM_PROMPT,
    TURN0_SYSTEM_PROMPT,
    ProposerRunResult,
    run_proposer_pipeline,
)

__all__ = [
    "DEFAULT_CLAUDE_MODEL",
    "DEFAULT_GEMINI_MODEL",
    "PROPOSAL_JSON_SCHEMA",
    "REPAIR_SYSTEM_PROMPT",
    "TURN0_SYSTEM_PROMPT",
    "ClaudeProvider",
    "GeminiProvider",
    "LLMProvider",
    "LLMProviderError",
    "LLMResponse",
    "ProposerRunResult",
    "RedactedClaimRecord",
    "RedactionBaselineResult",
    "RenderedLedger",
    "extract_json_payload",
    "load_provider_config",
    "render_ledger_for_proposer",
    "render_local_repair_context",
    "run_gate_v21_redaction_baseline",
    "run_proposer_pipeline",
    "split_sentences",
]
