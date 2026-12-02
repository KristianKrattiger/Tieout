# M1-A Prospective Gold Audit Sheet (`reserve_30.json`, N = 300)

- **Frozen Commit (`m1-freeze`):** `a6ab2a5d254a3e93e9997d77623da4e767eb2025`
- **Deterministic PRNG Seed:** `0xa6ab2a5d254a3e93` (`12009739410859507347`)
- **Reserve Split SHA-256:** `927ff34fc0f9e56488f29369f8f411566930667d35f2e253c22e1bca80beca28`
- **Total Sampled Cells:** `300` (10 per issuer: 2 A-BS, 2 A-CF, 3 B-FAC, 3 B-MAT)
- **Pass Bar (`docs/M1_PREREG.md` §4):** Exact match on `(decimal_value, scale_exp, period, row/col headers)` `>= 95.0%` (`>= 285 / 300`), `0` silent column-shift corruptions.

---

## KSS — Kohl's Corp (`0001193125-26-115982`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 001 | A-BS | A | `IX_BS` | `290` | `290` | `6` | `USD` | `INSTANT/2025-02-01` | Liabilities and Shareholders’ Equity > Borrowings under revolving credit facility | Consolidated Balance Sheet > 2025-02-01 | - | `OK` | [ ] |
| 002 | A-BS | A | `IX_BS` | `85` | `85` | `6` | `USD` | `INSTANT/2026-01-31` | Liabilities and Shareholders’ Equity > Current portion of: > Finance leases and financing obligations | Consolidated Balance Sheet > 2026-01-31 | - | `OK` | [ ] |
| 003 | A-CF | A | `IX_CF` | `11` | `11` | `6` | `USD` | `DURATION/2026-01-31` | Consolidated Statement of Cash Flows > Financing activities > Discount (premium paid) on redemption of debt | Consolidated Statement of Cash Flows > 2025-02-02 to 2026-01-31 | - | `OK` | [ ] |
| 004 | A-CF | A | `IX_CF` | `18` | `18` | `6` | `USD` | `DURATION/2026-01-31` | Consolidated Statement of Cash Flows > Operating activities > Adjustments to reconcile net income to net cash provided by operating activities: > Other non-cash items | Consolidated Statement of Cash Flows > 2025-02-02 to 2026-01-31 | - | `OK` | [ ] |
| 005 | B-MAT | B | `T045` | `1,535` | `1535` | `6` | `USD` | `INSTANT/2025-02-01` | Item 8 - Debt Footnote > Outstanding secured and unsecured senior debt | Outstanding > February 1, 2025 | - | `OK` | [ ] |
| 006 | B-MAT | B | `T045` | `3.40` | `3.40` | `0` | `PERCENT` | `MATURITY_BUCKET/2031` | Item 8 - Debt Footnote > 2031 | Effective Rate at Issuance | - | `OK` | [ ] |
| 007 | B-MAT | B | `T045` | `10.00` | `10.00` | `0` | `PERCENT` | `MATURITY_BUCKET/2030` | Item 8 - Debt Footnote > 2030 | Coupon Rate | - | `OK` | [ ] |
| 008 | B-MAT* | B | `T045` | `427` | `427` | `6` | `USD` | `INSTANT/2025-02-01` | Item 8 - Debt Footnote > 2045 | Outstanding > February 1, 2025 | - | `OK` | [ ] |
| 009 | B-MAT* | B | `T045` | `1,174` | `1174` | `6` | `USD` | `INSTANT/2025-02-01` | Item 8 - Debt Footnote > Long-term secured and unsecured senior debt | Outstanding > February 1, 2025 | - | `OK` | [ ] |
| 010 | B-MAT* | B | `T045` | `7.25` | `7.25` | `0` | `PERCENT` | `MATURITY_BUCKET/2029` | Item 8 - Debt Footnote > 2029 | Coupon Rate | - | `OK` | [ ] |
## JBLU — JetBlue Airways Corp (`0001158463-26-000007`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 011 | A-BS | A | `IX_BS` | `79` | `79` | `6` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND STOCKHOLDERS' EQUITY > CURRENT LIABILITIES > Current operating lease liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 012 | A-BS | A | `IX_BS` | `1,921` | `1921` | `6` | `USD` | `INSTANT/2024-12-31` | ASSETS > CURRENT ASSETS > Cash and cash equivalents | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 013 | A-CF | A | `IX_CF` | `94` | `-94` | `6` | `USD` | `DURATION/2025-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES > Net cash (used in) provided by operating activities | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 014 | A-CF | A | `IX_CF` | `602` | `-602` | `6` | `USD` | `DURATION/2025-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES > Net loss | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 015 | B-FAC | B | `T039` | `58` | `58` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Fixed rate enhanced equipment notes > 2019-1 Series B, due through 2027 | December 31, 2024 | - | `OK` | [ ] |
| 016 | B-FAC | B | `T039` | `132` | `132` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Unsecured Debt > Unsecured American Rescue Plan Act of 2021 Payroll Support loan, due through 2031 | December 31, 2024 | - | `OK` | [ ] |
| 017 | B-FAC | B | `T039` | `4.0` | `4.0` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Fixed rate enhanced equipment notes > Fixed rate equipment notes, due through 2028 | December 31, 2025 | - | `OK` | [ ] |
| 018 | B-MAT | B | `T020` | `3` | `3` | `0` | `USD` | `MATURITY_BUCKET/2030` | Item 7 - Liquidity and Capital Resources > 2030 | Airbus A321neo (3) | - | `OK` | [ ] |
| 019 | B-MAT | B | `T019` | `431` | `431` | `6` | `USD` | `MATURITY_BUCKET/2028` | Item 7 - Liquidity and Capital Resources > Other obligations | Payments due in > 2028 | (3) | `OK` | [ ] |
| 020 | B-MAT | B | `T019` | `1,746` | `1746` | `6` | `USD` | `MATURITY_BUCKET/2030` | Item 7 - Liquidity and Capital Resources > Total | Payments due in > 2030 | - | `OK` | [ ] |
## HTZ — Hertz Global Holdings, Inc (`0001657853-26-000008`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 021 | A-BS | A | `IX_BS` | `1,167` | `1167` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > ASSETS > Total cash and cash equivalents and restricted cash and cash equivalents | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 022 | A-BS | A | `IX_BS` | `2,088` | `2088` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > ASSETS > Operating lease right-of-use assets | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 023 | A-CF | A | `IX_CF` | `39` | `39` | `6` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > Cash flows from operating activities: > Adjustments to reconcile net income (loss) to net cash provided by (used in) operating activities: > Changes in assets and liabilities: > Prepaid expenses and other assets | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 024 | A-CF | A | `IX_CF` | `2,224` | `2224` | `6` | `USD` | `DURATION/2024-12-31` | Statement [Table] > Statement [Line Items] > Cash flows from operating activities: > Adjustments to reconcile net income (loss) to net cash provided by (used in) operating activities: > Net cash provided by (used in) operating activities | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 025 | B-FAC | B | `T026` | `250` | `250` | `6` | `USD` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > Principal | December 31, 2025 | - | `OK` | [ ] |
| 026 | B-FAC | B | `T062` | `78` | `78` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Fair Value of the Exchange Features 2029 | December 31, 2025 | (7) | `OK` | [ ] |
| 027 | B-FAC | B | `T063` | `550` | `550` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > HVF III Series 2025-6 | December 31, 2025 | (12) | `OK` | [ ] |
| 028 | B-MAT | B | `T068` | `6` | `6` | `6` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 8 - Debt Footnote > Total Non-Vehicle Debt | After 2030 | - | `OK` | [ ] |
| 029 | B-MAT | B | `T068` | `6` | `6` | `6` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 8 - Debt Footnote > Other Non-Vehicle Debt | After 2030 | - | `OK` | [ ] |
| 030 | B-MAT | B | `T068` | `18` | `18` | `6` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > Total Non-Vehicle Debt | 2027 | - | `OK` | [ ] |
## CNK — Cinemark Holdings, Inc. (`0001193125-26-056015`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 031 | A-BS | A | `IX_BS` | `784.0` | `784.0` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > Liabilities and equity > Long-term liabilities > Operating lease obligations, less current portion | Consolidated Balance Sheet > 2024-12-31 | FNT_ad250deb-5c5f-48e9-8ac8-7d8775e77388 | `OK` | [ ] |
| 032 | A-BS | A | `IX_BS` | `93.7` | `93.7` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > Liabilities and equity > Long-term liabilities > Finance lease obligations, less current portion | Consolidated Balance Sheet > 2025-12-31 | FNT_ad250deb-5c5f-48e9-8ac8-7d8775e77388 | `OK` | [ ] |
| 033 | A-CF | A | `IX_CF` | `10.6` | `10.6` | `6` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > Operating activities > Adjustments to reconcile net income to cash provided by operating activities: > Deferred income tax expense (benefit) | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 034 | A-CF | A | `IX_CF` | `16.6` | `16.6` | `6` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > Operating activities > Adjustments to reconcile net income to cash provided by operating activities: > Impairment of long-lived and other assets | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 035 | B-FAC | B | `T017` | `460.0` | `460.0` | `6` | `USD` | `INSTANT/2024-12-31` | Item 7 - Liquidity and Capital Resources > Cinemark Holdings, Inc. 4.50% convertible senior notes due August 2025 | December 31, > 2024 | - | `OK` | [ ] |
| 036 | B-FAC | B | `T081` | `0.2` | `0.2` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > $ | Estimated > Fair Value at > December 31, | - | `UNKNOWN_PERIOD` | [ ] |
| 037 | B-FAC | B | `T076` | `1,897.3` | `1897.3` | `0` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Total long-term debt carrying value | December 31, > 2025 | (1) | `SCALE_0_LARGE_USD` | [ ] |
| 038 | B-MAT | B | `T019` | `4,066.0` | `4066.0` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 7 - Liquidity and Capital Resources > Total obligations | Payments Due by Period > (in millions) > Total | - | `OK` | [ ] |
| 039 | B-MAT | B | `T016` | `9.4` | `9.4` | `0` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 7 - Liquidity and Capital Resources > 5/15/2025 | Total > Dividends (1) | - | `OK` | [ ] |
| 040 | B-MAT | B | `T080` | `6.4` | `6.4` | `0` | `USD` | `MATURITY_BUCKET/2029` | Item 8 - Debt Footnote > 2029 | col_1 | - | `WEAK_HEADER` | [ ] |
## DVA — DaVita Inc. (`0000927066-26-000012`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 041 | A-BS | A | `IX_BS` | `2,175,658` | `2175658` | `3` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND EQUITY > Long-term operating lease liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 042 | A-BS | A | `IX_BS` | `10,163,988` | `10163988` | `3` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND EQUITY > Long-term debt | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 043 | A-CF | A | `IX_CF` | `29,963` | `-29963` | `3` | `USD` | `DURATION/2025-12-31` | Cash flows from operating activities: > Changes in operating assets and liabilities, net of effect of acquisitions and divestitures: > Other current liabilities | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 044 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `3` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities: > Impairment charges | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 045 | B-FAC | B | `T078` | `25,840` | `25840` | `3` | `USD` | `DURATION/2023-12-31` | Item 8 - Debt Footnote > Related income tax | Reclassification from accumulated other comprehensive income into net income > Year ended December 31, > 2023 | - | `OK` | [ ] |
| 046 | B-FAC | B | `T078` | `103,567` | `-103567` | `3` | `USD` | `DURATION/2023-12-31` | Item 8 - Debt Footnote > Interest rate cap agreements | Reclassification from accumulated other comprehensive income into net income > Year ended December 31, > 2023 | - | `OK` | [ ] |
| 047 | B-FAC | B | `T028` | `275` | `-275` | `6` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Net cash provided by financing activities > Debt proceeds (payments), net | Annual change > Amount > (dollars in millions) | - | `UNKNOWN_PERIOD` | [ ] |
| 048 | B-MAT | B | `T076` | `1,250,000` | `1250000` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > 2023 | Notional amount effective through December 31 > 2025 | - | `OK` | [ ] |
| 049 | B-MAT | B | `T039` | `3,001` | `3001` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 7 - Liquidity and Capital Resources > Operating leases, including imputed interest | Total > (dollars in millions) | (2) | `OK` | [ ] |
| 050 | B-MAT | B | `T076` | `1,000,000` | `1000000` | `3` | `USD` | `INSTANT/2027-12-31` | Item 8 - Debt Footnote > 2025 | Notional amount effective through December 31 > 2027 | - | `OK` | [ ] |
## VNO — Vornado Realty Trust (`0000899689-26-000009`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 051 | A-BS | A | `IX_BS` | `166,024` | `166024` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > ASSETS > Net investment in lease | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 052 | A-BS | A | `IX_BS` | `136,696` | `136696` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > ASSETS > Restricted cash | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 053 | A-CF | A | `IX_CF` | `35,291` | `35291` | `3` | `USD` | `DURATION/2025-12-31` | Statement [Table] > Statement [Line Items] > Cash Flows from Operating Activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Net gains on disposition of wholly owned and partially owned assets | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 054 | A-CF | A | `IX_CF` | `38,970` | `38970` | `3` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > Cash Flows from Financing Activities: > Distributions to noncontrolling interests | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 055 | B-FAC | B | `T088` | `5.05` | `5.05` | `0` | `PERCENT` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Fixed rate | Weighted Average Interest Rate as of December 31, 2025 (1) | (2) | `OK` | [ ] |
| 056 | B-FAC | B | `T088` | `4,086` | `-4086` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Unsecured Debt > Deferred financing costs, net and other | Balance as of December 31, > 2024 | - | `OK` | [ ] |
| 057 | B-FAC | B | `T088` | `1,115,776` | `1115776` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Variable rate | Balance as of December 31, > 2024 | (3) | `OK` | [ ] |
| 058 | B-MAT | B | `T089` | `400,000` | `400000` | `3` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | Unsecured Debt | (1) | `OK` | [ ] |
| 059 | B-MAT | B | `T089` | `1,520,420` | `1520420` | `3` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > 2027 | Unsecured Debt | - | `OK` | [ ] |
| 060 | B-MAT | B | `T089` | `2` | `-2` | `3` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > 2027 | col_7 | - | `WEAK_HEADER` | [ ] |
## SBGI — Sinclair, Inc. (`0001971213-26-000012`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 061 | A-BS | A | `IX_BS` | `112` | `112` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement > LIABILITIES AND EQUITY > Operating lease liabilities, less current portion | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 062 | A-BS | A | `IX_BS` | `24` | `24` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement > LIABILITIES AND EQUITY > Current Liabilities: > Current portion of operating lease liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 063 | A-CF | A | `IX_CF` | `495` | `-495` | `6` | `USD` | `DURATION/2024-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES > Adjustments to reconcile net (loss) income to net cash flows from operating activities: > Changes in assets and liabilities, net of acquisitions and dispositions: > Increase (decrease) in accounts payable and accrued and other current liabilities | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 064 | A-CF | A | `IX_CF` | `235` | `235` | `6` | `USD` | `DURATION/2023-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES > Adjustments to reconcile net (loss) income to net cash flows from operating activities: > Net cash flows from operating activities | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 065 | B-FAC | B | `T081` | `274` | `274` | `6` | `USD` | `INSTANT/2024` | Item 8 - Debt Footnote > STG Notes > 5.125 % Senior notes, due February 15, 2027 | 2024 | (a), (b) | `OK` | [ ] |
| 066 | B-FAC | B | `T145` | `4.52` | `4.52` | `0` | `PERCENT` | `DURATION/2025` | Item 8 - Debt Footnote > STG Notes > 4.375 % Secured Notes | Weighted Average Effective Rate > 2025 | - | `OK` | [ ] |
| 067 | B-FAC | B | `T142` | `4,091` | `4091` | `6` | `USD` | `INSTANT/2024` | Item 8 - Debt Footnote > STG Notes > Net carrying value of long-term debt | 2024 | - | `OK` | [ ] |
| 068 | B-MAT | B | `T144` | `398` | `398` | `6` | `USD` | `MATURITY_BUCKET/2028` | Item 8 - Debt Footnote > 2028 | Total | - | `OK` | [ ] |
| 069 | B-MAT | B | `T083` | `18` | `18` | `6` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > 2027 | Notes and Credit Agreements | - | `OK` | [ ] |
| 070 | B-MAT | B | `T144` | `1,191` | `1191` | `6` | `USD` | `MATURITY_BUCKET/2030` | Item 8 - Debt Footnote > 2030 | Total | - | `OK` | [ ] |
## AAL — American Airlines Group Inc. (`0000006201-26-000014`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 071 | A-BS | A | `IX_BS` | `804` | `804` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > ASSETS > Current assets > Cash | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 072 | A-BS | A | `IX_BS` | `25,154` | `25154` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES AND STOCKHOLDERS’ EQUITY (DEFICIT) > Noncurrent liabilities > Long-term debt and finance leases, net of current maturities | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 073 | A-CF | A | `IX_CF` | `2,254` | `2254` | `6` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Depreciation and amortization | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 074 | A-CF | A | `IX_CF` | `41` | `41` | `6` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Special items, net non-cash | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 075 | B-FAC | B | `T082` | `4,094` | `4094` | `0` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Secured > Equipment loans and other notes payable, fixed and variable interest rates ranging from 2.55 % to 6.56 %, averaging 5.57 %, maturing from 2026 to 2037 | December 31, > 2024 | (e) | `SCALE_0_LARGE_USD` | [ ] |
| 076 | B-FAC | B | `T082` | `1,757` | `1757` | `0` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Unsecured > PSP1 Promissory Note, variable interest rate of 5.92 %, interest only payments until due in April 2030 | December 31, > 2025 | (f) | `SCALE_0_LARGE_USD` | [ ] |
| 077 | B-FAC | B | `T082` | `1,000` | `1000` | `0` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Unsecured > 6.50 % convertible senior notes | December 31, > 2024 | (g) | `SCALE_0_LARGE_USD` | [ ] |
| 078 | B-MAT | B | `T058` | `4,021` | `4021` | `6` | `USD` | `DURATION/2028` | Item 7 - Liquidity and Capital Resources > Aircraft and engine purchase commitments (e) (See Note 10(a)) | Payments Due by Period > 2028 | - | `OK` | [ ] |
| 079 | B-MAT | B | `T058` | `1,487` | `1487` | `6` | `USD` | `DURATION/2026` | Item 7 - Liquidity and Capital Resources > Operating lease commitments (See Note 4) | Payments Due by Period > 2026 | - | `OK` | [ ] |
| 080 | B-MAT | B | `T058` | `22,201` | `22201` | `6` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 7 - Liquidity and Capital Resources > Total AAG Contractual Obligations | Payments Due by Period > 2031 and Thereafter | - | `OK` | [ ] |
## DHC — Diversified Healthcare Trust (`0001075415-26-000013`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 081 | A-BS | A | `IX_BS` | `4,361,250` | `4361250` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement > ASSETS > Total assets | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 082 | A-BS | A | `IX_BS` | `16,392` | `16392` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement > ASSETS > Restricted cash | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 083 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `3` | `USD` | `DURATION/2023-12-31` | CASH FLOWS FROM INVESTING ACTIVITIES: > Purchase of interest rate cap | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 084 | A-CF | A | `IX_CF` | `70,734` | `70734` | `3` | `USD` | `DURATION/2024-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES: > Adjustments to reconcile net loss to cash (used in) provided by operating activities: > Impairment of assets | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 085 | B-FAC | B | `T061` | `58` | `58` | `3` | `USD` | `DURATION/2025-12-31` | Item 8 - Debt Footnote > September 2025 | Secured Property Count > Repayments during the year ended December 31, 2025: | (1) | `OK` | [ ] |
| 086 | B-FAC | B | `T060` | `953,585` | `953585` | `3` | `USD` | `INSTANT/2024` | Item 8 - Debt Footnote > Total secured and other debt, net | Principal Balance as of December 31, (1) > 2024 | - | `OK` | [ ] |
| 087 | B-FAC | B | `T060` | `4` | `4` | `0` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Mortgage note | Number of Properties Securing > At December 31, 2025 | - | `OK` | [ ] |
| 088 | B-MAT | B | `T062` | `435,151` | `435151` | `3` | `USD` | `MATURITY_BUCKET/2030` | Item 8 - Debt Footnote > 2030 | Principal Payment | - | `OK` | [ ] |
| 089 | B-MAT | B | `T062` | `1,866` | `1866` | `3` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | Principal Payment | - | `OK` | [ ] |
| 090 | B-MAT | B | `T062` | `2,444,116` | `2444116` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Total | Principal Payment | - | `UNKNOWN_PERIOD` | [ ] |
## MAC — Macerich Co (`0000912242-26-000016`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 091 | A-BS | A | `IX_BS` | `89,858` | `89858` | `3` | `USD` | `INSTANT/2024-12-31` | ASSETS: > Cash and cash equivalents | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 092 | A-BS | A | `IX_BS` | `8,368,685` | `8368685` | `3` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND EQUITY: > Total liabilities and equity | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 093 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `3` | `USD` | `DURATION/2024-12-31` | Cash flows from financing activities: > Contributions from noncontrolling interests | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 094 | A-CF | A | `IX_CF` | `283,445` | `283445` | `3` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities: > Net cash provided by operating activities | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 095 | B-FAC | B | `T025` | `1,007` | `1007` | `3` | `USD` | `DURATION/2021` | Item 7 - Liquidity and Capital Resources > Adjustments to reconcile net (loss) income attributable to the Company to FFO attributable to common stockholders and unit holders—basic and diluted > (Gain) loss on extinguishment of debt, net—consolidated assets | 2021 | - | `OK` | [ ] |
| 096 | B-FAC | B | `T025` | `413,213` | `413213` | `3` | `USD` | `DURATION/2023` | Item 7 - Liquidity and Capital Resources > Adjustments to reconcile net (loss) income attributable to the Company to FFO attributable to common stockholders and unit holders—basic and diluted > FFO attributable to common stockholders and unit holders excluding financing expense in connection with Chandler Freehold, (gain) loss on extinguishment of debt, net, accrued default interest expense and loss (gain) on non-real estate investments—diluted | 2023 | - | `OK` | [ ] |
| 097 | B-FAC | B | `T025` | `403,039` | `403039` | `3` | `USD` | `DURATION/2021` | Item 7 - Liquidity and Capital Resources > Adjustments to reconcile net (loss) income attributable to the Company to FFO attributable to common stockholders and unit holders—basic and diluted > FFO attributable to common stockholders and unit holders excluding financing expense in connection with Chandler Freehold, (gain) loss on extinguishment of debt, net, accrued default interest expense and loss (gain) on non-real estate investments—diluted | 2021 | - | `OK` | [ ] |
| 098 | B-MAT | B | `T024` | `1,581,922` | `1581922` | `3` | `USD` | `MATURITY_BUCKET/1-3Y` | Item 7 - Liquidity and Capital Resources > Total / subtotal (unlabeled row 5) | Payment Due by Period > 1 - 3 years | - | `OK` | [ ] |
| 099 | B-MAT | B | `T024` | `21,016` | `21016` | `3` | `USD` | `MATURITY_BUCKET/1-3Y` | Item 7 - Liquidity and Capital Resources > Lease obligations | Payment Due by Period > 1 - 3 years | (2) | `OK` | [ ] |
| 100 | B-MAT | B | `T060` | `744,265` | `744265` | `3` | `USD` | `MATURITY_BUCKET/2028` | Item 8 - Debt Footnote > 2028 | col_3 | - | `WEAK_HEADER` | [ ] |
## AR — Antero Resources Corp (`0001104659-26-013386`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 101 | A-BS | A | `IX_BS` | `1,612,288` | `1612288` | `3` | `USD` | `INSTANT/2025-12-31` | Consolidated Balance Sheets > Statement [Table] > Statement > Liabilities and Equity > Long-term liabilities: > Long-term lease liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 102 | A-BS | A | `IX_BS` | `210,000` | `210000` | `3` | `USD` | `INSTANT/2025-12-31` | Consolidated Balance Sheets > Statement [Table] > Statement > Assets > Current assets: > Restricted cash | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 103 | A-CF | A | `IX_CF` | `111,049` | `111049` | `3` | `USD` | `DURATION/2025-12-31` | Consolidated Statements of Cash Flows > Cash flows provided by (used in) operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Commodity derivative fair value gains | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 104 | A-CF | A | `IX_CF` | `25,383` | `25383` | `3` | `USD` | `DURATION/2023-12-31` | Consolidated Statements of Cash Flows > Cash flows provided by (used in) operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Settled commodity derivative gains (losses) | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 105 | B-FAC | B | `T317` | `600,000` | `600000` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > 5.375 % senior notes due 2030 | col_6 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 106 | B-FAC | B | `T317` | `5,977` | `-5977` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Unamortized debt issuance costs | col_6 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 107 | B-FAC | B | `T317` | `1,489,230` | `1489230` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Long-term debt | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 108 | B-FAC* | B | `T317` | `407,115` | `407115` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > 7.625 % senior notes due 2029 | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 109 | B-FAC* | B | `T317` | `1,403,953` | `1403953` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Total principal | col_6 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 110 | B-FAC* | B | `T317` | `393,200` | `393200` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Credit Facility | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
## AMC — AMC Entertainment Holdings, Inc. (`0001411579-26-000016`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 111 | A-BS | A | `IX_BS` | `4,018.6` | `4018.6` | `6` | `USD` | `INSTANT/2025-12-31` | CONSOLIDATED BALANCE SHEETS > LIABILITIES AND STOCKHOLDERS' DEFICIT > Current liabilities: > Corporate borrowings | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 112 | A-BS | A | `IX_BS` | `64.2` | `64.2` | `6` | `USD` | `INSTANT/2024-12-31` | CONSOLIDATED BALANCE SHEETS > LIABILITIES AND STOCKHOLDERS' DEFICIT > Current liabilities: > Current maturities of corporate borrowings | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 113 | A-CF | A | `IX_CF` | `12.6` | `-12.6` | `6` | `USD` | `DURATION/2023-12-31` | CONSOLIDATED STATEMENTS OF CASH FLOWS > Statement [Table] > Statement > Cash flows from operating activities: > Adjustments to reconcile net loss to net cash used in operating activities: > Loss (gain) on investments in Hycroft | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 114 | A-CF | A | `IX_CF` | `215.2` | `-215.2` | `6` | `USD` | `DURATION/2023-12-31` | CONSOLIDATED STATEMENTS OF CASH FLOWS > Statement [Table] > Statement > Cash flows from operating activities: > Net cash used in operating activities | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 115 | B-FAC | B | `T253` | `323.3` | `-323.3` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Carrying value | col_9 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 116 | B-FAC | B | `T261` | `99.0` | `99.0` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Loss on extinguishment of Existing 7.5% Notes | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 117 | B-FAC | B | `T248` | `2025` | `2025` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > (In millions) | col_2 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 118 | B-MAT | B | `T252` | `139.7` | `139.7` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Total non-related party transactions | col_3 | - | `WEAK_HEADER` | [ ] |
| 119 | B-MAT | B | `T252` | `1.2` | `1.2` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Second Lien Notes due 2026 | col_15 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 120 | B-MAT | B | `T252` | `139.7` | `139.7` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Second Lien Notes due 2026 | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
## SGRY — Surgery Partners, Inc. (`0001638833-26-000008`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 121 | A-BS | A | `IX_BS` | `7,890.0` | `7890.0` | `6` | `USD` | `INSTANT/2024-12-31` | ASSETS > Total assets | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 122 | A-BS | A | `IX_BS` | `3,602.9` | `3602.9` | `6` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND STOCKHOLDERS' EQUITY > Current liabilities: > Long-term debt, less current maturities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 123 | A-CF | A | `IX_CF` | `0.6` | `0.6` | `6` | `USD` | `DURATION/2025-12-31` | Cash flows from financing activities: > Proceeds (payments) related to ownership transactions with non-controlling interest holders | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 124 | A-CF | A | `IX_CF` | `256.8` | `256.8` | `6` | `USD` | `DURATION/2025-12-31` | Supplemental cash flow information: > Interest paid, net of interest income received | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 125 | B-FAC | B | `T032` | `1,374.4` | `1374.4` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Senior secured term loan | Carrying Amount > December 31, > 2025 | - | `OK` | [ ] |
| 126 | B-FAC | B | `T032` | `1,379.6` | `1379.6` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Senior secured term loan | Fair Value > December 31, > 2025 | - | `OK` | [ ] |
| 127 | B-FAC | B | `T037` | `99.3` | `99.3` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Less: current maturities | December 31, > 2025 | - | `OK` | [ ] |
| 128 | B-MAT | B | `T016` | `6,209.8` | `6209.8` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 7 - Liquidity and Capital Resources > Total contractual obligations | Payments Due by Period > Total | - | `OK` | [ ] |
| 129 | B-MAT | B | `T038` | `99.3` | `99.3` | `6` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | col_3 | - | `WEAK_HEADER` | [ ] |
| 130 | B-MAT | B | `T038` | `3,735.4` | `3735.4` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Total | col_3 | - | `WEAK_HEADER` | [ ] |
## SIRI — Sirius XM Holdings Inc. (`0000908937-26-000006`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 131 | A-BS | A | `IX_BS` | `15,674` | `15674` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES AND STOCKHOLDERS’ EQUITY > Current liabilities: > Total liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 132 | A-BS | A | `IX_BS` | `27,521` | `27521` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > ASSETS > Total assets | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 133 | A-CF | A | `IX_CF` | `578` | `578` | `6` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities: > Adjustments to reconcile net income (loss) to net cash provided by operating activities: > Depreciation and amortization | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 134 | A-CF | A | `IX_CF` | `24` | `24` | `6` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities: > Adjustments to reconcile net income (loss) to net cash provided by operating activities: > Non-cash interest expense, net of amortization of premium | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 135 | B-FAC | B | `T064` | `989` | `989` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Sirius XM 3.125 % Senior Notes due 2026 | December 31, 2025 | - | `OK` | [ ] |
| 136 | B-FAC | B | `T063` | `1,497` | `1497` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Sirius XM Radio LLC notes and loans > Sirius XM | Carrying value (a) at > December 31, 2025 > Sirius XM Holdings notes and loans: | (c) | `OK` | [ ] |
| 137 | B-FAC | B | `T064` | `1,948` | `1948` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Sirius XM 4.00 % Senior Notes due 2028 | December 31, 2025 | - | `OK` | [ ] |
| 138 | B-FAC* | B | `T063` | `11` | `11` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Sirius XM Radio LLC notes and loans > Less: total deferred financing costs, net | Carrying value (a) at > December 31, 2025 > Sirius XM Holdings notes and loans: | - | `OK` | [ ] |
| 139 | B-FAC* | B | `T063` | `996` | `996` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Sirius XM Radio LLC notes and loans > Sirius XM | Carrying value (a) at > December 31, 2024 > Sirius XM Holdings notes and loans: | (c) | `OK` | [ ] |
| 140 | B-FAC* | B | `T063` | `400` | `400` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Sirius XM Radio LLC notes and loans > Sirius XM | Carrying value (a) at > December 31, 2025 > Sirius XM Holdings notes and loans: | (c) | `OK` | [ ] |
## CLF — Cleveland-Cliffs Inc. (`0000764065-26-000025`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 141 | A-BS | A | `IX_BS` | `7,065` | `7065` | `6` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND EQUITY > Non-current liabilities: > Long-term debt | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 142 | A-BS | A | `IX_BS` | `14,080` | `14080` | `6` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND EQUITY > Non-current liabilities: > TOTAL LIABILITIES | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 143 | A-CF | A | `IX_CF` | `714` | `-714` | `6` | `USD` | `DURATION/2024-12-31` | Statement [Table] > Statement [Line Items] > OPERATING ACTIVITIES > Net income (loss) | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 144 | A-CF | A | `IX_CF` | `110` | `110` | `6` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > OPERATING ACTIVITIES > Adjustments to reconcile net income (loss) to net cash provided (used) by operating activities: > Deferred income taxes | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 145 | B-FAC | B | `T083` | `850` | `850` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Senior Unsecured Notes > 7.500 % 2031 Senior Notes | (In Millions) > December 31, 2025 | - | `OK` | [ ] |
| 146 | B-FAC | B | `T083` | `1,425` | `1425` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Senior Unsecured Notes > 7.000 % 2032 Senior Notes | (In Millions) > December 31, 2025 | - | `OK` | [ ] |
| 147 | B-FAC | B | `T123` | `6,801` | `6801` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Senior notes | December 31, 2025 > Carrying Value | - | `OK` | [ ] |
| 148 | B-MAT | B | `T086` | `452` | `452` | `6` | `USD` | `MATURITY_BUCKET/2028` | Item 8 - Debt Footnote > $ | 2028 | - | `OK` | [ ] |
| 149 | B-MAT | B | `T086` | `1,268` | `1268` | `6` | `USD` | `MATURITY_BUCKET/2029` | Item 8 - Debt Footnote > $ | 2029 | - | `OK` | [ ] |
| 150 | B-MAT | B | `T086` | `750` | `750` | `6` | `USD` | `MATURITY_BUCKET/2030` | Item 8 - Debt Footnote > $ | 2030 | - | `OK` | [ ] |
## CHTR — Charter Communications, Inc. (`0001091667-26-000017`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 151 | A-BS | A | `IX_BS` | `1,799` | `1799` | `6` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND SHAREHOLDERS’ EQUITY > CURRENT LIABILITIES: > Current portion of long-term debt | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 152 | A-BS | A | `IX_BS` | `477` | `477` | `6` | `USD` | `INSTANT/2025-12-31` | ASSETS > CURRENT ASSETS: > Cash and cash equivalents | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 153 | A-CF | A | `IX_CF` | `427` | `427` | `6` | `USD` | `DURATION/2023-12-31` | CASH FLOWS FROM FINANCING ACTIVITIES: > Purchase of noncontrolling interest | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 154 | A-CF | A | `IX_CF` | `14,430` | `14430` | `6` | `USD` | `DURATION/2024-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES: > Changes in operating assets and liabilities, net of effects from acquisitions and dispositions: > Net cash flows from operating activities | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 155 | B-FAC | B | `T023` | `2,491` | `2491` | `6` | `USD` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > 5.000% senior notes due 2028 | December 31, 2025 > Accreted Value (a) | - | `OK` | [ ] |
| 156 | B-FAC | B | `T023` | `2,750` | `2750` | `6` | `USD` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > 4.500% senior notes due 2030 | December 31, 2025 > Principal Amount | - | `OK` | [ ] |
| 157 | B-FAC | B | `T024` | `995` | `995` | `0` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Charter Communications Operating, LLC > 2.300% senior notes due 2032 | col_4 | - | `SCALE_0_LARGE_USD,UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 158 | B-MAT | B | `T059` | `13,868` | `13868` | `6` | `USD` | `MATURITY_BUCKET/2030` | Item 8 - Debt Footnote > 2030 | Principal | - | `OK` | [ ] |
| 159 | B-MAT | B | `T059` | `94,617` | `94617` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Total / subtotal (unlabeled row 8) | Principal | - | `OK` | [ ] |
| 160 | B-MAT | B | `T059` | `1,055` | `1055` | `6` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | Principal | - | `OK` | [ ] |
## CCOI — Cogent Communications Holdings, Inc. (`0001104659-26-017968`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 161 | A-BS | A | `IX_BS` | `198,486` | `198486` | `3` | `USD` | `INSTANT/2024-12-31` | CONSOLIDATED BALANCE SHEETS > Statement [Table] > Statement > Assets > Current assets: > Cash and cash equivalents | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 162 | A-BS | A | `IX_BS` | `302,004` | `302004` | `3` | `USD` | `INSTANT/2024-12-31` | CONSOLIDATED BALANCE SHEETS > Statement [Table] > Statement > Liabilities and stockholders' equity > Current liabilities: > Operating lease liabilities, net of current maturities | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 163 | A-CF | A | `IX_CF` | `6,921` | `-6921` | `3` | `USD` | `DURATION/2025-12-31` | CONSOLIDATED STATEMENTS OF CASH FLOWS > Statement [Table] > Statement > Cash flows from operating activities: > Changes in operating assets and liabilities: > Deposits and other assets | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 164 | A-CF | A | `IX_CF` | `4,452` | `-4452` | `3` | `USD` | `DURATION/2024-12-31` | CONSOLIDATED STATEMENTS OF CASH FLOWS > Statement [Table] > Statement > Cash flows from operating activities: > Changes in operating assets and liabilities: > Due from T-Mobile - Transition Services Agreement | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 165 | B-MAT | B | `T142` | `428,977` | `428977` | `3` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Deferred income tax liabilities | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 166 | B-MAT | B | `T142` | `24,109` | `24109` | `3` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Due from T-Mobile - Purchase Agreement | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 167 | B-MAT | B | `T142` | `371,537` | `371537` | `3` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Senior secured IPv4 Notes | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 168 | B-MAT* | B | `T142` | `17,457` | `17457` | `3` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Intangible assets, net | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 169 | B-MAT* | B | `T142` | `83,606` | `83606` | `3` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 7 - Liquidity and Capital Resources > Total current liabilities | col_3 | - | `WEAK_HEADER` | [ ] |
| 170 | B-MAT* | B | `T220` | `206,000` | `206000` | `3` | `USD` | `MATURITY_BUCKET/2029` | Item 8 - Debt Footnote > 2029 | col_3 | - | `WEAK_HEADER` | [ ] |
## FUN — Six Flags Entertainment Corporation (`0001999001-26-000048`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 171 | A-BS | A | `IX_BS` | `230,443` | `230443` | `3` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND EQUITY > Current Liabilities: > Lease liabilities | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 172 | A-BS | A | `IX_BS` | `9,130,516` | `9130516` | `3` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND EQUITY > Total Liabilities and Equity | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 173 | A-CF | A | `IX_CF` | `30,714` | `-30714` | `3` | `USD` | `DURATION/2024-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES > Adjustments to reconcile net (loss) income to net cash from operating activities: > Change in operating assets and liabilities: > Increase (decrease) in accounts payable | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 174 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `3` | `USD` | `DURATION/2023-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES > Adjustments to reconcile net (loss) income to net cash from operating activities: > Interest accretion on NCI call option liability | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 175 | B-FAC | B | `T034` | `200,000` | `200000` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Former Six Flags notes > 2025 senior secured notes at 7.000 % | December 31, 2024 | - | `OK` | [ ] |
| 176 | B-FAC | B | `T034` | `4,750,000` | `4750000` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Total / subtotal (unlabeled row 15) | December 31, 2024 | - | `OK` | [ ] |
| 177 | B-FAC | B | `T034` | `49,562` | `-49562` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Former Six Flags notes > Less debt issuance costs and original issue discount | December 31, 2024 | - | `OK` | [ ] |
| 178 | B-FAC* | B | `T034` | `500,000` | `500000` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Former Cedar Fair notes > 2027 senior unsecured notes at 5.375 % | December 31, 2025 | - | `OK` | [ ] |
| 179 | B-FAC* | B | `T034` | `995,000` | `995000` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Term loan averaging 6.3 % in 2025 and 7.1 % in 2024 | December 31, 2024 | - | `OK` | [ ] |
| 180 | B-FAC* | B | `T034` | `4,960,000` | `4960000` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Total / subtotal (unlabeled row 13) | December 31, 2024 | - | `OK` | [ ] |
## M — Macy's, Inc. (`0001628280-26-021721`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 181 | A-BS | A | `IX_BS` | `1,246` | `1246` | `6` | `USD` | `INSTANT/2026-01-31` | ASSETS > Current Assets: > Cash and cash equivalents | Consolidated Balance Sheet > 2026-01-31 | - | `OK` | [ ] |
| 182 | A-BS | A | `IX_BS` | `16,238` | `16238` | `6` | `USD` | `INSTANT/2026-01-31` | LIABILITIES AND SHAREHOLDERS’ EQUITY > Total Liabilities and Shareholders’ Equity | Consolidated Balance Sheet > 2026-01-31 | - | `OK` | [ ] |
| 183 | A-CF | A | `IX_CF` | `74` | `-74` | `6` | `USD` | `DURATION/2026-01-31` | Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Changes in assets and liabilities: > Decrease in merchandise accounts payable | Consolidated Statement of Cash Flows > 2025-02-02 to 2026-01-31 | - | `OK` | [ ] |
| 184 | A-CF | A | `IX_CF` | `49` | `-49` | `6` | `USD` | `DURATION/2025-02-01` | Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Changes in assets and liabilities: > Decrease in accounts payable and accrued liabilities | Consolidated Statement of Cash Flows > 2024-02-04 to 2025-02-01 | - | `OK` | [ ] |
| 185 | B-FAC | B | `T065` | `1` | `1` | `6` | `USD` | `DURATION/2023` | Item 8 - Debt Footnote > Interest on finance leases | 2023 | - | `OK` | [ ] |
| 186 | B-FAC | B | `T064` | `2,773` | `2773` | `6` | `USD` | `INSTANT/2025-02-01` | Item 8 - Debt Footnote > Total / subtotal (unlabeled row 29) | February 1, 2025 > (millions) | - | `OK` | [ ] |
| 187 | B-FAC | B | `T065` | `28` | `28` | `6` | `USD` | `DURATION/2023` | Item 8 - Debt Footnote > Less interest capitalized on construction | 2023 | - | `OK` | [ ] |
| 188 | B-MAT | B | `T067` | `27` | `27` | `6` | `USD` | `INSTANT/2025` | Item 8 - Debt Footnote > 6.79 % Senior debentures due 2027 | 2025 | - | `OK` | [ ] |
| 189 | B-MAT | B | `T067` | `961` | `961` | `6` | `USD` | `INSTANT/2023` | Item 8 - Debt Footnote > Revolving credit facility | 2023 | - | `OK` | [ ] |
| 190 | B-MAT | B | `T067` | `301` | `301` | `6` | `USD` | `INSTANT/2024` | Item 8 - Debt Footnote > Revolving credit facility | 2024 > (millions) | - | `OK` | [ ] |
## AAP — Advance Auto Parts Inc (`0001193125-26-051305`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 191 | A-BS | A | `IX_BS` | `3,412` | `3412` | `6` | `USD` | `INSTANT/2026-01-03` | Liabilities and Stockholders’ Equity > Current liabilities: > Long-term debt | Consolidated Balance Sheet > 2026-01-03 | - | `OK` | [ ] |
| 192 | A-BS | A | `IX_BS` | `10,798` | `10798` | `6` | `USD` | `INSTANT/2024-12-28` | Liabilities and Stockholders’ Equity > Total liabilities and stockholders’ equity | Consolidated Balance Sheet > 2024-12-28 | - | `OK` | [ ] |
| 193 | A-CF | A | `IX_CF` | `43` | `-43` | `6` | `USD` | `DURATION/2026-01-03` | Cash flows from operating activities: > Adjustments to reconcile net income from continuing operations to net cash (used in) provided by operating activities: > Provision for deferred income taxes | Consolidated Statement of Cash Flows > 2024-12-29 to 2026-01-03 | - | `OK` | [ ] |
| 194 | A-CF | A | `IX_CF` | `4,805` | `4805` | `6` | `USD` | `DURATION/2023-12-30` | Cash flows from financing activities: > Borrowings under credit facilities | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-30 | - | `OK` | [ ] |
| 195 | B-FAC | B | `T030` | `975` | `975` | `6` | `USD` | `INSTANT/2026-01-03` | Item 8 - Debt Footnote > 7.00 % Senior Unsecured Notes due August 1, 2030 ("2030 Notes") | January 3, 2026 | - | `OK` | [ ] |
| 196 | B-FAC | B | `T030` | `975` | `975` | `6` | `USD` | `INSTANT/2026-01-03` | Item 8 - Debt Footnote > 7.375 % Senior Unsecured Notes due August 1, 2033 ("2033 Notes") | January 3, 2026 | - | `OK` | [ ] |
| 197 | B-FAC | B | `T030` | `300` | `300` | `6` | `USD` | `INSTANT/2024-12-28` | Item 8 - Debt Footnote > 5.95 % Senior Unsecured Notes due March 9, 2028 ("2028 Notes") | December 28, 2024 | - | `OK` | [ ] |
| 198 | B-MAT | B | `T032` | `1,325` | `1325` | `6` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 8 - Debt Footnote > Thereafter | Amount | - | `OK` | [ ] |
| 199 | B-MAT | B | `T032` | `300` | `300` | `6` | `USD` | `MATURITY_BUCKET/2028` | Item 8 - Debt Footnote > 2028 | Amount | - | `OK` | [ ] |
| 200 | B-MAT | B | `T032` | `350` | `350` | `6` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > 2027 | Amount | - | `OK` | [ ] |
## SSP — E.W. Scripps Co (`0000832428-26-000010`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 201 | A-BS | A | `IX_BS` | `85,885` | `85885` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > Liabilities and Equity > Current liabilities: > Operating lease liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 202 | A-BS | A | `IX_BS` | `23,852` | `23852` | `3` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > Assets: > Current assets: > Cash and cash equivalents | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 203 | A-CF | A | `IX_CF` | `263` | `263` | `3` | `USD` | `DURATION/2025-12-31` | Cash Flows from Operating Activities: > Adjustments to reconcile net income (loss) to net cash flows from operating activities: > Losses (gains) on sale of investments | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 204 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `3` | `USD` | `DURATION/2024-12-31` | Cash Flows from Financing Activities: > Proceeds from issuance of long-term debt | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 205 | B-FAC | B | `T072` | `29,135` | `-29135` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Less: Debt issuance costs and issuance discounts | As of December 31, > 2024 | - | `OK` | [ ] |
| 206 | B-FAC | B | `T072` | `721,213` | `721213` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Term loan, due in May 2026 | As of December 31, > 2024 | - | `OK` | [ ] |
| 207 | B-FAC | B | `T072` | `8,854` | `-8854` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Less: Current portion | As of December 31, > 2025 | - | `OK` | [ ] |
| 208 | B-MAT | B | `T045` | `121,112` | `121112` | `0` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Employee compensation and benefits > Employment and talent contracts | col_11 | (d) | `SCALE_0_LARGE_USD,UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 209 | B-MAT | B | `T045` | `2,645,256` | `2645256` | `0` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Long-term debt > Principal amounts | col_11 | - | `SCALE_0_LARGE_USD,UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 210 | B-MAT | B | `T045` | `41,710` | `41710` | `0` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Employee compensation and benefits > Leases | col_5 | (f) | `SCALE_0_LARGE_USD,UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
## LUMN — Lumen Technologies, Inc. (`0000018926-26-000014`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 211 | A-BS | A | `IX_BS` | `88` | `88` | `6` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND STOCKHOLDERS' (DEFICIT) EQUITY > CURRENT LIABILITIES > Current maturities of long-term debt | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 212 | A-BS | A | `IX_BS` | `412` | `412` | `6` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND STOCKHOLDERS' (DEFICIT) EQUITY > CURRENT LIABILITIES > Current maturities of long-term debt | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 213 | A-CF | A | `IX_CF` | `97` | `-97` | `6` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > OPERATING ACTIVITIES > Adjustments to reconcile net loss to net cash provided by operating activities: > Unrealized loss on investments | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 214 | A-CF | A | `IX_CF` | `10,693` | `10693` | `6` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > OPERATING ACTIVITIES > Adjustments to reconcile net loss to net cash provided by operating activities: > Goodwill impairment | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 215 | B-FAC | B | `T054` | `41` | `41` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Lumen Technologies, Inc. > 4.000 % unsecured Senior Notes due 2027 | Aggregate Principal Amount (in millions) | - | `UNKNOWN_PERIOD` | [ ] |
| 216 | B-FAC | B | `T051` | `660` | `660` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Level 3 Financing, Inc. > Second Lien notes | December 31, > 2025 > (Dollars in millions) | - | `OK` | [ ] |
| 217 | B-FAC | B | `T051` | `220` | `220` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Qwest Capital Funding, Inc. > Finance lease and other obligations | December 31, > 2025 > (Dollars in millions) | - | `OK` | [ ] |
| 218 | B-MAT | B | `T059` | `5` | `5` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Lumen Technologies, Inc. > 7.600 % Senior Notes due 2039 | Principal Amount Repurchased (in millions) | - | `UNKNOWN_PERIOD` | [ ] |
| 219 | B-MAT | B | `T055` | `48` | `48` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Level 3 Financing, Inc. > 4.625 % Senior Notes due 2027 | Aggregate Principal Amount (in millions) | - | `UNKNOWN_PERIOD` | [ ] |
| 220 | B-MAT | B | `T055` | `5` | `5` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Lumen Technologies, Inc. > 5.125 % Senior Notes due 2026 | Aggregate Principal Amount (in millions) | - | `UNKNOWN_PERIOD` | [ ] |
## VTRS — Viatris Inc (`0001792044-26-000013`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 221 | A-BS | A | `IX_BS` | `734.8` | `734.8` | `6` | `USD` | `INSTANT/2024-12-31` | Assets > Current assets: > Cash and cash equivalents | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 222 | A-BS | A | `IX_BS` | `41,500.9` | `41500.9` | `6` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND EQUITY > Total liabilities and equity | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 223 | A-CF | A | `IX_CF` | `50.8` | `-50.8` | `6` | `USD` | `DURATION/2025-12-31` | Cash flows from operating activities: > Adjustments to reconcile net earnings to net cash provided by operating activities: > Acquired IPR&D | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 224 | A-CF | A | `IX_CF` | `100.4` | `-100.4` | `6` | `USD` | `DURATION/2023-12-31` | Cash flows from operating activities: > Adjustments to reconcile net earnings to net cash provided by operating activities: > Acquired IPR&D | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 225 | B-FAC | B | `T069` | `749.3` | `749.3` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Non-current portion of long-term debt > 2028 Senior Notes | December 31, 2024 | * | `OK` | [ ] |
| 226 | B-FAC | B | `T069` | `2,191.6` | `2191.6` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Non-current portion of long-term debt > 2050 Senior Notes | December 31, 2024 | * | `OK` | [ ] |
| 227 | B-FAC | B | `T069` | `1,011.5` | `1011.5` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Non-current portion of long-term debt > 2027 Euro Senior Notes | December 31, 2025 | * | `OK` | [ ] |
| 228 | B-MAT | B | `T070` | `7,218` | `7218` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Thereafter | Total | - | `OK` | [ ] |
| 229 | B-MAT | B | `T070` | `1,631` | `1631` | `6` | `USD` | `MATURITY_BUCKET/2028` | Item 8 - Debt Footnote > 2028 | Total | - | `OK` | [ ] |
| 230 | B-MAT | B | `T070` | `13,977` | `13977` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Total | Total | - | `UNKNOWN_PERIOD` | [ ] |
## BXP — BXP, Inc. (`0001037540-26-000006`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 231 | A-BS | A | `IX_BS` | `392,686` | `392686` | `3` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES AND EQUITY > Liabilities: > Lease liabilities - operating leases (amounts related to VIEs of $0 and $157,691 at December 31, 2025 and December 31, 2024, respectively) | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 232 | A-BS | A | `IX_BS` | `15,672` | `15672` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > ASSETS > Sales-type lease receivable, net | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 233 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `3` | `USD` | `DURATION/2024-12-31` | Entities [Table] > Statement [Line Items] > Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Loss on sales-type lease | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 234 | A-CF | A | `IX_CF` | `30,631` | `30631` | `3` | `USD` | `DURATION/2024-12-31` | Entities [Table] > Statement [Line Items] > Non-cash investing and financing activities: > Right-of-Use Asset Obtained in Exchange for Operating Lease Liability | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 235 | B-FAC | B | `T105` | `850,000` | `850000` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > 12 Year Unsecured Senior Notes | Principal Amount | - | `UNKNOWN_PERIOD` | [ ] |
| 236 | B-FAC | B | `T048` | `850,000` | `850000` | `0` | `USD` | `INSTANT/2025` | Item 7 - Liquidity and Capital Resources > Unsecured Senior Notes | Amount > 12/31/2025 | - | `SCALE_0_LARGE_USD` | [ ] |
| 237 | B-FAC | B | `T046` | `57.99` | `57.99` | `0` | `PERCENT` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > Subtract > BXP's Share of Debt/BXP's Share of Market Capitalization | December 31, 2025 > Equivalent Value (1) | - | `OK` | [ ] |
| 238 | B-MAT | B | `T104` | `184,311` | `184311` | `3` | `USD` | `MATURITY_BUCKET/2029` | Item 8 - Debt Footnote > 2029 | Principal Payments | - | `OK` | [ ] |
| 239 | B-MAT | B | `T104` | `4,298,063` | `4298063` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Total aggregate principal payments | Principal Payments | - | `UNKNOWN_PERIOD` | [ ] |
| 240 | B-MAT | B | `T051` | `4,357` | `4357` | `3` | `USD` | `MATURITY_BUCKET/2026` | Item 7 - Liquidity and Capital Resources > 2026 | Principal Payments > (in thousands) | - | `OK` | [ ] |
## PBF — PBF Energy Inc. (`0001534504-26-000010`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 241 | A-BS | A | `IX_BS` | `184.4` | `184.4` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES AND EQUITY > Liabilities > Current liabilities: > Current operating lease liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 242 | A-BS | A | `IX_BS` | `12,703.2` | `12703.2` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > Total liabilities and equity | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 243 | A-CF | A | `IX_CF` | `23.0` | `-23.0` | `6` | `USD` | `DURATION/2025-12-31` | Statement [Table] > Statement [Line Items] > Adjustments to reconcile net income (loss) to net cash (used in) provided by operating activities: > Changes in operating assets and liabilities: > Deferred revenue | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 244 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `6` | `USD` | `DURATION/2024-12-31` | Statement [Table] > Statement [Line Items] > Adjustments to reconcile net income (loss) to net cash (used in) provided by operating activities: > Insurance proceeds | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 245 | B-FAC | B | `T102` | `481.3` | `481.3` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > 2030 7.875% Senior Notes | December 31, 2025 > Fair value | (a) | `OK` | [ ] |
| 246 | B-FAC | B | `T053` | `1,501.6` | `1501.6` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Total / subtotal (unlabeled row 6) | December 31, 2024 | - | `OK` | [ ] |
| 247 | B-FAC | B | `T031` | `100.0` | `100.0` | `6` | `USD` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > Revolving Credit Facility | December 31, 2025 | - | `OK` | [ ] |
| 248 | B-MAT | B | `T054` | `1,300.0` | `1300.0` | `6` | `USD` | `MATURITY_BUCKET/2030` | Item 8 - Debt Footnote > 2030 | (in millions) | - | `OK` | [ ] |
| 249 | B-MAT | B | `T033` | `539.0` | `539.0` | `6` | `USD` | `MATURITY_BUCKET/LONG_TERM` | Item 7 - Liquidity and Capital Resources > Interest payments on credit facilities and debt | Payments Due by Period > Long-Term | - | `OK` | [ ] |
| 250 | B-MAT | B | `T033` | `42.8` | `42.8` | `6` | `USD` | `MATURITY_BUCKET/SHORT_TERM` | Item 7 - Liquidity and Capital Resources > Pension and post-retirement obligations | Payments Due by Period > Short-Term | (e) | `OK` | [ ] |
## AES — AES Corp (`0000874761-26-000063`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 251 | A-BS | A | `IX_BS` | `21,681` | `21681` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES, REDEEMABLE STOCK OF SUBSIDIARIES, AND EQUITY > NONCURRENT LIABILITIES > Non-recourse debt | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 252 | A-BS | A | `IX_BS` | `20,626` | `20626` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES, REDEEMABLE STOCK OF SUBSIDIARIES, AND EQUITY > NONCURRENT LIABILITIES > Non-recourse debt | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 253 | A-CF | A | `IX_CF` | `3,865` | `3865` | `6` | `USD` | `DURATION/2025-12-31` | Condensed Cash Flow Statement [Table] > Condensed Cash Flow Statements, Captions [Line Items] > FINANCING ACTIVITIES: > Borrowings under the revolving credit facilities | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 254 | A-CF | A | `IX_CF` | `108` | `108` | `6` | `USD` | `DURATION/2025-12-31` | Condensed Cash Flow Statement [Table] > Condensed Cash Flow Statements, Captions [Line Items] > INVESTING ACTIVITIES: > Acquisitions of business interests, net of cash and restricted cash acquired | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 255 | B-FAC | B | `T244` | `1,737` | `1737` | `6` | `USD` | `DURATION/2024` | Item 8 - Debt Footnote > Invoices confirmed during the year | 2024 | - | `OK` | [ ] |
| 256 | B-FAC | B | `T232` | `5,132` | `5132` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Variable Rate > Bank loans | December 31, > 2024 | - | `OK` | [ ] |
| 257 | B-FAC | B | `T244` | `1,794` | `-1794` | `6` | `USD` | `DURATION/2024` | Item 8 - Debt Footnote > Confirmed invoices paid during the year | 2024 | - | `OK` | [ ] |
| 258 | B-MAT | B | `T241` | `300` | `300` | `6` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > 2027 | Annual Maturities | - | `OK` | [ ] |
| 259 | B-MAT | B | `T241` | `3,250` | `3250` | `6` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 8 - Debt Footnote > Thereafter | Annual Maturities | - | `OK` | [ ] |
| 260 | B-MAT | B | `T241` | `879` | `879` | `6` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | Annual Maturities | - | `OK` | [ ] |
## GTN — Gray Media, Inc (`0001437749-26-005803`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 261 | A-BS | A | `IX_BS` | `20` | `20` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > Current liabilities: > Current portion of long-term debt | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 262 | A-BS | A | `IX_BS` | `2` | `2` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > Current liabilities: > Current portion of long-term debt | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 263 | A-CF | A | `IX_CF` | `20` | `20` | `6` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > Adjustments to reconcile net (loss) income to net cash provided by operating activities: > Stock-based compensation | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 264 | A-CF | A | `IX_CF` | `7` | `-7` | `6` | `USD` | `DURATION/2025-12-31` | Statement [Table] > Statement [Line Items] > Changes in operating assets and liabilities, net of acquisitions: > Employee compensation, benefits and pension costs | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 265 | B-FAC | B | `T074` | `56` | `-56` | `6` | `USD` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > Adjustments to reconcile from net income to Leverage Ratio Denominator as defined in our Senior Credit Agreement > Payments for program broadcast rights | Eight Quarters Ended > December 31, 2025 > (in millions) | - | `OK` | [ ] |
| 266 | B-FAC | B | `T072` | `5,621` | `5621` | `0` | `USD` | `INSTANT/2024-12-31` | Item 7 - Liquidity and Capital Resources > Long-term debt, including current portion, less deferred financing costs | December 31, > 2024 | - | `SCALE_0_LARGE_USD` | [ ] |
| 267 | B-FAC | B | `T074` | `368` | `-368` | `6` | `USD` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > Adjustments to reconcile from net income to Leverage Ratio Denominator as defined in our Senior Credit Agreement > Less: Cash | Eight Quarters Ended > December 31, 2025 > (in millions) | - | `OK` | [ ] |
| 268 | B-MAT | B | `T126` | `790` | `790` | `6` | `USD` | `DURATION/2030` | Item 8 - Debt Footnote > Total | Minimum Principal Maturities > 2030 > Notes | - | `OK` | [ ] |
| 269 | B-MAT | B | `T126` | `775` | `775` | `6` | `USD` | `DURATION/2033` | Item 8 - Debt Footnote > Thereafter | Minimum Principal Maturities > 2033 > Notes > (1L) | - | `OK` | [ ] |
| 270 | B-MAT | B | `T126` | `1,150` | `1150` | `6` | `USD` | `DURATION/2032` | Item 8 - Debt Footnote > Thereafter | Minimum Principal Maturities > 2032 > Notes > (2L) | - | `OK` | [ ] |
## TDG — TransDigm Group Inc (`0001260221-26-000077`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 271 | A-BS | A | `IX_BS` | `2,808` | `2808` | `6` | `USD` | `INSTANT/2025-09-30` | ASSETS > CURRENT ASSETS: > Cash and cash equivalents | Consolidated Balance Sheet > 2025-09-30 | - | `OK` | [ ] |
| 272 | A-BS | A | `IX_BS` | `28,014` | `28014` | `6` | `USD` | `INSTANT/2026-09-30` | ASSETS > TOTAL ASSETS | Consolidated Balance Sheet > 2026-09-30 | - | `OK` | [ ] |
| 273 | A-CF | A | `IX_CF` | `38` | `38` | `6` | `USD` | `DURATION/2025-09-30` | Statement [Table] > Statement [Line Items] > OPERATING ACTIVITIES: > Adjustments to reconcile net income to net cash provided by operating activities: > Amortization of debt issuance costs, original issue discount and premium | Consolidated Statement of Cash Flows > 2024-10-01 to 2025-09-30 | - | `OK` | [ ] |
| 274 | A-CF | A | `IX_CF` | `5` | `-5` | `6` | `USD` | `DURATION/2026-09-30` | Statement [Table] > Statement [Line Items] > OPERATING ACTIVITIES: > Adjustments to reconcile net income to net cash provided by operating activities: > Changes in assets/liabilities, net of effects from acquisitions and sales of businesses: > Income taxes receivable | Consolidated Statement of Cash Flows > 2025-10-01 to 2026-09-30 | - | `OK` | [ ] |
| 275 | B-FAC | B | `T079` | `1` | `-1` | `6` | `USD` | `INSTANT/2026-09-30` | Item 8 - Debt Footnote > 6.750 % secured notes due 2028 ("2028 Secured Notes") | September 30, 2026 > Debt Issuance Costs | - | `OK` | [ ] |
| 276 | B-FAC | B | `T079` | `1,450` | `1450` | `6` | `USD` | `INSTANT/2026-09-30` | Item 8 - Debt Footnote > 6.875 % secured notes due 2030 ("2030 Secured Notes") | September 30, 2026 > Gross Amount | - | `OK` | [ ] |
| 277 | B-FAC | B | `T079` | `11` | `-11` | `6` | `USD` | `INSTANT/2026-09-30` | Item 8 - Debt Footnote > 6.000 % secured notes due 2033 ("2033 Secured Notes") | September 30, 2026 > Debt Issuance Costs | - | `OK` | [ ] |
| 278 | B-MAT | B | `T082` | `136` | `136` | `6` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > 2027 | col_3 | - | `WEAK_HEADER` | [ ] |
| 279 | B-MAT | B | `T031` | `2,266` | `2266` | `6` | `USD` | `MATURITY_BUCKET/NEXT_12M` | Item 7 - Liquidity and Capital Resources > Scheduled interest payments | Payment Due by Period > Less than > 1 Year | (3) | `OK` | [ ] |
| 280 | B-MAT | B | `T031` | `27` | `27` | `6` | `USD` | `MATURITY_BUCKET/NEXT_12M` | Item 7 - Liquidity and Capital Resources > Operating leases | Payment Due by Period > Less than > 1 Year | - | `OK` | [ ] |
## IHRT — iHeartMedia, Inc. (`0001628280-26-013221`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 281 | A-BS | A | `IX_BS` | `270,921` | `270921` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > CURRENT ASSETS > Cash and cash equivalents | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 282 | A-BS | A | `IX_BS` | `625,788` | `625788` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > OTHER ASSETS > Operating lease right-of-use assets | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 283 | A-CF | A | `IX_CF` | `4,555` | `4555` | `3` | `USD` | `DURATION/2024-12-31` | Cash flows from financing activities: > Dividends and other payments to noncontrolling interests | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 284 | A-CF | A | `IX_CF` | `361,175` | `361175` | `3` | `USD` | `DURATION/2025-12-31` | SUPPLEMENTAL DISCLOSURES: > Cash paid during the year for interest | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 285 | B-FAC | B | `T019` | `5,053,091` | `5053091` | `3` | `USD` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > Total Debt | December 31, > 2025 | - | `OK` | [ ] |
| 286 | B-FAC | B | `T040` | `7,220` | `-7220` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Long-term debt fees | December 31, 2025 | - | `OK` | [ ] |
| 287 | B-FAC | B | `T019` | `242,151` | `242151` | `3` | `USD` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > Debt Premium | December 31, > 2025 | (3) | `OK` | [ ] |
| 288 | B-MAT | B | `T041` | `2,777,540` | `2777540` | `3` | `USD` | `MATURITY_BUCKET/2029` | Item 8 - Debt Footnote > 2029 | col_3 | - | `WEAK_HEADER` | [ ] |
| 289 | B-MAT | B | `T041` | `180,771` | `180771` | `3` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 8 - Debt Footnote > Thereafter | col_3 | - | `WEAK_HEADER` | [ ] |
| 290 | B-MAT | B | `T041` | `73,429` | `73429` | `3` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | col_3 | - | `WEAK_HEADER` | [ ] |
## OI — O-I Glass, Inc. (`0001104659-26-014319`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 291 | A-BS | A | `IX_BS` | `9,669` | `9669` | `6` | `USD` | `INSTANT/2023-12-31` | CONSOLIDATED BALANCE SHEETS > Assets > Total assets | Consolidated Balance Sheet > 2023-12-31 | - | `OK` | [ ] |
| 292 | A-BS | A | `IX_BS` | `759` | `759` | `6` | `USD` | `INSTANT/2025-12-31` | CONSOLIDATED BALANCE SHEETS > Assets > Current assets: > Cash and cash equivalents | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 293 | A-CF | A | `IX_CF` | `600` | `600` | `6` | `USD` | `DURATION/2025-12-31` | CONSOLIDATED CASH FLOWS > Operating activities: > Cash provided by operating activities | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 294 | A-CF | A | `IX_CF` | `5` | `5` | `6` | `USD` | `DURATION/2024-12-31` | CONSOLIDATED CASH FLOWS > Operating activities: > Non-cash charges (credits): > Pension settlement and curtailment charges | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 295 | B-FAC | B | `T105` | `96.86` | `96.86` | `0` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > 4.750 %, due 2030 | col_6 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 296 | B-FAC | B | `T104` | `4,859` | `4859` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Total long-term debt | col_6 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 297 | B-FAC | B | `T104` | `610` | `610` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > 6.625 %, due 2027 | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 298 | B-FAC* | B | `T105` | `100.16` | `100.16` | `0` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > 6.625 %, due 2027 | col_6 | - | `SCALE_0_LARGE_USD,UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 299 | B-FAC* | B | `T105` | `705` | `705` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > 7.250 %, due 2031 | col_9 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 300 | B-FAC* | B | `T104` | `297` | `297` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > 7.375 %, due 2032 | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |

---

## Raw HTML Context Snippets (Banner + Enclosing Row)

- **#001 (KSS `IX_BS` `c:10-K_0000885639_000119312526115982:IX_BS:0021`):** PRE: p;font-weight:bold;font-size:10pt;font-family:Arial;font-kerning:none;min-width:fit-content;">ALANCE SHEETS | TOP: <td style="border-top:0.5pt solid #000000;padding-top:0in;border-right:0.5pt solid #000000;padding-left:0in;vertical-align:bottom;  
  Row: `Borrowings under revolving credit facility — 290`
- **#002 (KSS `IX_BS` `c:10-K_0000885639_000119312526115982:IX_BS:0026`):** PRE: p;font-weight:bold;font-size:10pt;font-family:Arial;font-kerning:none;min-width:fit-content;">ALANCE SHEETS | TOP: <td style="border-top:0.5pt solid #000000;padding-top:0in;border-right:0.5pt solid #000000;padding-left:0in;vertical-align:bottom;  
  Row: `Finance leases and financing obligations 85 81`
- **#003 (KSS `IX_CF` `c:10-K_0000885639_000119312526115982:IX_CF:0066`):** PRE: e-wrap;font-weight:bold;font-size:10pt;font-family:Arial;font-kerning:none;min-width:fit-content;">SH FLOWS | TOP: <td style="border-top:0.5pt solid #000000;padding-top:0.01in;border-right:0.5pt solid #000000;padding-left:0in;vertical-align:bott  
  Row: `Discount (premium paid) on redemption of debt 11 ( 5 ) —`
- **#004 (KSS `IX_CF` `c:10-K_0000885639_000119312526115982:IX_CF:0020`):** PRE: e-wrap;font-weight:bold;font-size:10pt;font-family:Arial;font-kerning:none;min-width:fit-content;">SH FLOWS | TOP: <td style="border-top:0.5pt solid #000000;padding-top:0.01in;border-right:0.5pt solid #000000;padding-left:0in;vertical-align:bott  
  Row: `Other non-cash items ( 18 ) 1 6`
- **#005 (KSS `T045` `c:10-K_0000885639_000119312526115982:T045:R10:C04`):** PRE: udes borrowings on the revolving credit facility, consists of the following secured and unsecured debt: | TOP: <td style="border-top:0.5pt solid #000000;padding-top:0.01in;border-right:0.5pt solid #000000;padding-l  
  Row: `Outstanding secured and unsecured senior debt 1,455 1,535`
- **#006 (KSS `T045` `c:10-K_0000885639_000119312526115982:T045:R06:C01`):** PRE: udes borrowings on the revolving credit facility, consists of the following secured and unsecured debt: | TOP: <td style="border-top:0.5pt solid #000000;padding-top:0.01in;border-right:0.5pt solid #000000;padding-l  
  Row: `2031 3.40 % 5.13 % 425 500`
- **#007 (KSS `T045` `c:10-K_0000885639_000119312526115982:T045:R05:C02`):** PRE: udes borrowings on the revolving credit facility, consists of the following secured and unsecured debt: | TOP: <td style="border-top:0.5pt solid #000000;padding-top:0.01in;border-right:0.5pt solid #000000;padding-l  
  Row: `2030 10.25 % 10.00 % 360 —`
- **#008 (KSS `T045` `c:10-K_0000885639_000119312526115982:T045:R09:C04`):** PRE: udes borrowings on the revolving credit facility, consists of the following secured and unsecured debt: | TOP: <td style="border-top:0.5pt solid #000000;padding-top:0.01in;border-right:0.5pt solid #000000;padding-l  
  Row: `2045 5.57 % 5.55 % 427 427`
- **#009 (KSS `T045` `c:10-K_0000885639_000119312526115982:T045:R13:C04`):** PRE: udes borrowings on the revolving credit facility, consists of the following secured and unsecured debt: | TOP: <td style="border-top:0.5pt solid #000000;padding-top:0.01in;border-right:0.5pt solid #000000;padding-l  
  Row: `Long-term secured and unsecured senior debt $ 1,436 $ 1,174`
- **#010 (KSS `T045` `c:10-K_0000885639_000119312526115982:T045:R04:C02`):** PRE: udes borrowings on the revolving credit facility, consists of the following secured and unsecured debt: | TOP: <td style="border-top:0.5pt solid #000000;padding-top:0.01in;border-right:0.5pt solid #000000;padding-l  
  Row: `2029 7.36 % 7.25 % 42 42`
- **#011 (JBLU `IX_BS` `c:10-K_0001158463_000115846326000007:IX_BS:0056`):** PRE: center"> (in millions, except per share data) | TOP:   
  Row: `Current operating lease liabilities 79 93`
- **#012 (JBLU `IX_BS` `c:10-K_0001158463_000115846326000007:IX_BS:0001`):** PRE: style="text-align:center"> (in millions, except per share data) | TOP:   
  Row: `Cash and cash equivalents $ 1,946 $ 1,921`
- **#013 (JBLU `IX_CF` `c:10-K_0001158463_000115846326000007:IX_CF:0042`):** PRE: amily:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (in millions) | TOP: <td co  
  Row: `Net cash (used in) provided by operating activities ( 94 ) 144 400`
- **#014 (JBLU `IX_CF` `c:10-K_0001158463_000115846326000007:IX_CF:0003`):** PRE: amily:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (in millions) | TOP: <td co  
  Row: `Net loss $ ( 602 ) $ ( 795 ) $ ( 310 )`
- **#015 (JBLU `T039` `c:10-K_0001158463_000115846326000007:T039:R07:C10`):** PRE: and the related weighted average contractual interest rate at December 31, 2025 and 2024 consisted of the following (in millions): | TOP: <td  
  Row: `2019-1 Series B, due through 2027 45 8.1 % 58 8.1 %`
- **#016 (JBLU `T039` `c:10-K_0001158463_000115846326000007:T039:R19:C10`):** PRE: and the related weighted average contractual interest rate at December 31, 2025 and 2024 consisted of the following (in millions): | TOP: <td  
  Row: `Unsecured American Rescue Plan Act of 2021 Payroll Support loan, due through 2031 132 2.0 % 132 2.0 %`
- **#017 (JBLU `T039` `c:10-K_0001158463_000115846326000007:T039:R10:C08`):** PRE: and the related weighted average contractual interest rate at December 31, 2025 and 2024 consisted of the following (in millions): | TOP: <td  
  Row: `Fixed rate equipment notes, due through 2028 127 4.0 % 219 4.3 %`
- **#018 (JBLU `T020` `c:10-K_0001158463_000115846326000007:T020:R10:C06`):** PRE: imes New Roman',serif;font-size:6.5pt;font-weight:400;line-height:120%;position:relative;top:-3.5pt;vertical-align:baseline">(1) : | TOP: <td colspan="3" style="padding:2px 1pt;text-a  
  Row: `2030 1 3 4`
- **#019 (JBLU `T019` `c:10-K_0001158463_000115846326000007:T019:R06:C13`):** PRE: terial cash requirements for known contractual and other obligations as of December 31, 2025 includes the following (in millions): | TOP: <td sty  
  Row: `Other obligations (3) 352 409 431 280 307 — 1,779`
- **#020 (JBLU `T019` `c:10-K_0001158463_000115846326000007:T019:R07:C23`):** PRE: terial cash requirements for known contractual and other obligations as of December 31, 2025 includes the following (in millions): | TOP: <td sty  
  Row: `Total $ 2,446 $ 1,789 $ 2,088 $ 3,040 $ 1,746 $ 9,323 $ 20,432`
- **#021 (HTZ `IX_BS` `c:10-K_0001657853_000165785326000008:IX_BS:0006`):** PRE: t-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (In millions, except par value and share data) | TOP: December 31, 2025 <td colspan="3  
  Row: `1,167 1,133`
- **#022 (HTZ `IX_BS` `c:10-K_0001657853_000165785326000008:IX_BS:0019`):** PRE: t-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (In millions, except par value and share data) | TOP: December 31, 2025 <td colspan="3  
  Row: `Operating lease right-of-use assets 2,257 2,088`
- **#023 (HTZ `IX_CF` `c:10-K_0001657853_000165785326000008:IX_CF:0046`):** PRE: CONSOLIDATED STATEMENTS OF CASH FLOWS (In millions) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `Prepaid expenses and other assets ( 12 ) 8 ( 39 )`
- **#024 (HTZ `IX_CF` `c:10-K_0001657853_000165785326000008:IX_CF:0068`):** PRE: CONSOLIDATED STATEMENTS OF CASH FLOWS (In millions) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `Net cash provided by (used in) operating activities 1,625 2,224 2,474`
- **#025 (HTZ `T026` `c:10-K_0001657853_000165785326000008:T026:R02:C03`):** PRE: ls. The net carrying amount of the Exchangeable Notes consists of the following: | TOP: (In millions) <td colspan="3" style="padding:2  
  Row: `Principal $ 250 $ 250`
- **#026 (HTZ `T062` `c:10-K_0001657853_000165785326000008:T062:R13:C18`):** PRE: any's debt, including its available credit facilities, consists of the following ($ in millions) as of December 31, 2025 and 2024: | TOP: <td s  
  Row: `Fair Value of the Exchange Features 2029 (7) N/A N/A N/A 78 61`
- **#027 (HTZ `T063` `c:10-K_0001657853_000165785326000008:T063:R15:C15`):** PRE: ign:center"> NOTES TO CONSOLIDATED FINANCIAL STATEMENTS (Continued) | TOP: <td s  
  Row: `HVF III Series 2025-6 (12) 5.31 % Fixed 5/2031 550 —`
- **#028 (HTZ `T068` `c:10-K_0001657853_000165785326000008:T068:R05:C13`):** PRE: true"> As of December 31, 2025, the nominal amounts of maturities of debt for each of the years ending December 31 are as follows: | TOP: <td  
  Row: `Total Non-Vehicle Debt 284 18 2,270 2,521 425 6`
- **#029 (HTZ `T068` `c:10-K_0001657853_000165785326000008:T068:R02:C13`):** PRE: true"> As of December 31, 2025, the nominal amounts of maturities of debt for each of the years ending December 31 are as follows: | TOP: <td  
  Row: `Other Non-Vehicle Debt $ 284 $ 18 $ 2,270 $ 2,250 $ — $ 6`
- **#030 (HTZ `T068` `c:10-K_0001657853_000165785326000008:T068:R05:C05`):** PRE: true"> As of December 31, 2025, the nominal amounts of maturities of debt for each of the years ending December 31 are as follows: | TOP: <td  
  Row: `Total Non-Vehicle Debt 284 18 2,270 2,521 425 6`
- **#031 (CNK `IX_BS` `c:10-K_0001385280_000119312526056015:IX_BS:0015`):** PRE: "> The following table represents the operating and finance right-of-use assets and lease liabilities as of the periods indicated. | TOP:   
  Row: `Operating Operating lease obligations, less current portion 784.0 791.0`
- **#032 (CNK `IX_BS` `c:10-K_0001385280_000119312526056015:IX_BS:0018`):** PRE: "> The following table represents the operating and finance right-of-use assets and lease liabilities as of the periods indicated. | TOP:   
  Row: `Finance Finance lease obligations, less current portion 109.9 93.7`
- **#033 (CNK `IX_CF` `c:10-K_0001385280_000119312526056015:IX_CF:0016`):** PRE: e="true"> Current and deferred income taxes for Holdings were as follows: | TOP:   
  Row: `Total deferred taxes 10.6 ( 110.8 ) ( 19.2 )`
- **#034 (CNK `IX_CF` `c:10-K_0001385280_000119312526056015:IX_CF:0007`):** PRE: rue"> Below is a summary of impairment charges for the periods indicated: | TOP: <tr style="height:8pt;background-color:#ffffff;word-break:break-word;white-space:pre-wrap;text-ali  
  Row: `Total impairment $ 16.6 $ 1.5 $ 6.5`
- **#035 (CNK `T017` `c:10-K_0001385280_000119312526056015:T017:R03:C01`):** PRE: ntent;">Long-term debt consisted of the following as of December 31, 2024 and 2025 (in millions): | TOP: <tr style="height:9pt;background-co  
  Row: `Cinemark Holdings, Inc. 4.50% convertible senior notes due August 2025 $ 460.0 $ —`
- **#036 (CNK `T081` `c:10-K_0001385280_000119312526056015:T081:R05:C05`):** PRE: ontent;">Below is a summary of the Company’s interest rate swap agreements designated as cash flow hedges as of December 31, 2025: | TOP: <td style="width:20.46%;box-sizing:content-  
  Row: `$ 137.5 3.23 % 1-Month Term SOFR December 31, 2027 $ 0.2`
- **#037 (CNK `T076` `c:10-K_0001385280_000119312526056015:T076:R07:C04`):** PRE: ily:Times New Roman;font-kerning:none;min-width:fit-content;">Long-term debt consisted of the following for the periods presented: | TOP: <tr style="height:8pt  
  Row: `Total long-term debt carrying value (1) $ 2,363.7 $ 1,897.3`
- **#038 (CNK `T019` `c:10-K_0001385280_000119312526056015:T019:R11:C01`):** PRE: eases, scheduled interest payments under finance leases and other obligations for each period indicated are summarized as follows: | TOP: <td style="width:1%;box-siz  
  Row: `Total obligations $ 4,066.0 $ 489.5 $ 1,524.8 $ 1,246.9 $ 804.8`
- **#039 (CNK `T016` `c:10-K_0001385280_000119312526056015:T016:R04:C06`):** PRE: ll as other relevant factors. The following table summarizes the quarterly dividends paid during the year ended December 31, 2025. | TOP: <td style="width:1.82%;box-sizing:c  
  Row: `5/15/2025 5/29/2025 6/12/2025 $ 0.08 $ 9.4`
- **#040 (CNK `T080` `c:10-K_0001385280_000119312526056015:T080:R04:C01`):** PRE: -width:fit-content;">Holdings' long-term debt, excluding unamortized debt issuance costs, at December 31, 2025 matures as follows: | TOP: <td style="padding-top:0.01in;white-space:pre-wrap;padding-left:0in;vertical-align:top;padding-bottom:0in;padding-right:0.01in  
  Row: `2029 6.4`
- **#041 (DVA `IX_BS` `c:10-K_0000927066_000092706626000012:IX_BS:0053`):** PRE: t-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (dollars and shares in thousands, except per share data) | TOP: <td colspan="3" style="padding:2px 1pt;text-align:center;v  
  Row: `Long-term operating lease liabilities 2,175,658 2,209,655`
- **#042 (DVA `IX_BS` `c:10-K_0000927066_000092706626000012:IX_BS:0055`):** PRE: t-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (dollars and shares in thousands, except per share data) | TOP: <td colspan="3" style="padding:2px 1pt;text-align:center;v  
  Row: `Long-term debt 10,163,988 9,175,903`
- **#043 (DVA `IX_CF` `c:10-K_0000927066_000092706626000012:IX_CF:0048`):** PRE: mes New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (dollars in thousands) | TOP: <span style="color:#000000;font-family:'Ti  
  Row: `Other current liabilities ( 29,963 ) 46,733 27,082`
- **#044 (DVA `IX_CF` `c:10-K_0000927066_000092706626000012:IX_CF:0008`):** PRE: mes New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (dollars in thousands) | TOP: <span style="color:#000000;font-family:'Ti  
  Row: `Impairment charges — — 26,083`
- **#045 (DVA `T078` `c:10-K_0000927066_000092706626000012:T078:R05:C28`):** PRE: g table summarizes the effects of the Company’s interest rate cap agreements for the years ended December 31, 2025, 2024 and 2023: | TOP: <td st  
  Row: `Related income tax 7,086 ( 2,412 ) ( 2,291 ) Related income tax ( 2,486 ) 14,515 25,840`
- **#046 (DVA `T078` `c:10-K_0000927066_000092706626000012:T078:R04:C28`):** PRE: g table summarizes the effects of the Company’s interest rate cap agreements for the years ended December 31, 2025, 2024 and 2023: | TOP: <td st  
  Row: `Interest rate cap agreements $ ( 28,407 ) $ 9,662 $ 9,186 Debt expense $ 9,966 $ ( 58,175 ) $ ( 103,567 )`
- **#047 (DVA `T028` `c:10-K_0000927066_000092706626000012:T028:R20:C13`):** PRE: ity and capital resources The following table summarizes our major sources and uses of cash, cash equivalents and restricted cash: | TOP: <td sty  
  Row: `Debt proceeds (payments), net $ 820 $ 1,095 $ (275) (25.1) %`
- **#048 (DVA `T076` `c:10-K_0000927066_000092706626000012:T076:R04:C26`):** PRE: 322" escape="true"> The following table summarizes the Company’s interest rate cap agreements outstanding as of December 31, 2025: | TOP: <td sty  
  Row: `2023 $ 2,000,000 3.75 % 6/30/2024 12/31/2025 $ 1,250,000`
- **#049 (DVA `T039` `c:10-K_0000927066_000092706626000012:T039:R08:C23`):** PRE: ed financial statements. The following is a summary of these cash contractual obligations and commitments as of December 31, 2025: | TOP: <td sty  
  Row: `Operating leases, including imputed interest (2) 528 1,002 703 768 3,001`
- **#050 (DVA `T076` `c:10-K_0000927066_000092706626000012:T076:R11:C36`):** PRE: 322" escape="true"> The following table summarizes the Company’s interest rate cap agreements outstanding as of December 31, 2025: | TOP: <td sty  
  Row: `2025 $ 1,000,000 4.50% (3) 12/31/2026 12/31/2028 $ 1,000,000 $ 750,000`
- **#051 (VNO `IX_BS` `c:10-K_0000899689_000089968926000009:IX_BS:0018`):** PRE: DO REALTY TRUST CONSOLIDATED BALANCE SHEETS | TOP: (Amounts in thousands, except unit, share and per share amounts) <td co  
  Row: `Net investment in lease 166,024 —`
- **#052 (VNO `IX_BS` `c:10-K_0000899689_000089968926000009:IX_BS:0022`):** PRE: DO REALTY TRUST CONSOLIDATED BALANCE SHEETS | TOP: (Amounts in thousands, except unit, share and per share amounts) <td co  
  Row: `Restricted cash 136,696 215,672`
- **#053 (VNO `IX_CF` `c:10-K_0000899689_000089968926000009:IX_CF:0024`):** PRE: CONSOLIDATED STATEMENTS OF CASH FLOWS | TOP: <span style="color:#000000;font-family:'  
  Row: `Net gains on disposition of wholly owned and partially owned assets ( 35,291 ) ( 16,048 ) ( 71,199 )`
- **#054 (VNO `IX_CF` `c:10-K_0000899689_000089968926000009:IX_CF:0127`):** PRE: lign:center;text-indent:18pt"> CONSOLIDATED STATEMENTS OF CASH FLOWS – CONTINUED | TOP: <span style="color:#000000;font-family:'  
  Row: `Distributions to noncontrolling interests ( 23,067 ) ( 18,156 ) ( 38,970 )`
- **#055 (VNO `T088` `c:10-K_0000899689_000089968926000009:T088:R04:C03`):** PRE: tsTextBlock" id="f-1719" escape="true"> The following is a summary of our debt: | TOP: <span style="color:#0  
  Row: `Fixed rate (2) 5.05 % $ 3,415,000 $ 4,591,400`
- **#056 (VNO `T088` `c:10-K_0000899689_000089968926000009:T088:R11:C14`):** PRE: tsTextBlock" id="f-1719" escape="true"> The following is a summary of our debt: | TOP: <span style="color:#0  
  Row: `Deferred financing costs, net and other ( 2,798 ) ( 4,086 )`
- **#057 (VNO `T088` `c:10-K_0000899689_000089968926000009:T088:R05:C14`):** PRE: tsTextBlock" id="f-1719" escape="true"> The following is a summary of our debt: | TOP: <span style="color:#0  
  Row: `Variable rate (3) 5.70 % (4) 1,529,037 1,115,776`
- **#058 (VNO `T089` `c:10-K_0000899689_000089968926000009:T089:R03:C05`):** PRE:  format="ixt:num-dot-decimal" scale="0" id="f-1759">244,543,000 mortgage loan on 888 Seventh Avenue which are in maturity default. | TOP: (Amounts  
  Row: `2026 (1) $ 525,000 $ 400,000`
- **#059 (VNO `T089` `c:10-K_0000899689_000089968926000009:T089:R04:C05`):** PRE:  format="ixt:num-dot-decimal" scale="0" id="f-1759">244,543,000 mortgage loan on 888 Seventh Avenue which are in maturity default. | TOP: (Amounts  
  Row: `2027 880,000 1,520,420 (2)`
- **#060 (VNO `T089` `c:10-K_0000899689_000089968926000009:T089:R04:C07`):** PRE:  format="ixt:num-dot-decimal" scale="0" id="f-1759">244,543,000 mortgage loan on 888 Seventh Avenue which are in maturity default. | TOP: (Amounts  
  Row: `2027 880,000 1,520,420 (2)`
- **#061 (SBGI `IX_BS` `c:10-K_0001971213_000197121326000012:IX_BS:0042`):** PRE: center"> (In millions, except share and per share data) | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;ve  
  Row: `Operating lease liabilities, less current portion 112 130`
- **#062 (SBGI `IX_BS` `c:10-K_0001971213_000197121326000012:IX_BS:0032`):** PRE: center"> (In millions, except share and per share data) | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;ve  
  Row: `Current portion of operating lease liabilities 24 22`
- **#063 (SBGI `IX_CF` `c:10-K_0001971213_000197121326000012:IX_CF:0047`):** PRE: pan> (In millions) | TOP: <span style="color:#000000;font-family:'T  
  Row: `Increase (decrease) in accounts payable and accrued and other current liabilities 43 ( 495 ) 512`
- **#064 (SBGI `IX_CF` `c:10-K_0001971213_000197121326000012:IX_CF:0058`):** PRE: pan> (In millions) | TOP: <span style="color:#000000;font-family:'T  
  Row: `Net cash flows from operating activities 189 98 235`
- **#065 (SBGI `T081` `c:10-K_0001971213_000197121326000012:T081:R09:C05`):** PRE: nk financing (including “finance leases to affiliates”) consisted of the following as of December 31, 2025 and 2024 (in millions): | TOP: <td colspan="3" style="padding:2px 1pt;text-align:  
  Row: `5.125 % Senior notes, due February 15, 2027 (a) (b) — 274`
- **#066 (SBGI `T145` `c:10-K_0001971213_000197121326000012:T145:R17:C06`):** PRE: weighted average effective interest rates on the above obligations are as follows, for the years ended December 31, 2025 and 2024: | TOP: <td co  
  Row: `4.375 % Secured Notes 4.38 % 4.52 % — %`
- **#067 (SBGI `T142` `c:10-K_0001971213_000197121326000012:T142:R26:C05`):** PRE: nk financing (including “finance leases to affiliates”) consisted of the following as of December 31, 2025 and 2024 (in millions): | TOP: <td colspan="3" style="padding:2px 1pt;text-align:  
  Row: `Net carrying value of long-term debt $ 4,358 $ 4,091`
- **#068 (SBGI `T144` `c:10-K_0001971213_000197121326000012:T144:R04:C07`):** PRE: t Agreement, Amended Credit Agreement, notes payable, and finance leases as of December 31, 2025 matures as follows (in millions): | TOP: <span style="color:#000000;font-family:'T  
  Row: `2028 392 6 398`
- **#069 (SBGI `T083` `c:10-K_0001971213_000197121326000012:T083:R03:C03`):** PRE: t Agreement, Amended Credit Agreement, notes payable, and finance leases as of December 31, 2025 matures as follows (in millions): | TOP: <span style="color:#000000;font-family:'T  
  Row: `2027 18 8 26`
- **#070 (SBGI `T144` `c:10-K_0001971213_000197121326000012:T144:R06:C07`):** PRE: t Agreement, Amended Credit Agreement, notes payable, and finance leases as of December 31, 2025 matures as follows (in millions): | TOP: <span style="color:#000000;font-family:'T  
  Row: `2030 1,186 5 1,191`
- **#071 (AAL `IX_BS` `c:10-K_0000006201_000000620126000014:IX_BS:0001`):** PRE: rif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (In millions, except share and par value amounts) | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;vertical  
  Row: `Cash $ 954 $ 804`
- **#072 (AAL `IX_BS` `c:10-K_0000006201_000000620126000014:IX_BS:0053`):** PRE: rif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (In millions, except share and par value amounts) | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;vertical  
  Row: `Long-term debt and finance leases, net of current maturities 25,254 25,154`
- **#073 (AAL `IX_CF` `c:10-K_0000006201_000000620126000014:IX_CF:0004`):** PRE: > CONSOLIDATED STATEMENTS OF CASH FLOWS (In millions) | TOP: <span style="color:#000000;font-family:'  
  Row: `Depreciation and amortization 2,219 2,245 2,254`
- **#074 (AAL `IX_CF` `c:10-K_0000006201_000000620126000014:IX_CF:0010`):** PRE: > CONSOLIDATED STATEMENTS OF CASH FLOWS (In millions) | TOP: <span style="color:#000000;font-family:'  
  Row: `Special items, net non-cash ( 17 ) ( 1 ) 41`
- **#075 (AAL `T082` `c:10-K_0000006201_000000620126000014:T082:R16:C08`):** PRE: > Debt included on our consolidated balance sheets consisted of (in millions): | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;vertica  
  Row: `Equipment loans and other notes payable, fixed and variable interest rates ranging from 2.55 % to 6.56 %, averaging 5.57 %, maturing from 2026 to 2037 (e) 4,719`
- **#076 (AAL `T082` `c:10-K_0000006201_000000620126000014:T082:R20:C03`):** PRE: > Debt included on our consolidated balance sheets consisted of (in millions): | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;vertica  
  Row: `PSP1 Promissory Note, variable interest rate of 5.92 %, interest only payments until due in April 2030 (f) 1,757 1,757`
- **#077 (AAL `T082` `c:10-K_0000006201_000000620126000014:T082:R23:C08`):** PRE: > Debt included on our consolidated balance sheets consisted of (in millions): | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;vertica  
  Row: `6.50 % convertible senior notes (g) — 1,000`
- **#078 (AAL `T058` `c:10-K_0000006201_000000620126000014:T058:R08:C13`):** PRE: t are uncertain or unknown at this time and is subject to other conventions as set forth in the applicable accompanying footnotes. | TOP: <td sty  
  Row: `Aircraft and engine purchase commitments (e) (See Note 10(a)) 2,931 2,468 4,021 4,921 3,151 6,696 24,188`
- **#079 (AAL `T058` `c:10-K_0000006201_000000620126000014:T058:R09:C03`):** PRE: t are uncertain or unknown at this time and is subject to other conventions as set forth in the applicable accompanying footnotes. | TOP: <td sty  
  Row: `Operating lease commitments (See Note 4) 1,487 1,358 1,238 1,131 948 2,987 9,149`
- **#080 (AAL `T058` `c:10-K_0000006201_000000620126000014:T058:R24:C28`):** PRE: t are uncertain or unknown at this time and is subject to other conventions as set forth in the applicable accompanying footnotes. | TOP: <td sty  
  Row: `Total AAG Contractual Obligations $ 15,310 $ 12,852 $ 16,423 $ 12,345 $ 8,324 $ 22,201 $ 87,455`
- **#081 (DHC `IX_BS` `c:10-K_0001075415_000107541526000013:IX_BS:0026`):** PRE: oman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (dollars in thousands, except share data) | TOP: <span style="color:#000000;font-fami  
  Row: `Total assets $ 4,361,250 $ 5,137,005`
- **#082 (DHC `IX_BS` `c:10-K_0001075415_000107541526000013:IX_BS:0018`):** PRE: oman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (dollars in thousands, except share data) | TOP: <span style="color:#000000;font-fami  
  Row: `Restricted cash 16,392 5,270`
- **#083 (DHC `IX_CF` `c:10-K_0001075415_000107541526000013:IX_CF:0079`):** PRE: > ( dollars in thousands) | TOP: <td colspan="3" style="padding:2px 1pt;text-ali  
  Row: `Purchase of interest rate cap ( 47 ) — —`
- **#084 (DHC `IX_CF` `c:10-K_0001075415_000107541526000013:IX_CF:0023`):** PRE: > ( dollars in thousands) | TOP: <td colspan="3" style="padding:2px 1pt;text-ali  
  Row: `Impairment of assets 165,702 70,734 18,380`
- **#085 (DHC `T061` `c:10-K_0001075415_000107541526000013:T061:R08:C12`):** PRE: ur indebtedness repayments, excluding scheduled payments on amortizing debt, for the years ended December 31, 2025, 2024 and 2023: | TOP: <td st  
  Row: `September 2025 (1) Senior secured notes 58 0.00 % January 2026 $ 641,376 307,006 $ 334,370 11,191`
- **#086 (DHC `T060` `c:10-K_0001075415_000107541526000013:T060:R17:C17`):** PRE: 000;font-family:'Times New Roman',serif;font-size:10pt;font-style:italic;font-weight:400;line-height:120%">Secured and Other Debt: | TOP: <td sty  
  Row: `Total secured and other debt, net $ 820,098 $ 953,585`
- **#087 (DHC `T060` `c:10-K_0001075415_000107541526000013:T060:R08:C03`):** PRE: 000;font-family:'Times New Roman',serif;font-size:10pt;font-style:italic;font-weight:400;line-height:120%">Secured and Other Debt: | TOP: <td sty  
  Row: `Mortgage note 4 — 63,499 — 6.57 % June 2030 135,772 —`
- **#088 (DHC `T062` `c:10-K_0001075415_000107541526000013:T062:R06:C03`):** PRE: ext-align:justify;text-indent:36pt"> Required principal payments on our outstanding debt as of December 31, 2025, were as follows: | TOP: Year <span style="color:  
  Row: `2030 435,151`
- **#089 (DHC `T062` `c:10-K_0001075415_000107541526000013:T062:R02:C03`):** PRE: ext-align:justify;text-indent:36pt"> Required principal payments on our outstanding debt as of December 31, 2025, were as follows: | TOP: Year <span style="color:  
  Row: `2026 $ 1,866`
- **#090 (DHC `T062` `c:10-K_0001075415_000107541526000013:T062:R08:C03`):** PRE: ext-align:justify;text-indent:36pt"> Required principal payments on our outstanding debt as of December 31, 2025, were as follows: | TOP: Year <span style="color:  
  Row: `Total $ 2,444,116`
- **#091 (MAC `IX_BS` `c:10-K_0000912242_000091224226000016:IX_BS:0003`):** PRE: ine-height:120%">CONSOLIDATED BALANCE SHEETS (Dollars in thousands, except par value) | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;ver  
  Row: `Cash and cash equivalents 280,246 89,858`
- **#092 (MAC `IX_BS` `c:10-K_0000912242_000091224226000016:IX_BS:0048`):** PRE: ine-height:120%">CONSOLIDATED BALANCE SHEETS (Dollars in thousands, except par value) | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;ver  
  Row: `Total liabilities and equity $ 8,368,685 $ 8,567,039`
- **#093 (MAC `IX_CF` `c:10-K_0000912242_000091224226000016:IX_CF:0113`):** PRE: n',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (Continued) (Dollars in thousands) | TOP: <span style="color:#000000;font-family:'T  
  Row: `Contributions from noncontrolling interests 4 — —`
- **#094 (MAC `IX_CF` `c:10-K_0000912242_000091224226000016:IX_CF:0053`):** PRE: mes New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (Dollars in thousands) | TOP: <span style="color:#000000;font-family:'T  
  Row: `Net cash provided by operating activities 321,604 283,445 295,502`
- **#095 (MAC `T025` `c:10-K_0000912242_000091224226000016:T025:R19:C11`):** PRE: on non-real estate investments for the years ended December 31, 2025, 2024, 2023, 2022 and 2021 (dollars and shares in thousands): | TOP: <td sty  
  Row: `(Gain) loss on extinguishment of debt, net—consolidated assets — (14,403) (8,208) — 1,007`
- **#096 (MAC `T025` `c:10-K_0000912242_000091224226000016:T025:R24:C07`):** PRE: on non-real estate investments for the years ended December 31, 2025, 2024, 2023, 2022 and 2021 (dollars and shares in thousands): | TOP: <td sty  
  Row: `FFO attributable to common stockholders and unit holders excluding financing expense in connection with Chandler Freehold, (gain) loss on extinguishment of debt`
- **#097 (MAC `T025` `c:10-K_0000912242_000091224226000016:T025:R24:C11`):** PRE: on non-real estate investments for the years ended December 31, 2025, 2024, 2023, 2022 and 2021 (dollars and shares in thousands): | TOP: <td sty  
  Row: `FFO attributable to common stockholders and unit holders excluding financing expense in connection with Chandler Freehold, (gain) loss on extinguishment of debt`
- **#098 (MAC `T024` `c:10-K_0000912242_000091224226000016:T024:R05:C13`):** PRE: tments as of December 31, 2025 for the Consolidated Centers over the periods in which they are expected to be paid (in thousands): | TOP: <td  
  Row: `$ 6,097,434 $ 1,370,951 $ 1,581,922 $ 1,986,768 $ 1,157,793`
- **#099 (MAC `T024` `c:10-K_0000912242_000091224226000016:T024:R04:C13`):** PRE: tments as of December 31, 2025 for the Consolidated Centers over the periods in which they are expected to be paid (in thousands): | TOP: <td  
  Row: `Lease obligations(2) 116,056 12,012 21,016 13,283 69,745`
- **#100 (MAC `T060` `c:10-K_0000912242_000091224226000016:T060:R04:C03`):** PRE: MaturitiesOfLongTermDebtTableTextBlock" id="f-1167" escape="true"> The future maturities of mortgage notes payable are as follows: | TOP: Year Ended December 31, <span style="color:#000000;font-fami  
  Row: `2028 744,265`
- **#101 (AR `IX_BS` `c:10-K_0001433270_000110465926013386:IX_BS:0059`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Long-term lease liabilities ​ ​ 2,050,337 ​ ​ 1,612,288 ​`
- **#102 (AR `IX_BS` `c:10-K_0001433270_000110465926013386:IX_BS:0001`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Restricted cash ​ $ — ​ ​ 210,000 ​`
- **#103 (AR `IX_CF` `c:10-K_0001433270_000110465926013386:IX_CF:0012`):** PRE: "> | TOP: ​ <div style  
  Row: `Commodity derivative fair value gains ​ ​ ( 166,324 ) ​ ​ ( 731 ) ​ ​ ( 111,049 ) ​`
