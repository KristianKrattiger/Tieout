"""Offline unit tests for render.py, runner.py, and redaction_baseline.py (zero network calls)."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

from tieout.propose import (
    LLMResponse,
    render_ledger_for_proposer,
    run_proposer_pipeline,
)
from tieout.schemas import (
    ByteAnchor,
    CanonicalSpan,
    FilingLedger,
    HandleAliasMap,
    NotReadEntry,
    PinnedFiling,
    TypedCell,
)

_FAKE_SHA = "b" * 64
_FILING_ID = "10K25"
_CIK = "0001234567"


def _make_ledger() -> FilingLedger:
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
    cells = {
        "c:10K25:IX_BS:R01:C01": TypedCell(
            cell_id="c:10K25:IX_BS:R01:C01",
            filing_id=_FILING_ID,
            table_id="IX_BS",
            raw_text="250",
            decimal_value=Decimal(250),
            scale_exp=6,
            unit="USD",
            period_type="INSTANT",
            period_end="2025-12-31",
            row_header_path=("Consolidated Balance Sheet", "Cash and cash equivalents"),
            col_header_path=("2025-12-31",),
            xbrl_tag="us-gaap:CashAndCashEquivalentsAtCarryingValue",
            source_anchor=ByteAnchor(filing_id=_FILING_ID, raw_byte_start=100, raw_byte_end=103),
            extraction_source="IXBRL",
        ),
        "c:10K25:IX_BS:R02:C01": TypedCell(
            cell_id="c:10K25:IX_BS:R02:C01",
            filing_id=_FILING_ID,
            table_id="IX_BS",
            raw_text="1,250",
            decimal_value=Decimal(1250),
            scale_exp=6,
            unit="USD",
            period_type="INSTANT",
            period_end="2025-12-31",
            row_header_path=("Consolidated Balance Sheet", "Long-term debt"),
            col_header_path=("2025-12-31",),
            xbrl_tag="us-gaap:LongTermDebtNoncurrent",
            source_anchor=ByteAnchor(filing_id=_FILING_ID, raw_byte_start=200, raw_byte_end=205),
            extraction_source="IXBRL",
        ),
        "c:10K25:T14:R01:C01": TypedCell(
            cell_id="c:10K25:T14:R01:C01",
            filing_id=_FILING_ID,
            table_id="T14",
            raw_text="450,000",
            decimal_value=Decimal(450000),
            scale_exp=3,
            unit="USD",
            period_type="MATURITY_BUCKET",
            period_end="2027",
            row_header_path=("Item 8 - Debt Footnote", "2027"),
            col_header_path=("Principal Amount", "(in thousands)"),
            source_anchor=ByteAnchor(filing_id=_FILING_ID, raw_byte_start=300, raw_byte_end=307),
            extraction_source="HTML_TABLE_PARSER",
        ),
    }
    spans = {
        "s:10K25:N11:P001": CanonicalSpan(
            span_id="s:10K25:N11:P001",
            filing_id=_FILING_ID,
            section_path=("Item 8 - Debt Footnote",),
            canonical_text=(
                "The Revolving Credit Facility includes a springing maximum net leverage covenant."
            ),
            raw_anchor=ByteAnchor(filing_id=_FILING_ID, raw_byte_start=1000, raw_byte_end=1100),
            char_to_raw_byte_map=((0, 1000), (80, 1090)),
        )
    }
    not_read = (
        NotReadEntry(
            entry_id="nr:10K25:exh:001",
            filing_id=_FILING_ID,
            reason="EXCLUDED_EXHIBIT",
            location_hint="Exhibit 10.4",
            detail="Credit agreement exhibit not ingested in v1 single-10-K scope.",
        ),
    )
    return FilingLedger(
        ledger_id="ledger:acme:10K25",
        issuer_cik=_CIK,
        issuer_name="Acme Holdings Inc.",
        issuer_aliases=("Acme",),
        parser_version="test-v1",
        filings={_FILING_ID: filing},
        cells=cells,
        spans=spans,
        not_read=not_read,
    )


class _ScriptedProvider:
    provider = "claude"
    model = "claude-haiku-4-5"

    def __init__(self, responses: list[dict[str, Any]]) -> None:
        self._responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    def generate(
        self,
        *,
        user_prompt: str,
        system_prompt: str | None = None,
        json_mode: bool = True,
        json_schema: dict[str, Any] | None = None,
        max_tokens: int = 4096,
    ) -> LLMResponse:
        self.calls.append(
            {
                "user_prompt": user_prompt,
                "system_prompt": system_prompt,
                "json_mode": json_mode,
                "json_schema": json_schema,
                "max_tokens": max_tokens,
            }
        )
        payload = self._responses.pop(0)
        return LLMResponse(
            provider="claude",
            model=self.model,
            raw_text="{}",
            parsed_json=payload,
            input_tokens=1000,
            output_tokens=200,
            latency_ms=150,
        )


def test_render_ledger_includes_tables_scales_spans_and_not_read() -> None:
    ledger = _make_ledger()
    amap = HandleAliasMap.from_ledger(ledger)
    rendered = render_ledger_for_proposer(ledger, amap)

    assert "($ in millions)" in rendered.text
    assert "($ in thousands)" in rendered.text
    assert f"[{amap.to_short('c:10K25:IX_BS:R01:C01')}]" in rendered.text
    assert f"[{amap.to_short('c:10K25:T14:R01:C01')}]" in rendered.text
    assert f"[{amap.to_short('s:10K25:N11:P001')}]" in rendered.text
    assert "EXCLUDED_EXHIBIT" in rendered.text
    assert rendered.track_a_tables == 1
    assert rendered.track_b_tables == 1
    assert rendered.cell_count == 3
    assert rendered.span_count == 1
    assert rendered.not_read_count == 1
    assert rendered.approx_tokens > 0


def test_runner_turn0_passthrough_skips_turn1_when_all_pass() -> None:
    ledger = _make_ledger()
    amap = HandleAliasMap.from_ledger(ledger)
    c_cash = amap.to_short("c:10K25:IX_BS:R01:C01")
    c_debt = amap.to_short("c:10K25:IX_BS:R02:C01")
    s1 = amap.to_short("s:10K25:N11:P001")

    t0_payload = {
        "derived_metrics": [
            {
                "metric_id": "m1",
                "label": "Net Debt",
                "basis": "ANALYST_BRIDGE",
                "formula_expr": "debt - cash",
                "operands": [
                    {"var_name": "debt", "ref_type": "CELL", "ref_id": c_debt},
                    {"var_name": "cash", "ref_type": "CELL", "ref_id": c_cash},
                ],
                "result_unit": "USD",
                "claimed_display": "$1,000M",
            }
        ],
        "claims": [
            {
                "claim_id": "clm_1",
                "module": "LEVERAGE_COVERAGE",
                "prose_template": f"Net debt stood at [@m1] in 2025 [@{s1}].",
                "cited_cell_ids": [],
                "cited_span_ids": [s1],
                "cited_metric_ids": ["m1"],
            }
        ],
    }
    prov = _ScriptedProvider([t0_payload])
    res = run_proposer_pipeline(ticker="ACME", ledger=ledger, provider=prov, base_alias_map=amap)

    assert len(prov.calls) == 1
    assert res.repair_called is False
    assert res.turn1_response is None
    assert res.final_admitted_count == 1
    assert res.final_claims[0].trust_tier == "DERIVED_AST"
    assert res.redaction_baseline.claim_retention_rate == 1.0


def test_runner_d_only_skips_turn1_when_hint_is_none() -> None:
    ledger = _make_ledger()
    amap = HandleAliasMap.from_ledger(ledger)
    s1 = amap.to_short("s:10K25:N11:P001")

    # Hallucinated $9,876M matches ZERO cells -> deterministic_hint is None -> D_only skips Turn 1!
    t0_payload = {
        "derived_metrics": [],
        "claims": [
            {
                "claim_id": "clm_ghost",
                "module": "MATURITY_WALL",
                "prose_template": f"Total unverified borrowings were $9,876M [@{s1}].",
                "cited_cell_ids": [],
                "cited_span_ids": [s1],
                "cited_metric_ids": [],
            }
        ],
    }
    prov = _ScriptedProvider([t0_payload])
    res = run_proposer_pipeline(ticker="ACME", ledger=ledger, provider=prov, base_alias_map=amap)

    assert len(prov.calls) == 1
    assert res.repair_called is False
    assert res.d_only_triggered_claims == 0
    assert res.final_admitted_count == 0
    assert res.final_claims[0].trust_tier == "UNVERIFIED_WITHHELD"
    assert res.final_claims[0].repair_traces[0].deterministic_hint is None
    assert res.final_claims[0].repair_traces[0].repair_triggered is False
    assert res.redaction_baseline.fully_redacted_claims == 1


def test_runner_turn1_rescues_actionable_claim_and_cleanly_withholds_unrepaired_claim() -> None:
    ledger = _make_ledger()
    amap = HandleAliasMap.from_ledger(ledger)
    c_cash = amap.to_short("c:10K25:IX_BS:R01:C01")  # $250M
    c_debt = amap.to_short("c:10K25:IX_BS:R02:C01")  # $1,250M
    c_mat = amap.to_short("c:10K25:T14:R01:C01")  # $450M
    s1 = amap.to_short("s:10K25:N11:P001")

    # Turn 0 has 3 claims:
    # - clm_ok: passes on Turn 0 -> FROZEN (must never appear in repair prompt)
    # - clm_rescue: smuggles "$450M" (matches c_mat -> hint -> rescued on Turn 1!)
    # - clm_still_bad: bad math on m1 ("$900M" vs exact "$1,000M") -> still wrong on Turn 1 -> UNVERIFIED_WITHHELD
    t0_payload = {
        "derived_metrics": [
            {
                "metric_id": "m1",
                "label": "Net Debt",
                "basis": "ANALYST_BRIDGE",
                "formula_expr": "debt - cash",
                "operands": [
                    {"var_name": "debt", "ref_type": "CELL", "ref_id": c_debt},
                    {"var_name": "cash", "ref_type": "CELL", "ref_id": c_cash},
                ],
                "result_unit": "USD",
                "claimed_display": "$900M",
            }
        ],
        "claims": [
            {
                "claim_id": "clm_ok",
                "module": "COVENANT_TRAPS",
                "prose_template": f"The Revolving Credit Facility carries a springing net leverage covenant [@{s1}].",
                "cited_cell_ids": [],
                "cited_span_ids": [s1],
                "cited_metric_ids": [],
            },
            {
                "claim_id": "clm_rescue",
                "module": "MATURITY_WALL",
                "prose_template": (
                    f"Maturity concentration is elevated. Scheduled principal due in 2027 totaled $450M [@{s1}]."
                ),
                "cited_cell_ids": [],
                "cited_span_ids": [s1],
                "cited_metric_ids": [],
            },
            {
                "claim_id": "clm_still_bad",
                "module": "LEVERAGE_COVERAGE",
                "prose_template": f"Computed net debt was [@m1] as of December 31, 2025 [@{s1}].",
                "cited_cell_ids": [],
                "cited_span_ids": [s1],
                "cited_metric_ids": ["m1"],
            },
        ],
    }

    t1_payload = {
        "derived_metrics": [
            {
                "metric_id": "m1",
                "label": "Net Debt",
                "basis": "ANALYST_BRIDGE",
                "formula_expr": "debt - cash",
                "operands": [
                    {"var_name": "debt", "ref_type": "CELL", "ref_id": c_debt},
                    {"var_name": "cash", "ref_type": "CELL", "ref_id": c_cash},
                ],
                "result_unit": "USD",
                "claimed_display": "$950M",  # Still wrong!
            }
        ],
        "claims": [
            {
                "claim_id": "clm_rescue",
                "module": "MATURITY_WALL",
                "prose_template": (
                    f"Maturity concentration is elevated. Scheduled principal due in 2027 totaled [@{c_mat}] [@{s1}]."
                ),
                "cited_cell_ids": [c_mat],
                "cited_span_ids": [s1],
                "cited_metric_ids": [],
            },
            {
                "claim_id": "clm_still_bad",
                "module": "LEVERAGE_COVERAGE",
                "prose_template": f"Computed net debt was [@m1] as of December 31, 2025 [@{s1}].",
                "cited_cell_ids": [],
                "cited_span_ids": [s1],
                "cited_metric_ids": ["m1"],
            },
        ],
    }

    prov = _ScriptedProvider([t0_payload, t1_payload])
    res = run_proposer_pipeline(
        ticker="ACME",
        ledger=ledger,
        provider=prov,
        base_alias_map=amap,
        repair_enabled=True,
    )

    assert len(prov.calls) == 2
    assert res.repair_called is True
    # Turn-0 frozen passing claim is NOT sent into Turn-1 repair prompt!
    assert "clm_ok" not in prov.calls[1]["user_prompt"]
    assert "clm_rescue" in prov.calls[1]["user_prompt"]
    assert "clm_still_bad" in prov.calls[1]["user_prompt"]

    assert res.turn0_passed_count == 1
    assert res.d_only_triggered_claims == 2
    assert res.turn1_rescued_claims == 1
    assert res.final_admitted_count == 2

    by_id = {c.claim_id: c for c in res.final_claims}
    assert by_id["clm_ok"].trust_tier == "DETERMINISTIC_EXACT"
    assert by_id["clm_rescue"].trust_tier == "DETERMINISTIC_EXACT"
    assert by_id["clm_rescue"].repair_traces[0].post_repair_outcome == "RESOLVED"
    assert by_id["clm_still_bad"].trust_tier == "UNVERIFIED_WITHHELD"
    assert "[REDACTED]" not in by_id["clm_still_bad"].prose_template
    assert any(tr.turn_index == 1 and tr.post_repair_outcome == "STILL_FAILED" for tr in by_id["clm_still_bad"].repair_traces)

    # Paired Gate v2.1 redaction baseline:
    # - clm_ok: fully retained (1/1 sent)
    # - clm_rescue: partially redacted ("Maturity concentration is elevated. [REDACTED]", 1/2 sent)
    # - clm_still_bad: fully redacted (0/1 sent)
    rb = res.redaction_baseline
    assert rb.fully_retained_claims == 1
    assert rb.partially_redacted_claims == 1
    assert rb.fully_redacted_claims == 1
    rec_rescue = next(r for r in rb.records if r.claim_id == "clm_rescue")
    assert "[REDACTED]" in rec_rescue.redacted_prose
    assert rec_rescue.retained_sentences == 1
    assert rec_rescue.redacted_sentences == 1
    # Tieout D_only claim retention (2/3 = 66.7%) beats paired Gate v2.1 full-claim retention (1/3 = 33.3%)!
    assert (res.final_admitted_count / len(res.final_claims)) > rb.claim_retention_rate


def test_runner_withhold_only_default_skips_turn1_repair() -> None:
    ledger = _make_ledger()
    amap = HandleAliasMap.from_ledger(ledger)
    s1 = amap.to_short("s:10K25:N11:P001")

    # Even when a smuggled number ($450M) has a matching candidate cell (c_mat) and actionable hint,
    # v1.1 default (repair_enabled=False) withholds cleanly with zero Turn-1 LLM calls.
    t0_payload = {
        "derived_metrics": [],
        "claims": [
            {
                "claim_id": "clm_withhold_first",
                "module": "MATURITY_WALL",
                "prose_template": f"Scheduled principal due in 2027 totaled $450M [@{s1}].",
                "cited_cell_ids": [],
                "cited_span_ids": [s1],
                "cited_metric_ids": [],
            }
        ],
    }
    prov = _ScriptedProvider([t0_payload])
    res = run_proposer_pipeline(ticker="ACME", ledger=ledger, provider=prov, base_alias_map=amap)

    assert len(prov.calls) == 1
    assert res.repair_called is False
    assert res.turn1_response is None
    assert res.final_admitted_count == 0
    assert res.final_claims[0].trust_tier == "UNVERIFIED_WITHHELD"
    assert res.final_claims[0].repair_traces[0].post_repair_outcome == "WITHHELD"
