"""Track A: iXBRL fact and primary-statement extraction via ``edgartools`` (MIT).

Architecture Lock #5: Track A delegates standard iXBRL primary-statement
resolution and DEI metadata to ``edgartools`` (loaded strictly offline from the
pinned accession's cached ``xbrl/`` directory), while a deterministic raw-byte
bridge maps every extracted ``ix:nonFraction`` fact back to its exact
``[raw_byte_start, raw_byte_end]`` in the untouched EDGAR HTML bytes.

All numeric values are parsed as exact ``Decimal`` directly from the raw iXBRL
tag text, ``scale``, and ``sign`` attributes (never IEEE-754 ``float``).
"""

from __future__ import annotations

import html as html_lib
import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from edgar.xbrl import XBRL

from tieout.ledger.sections import find_leaf_tables
from tieout.schemas import (
    ByteAnchor,
    NotReadEntry,
    PeriodType,
    PinnedFiling,
    TypedCell,
    UnitType,
)

_IX_HIDDEN_RE = re.compile(rb"<ix:hidden\b[^>]*>[\s\S]*?</ix:hidden>", re.IGNORECASE)
_IX_NONFRAC_TAG_RE = re.compile(rb"</?ix:nonFraction\b[^>]*>", re.IGNORECASE)
_ATTR_RE = re.compile(rb"""([A-Za-z_][\w:.-]*)\s*=\s*(?:"([^"]*)"|'([^']*)')""")
_TAG_STRIP_RE = re.compile(rb"<[^>]+>")
_LEAF_TEXT_RE = re.compile(rb">([^<>]+)<")

_STATEMENT_SPECS: tuple[tuple[str, str, str], ...] = (
    ("balance_sheet", "BS", "Consolidated Balance Sheet"),
    ("income_statement", "IS", "Consolidated Statement of Operations"),
    ("cash_flow_statement", "CF", "Consolidated Statement of Cash Flows"),
)

_ZERO_DASH_TEXTS = frozenset({"-", "—", "–", "&#8212;", "&mdash;", "&ndash;"})


@dataclass(frozen=True)
class RawIXFactOccurrence:
    """One raw-byte occurrence of an ``<ix:nonFraction>`` tag in the untouched HTML."""

    fact_id: str | None
    name: str
    context_ref: str
    unit_ref: str | None
    scale_exp: int
    sign: str | None
    ix_format: str | None
    is_nil: bool
    is_hidden: bool
    raw_text: str
    raw_byte_start: int
    raw_byte_end: int
    tag_byte_start: int
    tag_byte_end: int


@dataclass(frozen=True)
class IXBRLTrackResult:
    """Output of Track A iXBRL extraction for a single pinned filing."""

    cells: tuple[TypedCell, ...]
    issuer_aliases: tuple[str, ...]
    not_read: tuple[NotReadEntry, ...]
    covered_byte_ranges: tuple[tuple[int, int], ...] = ()


def _parse_attrs(attr_bytes: bytes) -> dict[str, str]:
    attrs: dict[str, str] = {}
    for m in _ATTR_RE.finditer(attr_bytes):
        key = m.group(1).decode("ascii", errors="ignore")
        val_b = m.group(2) if m.group(2) is not None else m.group(3)
        attrs[key] = html_lib.unescape(val_b.decode("utf-8", errors="replace"))
    return attrs