- **#104 (AR `IX_CF` `c:10-K_0001433270_000110465926013386:IX_CF:0013`):** PRE: "> | TOP: ​ <div style  
  Row: `Settled commodity derivative gains (losses) ​ ​ ( 25,383 ) ​ ​ 10,154 ​ ​ ( 17,068 ) ​`
- **#105 (AR `T317` `c:10-K_0001433270_000110465926013386:T317:R06:C06`):** PRE: nstrumentsTextBlock" id="Tb_cO2XT608mk6AbyjmNaeNBg" escape="true"> Long-term debt consisted of the following items (in thousands): | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `5.375 % senior notes due 2030 ​ ​ 600,000 ​ ​ 600,000 ​`
- **#106 (AR `T317` `c:10-K_0001433270_000110465926013386:T317:R08:C06`):** PRE: nstrumentsTextBlock" id="Tb_cO2XT608mk6AbyjmNaeNBg" escape="true"> Long-term debt consisted of the following items (in thousands): | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Unamortized debt issuance costs ​ ​ ( 7,955 ) ​ ​ ( 5,977 ) ​`
- **#107 (AR `T317` `c:10-K_0001433270_000110465926013386:T317:R09:C03`):** PRE: nstrumentsTextBlock" id="Tb_cO2XT608mk6AbyjmNaeNBg" escape="true"> Long-term debt consisted of the following items (in thousands): | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Long-term debt ​ $ 1,489,230 ​ ​ 1,397,976 ​`
- **#108 (AR `T317` `c:10-K_0001433270_000110465926013386:T317:R05:C03`):** PRE: nstrumentsTextBlock" id="Tb_cO2XT608mk6AbyjmNaeNBg" escape="true"> Long-term debt consisted of the following items (in thousands): | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `7.625 % senior notes due 2029 ​ ​ 407,115 ​ ​ 365,353 ​`
- **#109 (AR `T317` `c:10-K_0001433270_000110465926013386:T317:R07:C06`):** PRE: nstrumentsTextBlock" id="Tb_cO2XT608mk6AbyjmNaeNBg" escape="true"> Long-term debt consisted of the following items (in thousands): | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Total principal ​ ​ 1,497,185 ​ ​ 1,403,953 ​`
- **#110 (AR `T317` `c:10-K_0001433270_000110465926013386:T317:R03:C03`):** PRE: nstrumentsTextBlock" id="Tb_cO2XT608mk6AbyjmNaeNBg" escape="true"> Long-term debt consisted of the following items (in thousands): | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Credit Facility ​ $ 393,200 ​ ​ 438,600 ​`
- **#111 (AMC `IX_BS` `c:10-K_0001411579_000141157926000016:IX_BS:0038`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:brea  
  Row: `Corporate borrowings ​ 4,018.6 ​ 4,010.9`
