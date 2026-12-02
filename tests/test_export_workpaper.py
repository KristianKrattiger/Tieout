"""Unit tests for Layer 3 WorkpaperBundle, live-formula Excel export, and static HTML viewer."""

from __future__ import annotations

import hashlib
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

from tieout.export import (
    ast_to_excel_formula,
    build_workpaper_bundle,
    enforce_withhold_only,
    export_workpaper_xlsx,
    format_cell_display,
    render_index_html,
    render_workpaper_html,
)
from tieout.schemas import (
    ASTOperand,
    ByteAnchor,
    CanonicalSpan,
    ClaimConflict,
    DerivedMetricAST,
    FilingLedger,
    NotReadEntry,
    PinnedFiling,
    RepairTrace,
    TypedCell,
    WorkpaperClaim,
)


def _make_fixture(tmp_path: Path) -> tuple[FilingLedger, list[WorkpaperClaim], dict[str, DerivedMetricAST]]:
    raw_html = (
        b"<html><body>"
        b"<table><tr><th>Line Item</th><th>2025</th></tr>"
        b"<tr><td>Cash and cash equivalents</td><td>53.5</td></tr>"
        b"<tr><td>Total debt</td><td>1,000.0</td></tr>"
        b"</table>"
        b"<p>The credit agreement caps leverage at 5.00 to 1.00.</p>"
        b"</body></html>"
    )
    f_path = tmp_path / "sample_10k.htm"
    f_path.write_bytes(raw_html)
    sha = hashlib.sha256(raw_html).hexdigest()
    fid = "10-K_0001234567_000123456726000001"

    cash_start = raw_html.index(b"<td>53.5</td>")
    cash_end = cash_start + len(b"<td>53.5</td>")
    debt_start = raw_html.index(b"<td>1,000.0</td>")
    debt_end = debt_start + len(b"<td>1,000.0</td>")
    p_start = raw_html.index(b"<p>")
    p_end = raw_html.index(b"</p>") + len(b"</p>")

    filing = PinnedFiling(
        filing_id=fid,
        cik="0001234567",
        accession_number="0001234567-26-000001",
        form_type="10-K",
        filing_date=date(2026, 2, 20),
        period_end=date(2025, 12, 31),
        primary_document="sample_10k.htm",
        source_url="https://www.sec.gov/Archives/edgar/data/1234567/sample_10k.htm",
        sha256=sha,
        byte_length=len(raw_html),
        local_path=str(f_path),
        pinned_at=datetime(2026, 2, 21, tzinfo=UTC),
    )

    c_cash = TypedCell(
        cell_id=f"c:{fid}:IX_BS:0001",
        filing_id=fid,
        table_id="IX_BS",
        raw_text="53.5",
        decimal_value=Decimal("53.5"),
        scale_exp=6,
        unit="USD",
        period_type="INSTANT",
        period_end="2025-12-31",
        row_header_path=("Assets", "Cash and cash equivalents"),
        col_header_path=("Consolidated Balance Sheet", "2025-12-31"),
        xbrl_tag="us-gaap:CashAndCashEquivalentsAtCarryingValue",
        source_anchor=ByteAnchor(filing_id=fid, raw_byte_start=cash_start, raw_byte_end=cash_end),
        extraction_source="IXBRL",
    )
    c_debt = TypedCell(
        cell_id=f"c:{fid}:IX_BS:0002",
        filing_id=fid,
        table_id="IX_BS",
        raw_text="1,000.0",
        decimal_value=Decimal("1000.0"),
        scale_exp=6,
        unit="USD",
        period_type="INSTANT",
        period_end="2025-12-31",
        row_header_path=("Liabilities", "Total debt"),
        col_header_path=("Consolidated Balance Sheet", "2025-12-31"),
        xbrl_tag="us-gaap:LongTermDebt",
        source_anchor=ByteAnchor(filing_id=fid, raw_byte_start=debt_start, raw_byte_end=debt_end),
        extraction_source="IXBRL",
    )
    span = CanonicalSpan(
        span_id=f"s:{fid}:NOTE_DEBT:P0001",
        filing_id=fid,
        section_path=("NOTE_DEBT",),
        canonical_text="The credit agreement caps leverage at 5.00 to 1.00.",
        raw_anchor=ByteAnchor(filing_id=fid, raw_byte_start=p_start, raw_byte_end=p_end),
        char_to_raw_byte_map=((0, p_start), (49, p_end)),
    )
    not_read = NotReadEntry(
        entry_id="nr:ex10_1",
        filing_id=fid,
        reason="EXCLUDED_EXHIBIT",
        location_hint="Exhibit 10.1 — Senior Credit Agreement",
        detail="Full credit agreement exhibit not ingested in single-10-K v1 scope.",
    )

    ledger = FilingLedger(
        ledger_id=f"ledger:{fid}",
        issuer_cik="0001234567",
        issuer_name="Sample Credit Corp.",
        issuer_aliases=("Sample Credit",),
        parser_version="test-v1",
        filings={fid: filing},
        cells={c_cash.cell_id: c_cash, c_debt.cell_id: c_debt},
        spans={span.span_id: span},
        not_read=(not_read,),
    )

    m_net = DerivedMetricAST(
        metric_id=f"m:{fid}:m1",
        label="Net Debt",
        basis="GAAP",
        formula_expr="debt - cash",
        operands={
            "debt": ASTOperand(ref_type="CELL", ref_id=c_debt.cell_id),
            "cash": ASTOperand(ref_type="CELL", ref_id=c_cash.cell_id),
        },
        result_unit="USD",
        computed_decimal=Decimal("946500000.0"),
        claimed_display="$946.5M",
        verification_status="VERIFIED",
    )

    claims = [
        WorkpaperClaim(
            claim_id="L1",
            module="LEVERAGE_COVERAGE",
            prose_template=(
                f"Cash was [@cell:{c_cash.cell_id}] against debt of [@cell:{c_debt.cell_id}], "
                f"giving net debt of [@metric:{m_net.metric_id}] [@span:{span.span_id}]."
            ),
            cited_cell_ids=(c_cash.cell_id, c_debt.cell_id),
            cited_span_ids=(span.span_id,),
            cited_metric_ids=(m_net.metric_id,),
            trust_tier="DERIVED_AST",
        ),
        WorkpaperClaim(
            claim_id="R1",
            module="LIQUIDITY_RUNWAY",
            prose_template=f"Rescued claim citing [@cell:{c_cash.cell_id}].",
            cited_cell_ids=(c_cash.cell_id,),
            trust_tier="DETERMINISTIC_EXACT",
            repair_traces=(
                RepairTrace(
                    trace_id="rt:R1:t0:01",
                    turn_index=0,
                    target_claim_id="R1",
                    violation_code="SMUGGLED_NUMBER",
                    offending_fragment="$50M",
                    deterministic_hint="Replace with handle.",
                    candidate_refs=("c1",),
                    repair_triggered=True,
                    post_repair_outcome="RESOLVED",
                ),
            ),
        ),
    ]
    return ledger, claims, {m_net.metric_id: m_net}