def _extract_verbatim_inner_span(
    raw_bytes: bytes,
    inner_start: int,
    inner_end: int,
    tag_start: int,
    tag_end: int,
) -> tuple[str, int, int]:
    """Return ``(raw_text, byte_start, byte_end)`` where ``raw_text`` is verbatim in slice.

    Handles both flat ``<ix:nonFraction>204</ix:nonFraction>`` and nested
    formatting wrappers like ``<ix:nonFraction><span>204</span></ix:nonFraction>``.
    """
    inner_bytes = raw_bytes[inner_start:inner_end]
    if b"<" not in inner_bytes:
        decoded = inner_bytes.decode("utf-8", errors="replace")
        stripped = decoded.strip()
        if stripped:
            rel_idx = decoded.find(stripped)
            b_start = inner_start + len(decoded[:rel_idx].encode("utf-8"))
            b_end = b_start + len(stripped.encode("utf-8"))
            if raw_bytes[b_start:b_end].decode("utf-8", errors="replace") == stripped:
                return stripped, b_start, b_end
        if inner_end > inner_start:
            return decoded, inner_start, inner_end
        return "", tag_start, tag_end

    # Nested markup inside <ix:nonFraction>: locate first non-whitespace text node verbatim.
    wrapped = b">" + inner_bytes + b"<"
    for m in _LEAF_TEXT_RE.finditer(wrapped):
        seg_bytes = m.group(1)
        seg_str = seg_bytes.decode("utf-8", errors="replace")
        stripped = seg_str.strip()
        if stripped:
            # m.start(1) is offset into `wrapped` which has a 1-byte leading b">".
            rel_byte_base = inner_start + (m.start(1) - 1)
            rel_char = seg_str.find(stripped)
            b_start = rel_byte_base + len(seg_str[:rel_char].encode("utf-8"))
            b_end = b_start + len(stripped.encode("utf-8"))
            if raw_bytes[b_start:b_end].decode("utf-8", errors="replace") == stripped:
                return stripped, b_start, b_end

    # Fallback: full inner bytes as raw_text (guaranteed verbatim).
    fallback_text = inner_bytes.decode("utf-8", errors="replace").strip()
    if fallback_text:
        return fallback_text, inner_start, inner_end
    return "", tag_start, tag_end


def index_raw_ixbrl_facts(raw_bytes: bytes) -> list[RawIXFactOccurrence]:
    """Scan untouched EDGAR HTML bytes for every ``<ix:nonFraction>`` occurrence.

    Uses a nesting stack so nested ``<ix:nonFraction>`` wrappers (common when
    Basic/Diluted EPS or dual-tagged revenue lines share one displayed number)
    both resolve cleanly to exact verbatim raw byte spans.
    """
    hidden_ranges = [(m.start(), m.end()) for m in _IX_HIDDEN_RE.finditer(raw_bytes)]

    def _in_hidden(pos: int) -> bool:
        return any(h_start <= pos < h_end for h_start, h_end in hidden_ranges)

    stack: list[tuple[int, int, bytes]] = []  # (tag_start, inner_start, open_tag_bytes)
    occurrences: list[RawIXFactOccurrence] = []

    for m in _IX_NONFRAC_TAG_RE.finditer(raw_bytes):
        tok = m.group(0)
        if tok[:2].lower() == b"</":
            if not stack:
                continue
            tag_start, inner_start, open_tok = stack.pop()
            inner_end = m.start()
            tag_end = m.end()
            # Extract attribute bytes between `<ix:nonFraction` and `>`.
            attr_bytes = open_tok[15:-1] if len(open_tok) > 16 else b""
            attrs = _parse_attrs(attr_bytes)
            name = attrs.get("name", "").strip()
            context_ref = attrs.get("contextRef", "").strip()
            if not name or not context_ref:
                continue

            scale_raw = attrs.get("scale", "0").strip()
            try:
                scale_exp = int(scale_raw) if scale_raw else 0
            except ValueError:
                scale_exp = 0

            is_nil = attrs.get("xsi:nil", "").lower() == "true"
            raw_text, b_start, b_end = _extract_verbatim_inner_span(
                raw_bytes,
                inner_start,
                inner_end,
                tag_start,
                tag_end,
            )
            occurrences.append(
                RawIXFactOccurrence(
                    fact_id=attrs.get("id"),
                    name=name,
                    context_ref=context_ref,
                    unit_ref=attrs.get("unitRef"),
                    scale_exp=scale_exp,
                    sign=attrs.get("sign"),
                    ix_format=attrs.get("format"),
                    is_nil=is_nil,
                    is_hidden=_in_hidden(tag_start),
                    raw_text=raw_text,
                    raw_byte_start=b_start,
                    raw_byte_end=b_end,
                    tag_byte_start=tag_start,
                    tag_byte_end=tag_end,
                )
            )
        else:
            if tok.rstrip().endswith(b"/>"):
                continue
            stack.append((m.start(), m.end(), tok))

    occurrences.sort(key=lambda o: o.tag_byte_start)
    return occurrences


