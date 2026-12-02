"""Offline unit tests for Layer 1 Track B HTML table parser, narrative canonicalizer, and reserve seal."""

from __future__ import annotations

import hashlib
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import pytest

from tieout.edgar.pin import EdgarPinError, EdgarPinner
from tieout.ledger.html_table_track import extract_html_tables
from tieout.ledger.ixbrl_track import index_raw_ixbrl_facts
from tieout.ledger.narrative import extract_canonical_spans
from tieout.ledger.sections import SectionSpan
from tieout.schemas import PinnedFiling


def _make_filing(raw_bytes: bytes) -> PinnedFiling:
    return PinnedFiling(
        filing_id="10K_TEST_001",
        cik="0000099999",
        accession_number="0000099999-26-000001",
        form_type="10-K",
        filing_date=date(2026, 2, 28),
        period_end=date(2025, 12, 31),
        primary_document="test.htm",
        source_url="https://www.sec.gov/Archives/edgar/data/99999/000009999926000001/test.htm",
        sha256=hashlib.sha256(raw_bytes).hexdigest(),
        byte_length=len(raw_bytes),
        local_path="data/cache/0000099999/000009999926000001/test.htm",
        pinned_at=datetime(2026, 12, 1, 12, 0, tzinfo=UTC),
    )


class TestTrackBHtmlTableParser:
    def test_xhtml_self_closing_td_split_columns_negatives_and_superscripts(self) -> None:
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<p>Long-term debt components were as follows (in millions):</p>"
            b"<table>"
            b"<tr><td colspan='1'/><td colspan='6'>December 31, 2025</td></tr>"
            b"<tr><td>(Millions)</td><td colspan='3'>Principal</td><td colspan='3'>Unamortized Discount</td></tr>"
            b"<tr><td>Senior Notes due 2029 (interest rate 8.25%)</td>"
            b"<td>$</td><td>450<sup>(a)</sup></td><td/>"
            b"<td>$</td><td>( 12.5 )</td><td/></tr>"
            b"</table>"
            b"</ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        assert len(res.not_read) == 0
        assert len(res.cells) == 2

        principal, discount = res.cells
        assert principal.decimal_value == Decimal(450)
        assert principal.scale_exp == 6
        assert principal.unit == "USD"
        assert principal.period_type == "INSTANT"
        assert principal.period_end == "2025-12-31"
        assert principal.col_header_path == ("December 31, 2025", "Principal")
        assert principal.footnote_refs == ("(a)",)
        assert principal.raw_text in raw_html[
            principal.source_anchor.raw_byte_start : principal.source_anchor.raw_byte_end
        ].decode("utf-8")

        assert discount.decimal_value == Decimal("-12.5")
        assert discount.scale_exp == 6
        assert discount.unit == "USD"
        assert discount.col_header_path == ("December 31, 2025", "Unamortized Discount")

    def test_zero_dash_maturity_rows_do_not_corrupt_unlabeled_total(self) -> None:
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:ScheduleOfMaturitiesOfLongTermDebtTableTextBlock'>"
            b"<p>Maturities of long-term debt (in thousands):</p>"
            b"<table>"
            b"<tr><td>Year Ended December 31,</td><td>Amount</td></tr>"
            b"<tr><td>2027</td><td>&#8212;</td></tr>"
            b"<tr><td>2028</td><td>&#8212;</td></tr>"
            b"<tr><td>2029</td><td>$600,000</td></tr>"
            b"<tr><td>Thereafter</td><td>500,000</td></tr>"
            b"<tr><td></td><td>$1,100,000</td></tr>"
            b"</table>"
            b"</ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        assert len(res.cells) == 3
        c2029, c_thereafter, c_total = res.cells
        assert c2029.period_type == "MATURITY_BUCKET"
        assert c2029.period_end == "2029"
        assert "2028" not in c2029.row_header_path
        assert c_thereafter.period_end == "THEREAFTER"
        assert c_total.decimal_value == Decimal(1100000)
        assert c_total.period_end == "TOTAL"
        assert "2028" not in c_total.row_header_path

    def test_fail_closed_for_image_table_and_ambiguous_scale(self) -> None:
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<img src='debt_schedule.jpg' alt='Maturity Schedule'/>"
            b"<table>"
            b"<tr><td>(in thousands)</td><td>(in millions)</td></tr>"
            b"<tr><td>Term Loan</td><td>1,200</td></tr>"
            b"</table>"
            b"</ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        assert len(res.cells) == 0
        reasons = {nr.reason for nr in res.not_read}
        assert reasons == {"IMAGE_TABLE", "UNPARSEABLE_SCALE"}
        for nr in res.not_read:
            assert nr.raw_anchor is not None


class TestNarrativeCanonicalizer:
    def test_nfkc_curly_quotes_page_break_strip_and_monotonic_byte_map(self) -> None:
        raw_html = (
            "<html><body>"
            "<p>BPLP\u2019s reserves for property\n99\nand casualty losses totaled $125 million under the \u201cRevolver\u201d.</p>"
            "</body></html>"
        ).encode("utf-8")
        filing = _make_filing(raw_html)
        sec = SectionSpan(
            section_key="NOTE_DEBT",
            section_label="Item 8 - Debt Footnote",
            byte_start=0,
            byte_end=len(raw_html),
            source_tag="test",
        )
        res = extract_canonical_spans(filing, raw_html, target_sections=[sec])
        assert len(res.spans) == 1
        span = res.spans[0]
        assert "BPLP's reserves for property and casualty losses" in span.canonical_text
        assert '"Revolver"' in span.canonical_text
        assert "\n99\n" not in span.canonical_text
        assert "\u2019" not in span.canonical_text
        # Byte map must be bounded inside raw_anchor and strictly increasing in char index.
        assert span.char_to_raw_byte_map[0][0] == 0
        assert span.char_to_raw_byte_map[-1][0] == len(span.canonical_text)
        assert span.raw_anchor.raw_byte_start <= span.char_to_raw_byte_map[0][1]
        assert span.char_to_raw_byte_map[-1][1] <= span.raw_anchor.raw_byte_end


class TestReserveSealGuard:
    def test_pinner_refuses_sealed_reserve_cik(self, tmp_path: Path) -> None:
        # 0001091667 (CHTR) is inside sealed reserve_30.json; pinner must refuse before any network call.
        pinner = EdgarPinner(
            cache_dir=tmp_path,
            user_agent="TieoutTest researcher@krattiger.dev",
            blocked_ciks=frozenset({"0001091667"}),
        )
        with pytest.raises(EdgarPinError, match="REFUSED: CIK 0001091667"):
            pinner.fetch_latest_10k_metadata("0001091667")


class TestTrackANestedIXBRL:
    def test_nested_ix_nonfraction_tags_both_anchor_verbatim(self) -> None:
        raw_html = (
            b'<td><ix:nonFraction id="f-208" name="us-gaap:EarningsPerShareDiluted" '
            b'contextRef="c-1" unitRef="usdPerShare" scale="0" sign="-">'
            b'<ix:nonFraction id="f-209" name="us-gaap:EarningsPerShareBasic" '
            b'contextRef="c-1" unitRef="usdPerShare" scale="0" sign="-">1.22'
            b"</ix:nonFraction></ix:nonFraction></td>"
        )
        occs = index_raw_ixbrl_facts(raw_html)
        assert len(occs) == 2
        by_id = {o.fact_id: o for o in occs}
        assert set(by_id.keys()) == {"f-208", "f-209"}
        for occ in occs:
            assert occ.raw_text == "1.22"
            assert raw_html[occ.raw_byte_start : occ.raw_byte_end] == b"1.22"