- **#112 (AMC `IX_BS` `c:10-K_0001411579_000141157926000016:IX_BS:0029`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:brea  
  Row: `Current maturities of corporate borrowings ​ 19.9 ​ 64.2`
- **#113 (AMC `IX_CF` `c:10-K_0001411579_000141157926000016:IX_CF:0018`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;  
  Row: `Loss (gain) on investments in Hycroft ​ ​ ( 34.4 ) ​ ​ 2.9 ​ ​ 12.6`
- **#114 (AMC `IX_CF` `c:10-K_0001411579_000141157926000016:IX_CF:0063`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;  
  Row: `Net cash used in operating activities ​ ( 119.8 ) ​ ( 50.8 ) ​ ​ ( 215.2 )`
- **#115 (AMC `T253` `c:10-K_0001411579_000141157926000016:T253:R09:C09`):** PRE: sDue2030Member_jOVdy9RmU02PBsYZJv72dQ" name="us-gaap:ScheduleOfDebtTableTextBlock" id="Tb_GIWJ6t7zvEqSn3sELvUPgQ" escape="true"> ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;position  
  Row: `Carrying value ​ $ 445.5 ​ $ ( 29.2 ) ​ $ ( 323.3 ) ​ $ 93.0`
- **#116 (AMC `T261` `c:10-K_0001411579_000141157926000016:T261:R11:C03`):** PRE:  Existing 7.5% Notes for New 2029 Notes were accounted for as extinguishments and resulted in a loss on extinguishment as follows: | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;position:  
  Row: `Loss on extinguishment of Existing 7.5% Notes ​ $ 99.0`
