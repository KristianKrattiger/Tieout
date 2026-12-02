"""Canonical narrative extractor with lossless raw byte-offset mapping.

Applies upstream Unicode NFKC normalization, inline page-number stripping
(e.g., ``\\n99\\n``), typographic quote/apostrophe canonicalization, and
whitespace normalization *before* any LLM sees the text, while retaining a
strictly monotonic ``char_to_raw_byte_map`` back into the untouched raw EDGAR
HTML bytes.
"""

from __future__ import annotations

from dataclasses import dataclass

from tieout.schemas import CanonicalSpan, NotReadEntry, PinnedFiling


@dataclass(frozen=True)
class NarrativeTrackResult:
    """Output of canonical narrative segmentation for a single pinned filing."""

    spans: tuple[CanonicalSpan, ...]
    not_read: tuple[NotReadEntry, ...]


def extract_canonical_spans(
    filing: PinnedFiling,
    raw_bytes: bytes,
) -> NarrativeTrackResult:
    """Extract NFKC-normalized, page-break-stripped narrative ``CanonicalSpan``s.

    Args:
        filing: Immutable ``PinnedFiling`` metadata record.
        raw_bytes: Raw immutable HTML/iXBRL bytes read from ``filing.local_path``.

    Returns:
        ``NarrativeTrackResult`` containing linked ``CanonicalSpan``s (with
        ``prev_span_id``/``next_span_id`` context pointers and monotonic
        ``char_to_raw_byte_map``) plus any ``NotReadEntry`` diagnostics.
    """
    raise NotImplementedError(
        "Phase 1 narrative canonicalizer (NFKC + page-break strip + byte map) "
        "is not implemented yet."
    )
