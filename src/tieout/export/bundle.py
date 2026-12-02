"""Compile verified Layer 1 + Layer 2 outputs into self-contained WorkpaperBundle JSON.

Key design invariants:
- **Withhold-First Mode (default):** ``repair_mode="WITHHOLD_ONLY"`` reverts any Turn-1
  repaired claim back to ``UNVERIFIED_WITHHELD`` so no un-audited repair output can enter
  an external workpaper until ``M2-B2`` semantic-binding verification passes.
- **Honest Trust Badges:** Maps internal ``TrustTier`` values to user-facing badges that
  accurately describe what deterministic code proved (``CELL_BOUND``, ``FORMULA_CHECKED``,
  ``CONFLICT_FLAGGED``, ``WITHHELD``) rather than overclaiming semantic sign-off.
- **Exact Raw EDGAR Byte Provenance:** Verifies the SHA-256 of every pinned 10-K file and
  extracts raw EDGAR HTML table/passage excerpts with exact ``[raw_byte_start, raw_byte_end]``
  annotations so Layer 3 click-to-verify jumps directly to the untouched source bytes.
"""

from __future__ import annotations

import hashlib
import html
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Literal

from tieout.schemas import (
    DerivedMetricAST,
    FilingLedger,
    PinnedFiling,
    TrustTier,
    TypedCell,
    WorkpaperClaim,
)

RepairMode = Literal["WITHHOLD_ONLY", "D_ONLY_1TURN"]

HONEST_BADGE_META: dict[TrustTier, dict[str, str]] = {
    "DETERMINISTIC_EXACT": {
        "code": "CELL_BOUND",
        "label": "Cell-Bound",
        "description": (
            "Numeric figures bind to exact EDGAR byte offsets with zero smuggled numbers. "
            "Hover or click any chip to verify the bound row/column header in the raw 10-K."
        ),
    },
    "DERIVED_AST": {
        "code": "FORMULA_CHECKED",
        "label": "Formula-Checked",
        "description": (
            "Exact Decimal AST arithmetic verified over bound EDGAR cells. "
            "Expand the proof drawer to inspect each operand's source header and live formula."
        ),
    },
    "SPAN_QUOTED": {
        "code": "SPAN_QUOTED",
        "label": "Span-Quoted",
        "description": (
            "Grounded in byte-anchored narrative filing passages with no structured table cell "
            "binding; any numbers appear verbatim in the cited span. Click any § chip to inspect "
            "the surrounding 10-K passage."
        ),
    },
    "CONFLICT_FLAGGED": {
        "code": "CONFLICT_FLAGGED",
        "label": "Conflict Flagged",
        "description": (
            "Material discrepancy detected across filing surfaces (>1% and >$1M). "
            "Both source figures are preserved side-by-side."
        ),
    },
    "UNVERIFIED_WITHHELD": {
        "code": "WITHHELD",
        "label": "Withheld",
        "description": (
            "Withheld cleanly because one or more claims failed deterministic verification "
            "(or required repair in withhold-only mode). Never spliced with [REDACTED]."
        ),
    },
}

MODULE_TITLES: dict[str, str] = {
    "MATURITY_WALL": "1. Debt Maturity Wall",
    "LIQUIDITY_RUNWAY": "2. Liquidity & Runway",
    "LEVERAGE_COVERAGE": "3. Leverage & Interest Coverage",
    "COVENANT_TRAPS": "4. Footnote & Covenant Traps",
}

_INLINE_CANONICAL_RE = re.compile(r"\[@(cell|metric|span):([^\]]+)\]")
_SCRIPT_STYLE_RE = re.compile(
    r"<(script|iframe|object|embed)\b[^>]*>.*?</\1\s*>",
    re.IGNORECASE | re.DOTALL,
)
_ON_EVENT_RE = re.compile(r"\s+on[a-z]+\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+)", re.IGNORECASE)
_OPEN_TABLE_RE = re.compile(rb"<table\b", re.IGNORECASE)
_CLOSE_TABLE_RE = re.compile(rb"</table\s*>", re.IGNORECASE)
_OPEN_TD_TH_RE = re.compile(rb"^<(td|th)\b([^>]*)>", re.IGNORECASE | re.DOTALL)
_MAX_TABLE_EXCERPT_BYTES = 260_000