- **#117 (AMC `T248` `c:10-K_0001411579_000141157926000016:T248:R02:C02`):** PRE: zuu1Dod0QqA" name="amch:DebtInstrumentUnamortizedDiscountPremiumNetTableTextBlock" id="Tb_bwklu5qJCESQYxt25YA0GA" escape="true"> ​ | TOP: ​ <div st  
  Row: `(In millions) ​ 2025 ​ 2024`
- **#118 (AMC `T252` `c:10-K_0001411579_000141157926000016:T252:R11:C03`):** PRE: 2023, including related party transactions. These transactions were executed at terms equivalent to an arms-length transaction. ​ | TOP: ​ <div st  
  Row: `Total non-related party transactions ​ ​ 139.7 ​ ​ — ​ ​ 91.4 ​ ​ ( 71.3 ) ​ ​ 4.5`
- **#119 (AMC `T252` `c:10-K_0001411579_000141157926000016:T252:R14:C15`):** PRE: 2023, including related party transactions. These transactions were executed at terms equivalent to an arms-length transaction. ​ | TOP: ​ <div st  
  Row: `Second Lien Notes due 2026 ​ ​ 105.3 ​ ​ 14,186,651 ​ ​ 91.7 ​ ​ ( 28.3 ) ​ ​ 1.2`
