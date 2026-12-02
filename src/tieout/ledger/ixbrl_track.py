"""Track A: iXBRL fact and primary-statement extraction via ``edgartools`` (MIT).

Architecture Lock #5: Track A delegates standard iXBRL statement facts and DEI
entity metadata to ``edgartools`` while preserving lossless raw byte anchors into
the pinned filing. Unanchored or unsupported iXBRL constructs must be emitted to
``not_read`` rather than dropped silently.
"""

from __future__ import annotations

from dataclasses import dataclass

from tieout.schemas import NotReadEntry, PinnedFiling, TypedCell


@dataclass(frozen=True)
class IXBRLTrackResult:
    """Output of Track A iXBRL extraction for a single pinned filing."""

    cells: tuple[TypedCell, ...]
    issuer_aliases: tuple[str, ...]
    not_read: tuple[NotReadEntry, ...]


def extract_ixbrl_facts(
    filing: PinnedFiling,
    raw_bytes: bytes,
) -> IXBRLTrackResult:
    """Extract typed iXBRL statement cells and entity aliases using ``edgartools``.

    Args:
        filing: Immutable ``PinnedFiling`` metadata record.
        raw_bytes: Raw immutable bytes read from ``filing.local_path``.

    Returns:
        ``IXBRLTrackResult`` containing anchored ``TypedCell``s, cover-page/DEI
        issuer aliases, and explicit ``NotReadEntry`` diagnostics.
    """
    raise NotImplementedError(
        "Phase 1 Track A (edgartools iXBRL extractor) is not implemented yet."
    )