def _parse_ix_decimal(occ: RawIXFactOccurrence) -> Decimal | None:
    """Parse exact ``Decimal`` directly from raw iXBRL text, format, and sign."""
    if occ.is_nil:
        return None

    text_unescaped = html_lib.unescape(occ.raw_text).strip()
    fmt = (occ.ix_format or "").lower()
    if "zerodash" in fmt or text_unescaped in _ZERO_DASH_TEXTS:
        return Decimal(0)

    # Strip tags if fallback returned inner markup, then clean formatting punctuation.
    cleaned = re.sub(r"<[^>]+>", "", text_unescaped).strip()
    cleaned = cleaned.replace(",", "").replace("$", "").replace("\u00a0", "").replace(" ", "")
    cleaned = cleaned.replace("%", "")
    is_paren_neg = cleaned.startswith("(") and cleaned.endswith(")")
    if is_paren_neg:
        cleaned = cleaned[1:-1].strip()

    if not cleaned or cleaned in _ZERO_DASH_TEXTS:
        return Decimal(0)

    try:
        dec = Decimal(cleaned)
    except InvalidOperation:
        return None

    if not dec.is_finite():
        return None

    if (occ.sign == "-" or is_paren_neg) and dec > 0:
        dec = -dec
    return dec


def _map_unit(unit_ref: str | None, xbrl_units: dict[str, Any]) -> UnitType:
    """Deterministically normalize an XBRL unitRef into Tieout's ``UnitType``."""
    raw = (unit_ref or "").lower()
    unit_obj = xbrl_units.get(unit_ref) if unit_ref else None
    measure = ""
    if isinstance(unit_obj, dict):
        measure = str(unit_obj.get("measure", "") or unit_obj.get("numerator", "")).lower()
    elif unit_obj is not None:
        measure = str(getattr(unit_obj, "measure", "") or unit_obj).lower()

    combined = f"{raw} {measure}"
    if "usd" in combined:
        if "shares" in combined:
            return "OTHER"  # per-share USD (EPS)
        return "USD"
    if "eur" in combined:
        return "EUR"
    if "gbp" in combined:
        return "GBP"
    if "shares" in combined:
        return "SHARES"
    if "pure" in combined or "ratio" in combined or "number" in combined:
        return "RATIO"
    return "OTHER"


def _normalize_concept_key(concept: str) -> str:
    """Normalize ``us-gaap_Cash`` and ``us-gaap:Cash`` into ``us-gaap:Cash``."""
    if ":" in concept:
        return concept
    if "_" in concept:
        prefix, local = concept.split("_", 1)
        return f"{prefix}:{local}"
    return concept


def _period_key_for_context(ctx: Any) -> tuple[str | None, PeriodType, date | None, str | None]:
    """Return ``(period_key, PeriodType, period_start, period_end)`` for an XBRL context."""
    period = getattr(ctx, "period", None)
    if not isinstance(period, dict):
        return None, "UNKNOWN", None, None
    ptype = period.get("type")
    if ptype == "instant":
        inst = period.get("instant")
        if inst:
            return f"instant_{inst}", "INSTANT", None, str(inst)
    elif ptype == "duration":
        start = period.get("startDate")
        end = period.get("endDate")
        if start and end:
            try:
                p_start = date.fromisoformat(str(start))
            except ValueError:
                p_start = None
            return f"duration_{start}_{end}", "DURATION", p_start, str(end)
    return None, "UNKNOWN", None, None


def _build_row_header_paths(raw_rows: list[dict[str, Any]]) -> list[tuple[str, ...]]:
    """Reconstruct hierarchical ``row_header_path`` tuples from statement ``level``/``label``."""
    stack: list[tuple[int, str]] = []
    paths: list[tuple[str, ...]] = []
    for row in raw_rows:
        level = int(row.get("level", 0) or 0)
        label = str(row.get("label") or row.get("concept") or "").strip()
        while stack and stack[-1][0] >= level:
            stack.pop()
        if row.get("is_abstract"):
            if label and not label.endswith("[Abstract]"):
                stack.append((level, label))
            paths.append(tuple(lbl for _, lbl in stack) or (label,))
        else:
            path = tuple(lbl for _, lbl in stack) + ((label,) if label else ())
            paths.append(path or (str(row.get("concept", "row")),))
    return paths


def _collect_issuer_aliases(xbrl: XBRL) -> tuple[str, ...]:
    aliases: list[str] = []
    seen: set[str] = set()

    def _add(val: Any) -> None:
        s = str(val or "").strip()
        if s and s.lower() not in seen:
            seen.add(s.lower())
            aliases.append(s)

    _add(xbrl.entity_name)
    info = xbrl.entity_info or {}
    for key in ("entity_name", "ticker", "trading_symbol"):
        _add(info.get(key))

    for fact in xbrl._facts.values():
        if fact.element_id in (
            "dei:EntityRegistrantName",
            "dei:TradingSymbol",
        ) and fact.value:
            _add(fact.value)

    return tuple(aliases)


