"""Deterministic Ledger Context Renderer for Layer 2 LLM Proposers.

Converts an immutable ``FilingLedger`` + bijective ``HandleAliasMap`` into a compact,
credit-focused Markdown prompt view where:
- Track A primary financial statements (Balance Sheet, Income Statement, Cash Flow)
  and Track B Debt/Liquidity/Lease schedules render as clean Markdown tables with
  explicit scale banners, period headers, and short session aliases ``[c1]``, ``[c2]``, ...
- Item 7 Liquidity and Item 8 Debt/Leases/Subsequent Events narrative ``CanonicalSpan``s
  render in reading order prefixed with ``[s1]``, ``[s2]``, ...
- ``NotReadManifest`` entries render transparently so the proposer never guesses
  excluded exhibits or image-only tables.
- Local scoped repair snippets render only the artifacts needed for Turn-1 ``D_only``
  repair of failing claims.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

from tieout.schemas import (
    DerivedMetricAST,
    FilingLedger,
    HandleAliasMap,
    RepairTrace,
    TypedCell,
)

_SCALE_LABELS: dict[int, str] = {
    9: "($ in billions)",
    6: "($ in millions)",
    3: "($ in thousands)",
    0: "(exact units)",
}

_TRACK_A_TITLES: dict[str, str] = {
    "IX_BS": "Consolidated Balance Sheet (Track A — iXBRL)",
    "IX_IS": "Consolidated Statement of Operations (Track A — iXBRL)",
    "IX_CF": "Consolidated Statement of Cash Flows (Track A — iXBRL)",
}


@dataclass(frozen=True)
class RenderedLedger:
    """Deterministic prompt view + context budget telemetry for one issuer."""

    text: str
    char_count: int
    approx_tokens: int
    track_a_tables: int
    track_b_tables: int
    cell_count: int
    span_count: int
    not_read_count: int


def _escape_md(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip()
    return cleaned.replace("|", "\\|")


def _modal_monetary_scale(cells: Sequence[TypedCell]) -> int:
    counts: Counter[int] = Counter(
        c.scale_exp for c in cells if c.unit in ("USD", "EUR", "GBP")
    )
    if not counts:
        return 0
    return counts.most_common(1)[0][0]


def _format_cell_token(
    cell: TypedCell,
    short_id: str,
    *,
    table_scale: int,
) -> str:
    """Format one table cell as ``raw_text [cN]`` with compact scale/unit/footnote cues."""
    val_str = cell.raw_text
    if cell.decimal_value < 0 and not val_str.startswith(("-", "(")):
        val_str = f"({val_str})"

    tags: list[str] = []
    if cell.unit == "PERCENT":
        if "%" not in val_str:
            val_str = f"{val_str}%"
    elif cell.unit == "BPS":
        tags.append("bps")
    elif cell.unit == "YEARS":
        tags.append("yrs")
    elif cell.unit == "RATIO":
        tags.append("x")
    elif cell.unit == "COUNT":
        tags.append("cnt")
    elif cell.unit == "SHARES":
        tags.append(f"sh:1e{cell.scale_exp}" if cell.scale_exp else "sh")
    elif cell.unit in ("EUR", "GBP"):
        tags.append(f"{cell.unit}:1e{cell.scale_exp}")
    elif cell.unit == "USD" and cell.scale_exp != table_scale:
        tags.append(f"1e{cell.scale_exp}")

    if cell.footnote_refs:
        fn_str = "".join(cell.footnote_refs[:2])
        tags.append(fn_str)

    meta = f" {{{','.join(tags)}}}" if tags else ""
    return f"{_escape_md(val_str)}{meta} [{short_id}]"


def _col_label(cell: TypedCell) -> str:
    if cell.col_header_path:
        joined = " / ".join(cell.col_header_path)
        if cell.period_end and cell.period_end not in joined and cell.period_type != "UNKNOWN":
            return f"{joined} ({cell.period_end})"
        return joined
    if cell.period_end:
        return cell.period_end
    return "Value"


def _row_label(cell: TypedCell, *, strip_section_prefix: bool) -> str:
    parts = cell.row_header_path
    if strip_section_prefix and len(parts) > 1:
        parts = parts[1:]
    return " > ".join(parts) if parts else cell.cell_id


def _render_table_markdown(
    title: str,
    cells: list[TypedCell],
    alias_map: HandleAliasMap,
    *,
    strip_section_prefix: bool,
    sort_cols_desc: bool = False,
) -> str:
    if not cells:
        return ""

    modal_scale = _modal_monetary_scale(cells)
    scale_banner = _SCALE_LABELS.get(modal_scale, f"(10^{modal_scale})")

    # Preserve table row and column ordering via raw byte offsets.
    ordered_cells = sorted(cells, key=lambda c: (c.source_anchor.raw_byte_start, c.cell_id))

    row_order: list[str] = []
    row_seen: set[str] = set()
    col_order: list[str] = []
    col_seen: set[str] = set()
    grid: dict[tuple[str, str], list[str]] = defaultdict(list)

    for cell in ordered_cells:
        r_lbl = _row_label(cell, strip_section_prefix=strip_section_prefix)
        c_lbl = _col_label(cell)
        if r_lbl not in row_seen:
            row_seen.add(r_lbl)
            row_order.append(r_lbl)
        if c_lbl not in col_seen:
            col_seen.add(c_lbl)
            col_order.append(c_lbl)
        short_id = alias_map.to_short(cell.cell_id)
        grid[(r_lbl, c_lbl)].append(_format_cell_token(cell, short_id, table_scale=modal_scale))

    if sort_cols_desc:
        col_order.sort(reverse=True)

    lines = [f"### {title} — {scale_banner}"]
    header = "| Line Item | " + " | ".join(_escape_md(c) for c in col_order) + " |"
    sep = "| --- | " + " | ".join("---:" for _ in col_order) + " |"
    lines.append(header)
    lines.append(sep)

    for r_lbl in row_order:
        row_vals = [" / ".join(grid.get((r_lbl, c_lbl), ["—"])) for c_lbl in col_order]
        lines.append(f"| {_escape_md(r_lbl)} | " + " | ".join(row_vals) + " |")

    return "\n".join(lines)


def render_ledger_for_proposer(
    ledger: FilingLedger,
    alias_map: HandleAliasMap,
) -> RenderedLedger:
    """Render ``FilingLedger`` + ``HandleAliasMap`` into a credit-focused Markdown prompt view."""
    parts: list[str] = []

    # Filing metadata banner.
    filing = next(iter(ledger.filings.values()))
    aliases_str = ", ".join(ledger.issuer_aliases) if ledger.issuer_aliases else ledger.issuer_name
    filing_line = (
        f"- Pinned Filing: Form {filing.form_type} | Accession `{filing.accession_number}` | "
        f"Filing Date: {filing.filing_date.isoformat()} | "
        f"Period End: {filing.period_end.isoformat() if filing.period_end else 'N/A'} | "
        f"SHA-256: `{filing.sha256[:16]}...`"
    )
    legend_line = (
        "- Handle Legend: `[cN]` = TypedCell (tabular datum with exact scale/unit), "
        "`[sN]` = CanonicalSpan (narrative paragraph). Cite inline as `[@cN]`, `[@sN]`, `[@mN]`."
    )
    parts.append(
        "\n".join(
            [
                f"# Filing Ledger: {ledger.issuer_name} (CIK {ledger.issuer_cik})",
                f"- Canonical Issuer Aliases: {aliases_str}",
                filing_line,
                legend_line,
            ]
        )
    )

    # Track A primary financial statements.
    track_a_groups: dict[str, list[TypedCell]] = defaultdict(list)
    track_b_groups: dict[tuple[str, str], list[TypedCell]] = defaultdict(list)

    for cell in ledger.cells.values():
        if cell.extraction_source == "IXBRL":
            track_a_groups[cell.table_id].append(cell)
        else:
            sec = cell.row_header_path[0] if cell.row_header_path else "Credit Footnotes"
            track_b_groups[(sec, cell.table_id)].append(cell)

    parts.append("## Section 1: Primary Financial Statements (Track A — iXBRL)")
    ta_order = ["IX_BS", "IX_IS", "IX_CF"] + sorted(
        tid for tid in track_a_groups if tid not in ("IX_BS", "IX_IS", "IX_CF")
    )
    rendered_ta_tables = 0
    for tid in ta_order:
        cells = track_a_groups.get(tid)
        if not cells:
            continue
        rendered_ta_tables += 1
        title = _TRACK_A_TITLES.get(tid, f"Primary Statement {tid} (Track A — iXBRL)")
        parts.append(
            _render_table_markdown(
                title,
                cells,
                alias_map,
                strip_section_prefix=True,
                sort_cols_desc=True,
            )
        )

    # Track B credit, debt, lease & liquidity schedules.
    parts.append("## Section 2: Credit, Debt, Lease & Liquidity Schedules (Track B — HTML Tables)")
    ordered_tb = sorted(
        track_b_groups.items(),
        key=lambda item: (min(c.source_anchor.raw_byte_start for c in item[1]), item[0][1]),
    )
    rendered_tb_tables = 0
    for (sec_label, tid), cells in ordered_tb:
        rendered_tb_tables += 1
        parts.append(
            _render_table_markdown(
                f"{sec_label} :: {tid}",
                cells,
                alias_map,
                strip_section_prefix=True,
                sort_cols_desc=False,
            )
        )

    # Narrative CanonicalSpans grouped by section in reading order.
    parts.append("## Section 3: Credit & Liquidity Narrative Disclosures (CanonicalSpans)")
    spans_by_section: dict[str, list[tuple[int, str, str]]] = defaultdict(list)
    for span in ledger.spans.values():
        sec = span.section_path[0] if span.section_path else "Filing Narrative"
        short_s = alias_map.to_short(span.span_id)
        spans_by_section[sec].append(
            (span.raw_anchor.raw_byte_start, short_s, span.canonical_text)
        )

    section_order = sorted(
        spans_by_section.items(),
        key=lambda item: min(x[0] for x in item[1]),
    )
    for sec_label, span_entries in section_order:
        span_entries.sort(key=lambda x: x[0])
        sec_lines = [f"### {sec_label}"]
        for _, short_s, text in span_entries:
            sec_lines.append(f"[{short_s}] {text}")
        parts.append("\n".join(sec_lines))

    # NotReadManifest accounting.
    parts.append("## Section 4: NotReadManifest (Excluded Exhibits & Unparsed Tables)")
    if ledger.not_read:
        nr_lines = [
            "The following exhibits/tables were NOT ingested; do NOT guess or extrapolate their contents:"
        ]
        for entry in ledger.not_read:
            nr_lines.append(f"- `{entry.reason}` | {entry.location_hint}: {entry.detail}")
        parts.append("\n".join(nr_lines))
    else:
        parts.append("No unparsed tables or excluded exhibits logged in target credit sections.")

    full_text = "\n\n".join(p for p in parts if p)
    char_count = len(full_text)
    return RenderedLedger(
        text=full_text,
        char_count=char_count,
        approx_tokens=max(1, char_count // 4),
        track_a_tables=rendered_ta_tables,
        track_b_tables=rendered_tb_tables,
        cell_count=len(ledger.cells),
        span_count=len(ledger.spans),
        not_read_count=len(ledger.not_read),
    )


def render_local_repair_context(
    ledger: FilingLedger,
    alias_map: HandleAliasMap,
    *,
    failing_claims_payload: list[dict[str, object]],
    traces_by_claim: dict[str, tuple[RepairTrace, ...]],
    metrics_by_id: dict[str, DerivedMetricAST],
) -> str:
    """Build compact, artifact-only local ledger snippets for Turn-1 ``D_only`` repair."""
    lines: list[str] = [
        f"# Scoped D_only Repair Context: {ledger.issuer_name} (CIK {ledger.issuer_cik})",
        f"- Canonical Issuer Aliases: {', '.join(ledger.issuer_aliases) or ledger.issuer_name}",
        "",
        "## Failing Claims & Deterministic Verifier Diagnostics",
    ]

    referenced_cells: set[str] = set()
    referenced_spans: set[str] = set()
    referenced_metrics: set[str] = set()

    for claim_dict in failing_claims_payload:
        cid_str = str(claim_dict["claim_id"])
        lines.append(f"### Claim `{cid_str}` (module={claim_dict['module']})")
        lines.append(f"- Turn-0 prose_template: {claim_dict['prose_template']}")
        traces = traces_by_claim.get(cid_str, ())
        for tr in traces:
            cands = ", ".join(tr.candidate_refs) if tr.candidate_refs else "none"
            lines.append(
                f"- Violation `{tr.violation_code}` on `{tr.offending_fragment}` | "
                f"candidates=[{cands}] | hint: {tr.deterministic_hint}"
            )
            for ref in tr.candidate_refs:
                canonical = alias_map.short_to_canonical.get(ref, ref)
                if canonical in ledger.cells:
                    referenced_cells.add(canonical)
                elif canonical in ledger.spans:
                    referenced_spans.add(canonical)
                elif canonical in metrics_by_id:
                    referenced_metrics.add(canonical)

        for key, target_set, lookup in (
            ("cited_cell_ids", referenced_cells, ledger.cells),
            ("cited_span_ids", referenced_spans, ledger.spans),
            ("cited_metric_ids", referenced_metrics, metrics_by_id),
        ):
            raw_ids = claim_dict.get(key, [])
            if isinstance(raw_ids, list | tuple):
                for raw_id in raw_ids:
                    canonical = alias_map.short_to_canonical.get(str(raw_id), str(raw_id))
                    if canonical in lookup:
                        target_set.add(canonical)

    # Also expand cell operands of any referenced metrics.
    for mid in list(referenced_metrics):
        metric = metrics_by_id.get(mid)
        if metric is not None:
            for op in metric.operands.values():
                canonical = alias_map.short_to_canonical.get(op.ref_id, op.ref_id)
                if op.ref_type == "CELL" and canonical in ledger.cells:
                    referenced_cells.add(canonical)

    if referenced_cells:
        lines.append("\n## Relevant TypedCells (Exact Values & Scales)")
        for cid in sorted(referenced_cells):
            cell = ledger.cells[cid]
            short = alias_map.to_short(cid)
            lines.append(
                f"- [{short}] raw={cell.raw_text!r} | decimal={cell.decimal_value} | "
                f"scale=10^{cell.scale_exp} | base_value={cell.scaled_value} | unit={cell.unit} | "
                f"period={cell.period_type}/{cell.period_end} | "
                f"row={' > '.join(cell.row_header_path)} | col={' / '.join(cell.col_header_path)}"
            )

    if referenced_metrics:
        lines.append("\n## Relevant DerivedMetricASTs (Deterministic Evaluation)")
        for mid in sorted(referenced_metrics):
            m = metrics_by_id[mid]
            short = alias_map.canonical_to_short.get(mid, mid)
            ops_str = ", ".join(
                f"{k}={alias_map.canonical_to_short.get(op.ref_id, op.ref_id)}({op.ref_type})"
                for k, op in m.operands.items()
            )
            lines.append(
                f"- [{short}] label={m.label!r} | formula=`{m.formula_expr}` | operands=({ops_str}) | "
                f"result_unit={m.result_unit} | computed_decimal={m.computed_decimal} | "
                f"claimed_display={m.claimed_display!r} | status={m.verification_status}"
            )

    if referenced_spans:
        lines.append("\n## Relevant CanonicalSpans")
        for sid in sorted(referenced_spans):
            span = ledger.spans[sid]
            short = alias_map.to_short(sid)
            lines.append(f"- [{short}] ({' > '.join(span.section_path)}): {span.canonical_text}")

    return "\n".join(lines)
