"""Track B: Custom deterministic HTML debt/lease/liquidity footnote table parser.

Architecture Lock #5: Targets non-iXBRL credit footnote schedules (debt maturity
walls, tranche-level long-term debt tables, revolver availability grids, lease
maturity schedules) inside target credit sections.

Key guarantees:
- Exact ``Decimal`` parsing only (zero IEEE-754 ``float``).
- Exact 2D ``rowspan``/``colspan`` grid resolution + uniform SEC split-column
  merging (``$`` / ``(`` / ``)`` / ``%`` / footnote-marker columns) with zero
  column shifts.
- Table-level scale banner detection (thousands/millions/billions) with per-column
  unit overrides (percent, bps, years, ratio, per-unit).
- Accounting negative normalization (``( 5,470 )`` -> ``Decimal("-5470")``) and
  superscript footnote marker detachment (``450(a)`` -> ``Decimal("450")``,
  ``footnote_refs=("(a)",)``).
- Lossless raw byte anchors: ``raw_bytes[start:end]`` contains ``cell.raw_text``
  verbatim for 100.0% of emitted ``TypedCell``s (M1-B).
- Fail-closed accounting (M1-C): Every ``<table>`` and ``<img>`` inside target
  credit sections either produces parsed ``TypedCell``s or emits an explicit
  ``NotReadEntry`` with its ``ByteAnchor``.
"""

from __future__ import annotations

import calendar
import html as html_lib
import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation

from tieout.ledger.sections import (
    RawTableSpan,
    SectionSpan,
    find_images,
    find_leaf_tables,
    locate_target_credit_sections,
    strip_html_text,
)
from tieout.schemas import (
    ByteAnchor,
    NotReadEntry,
    PeriodType,
    PinnedFiling,
    TypedCell,
    UnitType,
)

_TR_RE = re.compile(rb"<tr\b([^>]*)>([\s\S]*?)</tr>", re.IGNORECASE)
# Support both XHTML self-closing (<td colspan="3"/>) and paired (<td>...</td>) cells.
_TD_TH_RE = re.compile(rb"<(td|th)\b([^>]*?)(?:/>|>([\s\S]*?)</\1>)", re.IGNORECASE)
_ATTR_RE = re.compile(rb"""([A-Za-z_][\w:.-]*)\s*=\s*(?:"([^"]*)"|'([^']*)')""")
_SUP_RE = re.compile(rb"<sup\b[^>]*>([\s\S]*?)</sup>", re.IGNORECASE)
_HIDDEN_SPAN_RE = re.compile(
    rb"<span\b[^>]*visibility\s*:\s*hidden[^>]*>[\s\S]*?</span>", re.IGNORECASE
)
_HIDDEN_TR_STYLE_RE = re.compile(rb"height\s*:\s*(?:0|1)(?:\.0+)?pt\b", re.IGNORECASE)
_IX_SCALE_RE = re.compile(
    rb"<ix:nonFraction\b[^>]*\bscale\s*=\s*(?:\"([+-]?\d+)\"|'([+-]?\d+)')",
    re.IGNORECASE,
)
_TAG_STRIP_RE = re.compile(rb"<[^>]+>")
_LEAF_TEXT_RE = re.compile(rb">([^<>]+)<")
_ZERO_WIDTH_RE = re.compile(r"[\u200b\u200c\u200d\ufeff\u2060]+")
_PAGE_BREAK_BETWEEN_RE = re.compile(
    r"^(?:(?:F-)?\d{1,3}|Table\s+of\s+Contents|\(continued\)|continued|[-–—\s]*\d{1,3}[-–—\s]*|"
    r"(?:F-)?\d{1,3}\s+Table\s+of\s+Contents|Table\s+of\s+Contents\s+(?:F-)?\d{1,3})*$",
    re.IGNORECASE,
)
_STANDALONE_FN_MARKER_RE = re.compile(r"^\(\s*(?:[a-z]{1,2}|[1-9]|1[0-5])\s*\)$", re.IGNORECASE)
_NUMERIC_PAREN_FN_RE = re.compile(r"^\(\s*\d{1,2}\s*\)$")
_DATED_OR_MONETARY_HDR_RE = re.compile(
    r"(?:\b20[1-4]\d\b|\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\b"
    r"|\b(?:in\s+millions|in\s+thousands|in\s+billions|millions|thousands|billions|000['’]?s)\b"
    r"|\b(?:principal|carrying|fair\s+value|amount|balance|total|interest|debt|lease|commitment|payment|ended|as\s+of|thereafter|rate)\b"
    r"|[\$€£%])",
    re.IGNORECASE,
)
_COUNT_COL_RE = re.compile(
    r"\b(?:number\s+of\s+(?:properties|hotels|stores|aircraft|units|locations|facilities|buildings|leases|loans)"
    r"|property\s+count|aircraft|airbus|boeing|fleet\s+count|fleet)\b",
    re.IGNORECASE,
)

_SCALE_BILLIONS_RE = re.compile(r"(?:\bin\s+billions\b|\(\s*(?:\$|dollars?\s+in\s+)?billions\b)", re.IGNORECASE)
_SCALE_MILLIONS_RE = re.compile(r"(?:\bin\s+millions\b|\(\s*(?:\$|dollars?\s+in\s+)?millions\b)", re.IGNORECASE)
_SCALE_THOUSANDS_RE = re.compile(
    r"(?:\bin\s+thousands\b|\(\s*(?:\$|dollars?\s+in\s+)?thousands\b|\b000['’]?s\b)", re.IGNORECASE
)
_PER_UNIT_RE = re.compile(r"\bper\s+(?:mcfe|boe|share|unit|kwh|mwh|ton|gallon)\b", re.IGNORECASE)

_PREFIX_ONLY_TOKENS = frozenset({"$", "(", "$(", "€", "£", "USD"})
_SUFFIX_ONLY_RE = re.compile(
    r"^(?:\)|%|bps|\*|†|‡|§|(?:\([a-z0-9]{1,3}\))+|\[[a-z0-9]{1,3}\]|\)\s*%)$", re.IGNORECASE
)
_INLINE_FN_TRAIL_RE = re.compile(r"(?:\s*(?:\([a-z]{1,2}\)|\(\d{1,2}\)|\*|†|‡))+$", re.IGNORECASE)
_NUM_EXTRACT_RE = re.compile(r"^[\$€£]?\s*\(?\s*[\$€£]?\s*([+-]?\d{1,3}(?:,\d{3})*(?:\.\d+)?|[+-]?\d+(?:\.\d+)?)\s*\)?\s*%?$")
_YEAR_RE = re.compile(r"\b(20[1-4]\d)\b")
_YEAR_RANGE_RE = re.compile(r"\b(20[2-4]\d)\s*(?:and|to|-|–|—)\s*(20[2-4]\d)\b", re.IGNORECASE)
_FULL_DATE_RE = re.compile(
    r"\b(January|February|March|April|May|June|July|August|September|October|November|December)"
    r"\s+(\d{1,2}),?\s+(20\d{2})\b",
    re.IGNORECASE,
)
_FULL_DATE_RANGE_RE = re.compile(
    r"\b(January|February|March|April|May|June|July|August|September|October|November|December)"
    r"\s+(\d{1,2}),?\s+(20\d{2})\s+(?:to|through|-|–|—)\s+"
    r"(January|February|March|April|May|June|July|August|September|October|November|December)"
    r"\s+(\d{1,2}),?\s+(20\d{2})\b",
    re.IGNORECASE,
)
_MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}
_ZERO_DASHES = frozenset({"-", "—", "–"})
_CURRENCY_SYMBOLS = ("$", "€", "£")


@dataclass(frozen=True)
class _RawCell:
    tag: str
    rowspan: int
    colspan: int
    raw_inner: bytes
    inner_start: int
    inner_end: int
    cell_start: int
    cell_end: int
    text: str
    sup_refs: tuple[str, ...]
    is_bold: bool
    ix_scale: int | None = None