- **#120 (AMC `T252` `c:10-K_0001411579_000141157926000016:T252:R10:C03`):** PRE: 2023, including related party transactions. These transactions were executed at terms equivalent to an arms-length transaction. ​ | TOP: ​ <div st  
  Row: `Second Lien Notes due 2026 ​ ​ 139.7 ​ ​ — ​ ​ 91.4 ​ ​ ( 71.3 ) ​ ​ 4.5`
- **#121 (SGRY `IX_BS` `c:10-K_0001638833_000163883326000008:IX_BS:0026`):** PRE: erif;font-size:8pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (Dollars in millions, except per share amounts) | TOP: </tr  
  Row: `Total assets $ 8,119.7 $ 7,890.0`
- **#122 (SGRY `IX_BS` `c:10-K_0001638833_000163883326000008:IX_BS:0039`):** PRE: erif;font-size:8pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (Dollars in millions, except per share amounts) | TOP: </tr  
  Row: `Long-term debt, less current maturities 3,602.9 3,268.9`
- **#123 (SGRY `IX_CF` `c:10-K_0001638833_000163883326000008:IX_CF:0072`):** PRE: an',serif;font-size:8pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (Unaudited, dollars in millions) | TOP: <td colsp  
  Row: `Proceeds (payments) related to ownership transactions with non-controlling interest holders 0.6 9.6 8.2`
