"""Canonical narrative extractor with lossless raw byte-offset mapping.

Extracts paragraph-level ``CanonicalSpan``s from Item 7 (Liquidity & Capital
Resources) and Item 8 (Debt, Leases, and Subsequent Events footnotes):
- Excludes ``<table>...</table>`` regions (owned by Track A / Track B).
- Strips inline page numbers (e.g. ``\\n99\\n``), standalone page-number blocks,
  and running headers (``Table of Contents``).
- Applies Unicode NFKC normalization, curly-quote/apostrophe canonicalization
  (``’`` -> ``'``), and whitespace canonicalization *before* LLM exposure.
- Builds a strictly monotonic ``char_to_raw_byte_map`` bounded inside
  ``[raw_anchor.raw_byte_start, raw_anchor.raw_byte_end]`` and links adjacent
  spans via ``prev_span_id`` / ``next_span_id``.
"""

from __future__ import annotations

import html as html_lib
import re
import unicodedata
from dataclasses import dataclass

from tieout.ledger.sections import (
    SectionSpan,
    find_leaf_tables,
    locate_target_credit_sections,
)
from tieout.schemas import ByteAnchor, CanonicalSpan, NotReadEntry, PinnedFiling

_BLOCK_TAG_RE = re.compile(rb"</?(?:p|div|li|h[1-6]|blockquote)\b[^>]*>", re.IGNORECASE)
_TOKEN_RE = re.compile(rb"<[^>]+>|&(?:#\d+|#x[0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]+);|[^<&]+")
_PAGE_NUM_BLOCK_RE = re.compile(r"^(?:F-?\d{1,3}|\d{1,3}|Table\s+of\s+Contents|-\s*\d{1,3}\s*-)$", re.IGNORECASE)
_INLINE_PAGE_NUM_RE = re.compile(r"(?:\r?\n|\u000c)\s*(?:F-?\d{1,3}|\d{1,3})\s*(?:\r?\n|\u000c)")

_CHAR_MAP = str.maketrans(
    {
        "\u2019": "'",
        "\u2018": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u00a0": " ",
        "\u200b": "",
        "\ufeff": "",
        "\u2013": "-",
        "\u2014": "-",
    }
)


@dataclass(frozen=True)
class NarrativeTrackResult:
    """Output of canonical narrative segmentation for a single pinned filing."""

    spans: tuple[CanonicalSpan, ...]
    not_read: tuple[NotReadEntry, ...]


def _subtract_ranges(
    start: int,
    end: int,
    excluded: list[tuple[int, int]],
) -> list[tuple[int, int]]:
    """Return sub-intervals of ``[start, end)`` excluding any overlapping ranges."""
    cur_segments = [(start, end)]
    for ex_s, ex_e in excluded:
        if ex_e <= start or ex_s >= end:
            continue
        next_segments: list[tuple[int, int]] = []
        for s, e in cur_segments:
            if ex_e <= s or ex_s >= e:
                next_segments.append((s, e))
            else:
                if ex_s > s:
                    next_segments.append((s, ex_s))
                if ex_e < e:
                    next_segments.append((ex_e, e))
        cur_segments = next_segments
    return cur_segments


def _find_leaf_narrative_blocks(raw_bytes: bytes, seg_start: int, seg_end: int) -> list[tuple[int, int]]:
    """Find leaf narrative block tags (``<p>``, leaf ``<div>``, ``<li>``, ``<h*>``) in a byte segment."""
    stack: list[tuple[int, bool]] = []
    blocks: list[tuple[int, int]] = []
    for m in _BLOCK_TAG_RE.finditer(raw_bytes, seg_start, seg_end):
        tok = m.group(0)
        if tok[:2].lower() == b"</":
            if stack:
                b_start, has_child = stack.pop()
                if stack:
                    stack[-1] = (stack[-1][0], True)
                if not has_child and m.end() > b_start:
                    blocks.append((b_start, m.end()))
        else:
            if tok.rstrip().endswith(b"/>"):
                continue
            stack.append((m.start(), False))

    if not blocks and seg_end > seg_start:
        blocks.append((seg_start, seg_end))
    blocks.sort(key=lambda x: x[0])
    return blocks