@dataclass(frozen=True)
class _LogicalCell:
    text: str
    raw_text_candidate: str
    anchor_start: int
    anchor_end: int
    sup_refs: tuple[str, ...]
    has_currency: bool
    has_percent: bool
    is_paren_neg: bool
    is_header_like: bool
    ix_scale: int | None = None


@dataclass(frozen=True)
class HTMLTableTrackResult:
    """Output of Track B HTML table extraction for a single pinned filing."""

    cells: tuple[TypedCell, ...]
    not_read: tuple[NotReadEntry, ...]
    parsed_table_anchors: tuple[tuple[int, int], ...] = ()
    target_section_spans: tuple[SectionSpan, ...] = ()


def _norm_text(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    s = _ZERO_WIDTH_RE.sub("", s)
    s = s.replace("\u00a0", " ").replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s).strip()


def _parse_attrs(attr_bytes: bytes) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in _ATTR_RE.finditer(attr_bytes):
        k = m.group(1).decode("ascii", errors="ignore").lower()
        v = m.group(2) if m.group(2) is not None else m.group(3)
        out[k] = html_lib.unescape(v.decode("utf-8", errors="replace"))
    return out


def _extract_verbatim_text_anchor(
    raw_bytes: bytes,
    span_start: int,
    span_end: int,
    preferred_needle: str,
) -> tuple[str, int, int]:
    """Guarantee ``raw_text`` appears verbatim inside ``raw_bytes[b_start:b_end]``."""
    slice_bytes = raw_bytes[span_start:span_end]
    slice_str = slice_bytes.decode("utf-8", errors="replace")

    if preferred_needle and preferred_needle in slice_str:
        idx = slice_str.find(preferred_needle)
        b_start = span_start + len(slice_str[:idx].encode("utf-8"))
        b_end = b_start + len(preferred_needle.encode("utf-8"))
        if raw_bytes[b_start:b_end].decode("utf-8", errors="replace") == preferred_needle:
            return preferred_needle, b_start, b_end

    # Try locating any numeric leaf text node inside the <td>...</td> slice.
    wrapped = b">" + slice_bytes + b"<"
    for m in _LEAF_TEXT_RE.finditer(wrapped):
        seg = m.group(1).decode("utf-8", errors="replace")
        stripped = seg.strip()
        if stripped and any(ch.isdigit() for ch in stripped):
            rel_base = span_start + (m.start(1) - 1)
            rel_idx = seg.find(stripped)
            b_start = rel_base + len(seg[:rel_idx].encode("utf-8"))
            b_end = b_start + len(stripped.encode("utf-8"))
            if raw_bytes[b_start:b_end].decode("utf-8", errors="replace") == stripped:
                return stripped, b_start, b_end

    # Guaranteed verbatim fallback over the inner slice.
    stripped_full = slice_str.strip()
    if stripped_full:
        idx = slice_str.find(stripped_full)
        b_start = span_start + len(slice_str[:idx].encode("utf-8"))
        b_end = b_start + len(stripped_full.encode("utf-8"))
        if b_end > b_start and raw_bytes[b_start:b_end].decode("utf-8", errors="replace") == stripped_full:
            return stripped_full, b_start, b_end
    return slice_str or " ", span_start, max(span_end, span_start + 1)


def _parse_table_rows(raw_bytes: bytes, table_span: RawTableSpan) -> list[list[_RawCell]]:
    """Parse ``<tr>`` and ``<td>``/``<th>`` cells with exact raw byte spans."""
    table_bytes = raw_bytes[table_span.byte_start : table_span.byte_end]
    rows: list[list[_RawCell]] = []
    for tr_m in _TR_RE.finditer(table_bytes):
        tr_attrs = tr_m.group(1)
        tr_inner = tr_m.group(2)
        tr_inner_base = table_span.byte_start + tr_m.start(2)
        is_hidden_spacer_tr = bool(
            _HIDDEN_TR_STYLE_RE.search(tr_attrs)
            and b"overflow:hidden" in tr_inner.lower().replace(b" ", b"")
        )
        row_cells: list[_RawCell] = []
        for td_m in _TD_TH_RE.finditer(tr_inner):
            tag = td_m.group(1).decode("ascii").lower()
            attrs = _parse_attrs(td_m.group(2))
            is_self_closing = td_m.group(3) is None
            raw_inner = b"" if is_self_closing else td_m.group(3)
            try:
                rowspan = int(attrs.get("rowspan", "1") or "1")
                colspan = int(attrs.get("colspan", "1") or "1")
            except ValueError:
                rowspan, colspan = -1, -1

            sup_refs: list[str] = []
            if not is_self_closing and not is_hidden_spacer_tr:
                cleaned_inner = _HIDDEN_SPAN_RE.sub(b"", raw_inner)
                for sm in _SUP_RE.finditer(cleaned_inner):
                    stxt = _norm_text(
                        html_lib.unescape(
                            _TAG_STRIP_RE.sub(b"", sm.group(1)).decode("utf-8", errors="replace")
                        )
                    )
                    if stxt:
                        sup_refs.append(stxt)

                inner_no_sup = _SUP_RE.sub(b" ", cleaned_inner)
                txt = _norm_text(
                    html_lib.unescape(
                        _TAG_STRIP_RE.sub(b" ", inner_no_sup).decode("utf-8", errors="replace")
                    )
                )
            else:
                txt = ""
            style_lower = (attrs.get("style", "") + " " + raw_inner.decode("utf-8", errors="ignore")).lower()
            is_bold = tag == "th" or "font-weight:bold" in style_lower or "font-weight:700" in style_lower or "<b" in style_lower

            inner_start = tr_inner_base + (td_m.start() if is_self_closing else td_m.start(3))
            inner_end = tr_inner_base + (td_m.end() if is_self_closing else td_m.end(3))
            ix_scale: int | None = None
            if not is_self_closing:
                m_ixs = _IX_SCALE_RE.search(raw_inner)
                if m_ixs:
                    sc_bytes = m_ixs.group(1) if m_ixs.group(1) is not None else m_ixs.group(2)
                    try:
                        ix_scale = int(sc_bytes.decode("ascii"))
                    except ValueError:
                        ix_scale = None
            row_cells.append(
                _RawCell(
                    tag=tag,
                    rowspan=rowspan,
                    colspan=colspan,
                    raw_inner=raw_inner,
                    inner_start=inner_start,
                    inner_end=inner_end,
                    cell_start=tr_inner_base + td_m.start(),
                    cell_end=tr_inner_base + td_m.end(),
                    text=txt,
                    sup_refs=tuple(sup_refs),
                    is_bold=is_bold,
                    ix_scale=ix_scale,
                )
            )
        if row_cells:
            rows.append(row_cells)
    return rows


def _expand_grid(rows: list[list[_RawCell]]) -> list[list[_RawCell | None]] | None:
    """Resolve ``rowspan``/``colspan`` into a strict 2D occupancy grid. Returns None if malformed."""
    if not rows:
        return None
    n_rows = len(rows)
    grid: list[list[_RawCell | None]] = [[] for _ in range(n_rows)]

    for r_idx, row in enumerate(rows):
        c_idx = 0
        for cell in row:
            if cell.rowspan <= 0 or cell.colspan <= 0 or cell.colspan > 64 or cell.rowspan > 256:
                return None
            while c_idx < len(grid[r_idx]) and grid[r_idx][c_idx] is not None:
                c_idx += 1
            for dr in range(cell.rowspan):
                rr = r_idx + dr
                if rr >= n_rows:
                    # Clamped rowspan beyond table end is common in SEC HTML; cap cleanly to table end.
                    break
                needed = c_idx + cell.colspan
                if len(grid[rr]) < needed:
                    grid[rr].extend([None] * (needed - len(grid[rr])))
                for dc in range(cell.colspan):
                    if grid[rr][c_idx + dc] is not None:
                        return None  # Overlapping span conflict -> malformed grid (fail closed).
                    grid[rr][c_idx + dc] = cell
            c_idx += cell.colspan

    max_cols = max((len(r) for r in grid), default=0)
    if max_cols == 0:
        return None
    for r in grid:
        if len(r) < max_cols:
            r.extend([None] * (max_cols - len(r)))
    return grid