- **#124 (SGRY `IX_CF` `c:10-K_0001638833_000163883326000008:IX_CF:0084`):** PRE: an',serif;font-size:8pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (Unaudited, dollars in millions) | TOP: <td colsp  
  Row: `Interest paid, net of interest income received 256.8 199.7 169.6`
- **#125 (SGRY `T032` `c:10-K_0001638833_000163883326000008:T032:R05:C03`):** PRE: t-indent:18pt"> A summary of the carrying amounts and estimated fair values of the Company's long-term debt follows (in millions): | TOP: <td  
  Row: `Senior secured term loan $ 1,374.4 $ 1,388.1 $ 1,379.6 $ 1,400.2`
- **#126 (SGRY `T032` `c:10-K_0001638833_000163883326000008:T032:R05:C10`):** PRE: t-indent:18pt"> A summary of the carrying amounts and estimated fair values of the Company's long-term debt follows (in millions): | TOP: <td  
  Row: `Senior secured term loan $ 1,374.4 $ 1,388.1 $ 1,379.6 $ 1,400.2`
- **#127 (SGRY `T037` `c:10-K_0001638833_000163883326000008:T037:R11:C03`):** PRE: k" id="f-650" escape="true"> A summary of long-term debt follows (in millions): | TOP: <span style="color:#000000;font-fam  
  Row: `Less: current maturities 99.3 101.4`
- **#128 (SGRY `T016` `c:10-K_0001638833_000163883326000008:T016:R07:C03`):** PRE: serif;font-size:10pt;font-weight:400;line-height:120%">material cash requirements by period as of December 31, 2025 (in millions): | TOP: <td st  
  Row: `Total contractual obligations $ 6,209.8 $ 414.1 $ 754.9 $ 1,988.1 $ 3,052.7`
- **#129 (SGRY `T038` `c:10-K_0001638833_000163883326000008:T038:R01:C03`):** PRE: ortized fair value discount discussed above, for the next five years and thereafter as of December 31, 2025 follows (in millions): | TOP: 2026 <td style="background-color:#cceeff;p  
  Row: `2026 $ 99.3`
- **#130 (SGRY `T038` `c:10-K_0001638833_000163883326000008:T038:R07:C03`):** PRE: ortized fair value discount discussed above, for the next five years and thereafter as of December 31, 2025 follows (in millions): | TOP: 2026 <td style="background-color:#cceeff;p  
  Row: `Total $ 3,735.4`
- **#131 (SIRI `IX_BS` `c:10-K_0000908937_000090893726000006:IX_BS:0040`):** PRE: AND SUBSIDIARIES CONSOLIDATED BALANCE SHEETS | TOP: <span style="color:#000000;font-family:'Times New Roman',serif;font-size:8pt;font-style:italic;font-weig  
  Row: `Total liabilities 15,674 16,447`
- **#132 (SIRI `IX_BS` `c:10-K_0000908937_000090893726000006:IX_BS:0019`):** PRE: AND SUBSIDIARIES CONSOLIDATED BALANCE SHEETS | TOP: <span style="color:#000000;font-family:'Times New Roman',serif;font-size:8pt;font-style:italic;font-weig  
  Row: `Total assets $ 27,237 $ 27,521`
- **#133 (SIRI `IX_CF` `c:10-K_0000908937_000090893726000006:IX_CF:0005`):** PRE: 4bbc91b27aa75f42e73a_322">Table of Contents SIRIUS XM HOLDINGS INC. AND SUBSIDIARIES CONSOLIDATED STATEMENTS OF CASH FLOWS | TOP: <span style="color:#000000;font-family:'  
  Row: `Depreciation and amortization 547 578 624`
- **#134 (SIRI `IX_CF` `c:10-K_0000908937_000090893726000006:IX_CF:0011`):** PRE: 4bbc91b27aa75f42e73a_322">Table of Contents SIRIUS XM HOLDINGS INC. AND SUBSIDIARIES CONSOLIDATED STATEMENTS OF CASH FLOWS | TOP: <span style="color:#000000;font-family:'  
  Row: `Non-cash interest expense, net of amortization of premium 18 24 14`
- **#135 (SIRI `T064` `c:10-K_0000908937_000090893726000006:T064:R02:C03`):** PRE:  XM Radio LLC’s debt securities, not reported at fair value, whose carrying value does not approximate fair value, are as follows: | TOP: <span style="color:#000000;font-fam  
  Row: `Sirius XM 3.125 % Senior Notes due 2026 $ 989 $ 960`
- **#136 (SIRI `T063` `c:10-K_0000908937_000090893726000006:T063:R18:C35`):** PRE: rue"> Our debt as of December 31, 2025 and December 31, 2024 consisted of the following: | TOP: <td sty  
  Row: `Sirius XM (c) July 2017 5.00 % Senior Notes August 1, 2027 semi-annually on February 1 and August 1 1,500 1,497 1,495`
- **#137 (SIRI `T064` `c:10-K_0000908937_000090893726000006:T064:R04:C03`):** PRE:  XM Radio LLC’s debt securities, not reported at fair value, whose carrying value does not approximate fair value, are as follows: | TOP: <span style="color:#000000;font-fam  
  Row: `Sirius XM 4.00 % Senior Notes due 2028 $ 1,948 $ 1,843`
- **#138 (SIRI `T063` `c:10-K_0000908937_000090893726000006:T063:R26:C35`):** PRE: rue"> Our debt as of December 31, 2025 and December 31, 2024 consisted of the following: | TOP: <td sty  
  Row: `Less: total deferred financing costs, net 11 16`
- **#139 (SIRI `T063` `c:10-K_0000908937_000090893726000006:T063:R17:C40`):** PRE: rue"> Our debt as of December 31, 2025 and December 31, 2024 consisted of the following: | TOP: <td sty  
  Row: `Sirius XM (c) August 2021 3.125 % Senior Notes September 1, 2026 semi-annually on March 1 and September 1 1,000 999 996`
- **#140 (SIRI `T063` `c:10-K_0000908937_000090893726000006:T063:R15:C35`):** PRE: rue"> Our debt as of December 31, 2025 and December 31, 2024 consisted of the following: | TOP: <td sty  
  Row: `Sirius XM (c) September 2024 Incremental Term Loan (the “Delayed Draw Incremental Term Loan”) September 9, 2027 variable fee paid quarterly 400 400 1,086`
- **#141 (CLF `IX_BS` `c:10-K_0000764065_000076406526000025:IX_BS:0037`):** PRE: -weight:700;line-height:120%">STATEMENTS OF CONSOLIDATED FINANCIAL POSITION CLEVELAND-CLIFFS INC. AND SUBSIDIARIES | TOP: December 31, <td colspa  
  Row: `Long-term debt 7,253 7,065`
- **#142 (CLF `IX_BS` `c:10-K_0000764065_000076406526000025:IX_BS:0047`):** PRE: -weight:700;line-height:120%">STATEMENTS OF CONSOLIDATED FINANCIAL POSITION CLEVELAND-CLIFFS INC. AND SUBSIDIARIES | TOP: December 31, <td colspa  
  Row: `TOTAL LIABILITIES 13,689 14,080`
- **#143 (CLF `IX_CF` `c:10-K_0000764065_000076406526000025:IX_CF:0002`):** PRE: 3pt;font-weight:700;line-height:120%">STATEMENTS OF CONSOLIDATED CASH FLOWS CLEVELAND-CLIFFS INC. AND SUBSIDIARIES | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `Net income (loss) $ ( 1,428 ) $ ( 714 ) $ 436`
- **#144 (CLF `IX_CF` `c:10-K_0000764065_000076406526000025:IX_CF:0010`):** PRE: 3pt;font-weight:700;line-height:120%">STATEMENTS OF CONSOLIDATED CASH FLOWS CLEVELAND-CLIFFS INC. AND SUBSIDIARIES | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `Deferred income taxes ( 506 ) ( 196 ) 110`
- **#145 (CLF `T083` `c:10-K_0000764065_000076406526000025:T083:R11:C18`):** PRE: f-1054" continuedAt="f-1054-1" escape="true"> The following represents a summary of our long-term debt: | TOP: <td  
  Row: `7.500 % 2031 Senior Notes Cliffs 7.500 % 850 —`
- **#146 (CLF `T083` `c:10-K_0000764065_000076406526000025:T083:R12:C18`):** PRE: f-1054" continuedAt="f-1054-1" escape="true"> The following represents a summary of our long-term debt: | TOP: <td  
  Row: `7.000 % 2032 Senior Notes Cliffs 7.054 % 1,425 1,425`
- **#147 (CLF `T123` `c:10-K_0000764065_000076406526000025:T123:R03:C06`):** PRE: rue"> The following table summarizes the carrying value and fair value of other financial instruments: | TOP: <t  
  Row: `Senior notes Level 1 $ 6,801 $ 7,037 $ 5,505 $ 5,496`
- **#148 (CLF `T086` `c:10-K_0000764065_000076406526000025:T086:R02:C05`):** PRE: ents a summary of our debt instrument maturities based on the principal amounts outstanding as of December 31, 2025 (in millions): | TOP: <td  
  Row: `$ — $ — $ 452 $ 1,268 $ 750 $ 4,860 $ 7,330`
- **#149 (CLF `T086` `c:10-K_0000764065_000076406526000025:T086:R02:C07`):** PRE: ents a summary of our debt instrument maturities based on the principal amounts outstanding as of December 31, 2025 (in millions): | TOP: <td  
  Row: `$ — $ — $ 452 $ 1,268 $ 750 $ 4,860 $ 7,330`
- **#150 (CLF `T086` `c:10-K_0000764065_000076406526000025:T086:R02:C09`):** PRE: ents a summary of our debt instrument maturities based on the principal amounts outstanding as of December 31, 2025 (in millions): | TOP: <td  
  Row: `$ — $ — $ 452 $ 1,268 $ 750 $ 4,860 $ 7,330`
- **#151 (CHTR `IX_BS` `c:10-K_0001091667_000109166726000017:IX_BS:0025`):** PRE: ight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (dollars in millions, except share data) | TOP: December 31, <td  
  Row: `Current portion of long-term debt 750 1,799`
- **#152 (CHTR `IX_BS` `c:10-K_0001091667_000109166726000017:IX_BS:0002`):** PRE: ight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (dollars in millions, except share data) | TOP: December 31, <td  
  Row: `Cash and cash equivalents $ 477 $ 459`
- **#153 (CHTR `IX_CF` `c:10-K_0001091667_000109166726000017:IX_CF:0061`):** PRE: ENTS OF CASH FLOWS (dollars in millions) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom  
  Row: `Purchase of noncontrolling interest ( 373 ) ( 189 ) ( 427 )`
- **#154 (CHTR `IX_CF` `c:10-K_0001091667_000109166726000017:IX_CF:0029`):** PRE: ENTS OF CASH FLOWS (dollars in millions) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom  
  Row: `Net cash flows from operating activities 16,077 14,430 14,433`
- **#155 (CHTR `T023` `c:10-K_0001091667_000109166726000017:T023:R06:C08`):** PRE: ecember 31, 2025, the accreted value of our total debt was approximately $94.8 billion, as summarized below (dollars in millions): | TOP: <t  
  Row: `5.000% senior notes due 2028 2,500 2,491 2/1 & 8/1 2/1/2028`
- **#156 (CHTR `T023` `c:10-K_0001091667_000109166726000017:T023:R10:C03`):** PRE: ecember 31, 2025, the accreted value of our total debt was approximately $94.8 billion, as summarized below (dollars in millions): | TOP: <t  
  Row: `4.500% senior notes due 2030 2,750 2,750 2/15 & 8/15 8/15/2030`
- **#157 (CHTR `T024` `c:10-K_0001091667_000109166726000017:T024:R13:C04`):** PRE: h:100%"> 51 | TOP: <t  
  Row: `2.300% senior notes due 2032 1,000 995 2/1 & 8/1 2/1/2032`
- **#158 (CHTR `T059` `c:10-K_0001091667_000109166726000017:T059:R06:C03`):** PRE: subordinated notes, total future principal and interest payments on the total borrowings under all debt agreements are as follows. | TOP: Principal <td colspan="3"  
  Row: `2030 13,868 3,659`
- **#159 (CHTR `T059` `c:10-K_0001091667_000109166726000017:T059:R08:C03`):** PRE: subordinated notes, total future principal and interest payments on the total borrowings under all debt agreements are as follows. | TOP: Principal <td colspan="3"  
  Row: `$ 94,617 $ 58,418`
- **#160 (CHTR `T059` `c:10-K_0001091667_000109166726000017:T059:R02:C03`):** PRE: subordinated notes, total future principal and interest payments on the total borrowings under all debt agreements are as follows. | TOP: Principal <td colspan="3"  
  Row: `2026 $ 1,055 $ 4,817`
- **#161 (CCOI `IX_BS` `c:10-K_0001158324_000110465926017968:IX_BS:0001`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Cash and cash equivalents ​ $ 148,515 ​ $ 198,486`
- **#162 (CCOI `IX_BS` `c:10-K_0001158324_000110465926017968:IX_BS:0046`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Operating lease liabilities, net of current maturities ​ ​ 269,753 ​ ​ 302,004`
- **#163 (CCOI `IX_CF` `c:10-K_0001158324_000110465926017968:IX_CF:0039`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `Deposits and other assets ​ ( 6,921 ) ​ ​ ( 3,966 ) ​ ​ ( 1,548 )`
- **#164 (CCOI `IX_CF` `c:10-K_0001158324_000110465926017968:IX_CF:0035`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `Due from T-Mobile – Transition Services Agreement ​ ​ ( 57 ) ​ ​ 4,452 ​ ​ ( 4,514 )`
- **#165 (CCOI `T142` `c:10-K_0001158324_000110465926017968:T142:R22:C03`):** PRE: Holdings Financial Information as of and for the three months and year ended December 31, 2025 is detailed below (in thousands): ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Deferred income tax liabilities ​ ​ 428,977`
- **#166 (CCOI `T142` `c:10-K_0001158324_000110465926017968:T142:R12:C03`):** PRE: Holdings Financial Information as of and for the three months and year ended December 31, 2025 is detailed below (in thousands): ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Due from T-Mobile - Purchase Agreement ​ ​ 24,109`
- **#167 (CCOI `T142` `c:10-K_0001158324_000110465926017968:T142:R21:C03`):** PRE: Holdings Financial Information as of and for the three months and year ended December 31, 2025 is detailed below (in thousands): ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Senior secured IPv4 Notes ​ ​ 371,537`
- **#168 (CCOI `T142` `c:10-K_0001158324_000110465926017968:T142:R11:C03`):** PRE: Holdings Financial Information as of and for the three months and year ended December 31, 2025 is detailed below (in thousands): ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Intangible assets, net ​ ​ 17,457`
- **#169 (CCOI `T142` `c:10-K_0001158324_000110465926017968:T142:R18:C03`):** PRE: Holdings Financial Information as of and for the three months and year ended December 31, 2025 is detailed below (in thousands): ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-wor  
  Row: `Total current liabilities ​ ​ 83,606`
- **#170 (CCOI `T220` `c:10-K_0001158324_000110465926017968:T220:R05:C03`):** PRE: cape="true"> The aggregate future contractual maturities of long-term debt were as follows as of December 31, 2025 (in thousands): | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:brea  
  Row: `2029 ​ 206,000`
- **#171 (FUN `IX_BS` `c:10-K_0001999001_000199900126000048:IX_BS:0055`):** PRE: :#000000;font-family:'Arial',sans-serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (In thousands) | TOP: </sp  
  Row: `Lease liabilities 219,290 230,443`
- **#172 (FUN `IX_BS` `c:10-K_0001999001_000199900126000048:IX_BS:0085`):** PRE: :#000000;font-family:'Arial',sans-serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (In thousands) | TOP: </sp  
  Row: `$ 7,799,202 $ 9,130,516`
- **#173 (FUN `IX_CF` `c:10-K_0001999001_000199900126000048:IX_CF:0038`):** PRE: mily:'Arial',sans-serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (In thousands) | TOP: <td colsp  
  Row: `Increase (decrease) in accounts payable ( 11,800 ) ( 30,714 ) ( 15,079 )`
- **#174 (FUN `IX_CF` `c:10-K_0001999001_000199900126000048:IX_CF:0022`):** PRE: mily:'Arial',sans-serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (In thousands) | TOP: <td colsp  
  Row: `Interest accretion on NCI call option liability 34,771 — —`
- **#175 (FUN `T034` `c:10-K_0001999001_000199900126000048:T034:R09:C05`):** PRE: ape="true"> Long-term debt as of December 31, 2025 and December 31, 2024 consisted of the following: | TOP: (In thousa  
  Row: `2025 senior secured notes at 7.000 % — 200,000`
- **#176 (FUN `T034` `c:10-K_0001999001_000199900126000048:T034:R15:C05`):** PRE: ape="true"> Long-term debt as of December 31, 2025 and December 31, 2024 consisted of the following: | TOP: (In thousa  
  Row: `5,188,183 4,750,000`
- **#177 (FUN `T034` `c:10-K_0001999001_000199900126000048:T034:R16:C05`):** PRE: ape="true"> Long-term debt as of December 31, 2025 and December 31, 2024 consisted of the following: | TOP: (In thousa  
  Row: `Less debt issuance costs and original issue discount ( 43,336 ) ( 49,562 )`
- **#178 (FUN `T034` `c:10-K_0001999001_000199900126000048:T034:R05:C03`):** PRE: ape="true"> Long-term debt as of December 31, 2025 and December 31, 2024 consisted of the following: | TOP: (In thousa  
  Row: `2027 senior unsecured notes at 5.375 % 500,000 500,000`
- **#179 (FUN `T034` `c:10-K_0001999001_000199900126000048:T034:R03:C05`):** PRE: ape="true"> Long-term debt as of December 31, 2025 and December 31, 2024 consisted of the following: | TOP: (In thousa  
  Row: `Term loan averaging 6.3 % in 2025 and 7.1 % in 2024 1,481,221 995,000`
- **#180 (FUN `T034` `c:10-K_0001999001_000199900126000048:T034:R13:C05`):** PRE: ape="true"> Long-term debt as of December 31, 2025 and December 31, 2024 consisted of the following: | TOP: (In thousa  
  Row: `5,203,221 4,960,000`
