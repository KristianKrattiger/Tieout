"""Layer 1 ledger assembler combining Track A, Track B, narrative, and NotReadManifest."""

from __future__ import annotations

from pathlib import Path

from tieout.schemas import FilingLedger, HandleAliasMap, PinnedFiling

PARSER_VERSION = "0.1.0-scaffold"


def build_filing_ledger(
    *,
    issuer_name: str,
    filing: PinnedFiling,
    raw_path: Path | None = None,
) -> tuple[FilingLedger, HandleAliasMap]:
    """Assemble an immutable ``FilingLedger`` and bijective ``HandleAliasMap``.

    Runs Track A (iXBRL via ``edgartools``), Track B (custom HTML debt-footnote
    table parser), and canonical narrative extraction over a single pinned 10-K
    (Architecture Lock #2), merges non-overlapping cells with explicit precedence,
    aggregates ``NotReadManifest`` entries, and constructs deterministic short
    session aliases (``c1``, ``s1``).

    Args:
        issuer_name: Canonical issuer display name.
        filing: Immutable ``PinnedFiling`` record.
        raw_path: Optional override path to the pinned filing bytes (defaults to
            ``Path(filing.local_path)``).

    Returns:
        Tuple of ``(FilingLedger, HandleAliasMap)``.
    """
    raise NotImplementedError(
        "Phase 1 FilingLedger builder orchestration is not implemented yet."
    )
