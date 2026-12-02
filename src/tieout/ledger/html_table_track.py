"""Track B: Custom deterministic HTML table grid, scale, and superscript parser.

Architecture Lock #5: Targets non-iXBRL credit footnote schedules (debt maturity
walls, tranche-level facility grids, revolver availability tables). Resolves
``rowspan``/``colspan`` grids, detects scale banners (``in thousands``/``millions``),
normalizes parenthetical accounting negatives into exact ``Decimal`` values,
detaches inline footnote superscripts, and records raw byte offsets.

Fail-closed invariant: Malformed grids, image-only tables, or ambiguous scale
headers must be routed to ``NotReadEntry`` with zero silent table drops.
"""

from __future__ import annotations

from dataclasses import dataclass

from tieout.schemas import NotReadEntry, PinnedFiling, TypedCell


@dataclass(frozen=True)
class HTMLTableTrackResult:
    """Output of Track B HTML table extraction for a single pinned filing."""

    cells: tuple[TypedCell, ...]
    not_read: tuple[NotReadEntry, ...]


def extract_html_tables(
    filing: PinnedFiling,
    raw_bytes: bytes,
) -> HTMLTableTrackResult:
    """Parse HTML tables from pinned SEC EDGAR filing bytes into ``TypedCell``s.

    Args:
        filing: Immutable ``PinnedFiling`` metadata record.
        raw_bytes: Raw immutable HTML/iXBRL bytes read from ``filing.local_path``.

    Returns:
        ``HTMLTableTrackResult`` containing typed cells and explicit ``NotReadEntry``
        records for any unparseable or image-based tables.
    """
    raise NotImplementedError(
        "Phase 1 Track B (custom HTML debt-footnote table parser) is not implemented yet."
    )