- **#181 (M `IX_BS` `c:10-K_0000794367_000162828026021721:IX_BS:0002`):** PRE: olor:#000000;font-family:'Arial',sans-serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (millions) | TOP: January 31, 2026 <td colspan="3  
  Row: `Cash and cash equivalents $ 1,246 $ 1,306`
- **#182 (M `IX_BS` `c:10-K_0000794367_000162828026021721:IX_BS:0056`):** PRE: olor:#000000;font-family:'Arial',sans-serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (millions) | TOP: January 31, 2026 <td colspan="3  
  Row: `Total Liabilities and Shareholders’ Equity $ 16,238 $ 16,402`
- **#183 (M `IX_CF` `c:10-K_0000794367_000162828026021721:IX_CF:0039`):** PRE: y:'Arial',sans-serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (millions) | TOP: <s  
  Row: `Decrease in merchandise accounts payable ( 74 ) ( 11 ) ( 113 )`
- **#184 (M `IX_CF` `c:10-K_0000794367_000162828026021721:IX_CF:0041`):** PRE: y:'Arial',sans-serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (millions) | TOP: <s  
  Row: `Decrease in accounts payable and accrued liabilities ( 83 ) ( 49 ) ( 266 )`
- **#185 (M `T065` `c:10-K_0000794367_000162828026021721:T065:R06:C07`):** PRE: stExpenseDisclosureTableTextBlock" id="f-783" escape="true"> Interest expense and losses on extinguishment of debt are as follows: | TOP: <td colspan="3" style="padding:2px 1pt;text-alig  
  Row: `Interest on finance leases 1 1 1`
- **#186 (M `T064` `c:10-K_0000794367_000162828026021721:T064:R29:C08`):** PRE: continuedAt="f-685-2"> The Company's debt is as follows: | TOP: <span style="color:#000000;font-family:'Arial',sans-serif;font-size:9pt;font-weight:700;  
  Row: `$ 2,432 $ 2,773`
- **#187 (M `T065` `c:10-K_0000794367_000162828026021721:T065:R08:C07`):** PRE: stExpenseDisclosureTableTextBlock" id="f-783" escape="true"> Interest expense and losses on extinguishment of debt are as follows: | TOP: <td colspan="3" style="padding:2px 1pt;text-alig  
  Row: `Less interest capitalized on construction 28 30 28`
- **#188 (M `T067` `c:10-K_0000794367_000162828026021721:T067:R05:C03`):** PRE: s-gaap:ScheduleOfExtinguishmentOfDebtTextBlock" id="f-850" escape="true"> The following table shows the detail of debt repayments: | TOP:   
  Row: `6.79 % Senior debentures due 2027 27 10 —`
- **#189 (M `T067` `c:10-K_0000794367_000162828026021721:T067:R03:C07`):** PRE: s-gaap:ScheduleOfExtinguishmentOfDebtTextBlock" id="f-850" escape="true"> The following table shows the detail of debt repayments: | TOP:   
  Row: `Revolving credit facility $ — $ 301 $ 961`
- **#190 (M `T067` `c:10-K_0000794367_000162828026021721:T067:R03:C05`):** PRE: s-gaap:ScheduleOfExtinguishmentOfDebtTextBlock" id="f-850" escape="true"> The following table shows the detail of debt repayments: | TOP:   
  Row: `Revolving credit facility $ — $ 301 $ 961`
- **#191 (AAP `IX_BS` `c:10-K_0001158449_000119312526051305:IX_BS:0032`):** PRE: font-style:italic;font-kerning:none;min-width:fit-content;">(in millions, except per share data) | TOP: <tr style="hei  
  Row: `Long-term debt 3,412 1,789`
- **#192 (AAP `IX_BS` `c:10-K_0001158449_000119312526051305:IX_BS:0051`):** PRE: font-style:italic;font-kerning:none;min-width:fit-content;">(in millions, except per share data) | TOP: <tr style="hei  
  Row: `Total liabilities and stockholders' equity $ 11,826 $ 10,798`
- **#193 (AAP `IX_CF` `c:10-K_0001158449_000119312526051305:IX_CF:0024`):** PRE: man;font-kerning:none;min-width:fit-content;">f Cash Flows (in millions) | TOP:   
  Row: `Provision for deferred income taxes ( 43 ) ( 203 ) ( 37 )`
- **#194 (AAP `IX_CF` `c:10-K_0001158449_000119312526051305:IX_CF:0079`):** PRE: man;font-kerning:none;min-width:fit-content;">f Cash Flows (in millions) | TOP:   
  Row: `Borrowings under credit facilities — — 4,805`
- **#195 (AAP `T030` `c:10-K_0001158449_000119312526051305:T030:R06:C01`):** PRE: re-wrap;font-size:10pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;"> | TOP: <tr style  
  Row: `7.00 % Senior Unsecured Notes due August 1, 2030 ("2030 Notes") 975 —`
- **#196 (AAP `T030` `c:10-K_0001158449_000119312526051305:T030:R08:C01`):** PRE: re-wrap;font-size:10pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;"> | TOP: <tr style  
  Row: `7.375 % Senior Unsecured Notes due August 1, 2033 ("2033 Notes") 975 —`
- **#197 (AAP `T030` `c:10-K_0001158449_000119312526051305:T030:R04:C02`):** PRE: re-wrap;font-size:10pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;"> | TOP: <tr style  
  Row: `5.95 % Senior Unsecured Notes due March 9, 2028 ("2028 Notes") 300 300`
- **#198 (AAP `T032` `c:10-K_0001158449_000119312526051305:T032:R07:C01`):** PRE: 3, 2026, the aggregate future annual maturities of long-term debt instruments were as follows: | TOP: <td style="padding-top:0.01in;padding-left:0in;vertical-align:top;padding-bottom:0in;border-bottom:0.5pt solid #000000;padding-rig  
  Row: `Thereafter 1,325`
- **#199 (AAP `T032` `c:10-K_0001158449_000119312526051305:T032:R04:C01`):** PRE: 3, 2026, the aggregate future annual maturities of long-term debt instruments were as follows: | TOP: <td style="padding-top:0.01in;padding-left:0in;vertical-align:top;padding-bottom:0in;border-bottom:0.5pt solid #000000;padding-rig  
  Row: `2028 300`
- **#200 (AAP `T032` `c:10-K_0001158449_000119312526051305:T032:R03:C01`):** PRE: 3, 2026, the aggregate future annual maturities of long-term debt instruments were as follows: | TOP: <td style="padding-top:0.01in;padding-left:0in;vertical-align:top;padding-bottom:0in;border-bottom:0.5pt solid #000000;padding-rig  
  Row: `2027 350`
- **#201 (SSP `IX_BS` `c:10-K_0000832428_000083242826000010:IX_BS:0056`):** PRE: e81d99111c2e44748aabc807e3384829_106"> The E.W. Scripps Company Consolidated Balance Sheets | TOP: <span style="color:#000000;font-fam  
  Row: `Operating lease liabilities 85,885 79,399`
- **#202 (SSP `IX_BS` `c:10-K_0000832428_000083242826000010:IX_BS:0001`):** PRE: e81d99111c2e44748aabc807e3384829_106"> The E.W. Scripps Company Consolidated Balance Sheets | TOP: <span style="color:#000000;font-fam  
  Row: `Cash and cash equivalents $ 27,923 $ 23,852`
- **#203 (SSP `IX_CF` `c:10-K_0000832428_000083242826000010:IX_CF:0022`):** PRE: > The E.W. Scripps Company Consolidated Statements of Cash Flows | TOP: <td c  
  Row: `Losses (gains) on sale of investments ( 263 ) ( 19,895 ) —`
- **#204 (SSP `IX_CF` `c:10-K_0000832428_000083242826000010:IX_CF:0072`):** PRE: > The E.W. Scripps Company Consolidated Statements of Cash Flows | TOP: <td c  
  Row: `Proceeds from issuance of long-term debt 1,635,369 — —`
- **#205 (SSP `T072` `c:10-K_0000832428_000083242826000010:T072:R15:C08`):** PRE: ="us-gaap:ScheduleOfDebtTableTextBlock" id="f-995" continuedAt="f-995-1" escape="true"> Long-term debt consisted of the following: | TOP:   
  Row: `Less: Debt issuance costs and issuance discounts ( 50,868 ) ( 29,135 )`
- **#206 (SSP `T072` `c:10-K_0000832428_000083242826000010:T072:R12:C08`):** PRE: ="us-gaap:ScheduleOfDebtTableTextBlock" id="f-995" continuedAt="f-995-1" escape="true"> Long-term debt consisted of the following: | TOP:   
  Row: `Term loan, due in May 2026 — 721,213`
- **#207 (SSP `T072` `c:10-K_0000832428_000083242826000010:T072:R16:C03`):** PRE: ="us-gaap:ScheduleOfDebtTableTextBlock" id="f-995" continuedAt="f-995-1" escape="true"> Long-term debt consisted of the following: | TOP:   
  Row: `Less: Current portion ( 8,854 ) ( 15,612 )`
- **#208 (SSP `T045` `c:10-K_0000832428_000083242826000010:T045:R12:C11`):** PRE: 700;line-height:120%">Contractual Obligations The following table summarizes contractual cash obligations as of December 31, 2025: | TOP: <td st  
  Row: `Employment and talent contracts (d) 66,281 54,464 367 — 121,112`
- **#209 (SSP `T045` `c:10-K_0000832428_000083242826000010:T045:R05:C11`):** PRE: 700;line-height:120%">Contractual Obligations The following table summarizes contractual cash obligations as of December 31, 2025: | TOP: <td st  
  Row: `Principal amounts $ 8,854 $ 643,577 $ 1,600,754 $ 392,071 $ 2,645,256`
- **#210 (SSP `T045` `c:10-K_0000832428_000083242826000010:T045:R14:C05`):** PRE: 700;line-height:120%">Contractual Obligations The following table summarizes contractual cash obligations as of December 31, 2025: | TOP: <td st  
  Row: `Leases (f) 27,139 41,710 25,476 149,558 243,883`
- **#211 (LUMN `IX_BS` `c:10-K_0000018926_000001892626000014:IX_BS:0026`):** PRE: style="color:#000000;font-family:'Arial',sans-serif;font-size:10pt;font-weight:700;line-height:120%">BALANCE SHEETS | TOP: <td colspan="9" style="padding:2px 1pt;text-align:left;vertical-al  
  Row: `Current maturities of long-term debt $ 88 412`
- **#212 (LUMN `IX_BS` `c:10-K_0000018926_000001892626000014:IX_BS:0025`):** PRE: style="color:#000000;font-family:'Arial',sans-serif;font-size:10pt;font-weight:700;line-height:120%">BALANCE SHEETS | TOP: <td colspan="9" style="padding:2px 1pt;text-align:left;vertical-al  
  Row: `Current maturities of long-term debt $ 88 412`
- **#213 (LUMN `IX_CF` `c:10-K_0000018926_000001892626000014:IX_CF:0031`):** PRE: pan style="color:#000000;font-family:'Arial',sans-serif;font-size:10pt;font-weight:700;line-height:120%">CASH FLOWS | TOP: <span style="color:#000000;font-family:'A  
  Row: `Unrealized loss on investments — 10 97`
- **#214 (LUMN `IX_CF` `c:10-K_0000018926_000001892626000014:IX_CF:0010`):** PRE: pan style="color:#000000;font-family:'Arial',sans-serif;font-size:10pt;font-weight:700;line-height:120%">CASH FLOWS | TOP: <span style="color:#000000;font-family:'A  
  Row: `Goodwill impairment 628 — 10,693`
- **#215 (LUMN `T054` `c:10-K_0000018926_000001892626000014:T054:R06:C03`):** PRE: cing fully redeemed in exchange for cash on February 15, 2025. Transaction fees related to these redemptions were not significant. | TOP: Debt Redeemed on February 15, 2025 <span style="color:#000000;font-family:'Arial',sa  
  Row: `4.000 % unsecured Senior Notes due 2027 41`
- **#216 (LUMN `T051` `c:10-K_0000018926_000001892626000014:T051:R20:C09`):** PRE:  its subsidiaries as of the dates indicated below, including unamortized premiums (discounts) and unamortized debt issuance costs: | TOP: <t  
  Row: `Second Lien notes 3.875 % - 4.875 % 2029 - 2031 660 2,579`
- **#217 (LUMN `T051` `c:10-K_0000018926_000001892626000014:T051:R31:C09`):** PRE:  its subsidiaries as of the dates indicated below, including unamortized premiums (discounts) and unamortized debt issuance costs: | TOP: <t  
  Row: `Finance lease and other obligations Various Various 220 254`
- **#218 (LUMN `T059` `c:10-K_0000018926_000001892626000014:T059:R11:C03`):** PRE: s forth the aggregate principal amount of each series of notes and term loans repurchased during the year ended December 31, 2024: | TOP: Debt <span style="color:#000000;font-family:'Arial',sans-serif;font-size:9pt;font-weight:700;line-he  
  Row: `7.600 % Senior Notes due 2039 5`
- **#219 (LUMN `T055` `c:10-K_0000018926_000001892626000014:T055:R10:C03`):** PRE: nior notes of Lumen and Level 3 Financing retired in exchange for cash in November 2024 in connection with the Cash Tender Offers: | TOP: Debt <span style="color:#000000;font-family:'Arial',sans-serif;font-size:9pt;font-we  
  Row: `4.625 % Senior Notes due 2027 48`
- **#220 (LUMN `T055` `c:10-K_0000018926_000001892626000014:T055:R05:C03`):** PRE: nior notes of Lumen and Level 3 Financing retired in exchange for cash in November 2024 in connection with the Cash Tender Offers: | TOP: Debt <span style="color:#000000;font-family:'Arial',sans-serif;font-size:9pt;font-we  
  Row: `5.125 % Senior Notes due 2026 5`
- **#221 (VTRS `IX_BS` `c:10-K_0001792044_000179204426000013:IX_BS:0002`):** PRE: rif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Balance Sheets (In millions, except share and per share amounts) | TOP: December 31, 2025 <td col  
  Row: `Cash and cash equivalents $ 1,322.4 $ 734.8`
- **#222 (VTRS `IX_BS` `c:10-K_0001792044_000179204426000013:IX_BS:0057`):** PRE: rif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Balance Sheets (In millions, except share and per share amounts) | TOP: December 31, 2025 <td col  
  Row: `Total liabilities and equity $ 37,193.1 $ 41,500.9`
- **#223 (VTRS `IX_CF` `c:10-K_0001792044_000179204426000013:IX_CF:0021`):** PRE: New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Statements of Cash Flows (In millions) | TOP: <span style="color:#000000;font-family:'Time  
  Row: `Acquired IPR&D 50.8 12.3 100.4`
- **#224 (VTRS `IX_CF` `c:10-K_0001792044_000179204426000013:IX_CF:0019`):** PRE: New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Statements of Cash Flows (In millions) | TOP: <span style="color:#000000;font-family:'Time  
  Row: `Acquired IPR&D 50.8 12.3 100.4`
- **#225 (VTRS `T069` `c:10-K_0001792044_000179204426000013:T069:R16:C07`):** PRE: us-gaap:ScheduleOfDebtTableTextBlock" id="f-1264" continuedAt="f-1264-1" escape="true"> A summary of long-term debt is as follows: | TOP: <span style="color:#000000;font-family:'Ti  
  Row: `2028 Senior Notes * 4.550 % 749.5 749.3`
- **#226 (VTRS `T069` `c:10-K_0001792044_000179204426000013:T069:R23:C07`):** PRE: us-gaap:ScheduleOfDebtTableTextBlock" id="f-1264" continuedAt="f-1264-1" escape="true"> A summary of long-term debt is as follows: | TOP: <span style="color:#000000;font-family:'Ti  
  Row: `2050 Senior Notes *** 4.000 % 2,186.8 2,191.6`
- **#227 (VTRS `T069` `c:10-K_0001792044_000179204426000013:T069:R13:C05`):** PRE: us-gaap:ScheduleOfDebtTableTextBlock" id="f-1264" continuedAt="f-1264-1" escape="true"> A summary of long-term debt is as follows: | TOP: <span style="color:#000000;font-family:'Ti  
  Row: `2027 Euro Senior Notes **** 1.362 % 1,011.5 899.4`
- **#228 (VTRS `T070` `c:10-K_0001792044_000179204426000013:T070:R07:C03`):** PRE: n the notional amount of outstanding long-term debt at December 31, 2025 were as follows for each of the years ending December 31: | TOP: (In millions) <span style="color:#000000;font-family:'Times New Roman',serif;font-size:8pt;font-weight:700;line-heigh  
  Row: `Thereafter 7,218`
- **#229 (VTRS `T070` `c:10-K_0001792044_000179204426000013:T070:R04:C03`):** PRE: n the notional amount of outstanding long-term debt at December 31, 2025 were as follows for each of the years ending December 31: | TOP: (In millions) <span style="color:#000000;font-family:'Times New Roman',serif;font-size:8pt;font-weight:700;line-heigh  
  Row: `2028 1,631`
- **#230 (VTRS `T070` `c:10-K_0001792044_000179204426000013:T070:R08:C03`):** PRE: n the notional amount of outstanding long-term debt at December 31, 2025 were as follows for each of the years ending December 31: | TOP: (In millions) <span style="color:#000000;font-family:'Times New Roman',serif;font-size:8pt;font-weight:700;line-heigh  
  Row: `Total $ 13,977`
- **#231 (BXP `IX_BS` `c:10-K_0001037540_000103754026000006:IX_BS:0047`):** PRE: ration:underline"> Table of Contents | TOP: <span style="color:#000000;font-family:'Arial',sans-serif;font-size:10pt;font-weigh  
  Row: `Lease liabilities - operating leases (amounts related to VIEs of $ 0 and $ 157,691 at December 31, 2025 and December 31, 2024, respectively) 389,213 392,686`
- **#232 (BXP `IX_BS` `c:10-K_0001037540_000103754026000006:IX_BS:0020`):** PRE: ration:underline"> Table of Contents | TOP: <span style="color:#000000;font-family:'Arial',sans-serif;font-size:10pt;font-weigh  
  Row: `Sales-type lease receivable, net 15,672 14,657`
- **#233 (BXP `IX_CF` `c:10-K_0001037540_000103754026000006:IX_CF:0041`):** PRE: t-family:'Arial',sans-serif;font-size:10pt;font-weight:400;line-height:120%;text-decoration:underline"> Table of Contents | TOP: <span style="c  
  Row: `Loss on sales-type lease 2,490 — —`
- **#234 (BXP `IX_CF` `c:10-K_0001037540_000103754026000006:IX_CF:0194`):** PRE: t-family:'Arial',sans-serif;font-size:10pt;font-weight:400;line-height:120%;text-decoration:underline"> Table of Contents | TOP: <span style="c  
  Row: `Right of use assets obtained in exchange for lease liabilities - operating lease $ — $ 30,631 $ 141,179`
- **#235 (BXP `T105` `c:10-K_0001037540_000103754026000006:T105:R10:C07`):** PRE: ;line-height:120%">The following summarizes the unsecured senior notes outstanding as of December 31, 2025 (dollars in thousands): | TOP: <t  
  Row: `12 Year Unsecured Senior Notes 2.450 % 2.524 % 850,000 October 1, 2033`
- **#236 (BXP `T048` `c:10-K_0001037540_000103754026000006:T048:R05:C16`):** PRE: font-family:'Arial',sans-serif;font-size:10pt;font-weight:400;line-height:120%;text-decoration:underline"> Table of Contents | TOP: <td s  
  Row: `Unsecured Senior Notes 5.750 % 5.842 % January 15, 2035 850,000 850,000`
- **#237 (BXP `T046` `c:10-K_0001037540_000103754026000006:T046:R17:C15`):** PRE: ated Market Capitalization and BXP’s Share of Debt to BXP’s Share of Market Capitalization (in thousands, except for percentages): | TOP: <td  
  Row: `BXP’s Share of Debt/BXP’s Share of Market Capitalization 57.99 %`
- **#238 (BXP `T104` `c:10-K_0001037540_000103754026000006:T104:R05:C03`):** PRE: true"> Contractual aggregate principal payments of mortgage notes payable at December 31, 2025 are as follows (in thousands): | TOP: Principal Payments</span  
  Row: `2029 184,311`
- **#239 (BXP `T104` `c:10-K_0001037540_000103754026000006:T104:R08:C03`):** PRE: true"> Contractual aggregate principal payments of mortgage notes payable at December 31, 2025 are as follows (in thousands): | TOP: Principal Payments</span  
  Row: `Total aggregate principal payments 4,298,063`
- **#240 (BXP `T051` `c:10-K_0001037540_000103754026000006:T051:R03:C03`):** PRE: t:24.75pt"> The following table lists the contractual aggregate principal payments of mortgage notes payable at December 31, 2025: | TOP: Principal Payments <span style="color:#000000;font-family:'Arial',sans-serif;font-size:8p  
  Row: `2026 $ 4,357`