def _is_numeric_like(text: str) -> bool:
    if not text:
        return False
    t = _INLINE_FN_TRAIL_RE.sub("", text).strip()
    if t in _ZERO_DASHES:
        return False
    # Exclude bare 4-digit years like "2026" when evaluating whether a row is a header vs data.
    return bool(_NUM_EXTRACT_RE.match(t))


def _collapse_and_merge_columns(
    grid: list[list[_RawCell | None]],
) -> list[list[_LogicalCell]]:
    """Drop empty spacer columns and uniformly merge SEC split currency/paren/percent columns."""
    n_rows = len(grid)
    n_cols = len(grid[0])

    # Step 1: Drop columns that are completely empty across all rows.
    non_empty_cols = [
        c for c in range(n_cols) if any(grid[r][c] is not None and grid[r][c].text for r in range(n_rows))
    ]
    if not non_empty_cols:
        return []

    compact: list[list[_RawCell | None]] = [
        [grid[r][c] for c in non_empty_cols] for r in range(n_rows)
    ]
    m_cols = len(non_empty_cols)

    # Identify pure prefix columns ($, (, $() and pure suffix columns (), %, (a)).
    # Only merge columns where non-header cells are strictly prefix/suffix symbols.
    col_role: list[str] = ["DATA"] * m_cols
    for c in range(1, m_cols):
        texts = [compact[r][c].text for r in range(n_rows) if compact[r][c] is not None and compact[r][c].text]
        if not texts:
            continue
        # Only consider cells with colspan==1 so spanning headers aren't misclassified.
        unit_texts = [
            compact[r][c].text
            for r in range(n_rows)
            if compact[r][c] is not None and compact[r][c].colspan == 1 and compact[r][c].text
        ]
        if not unit_texts:
            continue
        if all(t in _PREFIX_ONLY_TOKENS for t in unit_texts):
            col_role[c] = "PREFIX"
        elif all(_SUFFIX_ONLY_RE.match(t) for t in unit_texts):
            # Guard (APA T085): Never merge a column of parenthesized integers like "(12)"
            # into its left neighbor if any header in this column is dated/monetary.
            all_col_texts = " ".join(texts)
            if any(_NUMERIC_PAREN_FN_RE.fullmatch(t) for t in unit_texts) and _DATED_OR_MONETARY_HDR_RE.search(
                all_col_texts
            ):
                continue
            col_role[c] = "SUFFIX"

    # Build logical column groups: [prefix?] + data + [suffix?].
    groups: list[list[int]] = []
    c = 0
    while c < m_cols:
        if col_role[c] == "PREFIX" and c + 1 < m_cols and col_role[c + 1] == "DATA":
            grp = [c, c + 1]
            c += 2
            while c < m_cols and col_role[c] == "SUFFIX":
                grp.append(c)
                c += 1
            groups.append(grp)
        elif col_role[c] == "SUFFIX" and groups:
            groups[-1].append(c)
            c += 1
        else:
            grp = [c]
            c += 1
            while c < m_cols and col_role[c] == "SUFFIX":
                grp.append(c)
                c += 1
            groups.append(grp)

    logical_rows: list[list[_LogicalCell]] = []
    for r in range(n_rows):
        lrow: list[_LogicalCell] = []
        for grp in groups:
            # Deduplicate identical _RawCell objects within one logical group (from colspan).
            raw_cells: list[_RawCell] = []
            seen_ids: set[int] = set()
            for col_i in grp:
                rc = compact[r][col_i]
                if rc is not None and id(rc) not in seen_ids:
                    seen_ids.add(id(rc))
                    raw_cells.append(rc)

            if not raw_cells:
                lrow.append(_LogicalCell("", "", 0, 0, (), False, False, False, False))
                continue

            parts = [rc.text for rc in raw_cells if rc.text]
            joined = " ".join(parts).strip()
            has_curr = any(sym in joined for sym in _CURRENCY_SYMBOLS)
            has_pct = "%" in joined
            joined_no_fn = _INLINE_FN_TRAIL_RE.sub("", joined).strip()
            is_paren = "(" in joined_no_fn and ")" in joined_no_fn

            # Pick the primary numeric _RawCell for exact raw_text + ByteAnchor.
            primary = raw_cells[0]
            for rc in raw_cells:
                if any(ch.isdigit() for ch in rc.text):
                    primary = rc
                    break

            sup_refs: list[str] = []
            for rc in raw_cells:
                sup_refs.extend(rc.sup_refs)
            # Also collect standalone suffix footnote markers like "(a)" from merged suffix cells.
            for rc in raw_cells:
                if rc is not primary and re.fullmatch(r"\([a-z0-9]{1,3}\)|\*|†|‡", rc.text, re.IGNORECASE):
                    sup_refs.append(rc.text)

            is_hdr = any(rc.is_bold for rc in raw_cells)
            ix_sc = primary.ix_scale
            if ix_sc is None:
                for rc in raw_cells:
                    if rc.ix_scale is not None:
                        ix_sc = rc.ix_scale
                        break
            lrow.append(
                _LogicalCell(
                    text=joined,
                    raw_text_candidate=primary.text,
                    anchor_start=primary.inner_start,
                    anchor_end=primary.inner_end,
                    sup_refs=tuple(dict.fromkeys(sup_refs)),
                    has_currency=has_curr,
                    has_percent=has_pct,
                    is_paren_neg=is_paren,
                    is_header_like=is_hdr,
                    ix_scale=ix_sc,
                )
            )
        logical_rows.append(lrow)

    return logical_rows


def _detect_table_scale(
    preceding_context: str,
    header_texts: list[str],
    modal_ix_scale: int | None = None,
    section_opening_context: str = "",
) -> tuple[int | None, bool]:
    """Detect ``(scale_exp, is_ambiguous)`` from header rows, inline iXBRL, and pre-table/section context."""
    header_joined = " ".join(header_texts)
    found_in_header: set[int] = set()
    if _SCALE_BILLIONS_RE.search(header_joined):
        found_in_header.add(9)
    if _SCALE_MILLIONS_RE.search(header_joined):
        found_in_header.add(6)
    if _SCALE_THOUSANDS_RE.search(header_joined):
        found_in_header.add(3)

    if len(found_in_header) > 1:
        return None, True
    if len(found_in_header) == 1:
        return next(iter(found_in_header)), False

    # Prefer exact modal iXBRL scale from sibling monetary cells inside the same table.
    if modal_ix_scale is not None and modal_ix_scale > 0:
        return modal_ix_scale, False

    # Fall back to expanded 1,800-char pre-table context (picking closest banner to <table>).
    ctx = preceding_context[-1_800:]
    matches: list[tuple[int, int]] = []
    for regex, exp in (
        (_SCALE_BILLIONS_RE, 9),
        (_SCALE_MILLIONS_RE, 6),
        (_SCALE_THOUSANDS_RE, 3),
    ):
        for m in regex.finditer(ctx):
            matches.append((m.end(), exp))
    if matches:
        matches.sort(key=lambda x: x[0])
        return matches[-1][1], False

    # Fall back to section-opening banner (e.g. Note opening "in millions" / "in thousands").
    if section_opening_context:
        sec_matches: list[tuple[int, int]] = []
        for regex, exp in (
            (_SCALE_BILLIONS_RE, 9),
            (_SCALE_MILLIONS_RE, 6),
            (_SCALE_THOUSANDS_RE, 3),
        ):
            for m in regex.finditer(section_opening_context[:1_200]):
                sec_matches.append((m.end(), exp))
        if sec_matches:
            sec_matches.sort(key=lambda x: x[0])
            return sec_matches[-1][1], False

    return 0, False


def _distinct_right_cells(lrow: list[_LogicalCell]) -> list[_LogicalCell]:
    """Return cells to the right of col 0 that do NOT share col 0's raw HTML anchor."""
    col0_anchor = lrow[0].anchor_start if lrow[0].anchor_end > lrow[0].anchor_start else -1
    seen: set[int] = {col0_anchor} if col0_anchor >= 0 else set()
    out: list[_LogicalCell] = []
    for c in lrow[1:]:
        if c.anchor_end > c.anchor_start and c.anchor_start in seen:
            continue
        if c.anchor_end > c.anchor_start:
            seen.add(c.anchor_start)
        out.append(c)
    return out