def extract_ixbrl_facts(
    filing: PinnedFiling,
    raw_bytes: bytes,
    *,
    xbrl_dir: Path | None = None,
) -> IXBRLTrackResult:
    """Extract typed iXBRL statement cells and entity aliases using ``edgartools``.

    Bridges every ``edgartools`` primary-statement fact back to its exact raw
    byte span inside ``raw_bytes``. Any valued statement fact that cannot be
    anchored to visible raw bytes is emitted as a ``NotReadEntry`` (fail-closed).
    """
    resolved_xbrl_dir = xbrl_dir or (Path(filing.local_path).parent / "xbrl")
    if not resolved_xbrl_dir.exists():
        return IXBRLTrackResult(
            cells=(),
            issuer_aliases=(),
            not_read=(
                NotReadEntry(
                    entry_id=f"nr:{filing.filing_id}:ixbrl_missing",
                    filing_id=filing.filing_id,
                    reason="FETCH_FAILED",
                    location_hint="Track A XBRL directory",
                    detail=f"XBRL companion directory not found at {resolved_xbrl_dir.as_posix()}",
                ),
            ),
        )

    xbrl = XBRL.from_directory(resolved_xbrl_dir)
    aliases = _collect_issuer_aliases(xbrl)
    raw_occurrences = index_raw_ixbrl_facts(raw_bytes)

    # Index raw occurrences by (1) unique fact_id, and (2) (name, contextRef, unitRef).
    by_fact_id: dict[str, RawIXFactOccurrence] = {}
    by_triplet: dict[tuple[str, str, str | None], list[RawIXFactOccurrence]] = {}
    by_pair: dict[tuple[str, str], list[RawIXFactOccurrence]] = {}

    for occ in raw_occurrences:
        if occ.fact_id and occ.fact_id not in by_fact_id:
            by_fact_id[occ.fact_id] = occ
        by_triplet.setdefault((occ.name, occ.context_ref, occ.unit_ref), []).append(occ)
        by_pair.setdefault((occ.name, occ.context_ref), []).append(occ)

    # Index edgartools Fact objects by (concept_colon, period_key, is_dimensional).
    facts_by_cp: dict[tuple[str, str, bool], list[Any]] = {}
    ctx_meta_cache: dict[str, tuple[str | None, PeriodType, date | None, str | None]] = {}
    for ctx_id, ctx in xbrl.contexts.items():
        ctx_meta_cache[ctx_id] = _period_key_for_context(ctx)

    for fact in xbrl._facts.values():
        if fact.is_nil:
            continue
        ctx = xbrl.contexts.get(fact.context_ref)
        if ctx is None:
            continue
        pkey, _, _, _ = ctx_meta_cache[fact.context_ref]
        if not pkey:
            continue
        is_dim = bool(getattr(ctx, "dimensions", None))
        concept_colon = _normalize_concept_key(fact.element_id)
        facts_by_cp.setdefault((concept_colon, pkey, is_dim), []).append(fact)

    cells: list[TypedCell] = []
    not_read: list[NotReadEntry] = []
    seen_cell_keys: set[tuple[str, str, str, int, int]] = set()
    leaf_tables = find_leaf_tables(raw_bytes)
    covered_table_set: set[tuple[int, int]] = set()
    nr_counter = 0

    def _enclosing_table(pos: int) -> tuple[int, int] | None:
        # Binary search leaf tables (sorted by byte_start).
        lo, hi = 0, len(leaf_tables) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            t = leaf_tables[mid]
            if t.byte_start <= pos < t.byte_end:
                return (t.byte_start, t.byte_end)
            if pos < t.byte_start:
                hi = mid - 1
            else:
                lo = mid + 1
        return None

    for method_name, st_code, st_title in _STATEMENT_SPECS:
        st_fn = getattr(xbrl.statements, method_name, None)
        st = st_fn() if callable(st_fn) else None
        if st is None:
            nr_counter += 1
            not_read.append(
                NotReadEntry(
                    entry_id=f"nr:{filing.filing_id}:ix:{nr_counter:03d}",
                    filing_id=filing.filing_id,
                    reason="UNSUPPORTED_FORMAT",
                    location_hint=st_title,
                    detail=f"edgartools could not resolve primary statement '{method_name}'.",
                )
            )
            continue

        raw_rows = st.get_raw_data()
        row_paths = _build_row_header_paths(raw_rows)

        # Restrict to primary statement periods (exclude stray single-row footnote quarters).
        period_counts: dict[str, int] = {}
        for row in raw_rows:
            if row.get("is_abstract") or not row.get("has_values"):
                continue
            for pkey in (row.get("values") or {}):
                period_counts[pkey] = period_counts.get(pkey, 0) + 1
        max_pcount = max(period_counts.values(), default=0)
        primary_periods = {
            pkey for pkey, cnt in period_counts.items() if cnt >= max(3, int(max_pcount * 0.25))
        }

        # Pass 1: Identify the dominant HTML leaf table(s) hosting this primary statement so
        # multi-occurrence facts prefer the primary statement table over footnote re-citations.
        tbl_votes: dict[tuple[int, int], int] = {}
        for row in raw_rows:
            if row.get("is_abstract") or not row.get("has_values") or row.get("is_dimension"):
                continue
            concept_colon = _normalize_concept_key(str(row.get("concept", "")))
            for pkey in (row.get("values") or {}):
                if primary_periods and pkey not in primary_periods:
                    continue
                for fact in facts_by_cp.get((concept_colon, pkey, False), ()):
                    cands = by_triplet.get(
                        (_normalize_concept_key(fact.element_id), fact.context_ref, fact.unit_ref),
                        [],
                    )
                    for o in cands:
                        if not o.is_hidden and not o.is_nil and o.raw_text:
                            t_rng = _enclosing_table(o.tag_byte_start)
                            if t_rng is not None:
                                tbl_votes[t_rng] = tbl_votes.get(t_rng, 0) + 1
        dominant_tables = {
            t_rng for t_rng, cnt in tbl_votes.items() if cnt >= max(5, int(max(tbl_votes.values(), default=0) * 0.35))
        }

        st_table_hits: dict[tuple[int, int], int] = {}
        cell_seq = 0

        for row_idx, row in enumerate(raw_rows):
            if row.get("is_abstract") or not row.get("has_values"):
                continue
            # Keep primary non-dimensional statement rows cleanly in Track A;
            # dimensional debt/tranche tables are parsed with full grid context in Track B.
            if row.get("is_dimension"):
                continue

            concept_colon = _normalize_concept_key(str(row.get("concept", "")))
            row_path = row_paths[row_idx]
            values_map: dict[str, Any] = row.get("values") or {}

            for pkey in sorted(values_map.keys()):
                if primary_periods and pkey not in primary_periods:
                    continue

                # Find matching non-dimensional Fact(s) for (concept, period_key).
                cand_facts = facts_by_cp.get((concept_colon, pkey, False), [])
                if not cand_facts:
                    # Try alternate names reported by edgartools for this row.
                    for alt_name in row.get("all_names") or ():
                        alt_colon = _normalize_concept_key(str(alt_name))
                        cand_facts = facts_by_cp.get((alt_colon, pkey, False), [])
                        if cand_facts:
                            break

                matched_occ: RawIXFactOccurrence | None = None
                matched_fact: Any = None

                for fact in cand_facts:
                    occ: RawIXFactOccurrence | None = None
                    cands = by_triplet.get(
                        (_normalize_concept_key(fact.element_id), fact.context_ref, fact.unit_ref),
                        [],
                    ) or by_pair.get(
                        (_normalize_concept_key(fact.element_id), fact.context_ref), []
                    )
                    visible = [o for o in cands if not o.is_hidden and not o.is_nil and o.raw_text]

                    # Prefer occurrence located inside the statement's dominant HTML table.
                    if dominant_tables and visible:
                        in_dom = [o for o in visible if _enclosing_table(o.tag_byte_start) in dominant_tables]
                        if in_dom:
                            occ = in_dom[0]

                    if occ is None and fact.fact_id and fact.fact_id in by_fact_id:
                        cand_occ = by_fact_id[fact.fact_id]
                        if not cand_occ.is_hidden and not cand_occ.is_nil and cand_occ.raw_text:
                            occ = cand_occ

                    if occ is None and visible:
                        occ = visible[0]

                    if occ is not None:
                        matched_occ = occ
                        matched_fact = fact
                        break

                if matched_occ is None or matched_fact is None:
                    # Only log NotRead if a non-nil fact existed in XBRL XML but had no visible raw HTML anchor.
                    if cand_facts:
                        nr_counter += 1
                        not_read.append(
                            NotReadEntry(
                                entry_id=f"nr:{filing.filing_id}:ix:{nr_counter:03d}",
                                filing_id=filing.filing_id,
                                reason="UNSUPPORTED_FORMAT",
                                location_hint=f"{st_title} :: {row.get('label', concept_colon)} ({pkey})",
                                detail=(
                                    f"iXBRL fact {concept_colon} ({pkey}) present in instance XML "
                                    "but has no visible raw <ix:nonFraction> byte anchor in primary HTML."
                                ),
                            )
                        )
                    continue

                dedup_key = (
                    st_code,
                    concept_colon,
                    pkey,
                    matched_occ.raw_byte_start,
                    matched_occ.raw_byte_end,
                )
                if dedup_key in seen_cell_keys:
                    continue

                dec_val = _parse_ix_decimal(matched_occ)
                if dec_val is None:
                    nr_counter += 1
                    not_read.append(
                        NotReadEntry(
                            entry_id=f"nr:{filing.filing_id}:ix:{nr_counter:03d}",
                            filing_id=filing.filing_id,
                            reason="UNPARSEABLE_SCALE",
                            location_hint=f"{st_title} :: {row.get('label', concept_colon)}",
                            detail=f"Could not parse exact Decimal from raw_text={matched_occ.raw_text!r}",
                            raw_anchor=ByteAnchor(
                                filing_id=filing.filing_id,
                                raw_byte_start=matched_occ.raw_byte_start,
                                raw_byte_end=matched_occ.raw_byte_end,
                            ),
                        )
                    )
                    continue

                # Cross-check exact Decimal against XBRL instance XML fact.value (zero float).
                try:
                    xml_dec = Decimal(str(matched_fact.value).strip())
                except InvalidOperation:
                    xml_dec = None
                if xml_dec is not None and xml_dec.is_finite():
                    computed_scaled = dec_val * (Decimal(10) ** matched_occ.scale_exp)
                    # Handle case where HTML displays positive under a negative-label row while XML stores negative.
                    if computed_scaled == -xml_dec and matched_occ.sign is None:
                        dec_val = -dec_val

                _, p_type, p_start, p_end = ctx_meta_cache[matched_fact.context_ref]
                unit = _map_unit(matched_occ.unit_ref or matched_fact.unit_ref, xbrl.units)
                col_label = p_end or pkey
                if p_type == "DURATION" and p_start and p_end:
                    col_label = f"{p_start.isoformat()} to {p_end}"

                cell_seq += 1
                cell_id = f"c:{filing.filing_id}:IX_{st_code}:{cell_seq:04d}"
                seen_cell_keys.add(dedup_key)
                enc_tbl = _enclosing_table(matched_occ.tag_byte_start)
                if enc_tbl is not None:
                    st_table_hits[enc_tbl] = st_table_hits.get(enc_tbl, 0) + 1

                cells.append(
                    TypedCell(
                        cell_id=cell_id,
                        filing_id=filing.filing_id,
                        table_id=f"IX_{st_code}",
                        raw_text=matched_occ.raw_text,
                        decimal_value=dec_val,
                        scale_exp=matched_occ.scale_exp,
                        unit=unit,
                        period_type=p_type,
                        period_start=p_start,
                        period_end=p_end,
                        row_header_path=row_path,
                        col_header_path=(st_title, col_label),
                        xbrl_tag=matched_occ.name,
                        footnote_refs=tuple(matched_fact.footnotes or ()),
                        source_anchor=ByteAnchor(
                            filing_id=filing.filing_id,
                            raw_byte_start=matched_occ.raw_byte_start,
                            raw_byte_end=matched_occ.raw_byte_end,
                            dom_selector=f"ix:nonFraction#{matched_occ.fact_id}"
                            if matched_occ.fact_id
                            else f"ix:nonFraction[name='{matched_occ.name}']",
                        ),
                        extraction_source="IXBRL",
                    )
                )

        # Mark only individual primary-statement HTML tables (>=5 Track A cells) as covered,
        # never a giant min..max span that could accidentally swallow downstream footnotes.
        for t_rng, hit_count in st_table_hits.items():
            if hit_count >= 5:
                covered_table_set.add(t_rng)

    return IXBRLTrackResult(
        cells=tuple(cells),
        issuer_aliases=aliases,
        not_read=tuple(not_read),
        covered_byte_ranges=tuple(sorted(covered_table_set)),
    )