def _canonicalize_block_with_byte_map(
    raw_bytes: bytes,
    block_start: int,
    block_end: int,
) -> tuple[str, int, int, tuple[tuple[int, int], ...]] | None:
    """Canonicalize one HTML block while tracking exact raw byte offsets.

    Returns ``(canonical_text, raw_start, raw_end, char_to_raw_byte_map)`` or
    ``None`` if the block is empty, purely structural, or a standalone page number.
    """
    # Step 1: Collect raw decoded characters with their exact originating byte offsets.
    raw_chars: list[tuple[str, int, int]] = []  # (char, byte_start, byte_end)

    for m in _TOKEN_RE.finditer(raw_bytes, block_start, block_end):
        tok = m.group(0)
        t_start = m.start()
        t_end = m.end()

        if tok.startswith(b"<"):
            # Treat <br> as newline so inline page numbers separated by <br> can be stripped.
            if tok[:3].lower() in (b"<br", b"</p"):
                raw_chars.append(("\n", t_start, t_end))
            continue

        if tok.startswith(b"&"):
            decoded = html_lib.unescape(tok.decode("ascii", errors="ignore"))
            for ch in decoded:
                raw_chars.append((ch, t_start, t_end))
            continue

        # Plain UTF-8 text chunk: track exact UTF-8 byte offset per character.
        text_chunk = tok.decode("utf-8", errors="replace")
        cur_byte = t_start
        for ch in text_chunk:
            ch_bytes_len = len(ch.encode("utf-8"))
            next_byte = min(t_end, cur_byte + ch_bytes_len)
            raw_chars.append((ch, cur_byte, max(next_byte, cur_byte)))
            cur_byte = next_byte

    if not raw_chars:
        return None

    # Step 2: Strip inline page numbers (\n99\n) before whitespace collapsing.
    raw_joined = "".join(ch for ch, _, _ in raw_chars)
    drop_indices: set[int] = set()
    for pm in _INLINE_PAGE_NUM_RE.finditer(raw_joined):
        for idx in range(pm.start(), pm.end()):
            drop_indices.add(idx)

    # Step 3: NFKC + curly quote/dash canonicalization + whitespace collapsing.
    canon_chars: list[str] = []
    canon_starts: list[int] = []
    canon_ends: list[int] = []
    in_ws = True  # Strips leading whitespace automatically.

    for idx, (ch, b_s, b_e) in enumerate(raw_chars):
        if idx in drop_indices:
            if not in_ws and canon_chars:
                canon_chars.append(" ")
                canon_starts.append(b_s)
                canon_ends.append(b_e)
                in_ws = True
            continue

        norm = unicodedata.normalize("NFKC", ch).translate(_CHAR_MAP)
        for nch in norm:
            if nch.isspace():
                if not in_ws:
                    canon_chars.append(" ")
                    canon_starts.append(b_s)
                    canon_ends.append(b_e)
                    in_ws = True
            else:
                canon_chars.append(nch)
                canon_starts.append(b_s)
                canon_ends.append(b_e)
                in_ws = False

    # Strip trailing collapsed space.
    while canon_chars and canon_chars[-1] == " ":
        canon_chars.pop()
        canon_starts.pop()
        canon_ends.pop()

    canonical_text = "".join(canon_chars)
    if not canonical_text or _PAGE_NUM_BLOCK_RE.fullmatch(canonical_text):
        return None
    if len(canonical_text) < 20:
        return None

    raw_start = canon_starts[0]
    raw_end = max(canon_ends[-1], raw_start + 1)

    # Ensure monotonic non-decreasing byte offsets and build compact sparse map.
    monotone_starts: list[int] = []
    last_b = raw_start
    for bs in canon_starts:
        clamped = max(last_b, min(bs, raw_end))
        monotone_starts.append(clamped)
        last_b = clamped

    sparse: list[tuple[int, int]] = [(0, monotone_starts[0])]
    prev_c = 0
    prev_b = monotone_starts[0]
    n_len = len(canonical_text)
    for c_idx in range(1, n_len):
        b_off = monotone_starts[c_idx]
        # Record a map entry on non-1:1 byte jumps (entities/tags/NFKC) or every 64 chars.
        if (b_off - prev_b) != (c_idx - prev_c) or (c_idx - prev_c) >= 64:
            sparse.append((c_idx, b_off))
            prev_c = c_idx
            prev_b = b_off

    if sparse[-1][0] < n_len:
        sparse.append((n_len, raw_end))

    return canonical_text, raw_start, raw_end, tuple(sparse)


