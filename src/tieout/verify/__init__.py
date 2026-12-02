"""Layer 2: Pure, zero-LLM deterministic verification & D_only diagnosis kernel."""

from tieout.verify.anti_smuggling import (
    SmuggledNumberFinding,
    scan_prose_for_smuggled_numbers,
)
from tieout.verify.ast_eval import (
    STRUCTURAL_CONSTANTS,
    ASTEvaluationBatchResult,
    ASTViolation,
    ParsedDisplayValue,
    evaluate_metric_dag,
    parse_claimed_display,
)
from tieout.verify.bookkeeper import (
    BookkeeperResult,
    ClaimProposal,
    verify_workpaper,
)
from tieout.verify.conflicts import (
    MATERIALITY_MIN_ABS_USD,
    MATERIALITY_MIN_REL_PCT,
    LedgerConflictPair,
    detect_ledger_conflicts,
    find_conflicts_for_claim,
    is_material_discrepancy,
)
from tieout.verify.diagnose import (
    ViolationEvent,
    diagnose_claim,
)

__all__ = [
    "MATERIALITY_MIN_ABS_USD",
    "MATERIALITY_MIN_REL_PCT",
    "STRUCTURAL_CONSTANTS",
    "ASTEvaluationBatchResult",
    "ASTViolation",
    "BookkeeperResult",
    "ClaimProposal",
    "LedgerConflictPair",
    "ParsedDisplayValue",
    "SmuggledNumberFinding",
    "ViolationEvent",
    "detect_ledger_conflicts",
    "diagnose_claim",
    "evaluate_metric_dag",
    "find_conflicts_for_claim",
    "is_material_discrepancy",
    "parse_claimed_display",
    "scan_prose_for_smuggled_numbers",
    "verify_workpaper",
]