def test_ast_to_excel_formula_translation() -> None:
    refs = {"debt": "'Bound_Source_Cells'!G3", "cash": "'Bound_Source_Cells'!G2", "ebitda": "F2"}
    assert ast_to_excel_formula("debt - cash", refs) == "='Bound_Source_Cells'!G3-'Bound_Source_Cells'!G2"
    assert (
        ast_to_excel_formula("abs((debt - cash) / ebitda)", refs)
        == "=ABS(('Bound_Source_Cells'!G3-'Bound_Source_Cells'!G2)/F2)"
    )


def test_withhold_only_demotes_turn1_repaired_claims(tmp_path: Path) -> None:
    _, claims, _ = _make_fixture(tmp_path)
    enforced = enforce_withhold_only(claims)
    assert enforced[0].trust_tier == "DERIVED_AST"
    assert enforced[1].trust_tier == "UNVERIFIED_WITHHELD"
    assert enforced[1].repair_traces[0].post_repair_outcome == "WITHHELD"


def test_bundle_excel_and_html_end_to_end(tmp_path: Path) -> None:
    ledger, claims, metrics = _make_fixture(tmp_path)
    bundle = build_workpaper_bundle(
        ticker="SMPL",
        ledger=ledger,
        claims=claims,
        metrics=metrics,
        provider="gemini",
        model="gemini-3.5-flash",
        repair_mode="WITHHOLD_ONLY",
    )
    d = bundle.to_dict()
    assert d["repair_mode"] == "WITHHOLD_ONLY"
    assert d["summary"]["badge_counts"]["FORMULA_CHECKED"] == 1
    assert d["summary"]["badge_counts"]["WITHHELD"] == 1
    assert d["summary"]["cited_cells_count"] == 2
    assert len(d["excerpts"]) == 1  # Both cells share one enclosing <table>
    ex_html = next(iter(d["excerpts"].values()))["html"]
    assert "data-tieout-ref=" in ex_html

    # Export audited Excel workbook and verify live formula wiring
    xlsx_path = export_workpaper_xlsx(bundle, tmp_path / "smpl.xlsx")
    wb = load_workbook(xlsx_path, data_only=False)
    assert wb.sheetnames == [
        "Executive_Tearsheet",
        "Derived_Metrics_Live",
        "Bound_Source_Cells",
        "Not_Read_&_Audit_Log",
    ]
    ws_m = wb["Derived_Metrics_Live"]
    formula_val = ws_m["F2"].value
    assert isinstance(formula_val, str) and formula_val.startswith("=")
    assert "'Bound_Source_Cells'!G" in formula_val
    assert ws_m["H2"].value.startswith("=IF(")

    # Render standalone HTML viewer and portfolio index
    html_out = render_workpaper_html(bundle)
    assert "FORMULA_CHECKED" in html_out
    assert "Sample Credit Corp." in html_out
    assert "tieout-bundle" in html_out

    idx_html = render_index_html(
        [{"bundle": bundle, "html_filename": "smpl.html", "xlsx_filename": "smpl.xlsx"}]
    )
    assert "SMPL" in idx_html
    assert "smpl.xlsx" in idx_html