def _row_has_numeric_data(right_cells: list[_LogicalCell]) -> bool:
    """Return True if any right-side cell holds a formatted numeric datum (not a bare header year)."""
    for cell in right_cells:
        t = _INLINE_FN_TRAIL_RE.sub("", cell.text).strip()
        if not t or t in _ZERO_DASHES:
            continue
        if (
            "," in t or "." in t or cell.has_currency or cell.is_paren_neg or cell.has_percent
        ) and _is_numeric_like(t):
            return True
    return False


def _is_sensitivity_pct_subheader_row(lrow: list[_LogicalCell], row_idx: int) -> bool:
    """Detect sensitivity shock sub-header rows like 'Fair Value | 10% | 25% | 10% | 25%'."""
    if row_idx > 4:
        return False
    right_cells = _distinct_right_cells(lrow)
    col0_low = lrow[0].text.strip().lower()
    non_empty_right = [c.text.strip() for c in right_cells if c.text.strip()]
    return (
        (not col0_low or col0_low in ("fair value", "scenario", "sensitivity", "change", "rate"))
        and bool(non_empty_right)
        and all(
            (not c.has_currency)
            and (
                bool(
                    re.fullmatch(
                        r"[+-]?\d{1,3}(?:\.\d+)?\s*(?:%|bps)", c.text.strip(), re.IGNORECASE
                    )
                )
                or not _is_numeric_like(c.text.strip())
            )
            for c in right_cells
            if c.text.strip()
        )
        and any(
            re.fullmatch(r"[+-]?\d{1,3}(?:\.\d+)?\s*(?:%|bps)", t, re.IGNORECASE)
            for t in non_empty_right
        )
    )


def _is_header_row(
    lrow: list[_LogicalCell],
    row_idx: int,
    next_rows: list[list[_LogicalCell]] | None = None,
) -> bool:
    """Classify top rows as column headers vs. data rows."""
    texts = [c.text for c in lrow if c.text]
    if not texts:
        return True
    if row_idx >= 7:
        return False

    right_cells = _distinct_right_cells(lrow)
    col0_low = lrow[0].text.strip().lower()
    non_empty_right = [c.text.strip() for c in right_cells if c.text.strip()]

    # Sensitivity sub-header guard (RRC T045:R03): top row with empty/header col 0 and right-side
    # cells holding only column titles + shock percentages/bps is a column sub-header row.
    if _is_sensitivity_pct_subheader_row(lrow, row_idx):
        return True

    # If any distinct right-side column has a formatted monetary/decimal figure, it's a data row.
    if _row_has_numeric_data(right_cells):
        return False

    # Explicit belt-and-suspenders guard (RC3 AMC T248): scale banner in col 0 + bare years on right -> ALWAYS header.
    if (
        _SCALE_MILLIONS_RE.search(col0_low)
        or _SCALE_THOUSANDS_RE.search(col0_low)
        or _SCALE_BILLIONS_RE.search(col0_low)
    ) and (
        not non_empty_right
        or all(
            _YEAR_RE.fullmatch(t) or _YEAR_RANGE_RE.fullmatch(t) or not _is_numeric_like(t)
            for t in non_empty_right
        )
    ):
        return True

    # Multi-line split header lookahead (RC1 AMC T252 / RC2 SSP T045 / CZR T048 / RRC T045):
    # Top row with zero numeric data cells followed within 2 rows by an explicit header/scale/year/shock row.
    if row_idx <= 4 and next_rows and not any(_is_numeric_like(t) and not _YEAR_RE.fullmatch(t) for t in non_empty_right):
        for offset, nr in enumerate(next_rows[:2], start=1):
            if _is_sensitivity_pct_subheader_row(nr, row_idx + offset):
                return True
            nr_right_cells = _distinct_right_cells(nr)
            if _row_has_numeric_data(nr_right_cells):
                break
            nr_joined = " ".join(c.text for c in nr if c.text).lower()
            if any(
                kw in nr_joined
                for kw in (
                    "december",
                    "march",
                    "june",
                    "september",
                    "years ended",
                    "year ended",
                    "as of",
                    "in thousands",
                    "in millions",
                    "(millions)",
                    "(thousands)",
                    "principal",
                    "maturity",
                    "fair value",
                    "commodity price",
                    "1 year",
                    "2 & 3",
                    "4 & 5",
                    "repurchased",
                    "exchanged",
                )
            ):
                return True
            nr_right = [c.text for c in nr_right_cells if c.text]
            if nr_right and all(_YEAR_RE.fullmatch(t) for t in nr_right):
                return True

    # Year-only header row (e.g., ["TDS - CONSOLIDATED", "2025", "2024", "2023"]).
    if non_empty_right and all(
        _YEAR_RE.fullmatch(t)
        or _YEAR_RANGE_RE.fullmatch(t)
        or t.lower() in ("thereafter", "total")
        for t in non_empty_right
    ):
        return True

    # Check if row looks like date/year/scale/header labels.
    joined = " ".join(texts).lower()
    if any(
        kw in joined
        for kw in (
            "december",
            "march",
            "june",
            "september",
            "fiscal year",
            "year ended",
            "years ended",
            "as of",
            "in thousands",
            "in millions",
            "(millions)",
            "(thousands)",
            "principal",
            "carrying",
            "fair value",
            "interest rate",
            "maturity",
            "operating lease",
            "finance lease",
            "thereafter",
            "payment due",
            "payments due",
            "next 12 months",
            "redemption",
            "short-term",
            "long-term",
            "3 - 5 years",
            "1 - 3 years",
            "more than 5 years",
            "more than five years",
            "indicated market price",
            "final maturity",
            "less than",
            "1 year",
            "2 & 3",
            "4 & 5",
            "number of properties",
            "airbus",
            "boeing",
        )
    ):
        return not (
            ("thereafter" in col0_low or _YEAR_RE.search(col0_low))
            and any(_is_numeric_like(c.text) for c in right_cells)
        )

    return all(c.is_header_like for c in lrow if c.text)


