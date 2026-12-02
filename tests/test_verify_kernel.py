"""Unit, adversarial, and real-filing smoke tests for the pure Layer 2 verification kernel."""

from __future__ import annotations

import ast
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import pytest

from tieout.ledger.builder import build_filing_ledger
from tieout.schemas import (
    ASTOperand,
    ByteAnchor,
    CanonicalSpan,
    DerivedMetricAST,
    FilingLedger,
    HandleAliasMap,
    PinnedFiling,
    TypedCell,
)
from tieout.verify import (
    ClaimProposal,
    detect_ledger_conflicts,
    evaluate_metric_dag,
    scan_prose_for_smuggled_numbers,
    verify_workpaper,
)

_FAKE_SHA = "a" * 64
_FILING_ID = "10K25"
_CIK = "0001234567"


def _make_cell(
    cell_id: str,
    *,
    table_id: str,
    raw_text: str,
    decimal_value: Decimal | str,
    scale_exp: int,
    unit: str = "USD",
    period_type: str = "INSTANT",
    period_end: str | None = "2025-12-31",
    row_header_path: tuple[str, ...],
    col_header_path: tuple[str, ...] = ("December 31, 2025",),
    xbrl_tag: str | None = None,
    extraction_source: str = "IXBRL",
    byte_start: int = 100,
    byte_end: int = 120,
) -> TypedCell:
    return TypedCell(
        cell_id=cell_id,
        filing_id=_FILING_ID,
        table_id=table_id,
        raw_text=raw_text,
        decimal_value=Decimal(str(decimal_value)),
        scale_exp=scale_exp,
        unit=unit,  # type: ignore[arg-type]
        period_type=period_type,  # type: ignore[arg-type]
        period_start=None,
        period_end=period_end,
        row_header_path=row_header_path,
        col_header_path=col_header_path,
        xbrl_tag=xbrl_tag,
        footnote_refs=(),
        source_anchor=ByteAnchor(
            filing_id=_FILING_ID,
            raw_byte_start=byte_start,
            raw_byte_end=byte_end,
        ),
        extraction_source=extraction_source,  # type: ignore[arg-type]
    )


def _make_synthetic_ledger(*, include_face_conflict: bool = True) -> FilingLedger:
    filing = PinnedFiling(
        filing_id=_FILING_ID,
        cik=_CIK,
        accession_number="0001234567-26-000001",
        form_type="10-K",
        filing_date=date(2026, 2, 20),
        period_end=date(2025, 12, 31),
        primary_document="acme-20251231.htm",
        source_url="https://www.sec.gov/Archives/edgar/data/1234567/000123456726000001/acme-20251231.htm",
        sha256=_FAKE_SHA,
        byte_length=50_000,
        local_path="data/cache/0001234567/acme-20251231.htm",
        pinned_at=datetime(2026, 2, 20, 12, 0, tzinfo=UTC),
    )

    cells_list = [
        # Balance Sheet carrying values (in millions, scale_exp=6)
        _make_cell(
            "c:10K25:BS:R01:C01",
            table_id="BS",
            raw_text="250",
            decimal_value="250",
            scale_exp=6,
            row_header_path=("Consolidated Balance Sheet", "Cash and cash equivalents"),
            xbrl_tag="us-gaap:CashAndCashEquivalentsAtCarryingValue",
            byte_start=100,
            byte_end=103,
        ),
        _make_cell(
            "c:10K25:BS:R02:C01",
            table_id="BS",
            raw_text="120",
            decimal_value="120",
            scale_exp=6,
            row_header_path=("Consolidated Balance Sheet", "Current portion of long-term debt"),
            xbrl_tag="us-gaap:LongTermDebtCurrent",
            byte_start=200,
            byte_end=203,
        ),
        _make_cell(
            "c:10K25:BS:R03:C01",
            table_id="BS",
            raw_text="1,362",
            decimal_value="1362",
            scale_exp=6,
            row_header_path=("Consolidated Balance Sheet", "Long-term debt"),
            xbrl_tag="us-gaap:LongTermDebtNoncurrent",
            byte_start=300,
            byte_end=305,
        ),
        # Cash Flow statement total cash + restricted cash (in thousands, scale_exp=3 -> $290M)
        _make_cell(
            "c:10K25:CF:R01:C01",
            table_id="CF",
            raw_text="290,000",
            decimal_value="290000",
            scale_exp=3,
            row_header_path=("Consolidated Statement of Cash Flows", "Cash, cash equivalents and restricted cash"),
            xbrl_tag="us-gaap:CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
            byte_start=400,
            byte_end=407,
        ),
        # Adjusted EBITDA / Operating Income + D&A (in thousands, scale_exp=3 -> $257,000k = $257M)
        _make_cell(
            "c:10K25:IS:R01:C01",
            table_id="IS",
            raw_text="257,000",
            decimal_value="257000",
            scale_exp=3,
            period_type="DURATION",
            row_header_path=("Consolidated Statement of Operations", "Operating income"),
            col_header_path=("Year Ended December 31, 2025",),
            byte_start=500,
            byte_end=507,
        ),
        # Debt Footnote maturity cell (2027 maturity in thousands -> $450M)
        _make_cell(
            "c:10K25:T14:R02:C01",
            table_id="T14",
            raw_text="450,000",
            decimal_value="450000",
            scale_exp=3,
            period_type="MATURITY_BUCKET",
            period_end="2027",
            row_header_path=("Item 8 - Debt Footnote", "2027"),
            col_header_path=("Principal Amount", "(in thousands)"),
            extraction_source="HTML_TABLE_PARSER",
            byte_start=600,
            byte_end=607,
        ),
        # Debt Footnote coupon rate (PERCENT, scale_exp=0)
        _make_cell(
            "c:10K25:T14:R03:C02",
            table_id="T14",
            raw_text="5.500",
            decimal_value="5.500",
            scale_exp=0,
            unit="PERCENT",
            period_type="UNKNOWN",
            period_end=None,
            row_header_path=("Item 8 - Debt Footnote", "5.500% Senior Notes due 2028"),
            col_header_path=("Interest Rate",),
            extraction_source="HTML_TABLE_PARSER",
            byte_start=700,
            byte_end=705,
        ),
    ]

    if include_face_conflict:
        # Debt Footnote aggregate principal face value: $1,520M vs BS carrying $1,482M (+$38M / 2.5%).
        cells_list.append(
            _make_cell(
                "c:10K25:T14:R09:C01",
                table_id="T14",
                raw_text="1,520,000",
                decimal_value="1520000",
                scale_exp=3,
                period_type="MATURITY_BUCKET",
                period_end="TOTAL",
                row_header_path=("Item 8 - Debt Footnote", "Total principal debt"),
                col_header_path=("Principal Amount", "(in thousands)"),
                extraction_source="HTML_TABLE_PARSER",
                byte_start=800,
                byte_end=809,
            )
        )

    span_debt = CanonicalSpan(
        span_id="s:10K25:N11:P001",
        filing_id=_FILING_ID,
        section_path=("Item 8 - Debt Footnote",),
        canonical_text=(
            "Acme Holdings Inc. issued 5.500% Senior Notes due 2028 governed by a senior "
            "indenture containing a springing leverage covenant under the Revolving Credit Facility."
        ),
        raw_anchor=ByteAnchor(filing_id=_FILING_ID, raw_byte_start=1000, raw_byte_end=1200),
        char_to_raw_byte_map=((0, 1000), (160, 1180)),
    )
    span_opeb = CanonicalSpan(
        span_id="s:10K25:N15:P001",
        filing_id=_FILING_ID,
        section_path=("Item 8 - Employee Benefit Plans",),
        canonical_text=(
            "Other post-employment benefits (OPEB) obligations are unfunded and paid from operating cash flows."
        ),
        raw_anchor=ByteAnchor(filing_id=_FILING_ID, raw_byte_start=2000, raw_byte_end=2150),
        char_to_raw_byte_map=((0, 2000), (98, 2120)),
    )

    return FilingLedger(
        ledger_id="ledger:acme:10K25",
        issuer_cik=_CIK,
        issuer_name="Acme Holdings Inc.",
        issuer_aliases=("Acme", "Acme Holdings", "the Company"),
        parser_version="test-v1",
        filings={_FILING_ID: filing},
        cells={c.cell_id: c for c in cells_list},
        spans={span_debt.span_id: span_debt, span_opeb.span_id: span_opeb},
        not_read=(),
    )