- **#241 (PBF `IX_BS` `c:10-K_0001534504_000153450426000010:IX_BS:0030`):** PRE: e:10pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (in millions, except share and per share data) | TOP: December 31, 2025 <td c  
  Row: `Current operating lease liabilities 184.4 187.8`
- **#242 (PBF `IX_BS` `c:10-K_0001534504_000153450426000010:IX_BS:0065`):** PRE: e:10pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (in millions, except share and per share data) | TOP: December 31, 2025 <td c  
  Row: `Total liabilities and equity $ 13,019.9 $ 12,703.2`
- **#243 (PBF `IX_CF` `c:10-K_0001534504_000153450426000010:IX_CF:0063`):** PRE: New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (in millions) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `Deferred revenue ( 23.0 ) ( 20.3 ) 23.5`
- **#244 (PBF `IX_CF` `c:10-K_0001534504_000153450426000010:IX_CF:0035`):** PRE: New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (in millions) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `Insurance proceeds 360.6 — —`
- **#245 (PBF `T102` `c:10-K_0001534504_000153450426000010:T102:R05:C08`):** PRE:  id="f-1873" escape="true"> The table below summarizes the carrying value and fair value of debt as of December 31, 2025 and 2024. | TOP: <t  
  Row: `2030 7.875% Senior Notes (a) 500.0 481.3 500.0 490.0`
- **#246 (PBF `T053` `c:10-K_0001534504_000153450426000010:T053:R06:C05`):** PRE: "c-1" name="us-gaap:ScheduleOfDebtInstrumentsTextBlock" id="f-744" escape="true"> Debt outstanding consisted of the following: | TOP: <span style="color:#000000;font-family:'Times New Roman',serif;font-size:9pt;font-style:italic;font-weight:400;line  
  Row: `2,201.6 1,501.6`
- **#247 (PBF `T031` `c:10-K_0001534504_000153450426000010:T031:R06:C03`):** PRE: t:700;line-height:120%">Capitalization Our capital structure was comprised of the following as of December 31, 2025 (in millions): | TOP: December 31, 2025 <span style="c  
  Row: `Revolving Credit Facility 100.0`
- **#248 (PBF `T054` `c:10-K_0001534504_000153450426000010:T054:R06:C03`):** PRE: DebtTableTextBlock" id="f-824" escape="true"> Debt maturing in the next five years and thereafter is as follows (in millions): | TOP: Year Ending December 31, <span style="color:#000000;font-family:'Times New Roman',serif;font-size:9pt;font-style:italic;font-weigh  
  Row: `2030 1,300.0`
- **#249 (PBF `T033` `c:10-K_0001534504_000153450426000010:T033:R04:C08`):** PRE: ntractual obligations with PBFX as these related party transactions are eliminated upon consolidation of our financial statements. | TOP: <td c  
  Row: `Interest payments on credit facilities and debt 186.2 539.0 725.2`
- **#250 (PBF `T033` `c:10-K_0001534504_000153450426000010:T033:R09:C03`):** PRE: ntractual obligations with PBFX as these related party transactions are eliminated upon consolidation of our financial statements. | TOP: <td c  
  Row: `Pension and post-retirement obligations (e) 42.8 520.6 563.4`
- **#251 (AES `IX_BS` `c:10-K_0000874761_000087476126000063:IX_BS:0064`):** PRE: -family:'Arial',sans-serif;font-size:16pt;font-weight:400;line-height:120%">Consolidated Balance Sheets December 31, 2025 and 2024 | TOP: 2025 </  
  Row: `Non-recourse debt 21,681 20,626`
- **#252 (AES `IX_BS` `c:10-K_0000874761_000087476126000063:IX_BS:0063`):** PRE: -family:'Arial',sans-serif;font-size:16pt;font-weight:400;line-height:120%">Consolidated Balance Sheets December 31, 2025 and 2024 | TOP: 2025 </  
  Row: `Non-recourse debt 21,681 20,626`
- **#253 (AES `IX_CF` `c:10-K_0000874761_000087476126000063:IX_CF:0084`):** PRE: nt-size:16pt;font-weight:400;line-height:120%">Consolidated Statements of Cash Flows Years ended December 31, 2025, 2024, and 2023 | TOP: <td colspan="3" style="border-bottom:1pt solid #000000;padding:2px 1pt;text-align:c  
  Row: `Borrowings under the revolving credit facilities 3,865 6,806 7,103`
- **#254 (AES `IX_CF` `c:10-K_0000874761_000087476126000063:IX_CF:0060`):** PRE: nt-size:16pt;font-weight:400;line-height:120%">Consolidated Statements of Cash Flows Years ended December 31, 2025, 2024, and 2023 | TOP: <td colspan="3" style="border-bottom:1pt solid #000000;padding:2px 1pt;text-align:c  
  Row: `Acquisitions of business interests, net of cash and restricted cash acquired ( 108 ) ( 246 ) ( 542 )`
- **#255 (AES `T244` `c:10-K_0000874761_000087476126000063:T244:R03:C05`):** PRE:  shows a rollforward for outstanding supplier financing arrangements for the years ended December 31, 2025 and 2024 (in millions): | TOP: <sp  
  Row: `Invoices confirmed during the year 1,380 1,737`
- **#256 (AES `T232` `c:10-K_0000874761_000087476126000063:T232:R04:C14`):** PRE: f non-recourse debt at our subsidiaries, excluding amounts classified as held for sale, as of the periods indicated (in millions): | TOP: <td st  
  Row: `Bank loans 5.61 % 2026 - 2040 $ 5,746 $ 5,132`
- **#257 (AES `T244` `c:10-K_0000874761_000087476126000063:T244:R04:C05`):** PRE:  shows a rollforward for outstanding supplier financing arrangements for the years ended December 31, 2025 and 2024 (in millions): | TOP: <sp  
  Row: `Confirmed invoices paid during the year ( 1,681 ) ( 1,794 )`
- **#258 (AES `T241` `c:10-K_0000874761_000087476126000063:T241:R03:C03`):** PRE: following table summarizes the principal amounts due under our recourse debt for the next five years and thereafter (in millions): | TOP: December 31, <span style="color:#000000;font-family:'Arial',sans-serif;font-size:7pt;font-weight:700;line-he  
  Row: `2027 300`
- **#259 (AES `T241` `c:10-K_0000874761_000087476126000063:T241:R07:C03`):** PRE: following table summarizes the principal amounts due under our recourse debt for the next five years and thereafter (in millions): | TOP: December 31, <span style="color:#000000;font-family:'Arial',sans-serif;font-size:7pt;font-weight:700;line-he  
  Row: `Thereafter 3,250`
- **#260 (AES `T241` `c:10-K_0000874761_000087476126000063:T241:R02:C03`):** PRE: following table summarizes the principal amounts due under our recourse debt for the next five years and thereafter (in millions): | TOP: December 31, <span style="color:#000000;font-family:'Arial',sans-serif;font-size:7pt;font-weight:700;line-he  
  Row: `2026 $ 879`
- **#261 (GTN `IX_BS` `c:10-K_0000043196_000143774926005803:IX_BS:0055`):** PRE: gin: 0pt; text-align: center;"> CONSOLIDATED BALANCE SHEETS (in millions, except for share data) | TOP: <td colspan="6" style="text-align: center; font-family: "Times New Roman", Times, serif; font-size: 10pt; margin-left: 0pt; border  
  Row: `Current portion of long-term debt 2 20`
- **#262 (GTN `IX_BS` `c:10-K_0000043196_000143774926005803:IX_BS:0056`):** PRE: gin: 0pt; text-align: center;"> CONSOLIDATED BALANCE SHEETS (in millions, except for share data) | TOP: <td colspan="6" style="text-align: center; font-family: "Times New Roman", Times, serif; font-size: 10pt; margin-left: 0pt; border  
  Row: `Current portion of long-term debt 2 20`
- **#263 (GTN `IX_CF` `c:10-K_0000043196_000143774926005803:IX_CF:0016`):** PRE: font-size: 10pt; margin: 0pt; text-align: center;"> CONSOLIDATED STATEMENTS OF CASH FLOWS (in millions) | TOP: <td colspan="10" style="text-align: center; font-family: "Times New Roman", Times, serif; font-size: 10pt; margin-left: 0pt; borde  
  Row: `Stock-based compensation 22 22 20`
- **#264 (GTN `IX_CF` `c:10-K_0000043196_000143774926005803:IX_CF:0063`):** PRE: font-size: 10pt; margin: 0pt; text-align: center;"> CONSOLIDATED STATEMENTS OF CASH FLOWS (in millions) | TOP: <td colspan="10" style="text-align: center; font-family: "Times New Roman", Times, serif; font-size: 10pt; margin-left: 0pt; borde  
  Row: `Employee compensation, benefits and pension costs ( 7 ) 1 12`
- **#265 (GTN `T074` `c:10-K_0000043196_000143774926005803:T074:R15:C01`):** PRE: verage Ratio, First Lien Leverage Ratio and Secured Leverage Ratio, as each is defined in our Senior Credit Agreement (Unaudited): | TOP: <p style="font  
  Row: `Payments for program broadcast rights (56 )`
- **#266 (GTN `T072` `c:10-K_0000043196_000143774926005803:T072:R03:C03`):** PRE: in-left: 0pt; border-bottom: 3px double rgb(0, 0, 0); text-align: right;">(40 ) | TOP: <td colspan="6" style="text-align: center; font-family: "Times New Roman", Times, serif; font-size: 10pt; margin-left: 0pt; border  
  Row: `Long-term debt, including current portion, less deferred financing costs $ 5,744 $ 5,621`
- **#267 (GTN `T074` `c:10-K_0000043196_000143774926005803:T074:R24:C01`):** PRE: verage Ratio, First Lien Leverage Ratio and Secured Leverage Ratio, as each is defined in our Senior Credit Agreement (Unaudited): | TOP: <p style="font  
  Row: `Less: Cash (368 )`
- **#268 (GTN `T126` `c:10-K_0000043196_000143774926005803:T126:R10:C10`):** PRE: 2025, the aggregate minimum principal maturities of our long-term debt were as follows (in millions): | TOP: <td colspan="30" style="text-align: center; font-family: "Times New Roman", Times, serif; font-size: 10pt; margin-left:  
  Row: `Total $ 749 $ 2 $ 1,125 $ 790 $ 1,219 $ 1,150 $ 775 $ 5,810`
- **#269 (GTN `T126` `c:10-K_0000043196_000143774926005803:T126:R09:C19`):** PRE: 2025, the aggregate minimum principal maturities of our long-term debt were as follows (in millions): | TOP: <td colspan="30" style="text-align: center; font-family: "Times New Roman", Times, serif; font-size: 10pt; margin-left:  
  Row: `Thereafter - - - - 1,219 1,150 775 3,144`
- **#270 (GTN `T126` `c:10-K_0000043196_000143774926005803:T126:R09:C16`):** PRE: 2025, the aggregate minimum principal maturities of our long-term debt were as follows (in millions): | TOP: <td colspan="30" style="text-align: center; font-family: "Times New Roman", Times, serif; font-size: 10pt; margin-left:  
  Row: `Thereafter - - - - 1,219 1,150 775 3,144`
- **#271 (TDG `IX_BS` `c:10-K_0001260221_000126022126000077:IX_BS:0001`):** PRE: rif;font-size:10pt;font-weight:700;line-height:120%">AS OF SEPTEMBER 30, 2026 AND 2025 (Amounts in millions, except share amounts) | TOP: 2026 <td colspan="3" style  
  Row: `Cash and cash equivalents $ 2,279 $ 2,808`
- **#272 (TDG `IX_BS` `c:10-K_0001260221_000126022126000077:IX_BS:0022`):** PRE: rif;font-size:10pt;font-weight:700;line-height:120%">AS OF SEPTEMBER 30, 2026 AND 2025 (Amounts in millions, except share amounts) | TOP: 2026 <td colspan="3" style  
  Row: `TOTAL ASSETS $ 28,014 $ 22,909`
- **#273 (TDG `IX_CF` `c:10-K_0001260221_000126022126000077:IX_CF:0011`):** PRE: div> CONSOLIDATED STATEMENTS OF CASH FLOWS (Amounts in millions) | TOP: <td colspan="15" style="padding:1.5pt 1p  
  Row: `Amortization of debt issuance costs, original issue discount and premium 47 38 40`
- **#274 (TDG `IX_CF` `c:10-K_0001260221_000126022126000077:IX_CF:0033`):** PRE: div> CONSOLIDATED STATEMENTS OF CASH FLOWS (Amounts in millions) | TOP: <td colspan="15" style="padding:1.5pt 1p  
  Row: `Income taxes receivable ( 5 ) ( 94 ) ( 62 )`
- **#275 (TDG `T079` `c:10-K_0001260221_000126022126000077:T079:R05:C08`):** PRE: tify"> The Company’s debt consists of the following (in millions): | TOP: <td sty  
  Row: `6.750 % secured notes due 2028 (“2028 Secured Notes”) 269 ( 1 ) ( 1 ) 267`
- **#276 (TDG `T079` `c:10-K_0001260221_000126022126000077:T079:R09:C03`):** PRE: tify"> The Company’s debt consists of the following (in millions): | TOP: <td sty  
  Row: `6.875 % secured notes due 2030 (“2030 Secured Notes”) 1,450 ( 8 ) — 1,442`
- **#277 (TDG `T079` `c:10-K_0001260221_000126022126000077:T079:R12:C08`):** PRE: tify"> The Company’s debt consists of the following (in millions): | TOP: <td sty  
  Row: `6.000 % secured notes due 2033 (“2033 Secured Notes”) 1,500 ( 11 ) — 1,489`
- **#278 (TDG `T082` `c:10-K_0001260221_000126022126000077:T082:R02:C03`):** PRE: ding finance lease obligations) are as follows (in millions), refer to Note 17, “Leases,” for future maturities of finance leases: | TOP: Fiscal Years Ended September 30, <td colspan="3" style="background-color:#cceeff;padding:1.5pt 1pt;text-align:left;vertical-a  
  Row: `2027 $ 136`
- **#279 (TDG `T031` `c:10-K_0001260221_000126022126000077:T031:R06:C05`):** PRE: le summarizes the Company’s cash requirements from all significant contractual obligations as of September 30, 2026 (in millions): | TOP: <td st  
  Row: `Scheduled interest payments (3) 12,005 2,266 4,253 3,309 2,177`
- **#280 (TDG `T031` `c:10-K_0001260221_000126022126000077:T031:R09:C05`):** PRE: le summarizes the Company’s cash requirements from all significant contractual obligations as of September 30, 2026 (in millions): | TOP: <td st  
  Row: `Operating leases 121 27 38 21 35`
- **#281 (IHRT `IX_BS` `c:10-K_0001400891_000162828026013221:IX_BS:0002`):** PRE: ew Roman',serif;font-size:12pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS OF IHEARTMEDIA, INC. AND SUBSIDIARIES | TOP: (In thousands, except share and per share data) <td  
  Row: `Cash and cash equivalents $ 270,921 $ 259,580`
- **#282 (IHRT `IX_BS` `c:10-K_0001400891_000162828026013221:IX_BS:0021`):** PRE: ew Roman',serif;font-size:12pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS OF IHEARTMEDIA, INC. AND SUBSIDIARIES | TOP: (In thousands, except share and per share data) <td  
  Row: `Operating lease right-of-use assets 625,788 668,165`
- **#283 (IHRT `IX_CF` `c:10-K_0001400891_000162828026013221:IX_CF:0092`):** PRE: serif;font-size:11pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS OF IHEARTMEDIA, INC. AND SUBSIDIARIES | TOP: <span style="color:#000000;font-family:'T  
  Row: `Dividends and other payments to noncontrolling interests ( 1,639 ) ( 4,555 ) ( 2,533 )`
- **#284 (IHRT `IX_CF` `c:10-K_0001400891_000162828026013221:IX_CF:0108`):** PRE: serif;font-size:11pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS OF IHEARTMEDIA, INC. AND SUBSIDIARIES | TOP: <span style="color:#000000;font-family:'T  
  Row: `Cash paid during the year for interest $ 361,175 $ 427,467 $ 392,687`
- **#285 (IHRT `T019` `c:10-K_0001400891_000162828026013221:T019:R18:C03`):** PRE: r/> As of December 31, 2025 and 2024, we had the following debt outstanding: | TOP: (In thousands) <td colspan="9" style="padding:2px  
  Row: `Total Debt $ 5,053,091 $ 5,071,469`
- **#286 (IHRT `T040` `c:10-K_0001400891_000162828026013221:T040:R15:C03`):** PRE: heduleOfDebtTableTextBlock" id="f-867" continuedAt="f-867-1" escape="true"> Long-term debt outstanding consisted of the following: | TOP: (In thousands) <td colspan="3" style="padding:2px 1p  
  Row: `Long-term debt fees ( 7,220 ) ( 8,974 )`
- **#287 (IHRT `T019` `c:10-K_0001400891_000162828026013221:T019:R17:C03`):** PRE: r/> As of December 31, 2025 and 2024, we had the following debt outstanding: | TOP: (In thousands) <td colspan="9" style="padding:2px  
  Row: `Debt Premium (3) 242,151 289,752`
- **#288 (IHRT `T041` `c:10-K_0001400891_000162828026013221:T041:R05:C03`):** PRE: TermDebtTableTextBlock" id="f-1038" escape="true"> Future maturities of long-term debt at December 31, 2025 are as follows: | TOP: (in thousands) <td colspan="3" style="background-color:#cceeff;padding:2px 1pt;text-align:left;vertical-  
  Row: `2029 2,777,540`
- **#289 (IHRT `T041` `c:10-K_0001400891_000162828026013221:T041:R07:C03`):** PRE: TermDebtTableTextBlock" id="f-1038" escape="true"> Future maturities of long-term debt at December 31, 2025 are as follows: | TOP: (in thousands) <td colspan="3" style="background-color:#cceeff;padding:2px 1pt;text-align:left;vertical-  
  Row: `Thereafter 180,771`
- **#290 (IHRT `T041` `c:10-K_0001400891_000162828026013221:T041:R02:C03`):** PRE: TermDebtTableTextBlock" id="f-1038" escape="true"> Future maturities of long-term debt at December 31, 2025 are as follows: | TOP: (in thousands) <td colspan="3" style="background-color:#cceeff;padding:2px 1pt;text-align:left;vertical-  
  Row: `2026 $ 73,429`
- **#291 (OI `IX_BS` `c:10-K_0000812074_000110465926014319:IX_BS:0041`):** PRE: vXfNjzPETU2yaBwqZhRnMA_2_0"> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `2023 ​ ​ 5,218 ​ ​ 3,949 ​ ​ 9,167 ​ ​ 502 ​ ​ 9,669 ​`
- **#292 (OI `IX_BS` `c:10-K_0000812074_000110465926014319:IX_BS:0002`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `Cash and cash equivalents ​ $ 759 ​ $ 734 ​`
- **#293 (OI `IX_CF` `c:10-K_0000812074_000110465926014319:IX_CF:0050`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `Cash provided by operating activities ​ 600 ​ 489 ​ 818 ​`
- **#294 (OI `IX_CF` `c:10-K_0000812074_000110465926014319:IX_CF:0026`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `Pension settlement and curtailment charges ​ ​ 5 ​ ​ 5 ​ ​ 19 ​`
- **#295 (OI `T105` `c:10-K_0000812074_000110465926014319:T105:R07:C06`):** PRE: _2025_VdfdevthkUeHozpiTMOqgQ" name="oi:ScheduleOfDebtInstrumentFairValueTextBlock" id="Tb_FVdtr6UuGkqChINpaD8WMg" escape="true"> ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `4.750 %, due 2030 ​ ​ 400 ​ ​ 96.86 ​ ​ 387 ​`
- **#296 (OI `T104` `c:10-K_0000812074_000110465926014319:T104:R23:C06`):** PRE: p> ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `Total long-term debt ​ 4,903 ​ 4,859 ​`
- **#297 (OI `T104` `c:10-K_0000812074_000110465926014319:T104:R15:C03`):** PRE: p> ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `6.625 %, due 2027 ​ ​ 610 ​ ​ 609 ​`
- **#298 (OI `T105` `c:10-K_0000812074_000110465926014319:T105:R04:C06`):** PRE: _2025_VdfdevthkUeHozpiTMOqgQ" name="oi:ScheduleOfDebtInstrumentFairValueTextBlock" id="Tb_FVdtr6UuGkqChINpaD8WMg" escape="true"> ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `6.625 %, due 2027 ​ $ 612 ​ 100.16 ​ $ 613 ​`
- **#299 (OI `T105` `c:10-K_0000812074_000110465926014319:T105:R08:C09`):** PRE: _2025_VdfdevthkUeHozpiTMOqgQ" name="oi:ScheduleOfDebtInstrumentFairValueTextBlock" id="Tb_FVdtr6UuGkqChINpaD8WMg" escape="true"> ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `7.250 %, due 2031 ​ ​ 690 ​ ​ 102.20 ​ ​ 705 ​`
- **#300 (OI `T104` `c:10-K_0000812074_000110465926014319:T104:R20:C03`):** PRE: p> ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:bre  
  Row: `7.375 %, due 2032 ​ ​ 297 ​ ​ 296 ​`