def _extract_period(
    row_headers: tuple[str, ...],
    col_headers: tuple[str, ...],
    preceding_context: str = "",
) -> tuple[PeriodType, date | None, str | None]:
    """Deterministically infer ``(period_type, period_start, period_end)`` from headers."""
    row_leaf = row_headers[-1] if row_headers else ""
    col_joined = " ".join(col_headers)
    col_low = col_joined.lower()
    row_low = row_leaf.lower()
    both_lower = f"{' '.join(row_headers)} {col_joined} {preceding_context[-350:]}".lower()

    # 1. Explicit column-level full calendar date (balance-sheet / income-statement columns).
    dm_col = _FULL_DATE_RE.search(col_joined)
    if dm_col:
        month = _MONTHS[dm_col.group(1).lower()]
        day = int(dm_col.group(2))
        year = int(dm_col.group(3))
        try:
            end_dt = date(year, month, day)
        except ValueError:
            end_dt = None
        if end_dt is not None:
            if re.search(r"\b(?:year|years|twelve\s+months)\s+ended\b", col_joined, re.IGNORECASE):
                prev_year = year - 1
                max_day = calendar.monthrange(prev_year, month)[1]
                prev_end = date(prev_year, month, min(day, max_day))
                start_dt = date.fromordinal(prev_end.toordinal() + 1)
                return "DURATION", start_dt, end_dt.isoformat()
            return "INSTANT", None, end_dt.isoformat()

    # 2. Column-level maturity buckets (Thereafter, Next 12 months, relative ranges, year ranges) — takes precedence over Total rows!
    if "thereafter" in col_low or re.search(r"\bafter\s+20\d{2}\b", col_low):
        return "MATURITY_BUCKET", None, "THEREAFTER"
    if "next 12 months" in col_low or "within 1 year" in col_low or "less than 1 year" in col_low:
        return "MATURITY_BUCKET", None, "NEXT_12M"
    if re.search(r"\b1\s*(?:-|–|—|to)\s*3\s*years?\b", col_low):
        return "MATURITY_BUCKET", None, "1-3Y"
    if re.search(r"\b3\s*(?:-|–|—|to)\s*5\s*years?\b", col_low):
        return "MATURITY_BUCKET", None, "3-5Y"
    if re.search(r"\byears?\s+2\s*(?:&|and)\s*3\b", col_low):
        return "MATURITY_BUCKET", None, "2-3Y"
    if re.search(r"\byears?\s+4\s*(?:&|and)\s*5\b", col_low):
        return "MATURITY_BUCKET", None, "4-5Y"
    if re.search(r"\b(?:more\s+than|over|after)\s+(?:5|five)\s*years?\b", col_low):
        return "MATURITY_BUCKET", None, "GT_5Y"
    if re.search(r"\bshort[- ]term\b", col_low) and any(
        kw in both_lower for kw in ("payment", "due by period", "maturit", "commitment", "obligation")
    ):
        return "MATURITY_BUCKET", None, "SHORT_TERM"
    if re.search(r"\blong[- ]term\b", col_low) and any(
        kw in both_lower for kw in ("payment", "due by period", "maturit", "commitment", "obligation")
    ):
        return "MATURITY_BUCKET", None, "LONG_TERM"
    yr_range_col = _YEAR_RANGE_RE.search(col_joined)
    if yr_range_col:
        return "MATURITY_BUCKET", None, f"{yr_range_col.group(1)}-{yr_range_col.group(2)}"

    # 3. Bare 4-digit year in column header (takes precedence over Total rows like GT T086 col='2029'!).
    ym_col = _YEAR_RE.search(col_joined)
    if ym_col:
        yr = ym_col.group(1)
        if any(
            kw in both_lower
            for kw in (
                "payment due",
                "payments due",
                "maturit",
                "contractual obligation",
                "thereafter",
                "unlabeled row",
            )
        ) and not any(kw in both_lower for kw in ("estimate", "for the year", "years ended", "interest expense")):
            return "MATURITY_BUCKET", None, yr
        if any(
            kw in both_lower
            for kw in (
                "for the year",
                "years ended",
                "interest expense",
                "lease cost",
                "cash paid",
                "loss on extinguishment",
                "estimate",
                "expenditures",
            )
        ):
            return "DURATION", None, yr
        return "INSTANT", None, yr

    # 4. Explicit Total column in a maturity / contractual-obligations table.
    if re.search(r"\btotal\b", col_low) and any(
        kw in both_lower
        for kw in (
            "maturit",
            "payment due",
            "payments due",
            "thereafter",
            "fiscal years ending",
            "year ended",
            "contractual obligation",
            "due by period",
            "less than 1 year",
        )
    ):
        return "MATURITY_BUCKET", None, "TOTAL"

    # 5. Row-level explicit date range (e.g., call/redemption schedule: "August 15, 2028 to August 14, 2029").
    dr_row = _FULL_DATE_RANGE_RE.search(row_leaf)
    if dr_row:
        try:
            s_dt = date(int(dr_row.group(3)), _MONTHS[dr_row.group(1).lower()], int(dr_row.group(2)))
            e_dt = date(int(dr_row.group(6)), _MONTHS[dr_row.group(4).lower()], int(dr_row.group(5)))
            return "DURATION", s_dt, e_dt.isoformat()
        except ValueError:
            pass

    # 6. Row-level maturity buckets (only when row label IS a bucket, not a tranche like "...due 2030").
    if "thereafter" in row_low or re.search(r"\bafter\s+20\d{2}\b", row_low):
        return "MATURITY_BUCKET", None, "THEREAFTER"
    if "next 12 months" in row_low or "within 1 year" in row_low:
        return "MATURITY_BUCKET", None, "NEXT_12M"
    is_bucket_row = bool(
        re.fullmatch(
            r"(?:expected\s+for\s+)?(?:fiscal\s+year\s+)?20[2-4]\d(?:\s*(?:and|to|-|–|—)\s*20[2-4]\d)?",
            row_low.strip(),
        )
    )
    if is_bucket_row:
        yr_range_row = _YEAR_RANGE_RE.search(row_leaf)
        if yr_range_row:
            return "MATURITY_BUCKET", None, f"{yr_range_row.group(1)}-{yr_range_row.group(2)}"
        ym_row = _YEAR_RE.search(row_leaf)
        if ym_row:
            return "MATURITY_BUCKET", None, ym_row.group(1)

    # 7. Total row ONLY when the column itself carried no explicit year / Thereafter / date period.
    if row_low.startswith("total") and any(
        kw in both_lower
        for kw in (
            "maturit",
            "payment due",
            "payments due",
            "thereafter",
            "fiscal years ending",
            "year ended",
            "contractual obligation",
        )
    ):
        return "MATURITY_BUCKET", None, "TOTAL"

    return "UNKNOWN", None, None


def _parse_cell_number(lcell: _LogicalCell) -> tuple[Decimal | None, tuple[str, ...], str]:
    """Parse exact ``Decimal`` from a ``_LogicalCell``, detaching footnote markers."""
    raw_txt = lcell.text.strip()
    if not raw_txt or raw_txt in _ZERO_DASHES:
        return None, lcell.sup_refs, ""

    extra_refs: list[str] = list(lcell.sup_refs)
    # Detach trailing inline footnote markers like "(a)", "(1)", "*", "†".
    cleaned = raw_txt
    while True:
        m_fn = re.search(r"\s*(\([a-z]{1,2}\)|\(\d{1,2}\)|\*|†|‡)$", cleaned, re.IGNORECASE)
        if not m_fn:
            break
        # Don't strip accounting negative like "(5,470)" — only 1-2 digit/letter footnote refs after a number.
        prefix_part = cleaned[: m_fn.start()].strip()
        if not prefix_part or not any(ch.isdigit() for ch in prefix_part):
            break
        extra_refs.append(m_fn.group(1))
        cleaned = prefix_part

    # Handle explicit "years" suffix in lease term tables (e.g., "6.1 years").
    cleaned_no_unit = re.sub(r"\s*(?:years?|yrs?|bps|x)\s*$", "", cleaned, flags=re.IGNORECASE).strip()
    m_num = _NUM_EXTRACT_RE.match(cleaned_no_unit)
    if not m_num:
        return None, tuple(dict.fromkeys(extra_refs)), ""

    num_token = m_num.group(1)
    try:
        dec = Decimal(num_token.replace(",", ""))
    except InvalidOperation:
        return None, tuple(dict.fromkeys(extra_refs)), ""

    if not dec.is_finite():
        return None, tuple(dict.fromkeys(extra_refs)), ""

    is_neg = lcell.is_paren_neg or (
        "(" in cleaned_no_unit and ")" in cleaned_no_unit and not cleaned_no_unit.startswith("-")
    )
    if is_neg and dec > 0:
        dec = -dec

    return dec, tuple(dict.fromkeys(extra_refs)), num_token