def test_format_cell_display_units(tmp_path: Path) -> None:
    ledger, _, _ = _make_fixture(tmp_path)
    cells = list(ledger.cells.values())
    assert format_cell_display(cells[0]) == "$53.5M"
    assert format_cell_display(cells[1]) == "$1,000.0M"


def test_ui_copy_span_labels_and_trace_deduplication(tmp_path: Path) -> None:
    ledger, claims, metrics = _make_fixture(tmp_path)
    # Add a withheld claim with duplicate Turn 0 + Turn 1 ID_UNKNOWN traces (like UNIT claim_12).
    dup_claim = WorkpaperClaim(
        claim_id="claim_12",
        module="COVENANT_TRAPS",
        prose_template="Uncited covenant statement.",
        trust_tier="UNVERIFIED_WITHHELD",
        repair_traces=(
            RepairTrace(
                trace_id="rt:claim_12:t0:01",
                turn_index=0,
                target_claim_id="claim_12",
                violation_code="ID_UNKNOWN",
                offending_fragment="claim_12",
                deterministic_hint="Invalid or unknown reference 'claim_12'. Cite only existing handles.",
                candidate_refs=(),
                repair_triggered=True,
                post_repair_outcome="STILL_FAILED",
            ),
            RepairTrace(
                trace_id="rt:claim_12:t1:01",
                turn_index=1,
                target_claim_id="claim_12",
                violation_code="ID_UNKNOWN",
                offending_fragment="claim_12",
                deterministic_hint="Invalid or unknown reference 'claim_12'. Cite only existing handles.",
                candidate_refs=(),
                repair_triggered=False,
                post_repair_outcome="STILL_FAILED",
            ),
        ),
    )
    bundle = build_workpaper_bundle(
        ticker="SMPL",
        ledger=ledger,
        claims=[*claims, dup_claim],
        metrics=metrics,
        provider="gemini",
        model="gemini-3.5-flash",
        repair_mode="WITHHOLD_ONLY",
    )

    # 1. Clean analyst-facing copy in HTML workpaper & index
    html_out = render_workpaper_html(bundle)
    assert '<span class="mode-pill">Strict Verify · Zero-Guess</span>' in html_out
    assert "WITHHOLD_ONLY · ZERO-LLM VERIFIER" not in html_out
    assert "Item 7 · Liquidity" in html_out
    assert "Debt Footnote" in html_out
    assert "Subsequent Events" in html_out
    assert "Leases Footnote" in html_out
    assert "seenTraces" in html_out
    assert "${esc(sp.span_id)}" in html_out

    idx_html = render_index_html(
        [{"bundle": bundle, "html_filename": "smpl.html", "xlsx_filename": "smpl.xlsx"}]
    )
    assert '<span class="mode">Strict Verify</span>' in idx_html
    assert "WITHHOLD_ONLY" not in idx_html
    assert "v1.1 Withhold-First" not in idx_html
    assert (
        "Verified directly against raw SEC EDGAR 10-K filings. "
        "Hover any chip to inspect its source row/column; "
        "click to highlight the exact table cell or passage."
    ) in idx_html

    # 2. Deduplicated trace rows in Excel Not_Read_&_Audit_Log and Executive_Tearsheet
    xlsx_path = export_workpaper_xlsx(bundle, tmp_path / "smpl_dedup.xlsx")
    wb = load_workbook(xlsx_path, data_only=False)
    ws_exec = wb["Executive_Tearsheet"]
    assert "Strict Verify" in str(ws_exec["A2"].value)
    assert "WITHHOLD_ONLY" not in str(ws_exec["A2"].value)

    claim12_notes = [
        ws_exec.cell(row=r, column=6).value
        for r in range(10, ws_exec.max_row + 1)
        if ws_exec.cell(row=r, column=2).value == "claim_12"
    ]
    assert len(claim12_notes) == 1
    assert str(claim12_notes[0]).count("ID_UNKNOWN") == 1

    ws_audit = wb["Not_Read_&_Audit_Log"]
    claim12_audit_rows = [
        [ws_audit.cell(row=r, column=c).value for c in range(1, 6)]
        for r in range(2, ws_audit.max_row + 1)
        if ws_audit.cell(row=r, column=2).value == "claim_12"
    ]
    assert len(claim12_audit_rows) == 1
    assert claim12_audit_rows[0][2] == "ID_UNKNOWN"
    assert claim12_audit_rows[0][3] == "claim_12"