def format_cell_display(cell: TypedCell) -> str:
    """Format a ``TypedCell`` cleanly from exact ``Decimal`` for inline tearsheet chips."""
    val = cell.scaled_value
    unit = cell.unit
    neg = val < 0
    abs_val = abs(val)

    currency_sym = {"USD": "$", "EUR": "€", "GBP": "£"}.get(unit)
    if currency_sym is not None:
        if cell.scale_exp >= 9 or abs_val >= Decimal(10000000000):
            scaled = (abs_val / Decimal(1000000000)).quantize(Decimal("0.01"))
            body = f"{currency_sym}{scaled:,.2f}B"
        elif cell.scale_exp >= 6 or abs_val >= Decimal(1000000):
            scaled = (abs_val / Decimal(1000000)).quantize(Decimal("0.1"))
            body = f"{currency_sym}{scaled:,.1f}M"
        elif cell.scale_exp >= 3 or abs_val >= Decimal(1000):
            scaled = (abs_val / Decimal(1000)).quantize(Decimal("0.1"))
            # Avoid trailing .0 when exact integer in thousands
            body = f"{currency_sym}{scaled:,.0f}k" if scaled == scaled.to_integral_value() else f"{currency_sym}{scaled:,.1f}k"
        else:
            if abs_val == abs_val.to_integral_value():
                body = f"{currency_sym}{abs_val:,.0f}"
            else:
                body = f"{currency_sym}{abs_val:,.2f}"
        return f"({body})" if neg else body

    if unit == "PERCENT":
        q = abs_val.normalize()
        # Keep clean 2-decimal precision for standard percentages
        txt = f"{abs_val:.2f}%" if abs(q.as_tuple().exponent) <= 2 else f"{q}%"
        return f"-{txt}" if neg else txt

    if unit == "RATIO":
        txt = f"{abs_val.quantize(Decimal('0.1'))}x"
        return f"-{txt}" if neg else txt

    if unit == "BPS":
        txt = f"{abs_val.normalize()} bps"
        return f"-{txt}" if neg else txt

    if unit == "YEARS":
        if abs_val == abs_val.to_integral_value() and Decimal(1990) <= abs_val <= Decimal(2100):
            return f"{int(abs_val)}"
        return f"{abs_val.normalize()} yrs"

    if unit == "SHARES":
        if abs_val >= Decimal(1000000):
            scaled = (abs_val / Decimal(1000000)).quantize(Decimal("0.1"))
            return f"{scaled:,.1f}M sh"
        return f"{abs_val:,.0f} sh"

    if unit == "COUNT":
        return f"{abs_val:,.0f}" if abs_val == abs_val.to_integral_value() else f"{abs_val.normalize()}"

    return cell.raw_text.strip()


def enforce_withhold_only(claims: Sequence[WorkpaperClaim]) -> tuple[WorkpaperClaim, ...]:
    """Enforce withhold-first policy: any claim that failed Turn 0 stays ``UNVERIFIED_WITHHELD``.

    This guarantees zero Turn-1 repaired claims are promoted into a user-facing workpaper
    when ``repair_mode == "WITHHOLD_ONLY"``.
    """
    out: list[WorkpaperClaim] = []
    for c in claims:
        had_turn0_failure = any(rt.turn_index == 0 for rt in c.repair_traces)
        if had_turn0_failure and c.trust_tier != "UNVERIFIED_WITHHELD":
            withheld_traces = tuple(
                rt.model_copy(update={"post_repair_outcome": "WITHHELD"})
                if rt.post_repair_outcome == "RESOLVED"
                else rt
                for rt in c.repair_traces
            )
            out.append(
                WorkpaperClaim(
                    claim_id=c.claim_id,
                    module=c.module,
                    prose_template=c.prose_template,
                    cited_cell_ids=c.cited_cell_ids,
                    cited_span_ids=c.cited_span_ids,
                    cited_metric_ids=c.cited_metric_ids,
                    trust_tier="UNVERIFIED_WITHHELD",
                    conflicts=c.conflicts,
                    repair_traces=withheld_traces,
                )
            )
        else:
            out.append(c)
    return tuple(out)