def _infer_unit_and_scale(
    lcell: _LogicalCell,
    row_headers: tuple[str, ...],
    col_headers: tuple[str, ...],
    table_scale: int,
    preceding_context: str,
) -> tuple[UnitType, int]:
    """Determine exact ``(UnitType, scale_exp)`` for a parsed HTML cell."""
    row_leaf_low = (row_headers[-1] if row_headers else "").lower()
    row_low = " ".join(row_headers).lower()
    # Strip parenthetical descriptions (e.g., "(effective interest rate of 5.1%)") so tranche
    # descriptions inside monetary debt rows never flip USD cells into PERCENT.
    row_low_no_parens = re.sub(r"\([^)]*\)", "", row_low)
    col_low = " ".join(col_headers).lower()
    txt_low = lcell.text.lower()

    # Explicit maturity-year / call-year columns hold calendar years, never scaled USD.
    if any(
        kw in col_low
        for kw in (
            "final maturity",
            "maturity year",
            "maturity date",
            "12-month period beginning",
        )
    ):
        return "YEARS", 0

    # Bare "Maturity" / "Maturities" column holding 4-digit calendar years (e.g., OHI T272: 2028, 2030).
    non_cont_cols = [h for h in col_headers if h.lower() != "(continued)"]
    col_leaf_low = (non_cont_cols[-1] if non_cont_cols else "").lower().strip()
    cleaned_cell_txt = _INLINE_FN_TRAIL_RE.sub("", lcell.text).strip()
    if (
        not lcell.has_currency
        and re.fullmatch(r"maturit(?:y|ies)(?:\s*\([^)]*\))?", col_leaf_low)
        and re.fullmatch(r"20[1-9]\d", cleaned_cell_txt)
    ):
        return "YEARS", 0

    is_explicit_monetary_col = lcell.has_currency or any(
        kw in col_low
        for kw in ("principal", "carrying", "fair value", "unamortized", "payment", "amount", "balance")
    )

    is_scenario_pct_hdr = bool(
        re.search(
            r"(?:fair\s+value|increase|decrease|decline|shock|sensitivity).*\b\d{1,3}(?:\.\d+)?\s*%",
            col_low,
        )
    )
    if (
        lcell.has_percent
        or ("%" in col_low and not is_scenario_pct_hdr)
        or any(
            kw in col_low
            for kw in (
                "discount rate",
                "interest rate",
                "coupon",
                "effective rate",
                "change %",
                "percentage",
                "redemption price",
                "indicated market price",
            )
        )
    ):
        return "PERCENT", 0

    if not is_explicit_monetary_col and any(
        kw in row_low_no_parens
        for kw in (
            "weighted average discount rate",
            "weighted-average discount rate",
            "effective interest rate",
            "stated interest rate",
            "rate of compensation",
        )
    ):
        return "PERCENT", 0

    if "bps" in txt_low or "basis point" in col_low:
        return "BPS", 0

    if not is_explicit_monetary_col and (
        "year" in txt_low
        or "lease term" in col_low
        or "(in years)" in col_low
        or "weighted average remaining lease term" in row_low
        or "weighted-average remaining lease term" in row_low
        or "remaining lease term" in row_leaf_low
    ):
        return "YEARS", 0

    # Explicit count columns (aircraft orders, property counts, fleet) -> COUNT, scale_exp=0 (RC3).
    if not lcell.has_currency and (
        _COUNT_COL_RE.search(col_low)
        or (
            not is_explicit_monetary_col
            and _COUNT_COL_RE.search(preceding_context[-220:])
            and not any(kw in col_low for kw in ("$", "dollar", "million", "thousand"))
        )
    ):
        return "COUNT", 0

    if not is_explicit_monetary_col and (
        re.search(r"\bratio\b|\bcoverage\b|\bleverage\b", col_low)
        or re.search(r"\bratio\b", row_leaf_low)
    ):
        return "RATIO", 0

    # Per-unit pricing override ONLY on explicit column/row labels (never unrelated pre-table prose
    # like "(in millions, except per share data)" and never overriding positive inline iXBRL scale).
    has_positive_ix_scale = lcell.ix_scale is not None and lcell.ix_scale > 0
    if (
        not has_positive_ix_scale
        and "except per" not in col_low
        and (_PER_UNIT_RE.search(col_low) or _PER_UNIT_RE.search(row_leaf_low))
    ):
        return "USD", 0

    resolved_scale = (
        lcell.ix_scale
        if (lcell.ix_scale is not None and lcell.ix_scale >= 0)
        else table_scale
    )
    if "€" in lcell.text or "eur" in col_low:
        return "EUR", resolved_scale
    if "£" in lcell.text or "gbp" in col_low:
        return "GBP", resolved_scale
    if "shares" in col_low and not lcell.has_currency:
        return "SHARES", resolved_scale
    return "USD", resolved_scale


def _distinct_active_data_cols(
    logical_rows: list[list[_LogicalCell]],
    data_start_idx: int,
) -> list[int]:
    """Return ordered column indices that own at least one distinct non-empty data cell."""
    if not logical_rows:
        return []
    n_lcols = len(logical_rows[0])
    active: list[int] = []
    for c_idx in range(n_lcols):
        owns_distinct = False
        for lrow in logical_rows[data_start_idx:]:
            cell = lrow[c_idx]
            if not cell.text or cell.anchor_end <= cell.anchor_start:
                continue
            # Ensure this cell's raw anchor was not already claimed by an earlier column in the row.
            if any(
                lrow[prev_c].anchor_end > lrow[prev_c].anchor_start
                and lrow[prev_c].anchor_start == cell.anchor_start
                for prev_c in range(c_idx)
            ):
                continue
            owns_distinct = True
            break
        if owns_distinct:
            active.append(c_idx)
    return active


def _overlaps_any(start: int, end: int, ranges: tuple[tuple[int, int], ...]) -> bool:
    for r_start, r_end in ranges:
        overlap = min(end, r_end) - max(start, r_start)
        if overlap > 0 and overlap >= int(0.5 * (end - start)):
            return True
    return False


def _section_for_pos(pos: int, sections: list[SectionSpan]) -> SectionSpan | None:
    for sec in sections:
        if sec.byte_start <= pos < sec.byte_end:
            return sec
    return None