def extract_canonical_spans(
    filing: PinnedFiling,
    raw_bytes: bytes,
    *,
    target_sections: list[SectionSpan] | None = None,
) -> NarrativeTrackResult:
    """Extract NFKC-normalized, page-break-stripped narrative ``CanonicalSpan``s."""
    sections = target_sections if target_sections is not None else locate_target_credit_sections(raw_bytes)
    table_ranges = [(t.byte_start, t.byte_end) for t in find_leaf_tables(raw_bytes)]

    raw_span_records: list[tuple[SectionSpan, str, int, int, tuple[tuple[int, int], ...]]] = []
    seen_anchors: set[tuple[int, int]] = set()

    for sec in sections:
        segments = _subtract_ranges(sec.byte_start, sec.byte_end, table_ranges)
        for seg_s, seg_e in segments:
            blocks = _find_leaf_narrative_blocks(raw_bytes, seg_s, seg_e)
            for b_s, b_e in blocks:
                result = _canonicalize_block_with_byte_map(raw_bytes, b_s, b_e)
                if result is None:
                    continue
                canon_text, r_start, r_end, byte_map = result
                if (r_start, r_end) in seen_anchors:
                    continue
                seen_anchors.add((r_start, r_end))
                raw_span_records.append((sec, canon_text, r_start, r_end, byte_map))

    # Group by section_key to emit clean sequential IDs and prev/next context links.
    by_sec_indices: dict[str, list[int]] = {}
    span_ids: list[str] = []
    sec_counters: dict[str, int] = {}

    for idx, (sec, _, _, _, _) in enumerate(raw_span_records):
        cnt = sec_counters.get(sec.section_key, 0) + 1
        sec_counters[sec.section_key] = cnt
        sid = f"s:{filing.filing_id}:{sec.section_key}:P{cnt:04d}"
        span_ids.append(sid)
        by_sec_indices.setdefault(sec.section_key, []).append(idx)

    prev_map: dict[int, str | None] = {}
    next_map: dict[int, str | None] = {}
    for indices in by_sec_indices.values():
        for pos, rec_idx in enumerate(indices):
            prev_map[rec_idx] = span_ids[indices[pos - 1]] if pos > 0 else None
            next_map[rec_idx] = span_ids[indices[pos + 1]] if pos + 1 < len(indices) else None

    spans: list[CanonicalSpan] = []
    for idx, (sec, canon_text, r_start, r_end, byte_map) in enumerate(raw_span_records):
        spans.append(
            CanonicalSpan(
                span_id=span_ids[idx],
                filing_id=filing.filing_id,
                section_path=(sec.section_label, sec.source_tag),
                canonical_text=canon_text,
                raw_anchor=ByteAnchor(
                    filing_id=filing.filing_id,
                    raw_byte_start=r_start,
                    raw_byte_end=r_end,
                ),
                char_to_raw_byte_map=byte_map,
                prev_span_id=prev_map[idx],
                next_span_id=next_map[idx],
            )
        )

    return NarrativeTrackResult(spans=tuple(spans), not_read=())