def _sanitize_edgar_html(snippet: str) -> str:
    """Strip executable tags and inline event handlers from raw EDGAR HTML fragments."""
    cleaned = _SCRIPT_STYLE_RE.sub("", snippet)
    cleaned = _ON_EVENT_RE.sub("", cleaned)
    return cleaned


def _find_enclosing_table_bounds(raw_bytes: bytes, start: int, end: int) -> tuple[int, int] | None:
    """Locate the tightest enclosing ``<table ...>...</table>`` byte range around ``[start, end]``."""
    search_lo = max(0, start - _MAX_TABLE_EXCERPT_BYTES)
    search_hi = min(len(raw_bytes), end + _MAX_TABLE_EXCERPT_BYTES)

    # Scan backwards from `start` tracking nested table depth so we pick the enclosing <table>.
    prefix = raw_bytes[search_lo:start]
    tokens: list[tuple[int, int]] = []
    for m in _OPEN_TABLE_RE.finditer(prefix):
        tokens.append((m.start(), 1))
    for m in _CLOSE_TABLE_RE.finditer(prefix):
        tokens.append((m.start(), -1))
    tokens.sort(key=lambda x: x[0], reverse=True)

    depth = 0
    tbl_start: int | None = None
    for pos, delta in tokens:
        if delta == -1:
            depth += 1
        else:
            if depth == 0:
                tbl_start = search_lo + pos
                break
            depth -= 1

    if tbl_start is None:
        return None

    # Scan forwards from `end` tracking nested table depth to find the matching </table>.
    suffix = raw_bytes[end:search_hi]
    ftokens: list[tuple[int, int, int]] = []
    for m in _OPEN_TABLE_RE.finditer(suffix):
        ftokens.append((m.start(), m.end(), 1))
    for m in _CLOSE_TABLE_RE.finditer(suffix):
        ftokens.append((m.start(), m.end(), -1))
    ftokens.sort(key=lambda x: x[0])

    depth = 0
    tbl_end: int | None = None
    for _, mend, delta in ftokens:
        if delta == 1:
            depth += 1
        else:
            if depth == 0:
                tbl_end = end + mend
                break
            depth -= 1

    if tbl_end is None or (tbl_end - tbl_start) > _MAX_TABLE_EXCERPT_BYTES:
        return None
    return tbl_start, tbl_end


def _inject_byte_anchors_into_excerpt(
    raw_bytes: bytes,
    excerpt_start: int,
    excerpt_end: int,
    anchors: Sequence[tuple[str, int, int]],
) -> str:
    """Inject ``data-tieout-ref`` markers at exact non-overlapping raw byte ranges."""
    # Sort descending by start offset so byte splices do not shift earlier indices; drop overlaps.
    valid = [
        (ref_id, a_start, a_end)
        for ref_id, a_start, a_end in anchors
        if excerpt_start <= a_start < a_end <= excerpt_end
    ]
    valid.sort(key=lambda x: (x[1], -x[2]))
    non_overlapping: list[tuple[str, int, int]] = []
    last_end = -1
    for item in valid:
        if item[1] >= last_end:
            non_overlapping.append(item)
            last_end = item[2]

    buf = bytearray(raw_bytes[excerpt_start:excerpt_end])
    for ref_id, a_start, a_end in reversed(non_overlapping):
        rel_s = a_start - excerpt_start
        rel_e = a_end - excerpt_start
        slice_bytes = bytes(buf[rel_s:rel_e])
        safe_id = html.escape(ref_id, quote=True).encode("ascii")

        td_match = _OPEN_TD_TH_RE.match(slice_bytes)
        if td_match:
            # Annotate the <td>/<th> tag directly so HTML table structure remains valid.
            tag_name = td_match.group(1)
            attrs = td_match.group(2)
            injected_open = (
                b"<"
                + tag_name
                + attrs
                + b' data-tieout-ref="'
                + safe_id
                + b'" data-tieout-cell="1">'
            )
            replacement = injected_open + slice_bytes[td_match.end() :]
        else:
            replacement = (
                b'<mark class="tieout-anchor" data-tieout-ref="'
                + safe_id
                + b'">'
                + slice_bytes
                + b"</mark>"
            )
        buf[rel_s:rel_e] = replacement

    decoded = buf.decode("utf-8", errors="replace")
    return _sanitize_edgar_html(decoded)