class TestPureKernelBoundary:
    def test_verify_package_has_zero_io_network_or_llm_imports(self) -> None:
        forbidden = {
            "os",
            "pathlib",
            "urllib",
            "http",
            "httpx",
            "requests",
            "socket",
            "subprocess",
            "openai",
            "anthropic",
            "google",
            "litellm",
        }
        verify_dir = Path("src/tieout/verify")
        py_files = list(verify_dir.glob("*.py"))
        assert len(py_files) >= 6
        for py_file in py_files:
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        root = alias.name.split(".")[0]
                        assert root not in forbidden, f"{py_file} imports forbidden module {root!r}"
                elif isinstance(node, ast.ImportFrom) and node.module:
                    root = node.module.split(".")[0]
                    assert root not in forbidden, f"{py_file} imports forbidden module {root!r}"


class TestHandleAliasAndStage21:
    def test_short_alias_expansion_and_deterministic_exact_admission(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        alias_map = HandleAliasMap.from_ledger(ledger)
        c_mat = alias_map.to_short("c:10K25:T14:R02:C01")
        s_debt = alias_map.to_short("s:10K25:N11:P001")

        prop = ClaimProposal(
            claim_id="clm_mat_2027",
            module="MATURITY_WALL",
            prose_template=(
                f"Per Note 11 of the 2025 Form 10-K, scheduled principal maturities in 2027 "
                f"are [@{c_mat}] [@{s_debt}]."
            ),
        )
        res = verify_workpaper([prop], [], ledger, alias_map=alias_map, turn_index=0)
        assert len(res.admitted_claims) == 1
        claim = res.admitted_claims[0]
        assert claim.trust_tier == "DETERMINISTIC_EXACT"
        assert claim.cited_cell_ids == ("c:10K25:T14:R02:C01",)
        assert claim.cited_span_ids == ("s:10K25:N11:P001",)
        assert "[@cell:c:10K25:T14:R02:C01]" in claim.prose_template
        assert res.repair_requests == ()

    def test_unknown_handle_emits_id_unknown_and_triggers_turn0_repair(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        alias_map = HandleAliasMap.from_ledger(ledger)

        prop = ClaimProposal(
            claim_id="clm_bad_id",
            module="LIQUIDITY_RUNWAY",
            prose_template="Revolver availability stood at [@c999].",
        )
        res = verify_workpaper([prop], [], ledger, alias_map=alias_map, turn_index=0)
        assert len(res.withheld_claims) == 1
        claim = res.withheld_claims[0]
        assert claim.trust_tier == "UNVERIFIED_WITHHELD"
        assert len(claim.repair_traces) == 1
        tr = claim.repair_traces[0]
        assert tr.violation_code == "ID_UNKNOWN"
        assert tr.offending_fragment == "c999"
        assert tr.deterministic_hint is not None
        assert tr.repair_triggered is True
        assert res.claims_needing_repair == ("clm_bad_id",)


class TestDerivedMetricASTDAG:
    def test_chained_multistep_dag_mixed_scales_and_half_ulp(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        alias_map = HandleAliasMap.from_ledger(
            ledger,
            metric_ids=["m:total_debt", "m:net_debt", "m:net_leverage"],
        )
        c_cur = alias_map.to_short("c:10K25:BS:R02:C01")  # $120M (e6)
        c_lt = alias_map.to_short("c:10K25:BS:R03:C01")  # $1,362M (e6)
        c_cash = alias_map.to_short("c:10K25:BS:R01:C01")  # $250M (e6)
        c_oi = alias_map.to_short("c:10K25:IS:R01:C01")  # $257,000k = $257M (e3!)

        # Total Debt = $120M + $1,362M = $1,482M
        # Net Debt   = $1,482M - $250M = $1,232M
        # Leverage   = $1,232M / $257M = 4.793774...x -> "4.8x" (within +/-0.05 half-ULP!)
        metrics = [
            # Supply intentionally out of topological order to verify topological sort!
            DerivedMetricAST(
                metric_id=alias_map.to_short("m:net_leverage"),
                label="Net Leverage",
                basis="ANALYST_BRIDGE",
                formula_expr="net_debt / ebitda",
                operands={
                    "net_debt": ASTOperand(ref_type="METRIC", ref_id=alias_map.to_short("m:net_debt")),
                    "ebitda": ASTOperand(ref_type="CELL", ref_id=c_oi),
                },
                result_unit="RATIO",
                claimed_display="4.8x",
            ),
            DerivedMetricAST(
                metric_id=alias_map.to_short("m:net_debt"),
                label="Net Debt",
                basis="ANALYST_BRIDGE",
                formula_expr="max(0, total_debt - cash)",
                operands={
                    "total_debt": ASTOperand(ref_type="METRIC", ref_id=alias_map.to_short("m:total_debt")),
                    "cash": ASTOperand(ref_type="CELL", ref_id=c_cash),
                },
                result_unit="USD",
                claimed_display="$1,232M",
            ),
            DerivedMetricAST(
                metric_id=alias_map.to_short("m:total_debt"),
                label="Total Carrying Debt",
                basis="GAAP",
                formula_expr="cur_debt + lt_debt",
                operands={
                    "cur_debt": ASTOperand(ref_type="CELL", ref_id=c_cur),
                    "lt_debt": ASTOperand(ref_type="CELL", ref_id=c_lt),
                },
                result_unit="USD",
                claimed_display="$1.48B",  # 1.482B within +/-0.005B half-ULP
            ),
        ]

        res = evaluate_metric_dag(metrics, ledger, alias_map=alias_map)
        assert res.evaluation_order == ("m:total_debt", "m:net_debt", "m:net_leverage")
        assert res.metrics["m:total_debt"].verification_status == "VERIFIED"
        assert res.metrics["m:total_debt"].computed_decimal == Decimal(1482000000)
        assert res.metrics["m:net_debt"].verification_status == "VERIFIED"
        assert res.metrics["m:net_debt"].computed_decimal == Decimal(1232000000)
        assert res.metrics["m:net_leverage"].verification_status == "VERIFIED"
        lev = res.metrics["m:net_leverage"].computed_decimal
        assert lev is not None
        assert abs(lev - Decimal("4.793774319")) < Decimal("0.0001")

        # Verify bookkeeper admits claim referencing m:net_leverage as DERIVED_AST
        # (no face conflict since include_face_conflict=False; cash conflict exists on BS cash vs CF cash!).
        # Test specifically against m:total_debt (no cash cell in its footprint -> pure DERIVED_AST).
        prop = ClaimProposal(
            claim_id="clm_tot_debt",
            module="LEVERAGE_COVERAGE",
            prose_template=f"Total carrying debt at year-end 2025 was [@{alias_map.to_short('m:total_debt')}].",
        )
        bk = verify_workpaper([prop], metrics, ledger, alias_map=alias_map, turn_index=0)
        assert bk.admitted_claims[0].trust_tier == "DERIVED_AST"
        assert bk.admitted_claims[0].cited_metric_ids == ("m:total_debt",)

    def test_formula_expr_resolves_declared_short_ref_id_aliases_only(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        alias_map = HandleAliasMap.from_ledger(ledger, metric_ids=["m:ref_ok", "m:ref_undeclared"])
        c_cur = alias_map.to_short("c:10K25:BS:R02:C01")
        c_lt = alias_map.to_short("c:10K25:BS:R03:C01")
        c_cash = alias_map.to_short("c:10K25:BS:R01:C01")

        # Declared operand ref_id used directly in formula_expr (VSAT pattern) -> VERIFIED.
        m_ok = DerivedMetricAST(
            metric_id=alias_map.to_short("m:ref_ok"),
            label="Total Debt via short handle",
            basis="GAAP",
            formula_expr=f"{c_cur} + {c_lt}",
            operands={
                "cur_debt": ASTOperand(ref_type="CELL", ref_id=c_cur),
                "lt_debt": ASTOperand(ref_type="CELL", ref_id=c_lt),
            },
            result_unit="USD",
            claimed_display="$1,482M",
        )
        # Undeclared short handle in formula_expr MUST still fail with MISSING_OPERAND!
        m_bad = DerivedMetricAST(
            metric_id=alias_map.to_short("m:ref_undeclared"),
            label="Undeclared handle",
            basis="ANALYST_BRIDGE",
            formula_expr=f"{c_lt} - {c_cash}",
            operands={"lt_debt": ASTOperand(ref_type="CELL", ref_id=c_lt)},
            result_unit="USD",
            claimed_display="$1,112M",
        )
        res = evaluate_metric_dag([m_ok, m_bad], ledger, alias_map=alias_map)
        assert res.metrics["m:ref_ok"].verification_status == "VERIFIED"
        assert res.metrics["m:ref_ok"].computed_decimal == Decimal(1482000000)
        assert res.metrics["m:ref_undeclared"].verification_status == "MISSING_OPERAND"

    def test_half_ulp_failure_and_scale_mismatch_detection(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        # 120M + 1362M = 1482M. Claiming "$1,483M" exceeds half-ULP (0.5M) -> MATH_MISMATCH.
        m_bad_math = DerivedMetricAST(
            metric_id="m:bad_math",
            label="Bad Sum",
            basis="GAAP",
            formula_expr="a + b",
            operands={
                "a": ASTOperand(ref_type="CELL", ref_id="c:10K25:BS:R02:C01"),
                "b": ASTOperand(ref_type="CELL", ref_id="c:10K25:BS:R03:C01"),
            },
            result_unit="USD",
            claimed_display="$1,483M",
        )
        # Claiming "$1,482 thousand" (off by 10^3) -> SCALE_MISMATCH!
        m_bad_scale = DerivedMetricAST(
            metric_id="m:bad_scale",
            label="Bad Scale",
            basis="GAAP",
            formula_expr="a + b",
            operands={
                "a": ASTOperand(ref_type="CELL", ref_id="c:10K25:BS:R02:C01"),
                "b": ASTOperand(ref_type="CELL", ref_id="c:10K25:BS:R03:C01"),
            },
            result_unit="USD",
            claimed_display="$1,482 thousand",
        )
        res = evaluate_metric_dag([m_bad_math, m_bad_scale], ledger)
        assert res.metrics["m:bad_math"].verification_status == "MATH_MISMATCH"
        assert res.violations["m:bad_math"][0].violation_code == "MATH_MISMATCH"
        assert res.metrics["m:bad_scale"].verification_status == "MATH_MISMATCH"
        assert res.violations["m:bad_scale"][0].violation_code == "SCALE_MISMATCH"

    def test_unit_mismatch_ungrounded_literal_and_cycle_rejection(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=False)

        # USD + PERCENT -> UNIT_MISMATCH
        m_unit = DerivedMetricAST(
            metric_id="m:unit_err",
            label="Bad Unit",
            basis="ANALYST_BRIDGE",
            formula_expr="debt + rate",
            operands={
                "debt": ASTOperand(ref_type="CELL", ref_id="c:10K25:BS:R03:C01"),
                "rate": ASTOperand(ref_type="CELL", ref_id="c:10K25:T14:R03:C02"),
            },
            result_unit="USD",
            claimed_display="$1,367.5M",
        )
        # Ungrounded raw literal 42 rejected
        m_lit = DerivedMetricAST(
            metric_id="m:lit_err",
            label="Ungrounded Literal",
            basis="ANALYST_BRIDGE",
            formula_expr="debt + 42",
            operands={"debt": ASTOperand(ref_type="CELL", ref_id="c:10K25:BS:R03:C01")},
            result_unit="USD",
            claimed_display="$1,362M",
        )
        # 2-node cycle -> CYCLE_ERROR
        m_cyc_a = DerivedMetricAST(
            metric_id="m:cyc_a",
            label="Cycle A",
            basis="ANALYST_BRIDGE",
            formula_expr="b + debt",
            operands={
                "b": ASTOperand(ref_type="METRIC", ref_id="m:cyc_b"),
                "debt": ASTOperand(ref_type="CELL", ref_id="c:10K25:BS:R03:C01"),
            },
            result_unit="USD",
            claimed_display="$1,362M",
        )
        m_cyc_b = DerivedMetricAST(
            metric_id="m:cyc_b",
            label="Cycle B",
            basis="ANALYST_BRIDGE",
            formula_expr="a - debt",
            operands={
                "a": ASTOperand(ref_type="METRIC", ref_id="m:cyc_a"),
                "debt": ASTOperand(ref_type="CELL", ref_id="c:10K25:BS:R03:C01"),
            },
            result_unit="USD",
            claimed_display="$0M",
        )

        res = evaluate_metric_dag([m_unit, m_lit, m_cyc_a, m_cyc_b], ledger)
        assert res.metrics["m:unit_err"].verification_status == "UNIT_MISMATCH"
        assert res.violations["m:unit_err"][0].violation_code == "UNIT_MISMATCH"
        assert res.metrics["m:lit_err"].verification_status == "MATH_MISMATCH"
        assert res.metrics["m:cyc_a"].verification_status == "CYCLE_ERROR"
        assert res.metrics["m:cyc_b"].verification_status == "CYCLE_ERROR"
        assert set(res.cyclic_metric_ids) == {"m:cyc_a", "m:cyc_b"}


class TestProseAntiSmuggling:
    def test_catches_unbound_numbers_and_allows_structural_and_bound_tokens(self) -> None:
        ledger = _make_synthetic_ledger()

        # Valid prose: bound handles + structural allowlist (10-K, Note 11, ASC 842, 2025, 1st lien)
        # + verbatim tranche coupon label from cited span s:10K25:N11:P001.
        clean_prose = (
            "In the 2025 Form 10-K (Item 8, Note 11, ASC 842), Acme's 1st-lien obligations and "
            "5.500% Senior Notes due 2028 totaled [@cell:c:10K25:T14:R09:C01] as of December 31, 2025 "
            "with net leverage of [@metric:m:net_leverage] [@span:s:10K25:N11:P001]."
        )
        clean_findings = scan_prose_for_smuggled_numbers(
            clean_prose,
            ledger,
            cited_span_ids=("s:10K25:N11:P001",),
            cited_cell_ids=("c:10K25:T14:R09:C01",),
        )
        assert clean_findings == ()

        # Uncited tranche coupon label MUST fail anti-smuggling!
        uncited_tranche = "Acme issued 5.500% Senior Notes due 2028 with principal [@cell:c:10K25:T14:R09:C01]."
        tranche_findings = scan_prose_for_smuggled_numbers(
            uncited_tranche,
            ledger,
            cited_span_ids=(),
            cited_cell_ids=("c:10K25:T14:R09:C01",),
        )
        assert any("5.500%" in f.fragment for f in tranche_findings)

        # Smuggled monetary, multiple, percentage, bps, and share counts MUST all be caught.
        dirty_prose = (
            "Total debt was $1,482M at 4.8x leverage with a 12.5% yield, SOFR + 250 bps, "
            "and 150.2M shares outstanding."
        )
        dirty_findings = scan_prose_for_smuggled_numbers(dirty_prose, ledger)
        frags = [f.fragment for f in dirty_findings]
        assert any("$1,482M" in f for f in frags)
        assert any("4.8x" in f for f in frags)
        assert any("12.5%" in f for f in frags)
        assert any("250 bps" in f for f in frags)
        assert any("150.2M" in f for f in frags)

    def test_span_verbatim_grounding_allows_cited_narrative_figures_and_blocks_altered_ones(
        self,
    ) -> None:
        base = _make_synthetic_ledger(include_face_conflict=False)
        narr_span = CanonicalSpan(
            span_id="s:10K25:N12:P001",
            filing_id=_FILING_ID,
            section_path=("Item 7 - Liquidity and Capital Resources",),
            canonical_text=(
                "As of December 31, 2025, availability under the Revolving Credit Facility was "
                "$595.6 million with a maximum leverage covenant of 3.75x and Series 2025-1 Class A-2 notes."
            ),
            raw_anchor=ByteAnchor(filing_id=_FILING_ID, raw_byte_start=3000, raw_byte_end=3200),
            char_to_raw_byte_map=((0, 3000), (160, 3180)),
        )
        ledger = base.model_copy(update={"spans": {**base.spans, narr_span.span_id: narr_span}})

        # Cited span contains "$595.6 million", "3.75x", "Series 2025-1", "Class A-2" verbatim -> ALLOWED.
        ok_prose = (
            "Revolver availability stood at $595.6 million under a 3.75x maximum leverage covenant "
            "alongside Series 2025-1 Class A-2 notes [@span:s:10K25:N12:P001]."
        )
        assert (
            scan_prose_for_smuggled_numbers(
                ok_prose, ledger, cited_span_ids=("s:10K25:N12:P001",)
            )
            == ()
        )

        # Shorthand "$595.6M" matches exact digits + million in cited span -> ALLOWED.
        ok_shorthand = "Revolver availability was $595.6M [@span:s:10K25:N12:P001]."
        assert (
            scan_prose_for_smuggled_numbers(
                ok_shorthand, ledger, cited_span_ids=("s:10K25:N12:P001",)
            )
            == ()
        )

        # Altered figure "$596.0 million" or "4.00x" NOT in cited span -> REJECTED!
        altered = "Revolver availability stood at $596.0 million under a 4.00x covenant [@span:s:10K25:N12:P001]."
        bad = scan_prose_for_smuggled_numbers(
            altered, ledger, cited_span_ids=("s:10K25:N12:P001",)
        )
        bad_frags = [f.fragment for f in bad]
        assert any("$596.0 million" in f for f in bad_frags)
        assert any("4.00x" in f for f in bad_frags)

        # Without citing s:10K25:N12:P001, "$595.6 million" and "3.75x" MUST still be rejected!
        uncited = "Revolver availability stood at $595.6 million under a 3.75x covenant."
        uncited_findings = scan_prose_for_smuggled_numbers(uncited, ledger, cited_span_ids=())
        assert len(uncited_findings) >= 2

    def test_m2_v1_anti_smuggling_false_alarm_regressions(self) -> None:
        # Regressions for EHC #01/#16 (space before %), BYD #02/#03 (to 1.00),
        # MSGE #70 / BALL #72 / UAL #25 (Year 1 / Years 4-5 / 12-month), OXY #20 ($5.9 billion.).
        base = _make_synthetic_ledger(include_face_conflict=False)
        ehc_cell = _make_cell(
            "c:10K25:T089:R08:C03",
            table_id="T089",
            raw_text="792.0",
            decimal_value="792.0",
            scale_exp=6,
            row_header_path=("Item 8 - Debt Footnote", "4.50 % Senior Notes due 2028"),
            col_header_path=("December 31, 2025",),
            extraction_source="HTML_TABLE_PARSER",
            byte_start=900,
            byte_end=905,
        )
        oxy_span = CanonicalSpan(
            span_id="s:10K25:ITEM7:P0004",
            filing_id=_FILING_ID,
            section_path=("Item 7 - Liquidity and Capital Resources",),
            canonical_text=(
                "The Company's planned 2026 capital expenditures are between $5.5 billion and $5.9 billion. "
                "The Credit Agreement requires a minimum coverage ratio of 2.50 to 1.00."
            ),
            raw_anchor=ByteAnchor(filing_id=_FILING_ID, raw_byte_start=4000, raw_byte_end=4200),
            char_to_raw_byte_map=((0, 4000), (160, 4180)),
        )
        ledger = base.model_copy(
            update={
                "cells": {**base.cells, ehc_cell.cell_id: ehc_cell},
                "spans": {**base.spans, oxy_span.span_id: oxy_span},
            }
        )

        prose = (
            "The 4.50% Senior Notes due 2028 carry [@cell:c:10K25:T089:R08:C03] across Year 1, "
            "Years 2-3, and Years 4-5 over a 12-month liquidity horizon (next 12 months). "
            "Planned 2026 capex is between $5.5 billion and $5.9 billion under a minimum 2.50 to 1.00 "
            "coverage covenant [@span:s:10K25:ITEM7:P0004]."
        )
        findings = scan_prose_for_smuggled_numbers(
            prose,
            ledger,
            cited_span_ids=("s:10K25:ITEM7:P0004",),
            cited_cell_ids=("c:10K25:T089:R08:C03",),
        )
        assert findings == ()

    def test_anti_smuggling_notes_coupon_not_sliced_and_multi_exhibits_allowed(self) -> None:
        # Regressions for VSAT lv4 ("the 2027 Notes 5.625%" sliced into "625%")
        # and UNIT COVENANT_TRAPS_4 ("Exhibits 4 and 10" leaving bare "10").
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        s1 = "s:10K25:N11:P001"

        # Exhibits 4 and 10 must be allowlisted cleanly without leaving "10".
        exh_prose = (
            "Credit agreements listed in Exhibits 4 and 10 (and Exhibit 4.1) were not ingested "
            f"[@span:{s1}]."
        )
        assert scan_prose_for_smuggled_numbers(exh_prose, ledger, cited_span_ids=(s1,)) == ()

        # Uncited coupon after "Notes" MUST be flagged intact as "5.625%" (never sliced into "625%").
        notes_prose = "The 2027 Notes 5.625% and 2028 Notes 6.500% mature later."
        findings = scan_prose_for_smuggled_numbers(notes_prose, ledger, cited_span_ids=())
        frags = [f.fragment for f in findings]
        assert "5.625%" in frags
        assert "6.500%" in frags
        assert "625%" not in frags
        assert "500%" not in frags


class TestAdversarialSwapConflictsAndDOnly:
    def test_entity_number_swap_and_year_swap_probes_rejected(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        alias_map = HandleAliasMap.from_ledger(ledger)
        c_lt_debt = alias_map.to_short("c:10K25:BS:R03:C01")  # Long-term debt
        c_cash = alias_map.to_short("c:10K25:BS:R01:C01")  # Cash and cash equivalents
        c_mat_2027 = alias_map.to_short("c:10K25:T14:R02:C01")  # 2027 maturity

        # Adversarial Probe 1: Prose names "Cash and cash equivalents" but binds to Long-term debt cell!
        swap_prop = ClaimProposal(
            claim_id="clm_entity_swap",
            module="LIQUIDITY_RUNWAY",
            prose_template=f"Cash and cash equivalents totaled [@{c_lt_debt}] at year-end 2025.",
        )
        # Adversarial Probe 2: Prose states "maturing in 2029" but binds to 2027 maturity cell!
        year_swap_prop = ClaimProposal(
            claim_id="clm_year_swap",
            module="MATURITY_WALL",
            prose_template=f"Scheduled debt maturities maturing in 2029 totaled [@{c_mat_2027}].",
        )
        # Adversarial Probe 3: Explicit expected_cell_labels mismatch.
        label_prop = ClaimProposal(
            claim_id="clm_label_swap",
            module="LIQUIDITY_RUNWAY",
            prose_template=f"Unrestricted liquidity stood at [@{c_lt_debt}].",
            expected_cell_labels={c_lt_debt: "Cash and cash equivalents"},
        )
        # Lock #3 Probe: Ungrounded alias "OPEB" not in cited span -> deterministic hint points to defining span!
        opeb_prop = ClaimProposal(
            claim_id="clm_opeb_alias",
            module="COVENANT_TRAPS",
            prose_template=f"Acme disclosed unfunded OPEB liabilities [@{alias_map.to_short('s:10K25:N11:P001')}].",
            referenced_entities=("OPEB",),
        )

        res = verify_workpaper(
            [swap_prop, year_swap_prop, label_prop, opeb_prop],
            [],
            ledger,
            alias_map=alias_map,
            turn_index=0,
        )
        assert len(res.admitted_claims) == 0
        by_id = {c.claim_id: c for c in res.withheld_claims}

        # Entity-number swap detected and suggests the true Cash handle as candidate_ref!
        tr_swap = by_id["clm_entity_swap"].repair_traces[0]
        assert tr_swap.violation_code == "UNGROUNDED_ENTITY"
        assert c_cash in tr_swap.candidate_refs
        assert tr_swap.repair_triggered is True

        # Year-swap detected!
        assert by_id["clm_year_swap"].repair_traces[0].violation_code == "UNGROUNDED_ENTITY"

        # Expected label swap detected and suggests Cash handle!
        tr_lbl = by_id["clm_label_swap"].repair_traces[0]
        assert tr_lbl.violation_code == "UNGROUNDED_ENTITY"
        assert c_cash in tr_lbl.candidate_refs

        # Lock #3 OPEB alias detected and suggests the defining OPEB span!
        tr_opeb = by_id["clm_opeb_alias"].repair_traces[0]
        assert tr_opeb.violation_code == "UNGROUNDED_ENTITY"
        assert alias_map.to_short("s:10K25:N15:P001") in tr_opeb.candidate_refs
        assert tr_opeb.repair_triggered is True

    def test_handle_bounded_lookback_prevents_multi_year_sentence_false_alarm(self) -> None:
        # Regression for RRC MW3: "with [@c_2026] due in 2026 and [@c_2027] due in 2027"
        # must NOT attribute "in 2026" to the following 2027 handle.
        base = _make_synthetic_ledger(include_face_conflict=False)
        c_2026 = _make_cell(
            "c:10K25:T14:R01:C01",
            table_id="T14",
            raw_text="200,000",
            decimal_value="200000",
            scale_exp=3,
            period_type="MATURITY_BUCKET",
            period_end="2026",
            row_header_path=("Item 8 - Debt Footnote", "2026"),
            col_header_path=("Principal Amount", "(in thousands)"),
            extraction_source="HTML_TABLE_PARSER",
            byte_start=550,
            byte_end=557,
        )
        ledger = base.model_copy(update={"cells": {**base.cells, c_2026.cell_id: c_2026}})
        amap = HandleAliasMap.from_ledger(ledger)
        s_2026 = amap.to_short("c:10K25:T14:R01:C01")
        s_2027 = amap.to_short("c:10K25:T14:R02:C01")
        prop = ClaimProposal(
            claim_id="clm_multi_year",
            module="MATURITY_WALL",
            prose_template=(
                f"Near-term maturities include [@{s_2026}] due in 2026 and [@{s_2027}] due in 2027."
            ),
        )
        res = verify_workpaper([prop], [], ledger, alias_map=amap, turn_index=0)
        assert len(res.admitted_claims) == 1
        assert res.admitted_claims[0].trust_tier == "DETERMINISTIC_EXACT"

    def test_candidate_cell_stuffing_guard_blocks_unrelated_numeric_matches(self) -> None:
        # Dedicated adversarial regression for M3-C Candidate-Cell Stuffing:
        # APA #65 ($2.0B revolver vs $1,959M Receivables), MGM #67 ($275M/$240M cash interest vs
        # ROU lease assets & income taxes), UAL #69 (1.0 ratio vs 1.00% PSP rate),
        # MSGE #70 / BALL #72 (bare 1 / 12 vs Basic EPS), BYD #78 ($400.0M Term A vs $400.4M Capex).
        base = _make_synthetic_ledger(include_face_conflict=False)
        decoys = {
            "c:10K25:BS:REC": _make_cell(
                "c:10K25:BS:REC",
                table_id="BS",
                raw_text="1,959",
                decimal_value="1959",
                scale_exp=6,
                row_header_path=("Consolidated Balance Sheet", "Receivables, net of allowance"),
                byte_start=1100,
                byte_end=1105,
            ),
            "c:10K25:LS:ROU": _make_cell(
                "c:10K25:LS:ROU",
                table_id="T69",
                raw_text="275,455",
                decimal_value="275455",
                scale_exp=3,
                row_header_path=("Item 8 - Leases Footnote", "ROU assets obtained in exchange for new lease liabilities"),
                extraction_source="HTML_TABLE_PARSER",
                byte_start=1200,
                byte_end=1207,
            ),
            "c:10K25:IS:TAX": _make_cell(
                "c:10K25:IS:TAX",
                table_id="IS",
                raw_text="240,093",
                decimal_value="240093",
                scale_exp=3,
                row_header_path=("Consolidated Statement of Operations", "Benefit (provision) for income taxes"),
                byte_start=1300,
                byte_end=1307,
            ),
            "c:10K25:T14:PSP": _make_cell(
                "c:10K25:T14:PSP",
                table_id="T14",
                raw_text="1.00",
                decimal_value="1.00",
                scale_exp=0,
                unit="PERCENT",
                row_header_path=("Item 8 - Debt Footnote", "PSP Notes"),
                col_header_path=("Interest Rate",),
                extraction_source="HTML_TABLE_PARSER",
                byte_start=1400,
                byte_end=1404,
            ),
            "c:10K25:IS:EPS1": _make_cell(
                "c:10K25:IS:EPS1",
                table_id="IS",
                raw_text="0.78",
                decimal_value="0.78",
                scale_exp=0,
                row_header_path=("Consolidated Statement of Operations", "Earnings per share: Basic (in dollars per share)"),
                byte_start=1500,
                byte_end=1504,
            ),
            "c:10K25:IS:EPS12": _make_cell(
                "c:10K25:IS:EPS12",
                table_id="IS",
                raw_text="11.73",
                decimal_value="11.73",
                scale_exp=0,
                unit="OTHER",
                row_header_path=("Consolidated Statement of Operations", "Earnings per share: Basic - discontinued operations"),
                byte_start=1600,
                byte_end=1605,
            ),
            "c:10K25:CF:CAPEX": _make_cell(
                "c:10K25:CF:CAPEX",
                table_id="CF",
                raw_text="400.4",
                decimal_value="400.4",
                scale_exp=6,
                row_header_path=("Consolidated Statement of Cash Flows", "Capital expenditures"),
                byte_start=1700,
                byte_end=1705,
            ),
        }
        ledger = base.model_copy(update={"cells": {**base.cells, **decoys}})
        amap = HandleAliasMap.from_ledger(ledger)
        s1 = amap.to_short("s:10K25:N11:P001")

        probes = [
            ClaimProposal(
                claim_id="stuff_revolver",
                module="LIQUIDITY_RUNWAY",
                prose_template=f"The company maintains a $2.0 billion revolving credit facility [@{s1}].",
            ),
            ClaimProposal(
                claim_id="stuff_interest",
                module="LEVERAGE_COVERAGE",
                prose_template=f"Expected cash interest payments are $275 million and $240 million [@{s1}].",
            ),
            ClaimProposal(
                claim_id="stuff_ratio",
                module="COVENANT_TRAPS",
                prose_template=f"Collateral coverage ratio must remain at least 1.0 [@{s1}].",
            ),
            ClaimProposal(
                claim_id="stuff_eps",
                module="LIQUIDITY_RUNWAY",
                prose_template=f"Maturity tranche 1 has a 12 month window [@{s1}].",
            ),
            ClaimProposal(
                claim_id="stuff_capex",
                module="LIQUIDITY_RUNWAY",
                prose_template=f"The delayed-draw Term A loan facility permits a $400.0 million draw [@{s1}].",
            ),
        ]
        res = verify_workpaper(probes, [], ledger, alias_map=amap, turn_index=0)
        assert len(res.admitted_claims) == 0
        for claim in res.withheld_claims:
            assert claim.repair_traces, f"Expected SMUGGLED_NUMBER trace on {claim.claim_id}"
            for tr in claim.repair_traces:
                assert tr.violation_code == "SMUGGLED_NUMBER"
                assert tr.candidate_refs == (), f"Cell stuffing leaked on {claim.claim_id}: {tr.candidate_refs}"
                assert tr.deterministic_hint is None
                assert tr.repair_triggered is False
        assert res.claims_needing_repair == ()

    def test_ungrounded_entity_grounded_in_cited_cell_headers_and_post_modifiers(self) -> None:
        # Regressions for APA #12 (singular/plural in cited TypedCell), TRGP #13 (post-modifier
        # "[@c_cash] in cash on hand, [@c_rev]"), CAR #09 (single word in issuer name).
        base = _make_synthetic_ledger(include_face_conflict=False)
        extra = {
            "c:10K25:CF:DIST": _make_cell(
                "c:10K25:CF:DIST",
                table_id="CF",
                raw_text="430",
                decimal_value="430",
                scale_exp=6,
                period_type="DURATION",
                row_header_path=("Cash Flows", "Distributions to noncontrolling interest"),
                byte_start=1800,
                byte_end=1803,
            ),
            "c:10K25:T21:CASH": _make_cell(
                "c:10K25:T21:CASH",
                table_id="T21",
                raw_text="203.2",
                decimal_value="203.2",
                scale_exp=6,
                row_header_path=("Item 7 - Liquidity and Capital Resources", "Cash on hand"),
                extraction_source="HTML_TABLE_PARSER",
                byte_start=1900,
                byte_end=1905,
            ),
        }
        ledger = base.model_copy(update={"cells": {**base.cells, **extra}})
        amap = HandleAliasMap.from_ledger(ledger)
        c_dist = amap.to_short("c:10K25:CF:DIST")
        c_cash_hand = amap.to_short("c:10K25:T21:CASH")
        c_lt = amap.to_short("c:10K25:BS:R03:C01")

        p1 = ClaimProposal(
            claim_id="clm_plural_cell",
            module="LIQUIDITY_RUNWAY",
            prose_template=f"Cash generation funded [@{c_dist}] in distributions to noncontrolling interests.",
            referenced_entities=("distributions to noncontrolling interests",),
        )
        p2 = ClaimProposal(
            claim_id="clm_post_mod",
            module="LIQUIDITY_RUNWAY",
            prose_template=f"Liquidity included [@{c_cash_hand}] in cash on hand, [@{c_lt}] of long-term debt.",
        )
        res = verify_workpaper([p1, p2], [], ledger, alias_map=amap, turn_index=0)
        assert len(res.admitted_claims) == 2

    def test_cash_conflict_ignores_beginning_of_year_and_duration_increase_lines(self) -> None:
        # Regressions for EHC #36 (beginning-of-year cash) and BYD #41 (Increase in cash DURATION line).
        base = _make_synthetic_ledger(include_face_conflict=False)
        # Replace CF ending restricted cash with beginning-of-year and DURATION increase lines only.
        clean_cells = {
            cid: c for cid, c in base.cells.items() if cid != "c:10K25:CF:R01:C01"
        }
        clean_cells["c:10K25:CF:BEG"] = _make_cell(
            "c:10K25:CF:BEG",
            table_id="CF",
            raw_text="102.9",
            decimal_value="102.9",
            scale_exp=6,
            period_type="INSTANT",
            period_end="2025-12-31",
            row_header_path=(
                "Consolidated Statement of Cash Flows",
                "Cash, cash equivalents, and restricted cash at beginning of year",
            ),
            xbrl_tag="us-gaap:CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
            byte_start=2100,
            byte_end=2105,
        )
        clean_cells["c:10K25:CF:INC"] = _make_cell(
            "c:10K25:CF:INC",
            table_id="CF",
            raw_text="37.4",
            decimal_value="37.4",
            scale_exp=6,
            period_type="DURATION",
            period_end="2025-12-31",
            row_header_path=(
                "Consolidated Statement of Cash Flows",
                "Increase in cash, cash equivalents and restricted cash",
            ),
            byte_start=2200,
            byte_end=2204,
        )
        ledger = base.model_copy(update={"cells": clean_cells})
        assert detect_ledger_conflicts(ledger) == ()

    def test_cash_conflict_ignores_standalone_restricted_cash_on_balance_sheet(self) -> None:
        # Regression for UNIT IX_BS:0004: standalone us-gaap:RestrictedCash ($80.6M) must NOT be
        # mislabeled as "Total Cash & Restricted Cash" against Cash and cash equivalents ($53.5M).
        base = _make_synthetic_ledger(include_face_conflict=False)
        clean_cells = {
            cid: c for cid, c in base.cells.items() if cid != "c:10K25:CF:R01:C01"
        }
        clean_cells["c:10K25:BS:RCASH"] = _make_cell(
            "c:10K25:BS:RCASH",
            table_id="IX_BS",
            raw_text="80.6",
            decimal_value="80.6",
            scale_exp=6,
            period_type="INSTANT",
            period_end="2025-12-31",
            row_header_path=("Consolidated Balance Sheet", "Restricted cash"),
            xbrl_tag="us-gaap:RestrictedCash",
            byte_start=2300,
            byte_end=2304,
        )
        ledger = base.model_copy(update={"cells": clean_cells})
        assert detect_ledger_conflicts(ledger) == ()

    def test_ast_operand_semantic_guard_blocks_revolver_bound_to_total_liabilities(self) -> None:
        # Regression for RRC claim_4 m7: revolver_avail bound to us-gaap:Liabilities ($3,103.3M)
        # must fail with UNGROUNDED_ENTITY so MATH_MISMATCH cannot rescue it by overwriting display!
        base = _make_synthetic_ledger(include_face_conflict=False)
        tot_liab = _make_cell(
            "c:10K25:BS:LIAB",
            table_id="IX_BS",
            raw_text="3,103,267",
            decimal_value="3103267",
            scale_exp=3,
            row_header_path=("Liabilities", "Total liabilities"),
            xbrl_tag="us-gaap:Liabilities",
            byte_start=2400,
            byte_end=2409,
        )
        ledger = base.model_copy(update={"cells": {**base.cells, tot_liab.cell_id: tot_liab}})
        amap = HandleAliasMap.from_ledger(ledger, metric_ids=["m:liq"])

        m_corrupt = DerivedMetricAST(
            metric_id=amap.to_short("m:liq"),
            label="Unrestricted Cash & Revolver Availability",
            basis="NON_GAAP_MANAGEMENT",
            formula_expr="cash + revolver_avail",
            operands={
                "cash": ASTOperand(ref_type="CELL", ref_id=amap.to_short("c:10K25:BS:R01:C01")),
                "revolver_avail": ASTOperand(ref_type="CELL", ref_id=amap.to_short("c:10K25:BS:LIAB")),
            },
            result_unit="USD",
            claimed_display="$3,353.3M",
        )
        prop = ClaimProposal(
            claim_id="clm_corrupt_m7",
            module="LIQUIDITY_RUNWAY",
            prose_template=f"Total liquidity stood at [@{amap.to_short('m:liq')}].",
        )
        res = verify_workpaper([prop], [m_corrupt], ledger, alias_map=amap, turn_index=0)
        assert len(res.admitted_claims) == 0
        codes = [tr.violation_code for tr in res.withheld_claims[0].repair_traces]
        assert "UNGROUNDED_ENTITY" in codes

    def test_inline_metric_label_guard_catches_working_capital_metric_stuffing(self) -> None:
        # Regression for VSAT l4: m5 (Operating Cash Flow Less Capex) and m7 (Debt Due Next 12 Months)
        # stuffed into a "Working capital ... compared to ..." sentence MUST fire UNGROUNDED_ENTITY.
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        amap = HandleAliasMap.from_ledger(ledger, metric_ids=["m:fcf", "m:mat"])
        m_fcf = DerivedMetricAST(
            metric_id=amap.to_short("m:fcf"),
            label="Operating Cash Flow Less Capex",
            basis="NON_GAAP_MANAGEMENT",
            formula_expr="oi",
            operands={"oi": ASTOperand(ref_type="CELL", ref_id=amap.to_short("c:10K25:IS:R01:C01"))},
            result_unit="USD",
            claimed_display="$257M",
        )
        m_mat = DerivedMetricAST(
            metric_id=amap.to_short("m:mat"),
            label="Debt Due Next 12 Months (Principal)",
            basis="GAAP",
            formula_expr="mat",
            operands={"mat": ASTOperand(ref_type="CELL", ref_id=amap.to_short("c:10K25:T14:R02:C01"))},
            result_unit="USD",
            claimed_display="$450M",
        )
        prop = ClaimProposal(
            claim_id="clm_vsat_l4",
            module="LIQUIDITY_RUNWAY",
            prose_template=(
                f"Working capital as of December 31, 2025 was [@{amap.to_short('m:fcf')}], "
                f"compared to [@{amap.to_short('m:mat')}] at year-end 2024."
            ),
        )
        res = verify_workpaper([prop], [m_fcf, m_mat], ledger, alias_map=amap, turn_index=0)
        assert len(res.admitted_claims) == 0
        ent_traces = [tr for tr in res.withheld_claims[0].repair_traces if tr.violation_code == "UNGROUNDED_ENTITY"]
        assert len(ent_traces) == 2

    def test_diagnose_year_token_bypass_closed_and_directional_guard_enforced(self) -> None:
        # Regressions for ef53e4f bugs:
        # (1) "2025" year token must NOT match an unrelated 2025 cell (e.g., Operating income)
        # (2) Empty clause_context fails closed (returns ())
        # (3) "10% decline" must NOT suggest an "Increase in Commodity Price" cell
        # (4) Sharp MATH_MISMATCH (>25%) tells repair to verify operands before overwriting display
        base = _make_synthetic_ledger(include_face_conflict=False)
        inc_cell = _make_cell(
            "c:10K25:T45:INC",
            table_id="T45",
            raw_text="10",
            decimal_value="10",
            scale_exp=0,
            unit="PERCENT",
            row_header_path=("Item 7 - Liquidity", "Sensitivity"),
            col_header_path=("Increase in Commodity Price of",),
            extraction_source="HTML_TABLE_PARSER",
            byte_start=2500,
            byte_end=2502,
        )
        dec_cell = _make_cell(
            "c:10K25:T45:DEC",
            table_id="T45",
            raw_text="10",
            decimal_value="10",
            scale_exp=0,
            unit="PERCENT",
            row_header_path=("Item 7 - Liquidity", "Sensitivity"),
            col_header_path=("Decrease in Commodity Price of",),
            extraction_source="HTML_TABLE_PARSER",
            byte_start=2600,
            byte_end=2602,
        )
        ledger = base.model_copy(
            update={"cells": {**base.cells, inc_cell.cell_id: inc_cell, dec_cell.cell_id: dec_cell}}
        )
        amap = HandleAliasMap.from_ledger(ledger, metric_ids=["m:sharp"])
        s1 = amap.to_short("s:10K25:N11:P001")

        # (1) Unrelated 2025 clause with "$257 million" must NOT match Operating income solely via "2025"!
        p_year = ClaimProposal(
            claim_id="clm_yr_bypass",
            module="COVENANT_TRAPS",
            prose_template=f"In 2025, antitrust litigation reserves totaled $257 million [@{s1}].",
        )
        # (3) "10% decline in commodity prices" suggests ONLY Decrease cell, NEVER Increase cell!
        p_dir = ClaimProposal(
            claim_id="clm_dir_guard",
            module="LIQUIDITY_RUNWAY",
            prose_template=f"A 10% decline in commodity prices impacts sensitivity [@{s1}].",
        )
        # (4) Sharp MATH_MISMATCH (>25%): computed $1,482M vs claimed $500M -> operand-check hint!
        m_sharp = DerivedMetricAST(
            metric_id=amap.to_short("m:sharp"),
            label="Total Debt",
            basis="GAAP",
            formula_expr="a + b",
            operands={
                "a": ASTOperand(ref_type="CELL", ref_id=amap.to_short("c:10K25:BS:R02:C01")),
                "b": ASTOperand(ref_type="CELL", ref_id=amap.to_short("c:10K25:BS:R03:C01")),
            },
            result_unit="USD",
            claimed_display="$500M",
        )
        p_sharp = ClaimProposal(
            claim_id="clm_sharp",
            module="LEVERAGE_COVERAGE",
            prose_template=f"Total debt stood at [@{amap.to_short('m:sharp')}].",
        )
        res = verify_workpaper([p_year, p_dir, p_sharp], [m_sharp], ledger, alias_map=amap, turn_index=0)
        by_id = {c.claim_id: c for c in res.withheld_claims}

        # Year-token bypass blocked!
        assert by_id["clm_yr_bypass"].repair_traces[0].candidate_refs == ()
        assert by_id["clm_yr_bypass"].repair_traces[0].deterministic_hint is None

        # Directional guard: DEC suggested, INC blocked!
        dir_cands = by_id["clm_dir_guard"].repair_traces[0].candidate_refs
        assert amap.to_short("c:10K25:T45:DEC") in dir_cands
        assert amap.to_short("c:10K25:T45:INC") not in dir_cands

        # Sharp math divergence hint explicitly instructs checking operand handles first!
        sharp_hint = by_id["clm_sharp"].repair_traces[0].deterministic_hint or ""
        assert "operand" in sharp_hint.lower()
        assert "do not blindly overwrite" in sharp_hint.lower()

    def test_face_vs_carrying_and_cash_restricted_conflicts_flagged(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=True)
        alias_map = HandleAliasMap.from_ledger(ledger)
        c_lt_debt = alias_map.to_short("c:10K25:BS:R03:C01")
        c_cash = alias_map.to_short("c:10K25:BS:R01:C01")

        # Ledger detects both FACE_VS_CARRYING ($1,482M vs $1,520M = $38M / 2.5%)
        # and Cash vs Cash+Restricted ($250M vs $290M = $40M / 13.79%).
        pairs = detect_ledger_conflicts(ledger)
        types = {p.conflict_type for p in pairs}
        assert "FACE_VS_CARRYING" in types
        assert "RESTRICTED_VS_UNRESTRICTED_CASH" in types
        assert "TABLE_VS_PROSE_MISMATCH" not in types

        prop_debt = ClaimProposal(
            claim_id="clm_bs_debt",
            module="LEVERAGE_COVERAGE",
            prose_template=f"Long-term debt carrying value stood at [@{c_lt_debt}] in 2025.",
        )
        prop_cash = ClaimProposal(
            claim_id="clm_bs_cash",
            module="LIQUIDITY_RUNWAY",
            prose_template=f"Unrestricted cash and cash equivalents stood at [@{c_cash}] in 2025.",
        )
        res = verify_workpaper([prop_debt, prop_cash], [], ledger, alias_map=alias_map, turn_index=0)
        assert len(res.admitted_claims) == 2
        by_id = {c.claim_id: c for c in res.admitted_claims}

        assert by_id["clm_bs_debt"].trust_tier == "CONFLICT_FLAGGED"
        assert by_id["clm_bs_debt"].conflicts[0].conflict_type == "FACE_VS_CARRYING"
        assert by_id["clm_bs_debt"].conflicts[0].conflicting_ref_id == "c:10K25:T14:R09:C01"

        assert by_id["clm_bs_cash"].trust_tier == "CONFLICT_FLAGGED"
        assert by_id["clm_bs_cash"].conflicts[0].conflict_type == "RESTRICTED_VS_UNRESTRICTED_CASH"
        assert by_id["clm_bs_cash"].conflicts[0].conflicting_ref_id == "c:10K25:CF:R01:C01"

    def test_d_only_repair_triggers_only_with_hint_at_turn0_and_withholds_cleanly_at_turn1(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        alias_map = HandleAliasMap.from_ledger(ledger)
        c_mat = alias_map.to_short("c:10K25:T14:R02:C01")  # $450M

        # Case A: Smuggled "$450M" MATCHES c:10K25:T14:R02:C01 -> actionable hint -> repair_triggered=True on turn 0!
        prop_matchable = ClaimProposal(
            claim_id="clm_smug_match",
            module="MATURITY_WALL",
            prose_template="Debt maturing in 2027 totaled $450M.",
            cited_span_ids=(alias_map.to_short("s:10K25:N11:P001"),),
        )
        # Case B: Hallucinated "$9,876M" matches ZERO cells in FilingLedger -> hint=None -> D_only skips retry!
        prop_hallucinated = ClaimProposal(
            claim_id="clm_smug_ghost",
            module="MATURITY_WALL",
            prose_template="Debt maturing in 2027 totaled $9,876M.",
            cited_span_ids=(alias_map.to_short("s:10K25:N11:P001"),),
        )

        res_t0 = verify_workpaper(
            [prop_matchable, prop_hallucinated],
            [],
            ledger,
            alias_map=alias_map,
            turn_index=0,
        )
        by_id_t0 = {c.claim_id: c for c in res_t0.claims}

        tr_match = by_id_t0["clm_smug_match"].repair_traces[0]
        assert tr_match.violation_code == "SMUGGLED_NUMBER"
        assert tr_match.deterministic_hint is not None
        assert c_mat in tr_match.candidate_refs
        assert tr_match.repair_triggered is True
        assert tr_match.post_repair_outcome is None

        tr_ghost = by_id_t0["clm_smug_ghost"].repair_traces[0]
        assert tr_ghost.violation_code == "SMUGGLED_NUMBER"
        assert tr_ghost.deterministic_hint is None
        assert tr_ghost.candidate_refs == ()
        assert tr_ghost.repair_triggered is False
        assert tr_ghost.post_repair_outcome == "WITHHELD"

        # Only the actionable claim is scheduled for turn-1 repair!
        assert res_t0.claims_needing_repair == ("clm_smug_match",)

        # Case C: On turn_index=1, even an actionable violation NEVER triggers another repair turn;
        # it is cleanly withheld as UNVERIFIED_WITHHELD without [REDACTED] holes.
        res_t1 = verify_workpaper(
            [prop_matchable],
            [],
            ledger,
            alias_map=alias_map,
            turn_index=1,
        )
        claim_t1 = res_t1.claims[0]
        assert claim_t1.trust_tier == "UNVERIFIED_WITHHELD"
        assert "[REDACTED]" not in claim_t1.prose_template
        assert claim_t1.repair_traces[0].turn_index == 1
        assert claim_t1.repair_traces[0].deterministic_hint is not None
        assert claim_t1.repair_traces[0].repair_triggered is False
        assert claim_t1.repair_traces[0].post_repair_outcome == "STILL_FAILED"
        assert res_t1.repair_requests == ()


class TestRealCachedFilingSmoke:
    def test_end_to_end_verification_on_real_cached_dev_20_ledger(self) -> None:
        cache_dir = Path("data/cache/0002020795")
        manifests = sorted(cache_dir.glob("*/manifest.json")) if cache_dir.exists() else []
        if not manifests:
            pytest.skip("Cached dev_20 filing for UNIT (0002020795) not present locally.")

        pinned = PinnedFiling.model_validate_json(manifests[0].read_text(encoding="utf-8"))
        ledger, _alias_map, *_ = build_filing_ledger(filing=pinned, issuer_name="Uniti Group Inc.")

        # Select real Track A USD cells and a real Track B USD cell + real CanonicalSpan.
        usd_a = [
            c
            for c in ledger.cells.values()
            if c.extraction_source == "IXBRL" and c.unit == "USD" and c.decimal_value > 0
        ]
        usd_b = [
            c
            for c in ledger.cells.values()
            if c.extraction_source == "HTML_TABLE_PARSER"
            and c.unit == "USD"
            and c.decimal_value > 0
        ]
        assert len(usd_a) >= 2
        assert len(usd_b) >= 1
        assert len(ledger.spans) >= 1

        cell_a1, cell_a2 = usd_a[0], usd_a[1]
        cell_b1 = usd_b[0]
        span_1 = next(iter(ledger.spans.values()))

        # Extend alias map with 2 derived metrics (1 valid sum, 1 intentionally wrong math).
        full_alias = HandleAliasMap.from_ledger(ledger, metric_ids=["m:real_sum", "m:real_bad"])
        s_a1 = full_alias.to_short(cell_a1.cell_id)
        s_a2 = full_alias.to_short(cell_a2.cell_id)
        s_b1 = full_alias.to_short(cell_b1.cell_id)
        s_sp = full_alias.to_short(span_1.span_id)
        m_ok_short = full_alias.to_short("m:real_sum")
        m_bad_short = full_alias.to_short("m:real_bad")

        exact_sum_m = (cell_a1.scaled_value + cell_a2.scaled_value) / Decimal(1_000_000)
        display_ok = f"${exact_sum_m.quantize(Decimal('0.01'))}M"

        metrics = [
            DerivedMetricAST(
                metric_id=m_ok_short,
                label="Combined Real Balances",
                basis="ANALYST_BRIDGE",
                formula_expr="x + y",
                operands={
                    "x": ASTOperand(ref_type="CELL", ref_id=s_a1),
                    "y": ASTOperand(ref_type="CELL", ref_id=s_a2),
                },
                result_unit="USD",
                claimed_display=display_ok,
            ),
            DerivedMetricAST(
                metric_id=m_bad_short,
                label="Broken Real Balance",
                basis="ANALYST_BRIDGE",
                formula_expr="x + y",
                operands={
                    "x": ASTOperand(ref_type="CELL", ref_id=s_a1),
                    "y": ASTOperand(ref_type="CELL", ref_id=s_a2),
                },
                result_unit="USD",
                claimed_display="$999,999.99M",
            ),
        ]

        # Build a smuggled prose string using cell_b1's exact scaled millions value.
        b1_m = (cell_b1.scaled_value / Decimal(1_000_000)).normalize()
        b1_str = f"${format(b1_m, 'f')}M"

        proposals = [
            ClaimProposal(
                claim_id="real_exact",
                module="MATURITY_WALL",
                prose_template=f"Per Form 10-K disclosure, reported schedule balance was [@{s_b1}] [@{s_sp}].",
            ),
            ClaimProposal(
                claim_id="real_derived",
                module="LEVERAGE_COVERAGE",
                prose_template=f"Combined reported balance totaled [@{m_ok_short}] [@{s_sp}].",
            ),
            ClaimProposal(
                claim_id="real_smuggled",
                module="MATURITY_WALL",
                prose_template=f"Reported {cell_b1.row_header_path[-1]} was {b1_str} [@{s_sp}].",
            ),
            ClaimProposal(
                claim_id="real_bad_math",
                module="LEVERAGE_COVERAGE",
                prose_template=f"Combined reported balance totaled [@{m_bad_short}] [@{s_sp}].",
            ),
        ]

        res = verify_workpaper(proposals, metrics, ledger, alias_map=full_alias, turn_index=0)
        by_id = {c.claim_id: c for c in res.claims}

        assert by_id["real_exact"].trust_tier in ("DETERMINISTIC_EXACT", "CONFLICT_FLAGGED")
        assert by_id["real_derived"].trust_tier in ("DERIVED_AST", "CONFLICT_FLAGGED")
        assert res.metrics["m:real_sum"].verification_status == "VERIFIED"

        # Smuggled real value must be caught and diagnose() must suggest cell_b1's short alias!
        assert by_id["real_smuggled"].trust_tier == "UNVERIFIED_WITHHELD"
        smug_tr = by_id["real_smuggled"].repair_traces[0]
        assert smug_tr.violation_code == "SMUGGLED_NUMBER"
        assert s_b1 in smug_tr.candidate_refs
        assert smug_tr.repair_triggered is True

        # Broken math must be caught with exact computed Decimal in deterministic_hint!
        assert by_id["real_bad_math"].trust_tier == "UNVERIFIED_WITHHELD"
        math_tr = by_id["real_bad_math"].repair_traces[0]
        assert math_tr.violation_code == "MATH_MISMATCH"
        assert math_tr.deterministic_hint is not None
        assert math_tr.repair_triggered is True


class TestIdUnknownPrefixGuard:
    def test_uncited_claim_ids_do_not_trigger_c_handle_hint(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        alias_map = HandleAliasMap.from_ledger(ledger)

        proposals = [
            ClaimProposal(
                claim_id="claim_12",
                module="COVENANT_TRAPS",
                prose_template="No financial covenants were disclosed in the reviewed passages.",
            ),
            ClaimProposal(
                claim_id="claim_13",
                module="MATURITY_WALL",
                prose_template="Senior credit agreement exhibit was excluded from scope.",
            ),
            ClaimProposal(
                claim_id="bad_handle_claim",
                module="LEVERAGE_COVERAGE",
                prose_template="Total long-term debt was [@c999].",
            ),
        ]

        res = verify_workpaper(proposals, [], ledger, alias_map=alias_map, turn_index=0)
        by_id = {c.claim_id: c for c in res.claims}

        for cid in ("claim_12", "claim_13"):
            claim = by_id[cid]
            assert claim.trust_tier == "UNVERIFIED_WITHHELD"
            id_traces = [t for t in claim.repair_traces if t.violation_code == "ID_UNKNOWN"]
            assert id_traces
            for tr in id_traces:
                assert tr.deterministic_hint is not None
                assert "Use a valid 'c' handle" not in tr.deterministic_hint
                assert "HandleAliasMap" in tr.deterministic_hint

        # Genuine unknown short handle c999 MUST still emit the 'c' handle range hint.
        bad = by_id["bad_handle_claim"]
        assert bad.trust_tier == "UNVERIFIED_WITHHELD"
        c999_traces = [t for t in bad.repair_traces if t.violation_code == "ID_UNKNOWN" and t.offending_fragment == "c999"]
        assert c999_traces
        assert c999_traces[0].deterministic_hint is not None
        assert "Use a valid 'c' handle" in c999_traces[0].deterministic_hint

    def test_span_only_claim_receives_span_quoted_tier_not_deterministic_exact(self) -> None:
        ledger = _make_synthetic_ledger(include_face_conflict=False)
        alias_map = HandleAliasMap.from_ledger(ledger)
        s_debt = alias_map.to_short("s:10K25:N11:P001")
        c_mat = alias_map.to_short("c:10K25:T14:R02:C01")

        proposals = [
            ClaimProposal(
                claim_id="span_only",
                module="COVENANT_TRAPS",
                prose_template=(
                    f"Acme Holdings Inc. issued 5.500% Senior Notes due 2028 under a springing "
                    f"leverage covenant in the Revolving Credit Facility [@{s_debt}]."
                ),
            ),
            ClaimProposal(
                claim_id="cell_bound",
                module="MATURITY_WALL",
                prose_template=f"Maturities in 2027 totaled [@{c_mat}] [@{s_debt}].",
            ),
        ]

        res = verify_workpaper(proposals, [], ledger, alias_map=alias_map, turn_index=0)
        by_id = {c.claim_id: c for c in res.claims}
        assert by_id["span_only"].trust_tier == "SPAN_QUOTED"
        assert by_id["span_only"].cited_cell_ids == ()
        assert len(by_id["span_only"].cited_span_ids) == 1
        assert by_id["cell_bound"].trust_tier == "DETERMINISTIC_EXACT"
        assert len(by_id["cell_bound"].cited_cell_ids) == 1