def test_span_only_claims_map_to_span_quoted_badge_not_cell_bound(tmp_path: Path) -> None:
    ledger, claims, metrics = _make_fixture(tmp_path)
    span_id = next(iter(ledger.spans))
    # Both explicit SPAN_QUOTED and legacy DETERMINISTIC_EXACT with 0 cells must get SPAN_QUOTED badge.
    span_explicit = WorkpaperClaim(
        claim_id="S1",
        module="COVENANT_TRAPS",
        prose_template=f"The credit agreement caps leverage at 5.00 to 1.00 [@span:{span_id}].",
        cited_span_ids=(span_id,),
        trust_tier="SPAN_QUOTED",
    )
    span_legacy = WorkpaperClaim(
        claim_id="S2",
        module="COVENANT_TRAPS",
        prose_template=f"Leverage cap disclosed in narrative [@span:{span_id}].",
        cited_span_ids=(span_id,),
        trust_tier="DETERMINISTIC_EXACT",
    )
    bundle = build_workpaper_bundle(
        ticker="SMPL",
        ledger=ledger,
        claims=[*claims, span_explicit, span_legacy],
        metrics=metrics,
        provider="gemini",
        model="gemini-3.5-flash",
        repair_mode="WITHHOLD_ONLY",
    )
    d = bundle.to_dict()
    assert d["summary"]["badge_counts"]["CELL_BOUND"] == 0
    assert d["summary"]["badge_counts"]["SPAN_QUOTED"] == 2
    by_id = {c["claim_id"]: c for c in d["claims"]}
    assert by_id["S1"]["badge_code"] == "SPAN_QUOTED"
    assert by_id["S1"]["badge_label"] == "Span-Quoted"
    assert by_id["S2"]["badge_code"] == "SPAN_QUOTED"
    assert by_id["S2"]["trust_tier"] == "SPAN_QUOTED"

    html_out = render_workpaper_html(bundle)
    assert 'data-filter="SPAN_QUOTED"' in html_out
    assert "Span-Quoted (2)" in html_out

    idx_html = render_index_html(
        [{"bundle": bundle, "html_filename": "smpl.html", "xlsx_filename": "smpl.xlsx"}]
    )
    assert '<div class="k">Span-Quoted</div>' in idx_html

    xlsx_path = export_workpaper_xlsx(bundle, tmp_path / "smpl_span.xlsx")
    wb = load_workbook(xlsx_path, data_only=False)
    ws_exec = wb["Executive_Tearsheet"]
    badges_by_cid = {
        ws_exec.cell(row=r, column=2).value: ws_exec.cell(row=r, column=3).value
        for r in range(10, ws_exec.max_row + 1)
    }
    assert badges_by_cid["S1"] == "Span-Quoted"
    assert badges_by_cid["S2"] == "Span-Quoted"
    assert 'data-filter="CONFLICT_FLAGGED"' not in html_out
    assert 'data-jump="not-read-root"' in html_out
    assert "Not-Read (1)" in html_out
    assert '<div class="k">Not-Read</div>' in idx_html

    # When a real conflict exists, the Conflict filter pill MUST appear alongside Not-Read.
    c_ids = list(ledger.cells)
    conflict_claim = WorkpaperClaim(
        claim_id="CF1",
        module="LEVERAGE_COVERAGE",
        prose_template=f"Cash was [@cell:{c_ids[0]}].",
        cited_cell_ids=(c_ids[0],),
        trust_tier="CONFLICT_FLAGGED",
        conflicts=(
            ClaimConflict(
                conflict_type="RESTRICTED_VS_UNRESTRICTED_CASH",
                conflicting_ref_id=c_ids[1],
                summary="Unrestricted cash differs from total cash including restricted cash.",
            ),
        ),
    )
    bundle_cf = build_workpaper_bundle(
        ticker="SMPL",
        ledger=ledger,
        claims=[*claims, conflict_claim],
        metrics=metrics,
        provider="gemini",
        model="gemini-3.5-flash",
        repair_mode="WITHHOLD_ONLY",
    )
    html_cf = render_workpaper_html(bundle_cf)
    assert 'data-filter="CONFLICT_FLAGGED"' in html_cf
    assert "Conflict (1)" in html_cf
    assert "Not-Read (1)" in html_cf