def _collect_all_referenced_ids(
    claims: Sequence[WorkpaperClaim],
    metrics: Mapping[str, DerivedMetricAST],
) -> tuple[set[str], set[str], set[str]]:
    """Collect all cited cell_ids (including metric leaf cells + conflicts), metric_ids, span_ids."""
    cell_ids: set[str] = set()
    metric_ids: set[str] = set()
    span_ids: set[str] = set()

    for c in claims:
        cell_ids.update(c.cited_cell_ids)
        span_ids.update(c.cited_span_ids)
        metric_ids.update(c.cited_metric_ids)
        for cf in c.conflicts:
            if cf.conflicting_ref_id.startswith("c:"):
                cell_ids.add(cf.conflicting_ref_id)
            elif cf.conflicting_ref_id.startswith("s:"):
                span_ids.add(cf.conflicting_ref_id)
        for m in _INLINE_CANONICAL_RE.finditer(c.prose_template):
            kind, ref_id = m.group(1), m.group(2)
            if kind == "cell":
                cell_ids.add(ref_id)
            elif kind == "metric":
                metric_ids.add(ref_id)
            elif kind == "span":
                span_ids.add(ref_id)

    # Transitively expand DerivedMetricAST operands to gather all leaf cells + intermediate metrics.
    queue = list(metric_ids)
    visited: set[str] = set()
    while queue:
        mid = queue.pop()
        if mid in visited:
            continue
        visited.add(mid)
        metric = metrics.get(mid)
        if metric is None:
            continue
        metric_ids.add(mid)
        for op in metric.operands.values():
            if op.ref_type == "CELL":
                cell_ids.add(op.ref_id)
            elif op.ref_type == "METRIC":
                metric_ids.add(op.ref_id)
                queue.append(op.ref_id)

    return cell_ids, metric_ids, span_ids


def _render_plain_prose(
    prose_template: str,
    cells: Mapping[str, TypedCell],
    metrics: Mapping[str, DerivedMetricAST],
) -> str:
    """Resolve inline handles into human-readable credit prose (for Excel & plain previews)."""

    def _sub(match: re.Match[str]) -> str:
        kind, ref_id = match.group(1), match.group(2)
        if kind == "cell":
            cell = cells.get(ref_id)
            return format_cell_display(cell) if cell is not None else f"[{ref_id}]"
        if kind == "metric":
            metric = metrics.get(ref_id)
            return metric.claimed_display if metric is not None else f"[{ref_id}]"
        if kind == "span":
            # Render subtle compact citation tag in plain prose (Excel)
            short_sec = ref_id.split(":")[-2] if ":" in ref_id else ref_id
            return f"[{short_sec}]"
        return match.group(0)

    rendered = _INLINE_CANONICAL_RE.sub(_sub, prose_template)
    return re.sub(r"\s{2,}", " ", rendered).strip()


@dataclass(frozen=True)
class WorkpaperBundle:
    """Immutable Layer 3 WorkpaperBundle ready for static viewer rendering and Excel export."""

    payload: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return self.payload


def _load_verified_filing_bytes(filing: PinnedFiling, *, repo_root: Path | None = None) -> bytes:
    path = Path(filing.local_path)
    if not path.is_absolute() and repo_root is not None:
        path = repo_root / path
    raw = path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    if actual_sha != filing.sha256:
        raise ValueError(
            f"Pinned filing SHA-256 mismatch for {filing.filing_id}: "
            f"expected {filing.sha256}, got {actual_sha}"
        )
    return raw


