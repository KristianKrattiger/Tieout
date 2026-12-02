"""Unit tests for Tieout v1.0 schemas, epistemic invariants, and offline EDGAR pinner."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from tieout.edgar.pin import EdgarPinError, EdgarPinner, RateLimiter, normalize_cik
from tieout.schemas import (
    ASTOperand,
    ByteAnchor,
    CanonicalSpan,
    ClaimConflict,
    DerivedMetricAST,
    FilingLedger,
    HandleAliasMap,
    NotReadEntry,
    PinnedFiling,
    RepairTrace,
    TypedCell,
    WorkpaperClaim,
)


def _sample_filing(byte_length: int = 10_000) -> PinnedFiling:
    return PinnedFiling(
        filing_id="10K_0000012345_2025",
        cik="0000012345",
        accession_number="0000012345-25-000001",
        form_type="10-K",
        filing_date=date(2025, 2, 28),
        period_end=date(2024, 12, 31),
        primary_document="issuer-20241231.htm",
        source_url="https://www.sec.gov/Archives/edgar/data/12345/000001234525000001/issuer-20241231.htm",
        sha256="a" * 64,
        byte_length=byte_length,
        local_path="data/cache/0000012345/000001234525000001/issuer-20241231.htm",
        pinned_at=datetime(2026, 12, 1, 12, 0, tzinfo=UTC),
    )


def _sample_cell(
    cell_id: str = "c:10K25:T14:R04:C02",
    decimal_value: object = "1482.55",
    scale_exp: int = 6,
    raw_byte_start: int = 100,
    raw_byte_end: int = 112,
    filing_id: str = "10K_0000012345_2025",
) -> TypedCell:
    return TypedCell(
        cell_id=cell_id,
        filing_id=filing_id,
        table_id="T14",
        raw_text="$1,482.55",
        decimal_value=decimal_value,  # type: ignore[arg-type]
        scale_exp=scale_exp,
        unit="USD",
        period_type="INSTANT",
        period_start=None,
        period_end="2024-12-31",
        row_header_path=("Long-term debt", "6.25% Senior Notes due 2028"),
        col_header_path=("December 31, 2024", "Principal"),
        xbrl_tag="us-gaap:LongTermDebt",
        footnote_refs=("(a)",),
        source_anchor=ByteAnchor(
            filing_id=filing_id,
            raw_byte_start=raw_byte_start,
            raw_byte_end=raw_byte_end,
            dom_selector="table#t14 tr:nth-child(4) td:nth-child(2)",
        ),
        extraction_source="HTML_TABLE_PARSER",
    )


class TestDecimalPrecision:
    def test_typed_cell_preserves_exact_decimal_and_scale(self) -> None:
        cell = _sample_cell(decimal_value="172337.125", scale_exp=3)
        assert isinstance(cell.decimal_value, Decimal)
        assert cell.decimal_value == Decimal("172337.125")
        assert cell.scaled_value == Decimal("172337125.000")

        # Exact JSON round-trip with no IEEE-754 precision loss.
        restored = TypedCell.model_validate_json(cell.model_dump_json())
        assert restored.decimal_value == Decimal("172337.125")
        assert restored.scaled_value == Decimal("172337125.000")

    def test_typed_cell_rejects_float_bool_nan_and_inf(self) -> None:
        with pytest.raises(ValidationError, match="float/bool rejected"):
            _sample_cell(decimal_value=1482.55)

        with pytest.raises(ValidationError, match="float/bool rejected"):
            _sample_cell(decimal_value=True)

        with pytest.raises(ValidationError, match="Non-finite Decimal"):
            _sample_cell(decimal_value="NaN")

        with pytest.raises(ValidationError, match="Non-finite Decimal"):
            _sample_cell(decimal_value="Infinity")

    def test_derived_metric_ast_rejects_float_computed_decimal(self) -> None:
        with pytest.raises(ValidationError, match="float/bool rejected"):
            DerivedMetricAST(
                metric_id="m:net_lev",
                label="Net Leverage",
                basis="GAAP",
                formula_expr="debt / ebitda",
                operands={
                    "debt": ASTOperand(ref_type="CELL", ref_id="c:10K25:T14:R04:C02"),
                    "ebitda": ASTOperand(ref_type="METRIC", ref_id="m:ebitda"),
                },
                result_unit="RATIO",
                computed_decimal=4.82,  # type: ignore[arg-type]
                claimed_display="4.8x",
            )

        metric = DerivedMetricAST(
            metric_id="m:net_lev",
            label="Net Leverage",
            basis="GAAP",
            formula_expr="debt / ebitda",
            operands={
                "debt": ASTOperand(ref_type="CELL", ref_id="c:10K25:T14:R04:C02"),
                "ebitda": ASTOperand(ref_type="METRIC", ref_id="m:ebitda"),
            },
            result_unit="RATIO",
            computed_decimal=Decimal("4.820000000000000001"),
            claimed_display="4.8x",
            verification_status="VERIFIED",
        )
        assert metric.computed_decimal == Decimal("4.820000000000000001")


class TestHandleAliasMap:
    def test_deterministic_round_trip_bijectivity(self) -> None:
        cell_ids = ["c:10K25:T14:R05:C01", "c:10K25:T02:R01:C02"]
        span_ids = ["s:10K25:N11:P004", "s:10K25:N11:P001"]
        metric_ids = ["m:net_leverage"]

        alias_map_1 = HandleAliasMap.from_ids(
            cell_ids=cell_ids, span_ids=span_ids, metric_ids=metric_ids
        )
        alias_map_2 = HandleAliasMap.from_ids(
            cell_ids=list(reversed(cell_ids)),
            span_ids=list(reversed(span_ids)),
            metric_ids=metric_ids,
        )
        assert alias_map_1 == alias_map_2

        # Sorted deterministic assignment.
        assert alias_map_1.to_short("c:10K25:T02:R01:C02") == "c1"
        assert alias_map_1.to_short("c:10K25:T14:R05:C01") == "c2"
        assert alias_map_1.to_short("s:10K25:N11:P001") == "s1"
        assert alias_map_1.to_short("s:10K25:N11:P004") == "s2"
        assert alias_map_1.to_short("m:net_leverage") == "m1"

        for short_id, canonical_id in alias_map_1.short_to_canonical.items():
            assert alias_map_1.to_canonical(short_id) == canonical_id
            assert alias_map_1.to_short(canonical_id) == short_id

    def test_inline_handle_expansion_reports_unknown_aliases(self) -> None:
        alias_map = HandleAliasMap.from_ids(
            cell_ids=["c:10K25:T14:R04:C02"],
            span_ids=["s:10K25:N11:P004"],
            metric_ids=["m:net_lev"],
        )
        text = "Senior notes total $1,482.55M [@c1] (net leverage 4.8x [@m1], see [@s1] and [@c99])."
        expanded, unknown = alias_map.expand_inline_handles(text)
        assert expanded == (
            "Senior notes total $1,482.55M [@cell:c:10K25:T14:R04:C02] "
            "(net leverage 4.8x [@metric:m:net_lev], see [@span:s:10K25:N11:P004] and [@c99])."
        )
        assert unknown == ("c99",)

    def test_non_bijective_and_malformed_alias_maps_rejected(self) -> None:
        with pytest.raises(ValidationError, match="not bijective"):
            HandleAliasMap(
                short_to_canonical={"c1": "c:a", "c2": "c:a"},
                canonical_to_short={"c:a": "c1"},
            )

        with pytest.raises(ValidationError, match="bijection broken"):
            HandleAliasMap(
                short_to_canonical={"c1": "c:a"},
                canonical_to_short={"c:a": "c2"},
            )

        with pytest.raises(ValidationError, match="Invalid short alias"):
            HandleAliasMap(
                short_to_canonical={"c0": "c:a"},
                canonical_to_short={"c:a": "c0"},
            )

        with pytest.raises(ValueError, match="Duplicate canonical IDs"):
            HandleAliasMap.from_ids(cell_ids=["c:dup", "c:dup"])


class TestByteAnchorAndSpanInvariants:
    def test_byte_anchor_bounds_and_length(self) -> None:
        anchor = ByteAnchor(filing_id="f1", raw_byte_start=50, raw_byte_end=80)
        assert anchor.byte_length == 30

        with pytest.raises(ValidationError):
            ByteAnchor(filing_id="f1", raw_byte_start=-1, raw_byte_end=10)

        with pytest.raises(ValidationError, match="must exceed"):
            ByteAnchor(filing_id="f1", raw_byte_start=50, raw_byte_end=50)

        with pytest.raises(ValidationError, match="must exceed"):
            ByteAnchor(filing_id="f1", raw_byte_start=60, raw_byte_end=50)

    def test_canonical_span_monotonic_char_to_byte_map(self) -> None:
        span = CanonicalSpan(
            span_id="s:10K25:N11:P001",
            filing_id="10K_0000012345_2025",
            section_path=("Item 8", "Note 11 - Debt"),
            canonical_text="Revolver commitment is $500 million.",
            raw_anchor=ByteAnchor(
                filing_id="10K_0000012345_2025", raw_byte_start=200, raw_byte_end=260
            ),
            char_to_raw_byte_map=((0, 200), (23, 230), (36, 260)),
        )
        assert span.raw_anchor.byte_length == 60

        # Non-monotonic byte offsets must fail.
        with pytest.raises(ValidationError, match="non-decreasing"):
            CanonicalSpan(
                span_id="s:bad",
                filing_id="10K_0000012345_2025",
                section_path=("Note 11",),
                canonical_text="Revolver commitment is $500 million.",
                raw_anchor=ByteAnchor(
                    filing_id="10K_0000012345_2025", raw_byte_start=200, raw_byte_end=260
                ),
                char_to_raw_byte_map=((0, 210), (10, 205)),
            )

        # Out-of-anchor byte offsets must fail.
        with pytest.raises(ValidationError, match="outside raw_anchor"):
            CanonicalSpan(
                span_id="s:oob",
                filing_id="10K_0000012345_2025",
                section_path=("Note 11",),
                canonical_text="Short text",
                raw_anchor=ByteAnchor(
                    filing_id="10K_0000012345_2025", raw_byte_start=200, raw_byte_end=220
                ),
                char_to_raw_byte_map=((0, 200), (10, 225)),
            )


class TestLedgerAndGateInvariants:
    def test_filing_ledger_referential_integrity_and_alias_generation(self) -> None:
        filing = _sample_filing(byte_length=5_000)
        cell = _sample_cell(raw_byte_start=100, raw_byte_end=112)
        span = CanonicalSpan(
            span_id="s:10K25:N11:P001",
            filing_id=filing.filing_id,
            section_path=("Note 11",),
            canonical_text="Principal face value.",
            raw_anchor=ByteAnchor(filing_id=filing.filing_id, raw_byte_start=200, raw_byte_end=230),
            char_to_raw_byte_map=((0, 200), (21, 230)),
        )
        not_read = NotReadEntry(
            entry_id="nr:001",
            filing_id=filing.filing_id,
            reason="EXCLUDED_EXHIBIT",
            location_hint="Exhibit 10.14",
            detail="Credit Agreement not ingested in v1 single-10-K scope.",
        )

        ledger = FilingLedger(
            ledger_id="ledger_test_001",
            issuer_cik="0000012345",
            issuer_name="Sample Issuer Corp.",
            issuer_aliases=("Sample Issuer", "The Company"),
            parser_version="0.1.0-scaffold",
            filings={filing.filing_id: filing},
            cells={cell.cell_id: cell},
            spans={span.span_id: span},
            not_read=(not_read,),
        )
        alias_map = HandleAliasMap.from_ledger(ledger)
        assert alias_map.to_short(cell.cell_id) == "c1"
        assert alias_map.to_short(span.span_id) == "s1"

        # Byte offset exceeding pinned filing byte_length must fail.
        bad_cell = _sample_cell(raw_byte_start=4_995, raw_byte_end=5_005)
        with pytest.raises(ValidationError, match="exceeds filing byte_length"):
            FilingLedger(
                ledger_id="ledger_bad",
                issuer_cik="0000012345",
                issuer_name="Sample Issuer Corp.",
                parser_version="0.1.0-scaffold",
                filings={filing.filing_id: filing},
                cells={bad_cell.cell_id: bad_cell},
            )

    def test_repair_trace_enforces_d_only_and_one_turn_cap(self) -> None:
        # Cannot trigger repair without an actionable deterministic hint.
        with pytest.raises(ValidationError, match="D_only violation"):
            RepairTrace(
                trace_id="rt_1",
                turn_index=0,
                target_claim_id="cl_1",
                violation_code="SMUGGLED_NUMBER",
                offending_fragment="$450M",
                deterministic_hint=None,
                repair_triggered=True,
            )

        # Cannot trigger a second repair turn (turn_index=1).
        with pytest.raises(ValidationError, match="Bounded 1-turn violation"):
            RepairTrace(
                trace_id="rt_2",
                turn_index=1,
                target_claim_id="cl_1",
                violation_code="UNGROUNDED_ENTITY",
                offending_fragment="OPEB",
                deterministic_hint="Use canonical term 'other postretirement benefits'.",
                repair_triggered=True,
            )

        valid = RepairTrace(
            trace_id="rt_ok",
            turn_index=0,
            target_claim_id="cl_1",
            violation_code="UNGROUNDED_ENTITY",
            offending_fragment="OPEB",
            deterministic_hint="Replace 'OPEB' with 'other postretirement benefits' or cite defining span.",
            candidate_refs=("s:10K25:N14:P002",),
            repair_triggered=True,
            post_repair_outcome="RESOLVED",
        )
        assert valid.repair_triggered is True

    def test_workpaper_claim_enforces_zero_llm_tiers_and_conflict_consistency(self) -> None:
        # ARBITRATED_LEXICAL was explicitly removed in v1 Lock #3.
        with pytest.raises(ValidationError):
            WorkpaperClaim(
                claim_id="cl_bad_tier",
                module="COVENANT_TRAPS",
                prose_template="Uses alias [@s1].",
                cited_span_ids=("s:10K25:N11:P001",),
                trust_tier="ARBITRATED_LEXICAL",  # type: ignore[arg-type]
            )

        with pytest.raises(ValidationError, match="requires at least one ClaimConflict"):
            WorkpaperClaim(
                claim_id="cl_missing_conflict",
                module="MATURITY_WALL",
                prose_template="Debt is $1,500M [@c1].",
                cited_cell_ids=("c:10K25:T14:R04:C02",),
                trust_tier="CONFLICT_FLAGGED",
            )

        ok = WorkpaperClaim(
            claim_id="cl_conflict_ok",
            module="MATURITY_WALL",
            prose_template="Principal face value is $1,500M [@c1] vs carrying value $1,482M [@c2].",
            cited_cell_ids=("c:10K25:T14:R04:C02", "c:10K25:T02:R18:C01"),
            trust_tier="CONFLICT_FLAGGED",
            conflicts=(
                ClaimConflict(
                    conflicting_ref_id="c:10K25:T02:R18:C01",
                    conflict_type="FACE_VS_CARRYING",
                    summary="Note 11 principal ($1,500M) differs from balance sheet carrying value ($1,482M).",
                ),
            ),
        )
        assert len(ok.conflicts) == 1


class TestEdgarPinnerOffline:
    def test_normalize_cik_and_rate_limiter(self) -> None:
        assert normalize_cik("12345") == "0000012345"
        assert normalize_cik(320193) == "0000320193"

        now = [0.0]
        sleeps: list[float] = []

        def fake_clock() -> float:
            return now[0]

        def fake_sleep(dt: float) -> None:
            sleeps.append(dt)
            now[0] += dt

        limiter = RateLimiter(5.0, clock=fake_clock, sleeper=fake_sleep)
        limiter.acquire()
        limiter.acquire()
        assert len(sleeps) == 1
        assert pytest.approx(sleeps[0], rel=1e-6) == 0.2

    def test_pin_accession_caches_and_detects_tampering(self, tmp_path: Path) -> None:
        raw_html = b"<html><body><table><tr><td>$1,482</td></tr></table></body></html>"
        expected_sha = hashlib.sha256(raw_html).hexdigest()
        call_count = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal call_count
            call_count += 1
            assert request.headers.get("User-Agent") == "TieoutTest researcher@krattiger.dev"
            return httpx.Response(200, content=raw_html)

        client = httpx.Client(transport=httpx.MockTransport(handler))
        pinner = EdgarPinner(
            cache_dir=tmp_path,
            user_agent="TieoutTest researcher@krattiger.dev",
            client=client,
            rate_limiter=RateLimiter(10.0, clock=lambda: 0.0, sleeper=lambda _: None),
        )

        pinned_1 = pinner.pin_accession(
            cik="12345",
            accession_number="0000012345-25-000001",
            primary_document="doc.htm",
            filing_date="2025-02-28",
            period_end="2024-12-31",
        )
        assert pinned_1.sha256 == expected_sha
        assert pinned_1.byte_length == len(raw_html)
        assert call_count == 1

        # Second call hits verified immutable cache without hitting network.
        pinned_2 = pinner.pin_accession(
            cik="12345",
            accession_number="0000012345-25-000001",
            primary_document="doc.htm",
            filing_date="2025-02-28",
            period_end="2024-12-31",
        )
        assert pinned_2 == pinned_1
        assert call_count == 1

        # Tampering with cached raw bytes must fail closed.
        Path(pinned_1.local_path).write_bytes(b"corrupted")
        with pytest.raises(EdgarPinError, match="integrity check failed"):
            pinner.pin_accession(
                cik="12345",
                accession_number="0000012345-25-000001",
                primary_document="doc.htm",
                filing_date="2025-02-28",
                period_end="2024-12-31",
            )


class TestM1SplitManifests:
    def test_dev_and_reserve_splits_are_disjoint_and_reproducible(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        dev = json.loads((repo_root / "data/splits/dev_20.json").read_text(encoding="utf-8"))
        reserve = json.loads(
            (repo_root / "data/splits/reserve_30.json").read_text(encoding="utf-8")
        )

        assert dev["count"] == 20
        assert len(dev["issuers"]) == 20
        assert reserve["count"] == 30
        assert len(reserve["issuers"]) == 30
        assert dev["seed"] == reserve["seed"]

        dev_ciks = {item["cik"] for item in dev["issuers"]}
        res_ciks = {item["cik"] for item in reserve["issuers"]}
        dev_tickers = {item["ticker"] for item in dev["issuers"]}
        res_tickers = {item["ticker"] for item in reserve["issuers"]}

        assert dev_ciks.isdisjoint(res_ciks)
        assert dev_tickers.isdisjoint(res_tickers)

        # Verify every split hash matches sha256(f"{seed}:{cik}") and ordering is preserved.
        seed = dev["seed"]
        combined = dev["issuers"] + reserve["issuers"]
        hashes = [item["split_hash"] for item in combined]
        assert hashes == sorted(hashes)
        for item in combined:
            expected = hashlib.sha256(f"{seed}:{item['cik']}".encode()).hexdigest()
            assert item["split_hash"] == expected
