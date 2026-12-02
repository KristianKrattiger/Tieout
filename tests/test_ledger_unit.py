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


class TestTrackBDevAuditRegressions:
    def test_col0_colspan_maturity_year_not_emitted_as_usd(self) -> None:
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:ScheduleOfMaturitiesOfLongTermDebtTableTextBlock'>"
            b"<p>Future maturities of borrowings (in thousands):</p>"
            b"<table>"
            b"<tr><td colspan='3'>Year Ending December 31,</td><td colspan='3'>Amount</td></tr>"
            b"<tr><td colspan='3'>2029</td><td>$</td><td>936,128</td><td/></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        assert len(res.cells) == 1
        cell = res.cells[0]
        assert cell.decimal_value == Decimal(936128)
        assert cell.scale_exp == 3
        assert cell.period_type == "MATURITY_BUCKET"
        assert cell.period_end == "2029"

    def test_total_row_preserves_explicit_column_period_and_contractual_total_col(self) -> None:
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<p>Contractual Obligations as of December 31, 2025 (in millions):</p>"
            b"<table>"
            b"<tr><td>Obligation</td><td>Total</td><td>2029</td><td>Thereafter</td></tr>"
            b"<tr><td>Purchase obligations</td><td>$649</td><td>$243</td><td>$406</td></tr>"
            b"<tr><td>Total</td><td>$1,500</td><td>$864</td><td>$636</td></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        by_val = {c.decimal_value: c for c in res.cells}
        assert by_val[Decimal(649)].period_type == "MATURITY_BUCKET"
        assert by_val[Decimal(649)].period_end == "TOTAL"
        assert by_val[Decimal(864)].period_type == "MATURITY_BUCKET"
        assert by_val[Decimal(864)].period_end == "2029"
        assert by_val[Decimal(636)].period_type == "MATURITY_BUCKET"
        assert by_val[Decimal(636)].period_end == "THEREAFTER"

    def test_inline_ixbrl_scale_and_sibling_modal_scale_fallback(self) -> None:
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<p>Our net lease mortgage notes are summarized below:</p>"
            b"<table>"
            b"<tr><td>Class</td><td>Principal Outstanding as of December 31, 2025</td><td>Coupon</td></tr>"
            b"<tr><td>Class A</td><td><ix:nonFraction name='us-gaap:DebtInstrumentFaceAmount' scale='3'>300,679</ix:nonFraction></td>"
            b"<td><ix:nonFraction name='us-gaap:DebtInstrumentInterestRateStatedPercentage' scale='-2'>5.15</ix:nonFraction>%</td></tr>"
            b"<tr><td>Class B</td><td>171,775</td><td>5.55%</td></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        by_val = {c.decimal_value: c for c in res.cells}
        assert by_val[Decimal(300679)].scale_exp == 3
        assert by_val[Decimal(300679)].unit == "USD"
        assert by_val[Decimal(171775)].scale_exp == 3  # inherited from sibling modal ix_scale
        assert by_val[Decimal("5.15")].unit == "PERCENT"
        assert by_val[Decimal("5.15")].scale_exp == 0

    def test_call_schedule_date_range_and_title_banner_header_rows(self) -> None:
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<table>"
            b"<tr><td>Redemption Period</td><td>Redemption Percentage</td></tr>"
            b"<tr><td>August 15, 2028 to August 14, 2029</td><td>101.813%</td></tr>"
            b"</table>"
            b"<table>"
            b"<tr><td/><td/><td/><td/><td/></tr>"
            b"<tr><td colspan='3'>Components of Lease Expense</td><td/><td/></tr>"
            b"<tr><td colspan='3'/><td colspan='2'>Years Ended December 31,</td></tr>"
            b"<tr><td colspan='3'>(In millions)</td><td>2025</td><td>2024</td></tr>"
            b"<tr><td colspan='3'>Operating lease expense</td><td>$87</td><td>$81</td></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        by_val = {c.decimal_value: c for c in res.cells}
        call_cell = by_val[Decimal("101.813")]
        assert call_cell.period_type == "DURATION"
        assert call_cell.period_start == date(2028, 8, 15)
        assert call_cell.period_end == "2029-08-14"

        lease_2025 = by_val[Decimal(87)]
        assert lease_2025.scale_exp == 6
        assert lease_2025.col_header_path == ("Years Ended December 31,", "2025")
        assert not any(h.startswith("col_") for h in lease_2025.col_header_path)

    def test_parenthetical_rate_maturity_year_col_redemption_pct_and_relative_buckets(self) -> None:
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<p>Long-term debt (in millions):</p>"
            b"<table>"
            b"<tr><td>Instrument</td><td>Final Maturity</td><td>2025</td><td>Redemption Percentage</td></tr>"
            b"<tr><td>Senior notes (effective interest rate of 5.1%)</td><td>2028</td><td>43,700</td><td>100.875</td></tr>"
            b"</table>"
            b"<p>Contractual obligations payments due by period (in millions):</p>"
            b"<table>"
            b"<tr><td>Obligation</td><td>Short-Term</td><td>1 - 3 Years</td><td>3 - 5 Years</td><td>More than 5 Years</td></tr>"
            b"<tr><td>Purchase obligations</td><td>$2</td><td>$4</td><td>$5</td><td>$36</td></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        by_val = {c.decimal_value: c for c in res.cells}

        # Micro-fix 1: parenthetical effective interest rate does not flip USD to PERCENT; Redemption Percentage -> PERCENT.
        assert by_val[Decimal(43700)].unit == "USD"
        assert by_val[Decimal(43700)].scale_exp == 6
        assert by_val[Decimal("100.875")].unit == "PERCENT"
        assert by_val[Decimal("100.875")].scale_exp == 0

        # Micro-fix 2: Final Maturity column -> YEARS, scale_exp=0.
        assert by_val[Decimal(2028)].unit == "YEARS"
        assert by_val[Decimal(2028)].scale_exp == 0

        # Micro-fix 3: Relative maturity buckets -> MATURITY_BUCKET.
        assert by_val[Decimal(2)].period_type == "MATURITY_BUCKET"
        assert by_val[Decimal(2)].period_end == "SHORT_TERM"
        assert by_val[Decimal(4)].period_end == "1-3Y"
        assert by_val[Decimal(5)].period_end == "3-5Y"
        assert by_val[Decimal(36)].period_end == "GT_5Y"

    def test_pinner_allow_reserve_opt_in(self, tmp_path: Path) -> None:
        pinner_default = EdgarPinner(
            cache_dir=tmp_path,
            user_agent="TieoutTest researcher@krattiger.dev",
        )
        # 0000797468 (OXY) is inside sealed reserve_v2_30.json.
        assert "0000797468" in pinner_default._blocked_ciks
        pinner_open = EdgarPinner(
            cache_dir=tmp_path,
            user_agent="TieoutTest researcher@krattiger.dev",
            allow_reserve=True,
        )
        assert pinner_open._blocked_ciks == frozenset()

    def test_zero_width_space_hidden_spacer_rows_and_header_years_not_emitted(self) -> None:
        # RC1 (AR/AMC/CCOI/OI) + RC3 (AMC T248 header years).
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<table>"
            b'<tr style="height:1pt;"><td><div style="height:1pt;overflow:hidden;">&#8203;</div></td>'
            b'<td><div style="height:1pt;overflow:hidden;">&#8203;</div></td>'
            b'<td><div style="height:1pt;overflow:hidden;">&#8203;</div></td></tr>'
            b'<tr><td><span style="visibility:hidden;">&#8203;</span></td>'
            b"<td colspan='2'>December 31,</td></tr>"
            b"<tr><td><b>(In millions)</b></td><td>2025</td><td>2024</td></tr>"
            b"<tr><td>Senior Notes due 2029</td><td>( 14.6 )</td><td>( 20.9 )</td></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        # Bare header years 2025/2024 must NOT be emitted as USD cells; only -14.6 and -20.9.
        assert len(res.cells) == 2
        vals = {c.decimal_value: c for c in res.cells}
        assert set(vals.keys()) == {Decimal("-14.6"), Decimal("-20.9")}
        assert vals[Decimal("-14.6")].scale_exp == 6
        assert vals[Decimal("-14.6")].period_end == "2025-12-31"
        assert vals[Decimal("-14.6")].col_header_path == ("December 31,", "2025")

    def test_page_break_continuation_inherits_headers_and_scale(self) -> None:
        # RC2 (CHTR T024 / BXP T048 / GTN T072): continuation table after bare page number '51'.
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<p>Long-term debt consisted of the following (in millions):</p>"
            b"<table>"
            b"<tr><td>Tranche</td><td>Principal</td><td>Carrying Value</td></tr>"
            b"<tr><td>6.000% senior notes due 2028</td><td>1,000</td><td>992</td></tr>"
            b"</table>"
            b"<div>51</div>"
            b"<table>"
            b"<tr><td>7.375% senior notes due 2031</td><td>1,100</td><td>1,092</td></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        by_val = {c.decimal_value: c for c in res.cells}
        c_cont = by_val[Decimal(1100)]
        assert c_cont.scale_exp == 6
        assert c_cont.col_header_path == ("Principal", "(continued)")
        assert by_val[Decimal(1092)].col_header_path == ("Carrying Value", "(continued)")

    def test_inline_percent_count_columns_and_standalone_footnote_cells(self) -> None:
        # RC3: JBLU T039 colspan+%, JBLU T020 / DHC T060 COUNT cols, VNO T089 standalone '(2)'.
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<p>Debt and contractual schedules (in millions):</p>"
            b"<table>"
            b"<tr><td>Facility</td><td>December 31, 2025</td><td colspan='3'>December 31, 2025</td></tr>"
            b"<tr><td>Fixed rate notes</td><td>$43</td><td colspan='2'>5.0</td><td>%</td></tr>"
            b"</table>"
            b"<p>Firm aircraft orders include the following aircraft:</p>"
            b"<table>"
            b"<tr><td>Year</td><td>Airbus A220</td><td>Number of Properties Secured</td></tr>"
            b"<tr><td>2026</td><td>14</td><td>8</td></tr>"
            b"</table>"
            b"<p>Maturities of unsecured debt (in thousands):</p>"
            b"<table>"
            b"<tr><td>Year Ended December 31,</td><td>Unsecured Debt</td><td></td></tr>"
            b"<tr><td>2027</td><td>1,520,420</td><td>(2)</td></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        by_val = {c.decimal_value: c for c in res.cells}

        # JBLU inline %: 5.0 -> PERCENT e0, NOT USD e6.
        assert by_val[Decimal("5.0")].unit == "PERCENT"
        assert by_val[Decimal("5.0")].scale_exp == 0

        # JBLU/DHC count columns: 14 and 8 -> COUNT e0, NOT USD.
        assert by_val[Decimal(14)].unit == "COUNT"
        assert by_val[Decimal(14)].scale_exp == 0
        assert by_val[Decimal(8)].unit == "COUNT"
        assert by_val[Decimal(8)].scale_exp == 0

        # VNO standalone '(2)': attached to 1,520,420 footnote_refs, NEVER emitted as -2 USD.
        assert Decimal(-2) not in by_val
        assert by_val[Decimal(1520420)].footnote_refs == ("(2)",)

    def test_continuation_active_col_alignment_written_five_and_indicated_market_price(self) -> None:
        # CHTR T023->T024 active-col alignment when continuation drops '$' spacer column,
        # MAC T024 'More than five years' -> GT_5Y, OI T105 'Indicated Market Price' -> PERCENT e0.
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<p>Long-term debt (in millions):</p>"
            b"<table>"
            b"<tr><td>Tranche</td><td colspan='2'>Principal</td><td colspan='2'>Accreted Value</td></tr>"
            b"<tr><td>5.500% notes due 2028</td><td>$</td><td>750</td><td>$</td><td>744</td></tr>"
            b"</table>"
            b"<div>51</div>"
            b"<table>"
            b"<tr><td>7.375% notes due 2031</td><td>1,100</td><td>1,092</td></tr>"
            b"</table>"
            b"<p>Payment due by period (in thousands):</p>"
            b"<table>"
            b"<tr><td>Obligation</td><td>More than five years</td><td>Indicated Market Price</td></tr>"
            b"<tr><td>Total</td><td>1,157,793</td><td>103.21</td></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        by_val = {c.decimal_value: c for c in res.cells}

        # Continuation aligned by distinct active data cols despite dropped '$' columns.
        assert by_val[Decimal(1100)].col_header_path == ("Principal", "(continued)")
        assert by_val[Decimal(1100)].scale_exp == 6
        assert by_val[Decimal(1092)].col_header_path == ("Accreted Value", "(continued)")

        # MAC T024: 'More than five years' -> GT_5Y (takes precedence over Total row).
        assert by_val[Decimal(1157793)].period_type == "MATURITY_BUCKET"
        assert by_val[Decimal(1157793)].period_end == "GT_5Y"

        # OI T105: 'Indicated Market Price' -> PERCENT e0 (not e0 USD).
        assert by_val[Decimal("103.21")].unit == "PERCENT"
        assert by_val[Decimal("103.21")].scale_exp == 0

    def test_apa_negative_integers_not_swallowed_and_ohi_bare_maturity_year(self) -> None:
        # APA T085 (#275): Parenthesized negative integers "( 12 )" and "( 10 )" in dated/monetary
        # columns must NEVER be swallowed into the previous column's footnote_refs.
        # OHI T272 (#117): Bare "Maturity" column with 4-digit year ("2028", "2030") -> YEARS e0.
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<p>Financing costs (In millions):</p>"
            b"<table>"
            b"<tr><td></td><td colspan='3'>For the Year Ended December 31,</td></tr>"
            b"<tr><td>(In millions)</td><td>2025</td><td>2024</td><td>2023</td></tr>"
            b"<tr><td>Interest expense</td><td>380</td><td>340</td><td>310</td></tr>"
            b"<tr><td>Interest income</td><td>( 25 )</td><td>( 12 )</td><td>( 10 )</td></tr>"
            b"</table>"
            b"<p>Senior notes schedule (in thousands):</p>"
            b"<table>"
            b"<tr><td>Description</td><td>Maturity</td><td>Rate</td><td>Principal</td></tr>"
            b"<tr><td>2028 notes</td><td>2028</td><td>4.75%</td><td>550,000</td></tr>"
            b"<tr><td>2030 notes</td><td>2030</td><td>5.25%</td><td>700,000</td></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        by_val = {c.decimal_value: c for c in res.cells}

        # All three negative interest-income cells must be preserved as separate e6 USD cells.
        assert Decimal(-25) in by_val
        assert Decimal(-12) in by_val
        assert Decimal(-10) in by_val
        assert by_val[Decimal(-25)].footnote_refs == ()
        assert by_val[Decimal(-12)].scale_exp == 6
        assert by_val[Decimal(-12)].unit == "USD"
        assert by_val[Decimal(-10)].scale_exp == 6
        assert by_val[Decimal(-10)].unit == "USD"

        # Bare "Maturity" column years -> YEARS e0, never e3 USD.
        assert by_val[Decimal(2028)].unit == "YEARS"
        assert by_val[Decimal(2028)].scale_exp == 0
        assert by_val[Decimal(2030)].unit == "YEARS"
        assert by_val[Decimal(2030)].scale_exp == 0
        assert by_val[Decimal(550000)].unit == "USD"
        assert by_val[Decimal(550000)].scale_exp == 3

    def test_rrc_t045_sensitivity_percent_subheader_row_not_emitted_as_data(self) -> None:
        # Regression for RRC T045:R03: "Fair Value | 10% | 25% | 10% | 25%" is a column sub-header
        # row, NOT data cells, and the monetary data cells below it remain USD (not flipped to PERCENT).
        raw_html = (
            b"<html><body>"
            b"<ix:nonNumeric name='us-gaap:DebtDisclosureTextBlock'>"
            b"<p>Derivative sensitivity analysis (in thousands):</p>"
            b"<table>"
            b"<tr><td></td><td colspan='5'>Hypothetical Change in Fair Value</td></tr>"
            b"<tr><td></td><td></td><td colspan='2'>Increase in Commodity Price of</td>"
            b"<td colspan='2'>Decrease in Commodity Price of</td></tr>"
            b"<tr><td></td><td>Fair Value</td><td>10%</td><td>25%</td><td>10%</td><td>25%</td></tr>"
            b"<tr><td>Swaps</td><td>$ 50,631</td><td>$ (72,105)</td><td>$ (180,264)</td>"
            b"<td>$ 72,105</td><td>$ 180,264</td></tr>"
            b"</table></ix:nonNumeric></body></html>"
        )
        filing = _make_filing(raw_html)
        res = extract_html_tables(filing, raw_html)
        # Only the 5 Swaps USD cells should be emitted (zero 10%/25% sub-header PERCENT cells).
        assert len(res.cells) == 5
        assert all(c.unit == "USD" and c.scale_exp == 3 for c in res.cells)
        by_val = {c.decimal_value: c for c in res.cells}
        assert by_val[Decimal(50631)].col_header_path == ("Hypothetical Change in Fair Value", "Fair Value")
        assert by_val[Decimal(-72105)].col_header_path == (
            "Hypothetical Change in Fair Value",
            "Increase in Commodity Price of",
            "10%",
        )
        assert by_val[Decimal(72105)].col_header_path == (
            "Hypothetical Change in Fair Value",
            "Decrease in Commodity Price of",
            "10%",
        )