def build_workpaper_bundle(
    *,
    ticker: str,
    ledger: FilingLedger,
    claims: Sequence[WorkpaperClaim],
    metrics: Mapping[str, DerivedMetricAST],
    provider: str,
    model: str,
    repair_mode: RepairMode = "WITHHOLD_ONLY",
    repo_root: Path | None = None,
    xlsx_filename: str | None = None,
) -> WorkpaperBundle:
    """Compile a verified FilingLedger + WorkpaperClaims into a self-contained WorkpaperBundle."""
    effective_claims = (
        enforce_withhold_only(claims) if repair_mode == "WITHHOLD_ONLY" else tuple(claims)
    )
    cell_ids, metric_ids, span_ids = _collect_all_referenced_ids(effective_claims, metrics)

    # Load and SHA-256-verify raw EDGAR bytes per pinned filing.
    raw_by_filing: dict[str, bytes] = {
        fid: _load_verified_filing_bytes(filing, repo_root=repo_root)
        for fid, filing in ledger.filings.items()
    }

    # Group cited cells by their enclosing raw HTML table bounds so each raw table is stored once.
    table_groups: dict[tuple[str, int, int], list[TypedCell]] = {}
    fallback_cells: list[TypedCell] = []
    for cid in sorted(cell_ids):
        cell = ledger.cells.get(cid)
        if cell is None:
            continue
        raw = raw_by_filing[cell.filing_id]
        bounds = _find_enclosing_table_bounds(
            raw, cell.source_anchor.raw_byte_start, cell.source_anchor.raw_byte_end
        )
        if bounds is not None:
            table_groups.setdefault((cell.filing_id, bounds[0], bounds[1]), []).append(cell)
        else:
            fallback_cells.append(cell)

    excerpts: dict[str, dict[str, Any]] = {}
    cell_to_excerpt: dict[str, str] = {}

    for idx, ((fid, tbl_start, tbl_end), grp_cells) in enumerate(sorted(table_groups.items()), start=1):
        ex_id = f"ex_tbl_{idx:03d}"
        raw = raw_by_filing[fid]
        anchors = [
            (c.cell_id, c.source_anchor.raw_byte_start, c.source_anchor.raw_byte_end)
            for c in grp_cells
        ]
        excerpt_html = _inject_byte_anchors_into_excerpt(raw, tbl_start, tbl_end, anchors)
        table_ids = sorted({c.table_id for c in grp_cells})
        excerpts[ex_id] = {
            "excerpt_id": ex_id,
            "kind": "TABLE",
            "filing_id": fid,
            "table_ids": table_ids,
            "byte_start": tbl_start,
            "byte_end": tbl_end,
            "html": excerpt_html,
        }
        for c in grp_cells:
            cell_to_excerpt[c.cell_id] = ex_id

    for idx, cell in enumerate(fallback_cells, start=1):
        ex_id = f"ex_cell_{idx:03d}"
        raw = raw_by_filing[cell.filing_id]
        win_s = max(0, cell.source_anchor.raw_byte_start - 1500)
        win_e = min(len(raw), cell.source_anchor.raw_byte_end + 1500)
        excerpt_html = _inject_byte_anchors_into_excerpt(
            raw,
            win_s,
            win_e,
            [(cell.cell_id, cell.source_anchor.raw_byte_start, cell.source_anchor.raw_byte_end)],
        )
        excerpts[ex_id] = {
            "excerpt_id": ex_id,
            "kind": "CELL_WINDOW",
            "filing_id": cell.filing_id,
            "table_ids": [cell.table_id],
            "byte_start": win_s,
            "byte_end": win_e,
            "html": excerpt_html,
        }
        cell_to_excerpt[cell.cell_id] = ex_id

    # Serialize cited cells with rich hover/inspector metadata + exact raw byte excerpt pointer.
    cells_out: dict[str, dict[str, Any]] = {}
    for cid in sorted(cell_ids):
        cell = ledger.cells.get(cid)
        if cell is None:
            continue
        filing = ledger.filings[cell.filing_id]
        raw = raw_by_filing[cell.filing_id]
        raw_slice = raw[cell.source_anchor.raw_byte_start : cell.source_anchor.raw_byte_end].decode(
            "utf-8", errors="replace"
        )
        cells_out[cid] = {
            "cell_id": cell.cell_id,
            "filing_id": cell.filing_id,
            "table_id": cell.table_id,
            "display": format_cell_display(cell),
            "raw_text": cell.raw_text,
            "decimal_value": str(cell.decimal_value),
            "scaled_value": str(cell.scaled_value),
            "scale_exp": cell.scale_exp,
            "unit": cell.unit,
            "period_type": cell.period_type,
            "period_start": cell.period_start.isoformat() if cell.period_start else None,
            "period_end": cell.period_end,
            "row_header_path": list(cell.row_header_path),
            "col_header_path": list(cell.col_header_path),
            "xbrl_tag": cell.xbrl_tag,
            "footnote_refs": list(cell.footnote_refs),
            "extraction_source": cell.extraction_source,
            "raw_byte_start": cell.source_anchor.raw_byte_start,
            "raw_byte_end": cell.source_anchor.raw_byte_end,
            "raw_byte_slice": raw_slice[:400],
            "excerpt_id": cell_to_excerpt[cid],
            "source_url": filing.source_url,
        }

    # Serialize cited spans with prev/next context + exact raw EDGAR byte slice.
    spans_out: dict[str, dict[str, Any]] = {}
    for sid in sorted(span_ids):
        span = ledger.spans.get(sid)
        if span is None:
            continue
        filing = ledger.filings[span.filing_id]
        raw = raw_by_filing[span.filing_id]
        raw_slice = raw[span.raw_anchor.raw_byte_start : span.raw_anchor.raw_byte_end].decode(
            "utf-8", errors="replace"
        )
        prev_text = (
            ledger.spans[span.prev_span_id].canonical_text
            if span.prev_span_id and span.prev_span_id in ledger.spans
            else None
        )
        next_text = (
            ledger.spans[span.next_span_id].canonical_text
            if span.next_span_id and span.next_span_id in ledger.spans
            else None
        )
        spans_out[sid] = {
            "span_id": span.span_id,
            "filing_id": span.filing_id,
            "section_path": list(span.section_path),
            "canonical_text": span.canonical_text,
            "prev_text": prev_text,
            "next_text": next_text,
            "raw_byte_start": span.raw_anchor.raw_byte_start,
            "raw_byte_end": span.raw_anchor.raw_byte_end,
            "raw_html_snippet": _sanitize_edgar_html(raw_slice),
            "source_url": filing.source_url,
        }

    # Serialize cited DerivedMetricASTs with resolved operand metadata.
    metrics_out: dict[str, dict[str, Any]] = {}
    for mid in sorted(metric_ids):
        metric = metrics.get(mid)
        if metric is None:
            continue
        resolved_ops: list[dict[str, Any]] = []
        for var_name, op in metric.operands.items():
            op_info: dict[str, Any] = {
                "var_name": var_name,
                "ref_type": op.ref_type,
                "ref_id": op.ref_id,
            }
            if op.ref_type == "CELL" and op.ref_id in ledger.cells:
                c = ledger.cells[op.ref_id]
                op_info["label"] = " › ".join(c.row_header_path[-2:])
                op_info["col"] = " › ".join(c.col_header_path[-2:])
                op_info["display"] = format_cell_display(c)
                op_info["scaled_value"] = str(c.scaled_value)
                op_info["unit"] = c.unit
                op_info["period_end"] = c.period_end
                op_info["xbrl_tag"] = c.xbrl_tag
            elif op.ref_type == "METRIC" and op.ref_id in metrics:
                sub_m = metrics[op.ref_id]
                op_info["label"] = sub_m.label
                op_info["display"] = sub_m.claimed_display
                op_info["scaled_value"] = (
                    str(sub_m.computed_decimal) if sub_m.computed_decimal is not None else None
                )
                op_info["unit"] = sub_m.result_unit
            resolved_ops.append(op_info)

        metrics_out[mid] = {
            "metric_id": metric.metric_id,
            "label": metric.label,
            "basis": metric.basis,
            "formula_expr": metric.formula_expr,
            "operands": resolved_ops,
            "result_unit": metric.result_unit,
            "computed_decimal": (
                str(metric.computed_decimal) if metric.computed_decimal is not None else None
            ),
            "claimed_display": metric.claimed_display,
            "verification_status": metric.verification_status,
        }

    # Serialize claims with honest trust badge metadata + plain rendered text.
    tier_counts: dict[str, int] = {
        "CELL_BOUND": 0,
        "FORMULA_CHECKED": 0,
        "SPAN_QUOTED": 0,
        "CONFLICT_FLAGGED": 0,
        "WITHHELD": 0,
    }
    claims_out: list[dict[str, Any]] = []
    for c in effective_claims:
        effective_tier: TrustTier = (
            "SPAN_QUOTED"
            if c.trust_tier == "DETERMINISTIC_EXACT" and not c.cited_cell_ids and not c.cited_metric_ids
            else c.trust_tier
        )
        badge = HONEST_BADGE_META[effective_tier]
        tier_counts[badge["code"]] += 1
        claims_out.append(
            {
                "claim_id": c.claim_id,
                "module": c.module,
                "module_title": MODULE_TITLES.get(c.module, c.module),
                "trust_tier": effective_tier,
                "badge_code": badge["code"],
                "badge_label": badge["label"],
                "badge_description": badge["description"],
                "prose_template": c.prose_template,
                "plain_prose": _render_plain_prose(c.prose_template, ledger.cells, metrics),
                "cited_cell_ids": list(c.cited_cell_ids),
                "cited_span_ids": list(c.cited_span_ids),
                "cited_metric_ids": list(c.cited_metric_ids),
                "conflicts": [cf.model_dump(mode="json") for cf in c.conflicts],
                "repair_traces": [rt.model_dump(mode="json") for rt in c.repair_traces],
            }
        )

    # Summarize NotReadManifest (explicitly spotlighting excluded Exhibit 4/10 debt documents).
    not_read_out = [
        {
            "entry_id": nr.entry_id,
            "filing_id": nr.filing_id,
            "reason": nr.reason,
            "location_hint": nr.location_hint,
            "detail": nr.detail,
        }
        for nr in ledger.not_read
    ]
    not_read_counts: dict[str, int] = {}
    for nr in ledger.not_read:
        not_read_counts[nr.reason] = not_read_counts.get(nr.reason, 0) + 1

    primary_filing = next(iter(ledger.filings.values()))
    admitted_count = len(effective_claims) - tier_counts["WITHHELD"]

    payload: dict[str, Any] = {
        "schema_version": "tieout.workpaper_bundle.v1.1",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "repair_mode": repair_mode,
        "issuer": {
            "ticker": ticker,
            "cik": ledger.issuer_cik,
            "name": ledger.issuer_name,
            "aliases": list(ledger.issuer_aliases),
        },
        "filing": {
            "filing_id": primary_filing.filing_id,
            "accession_number": primary_filing.accession_number,
            "form_type": primary_filing.form_type,
            "filing_date": primary_filing.filing_date.isoformat(),
            "period_end": primary_filing.period_end.isoformat() if primary_filing.period_end else None,
            "primary_document": primary_filing.primary_document,
            "source_url": primary_filing.source_url,
            "sha256": primary_filing.sha256,
            "byte_length": primary_filing.byte_length,
        },
        "generator": {
            "provider": provider,
            "model": model,
            "parser_version": ledger.parser_version,
            "verifier": "tieout.verify (zero-LLM deterministic Decimal kernel)",
        },
        "downloads": {
            "xlsx_filename": xlsx_filename or f"{ticker.lower()}_tieout_workpaper.xlsx",
        },
        "summary": {
            "total_claims": len(effective_claims),
            "admitted_claims": admitted_count,
            "admitted_pct": round(100.0 * admitted_count / len(effective_claims), 1)
            if effective_claims
            else 0.0,
            "badge_counts": tier_counts,
            "cited_cells_count": len(cells_out),
            "cited_metrics_count": len(metrics_out),
            "cited_spans_count": len(spans_out),
            "total_ledger_cells": len(ledger.cells),
            "total_ledger_spans": len(ledger.spans),
            "not_read_total": len(not_read_out),
            "not_read_by_reason": not_read_counts,
        },
        "claims": claims_out,
        "cells": cells_out,
        "metrics": metrics_out,
        "spans": spans_out,
        "excerpts": excerpts,
        "not_read": not_read_out,
    }
    return WorkpaperBundle(payload=payload)