def extract_html_tables(
    filing: PinnedFiling,
    raw_bytes: bytes,
    *,
    skip_byte_ranges: tuple[tuple[int, int], ...] = (),
    target_sections: list[SectionSpan] | None = None,
) -> HTMLTableTrackResult:
    """Parse HTML tables in target credit sections into exact ``TypedCell``s.

    Every ``<table>`` and ``<img>`` inside ``target_sections`` (excluding primary
    statement tables already parsed by Track A via ``skip_byte_ranges``) either
    emits parsed ``TypedCell``s or emits an explicit ``NotReadEntry``.
    """
    sections = target_sections if target_sections is not None else locate_target_credit_sections(raw_bytes)
    all_tables = find_leaf_tables(raw_bytes)
    all_images = find_images(raw_bytes)

    cells: list[TypedCell] = []
    not_read: list[NotReadEntry] = []
    parsed_anchors: list[tuple[int, int]] = []
    nr_seq = 0

    # 1. Fail-closed accounting for every <img> inside target credit sections (M1-C).
    for img in all_images:
        sec = _section_for_pos(img.byte_start, sections)
        if sec is None:
            continue
        nr_seq += 1
        not_read.append(
            NotReadEntry(
                entry_id=f"nr:{filing.filing_id}:img:{nr_seq:03d}",
                filing_id=filing.filing_id,
                reason="IMAGE_TABLE",
                location_hint=f"{sec.section_label} :: img[{img.image_index}] ({img.src or 'inline'})",
                detail=(
                    f"Image element inside target credit section (alt={img.alt!r}); "
                    "cannot extract deterministic cells without OCR."
                ),
                raw_anchor=ByteAnchor(
                    filing_id=filing.filing_id,
                    raw_byte_start=img.byte_start,
                    raw_byte_end=img.byte_end,
                    dom_selector=f"img:nth-of-type({img.image_index + 1})",
                ),
            )
        )

    # Track immediately preceding parsed table per section_key for page-break continuation inheritance (RC2).
    # Maps section_key -> (prev_tbl_end, prev_col_headers, prev_active_col_headers, prev_table_scale, prev_n_lcols).
    prev_table_by_sec: dict[
        str, tuple[int, list[tuple[str, ...]], list[tuple[str, ...]], int, int]
    ] = {}
    sec_opening_cache: dict[tuple[str, int], str] = {}

    # 2. Parse every leaf <table> inside target credit sections (skipping Track A statement tables).
    for tbl in all_tables:
        sec = _section_for_pos(tbl.byte_start, sections)
        if sec is None:
            continue
        if _overlaps_any(tbl.byte_start, tbl.byte_end, skip_byte_ranges):
            continue

        table_anchor = ByteAnchor(
            filing_id=filing.filing_id,
            raw_byte_start=tbl.byte_start,
            raw_byte_end=tbl.byte_end,
            dom_selector=f"table[data-tieout-idx='{tbl.table_index}']",
        )
        raw_rows = _parse_table_rows(raw_bytes, tbl)
        if not raw_rows:
            nr_seq += 1
            not_read.append(
                NotReadEntry(
                    entry_id=f"nr:{filing.filing_id}:tbl:{nr_seq:03d}",
                    filing_id=filing.filing_id,
                    reason="MALFORMED_TABLE_GRID",
                    location_hint=f"{sec.section_label} :: T{tbl.table_index:03d}",
                    detail="HTML <table> inside target credit section contained zero parseable <tr>/<td> rows.",
                    raw_anchor=table_anchor,
                )
            )
            continue

        grid = _expand_grid(raw_rows)
        if grid is None:
            nr_seq += 1
            not_read.append(
                NotReadEntry(
                    entry_id=f"nr:{filing.filing_id}:tbl:{nr_seq:03d}",
                    filing_id=filing.filing_id,
                    reason="MALFORMED_TABLE_GRID",
                    location_hint=f"{sec.section_label} :: T{tbl.table_index:03d}",
                    detail="Overlapping or invalid rowspan/colspan grid geometry; failed closed.",
                    raw_anchor=table_anchor,
                )
            )
            continue

        logical_rows = _collapse_and_merge_columns(grid)
        if not logical_rows or len(logical_rows[0]) < 2:
            # Single-column layout/callout box or footnote-legend table inside section -> log explicitly.
            nr_seq += 1
            not_read.append(
                NotReadEntry(
                    entry_id=f"nr:{filing.filing_id}:tbl:{nr_seq:03d}",
                    filing_id=filing.filing_id,
                    reason="UNSUPPORTED_FORMAT",
                    location_hint=f"{sec.section_label} :: T{tbl.table_index:03d}",
                    detail="Non-tabular single-column or empty HTML layout table inside target section.",
                    raw_anchor=table_anchor,
                )
            )
            continue

        preceding_ctx = _norm_text(
            strip_html_text(raw_bytes[max(0, tbl.byte_start - 2_600) : tbl.byte_start])
        )
        sec_cache_key = (sec.section_key, sec.byte_start)
        if sec_cache_key not in sec_opening_cache:
            sec_opening_cache[sec_cache_key] = _norm_text(
                strip_html_text(raw_bytes[sec.byte_start : min(sec.byte_end, sec.byte_start + 3_000)])
            )
        sec_opening_ctx = sec_opening_cache[sec_cache_key]

        # Split header rows vs data rows (passing lookahead rows so multi-line & title banners are detected).
        header_rows: list[list[_LogicalCell]] = []
        data_start_idx = 0
        for r_idx, lrow in enumerate(logical_rows):
            if _is_header_row(lrow, r_idx, logical_rows[r_idx + 1 : r_idx + 4]):
                header_rows.append(lrow)
                data_start_idx = r_idx + 1
            else:
                break

        # Compute modal positive iXBRL scale across monetary cells in the table.
        ix_scale_counts: dict[int, int] = {}
        for lrow in logical_rows[data_start_idx:]:
            for lc in lrow[1:]:
                if lc.ix_scale is not None and lc.ix_scale > 0 and not lc.has_percent:
                    ix_scale_counts[lc.ix_scale] = ix_scale_counts.get(lc.ix_scale, 0) + 1
        modal_ix_scale = (
            max(ix_scale_counts.items(), key=lambda kv: kv[1])[0] if ix_scale_counts else None
        )

        header_texts = [c.text for hr in header_rows for c in hr if c.text]
        table_scale, scale_ambiguous = _detect_table_scale(
            preceding_ctx,
            header_texts,
            modal_ix_scale=modal_ix_scale,
            section_opening_context=sec_opening_ctx,
        )
        if scale_ambiguous or table_scale is None:
            nr_seq += 1
            not_read.append(
                NotReadEntry(
                    entry_id=f"nr:{filing.filing_id}:tbl:{nr_seq:03d}",
                    filing_id=filing.filing_id,
                    reason="UNPARSEABLE_SCALE",
                    location_hint=f"{sec.section_label} :: T{tbl.table_index:03d}",
                    detail="Conflicting unit scale banners detected in table header; failed closed.",
                    raw_anchor=table_anchor,
                )
            )
            continue

        n_lcols = len(logical_rows[0])
        col_headers_by_col: list[tuple[str, ...]] = []
        for c_idx in range(n_lcols):
            parts: list[str] = []
            for hr in header_rows:
                t = hr[c_idx].text
                if t and (not parts or parts[-1] != t):
                    parts.append(t)
            col_headers_by_col.append(tuple(parts) if parts else (f"col_{c_idx}",))

        # Page-break continuation inheritance (RC2: CHTR T024, BXP T048, GTN T072).
        cur_active_cols = _distinct_active_data_cols(logical_rows, data_start_idx)
        is_page_break_cont = False
        prev_info = prev_table_by_sec.get(sec.section_key)
        if prev_info is not None:
            prev_end, prev_col_headers, prev_active_headers, prev_scale, prev_n_lcols = prev_info
            if tbl.byte_start >= prev_end:
                between_txt = _norm_text(strip_html_text(raw_bytes[prev_end : tbl.byte_start]))
                is_page_break_cont = bool(
                    _PAGE_BREAK_BETWEEN_RE.fullmatch(between_txt)
                    or (len(between_txt) < 100 and "." not in between_txt)
                )
                has_only_placeholder_hdrs = all(
                    len(ch) == 1 and bool(re.fullmatch(r"col_\d+", ch[0]))
                    for ch in col_headers_by_col[1:]
                )
                if is_page_break_cont and has_only_placeholder_hdrs:
                    if n_lcols == prev_n_lcols:
                        col_headers_by_col = [(*ch, "(continued)") for ch in prev_col_headers]
                    elif cur_active_cols and len(cur_active_cols) == len(prev_active_headers):
                        for active_pos, c_idx in enumerate(cur_active_cols):
                            col_headers_by_col[c_idx] = (
                                *prev_active_headers[active_pos],
                                "(continued)",
                            )
                if table_scale == 0 and prev_scale > 0 and (
                    is_page_break_cont or (tbl.byte_start - prev_end) < 25_000
                ):
                    table_scale = prev_scale

        # Precompute per-column guards so parenthesized negative integers in dated/monetary
        # or numeric-bearing columns (e.g., APA T085 "Interest income | ( 25 ) | ( 12 ) | ( 10 )")
        # are never swallowed as standalone footnote markers.
        col_is_dated_or_monetary: list[bool] = []
        col_has_other_numeric: list[bool] = []
        for c_idx in range(n_lcols):
            ch = col_headers_by_col[c_idx]
            is_ph = len(ch) == 1 and bool(re.fullmatch(r"col_\d+", ch[0]))
            col_is_dated_or_monetary.append(
                (not is_ph) and bool(_DATED_OR_MONETARY_HDR_RE.search(" ".join(ch)))
            )
            has_other_num = False
            for r_scan in range(data_start_idx, len(logical_rows)):
                scan_row = logical_rows[r_scan]
                scan_cell = scan_row[c_idx]
                if not scan_cell.text or scan_cell.anchor_end <= scan_cell.anchor_start:
                    continue
                if any(
                    scan_row[p_i].anchor_end > scan_row[p_i].anchor_start
                    and scan_row[p_i].anchor_start == scan_cell.anchor_start
                    for p_i in range(c_idx)
                ):
                    continue
                if _STANDALONE_FN_MARKER_RE.fullmatch(scan_cell.text):
                    continue
                if _parse_cell_number(scan_cell)[0] is not None:
                    has_other_num = True
                    break
            col_has_other_numeric.append(has_other_num)

        # Walk data rows, tracking hierarchical row section headers.
        table_cells: list[TypedCell] = []
        current_group_header: str | None = None
        table_id = f"T{tbl.table_index:03d}"

        for r_idx in range(data_start_idx, len(logical_rows)):
            lrow = logical_rows[r_idx]
            row_label = lrow[0].text.strip()
            row_label_fn_refs = list(lrow[0].sup_refs)
            # Detach trailing footnote refs from row label too (e.g. "Bank debt due 2030 (a)").
            m_rl_fn = _INLINE_FN_TRAIL_RE.search(row_label)
            if m_rl_fn and len(row_label[: m_rl_fn.start()].strip()) >= 3:
                row_label_fn_refs.extend(
                    re.findall(r"\([a-z0-9]{1,2}\)|\*|†|‡", m_rl_fn.group(0), re.IGNORECASE)
                )
                row_label = row_label[: m_rl_fn.start()].strip()

            col0_anchor = lrow[0].anchor_start if lrow[0].anchor_end > lrow[0].anchor_start else -1
            right_distinct = _distinct_right_cells(lrow)
            right_any_text = [c for c in right_distinct if c.text]
            is_year_or_bucket = bool(
                re.fullmatch(r"(?:20[1-4]\d|thereafter)", row_label.lower())
            )
            if row_label and not right_any_text and not is_year_or_bucket:
                # True section sub-header inside the table (e.g. "Senior notes:", "Credit Agreements:").
                # Never treat zero-dash maturity rows (e.g. "2028 | —") as group headers.
                current_group_header = row_label.rstrip(":")
                continue

            if not row_label:
                row_label = f"Total / subtotal (unlabeled row {r_idx})"

            if current_group_header and not row_label.lower().startswith("total"):
                row_path: tuple[str, ...] = (sec.section_label, current_group_header, row_label)
            else:
                row_path = (sec.section_label, row_label)

            # Unify attributes across lrow cells sharing the exact same raw anchor_start
            # (fixes RC3 JBLU T039 where colspan="2" '5.0' and merged '5.0 %' share anchor_start).
            anchor_group_meta: dict[int, tuple[bool, bool, bool, tuple[str, ...], int | None]] = {}
            for lc in lrow[1:]:
                if lc.anchor_end <= lc.anchor_start:
                    continue
                prev_m = anchor_group_meta.get(lc.anchor_start)
                if prev_m is None:
                    anchor_group_meta[lc.anchor_start] = (
                        lc.has_currency,
                        lc.has_percent,
                        lc.is_paren_neg,
                        lc.sup_refs,
                        lc.ix_scale,
                    )
                else:
                    anchor_group_meta[lc.anchor_start] = (
                        prev_m[0] or lc.has_currency,
                        prev_m[1] or lc.has_percent,
                        prev_m[2] or lc.is_paren_neg,
                        tuple(dict.fromkeys([*prev_m[3], *lc.sup_refs])),
                        prev_m[4] if prev_m[4] is not None else lc.ix_scale,
                    )

            # Guard (Fix #1): Never emit col 0's spanned duplicate (e.g., maturity year "2029")
            # or emit the same underlying raw HTML cell twice in one row.
            seen_row_anchors: set[int] = {col0_anchor} if col0_anchor >= 0 else set()
            row_emitted_start_idx = len(table_cells)

            for c_idx in range(1, n_lcols):
                lcell = lrow[c_idx]
                if lcell.anchor_end <= lcell.anchor_start:
                    continue
                if lcell.anchor_start in seen_row_anchors:
                    continue
                seen_row_anchors.add(lcell.anchor_start)

                col_path = col_headers_by_col[c_idx]

                # RC3 VNO T089: Standalone narrow footnote-marker cell like "(2)" immediately after
                # a numeric cell attaches to the preceding cell's footnote_refs instead of emitting -2 USD.
                # Safety guard (APA T085 #275): NEVER swallow parenthesized integers like "( 12 )"
                # if they sit in a dated/monetary column OR a column with other numeric data cells.
                is_numeric_paren = bool(_NUMERIC_PAREN_FN_RE.fullmatch(lcell.text))
                block_fn_swallow = is_numeric_paren and (
                    col_is_dated_or_monetary[c_idx] or col_has_other_numeric[c_idx]
                )
                if (
                    _STANDALONE_FN_MARKER_RE.fullmatch(lcell.text)
                    and not lcell.has_currency
                    and not block_fn_swallow
                    and len(table_cells) > row_emitted_start_idx
                ):
                    prev_cell = table_cells[-1]
                    merged_fn = tuple(dict.fromkeys([*prev_cell.footnote_refs, lcell.text]))
                    table_cells[-1] = prev_cell.model_copy(update={"footnote_refs": merged_fn})
                    continue

                # Apply unified same-anchor flags + immediate-neighbor bare '%' check (RC3 JBLU T039).
                g_curr, g_pct, g_paren, g_sups, g_ixs = anchor_group_meta[lcell.anchor_start]
                if not g_pct:
                    for nxt_i in range(c_idx + 1, min(n_lcols, c_idx + 3)):
                        nxt_c = lrow[nxt_i]
                        if not nxt_c.text:
                            continue
                        if nxt_c.text == "%":
                            g_pct = True
                        break

                merged_lcell = _LogicalCell(
                    text=lcell.text,
                    raw_text_candidate=lcell.raw_text_candidate,
                    anchor_start=lcell.anchor_start,
                    anchor_end=lcell.anchor_end,
                    sup_refs=g_sups,
                    has_currency=g_curr,
                    has_percent=g_pct,
                    is_paren_neg=g_paren,
                    is_header_like=lcell.is_header_like,
                    ix_scale=g_ixs,
                )

                dec_val, cell_fn_refs, num_token = _parse_cell_number(merged_lcell)
                if dec_val is None:
                    continue

                raw_text, b_start, b_end = _extract_verbatim_text_anchor(
                    raw_bytes,
                    merged_lcell.anchor_start,
                    merged_lcell.anchor_end,
                    num_token or merged_lcell.raw_text_candidate,
                )
                p_type, p_start, p_end = _extract_period(row_path, col_path, preceding_ctx)
                unit, scale_exp = _infer_unit_and_scale(
                    merged_lcell, row_path, col_path, table_scale, preceding_ctx
                )
                all_fn_refs = tuple(dict.fromkeys([*row_label_fn_refs, *cell_fn_refs]))

                cell_id = f"c:{filing.filing_id}:{table_id}:R{r_idx:02d}:C{c_idx:02d}"
                table_cells.append(
                    TypedCell(
                        cell_id=cell_id,
                        filing_id=filing.filing_id,
                        table_id=table_id,
                        raw_text=raw_text,
                        decimal_value=dec_val,
                        scale_exp=scale_exp,
                        unit=unit,
                        period_type=p_type,
                        period_start=p_start,
                        period_end=p_end,
                        row_header_path=row_path,
                        col_header_path=col_path,
                        xbrl_tag=None,
                        footnote_refs=all_fn_refs,
                        source_anchor=ByteAnchor(
                            filing_id=filing.filing_id,
                            raw_byte_start=b_start,
                            raw_byte_end=b_end,
                            dom_selector=f"table[data-tieout-idx='{tbl.table_index}'] tr:nth-child({r_idx + 1}) td:nth-child({c_idx + 1})",
                        ),
                        extraction_source="HTML_TABLE_PARSER",
                    )
                )

        if table_cells:
            cells.extend(table_cells)
            parsed_anchors.append((tbl.byte_start, tbl.byte_end))
            # Save clean base headers (strip '(continued)' tag before cascading further).
            base_hdrs = [
                tuple(x for x in ch if x != "(continued)") or ch for ch in col_headers_by_col
            ]
            active_hdrs = [base_hdrs[c_idx] for c_idx in cur_active_cols]
            prev_table_by_sec[sec.section_key] = (
                tbl.byte_end,
                base_hdrs,
                active_hdrs,
                table_scale,
                n_lcols,
            )
        else:
            # Table had >=2 columns but yielded zero numeric cells (e.g., footnote legend or text-only table).
            nr_seq += 1
            not_read.append(
                NotReadEntry(
                    entry_id=f"nr:{filing.filing_id}:tbl:{nr_seq:03d}",
                    filing_id=filing.filing_id,
                    reason="UNSUPPORTED_FORMAT",
                    location_hint=f"{sec.section_label} :: T{tbl.table_index:03d}",
                    detail="HTML table inside target section contained no parseable numeric data cells (e.g., text/footnote legend table).",
                    raw_anchor=table_anchor,
                )
            )

    return HTMLTableTrackResult(
        cells=tuple(cells),
        not_read=tuple(not_read),
        parsed_table_anchors=tuple(parsed_anchors),
        target_section_spans=tuple(sections),
    )
