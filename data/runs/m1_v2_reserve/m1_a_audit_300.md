# M1-A Prospective Gold Audit Sheet (`reserve_v2_30.json`, N = 300)

- **Frozen Commit (`m1-freeze-v2`):** `0e7e5c78daab1253ad4e0a4e5b004c66e0f4617b`
- **Deterministic PRNG Seed:** `0x0e7e5c78daab1253` (`1044373837731009107`)
- **Reserve Split SHA-256:** `24eb8de9135ead9a6312c712ae7bec2e24fee6e021f8b4240686ae7cb81dfafa`
- **Total Sampled Cells:** `300` (10 per issuer: 2 A-BS, 2 A-CF, 3 B-FAC, 3 B-MAT)
- **Pass Bar (`docs/M1_V2_PREREG.md` §3):** Exact match on `(decimal_value, scale_exp, unit, period, row/col headers)` `>= 95.0%` (`>= 285 / 300`), `0` silent column-shift corruptions.

---

## FOXA — Fox Corp (`0001628280-26-053960`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 001 | A-BS | A | `IX_BS` | `22,482` | `22482` | `6` | `USD` | `INSTANT/2026-06-30` | Statement [Table] > Statement [Line Items] > LIABILITIES AND EQUITY > Total liabilities and equity | Consolidated Balance Sheet > 2026-06-30 | - | `OK` | [ ] |
| 002 | A-BS | A | `IX_BS` | `22,482` | `22482` | `6` | `USD` | `INSTANT/2026-06-30` | Statement [Table] > Statement [Line Items] > ASSETS > Total assets | Consolidated Balance Sheet > 2026-06-30 | - | `OK` | [ ] |
| 003 | A-CF | A | `IX_CF` | `208` | `208` | `6` | `USD` | `DURATION/2026-06-30` | FINANCING ACTIVITIES > Purchase of noncontrolling interest | Consolidated Statement of Cash Flows > 2025-07-01 to 2026-06-30 | - | `OK` | [ ] |
| 004 | A-CF | A | `IX_CF` | `1,232` | `1232` | `6` | `USD` | `DURATION/2024-06-30` | FINANCING ACTIVITIES > Borrowings | Consolidated Statement of Cash Flows > 2023-07-01 to 2024-06-30 | - | `OK` | [ ] |
| 005 | B-FAC | B | `T086` | `2,000` | `2000` | `6` | `USD` | `INSTANT/2026-06-30` | Item 8 - Debt Footnote > 4.709 % senior notes due 2029 | Outstanding as of June 30, > 2026 > (in millions) | - | `OK` | [ ] |
| 006 | B-FAC | B | `T086` | `600` | `600` | `6` | `USD` | `INSTANT/2026-06-30` | Item 8 - Debt Footnote > 3.500 % senior notes due 2030 | Outstanding as of June 30, > 2026 > (in millions) | - | `OK` | [ ] |
| 007 | B-FAC | B | `T086` | `1,250` | `1250` | `6` | `USD` | `INSTANT/2026-06-30` | Item 8 - Debt Footnote > 6.500 % senior notes due 2033 | Outstanding as of June 30, > 2026 > (in millions) | - | `OK` | [ ] |
| 008 | B-FAC* | B | `T086` | `6,602` | `6602` | `6` | `USD` | `INSTANT/2025-06-30` | Item 8 - Debt Footnote > Total borrowings | Outstanding as of June 30, > 2025 > (in millions) | - | `OK` | [ ] |
| 009 | B-FAC* | B | `T086` | `6,650` | `6650` | `6` | `USD` | `INSTANT/2026-06-30` | Item 8 - Debt Footnote > Total public debt | Outstanding as of June 30, > 2026 > (in millions) | - | `OK` | [ ] |
| 010 | B-FAC* | B | `T086` | `2,000` | `2000` | `6` | `USD` | `INSTANT/2025-06-30` | Item 8 - Debt Footnote > 4.709 % senior notes due 2029 | Outstanding as of June 30, > 2025 > (in millions) | - | `OK` | [ ] |
## BYD — BOYD GAMING CORP (`0001437749-26-004908`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 011 | A-BS | A | `IX_BS` | `651,751` | `651751` | `3` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > Operating lease liabilities, net of current portion | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 012 | A-BS | A | `IX_BS` | `&#8212;` | `0` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > Current maturities of long-term debt | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 013 | A-CF | A | `IX_CF` | `166,682` | `166682` | `3` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > Supplemental Disclosure of Cash Flow Information > Cash paid for interest, net of amounts capitalized | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 014 | A-CF | A | `IX_CF` | `173,177` | `173177` | `3` | `USD` | `DURATION/2024-12-31` | Statement [Table] > Statement [Line Items] > Supplemental Disclosure of Cash Flow Information > Cash paid for interest, net of amounts capitalized | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 015 | B-FAC | B | `T031` | `254.0` | `254.0` | `6` | `USD` | `DURATION/2024-12-31` | Item 7 - Liquidity and Capital Resources > Cash flows from financing activities > Net (payments) borrowings under credit facility | Year Ended December 31, > 2024 | - | `OK` | [ ] |
| 016 | B-FAC | B | `T033` | `135.0` | `135.0` | `6` | `USD` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > Revolving Credit Facility | December 31, > 2025 | - | `OK` | [ ] |
| 017 | B-FAC | B | `T074` | `996,104` | `996104` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > 4.750% senior notes due 2027 | December 31, 2025 > Long-Term > Debt, Net | - | `OK` | [ ] |
| 018 | B-MAT | B | `T077` | `1,160,700` | `1160700` | `3` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > 2027 | Total | - | `OK` | [ ] |
| 019 | B-MAT | B | `T038` | `160.7` | `160.7` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 7 - Liquidity and Capital Resources > Credit facility | Year Ending December 31, > Total | - | `OK` | [ ] |
| 020 | B-MAT | B | `T038` | `900.0` | `900.0` | `6` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 7 - Liquidity and Capital Resources > Total long-term debt | Year Ending December 31, > Thereafter | - | `OK` | [ ] |
## BAX — BAXTER INTERNATIONAL INC (`0001628280-26-007733`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 021 | A-BS | A | `IX_BS` | `13,953` | `13953` | `6` | `USD` | `INSTANT/2025-12-31` | Current liabilities: > Total liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 022 | A-BS | A | `IX_BS` | `18,758` | `18758` | `6` | `USD` | `INSTANT/2024-12-31` | Current liabilities: > Total liabilities | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 023 | A-CF | A | `IX_CF` | `38` | `38` | `6` | `USD` | `DURATION/2023-12-31` | Cash flows from operations > Adjustments to reconcile net income (loss) to cash flows from operations: > Changes in balance sheet items: > Accounts receivable, net | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 024 | A-CF | A | `IX_CF` | `35` | `35` | `6` | `USD` | `DURATION/2024-12-31` | Cash flows from operations > Adjustments to reconcile net income (loss) to cash flows from operations: > Changes in balance sheet items: > Accounts receivable, net | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 025 | B-MAT | B | `T047` | `1,246` | `1246` | `6` | `USD` | `INSTANT/2025` | Item 8 - Debt Footnote > 2.272 % notes due 2028 | 2025 1 | - | `OK` | [ ] |
| 026 | B-MAT | B | `T047` | `300` | `300` | `6` | `USD` | `INSTANT/2024` | Item 8 - Debt Footnote > Commercial paper | 2024 1 | - | `OK` | [ ] |
| 027 | B-MAT | B | `T047` | `1.4` | `1.4` | `0` | `PERCENT` | `UNKNOWN/None` | Item 8 - Debt Footnote > 1.3 % notes due 2029 | Effective interest rate as of December 31,20251 | - | `UNKNOWN_PERIOD` | [ ] |
| 028 | B-MAT* | B | `T047` | `695` | `695` | `6` | `USD` | `INSTANT/2025` | Item 8 - Debt Footnote > 4.9 % notes due 2030 | 2025 1 | - | `OK` | [ ] |
| 029 | B-MAT* | B | `T047` | `6` | `6` | `6` | `USD` | `INSTANT/2025` | Item 8 - Debt Footnote > 3.65 % notes due 2042 | 2025 1 | - | `OK` | [ ] |
| 030 | B-MAT* | B | `T047` | `1,826` | `1826` | `6` | `USD` | `INSTANT/2024` | Item 8 - Debt Footnote > Delayed draw term loan due 2025 | 2024 1 | - | `OK` | [ ] |
## MGM — MGM Resorts International (`0000789570-26-000018`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 031 | A-BS | A | `IX_BS` | `38,097,468` | `38097468` | `3` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND STOCKHOLDERS’ EQUITY > Current liabilities > Total liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 032 | A-BS | A | `IX_BS` | `71,845` | `71845` | `3` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND STOCKHOLDERS’ EQUITY > Current liabilities > Accrued interest on long-term debt | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 033 | A-CF | A | `IX_CF` | `32,237` | `-32237` | `3` | `USD` | `DURATION/2024-12-31` | Statement [Table] > Statement [Line Items] > Cash flows from operating activities > Adjustments to reconcile net income to net cash provided by operating activities: > Other investment losses | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 034 | A-CF | A | `IX_CF` | `370,513` | `-370513` | `3` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > Cash flows from operating activities > Adjustments to reconcile net income to net cash provided by operating activities: > Property transactions, net | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 035 | B-FAC | B | `T057` | `400,000` | `400000` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > 4.625 % senior notes, due 2026 | December 31, > 2024 > (In thousands) | - | `OK` | [ ] |
| 036 | B-FAC | B | `T057` | `850,000` | `850000` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > 6.125 % senior notes, due 2029 | December 31, > 2024 > (In thousands) | - | `OK` | [ ] |
| 037 | B-FAC | B | `T057` | `552` | `552` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > 7 % debentures, due 2036 | December 31, > 2024 > (In thousands) | - | `OK` | [ ] |
| 038 | B-MAT | B | `T059` | `834,775` | `834775` | `3` | `USD` | `MATURITY_BUCKET/2030` | Item 8 - Debt Footnote > 2030 | (In thousands) | - | `OK` | [ ] |
| 039 | B-MAT | B | `T059` | `1,150,000` | `1150000` | `3` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | (In thousands) | - | `OK` | [ ] |
| 040 | B-MAT | B | `T059` | `750,000` | `750000` | `3` | `USD` | `MATURITY_BUCKET/2028` | Item 8 - Debt Footnote > 2028 | (In thousands) | - | `OK` | [ ] |
## HIW — HIGHWOODS PROPERTIES, INC. (`0000921082-26-000005`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 041 | A-BS | A | `IX_BS` | `3,598,110` | `3598110` | `3` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > Liabilities, Noncontrolling Interests in the Operating Partnership and Equity/Liabilities, Redeemable Operating Partnership Units and Capital: > Total Liabilities | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 042 | A-BS | A | `IX_BS` | `6,029,355` | `6029355` | `3` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > Liabilities, Noncontrolling Interests in the Operating Partnership and Equity/Liabilities, Redeemable Operating Partnership Units and Capital: > Equity/Capital: > Total Liabilities, Noncontrolling Interests in the Operating Partnership and Equity/Total Liabilities, Redeemable Operating Partnership Units and Capital | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 043 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `3` | `USD` | `DURATION/2025-12-31` | Statement [Table] > Statement [Line Items] > Financing activities: > Contributions from noncontrolling interests in consolidated affiliates | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 044 | A-CF | A | `IX_CF` | `8,104` | `8104` | `3` | `USD` | `DURATION/2025-12-31` | Statement [Table] > Statement [Line Items] > Investing activities: > Distributions of capital from unconsolidated affiliates | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 045 | B-FAC | B | `T017` | `4.271` | `4.271` | `0` | `PERCENT` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Notes due March 2028 | Effective Interest Rate (1) | - | `UNKNOWN_PERIOD` | [ ] |
| 046 | B-FAC | B | `T053` | `200,000` | `200000` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Unsecured indebtedness > Variable rate term loan due 2029 | December 31, > 2025 | (16) | `OK` | [ ] |
| 047 | B-FAC | B | `T053` | `399,048` | `399048` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Unsecured indebtedness > 2.600% (2.645% effective rate) notes due 2031 | December 31, > 2024 | (11) | `OK` | [ ] |
| 048 | B-MAT | B | `T018` | `82,431` | `82431` | `3` | `USD` | `INSTANT/2029-12-31` | Item 7 - Liquidity and Capital Resources > Interest payments | Amounts due during the years ending December 31, > 2029 | - | `OK` | [ ] |
| 049 | B-MAT | B | `T018` | `15,181` | `15181` | `3` | `USD` | `INSTANT/2026-12-31` | Item 7 - Liquidity and Capital Resources > Other Commitments > Advances to unconsolidated affiliates | Amounts due during the years ending December 31, > 2026 | (3) | `OK` | [ ] |
| 050 | B-MAT | B | `T015` | `11,850` | `11850` | `3` | `USD` | `DURATION/2023-12-31` | Item 7 - Liquidity and Capital Resources > Total Cash Flows | Year Ended December 31, > 2023 | - | `OK` | [ ] |
## RLJ — RLJ Lodging Trust (`0001511337-26-000007`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 051 | A-BS | A | `IX_BS` | `119,102` | `119102` | `3` | `USD` | `INSTANT/2024-12-31` | Liabilities and Equity > Lease liabilities | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 052 | A-BS | A | `IX_BS` | `23,516` | `23516` | `3` | `USD` | `INSTANT/2024-12-31` | Assets > Restricted cash reserves | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 053 | A-CF | A | `IX_CF` | `459` | `459` | `3` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities > Adjustments to reconcile net income to cash flow provided by operating activities: > Equity in loss (income) from unconsolidated joint ventures | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 054 | A-CF | A | `IX_CF` | `4,240` | `-4240` | `3` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities > Adjustments to reconcile net income to cash flow provided by operating activities: > Changes in assets and liabilities: > Prepaid expense and other assets | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 055 | B-FAC | B | `T046` | `85,000` | `85000` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Mortgage loan | Carrying Value at > December 31, 2025 | (1) | `OK` | [ ] |
| 056 | B-FAC | B | `T046` | `207,472` | `207472` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Total / subtotal (unlabeled row 11) | Carrying Value at > December 31, 2024 | - | `OK` | [ ] |
| 057 | B-FAC | B | `T050` | `996,401` | `996401` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Senior Notes, net | December 31, 2025 > Carrying Value | - | `OK` | [ ] |
| 058 | B-MAT | B | `T048` | `879,750` | `879750` | `3` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | col_3 | - | `WEAK_HEADER` | [ ] |
| 059 | B-MAT | B | `T048` | `2,204,750` | `2204750` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Total | col_3 | (1) | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 060 | B-MAT | B | `T048` | `500,000` | `500000` | `3` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > 2027 | col_3 | - | `WEAK_HEADER` | [ ] |
## UAL — United Airlines Holdings, Inc. (`0000100517-26-000023`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 061 | A-BS | A | `IX_BS` | `74,083` | `74083` | `6` | `USD` | `INSTANT/2024-12-31` | ASSETS > Total assets | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 062 | A-BS | A | `IX_BS` | `4,510` | `4510` | `6` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND STOCKHOLDERS' EQUITY > Long-term obligations under operating leases | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 063 | A-CF | A | `IX_CF` | `199` | `-199` | `6` | `USD` | `DURATION/2024-12-31` | Operating Activities: > Adjustments to reconcile net income to net cash provided by (used in) operating activities - > Unrealized (gains) losses on investments | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 064 | A-CF | A | `IX_CF` | `857` | `857` | `6` | `USD` | `DURATION/2024-12-31` | Operating Activities: > Adjustments to reconcile net income to net cash provided by (used in) operating activities - > Changes in operating assets and liabilities - > Increase (decrease) in advance ticket sales | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 065 | B-FAC | B | `T082` | `295` | `295` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Other secured debt | At December 31, > 2024 | - | `OK` | [ ] |
| 066 | B-FAC | B | `T082` | `2,061` | `2061` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > 2024 Term Loans | At December 31, > 2025 | (b) | `OK` | [ ] |
| 067 | B-FAC | B | `T082` | `21,680` | `21680` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Unsecured > Long-term debt, net | At December 31, > 2024 | - | `OK` | [ ] |
| 068 | B-MAT | B | `T035` | `0.3` | `0.3` | `9` | `USD` | `INSTANT/2026` | Item 7 - Liquidity and Capital Resources > Postretirement benefit payments and pension funding | 2026 | (e) | `OK` | [ ] |
| 069 | B-MAT | B | `T035` | `40.2` | `40.2` | `9` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 7 - Liquidity and Capital Resources > Total | After 2030 | - | `OK` | [ ] |
| 070 | B-MAT | B | `T035` | `14.0` | `14.0` | `9` | `USD` | `INSTANT/2027` | Item 7 - Liquidity and Capital Resources > Total | 2027 | - | `OK` | [ ] |
## EHC — Encompass Health Corp (`0000785161-26-000081`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 071 | A-BS | A | `IX_BS` | `43.6` | `43.6` | `6` | `USD` | `INSTANT/2025-12-31` | Liabilities and Shareholders’ Equity > Current liabilities: > Current portion of long-term debt | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 072 | A-BS | A | `IX_BS` | `189.7` | `189.7` | `6` | `USD` | `INSTANT/2024-12-31` | Liabilities and Shareholders’ Equity > Long-term operating lease liabilities | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 073 | A-CF | A | `IX_CF` | `50.6` | `50.6` | `6` | `USD` | `DURATION/2023-12-31` | Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities — > Stock-based compensation | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 074 | A-CF | A | `IX_CF` | `147.7` | `147.7` | `6` | `USD` | `DURATION/2023-12-31` | Supplemental cash flow information: > Interest | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 075 | B-FAC | B | `T089` | `99.8` | `99.8` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Bonds payable— > 5.75 % Senior Notes due 2025 | As of December 31, > 2024 | - | `OK` | [ ] |
| 076 | B-FAC | B | `T095` | `93.6` | `93.6` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Other notes payable | As of December 31, > 2025 | - | `OK` | [ ] |
| 077 | B-FAC | B | `T103` | `20.0` | `20.0` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Advances under revolving credit facility | As of December 31, 2024 > Carrying Amount | - | `OK` | [ ] |
| 078 | B-MAT | B | `T093` | `101.583` | `101.583` | `0` | `PERCENT` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | Redemption Price* | - | `OK` | [ ] |
| 079 | B-MAT | B | `T090` | `44.7` | `44.7` | `6` | `USD` | `MATURITY_BUCKET/2029` | Item 8 - Debt Footnote > 2029 | Face Amount | - | `OK` | [ ] |
| 080 | B-MAT | B | `T094` | `102.313` | `102.313` | `0` | `PERCENT` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | Redemption Price* | - | `OK` | [ ] |
## CCI — CROWN CASTLE INC. (`0001051470-26-000016`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 081 | A-BS | A | `IX_BS` | `99` | `99` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > ASSETS > Cash and cash equivalents | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 082 | A-BS | A | `IX_BS` | `2,783` | `2783` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES AND EQUITY (DEFICIT) > Current maturities of debt and other obligations | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 083 | A-CF | A | `IX_CF` | `4` | `4` | `6` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities: > Adjustments to reconcile net income (loss) to net cash provided by (used for) operating activities: > Deferred income tax (benefit) provision | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 084 | A-CF | A | `IX_CF` | `19` | `-19` | `6` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities: > Changes in assets and liabilities, excluding the effects of acquisitions: > Increase (decrease) in accounts payable | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 085 | B-FAC | B | `T047` | `993` | `993` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > 2.100% Senior Notes | Outstanding Balance as of December 31, > 2025 | - | `OK` | [ ] |
| 086 | B-FAC | B | `T047` | `22,303` | `22303` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Total unsecured debt | Outstanding Balance as of December 31, > 2024 | - | `OK` | [ ] |
| 087 | B-FAC | B | `T047` | `748` | `748` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > 2.900% Senior Notes | Outstanding Balance as of December 31, > 2025 | - | `OK` | [ ] |
| 088 | B-MAT | B | `T016` | `2,634` | `2634` | `6` | `USD` | `INSTANT/2028-12-31` | Item 7 - Liquidity and Capital Resources > Debt and other long-term obligations | Years Ending December 31, > 2028 | (a) | `OK` | [ ] |
| 089 | B-MAT | B | `T049` | `24,337` | `24337` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Scheduled principal payments and final maturities | Total Debt and Other Obligations Outstanding | - | `OK` | [ ] |
| 090 | B-MAT | B | `T016` | `523` | `523` | `6` | `USD` | `INSTANT/2027-12-31` | Item 7 - Liquidity and Capital Resources > Lease obligations | Years Ending December 31, > 2027 | (d) | `OK` | [ ] |
## CAR — AVIS BUDGET GROUP, INC. (`0000723612-26-000012`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 091 | A-BS | A | `IX_BS` | `31,257` | `31257` | `6` | `USD` | `INSTANT/2025-12-31` | Liabilities, redeemable non-controlling interests and stockholders’ equity > Total liabilities, redeemable non-controlling interests and stockholders’ equity | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 092 | A-BS | A | `IX_BS` | `3,453` | `3453` | `6` | `USD` | `INSTANT/2024-12-31` | Liabilities, redeemable non-controlling interests and stockholders’ equity > Liabilities under vehicle programs: > Debt | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 093 | A-CF | A | `IX_CF` | `24,714` | `24714` | `6` | `USD` | `DURATION/2025-12-31` | Financing activities > Vehicle programs: > Payments on borrowings | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 094 | A-CF | A | `IX_CF` | `52` | `52` | `6` | `USD` | `DURATION/2025-12-31` | Operating activities > Adjustments to reconcile net income (loss) to net cash provided by operating activities: > Amortization of debt financing fees | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 095 | B-FAC | B | `T098` | `52` | `52` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > February 2024 | Amount Issued | - | `UNKNOWN_PERIOD` | [ ] |
| 096 | B-FAC | B | `T098` | `88` | `88` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > December 2024 | Amount Issued | (b) | `UNKNOWN_PERIOD` | [ ] |
| 097 | B-FAC | B | `T098` | `75` | `75` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > January 2025 | Amount Issued | (a) | `UNKNOWN_PERIOD` | [ ] |
| 098 | B-MAT | B | `T095` | `24` | `24` | `6` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | Amount | (a) | `OK` | [ ] |
| 099 | B-MAT | B | `T095` | `668` | `668` | `6` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > 2027 | Amount | - | `OK` | [ ] |
| 100 | B-MAT | B | `T095` | `1,322` | `1322` | `6` | `USD` | `MATURITY_BUCKET/2029` | Item 8 - Debt Footnote > 2029 | Amount | - | `OK` | [ ] |
## IRDM — Iridium Communications Inc. (`0001418819-26-000009`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 101 | A-BS | A | `IX_BS` | `2,671,471` | `2671471` | `3` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > Liabilities and stockholders' equity > Total liabilities and stockholders’ equity | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 102 | A-BS | A | `IX_BS` | `1,757,124` | `1757124` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > Liabilities and stockholders' equity > Current liabilities: > Total Long Term Debt, Net | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 103 | A-CF | A | `IX_CF` | `400,073` | `400073` | `3` | `USD` | `DURATION/2025-12-31` | Statement [Table] > Statement [Line Items] > Cash flows from operating activities: > Net cash provided by operating activities | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 104 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `3` | `USD` | `DURATION/2025-12-31` | Statement [Table] > Statement [Line Items] > Cash flows from financing activities: > Borrowings under the Term Loan | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 105 | B-FAC | B | `T028` | `102,758` | `102758` | `3` | `USD` | `DURATION/2024-12-31` | Item 8 - Debt Footnote > Total interest incurred | Year Ended December 31, > 2024 > (In thousands) | - | `OK` | [ ] |
| 106 | B-FAC | B | `T028` | `5,042` | `5042` | `3` | `USD` | `DURATION/2024-12-31` | Item 8 - Debt Footnote > Capitalized interest | Year Ended December 31, > 2024 > (In thousands) | - | `OK` | [ ] |
| 107 | B-FAC | B | `T028` | `102,321` | `102321` | `3` | `USD` | `DURATION/2023-12-31` | Item 8 - Debt Footnote > Total interest incurred | Year Ended December 31, > 2023 > (In thousands) | - | `OK` | [ ] |
| 108 | B-MAT | B | `T029` | `14,194` | `14194` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Less: Original issuance discount | Amount > (In thousands) | - | `UNKNOWN_PERIOD` | [ ] |
| 109 | B-MAT | B | `T029` | `18,260` | `18260` | `3` | `USD` | `MATURITY_BUCKET/2028` | Item 8 - Debt Footnote > 2028 | Amount > (In thousands) | - | `OK` | [ ] |
| 110 | B-MAT | B | `T029` | `18,260` | `18260` | `3` | `USD` | `MATURITY_BUCKET/2029` | Item 8 - Debt Footnote > 2029 | Amount > (In thousands) | - | `OK` | [ ] |
## OHI — OMEGA HEALTHCARE INVESTORS INC (`0000888491-26-000008`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 111 | A-BS | A | `IX_BS` | `4,014,011` | `4014011` | `3` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND EQUITY > Senior notes and other unsecured borrowings - net | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 112 | A-BS | A | `IX_BS` | `9,897,891` | `9897891` | `3` | `USD` | `INSTANT/2024-12-31` | Assets > Total assets | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 113 | A-CF | A | `IX_CF` | `11,463` | `-11463` | `3` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities > Adjustment to reconcile net income to net cash provided by operating activities: > Interest paid-in-kind | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 114 | A-CF | A | `IX_CF` | `38,011` | `38011` | `3` | `USD` | `DURATION/2023-12-31` | Cash flows from investing activities > Capital improvements to real estate investments | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 115 | B-FAC | B | `T272` | `4,595,549` | `4595549` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Total senior notes and other unsecured borrowings – net | December 31, > 2024 | - | `OK` | [ ] |
| 116 | B-FAC | B | `T272` | `242,000` | `242000` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Unsecured borrowings > Revolving Credit Facility | December 31, > 2025 | (3) | `OK` | [ ] |
| 117 | B-FAC | B | `T272` | `2028` | `2028` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Senior notes and other unsecured borrowings > 2028 notes | Maturity | (3) | `UNKNOWN_PERIOD` | [ ] |
| 118 | B-MAT | B | `T282` | `700,000` | `700000` | `3` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > 2027 | (in thousands) | - | `OK` | [ ] |
| 119 | B-MAT | B | `T282` | `4,292,000` | `4292000` | `3` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Total | (in thousands) | - | `OK` | [ ] |
| 120 | B-MAT | B | `T282` | `600,000` | `600000` | `3` | `USD` | `MATURITY_BUCKET/2030` | Item 8 - Debt Footnote > 2030 | (in thousands) | - | `OK` | [ ] |
## XHR — Xenia Hotels & Resorts, Inc. (`0001628280-26-011060`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 121 | A-BS | A | `IX_BS` | `58,350` | `58350` | `3` | `USD` | `INSTANT/2023-12-31` | Assets: > Investment properties: > Restricted cash and escrows | Consolidated Balance Sheet > 2023-12-31 | - | `OK` | [ ] |
| 122 | A-BS | A | `IX_BS` | `164,725` | `164725` | `3` | `USD` | `INSTANT/2023-12-31` | Assets: > Investment properties: > Cash and cash equivalents | Consolidated Balance Sheet > 2023-12-31 | - | `OK` | [ ] |
| 123 | A-CF | A | `IX_CF` | `39,953` | `39953` | `3` | `USD` | `DURATION/2025-12-31` | Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Gain on sale of investment properties | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 124 | A-CF | A | `IX_CF` | `12,599` | `12599` | `3` | `USD` | `DURATION/2024-12-31` | Supplemental schedule of non-cash investing and financing activities: > Accrued capital expenditures | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 125 | B-FAC | B | `T047` | `534,847` | `534847` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Total Mortgage and Term Loans | December 31, 2025 > Carrying Value | - | `OK` | [ ] |
| 126 | B-FAC | B | `T042` | `3` | `-3` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Andaz Napa | col_6 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
| 127 | B-FAC | B | `T042` | `105,972` | `105972` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Marriott San Francisco Airport Waterfront | December 31, 2024 | - | `OK` | [ ] |
| 128 | B-MAT | B | `T021` | `4.63` | `4.63` | `0` | `PERCENT` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Marriott San Francisco Airport Waterfront | Rate (1) | - | `UNKNOWN_PERIOD` | [ ] |
| 129 | B-MAT | B | `T043` | `1,434,847` | `1434847` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Total Debt | As of December 31, 2025 | - | `OK` | [ ] |
| 130 | B-MAT | B | `T021` | `209,847` | `209847` | `3` | `USD` | `INSTANT/2025-12-31` | Item 7 - Liquidity and Capital Resources > Total Mortgage Loans | December 31, 2025 | - | `OK` | [ ] |
## OXY — OCCIDENTAL PETROLEUM CORP /DE/ (`0001628280-26-009059`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 131 | A-BS | A | `IX_BS` | `1,773` | `1773` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES AND EQUITY > CURRENT LIABILITIES > Current maturities of long-term debt | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 132 | A-BS | A | `IX_BS` | `85,445` | `85445` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES AND EQUITY > TOTAL LIABILITIES AND EQUITY | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 133 | A-CF | A | `IX_CF` | `6,427` | `6427` | `6` | `USD` | `DURATION/2025-12-31` | CASH FLOW FROM INVESTING ACTIVITIES > Capital expenditures | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 134 | A-CF | A | `IX_CF` | `10,235` | `10235` | `6` | `USD` | `DURATION/2023-12-31` | CASH FLOW FROM OPERATING ACTIVITIES > Adjustments to reconcile net income to net cash from operating activities: > Operating cash flow from continuing operations | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 135 | B-FAC | B | `T270` | `247` | `247` | `6` | `USD` | `INSTANT/2025` | Item 8 - Debt Footnote > 4.300 % senior notes due 2039 | 2025 | - | `OK` | [ ] |
| 136 | B-FAC | B | `T270` | `578` | `578` | `6` | `USD` | `INSTANT/2025` | Item 8 - Debt Footnote > 6.375 % senior notes due 2028 | 2025 | - | `OK` | [ ] |
| 137 | B-FAC | B | `T270` | `489` | `489` | `6` | `USD` | `INSTANT/2024` | Item 8 - Debt Footnote > 8.500 % senior notes due 2027 | 2024 | - | `OK` | [ ] |
| 138 | B-MAT | B | `T273` | `1,003` | `-1003` | `6` | `USD` | `MATURITY_BUCKET/2024` | Item 8 - Debt Footnote > Adjustments to book value > Less current maturities of long-term debt | 2024 | - | `OK` | [ ] |
| 139 | B-MAT | B | `T135` | `2,197` | `2197` | `0` | `USD` | `MATURITY_BUCKET/2027-2028` | Item 7 - Liquidity and Capital Resources > Expected interest payments on debt | Payments Due by Year > 2027 and 2028 | (b) | `SCALE_0_LARGE_USD` | [ ] |
| 140 | B-MAT | B | `T135` | `2,111` | `2111` | `0` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 7 - Liquidity and Capital Resources > Other long-term liabilities | Payments Due by Year > 2031 and thereafter | (d) | `SCALE_0_LARGE_USD` | [ ] |
## MSGE — Madison Square Garden Entertainment Corp. (`0001628280-26-056286`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 141 | A-BS | A | `IX_BS` | `30,469` | `30469` | `3` | `USD` | `INSTANT/2026-06-30` | Statement [Table] > Statement [Line Items] > LIABILITIES AND EQUITY (DEFICIT) > Current Liabilities: > Long-term debt, current | Consolidated Balance Sheet > 2026-06-30 | - | `OK` | [ ] |
| 142 | A-BS | A | `IX_BS` | `43,538` | `43538` | `3` | `USD` | `INSTANT/2025-06-30` | Statement [Table] > Statement [Line Items] > ASSETS > Current Assets: > Cash, cash equivalents and restricted cash | Consolidated Balance Sheet > 2025-06-30 | - | `OK` | [ ] |
| 143 | A-CF | A | `IX_CF` | `42,826` | `42826` | `3` | `USD` | `DURATION/2025-06-30` | OPERATING ACTIVITIES: > Adjustments to reconcile net income to net cash provided by operating activities: > Change in assets and liabilities: > Prepaid expenses and other current and non-current assets | Consolidated Statement of Cash Flows > 2024-07-01 to 2025-06-30 | - | `OK` | [ ] |
| 144 | A-CF | A | `IX_CF` | `2` | `2` | `3` | `USD` | `DURATION/2026-06-30` | OPERATING ACTIVITIES: > Adjustments to reconcile net income to net cash provided by operating activities: > Other non-cash adjustments | Consolidated Statement of Cash Flows > 2025-07-01 to 2026-06-30 | - | `OK` | [ ] |
| 145 | B-FAC | B | `T045` | `30,469` | `30469` | `3` | `USD` | `INSTANT/2025-06-30` | Item 8 - Debt Footnote > National Properties Term Loan Facility | As of June 30, > 2025 | - | `OK` | [ ] |
| 146 | B-FAC | B | `T046` | `8,104` | `-8104` | `3` | `USD` | `INSTANT/2026-06-30` | Item 8 - Debt Footnote > Long-term debt, net of deferred financing costs | As of > June 30, 2026 > Unamortized Deferred Financing Costs | - | `OK` | [ ] |
| 147 | B-FAC | B | `T046` | `568,780` | `568780` | `3` | `USD` | `INSTANT/2025-06-30` | Item 8 - Debt Footnote > National Properties Term Loan Facility | As of > June 30, 2025 > Net | - | `OK` | [ ] |
| 148 | B-MAT | B | `T017` | `487,500` | `487500` | `0` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Debt repayments | Payments Due by Period (c) > Years 4-5 | (b) | `SCALE_0_LARGE_USD,UNKNOWN_PERIOD` | [ ] |
| 149 | B-MAT | B | `T018` | `10,834` | `10834` | `0` | `USD` | `INSTANT/2029-06-30` | Item 7 - Liquidity and Capital Resources > Total commitments | Commitments > June 30, 2029 | - | `SCALE_0_LARGE_USD` | [ ] |
| 150 | B-MAT | B | `T017` | `47,500` | `47500` | `0` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Leases | Payments Due by Period (c) > Year 1 | (a) | `SCALE_0_LARGE_USD,UNKNOWN_PERIOD` | [ ] |
## BALL — BALL Corp (`0001104659-26-017410`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 151 | A-BS | A | `IX_BS` | `1,212` | `1212` | `6` | `USD` | `INSTANT/2025-12-31` | Consolidated Balance Sheets > Assets > Current assets > Cash and cash equivalents | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 152 | A-BS | A | `IX_BS` | `885` | `885` | `6` | `USD` | `INSTANT/2024-12-31` | Consolidated Balance Sheets > Assets > Current assets > Cash and cash equivalents | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 153 | A-CF | A | `IX_CF` | `67` | `-67` | `6` | `USD` | `DURATION/2023-12-31` | Consolidated Statements of Cash Flows > Cash Flows from Operating Activities > Adjustments to reconcile net earnings to cash provided by (used in) operating activities: > Deferred tax provision (benefit) | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 154 | A-CF | A | `IX_CF` | `133` | `133` | `6` | `USD` | `DURATION/2023-12-31` | Consolidated Statements of Cash Flows > Cash Flows from Operating Activities > Adjustments to reconcile net earnings to cash provided by (used in) operating activities: > Business consolidation and other activities | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 155 | B-FAC | B | `T173` | `189` | `189` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > 5.25 % due July 2025 | December 31, > 2024 | - | `OK` | [ ] |
| 156 | B-FAC | B | `T173` | `569` | `569` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > 1.50 %, euro denominated, due March 2027 | December 31, > 2024 | - | `OK` | [ ] |
| 157 | B-FAC | B | `T173` | `850` | `850` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > 3.125 % due September 2031 | December 31, > 2024 | - | `OK` | [ ] |
| 158 | B-MAT | B | `T174` | `1` | `1` | `6` | `USD` | `MATURITY_BUCKET/2028` | Item 8 - Debt Footnote > 2028 | col_1 | - | `WEAK_HEADER` | [ ] |
| 159 | B-MAT | B | `T174` | `649` | `649` | `6` | `USD` | `MATURITY_BUCKET/2027` | Item 8 - Debt Footnote > 2027 | col_1 | - | `WEAK_HEADER` | [ ] |
| 160 | B-MAT | B | `T174` | `2` | `-2` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Less: Current portion of long-term debt | col_1 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
## CC — Chemours Co (`0001193125-26-065201`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 161 | A-BS | A | `IX_BS` | `8,241` | `8241` | `6` | `USD` | `INSTANT/2023-12-31` | Segment information from Consolidated Balance Sheets: > Total liabilities and equity | Consolidated Balance Sheet > 2023-12-31 | - | `OK` | [ ] |
| 162 | A-BS | A | `IX_BS` | `197` | `197` | `6` | `USD` | `INSTANT/2025-09-30` | Segment information from Consolidated Balance Sheets: > Liabilities > Operating lease liabilities | Consolidated Balance Sheet > 2025-09-30 | - | `OK` | [ ] |
| 163 | A-CF | A | `IX_CF` | `32` | `32` | `6` | `USD` | `DURATION/2025-12-31` | Segment information from Consolidated Statements of Cash Flow: > Cash flows from operating activities > Adjustments to reconcile net income to cash provided by operating activities: > Asset-related charges | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 164 | A-CF | A | `IX_CF` | `139` | `139` | `6` | `USD` | `DURATION/2024-12-31` | Segment information from Consolidated Statements of Cash Flow: > Cash flows from operating activities > Adjustments to reconcile net income to cash provided by operating activities: > Increase (decrease) in operating assets: > Accounts and notes receivable, net | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 165 | B-FAC | B | `T115` | `9` | `9` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Senior unsecured notes > Other | December 31, > 2025 | - | `OK` | [ ] |
| 166 | B-FAC | B | `T117` | `20` | `-20` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Senior unsecured notes > Less: Unamortized debt issuance costs | December 31, 2025 > Carrying Value | - | `OK` | [ ] |
| 167 | B-FAC | B | `T115` | `620` | `620` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Senior unsecured notes > 4.625 % due November 2029 | December 31, > 2025 | - | `OK` | [ ] |
| 168 | B-MAT | B | `T116` | `6` | `6` | `6` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 8 - Debt Footnote > Thereafter | Finance Lease Liabilities | - | `OK` | [ ] |
| 169 | B-MAT | B | `T116` | `11` | `11` | `6` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | Senior Debt | - | `OK` | [ ] |
| 170 | B-MAT | B | `T116` | `45` | `45` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Total payments | Finance Lease Liabilities | - | `OK` | [ ] |
## GOGO — Gogo Inc. (`0001193125-26-082487`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 171 | A-BS | A | `IX_BS` | `833,579` | `833579` | `3` | `USD` | `INSTANT/2025-12-31` | Liabilities and stockholders’ deficit > Non-current liabilities: > Long-term debt | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 172 | A-BS | A | `IX_BS` | `1,303,772` | `1303772` | `3` | `USD` | `INSTANT/2025-12-31` | Assets > Non-current assets: > Total assets | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 173 | A-CF | A | `IX_CF` | `7,821` | `7821` | `3` | `USD` | `DURATION/2023-12-31` | Investing activities: > Acquisition of intangible assets—capitalized software | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 174 | A-CF | A | `IX_CF` | `4,351` | `4351` | `3` | `USD` | `DURATION/2023-12-31` | Operating activities: > Changes in operating assets and liabilities: > Accrued liabilities | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 175 | B-FAC | B | `T014` | `4,410` | `-4410` | `3` | `USD` | `DURATION/2023-12-31` | Item 7 - Liquidity and Capital Resources > Non-cash charges and credits | For the Years Ended December 31, > 2023 | - | `OK` | [ ] |
| 176 | B-FAC | B | `T042` | `244,469` | `244469` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > HPS Term Loan Facility | December 31, > 2024 | - | `OK` | [ ] |
| 177 | B-FAC | B | `T042` | `2,500` | `-2500` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Less: current portion of long-term debt | December 31, > 2024 | - | `OK` | [ ] |
| 178 | B-MAT | B | `T012` | `1,757` | `1757` | `3` | `USD` | `MATURITY_BUCKET/3-5Y` | Item 7 - Liquidity and Capital Resources > Other long-term obligations | 3-5 > years | (7) | `OK` | [ ] |
| 179 | B-MAT | B | `T012` | `40,437` | `40437` | `3` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 7 - Liquidity and Capital Resources > Estimated earnout obligation | Total | (6) | `OK` | [ ] |
| 180 | B-MAT | B | `T012` | `525,572` | `525572` | `3` | `USD` | `MATURITY_BUCKET/NEXT_12M` | Item 7 - Liquidity and Capital Resources > Total | Less than > 1 year | - | `OK` | [ ] |
## PENN — PENN Entertainment, Inc. (`0000921738-26-000008`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 181 | A-BS | A | `IX_BS` | `2,848.9` | `2848.9` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > Liabilities > Current liabilities > Long-term debt, net of current maturities, debt discount, and debt issuance costs | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 182 | A-BS | A | `IX_BS` | `686.6` | `686.6` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > Assets > Current assets > Cash and cash equivalents | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 183 | A-CF | A | `IX_CF` | `58.1` | `-58.1` | `6` | `USD` | `DURATION/2024-12-31` | Consolidated Statements of Cash Flows > Operating activities > Adjustments to reconcile net loss to net cash provided by operating activities: > Deferred income taxes | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 184 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `6` | `USD` | `DURATION/2025-12-31` | Consolidated Statements of Cash Flows > Operating activities > Adjustments to reconcile net loss to net cash provided by operating activities: > Gain on Barstool Acquisition, net | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 185 | B-FAC | B | `T060` | `4.9` | `-4.9` | `6` | `USD` | `DURATION/2023-12-31` | Item 8 - Debt Footnote > Capitalized interest | For the year ended December 31, > 2023 | - | `OK` | [ ] |
| 186 | B-FAC | B | `T061` | `1.1` | `1.1` | `6` | `USD` | `DURATION/2025-12-31` | Item 8 - Debt Footnote > Amortization of debt issuance costs | For the year ended December 31, > 2025 | - | `OK` | [ ] |
| 187 | B-FAC | B | `T059` | `106.5` | `106.5` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Liability > Net carrying amount | December 31, > 2025 | - | `OK` | [ ] |
| 188 | B-MAT | B | `T027` | `26.5` | `26.5` | `6` | `USD` | `MATURITY_BUCKET/2029` | Item 7 - Liquidity and Capital Resources > Purchase obligations | Payments Due by Period > 2029 | - | `OK` | [ ] |
| 189 | B-MAT | B | `T027` | `26.7` | `26.7` | `6` | `USD` | `MATURITY_BUCKET/2029` | Item 7 - Liquidity and Capital Resources > Total | Payments Due by Period > 2029 | - | `OK` | [ ] |
| 190 | B-MAT | B | `T027` | `476.1` | `476.1` | `6` | `USD` | `UNKNOWN/None` | Item 7 - Liquidity and Capital Resources > Total | Total | - | `UNKNOWN_PERIOD` | [ ] |
## LYV — Live Nation Entertainment, Inc. (`0001335258-26-000009`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 191 | A-BS | A | `IX_BS` | `2,036,974` | `2036974` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES AND EQUITY > Current liabilities > Operating Lease, Liability, Noncurrent | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 192 | A-BS | A | `IX_BS` | `7,612,018` | `7612018` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES AND EQUITY > Current liabilities > Long-term debt, net | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 193 | A-CF | A | `IX_CF` | `245,580` | `245580` | `3` | `USD` | `DURATION/2024-12-31` | CASH FLOWS FROM FINANCING ACTIVITIES > Distributions to noncontrolling interests | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 194 | A-CF | A | `IX_CF` | `18,504` | `-18504` | `3` | `USD` | `DURATION/2023-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES > Reconciling items: > Loss on extinguishment of debt | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 195 | B-FAC | B | `T042` | `53,308` | `-53308` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Senior Secured Credit Facility > Less: unamortized discounts and debt issuance costs | December 31, > 2024 > (in thousands) | - | `OK` | [ ] |
| 196 | B-FAC | B | `T042` | `6,491,377` | `6491377` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Total principal amount | December 31, > 2024 > (in thousands) | - | `OK` | [ ] |
| 197 | B-FAC | B | `T046` | `952,765` | `952765` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > 4.75% Senior Notes due 2027 | Estimated Fair Value at: > December 31, 2025 > Level 2 > (in thousands) | - | `OK` | [ ] |
| 198 | B-MAT | B | `T026` | `158,808` | `158808` | `3` | `USD` | `DURATION/2029` | Item 7 - Liquidity and Capital Resources > Total | Payments Due by Period > 2029 > (in thousands) | - | `OK` | [ ] |
| 199 | B-MAT | B | `T026` | `1,262,819` | `1262819` | `3` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 7 - Liquidity and Capital Resources > Estimated interest payments | Payments Due by Period > Total > (in thousands) | - | `OK` | [ ] |
| 200 | B-MAT | B | `T043` | `1,119,342` | `1119342` | `3` | `USD` | `MATURITY_BUCKET/2029` | Item 8 - Debt Footnote > 2029 | (in thousands) | - | `OK` | [ ] |
## ACHC — Acadia Healthcare Company, Inc. (`0001193125-26-078266`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 201 | A-BS | A | `IX_BS` | `5,956,915` | `5956915` | `3` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND EQUITY > Total liabilities and equity | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 202 | A-BS | A | `IX_BS` | `2,766,084` | `2766084` | `3` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND EQUITY > Total liabilities | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 203 | A-CF | A | `IX_CF` | `129,693` | `129693` | `3` | `USD` | `DURATION/2024-12-31` | Statement [Table] > Statement [Line Items] > Operating activities: > Net cash provided by operating activities | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 204 | A-CF | A | `IX_CF` | `83,297` | `83297` | `3` | `USD` | `DURATION/2025-12-31` | Statement [Table] > Statement [Line Items] > Operating activities: > Change in operating assets and liabilities, net of effect of acquisitions: > Other liabilities | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 205 | B-FAC | B | `T062` | `439,324` | `439324` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > 5.000% Senior Notes due 2029 | Fair Value > December 31, > 2024 | - | `OK` | [ ] |
| 206 | B-FAC | B | `T062` | `471,125` | `471125` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > 5.000% Senior Notes due 2029 | Carrying Amount > December 31, > 2024 | - | `OK` | [ ] |
| 207 | B-FAC | B | `T046` | `475,000` | `475000` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Prior Credit Facility > 5.000 % Senior Notes due 2029 | December 31, > 2024 | - | `OK` | [ ] |
| 208 | B-MAT | B | `T014` | `36,658` | `36658` | `3` | `USD` | `MATURITY_BUCKET/3-5Y` | Item 7 - Liquidity and Capital Resources > Operating lease liabilities | Payments Due by Period > 3-5 Years | (b) | `OK` | [ ] |
| 209 | B-MAT | B | `T014` | `81,936` | `81936` | `3` | `USD` | `MATURITY_BUCKET/GT_5Y` | Item 7 - Liquidity and Capital Resources > Operating lease liabilities | Payments Due by Period > More Than 5 Years | (b) | `OK` | [ ] |
| 210 | B-MAT | B | `T014` | `18,428` | `18428` | `3` | `USD` | `MATURITY_BUCKET/GT_5Y` | Item 7 - Liquidity and Capital Resources > Finance lease liabilities | Payments Due by Period > More Than 5 Years | - | `OK` | [ ] |
## WYNN — WYNN RESORTS LTD (`0001174922-26-000013`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 211 | A-BS | A | `IX_BS` | `1,629,117` | `1629117` | `3` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND STOCKHOLDERS' DEFICIT > Long-term operating lease liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 212 | A-BS | A | `IX_BS` | `1,623,890` | `1623890` | `3` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND STOCKHOLDERS' DEFICIT > Long-term operating lease liabilities | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 213 | A-CF | A | `IX_CF` | `38,923` | `-38923` | `3` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Increase (decrease) in cash from changes in: > Accounts payable and accrued expenses | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 214 | A-CF | A | `IX_CF` | `91,927` | `91927` | `3` | `USD` | `DURATION/2025-12-31` | Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Stock-based compensation expense | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 215 | B-FAC | B | `T038` | `10,537,402` | `10537402` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Total long-term debt, net of current portion | December 31, > 2025 | - | `OK` | [ ] |
| 216 | B-FAC | B | `T038` | `750,000` | `750000` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > WML 5 1/2% Senior Notes, due 2027 | December 31, > 2024 | - | `OK` | [ ] |
| 217 | B-FAC | B | `T038` | `880,000` | `880000` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > WRF Credit Facilities (3)  > WLV 5 1/4% Senior Notes, due 2027 | December 31, > 2024 | - | `OK` | [ ] |
| 218 | B-MAT | B | `T039` | `10,632,410` | `10632410` | `3` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Total / subtotal (unlabeled row 8) | col_3 | - | `WEAK_HEADER` | [ ] |
| 219 | B-MAT | B | `T021` | `6,931,332` | `6931332` | `3` | `USD` | `MATURITY_BUCKET/GT_5Y` | Item 7 - Liquidity and Capital Resources > Total contractual commitments | Payments Due By Period > After 5 Years | - | `OK` | [ ] |
| 220 | B-MAT | B | `T039` | `118,184` | `-118184` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Unamortized debt issuance costs and original issue discounts and premium, net | col_3 | - | `UNKNOWN_PERIOD,WEAK_HEADER` | [ ] |
## OLN — OLIN Corp (`0000074303-26-000027`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 221 | A-BS | A | `IX_BS` | `298.6` | `298.6` | `6` | `USD` | `INSTANT/2025-12-31` | Assets > Operating lease assets, net | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 222 | A-BS | A | `IX_BS` | `59.7` | `59.7` | `6` | `USD` | `INSTANT/2025-12-31` | Liabilities and Shareholders’ Equity > Current liabilities: > Current operating lease liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 223 | A-CF | A | `IX_CF` | `1.1` | `1.1` | `6` | `USD` | `DURATION/2023-12-31` | Operating Activities > Adjustments to reconcile net (loss) income to net cash and cash equivalents provided by (used for) operating activities: > Qualified pension plan contributions | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 224 | A-CF | A | `IX_CF` | `179.8` | `-179.8` | `6` | `USD` | `DURATION/2025-12-31` | Operating Activities > Adjustments to reconcile net (loss) income to net cash and cash equivalents provided by (used for) operating activities: > Change in assets and liabilities: > Income taxes receivable/payable | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 225 | B-FAC | B | `T051` | `552.1` | `552.1` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Gross receivables sold | December 31, > 2024 | - | `OK` | [ ] |
| 226 | B-FAC | B | `T050` | `332.5` | `332.5` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Variable-rate Financing > Term Loan Facilities ( 5.438 % and 6.057 % at December 31, 2025 and 2024, respectively) | December 31, > 2024 > ($ in millions) | - | `OK` | [ ] |
| 227 | B-FAC | B | `T024` | `1,081.9` | `1081.9` | `6` | `USD` | `INSTANT/2024-12-31` | Item 7 - Liquidity and Capital Resources > Total borrowings | December 31, > 2024 > ($ in millions) | - | `OK` | [ ] |
| 228 | B-MAT | B | `T028` | `386.3` | `386.3` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 7 - Liquidity and Capital Resources > Operating leases | Payments Due by Period > Total > ($ in millions) | - | `OK` | [ ] |
| 229 | B-MAT | B | `T028` | `720.2` | `720.2` | `6` | `USD` | `MATURITY_BUCKET/NEXT_12M` | Item 7 - Liquidity and Capital Resources > Purchase Commitments > Raw materials / utilities | Payments Due by Period > Less than 1 Year > ($ in millions) | - | `OK` | [ ] |
| 230 | B-MAT | B | `T027` | `2.9` | `2.9` | `6` | `USD` | `MATURITY_BUCKET/3-5Y` | Item 7 - Liquidity and Capital Resources > Contingent tax liability | Payments Due by Period > 3-5 Years > ($ in millions) | - | `OK` | [ ] |
## EQT — EQT Corp (`0000033213-26-000018`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 231 | A-BS | A | `IX_BS` | `14,432,726` | `14432726` | `3` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND EQUITY > Total liabilities | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 232 | A-BS | A | `IX_BS` | `320,800` | `320800` | `3` | `USD` | `INSTANT/2024-12-31` | LIABILITIES AND EQUITY > Current liabilities: > Current portion of debt | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 233 | A-CF | A | `IX_CF` | `98,907` | `-98907` | `3` | `USD` | `DURATION/2023-12-31` | Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Changes in other assets and liabilities: > Other current assets | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 234 | A-CF | A | `IX_CF` | `5,125,952` | `5125952` | `3` | `USD` | `DURATION/2025-12-31` | Cash flows from operating activities: > Net cash provided by operating activities | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 235 | B-FAC | B | `T070` | `150,000` | `150000` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > EQT's revolving credit facility maturing July 23, 2030 | December 31, 2024 > Carrying Value (a) > (Thousands) | - | `OK` | [ ] |
| 236 | B-FAC | B | `T070` | `318,494` | `318494` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Senior notes and debentures > EQT's 5.00 % notes due January 15, 2029 | December 31, 2025 > Principal Value > (Thousands) | - | `OK` | [ ] |
| 237 | B-FAC | B | `T070` | `711,754` | `711754` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Senior notes and debentures > EQM's 4.50 % notes due January 15, 2029 | December 31, 2024 > Carrying Value (a) > (Thousands) | - | `OK` | [ ] |
| 238 | B-MAT | B | `T071` | `26,684` | `26684` | `3` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Total | Premiums Paid/(Discounts Received) > (Thousands) | - | `OK` | [ ] |
| 239 | B-MAT | B | `T071` | `234,573` | `234573` | `3` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > EQT's 3.900 % notes due October 1, 2027 | Total Cost > (Thousands) | (a) | `OK` | [ ] |
| 240 | B-MAT | B | `T071` | `8,338` | `8338` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > EQM's 4.50 % notes due January 15, 2029 | Principal > (Thousands) | (c) | `UNKNOWN_PERIOD` | [ ] |
## KRC — KILROY REALTY CORP (`0001628280-26-007051`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 241 | A-BS | A | `IX_BS` | `179,316` | `179316` | `3` | `USD` | `INSTANT/2025-12-31` | ASSETS > Cash and cash equivalents | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 242 | A-BS | A | `IX_BS` | `3,996,774` | `3996774` | `3` | `USD` | `INSTANT/2025-12-31` | LIABILITIES AND EQUITY > Liabilities: > Unsecured debt, net | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 243 | A-CF | A | `IX_CF` | `232,954` | `232954` | `3` | `USD` | `DURATION/2024-12-31` | Cash flows from operating activities: > Net income | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 244 | A-CF | A | `IX_CF` | `1,024` | `1024` | `3` | `USD` | `DURATION/2023-12-31` | Cash flows from operating activities: > Adjustments to reconcile net income to net cash provided by operating activities: > Amortization of right of use ground lease assets | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 245 | B-FAC | B | `T085` | `3.416` | `3.416` | `0` | `PERCENT` | `UNKNOWN/None` | Item 8 - Debt Footnote > Unsecured Senior Notes | Effective Interest Rate (1) (2) | - | `UNKNOWN_PERIOD` | [ ] |
| 246 | B-FAC | B | `T084` | `79,020` | `79020` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Mortgage note payable | December 31, 2024 > (in thousands) | - | `OK` | [ ] |
| 247 | B-FAC | B | `T084` | `76,627` | `76627` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Mortgage note payable | December 31, 2025 > (in thousands) | - | `OK` | [ ] |
| 248 | B-MAT | B | `T088` | `35,983` | `-35983` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Less: unamortized net discounts and deferred financing costs | (in thousands) | (1) | `UNKNOWN_PERIOD` | [ ] |
| 249 | B-MAT | B | `T088` | `601,317` | `601317` | `3` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | (in thousands) | - | `OK` | [ ] |
| 250 | B-MAT | B | `T088` | `2,400,000` | `2400000` | `3` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 8 - Debt Footnote > Thereafter | (in thousands) | - | `OK` | [ ] |
## UHS — UNIVERSAL HEALTH SERVICES INC (`0001193125-26-071676`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 251 | A-BS | A | `IX_BS` | `4,004,393` | `4004393` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > Liabilities and Stockholders’ Equity > Current liabilities: > Long-term debt | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 252 | A-BS | A | `IX_BS` | `137,797` | `137797` | `3` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > Assets > Current assets: > Cash and cash equivalents | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 253 | A-CF | A | `IX_CF` | `6,508` | `6508` | `3` | `USD` | `DURATION/2024-12-31` | Cash Flows from Financing Activities: > Profit distributions to noncontrolling interests | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 254 | A-CF | A | `IX_CF` | `2,210,248` | `2210248` | `3` | `USD` | `DURATION/2024-12-31` | Cash Flows from Financing Activities: > Additional borrowings | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 255 | B-FAC | B | `T068` | `15,710` | `-15710` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Less-Unamortized financing costs | December 31, > 2025 > (amounts in thousands) | - | `OK` | [ ] |
| 256 | B-FAC | B | `T068` | `499,839` | `499839` | `3` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > 4.625 % Senior Secured Notes due 2029 , net of unamortized discount of $ 161 in 2025 and net of unamortized discount of $ 204 in 2024 | December 31, > 2025 > (amounts in thousands) | - | `OK` | [ ] |
| 257 | B-FAC | B | `T068` | `4,504,541` | `4504541` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Total debt after unamortized financing costs | December 31, > 2024 > (amounts in thousands) | - | `OK` | [ ] |
| 258 | B-MAT | B | `T069` | `812,167` | `812167` | `3` | `USD` | `MATURITY_BUCKET/2030` | Item 8 - Debt Footnote > 2030 | (000s) | - | `OK` | [ ] |
| 259 | B-MAT | B | `T069` | `15,710` | `-15710` | `3` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Less-Unamortized financing costs | (000s) | - | `UNKNOWN_PERIOD` | [ ] |
| 260 | B-MAT | B | `T069` | `4,768,261` | `4768261` | `3` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Total maturities before unamortized financing costs | (000s) | - | `OK` | [ ] |
## SBAC — SBA COMMUNICATIONS CORP (`0001034054-26-000002`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 261 | A-BS | A | `IX_BS` | `189,841` | `189841` | `3` | `USD` | `INSTANT/2024-12-31` | ASSETS > Current assets: > Cash and cash equivalents | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 262 | A-BS | A | `IX_BS` | `2,540,229` | `2540229` | `3` | `USD` | `INSTANT/2025-12-31` | ASSETS > Operating lease right-of-use assets, net | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 263 | A-CF | A | `IX_CF` | `18,109` | `-18109` | `3` | `USD` | `DURATION/2024-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES: > Adjustments to reconcile net income to net cash provided by operating activities: > Changes in operating assets and liabilities, net of acquisitions: > Accounts receivable and costs and estimated earnings in excess of billings on uncompleted contracts, net | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 264 | A-CF | A | `IX_CF` | `91,279` | `91279` | `3` | `USD` | `DURATION/2024-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES: > Adjustments to reconcile net income to net cash provided by operating activities: > Non-cash asset impairment and decommission costs | Consolidated Statement of Cash Flows > 2024-01-01 to 2024-12-31 | - | `OK` | [ ] |
| 265 | B-FAC | B | `T074` | `1,493,039` | `1493039` | `3` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > 2020 Senior Notes | As of > December 31, 2024 > Carrying ‎ Value > (in thousands) | - | `OK` | [ ] |
| 266 | B-FAC | B | `T076` | `58,125` | `58125` | `3` | `USD` | `DURATION/2023-12-31` | Item 8 - Debt Footnote > 2020 Senior Notes | For the year ended December 31, > 2023 > Cash | - | `OK` | [ ] |
| 267 | B-FAC | B | `T076` | `14,159` | `14159` | `3` | `USD` | `DURATION/2024-12-31` | Item 8 - Debt Footnote > 2020-2C Tower Securities | For the year ended December 31, > 2024 > Cash | - | `OK` | [ ] |
| 268 | B-MAT | B | `T075` | `1,473,000` | `1473000` | `3` | `USD` | `MATURITY_BUCKET/2028` | Item 8 - Debt Footnote > 2028 | (in thousands) | - | `OK` | [ ] |
| 269 | B-MAT | B | `T075` | `1,938,000` | `1938000` | `3` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | (in thousands) | - | `OK` | [ ] |
| 270 | B-MAT | B | `T075` | `23,000` | `23000` | `3` | `USD` | `MATURITY_BUCKET/2030` | Item 8 - Debt Footnote > 2030 | (in thousands) | - | `OK` | [ ] |
## APA — APA Corp (`0001841666-26-000015`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 271 | A-BS | A | `IX_BS` | `4,280` | `4280` | `6` | `USD` | `INSTANT/2025-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES, NONCONTROLLING INTEREST, AND EQUITY > CURRENT LIABILITIES: > LONG-TERM DEBT (Note 8) | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 272 | A-BS | A | `IX_BS` | `53` | `53` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > LIABILITIES, NONCONTROLLING INTEREST, AND EQUITY > CURRENT LIABILITIES: > Current debt | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 273 | A-CF | A | `IX_CF` | `51` | `51` | `6` | `USD` | `DURATION/2023-12-31` | CASH FLOWS FROM OPERATING ACTIVITIES: > Adjustments to reconcile net income to net cash provided by operating activities: > Unrealized derivative instrument (gains) losses, net | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 274 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `6` | `USD` | `DURATION/2023-12-31` | CASH FLOWS FROM FINANCING ACTIVITIES: > Fixed rate debt borrowings | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 275 | B-FAC | B | `T085` | `25` | `-25` | `6` | `USD` | `DURATION/2025-12-31` | Item 8 - Debt Footnote > Interest income | For the Year Ended December 31, > 2025 > (In millions) | ( 12 ), ( 10 ) | `OK` | [ ] |
| 276 | B-FAC | B | `T083` | `4,511` | `4511` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Notes and debentures before unamortized discount and debt issuance costs | December 31, > 2025 > (In millions) | (5), (6) | `OK` | [ ] |
| 277 | B-FAC | B | `T083` | `500` | `500` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > 6.75 % notes due 2055 | December 31, > 2025 > (In millions) | (2) | `OK` | [ ] |
| 278 | B-MAT | B | `T084` | `211` | `211` | `6` | `USD` | `MATURITY_BUCKET/2026` | Item 8 - Debt Footnote > 2026 | (In millions) | - | `OK` | [ ] |
| 279 | B-MAT | B | `T084` | `3,170` | `3170` | `6` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 8 - Debt Footnote > Thereafter | (In millions) | - | `OK` | [ ] |
| 280 | B-MAT | B | `T084` | `4,511` | `4511` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Notes and debentures, excluding discounts and debt issuance costs | (In millions) | - | `UNKNOWN_PERIOD` | [ ] |
## PCG — PG&E Corp (`0001004980-26-000009`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 281 | A-BS | A | `IX_BS` | `2` | `2` | `6` | `USD` | `INSTANT/2025-12-31` | ASSETS > Property, Plant, and Equipment > Financing lease ROU asset and other | Consolidated Balance Sheet > 2025-12-31 | - | `OK` | [ ] |
| 282 | A-BS | A | `IX_BS` | `133,660` | `133660` | `6` | `USD` | `INSTANT/2024-12-31` | ASSETS > TOTAL ASSETS | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 283 | A-CF | A | `IX_CF` | `219` | `219` | `6` | `USD` | `DURATION/2025-12-31` | Statement [Table] > Statement [Line Items] > Cash Flows from Operating Activities > Adjustments to reconcile net income to net cash provided by operating activities: > Allowance for equity funds used during construction | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 284 | A-CF | A | `IX_CF` | `&#8212;` | `0` | `6` | `USD` | `DURATION/2023-12-31` | Statement [Table] > Statement [Line Items] > Cash Flows from Financing Activities > Short-term debt matured | Consolidated Statement of Cash Flows > 2023-01-01 to 2023-12-31 | - | `OK` | [ ] |
| 285 | B-FAC | B | `T078` | `6,010` | `-6010` | `6` | `USD` | `INSTANT/2025` | Item 8 - Debt Footnote > Balance at December 31 | SB 901 securitization regulatory liability > 2025 | - | `OK` | [ ] |
| 286 | B-FAC | B | `T074` | `5,400` | `5400` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Utility revolving credit facility | Maximum Facility Limit | (1) | `UNKNOWN_PERIOD` | [ ] |
| 287 | B-FAC | B | `T074` | `7,800` | `7800` | `6` | `USD` | `UNKNOWN/None` | Item 8 - Debt Footnote > Total credit facilities | Maximum Facility Limit | - | `UNKNOWN_PERIOD` | [ ] |
| 288 | B-MAT | B | `T076` | `2,350` | `2350` | `6` | `USD` | `INSTANT/2029` | Item 8 - Debt Footnote > Total consolidated debt | 2029 | - | `OK` | [ ] |
| 289 | B-MAT | B | `T075` | `2,100` | `2100` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > First Mortgage Bonds - Stated Maturity > 2029 | Balance at > December 31, 2024 | - | `OK` | [ ] |
| 290 | B-MAT | B | `T075` | `5.90` | `5.90` | `0` | `PERCENT` | `UNKNOWN/None` | Item 8 - Debt Footnote > First Mortgage Bonds - Stated Maturity > 2054 | Contractual Interest Rates | - | `UNKNOWN_PERIOD` | [ ] |
## TRGP — Targa Resources Corp. (`0001193125-26-059296`)

| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | `period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |
| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |
| 291 | A-BS | A | `IX_BS` | `20,671.8` | `20671.8` | `6` | `USD` | `INSTANT/2023-12-31` | Statement [Table] > Statement [Line Items] > ASSETS > Total assets | Consolidated Balance Sheet > 2023-12-31 | FNT_f5f78b6c-449b-4a45-b0aa-c1735278a6fd | `OK` | [ ] |
| 292 | A-BS | A | `IX_BS` | `22,734.1` | `22734.1` | `6` | `USD` | `INSTANT/2024-12-31` | Statement [Table] > Statement [Line Items] > ASSETS > Total assets | Consolidated Balance Sheet > 2024-12-31 | - | `OK` | [ ] |
| 293 | A-CF | A | `IX_CF` | `67.3` | `67.3` | `6` | `USD` | `DURATION/2025-12-31` | Cash flows from financing activities > Debt obligations: > Shares tendered for tax withholding obligations | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 294 | A-CF | A | `IX_CF` | `76.5` | `76.5` | `6` | `USD` | `DURATION/2025-12-31` | Cash flows from financing activities > Debt obligations: > Principal payments of finance leases | Consolidated Statement of Cash Flows > 2025-01-01 to 2025-12-31 | - | `OK` | [ ] |
| 295 | B-FAC | B | `T054` | `500.0` | `500.0` | `6` | `USD` | `INSTANT/2024-12-31` | Item 8 - Debt Footnote > Senior unsecured notes issued by TRGP > 6.250 % fixed rate, due July 2052 | December 31, 2024 | - | `OK` | [ ] |
| 296 | B-FAC | B | `T024` | `1,149.9` | `1149.9` | `6` | `USD` | `DURATION/2024-12-31` | Item 7 - Liquidity and Capital Resources > Debt, including financing costs | Year Ended December 31, > 2024 > (In millions) | - | `OK` | [ ] |
| 297 | B-FAC | B | `T054` | `17,432.5` | `17432.5` | `6` | `USD` | `INSTANT/2025-12-31` | Item 8 - Debt Footnote > Total debt obligations | December 31, 2025 | - | `OK` | [ ] |
| 298 | B-MAT | B | `T056` | `17,240.2` | `17240.2` | `6` | `USD` | `MATURITY_BUCKET/TOTAL` | Item 8 - Debt Footnote > Total | Scheduled Maturities of Debt > Total | - | `OK` | [ ] |
| 299 | B-MAT | B | `T056` | `2,000.0` | `2000.0` | `6` | `USD` | `MATURITY_BUCKET/THEREAFTER` | Item 8 - Debt Footnote > Partnership's Senior unsecured notes | Scheduled Maturities of Debt > Thereafter | - | `OK` | [ ] |
| 300 | B-MAT | B | `T056` | `700.3` | `700.3` | `6` | `USD` | `MATURITY_BUCKET/2028` | Item 8 - Debt Footnote > Total | Scheduled Maturities of Debt > 2028 | - | `OK` | [ ] |

---

## Raw HTML Context Snippets (Banner + Enclosing Row)

- **#001 (FOXA `IX_BS` `c:10-K_0001754301_000162828026053960:IX_BS:0055`):** PRE: rif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (IN MILLIONS, EXCEPT SHARE AND PER SHARE AMOUNTS) | TOP: <span style="color:#000000;font-family:'Arial',sans-serif;font-size:8pt;font-weig  
  Row: `Total liabilities and equity $ 22,482 $ 23,195`
- **#002 (FOXA `IX_BS` `c:10-K_0001754301_000162828026053960:IX_BS:0026`):** PRE: rif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (IN MILLIONS, EXCEPT SHARE AND PER SHARE AMOUNTS) | TOP: <span style="color:#000000;font-family:'Arial',sans-serif;font-size:8pt;font-weig  
  Row: `Total assets $ 22,482 $ 23,195`
- **#003 (FOXA `IX_CF` `c:10-K_0001754301_000162828026053960:IX_CF:0063`):** PRE: > CONSOLIDATED STATEMENTS OF CASH FLOWS (IN MILLIONS) | TOP: <td colspan="15" style="background-color:#ffffff;padding:2.62pt 1pt 1.5pt 1pt;t  
  Row: `Purchase of noncontrolling interest ( 208 ) — —`
- **#004 (FOXA `IX_CF` `c:10-K_0001754301_000162828026053960:IX_CF:0067`):** PRE: > CONSOLIDATED STATEMENTS OF CASH FLOWS (IN MILLIONS) | TOP: <td colspan="15" style="background-color:#ffffff;padding:2.62pt 1pt 1.5pt 1pt;t  
  Row: `Borrowings — — 1,232`
- **#005 (FOXA `T086` `c:10-K_0001754301_000162828026053960:T086:R05:C03`):** PRE: fDebtInstrumentsTextBlock" id="f-666" escape="true"> The following table summarizes the Company’s senior notes, net of repayments: | TOP: <span style="color:#000000;f  
  Row: `4.709 % senior notes due 2029 $ 2,000 $ 2,000`
- **#006 (FOXA `T086` `c:10-K_0001754301_000162828026053960:T086:R06:C03`):** PRE: fDebtInstrumentsTextBlock" id="f-666" escape="true"> The following table summarizes the Company’s senior notes, net of repayments: | TOP: <span style="color:#000000;f  
  Row: `3.500 % senior notes due 2030 600 600`
- **#007 (FOXA `T086` `c:10-K_0001754301_000162828026053960:T086:R07:C03`):** PRE: fDebtInstrumentsTextBlock" id="f-666" escape="true"> The following table summarizes the Company’s senior notes, net of repayments: | TOP: <span style="color:#000000;f  
  Row: `6.500 % senior notes due 2033 1,250 1,250`
- **#008 (FOXA `T086` `c:10-K_0001754301_000162828026053960:T086:R12:C08`):** PRE: fDebtInstrumentsTextBlock" id="f-666" escape="true"> The following table summarizes the Company’s senior notes, net of repayments: | TOP: <span style="color:#000000;f  
  Row: `Total borrowings $ 6,606 $ 6,602`
- **#009 (FOXA `T086` `c:10-K_0001754301_000162828026053960:T086:R10:C03`):** PRE: fDebtInstrumentsTextBlock" id="f-666" escape="true"> The following table summarizes the Company’s senior notes, net of repayments: | TOP: <span style="color:#000000;f  
  Row: `Total public debt 6,650 6,650`
- **#010 (FOXA `T086` `c:10-K_0001754301_000162828026053960:T086:R05:C08`):** PRE: fDebtInstrumentsTextBlock" id="f-666" escape="true"> The following table summarizes the Company’s senior notes, net of repayments: | TOP: <span style="color:#000000;f  
  Row: `4.709 % senior notes due 2029 $ 2,000 $ 2,000`
- **#011 (BYD `IX_BS` `c:10-K_0000906553_000143774926004908:IX_BS:0037`):** PRE: imes New Roman', Times, serif;font-size:10pt;margin:0pt;text-align:justify;"> | TOP: <p style="font-family:'Times New Roman', Times, serif;font-size:10pt;margi  
  Row: `Operating lease liabilities, net of current portion ($ 1,388 and $ 0 assets related to VIE) 554,252 651,751`
- **#012 (BYD `IX_BS` `c:10-K_0000906553_000143774926004908:IX_BS:0030`):** PRE: imes New Roman', Times, serif;font-size:10pt;margin:0pt;text-align:justify;"> | TOP: <p style="font-family:'Times New Roman', Times, serif;font-size:10pt;margi  
  Row: `Current maturities of long-term debt — 44,006`
- **#013 (BYD `IX_CF` `c:10-K_0000906553_000143774926004908:IX_CF:0115`):** PRE: ily:'Times New Roman', Times, serif;font-size:10pt;margin:0pt;text-align:left;"> | TOP: <p style="font-family:'Times New Roman', Times, serif;font-size:10pt;marg  
  Row: `Cash paid for interest, net of amounts capitalized $ 151,004 $ 173,177 $ 166,682`
- **#014 (BYD `IX_CF` `c:10-K_0000906553_000143774926004908:IX_CF:0116`):** PRE: ily:'Times New Roman', Times, serif;font-size:10pt;margin:0pt;text-align:left;"> | TOP: <p style="font-family:'Times New Roman', Times, serif;font-size:10pt;marg  
  Row: `Cash paid for interest, net of amounts capitalized $ 151,004 $ 173,177 $ 166,682`
- **#015 (BYD `T031` `c:10-K_0000906553_000143774926004908:T031:R15:C03`):** PRE: family: 'Times New Roman', Times, serif; font-size: 10pt; margin: 0pt; text-align: left"> Cash Flows Summary | TOP: Yea  
  Row: `Net (payments) borrowings under credit facility (1,139.6 ) 254.0`
- **#016 (BYD `T033` `c:10-K_0000906553_000143774926004908:T033:R02:C01`):** PRE: ;text-align:left;"> The outstanding principal amounts under the Credit Facility are comprised of the following: | TOP: <p style="font-family:'Times New Roman', Times, serif;font-size:10pt;margin:0pt;text-a  
  Row: `Revolving Credit Facility $ 135.0 $ 475.0`
- **#017 (BYD `T074` `c:10-K_0000906553_000143774926004908:T074:R06:C09`):** PRE: he following: | TOP: <em  
  Row: `4.750% senior notes due 2027 4.750 % 1,000,000 ( 3,896 ) 996,104`
- **#018 (BYD `T077` `c:10-K_0000906553_000143774926004908:T077:R03:C01`):** PRE: ext-align:justify;">The scheduled maturities of long-term debt are as follows: | TOP: (In thousands) <td colspan="2" style="text-align: center; font-family: "Times New Rom  
  Row: `2027 1,160,700`
- **#019 (BYD `T038` `c:10-K_0000906553_000143774926004908:T038:R04:C01`):** PRE: > CONTRACTUAL OBLIGATIONS The following summarizes our undiscounted contractual obligations as of December 31, 2025: | TOP: <p style="font-family:'Times New Roman', Times  
  Row: `Credit facility $ 160.7 $ — $ 160.7 $ — $ — $ — $ —`
- **#020 (BYD `T038` `c:10-K_0000906553_000143774926004908:T038:R07:C19`):** PRE: > CONTRACTUAL OBLIGATIONS The following summarizes our undiscounted contractual obligations as of December 31, 2025: | TOP: <p style="font-family:'Times New Roman', Times  
  Row: `Total long-term debt 2,060.7 — 1,160.7 — — — 900.0`
- **#021 (BAX `IX_BS` `c:10-K_0000010456_000162828026007733:IX_BS:0049`):** PRE: :10pt;font-style:italic;font-weight:700;line-height:120%">Financial Statements and Supplementary Data. CONSOLIDATED BALANCE SHEETS | TOP: as of December 3  
  Row: `Total liabilities 13,953 18,758`
- **#022 (BAX `IX_BS` `c:10-K_0000010456_000162828026007733:IX_BS:0048`):** PRE: :10pt;font-style:italic;font-weight:700;line-height:120%">Financial Statements and Supplementary Data. CONSOLIDATED BALANCE SHEETS | TOP: as of December 3  
  Row: `Total liabilities 13,953 18,758`
- **#023 (BAX `IX_CF` `c:10-K_0000010456_000162828026007733:IX_CF:0037`):** PRE: CONSOLIDATED STATEMENTS OF CASH FLOWS | TOP: years ended Decemb  
  Row: `Accounts receivable, net ( 132 ) ( 35 ) ( 38 )`
- **#024 (BAX `IX_CF` `c:10-K_0000010456_000162828026007733:IX_CF:0038`):** PRE: CONSOLIDATED STATEMENTS OF CASH FLOWS | TOP: years ended Decemb  
  Row: `Accounts receivable, net ( 132 ) ( 35 ) ( 38 )`
- **#025 (BAX `T047` `c:10-K_0000010456_000162828026007733:T047:R10:C05`):** PRE: ">Debt Outstanding At December 31, 2025 and 2024, we had the following debt outstanding: | TOP: as of De  
  Row: `2.272 % notes due 2028 2.4 % 1,246 1,245`
- **#026 (BAX `T047` `c:10-K_0000010456_000162828026007733:T047:R02:C07`):** PRE: ">Debt Outstanding At December 31, 2025 and 2024, we had the following debt outstanding: | TOP: as of De  
  Row: `Commercial paper — % $ — $ 300`
- **#027 (BAX `T047` `c:10-K_0000010456_000162828026007733:T047:R11:C03`):** PRE: ">Debt Outstanding At December 31, 2025 and 2024, we had the following debt outstanding: | TOP: as of De  
  Row: `1.3 % notes due 2029 1.4 % 876 776`
- **#028 (BAX `T047` `c:10-K_0000010456_000162828026007733:T047:R14:C05`):** PRE: ">Debt Outstanding At December 31, 2025 and 2024, we had the following debt outstanding: | TOP: as of De  
  Row: `4.9 % notes due 2030 4.6 % 695 —`
- **#029 (BAX `T047` `c:10-K_0000010456_000162828026007733:T047:R19:C05`):** PRE: ">Debt Outstanding At December 31, 2025 and 2024, we had the following debt outstanding: | TOP: as of De  
  Row: `3.65 % notes due 2042 3.9 % 6 6`
- **#030 (BAX `T047` `c:10-K_0000010456_000162828026007733:T047:R04:C07`):** PRE: ">Debt Outstanding At December 31, 2025 and 2024, we had the following debt outstanding: | TOP: as of De  
  Row: `Delayed draw term loan due 2025 — % — 1,826`
- **#031 (MGM `IX_BS` `c:10-K_0000789570_000078957026000018:IX_BS:0051`):** PRE: ize:10pt;font-weight:700;line-height:115%">CONSOLIDATED BALANCE SHEETS (In thousands, except share data) | TOP: &#  
  Row: `Total liabilities 38,097,468 38,511,671`
- **#032 (MGM `IX_BS` `c:10-K_0000789570_000078957026000018:IX_BS:0035`):** PRE: ize:10pt;font-weight:700;line-height:115%">CONSOLIDATED BALANCE SHEETS (In thousands, except share data) | TOP: &#  
  Row: `Accrued interest on long-term debt 71,845 69,916`
- **#033 (MGM `IX_CF` `c:10-K_0000789570_000078957026000018:IX_CF:0032`):** PRE: ght:700;line-height:115%">CONSOLIDATED STATEMENTS OF CASH FLOWS (In thousands) | TOP: <td colspan="3" style="padding:2px 1pt;text-  
  Row: `Other investment losses 22,421 32,237 1,112`
- **#034 (MGM `IX_CF` `c:10-K_0000789570_000078957026000018:IX_CF:0019`):** PRE: ght:700;line-height:115%">CONSOLIDATED STATEMENTS OF CASH FLOWS (In thousands) | TOP: <td colspan="3" style="padding:2px 1pt;text-  
  Row: `Property transactions, net 126,036 81,316 ( 370,513 )`
- **#035 (MGM `T057` `c:10-K_0000789570_000078957026000018:T057:R09:C08`):** PRE: xtRef="c-1" name="us-gaap:ScheduleOfDebtInstrumentsTextBlock" id="f-885" escape="true"> Long-term debt consisted of the following: | TOP: &  
  Row: `4.625 % senior notes, due 2026 400,000 400,000`
- **#036 (MGM `T057` `c:10-K_0000789570_000078957026000018:T057:R13:C08`):** PRE: xtRef="c-1" name="us-gaap:ScheduleOfDebtInstrumentsTextBlock" id="f-885" escape="true"> Long-term debt consisted of the following: | TOP: &  
  Row: `6.125 % senior notes, due 2029 850,000 850,000`
- **#037 (MGM `T057` `c:10-K_0000789570_000078957026000018:T057:R16:C08`):** PRE: xtRef="c-1" name="us-gaap:ScheduleOfDebtInstrumentsTextBlock" id="f-885" escape="true"> Long-term debt consisted of the following: | TOP: &  
  Row: `7 % debentures, due 2036 552 552`
- **#038 (MGM `T059` `c:10-K_0000789570_000078957026000018:T059:R06:C03`):** PRE: ;line-height:115%">The maturities of the principal amount of the Company’s long-term debt as of December 31, 2025 were as follows: | TOP: Year ending December 31, <td colspan="3" style="padding:2px 1pt;text-  
  Row: `2030 834,775`
- **#039 (MGM `T059` `c:10-K_0000789570_000078957026000018:T059:R02:C03`):** PRE: ;line-height:115%">The maturities of the principal amount of the Company’s long-term debt as of December 31, 2025 were as follows: | TOP: Year ending December 31, <td colspan="3" style="padding:2px 1pt;text-  
  Row: `2026 $ 1,150,000`
- **#040 (MGM `T059` `c:10-K_0000789570_000078957026000018:T059:R04:C03`):** PRE: ;line-height:115%">The maturities of the principal amount of the Company’s long-term debt as of December 31, 2025 were as follows: | TOP: Year ending December 31, <td colspan="3" style="padding:2px 1pt;text-  
  Row: `2028 750,000`
- **#041 (HIW `IX_BS` `c:10-K_0000921082_000092108226000005:IX_BS:0039`):** PRE: alance Sheets (in thousands, except share and per share data) | TOP: December 31,  
  Row: `Total Liabilities 3,838,184 3,598,110`
- **#042 (HIW `IX_BS` `c:10-K_0000921082_000092108226000005:IX_BS:0059`):** PRE: alance Sheets (in thousands, except share and per share data) | TOP: December 31,  
  Row: `Total Liabilities, Noncontrolling Interests in the Operating Partnership and Equity $ 6,273,838 $ 6,029,355`
- **#043 (HIW `IX_CF` `c:10-K_0000921082_000092108226000005:IX_CF:0150`):** PRE: ine-height:120%">Consolidated Statements of Cash Flows – Continued (in thousands) | TOP: <td colspan="15" style="background-color:#ffffff;padding:2px 1pt;text-align:cent  
  Row: `Contributions from noncontrolling interests in consolidated affiliates — — 320`
- **#044 (HIW `IX_CF` `c:10-K_0000921082_000092108226000005:IX_CF:0087`):** PRE: ht:120%">Consolidated Statements of Cash Flows (in thousands) | TOP: <s  
  Row: `Distributions of capital from unconsolidated affiliates 8,104 8,484 6,594`
- **#045 (HIW `T017` `c:10-K_0000921082_000092108226000005:T017:R04:C09`):** PRE: t-indent:18pt"> As of December 31, 2025, the Operating Partnership had the following unsecured notes outstanding ($ in thousands): | TOP: <td s  
  Row: `Notes due March 2028 $ 350,000 $ 349,104 4.125 % 4.271 %`
- **#046 (HIW `T053` `c:10-K_0000921082_000092108226000005:T053:R22:C03`):** PRE: t:18pt"> Our mortgages and notes payable consisted of the following: | TOP: December 31,  
  Row: `Variable rate term loan due 2029 (16) 200,000 —`
- **#047 (HIW `T053` `c:10-K_0000921082_000092108226000005:T053:R17:C08`):** PRE: t:18pt"> Our mortgages and notes payable consisted of the following: | TOP: December 31,  
  Row: `2.600% (2.645% effective rate) notes due 2031 (11) 399,205 399,048`
- **#048 (HIW `T018` `c:10-K_0000921082_000092108226000005:T018:R05:C20`):** PRE: ash basis, including required interest payments for those items that are interest bearing, as of December 31, 2025 (in thousands): | TOP: <td sty  
  Row: `Interest payments 717,234 158,868 144,164 117,747 82,431 64,027 149,997`
- **#049 (HIW `T018` `c:10-K_0000921082_000092108226000005:T018:R13:C05`):** PRE: ash basis, including required interest payments for those items that are interest bearing, as of December 31, 2025 (in thousands): | TOP: <td sty  
  Row: `Advances to unconsolidated affiliates (3) 15,181 15,181 — — — — —`
- **#050 (HIW `T015` `c:10-K_0000921082_000092108226000005:T015:R06:C13`):** PRE: esting activities and financing activities. The following table sets forth the changes in the Company’s cash flows (in thousands): | TOP: <td sty  
  Row: `Total Cash Flows $ 9,372 $ 2,108 $ 11,850 $ 7,264 $ (9,742)`
- **#051 (RLJ `IX_BS` `c:10-K_0001511337_000151133726000007:IX_BS:0025`):** PRE: nter"> (Amounts in thousands, except share and per share data) | TOP: December 31, <td c  
  Row: `Lease liabilities 118,189 119,102`
- **#052 (RLJ `IX_BS` `c:10-K_0001511337_000151133726000007:IX_BS:0009`):** PRE: nter"> (Amounts in thousands, except share and per share data) | TOP: December 31, <td c  
  Row: `Restricted cash reserves 31,901 23,516`
- **#053 (RLJ `IX_CF` `c:10-K_0001511337_000151133726000007:IX_CF:0020`):** PRE: mes New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Statements of Cash Flows (Amounts in thousands) | TOP: <span style="color:#000000;font-family:'Tim  
  Row: `Equity in loss (income) from unconsolidated joint ventures 100 ( 459 ) ( 419 )`
- **#054 (RLJ `IX_CF` `c:10-K_0001511337_000151133726000007:IX_CF:0032`):** PRE: mes New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Statements of Cash Flows (Amounts in thousands) | TOP: <span style="color:#000000;font-family:'Tim  
  Row: `Prepaid expense and other assets ( 849 ) 4,240 12,648`
- **#055 (RLJ `T046` `c:10-K_0001511337_000151133726000007:T046:R04:C18`):** PRE: leOfMortgageLoansTableTextBlock" id="f-878" escape="true"> The Company's mortgage loans consisted of the following (in thousands): | TOP: <td s  
  Row: `Mortgage loan (1) 4 5.39 % (4) April 2026 (5) 85,000 85,000`
- **#056 (RLJ `T046` `c:10-K_0001511337_000151133726000007:T046:R11:C23`):** PRE: leOfMortgageLoansTableTextBlock" id="f-878" escape="true"> The Company's mortgage loans consisted of the following (in thousands): | TOP: <td s  
  Row: `7 180,862 207,472`
- **#057 (RLJ `T050` `c:10-K_0001511337_000151133726000007:T050:R03:C03`):** PRE: uesOfDebtInstrumentsTableTextBlock" id="f-1046" escape="true"> The fair value of the Company's debt was as follows (in thousands): | TOP: <td  
  Row: `Senior Notes, net $ 996,401 $ 970,000 $ 994,037 $ 938,750`
- **#058 (RLJ `T048` `c:10-K_0001511337_000151133726000007:T048:R01:C03`):** PRE: true"> As of December 31, 2025, excluding extension options, the future minimum principal payments were as follows (in thousands): | TOP: 2026 <span style="color:#000000;font-family:'Times New Roman',serif;font-size:10pt;font-weigh  
  Row: `2026 $ 879,750`
- **#059 (RLJ `T048` `c:10-K_0001511337_000151133726000007:T048:R07:C03`):** PRE: true"> As of December 31, 2025, excluding extension options, the future minimum principal payments were as follows (in thousands): | TOP: 2026 <span style="color:#000000;font-family:'Times New Roman',serif;font-size:10pt;font-weigh  
  Row: `Total (1) $ 2,204,750`
- **#060 (RLJ `T048` `c:10-K_0001511337_000151133726000007:T048:R02:C03`):** PRE: true"> As of December 31, 2025, excluding extension options, the future minimum principal payments were as follows (in thousands): | TOP: 2026 <span style="color:#000000;font-family:'Times New Roman',serif;font-size:10pt;font-weigh  
  Row: `2027 500,000`
- **#061 (UAL `IX_BS` `c:10-K_0000100517_000010051726000023:IX_BS:0025`):** PRE: -align:center"> CONSOLIDATED BALANCE SHEETS (In millions, except shares) | TOP: At December 31, <  
  Row: `Total assets $ 76,448 $ 74,083`
- **#062 (UAL `IX_BS` `c:10-K_0000100517_000010051726000023:IX_BS:0045`):** PRE: -align:center"> CONSOLIDATED BALANCE SHEETS (In millions, except shares) | TOP: At December 31, <  
  Row: `Long-term obligations under operating leases 5,417 4,510`
- **#063 (UAL `IX_CF` `c:10-K_0000100517_000010051726000023:IX_CF:0014`):** PRE: amily:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">STATEMENTS OF CONSOLIDATED CASH FLOWS (In millions) | TOP: <span style="color:#000000;font-family:'T  
  Row: `Unrealized (gains) losses on investments ( 4 ) 199 ( 27 )`
- **#064 (UAL `IX_CF` `c:10-K_0000100517_000010051726000023:IX_CF:0029`):** PRE: amily:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">STATEMENTS OF CONSOLIDATED CASH FLOWS (In millions) | TOP: <span style="color:#000000;font-family:'T  
  Row: `Increase (decrease) in advance ticket sales 570 857 ( 851 )`
- **#065 (UAL `T082` `c:10-K_0000100517_000010051726000023:T082:R07:C34`):** PRE: meric contextRef="c-1" name="us-gaap:LongTermDebtTextBlock" id="f-1616" continuedAt="f-1616-1" escape="true">DEBT | TOP: <td sty  
  Row: `Other secured debt 2029 — 2035 4.00 % — 5.25 % 361 295`
- **#066 (UAL `T082` `c:10-K_0000100517_000010051726000023:T082:R05:C29`):** PRE: meric contextRef="c-1" name="us-gaap:LongTermDebtTextBlock" id="f-1616" continuedAt="f-1616-1" escape="true">DEBT | TOP: <td sty  
  Row: `2024 Term Loans (b) 2031 5.73 % 2,061 2,082`
- **#067 (UAL `T082` `c:10-K_0000100517_000010051726000023:T082:R15:C34`):** PRE: meric contextRef="c-1" name="us-gaap:LongTermDebtTextBlock" id="f-1616" continuedAt="f-1616-1" escape="true">DEBT | TOP: <td sty  
  Row: `Long-term debt, net $ 17,170 $ 21,680`
- **#068 (UAL `T035` `c:10-K_0000100517_000010051726000023:T035:R08:C03`):** PRE:  below provides a summary of the Company's current and long-term material cash requirements as of December 31, 2025 (in billions): | TOP: <td sty  
  Row: `Postretirement benefit payments and pension funding (e) 0.3 0.3 0.2 0.2 0.2 0.3`
- **#069 (UAL `T035` `c:10-K_0000100517_000010051726000023:T035:R10:C13`):** PRE:  below provides a summary of the Company's current and long-term material cash requirements as of December 31, 2025 (in billions): | TOP: <td sty  
  Row: `Total $ 22.4 $ 14.0 $ 14.7 $ 16.5 $ 15.2 $ 40.2`
- **#070 (UAL `T035` `c:10-K_0000100517_000010051726000023:T035:R10:C05`):** PRE:  below provides a summary of the Company's current and long-term material cash requirements as of December 31, 2025 (in billions): | TOP: <td sty  
  Row: `Total $ 22.4 $ 14.0 $ 14.7 $ 16.5 $ 15.2 $ 40.2`
- **#071 (EHC `IX_BS` `c:10-K_0000785161_000078516126000081:IX_BS:0026`):** PRE: Health Corporation and Subsidiaries Consolidated Balance Sheets | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;ver  
  Row: `Current portion of long-term debt $ 43.6 $ 138.6`
- **#072 (EHC `IX_BS` `c:10-K_0000785161_000078516126000081:IX_BS:0041`):** PRE: Health Corporation and Subsidiaries Consolidated Balance Sheets | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;ver  
  Row: `Long-term operating lease liabilities 196.6 189.7`
- **#073 (EHC `IX_CF` `c:10-K_0000785161_000078516126000081:IX_CF:0019`):** PRE: ncompass Health Corporation and Subsidiaries Consolidated Statements of Cash Flows | TOP: <span style="color:#000000;font-family:'Time  
  Row: `Stock-based compensation 56.5 48.3 50.6`
- **#074 (EHC `IX_CF` `c:10-K_0000785161_000078516126000081:IX_CF:0112`):** PRE: Subsidiaries Consolidated Statements of Cash Flows (Continued) | TOP: <span style="color:#000000;font-family:'T  
  Row: `Interest $ ( 133.1 ) $ ( 146.8 ) $ ( 147.7 )`
- **#075 (EHC `T089` `c:10-K_0000785161_000078516126000081:T089:R07:C08`):** PRE: 0" continuedAt="f-950-1" escape="true"> Our long-term debt outstanding consists of the following (in millions): | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;ver  
  Row: `5.75 % Senior Notes due 2025 — 99.8`
- **#076 (EHC `T095` `c:10-K_0000785161_000078516126000081:T095:R07:C03`):** PRE: %">Other Notes Payable— Our notes payable consist of the following (in millions): | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `Other notes payable $ 93.6 $ 94.5`
- **#077 (EHC `T103` `c:10-K_0000785161_000078516126000081:T103:R04:C10`):** PRE: carrying amounts and estimated fair values for our other financial instruments are presented in the following table (in millions): | TOP: <td  
  Row: `Advances under revolving credit facility $ 130.0 $ 130.0 $ 20.0 $ 20.0`
- **#078 (EHC `T093` `c:10-K_0000785161_000078516126000081:T093:R03:C03`):** PRE: may redeem the 2030 Notes, in whole or in part, at any time on or after February 1, 2025 at the redemption prices set forth below: | TOP: Period <td colspan="3" style="padding:2px 1pt;text-align:center;vertical-ali  
  Row: `2026 101.583 %`
- **#079 (EHC `T090` `c:10-K_0000785161_000078516126000081:T090:R05:C03`):** PRE: The following chart shows scheduled principal payments due on long-term debt for the next five years and thereafter (in millions): | TOP: <span style="color:#000000;font-family:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:100%;text-  
  Row: `2029 44.7 44.6`
- **#080 (EHC `T094` `c:10-K_0000785161_000078516126000081:T094:R02:C03`):** PRE: We may redeem the 2031 Notes, in whole or in part, at any time on or after April 1, 2026 at the redemption prices set forth below: | TOP: Period <td colspan="3" style="padding:2px 1pt;text-align:center;vertical-ali  
  Row: `2026 102.313 %`
- **#081 (CCI `IX_BS` `c:10-K_0001051470_000105147026000016:IX_BS:0002`):** PRE: ight:120%">CONSOLIDATED BALANCE SHEET (In millions of dollars, except par values) | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;ver  
  Row: `Cash and cash equivalents $ 99 $ 100`
- **#082 (CCI `IX_BS` `c:10-K_0001051470_000105147026000016:IX_BS:0044`):** PRE: ight:120%">CONSOLIDATED BALANCE SHEET (In millions of dollars, except par values) | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;ver  
  Row: `Current maturities of debt and other obligations 2,783 603`
- **#083 (CCI `IX_CF` `c:10-K_0001051470_000105147026000016:IX_CF:0029`):** PRE: 0pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENT OF CASH FLOWS (In millions of dollars) | TOP: <span style="color:#000000;font-family:'  
  Row: `Deferred income tax (benefit) provision — 4 9`
- **#084 (CCI `IX_CF` `c:10-K_0001051470_000105147026000016:IX_CF:0044`):** PRE: 0pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENT OF CASH FLOWS (In millions of dollars) | TOP: <span style="color:#000000;font-family:'  
  Row: `Increase (decrease) in accounts payable 17 ( 19 ) ( 9 )`
- **#085 (CCI `T047` `c:10-K_0001051470_000105147026000016:T047:R27:C15`):** PRE: n id="f-656-1" continuedAt="f-656-2"> The table below sets forth the Company's debt and other obligations as of December 31, 2025. | TOP: <td st  
  Row: `2.100% Senior Notes Feb. 2021 Apr. 2031 993 991 2.1 %`
- **#086 (CCI `T047` `c:10-K_0001051470_000105147026000016:T047:R38:C20`):** PRE: n id="f-656-1" continuedAt="f-656-2"> The table below sets forth the Company's debt and other obligations as of December 31, 2025. | TOP: <td st  
  Row: `Total unsecured debt 23,305 22,303`
- **#087 (CCI `T047` `c:10-K_0001051470_000105147026000016:T047:R16:C15`):** PRE: n id="f-656-1" continuedAt="f-656-2"> The table below sets forth the Company's debt and other obligations as of December 31, 2025. | TOP: <td st  
  Row: `2.900% Senior Notes Mar. 2022 Mar. 2027 748 746 2.9 %`
- **#088 (CCI `T016` `c:10-K_0001051470_000105147026000016:T016:R03:C13`):** PRE: nts on debt below do not consider the aforementioned expected use of proceeds from the closure of the Strategic Fiber Transaction. | TOP: <td sty  
  Row: `Debt and other long-term obligations (a) $ 4,714 $ 4,199 $ 2,634 $ 2,479 $ 772 $ 9,669 $ 24,467`
- **#089 (CCI `T049` `c:10-K_0001051470_000105147026000016:T049:R03:C31`):** PRE: Tower Revenue Notes and additional interest (of an additional approximately 5 % per annum) will accrue on the Tower Revenue Notes. | TOP: <td st  
  Row: `Scheduled principal payments and final maturities $ 4,714 (a) $ 4,199 $ 2,634 $ 2,479 $ 772 $ 9,669 $ 24,467 $ ( 130 ) $ 24,337`
- **#090 (CCI `T016` `c:10-K_0001051470_000105147026000016:T016:R05:C08`):** PRE: nts on debt below do not consider the aforementioned expected use of proceeds from the closure of the Strategic Fiber Transaction. | TOP: <td sty  
  Row: `Lease obligations (d) 521 523 526 527 524 5,108 7,729`
- **#091 (CAR `IX_BS` `c:10-K_0000723612_000072361226000012:IX_BS:0083`):** PRE: ily:'Arial',sans-serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (In millions, except par value) | TOP: As of December 31, <t  
  Row: `Total liabilities, redeemable non-controlling interests and stockholders’ equity $ 31,257 $ 29,041`
- **#092 (CAR `IX_BS` `c:10-K_0000723612_000072361226000012:IX_BS:0051`):** PRE: ily:'Arial',sans-serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (In millions, except par value) | TOP: As of December 31, <t  
  Row: `Debt 4,792 3,453`
- **#093 (CAR `IX_CF` `c:10-K_0000723612_000072361226000012:IX_CF:0111`):** PRE: Arial',sans-serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (Continued) (In millions) | TOP: <s  
  Row: `Payments on borrowings ( 24,714 ) ( 22,604 ) ( 19,220 )`
- **#094 (CAR `IX_CF` `c:10-K_0000723612_000072361226000012:IX_CF:0021`):** PRE: yle="text-align:center"> CONSOLIDATED STATEMENTS OF CASH FLOWS (In millions) | TOP: <  
  Row: `Amortization of debt financing fees 52 46 40`
- **#095 (CAR `T098` `c:10-K_0000723612_000072361226000012:T098:R16:C08`):** PRE: owing table provides a summary of debt issued by Avis Budget Rental Car Funding during the years ended December 31, 2025 and 2024: | TOP: <td colspan="3" style="padding:2px 1pt;text-a  
  Row: `February 2024 April 2028 6.23 % 52`
- **#096 (CAR `T098` `c:10-K_0000723612_000072361226000012:T098:R20:C08`):** PRE: owing table provides a summary of debt issued by Avis Budget Rental Car Funding during the years ended December 31, 2025 and 2024: | TOP: <td colspan="3" style="padding:2px 1pt;text-a  
  Row: `December 2024 (b) February 2026 9.56 % 88`
- **#097 (CAR `T098` `c:10-K_0000723612_000072361226000012:T098:R03:C08`):** PRE: owing table provides a summary of debt issued by Avis Budget Rental Car Funding during the years ended December 31, 2025 and 2024: | TOP: <td colspan="3" style="padding:2px 1pt;text-a  
  Row: `January 2025 (a) April 2028 7.59 % 75`
- **#098 (CAR `T095` `c:10-K_0000723612_000072361226000012:T095:R02:C03`):** PRE: uedAt="f-1413-1" escape="true"> The following table provides contractual maturities of our corporate debt as of December 31, 2025: | TOP: Year Amount <t  
  Row: `2026 (a) $ 24`
- **#099 (CAR `T095` `c:10-K_0000723612_000072361226000012:T095:R03:C03`):** PRE: uedAt="f-1413-1" escape="true"> The following table provides contractual maturities of our corporate debt as of December 31, 2025: | TOP: Year Amount <t  
  Row: `2027 668`
- **#100 (CAR `T095` `c:10-K_0000723612_000072361226000012:T095:R05:C03`):** PRE: uedAt="f-1413-1" escape="true"> The following table provides contractual maturities of our corporate debt as of December 31, 2025: | TOP: Year Amount <t  
  Row: `2029 1,322`
- **#101 (IRDM `IX_BS` `c:10-K_0001418819_000141881926000009:IX_BS:0051`):** PRE: ew Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Balance Sheets (In thousands, except per share data) | TOP: <td colspan="3" style="padding:2px 1pt;text-align:center;ve  
  Row: `Total liabilities and stockholders’ equity $ 2,531,009 $ 2,671,471`
- **#102 (IRDM `IX_BS` `c:10-K_0001418819_000141881926000009:IX_BS:0034`):** PRE: ew Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Balance Sheets (In thousands, except per share data) | TOP: <td colspan="3" style="padding:2px 1pt;text-align:center;ve  
  Row: `Long-term secured debt, net 1,757,124 1,757,767`
- **#103 (IRDM `IX_CF` `c:10-K_0001418819_000141881926000009:IX_CF:0048`):** PRE: mily:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Statements of Cash Flows (In thousands) | TOP: <span style="color:#000000;font-  
  Row: `Net cash provided by operating activities 400,073 375,955 314,913`
- **#104 (IRDM `IX_CF` `c:10-K_0001418819_000141881926000009:IX_CF:0063`):** PRE: mily:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Statements of Cash Flows (In thousands) | TOP: <span style="color:#000000;font-  
  Row: `Borrowings under the Term Loan — 419,783 63,940`
- **#105 (IRDM `T028` `c:10-K_0001418819_000141881926000009:T028:R04:C08`):** PRE: The following table presents the interest and amortization of deferred financing fees related to the Term Loan: | TOP: <td co  
  Row: `Total interest incurred $ 98,128 $ 102,758 $ 102,321`
- **#106 (IRDM `T028` `c:10-K_0001418819_000141881926000009:T028:R06:C08`):** PRE: The following table presents the interest and amortization of deferred financing fees related to the Term Loan: | TOP: <td co  
  Row: `Capitalized interest $ 4,599 $ 5,042 $ 5,086`
- **#107 (IRDM `T028` `c:10-K_0001418819_000141881926000009:T028:R04:C13`):** PRE: The following table presents the interest and amortization of deferred financing fees related to the Term Loan: | TOP: <td co  
  Row: `Total interest incurred $ 98,128 $ 102,758 $ 102,321`
- **#108 (IRDM `T029` `c:10-K_0001418819_000141881926000009:T029:R10:C03`):** PRE: following table presents future minimum principal repayments with respect to the Term Loan existing at December 31, 2025, by year: | TOP: Year ending December 31, <td colspan="3" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `Less: Original issuance discount 14,194`
- **#109 (IRDM `T029` `c:10-K_0001418819_000141881926000009:T029:R05:C03`):** PRE: following table presents future minimum principal repayments with respect to the Term Loan existing at December 31, 2025, by year: | TOP: Year ending December 31, <td colspan="3" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `2028 18,260`
- **#110 (IRDM `T029` `c:10-K_0001418819_000141881926000009:T029:R06:C03`):** PRE: following table presents future minimum principal repayments with respect to the Term Loan existing at December 31, 2025, by year: | TOP: Year ending December 31, <td colspan="3" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `2029 18,260`
- **#111 (OHI `IX_BS` `c:10-K_0000888491_000088849126000008:IX_BS:0045`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;ove  
  Row: `Senior notes and other unsecured borrowings – net 4,014,011 4,595,549`
- **#112 (OHI `IX_BS` `c:10-K_0000888491_000088849126000008:IX_BS:0040`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;ove  
  Row: `Total assets $ 10,049,059 $ 9,897,891`
- **#113 (OHI `IX_CF` `c:10-K_0000888491_000088849126000008:IX_CF:0029`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;ov  
  Row: `Interest paid-in-kind ​ ( 13,590 ) ​ ​ ( 11,463 ) ​ ​ ( 11,365 )`
- **#114 (OHI `IX_CF` `c:10-K_0000888491_000088849126000008:IX_CF:0070`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;ov  
  Row: `Capital improvements to real estate investments ​ ( 80,869 ) ​ ( 37,757 ) ​ ( 38,011 )`
- **#115 (OHI `T272` `c:10-K_0000888491_000088849126000008:T272:R31:C05`):** PRE: yxy4FYRQ_ebQ" continuedAt="Tb_fGweACNND0yxy4FYRQ_ebQ_cont1" escape="true"> The following is a summary of our long-term borrowings: | TOP: ​ <div style="height:1pt;overflow:hidden;ov  
  Row: `Total senior notes and other unsecured borrowings – net ​ ​ ​ ​ 4,014,011 ​ 4,595,549`
- **#116 (OHI `T272` `c:10-K_0000888491_000088849126000008:T272:R15:C03`):** PRE: yxy4FYRQ_ebQ" continuedAt="Tb_fGweACNND0yxy4FYRQ_ebQ_cont1" escape="true"> The following is a summary of our long-term borrowings: | TOP: ​ <div style="height:1pt;overflow:hidden;ov  
  Row: `Revolving Credit Facility (3) 2029 SOFR + 1.05 % ​ 242,000 ​ —`
- **#117 (OHI `T272` `c:10-K_0000888491_000088849126000008:T272:R21:C01`):** PRE: yxy4FYRQ_ebQ" continuedAt="Tb_fGweACNND0yxy4FYRQ_ebQ_cont1" escape="true"> The following is a summary of our long-term borrowings: | TOP: ​ <div style="height:1pt;overflow:hidden;ov  
  Row: `2028 notes (3) 2028 4.75 % ​ 550,000 ​ 550,000`
- **#118 (OHI `T282` `c:10-K_0000888491_000088849126000008:T282:R03:C01`):** PRE: unsecured borrowings, for each of the five years following December 31, 2025 and the aggregate due thereafter are set forth below: | TOP: ​ <div style="height:1pt;overflow:hidden;ov  
  Row: `2027 ​ 700,000`
- **#119 (OHI `T282` `c:10-K_0000888491_000088849126000008:T282:R08:C01`):** PRE: unsecured borrowings, for each of the five years following December 31, 2025 and the aggregate due thereafter are set forth below: | TOP: ​ <div style="height:1pt;overflow:hidden;ov  
  Row: `Total ​ $ 4,292,000`
- **#120 (OHI `T282` `c:10-K_0000888491_000088849126000008:T282:R06:C01`):** PRE: unsecured borrowings, for each of the five years following December 31, 2025 and the aggregate due thereafter are set forth below: | TOP: ​ <div style="height:1pt;overflow:hidden;ov  
  Row: `2030 ​ 600,000`
- **#121 (XHR `IX_BS` `c:10-K_0001616000_000162828026011060:IX_BS:0014`):** PRE: -family:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">2025, 2024 and 2023 (Dollar amounts in thousands) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom  
  Row: `Restricted cash 82,682 65,381 58,350`
- **#122 (XHR `IX_BS` `c:10-K_0001616000_000162828026011060:IX_BS:0011`):** PRE: -family:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">2025, 2024 and 2023 (Dollar amounts in thousands) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom  
  Row: `Cash and cash equivalents $ 140,427 $ 78,201 $ 164,725`
- **#123 (XHR `IX_CF` `c:10-K_0001616000_000162828026011060:IX_CF:0018`):** PRE: -family:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">2025, 2024 and 2023 (Dollar amounts in thousands) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom"  
  Row: `Gain on sale of investment properties ( 39,953 ) ( 1,628 ) —`
- **#124 (XHR `IX_CF` `c:10-K_0001616000_000162828026011060:IX_CF:0128`):** PRE: -family:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">2025, 2024 and 2023 (Dollar amounts in thousands) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom  
  Row: `Accrued capital expenditures $ 3,740 $ 12,599 $ 4,680`
- **#125 (XHR `T047` `c:10-K_0001616000_000162828026011060:T047:R03:C03`):** PRE: cial instruments presented at carrying values in the consolidated balance sheets as of December 31, 2025 and 2024, (in thousands): | TOP: <td  
  Row: `Total Mortgage and Term Loans $ 534,847 $ 525,495 $ 439,278 $ 425,429`
- **#126 (XHR `T042` `c:10-K_0001616000_000162828026011060:T042:R05:C06`):** PRE: xtBlock" id="f-689" escape="true"> Debt as of December 31, 2025 and 2024 consisted of the following (dollar amounts in thousands): | TOP: <td st  
  Row: `Andaz Napa Fixed (3) 5.72 % 1/19/2028 54,081 55,000`
- **#127 (XHR `T042` `c:10-K_0001616000_000162828026011060:T042:R04:C19`):** PRE: xtBlock" id="f-689" escape="true"> Debt as of December 31, 2025 and 2024 consisted of the following (dollar amounts in thousands): | TOP: <td st  
  Row: `Marriott San Francisco Airport Waterfront Fixed 4.63 % 5/1/2027 103,732 105,972`
- **#128 (XHR `T021` `c:10-K_0001616000_000162828026011060:T021:R04:C09`):** PRE: /div> Debt as of December 31, 2025 and December 31, 2024 consisted of the following (dollars in thousands): | TOP: <td st  
  Row: `Marriott San Francisco Airport Waterfront Fixed 4.63 % 5/1/2027 103,732 105,972`
- **#129 (XHR `T043` `c:10-K_0001616000_000162828026011060:T043:R08:C03`):** PRE: >The following table shows scheduled principal payments and debt maturities for the next five years and thereafter (in thousands): | TOP: <span style="color:#000000;font-fam  
  Row: `Total Debt $ 1,434,847 5.51 %`
- **#130 (XHR `T021` `c:10-K_0001616000_000162828026011060:T021:R06:C17`):** PRE: /div> Debt as of December 31, 2025 and December 31, 2024 consisted of the following (dollars in thousands): | TOP: <td st  
  Row: `Total Mortgage Loans 4.89 % (4) $ 209,847 $ 214,278`
- **#131 (OXY `IX_BS` `c:10-K_0000797468_000162828026009059:IX_BS:0035`):** PRE: 4pt;font-weight:700;line-height:100%">Consolidated Balance Sheets Occidental Petroleum Corporation and Subsidiaries | TOP: December 31, <td colspan="3" style="pad  
  Row: `Current maturities of long-term debt $ 1,773 $ 1,138`
- **#132 (OXY `IX_BS` `c:10-K_0000797468_000162828026009059:IX_BS:0075`):** PRE: 4pt;font-weight:700;line-height:100%">Consolidated Balance Sheets Occidental Petroleum Corporation and Subsidiaries | TOP: December 31, <td colspan="3" style="pad  
  Row: `TOTAL LIABILITIES AND EQUITY $ 84,186 $ 85,445`
- **#133 (OXY `IX_CF` `c:10-K_0000797468_000162828026009059:IX_CF:0054`):** PRE: eight:700;line-height:100%">Consolidated Statements of Cash Flows Occidental Petroleum Corporation and Subsidiaries | TOP: <span style="color  
  Row: `Capital expenditures ( 6,427 ) ( 6,263 ) ( 5,696 )`
- **#134 (OXY `IX_CF` `c:10-K_0000797468_000162828026009059:IX_CF:0043`):** PRE: eight:700;line-height:100%">Consolidated Statements of Cash Flows Occidental Petroleum Corporation and Subsidiaries | TOP: <span style="color  
  Row: `Operating cash flow from continuing operations 9,606 10,519 10,235`
- **#135 (OXY `T270` `c:10-K_0000797468_000162828026009059:T270:R34:C03`):** PRE: id="f-1050" continuedAt="f-1050-1" escape="true"> As of December 31, 2025 and 2024, the Company’s debt consisted of the following: | TOP: <span style="color:#000000;font-family:'Arial',sans-serif;font-size:9.5pt;font-style:  
  Row: `4.300 % senior notes due 2039 247 247`
- **#136 (OXY `T270` `c:10-K_0000797468_000162828026009059:T270:R17:C03`):** PRE: id="f-1050" continuedAt="f-1050-1" escape="true"> As of December 31, 2025 and 2024, the Company’s debt consisted of the following: | TOP: <span style="color:#000000;font-family:'Arial',sans-serif;font-size:9.5pt;font-style:  
  Row: `6.375 % senior notes due 2028 578 578`
- **#137 (OXY `T270` `c:10-K_0000797468_000162828026009059:T270:R09:C06`):** PRE: id="f-1050" continuedAt="f-1050-1" escape="true"> As of December 31, 2025 and 2024, the Company’s debt consisted of the following: | TOP: <span style="color:#000000;font-family:'Arial',sans-serif;font-size:9.5pt;font-style:  
  Row: `8.500 % senior notes due 2027 489 489`
- **#138 (OXY `T273` `c:10-K_0000797468_000162828026009059:T273:R15:C05`):** PRE: nt-weight:700;line-height:100%">FINANCIAL STATEMENTS FOOTNOTES | TOP: <span style="color:#000000;font-family:'Arial',sans-serif;font-size:9.5pt;font-style:  
  Row: `Less current maturities of long-term debt ( 1,575 ) ( 1,003 )`
- **#139 (OXY `T135` `c:10-K_0000797468_000162828026009059:T135:R06:C07`):** PRE: ions as of December 31, 2025. Commitments related to discontinued operations and liabilities of held for sale assets are excluded. | TOP: <td colspan="3" rowspan="2" style="background-color:#ffffff;border-top:1pt solid #000000;padding:2px  
  Row: `Expected interest payments on debt (b) 11,616 1,213 2,197 1,884 6,322`
- **#140 (OXY `T135` `c:10-K_0000797468_000162828026009059:T135:R09:C11`):** PRE: ions as of December 31, 2025. Commitments related to discontinued operations and liabilities of held for sale assets are excluded. | TOP: <td colspan="3" rowspan="2" style="background-color:#ffffff;border-top:1pt solid #000000;padding:2px  
  Row: `Other long-term liabilities (d) 3,057 — 702 244 2,111`
- **#141 (MSGE `IX_BS` `c:10-K_0001952073_000162828026056286:IX_BS:0030`):** PRE: 100%"> F - 4 | TOP: <span style="color:#000000;font-family:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:100%"  
  Row: `Long-term debt, current 30,469 30,469`
- **#142 (MSGE `IX_BS` `c:10-K_0001952073_000162828026056286:IX_BS:0001`):** PRE: 100%"> F - 4 | TOP: <span style="color:#000000;font-family:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:100%"  
  Row: `Cash, cash equivalents and restricted cash $ 294,158 $ 43,538`
- **#143 (MSGE `IX_CF` `c:10-K_0001952073_000162828026056286:IX_CF:0032`):** PRE: 100%"> F - 7 | TOP: <td colspan="21" style="padding:1.5pt 1pt;te  
  Row: `Prepaid expenses and other current and non-current assets ( 51,625 ) ( 42,826 ) ( 44,195 )`
- **#144 (MSGE `IX_CF` `c:10-K_0001952073_000162828026056286:IX_CF:0024`):** PRE: 100%"> F - 7 | TOP: <td colspan="21" style="padding:1.5pt 1pt;te  
  Row: `Other non-cash adjustments ( 2 ) 762 2,286`
- **#145 (MSGE `T045` `c:10-K_0001952073_000162828026056286:T045:R04:C08`):** PRE: es the presentation of the outstanding balances under the Company’s credit and other debt agreements as of June 30, 2026 and 2025: | TOP: <span style="color:#000000;font-fa  
  Row: `National Properties Term Loan Facility $ 30,469 $ 30,469`
- **#146 (MSGE `T046` `c:10-K_0001952073_000162828026056286:T046:R08:C08`):** PRE: -7" decimals="-3" name="us-gaap:LongTermDebtCurrent" format="ixt:num-dot-decimal" scale="3" id="f-707">30,469 | TOP: <td  
  Row: `Long-term debt, net of deferred financing costs $ 548,438 $ ( 8,104 ) $ 540,334 $ 578,906 $ ( 10,126 ) $ 568,780`
- **#147 (MSGE `T046` `c:10-K_0001952073_000162828026056286:T046:R05:C28`):** PRE: -7" decimals="-3" name="us-gaap:LongTermDebtCurrent" format="ixt:num-dot-decimal" scale="3" id="f-707">30,469 | TOP: <td  
  Row: `National Properties Term Loan Facility $ 548,438 $ ( 8,104 ) $ 540,334 $ 578,906 $ ( 10,126 ) $ 568,780`
- **#148 (MSGE `T017` `c:10-K_0001952073_000162828026056286:T017:R04:C18`):** PRE: %">Contractual Obligations As of June 30, 2026, the approximate future payments under our contractual obligations were as follows: | TOP: <td  
  Row: `Debt repayments (b) 578,907 30,469 60,938 487,500 —`
- **#149 (MSGE `T018` `c:10-K_0001952073_000162828026056286:T018:R07:C13`):** PRE: ine-height:120%">Off Balance Sheet Arrangements As of June 30, 2026, the Company had the following off balance sheet arrangements: | TOP: <td st  
  Row: `Total commitments $ 29,857 $ 11,487 $ 10,834 $ 10,442 $ 3,466 $ — $ 66,086`
- **#150 (MSGE `T017` `c:10-K_0001952073_000162828026056286:T017:R03:C08`):** PRE: %">Contractual Obligations As of June 30, 2026, the approximate future payments under our contractual obligations were as follows: | TOP: <td  
  Row: `Leases (a) $ 1,073,265 $ 47,500 $ 119,160 $ 127,003 $ 779,602`
- **#151 (BALL `IX_BS` `c:10-K_0000009389_000110465926017410:IX_BS:0003`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;position:  
  Row: `Cash and cash equivalents ​ $ 1,212 ​ $ 885`
- **#152 (BALL `IX_BS` `c:10-K_0000009389_000110465926017410:IX_BS:0002`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;position:  
  Row: `Cash and cash equivalents ​ $ 1,212 ​ $ 885`
- **#153 (BALL `IX_CF` `c:10-K_0000009389_000110465926017410:IX_CF:0010`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;posit  
  Row: `Deferred tax provision (benefit) ​ ​ 60 ​ ​ 143 ​ ​ ( 67 )`
- **#154 (BALL `IX_CF` `c:10-K_0000009389_000110465926017410:IX_CF:0007`):** PRE: "> | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;posit  
  Row: `Business consolidation and other activities ​ ​ ( 41 ) ​ ​ 420 ​ ​ 133`
- **#155 (BALL `T173` `c:10-K_0000009389_000110465926017410:T173:R05:C03`):** PRE: ding, consisted of the following: ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;position  
  Row: `5.25 % due July 2025 ​ $ — ​ $ 189`
- **#156 (BALL `T173` `c:10-K_0000009389_000110465926017410:T173:R07:C03`):** PRE: ding, consisted of the following: ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;position  
  Row: `1.50 %, euro denominated, due March 2027 ​ ​ 646 ​ ​ 569`
- **#157 (BALL `T173` `c:10-K_0000009389_000110465926017410:T173:R11:C03`):** PRE: ding, consisted of the following: ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;position  
  Row: `3.125 % due September 2031 ​ ​ 850 ​ ​ 850`
- **#158 (BALL `T174` `c:10-K_0000009389_000110465926017410:T174:R05:C01`):** PRE: 25, are as follows: ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;position  
  Row: `2028 ​ ​ 1`
- **#159 (BALL `T174` `c:10-K_0000009389_000110465926017410:T174:R04:C01`):** PRE: 25, are as follows: ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;position  
  Row: `2027 ​ ​ 649`
- **#160 (BALL `T174` `c:10-K_0000009389_000110465926017410:T174:R11:C01`):** PRE: 25, are as follows: ​ | TOP: ​ <div style="height:1pt;overflow:hidden;overflow-wrap:break-word;position  
  Row: `Less: Current portion of long-term debt ​ ​ ( 2 )`
- **#161 (CC `IX_BS` `c:10-K_0001627223_000119312526065201:IX_BS:0135`):** PRE: alic;font-kerning:none;min-width:fit-content;">Revised Consolidated Balance Sheets | TOP:   
  Row: `Total liabilities and equity $ 8,251 $ ( 10 ) $ 8,241`
- **#162 (CC `IX_BS` `c:10-K_0001627223_000119312526065201:IX_BS:0089`):** PRE: f;font-kerning:none;min-width:fit-content;"> | TOP:   
  Row: `Operating lease liabilities $ 203 $ ( 6 ) $ 197`
- **#163 (CC `IX_CF` `c:10-K_0001627223_000119312526065201:IX_CF:0024`):** PRE: -serif;font-style:italic;font-kerning:none;min-width:fit-content;">(Dollars in millions) | TOP: <td style="width:1.3%;box-sizing:content-box;  
  Row: `Asset-related charges 32 27 95`
- **#164 (CC `IX_CF` `c:10-K_0001627223_000119312526065201:IX_CF:0039`):** PRE: -serif;font-style:italic;font-kerning:none;min-width:fit-content;">(Dollars in millions) | TOP: <td style="width:1.3%;box-sizing:content-box;  
  Row: `Accounts and notes receivable, net 106 ( 139 ) ( 14 )`
- **#165 (CC `T115` `c:10-K_0001627223_000119312526065201:T115:R14:C01`):** PRE: 'Arial Narrow',sans-serif;font-kerning:none;min-width:fit-content;">December 31, 2025 and 2024. | TOP:   
  Row: `Other 9 11`
- **#166 (CC `T117` `c:10-K_0001627223_000119312526065201:T117:R13:C01`):** PRE: , and are classified as Level 2 financial instruments in the fair value hierarchy. | TOP:   
  Row: `Less: Unamortized debt issuance costs ( 20 ) ( 24 )`
- **#167 (CC `T115` `c:10-K_0001627223_000119312526065201:T115:R09:C01`):** PRE: 'Arial Narrow',sans-serif;font-kerning:none;min-width:fit-content;">December 31, 2025 and 2024. | TOP:   
  Row: `4.625 % due November 2029 620 620`
- **#168 (CC `T116` `c:10-K_0001627223_000119312526065201:T116:R07:C02`):** PRE: Company’s debt principal maturities for the next five years and thereafter. | TOP: <td style="width:1%;box-sizing:con  
  Row: `Thereafter 1,598 6 115 — — 1,719`
- **#169 (CC `T116` `c:10-K_0001627223_000119312526065201:T116:R02:C01`):** PRE: Company’s debt principal maturities for the next five years and thereafter. | TOP: <td style="width:1%;box-sizing:con  
  Row: `2026 $ 11 $ 12 $ 7 $ 10 $ 9 $ 49`
- **#170 (CC `T116` `c:10-K_0001627223_000119312526065201:T116:R08:C02`):** PRE: Company’s debt principal maturities for the next five years and thereafter. | TOP: <td style="width:1%;box-sizing:con  
  Row: `Total payments 4,037 45 150 10 9 4,251`
- **#171 (GOGO `IX_BS` `c:10-K_0001537054_000119312526082487:IX_BS:0042`):** PRE: le:italic;font-kerning:none;min-width:fit-content;">(in thousands, except share and per share data) | TOP: <tr style=  
  Row: `Long-term debt 833,579 831,581`
- **#172 (GOGO `IX_BS` `c:10-K_0001537054_000119312526082487:IX_BS:0030`):** PRE: le:italic;font-kerning:none;min-width:fit-content;">(in thousands, except share and per share data) | TOP: <tr style=  
  Row: `Total assets $ 1,303,772 $ 1,229,231`
- **#173 (GOGO `IX_CF` `c:10-K_0001537054_000119312526082487:IX_CF:0067`):** PRE: t-family:Times New Roman;font-style:italic;font-kerning:none;min-width:fit-content;">(in thousands) | TOP: <td style="width:1.46%;box-sizing:content-box  
  Row: `Acquisition of intangible assets ( 15,784 ) ( 13,551 ) ( 7,821 )`
- **#174 (GOGO `IX_CF` `c:10-K_0001537054_000119312526082487:IX_CF:0049`):** PRE: t-family:Times New Roman;font-style:italic;font-kerning:none;min-width:fit-content;">(in thousands) | TOP: <td style="width:1.46%;box-sizing:content-box  
  Row: `Accrued liabilities 21,870 11,153 4,351`
- **#175 (GOGO `T014` `c:10-K_0001537054_000119312526082487:T014:R04:C05`):** PRE: riods set forth below (in thousands) : | TOP: <td style="width:1.399%;box-sizing:conten  
  Row: `Non-cash charges and credits 118,938 56,179 (4,410 )`
- **#176 (GOGO `T042` `c:10-K_0001537054_000119312526082487:T042:R04:C02`):** PRE: ;">was as follows ( in thousands ): | TOP: <td style="width:1%;box-sizing:c  
  Row: `HPS Term Loan Facility 243,273 244,469`
- **#177 (GOGO `T042` `c:10-K_0001537054_000119312526082487:T042:R06:C02`):** PRE: ;">was as follows ( in thousands ): | TOP: <td style="width:1%;box-sizing:c  
  Row: `Less: current portion of long-term debt ( 2,500 ) ( 2,500 )`
- **#178 (GOGO `T012` `c:10-K_0001537054_000119312526082487:T012:R11:C04`):** PRE: of December 31, 2025 (in thousands) . | TOP: <td style="width:1.08%;  
  Row: `Other long-term obligations (7) 46,745 15,734 5,376 1,757 23,878`
- **#179 (GOGO `T012` `c:10-K_0001537054_000119312526082487:T012:R10:C01`):** PRE: of December 31, 2025 (in thousands) . | TOP: <td style="width:1.08%;  
  Row: `Estimated earnout obligation (6) 40,437 40,437 — — —`
- **#180 (GOGO `T012` `c:10-K_0001537054_000119312526082487:T012:R12:C02`):** PRE: of December 31, 2025 (in thousands) . | TOP: <td style="width:1.08%;  
  Row: `Total $ 1,815,191 $ 525,572 $ 1,225,332 $ 29,941 $ 34,346`
- **#181 (PENN `IX_BS` `c:10-K_0000921738_000092173826000008:IX_BS:0046`):** PRE: oman',serif;font-size:10pt;font-weight:700;line-height:120%">PENN ENTERTAINMENT, INC. AND SUBSIDIARIES CONSOLIDATED BALANCE SHEETS | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;vert  
  Row: `Long-term debt, net of current maturities, debt discount, and debt issuance costs 2,848.9 2,732.5`
- **#182 (PENN `IX_BS` `c:10-K_0000921738_000092173826000008:IX_BS:0003`):** PRE: oman',serif;font-size:10pt;font-weight:700;line-height:120%">PENN ENTERTAINMENT, INC. AND SUBSIDIARIES CONSOLIDATED BALANCE SHEETS | TOP: <td colspan="9" style="padding:2px 1pt;text-align:center;vert  
  Row: `Cash and cash equivalents $ 686.6 $ 706.6`
- **#183 (PENN `IX_CF` `c:10-K_0000921738_000092173826000008:IX_CF:0035`):** PRE: pt;font-weight:700;line-height:120%">PENN ENTERTAINMENT, INC. AND SUBSIDIARIES CONSOLIDATED STATEMENTS OF CASH FLOWS | TOP: <span style="color:#000000;font-family:'Tim  
  Row: `Deferred income taxes 26.9 ( 58.1 ) ( 32.7 )`
- **#184 (PENN `IX_CF` `c:10-K_0000921738_000092173826000008:IX_CF:0018`):** PRE: pt;font-weight:700;line-height:120%">PENN ENTERTAINMENT, INC. AND SUBSIDIARIES CONSOLIDATED STATEMENTS OF OPERATIONS | TOP: <span style="color:#000000;font-family:'T  
  Row: `Gain on Barstool Acquisition, net — — 83.4`
- **#185 (PENN `T060` `c:10-K_0000921738_000092173826000008:T060:R04:C13`):** PRE: ize:10pt;font-style:italic;font-weight:700;line-height:120%">Interest expense, net The table below presents interest expense, net: | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom  
  Row: `Capitalized interest ( 41.8 ) ( 16.6 ) ( 4.9 )`
- **#186 (PENN `T061` `c:10-K_0000921738_000092173826000008:T061:R04:C03`):** PRE: 1pt 2px 0;text-align:right;vertical-align:bottom"/> The table below presents interest expense related to the Convertible Notes: | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom  
  Row: `Amortization of debt issuance costs 1.1 1.8 1.7`
- **#187 (PENN `T059` `c:10-K_0000921738_000092173826000008:T059:R06:C03`):** PRE: me="us-gaap:ConvertibleDebtTableTextBlock" id="f-1263" escape="true"> The Convertible Notes consisted of the following components: | TOP: <span style="color:#000000;font-family:'Times New Roman',serif;font-size  
  Row: `Net carrying amount $ 106.5 $ 327.9`
- **#188 (PENN `T027` `c:10-K_0000921738_000092173826000008:T027:R03:C20`):** PRE: >Other Contractual Cash Obligations The following table presents our other contractual cash obligations as of December 31, 2025: | TOP: <td st  
  Row: `Purchase obligations $ 473.4 $ 268.5 $ 74.6 $ 36.6 $ 26.5 $ 21.2 $ 46.0`
- **#189 (PENN `T027` `c:10-K_0000921738_000092173826000008:T027:R05:C20`):** PRE: >Other Contractual Cash Obligations The following table presents our other contractual cash obligations as of December 31, 2025: | TOP: <td st  
  Row: `Total $ 476.1 $ 268.8 $ 74.9 $ 36.8 $ 26.7 $ 21.4 $ 47.5`
- **#190 (PENN `T027` `c:10-K_0000921738_000092173826000008:T027:R05:C03`):** PRE: >Other Contractual Cash Obligations The following table presents our other contractual cash obligations as of December 31, 2025: | TOP: <td st  
  Row: `Total $ 476.1 $ 268.8 $ 74.9 $ 36.8 $ 26.7 $ 21.4 $ 47.5`
- **#191 (LYV `IX_BS` `c:10-K_0001335258_000133525826000009:IX_BS:0045`):** PRE: imes New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">LIVE NATION ENTERTAINMENT, INC. CONSOLIDATED BALANCE SHEETS | TOP: December 31, <td c  
  Row: `Long-term operating lease liabilities 2,036,974 1,680,266`
- **#192 (LYV `IX_BS` `c:10-K_0001335258_000133525826000009:IX_BS:0043`):** PRE: imes New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">LIVE NATION ENTERTAINMENT, INC. CONSOLIDATED BALANCE SHEETS | TOP: December 31, <td c  
  Row: `Long-term debt, net 7,612,018 6,177,168`
- **#193 (LYV `IX_CF` `c:10-K_0001335258_000133525826000009:IX_CF:0101`):** PRE: font-weight:700;line-height:120%">LIVE NATION ENTERTAINMENT, INC. CONSOLIDATED STATEMENTS OF CASH FLOWS | TOP: <span style="color:#000000;font-family:'Time  
  Row: `Distributions to noncontrolling interests ( 250,996 ) ( 245,580 ) ( 239,619 )`
- **#194 (LYV `IX_CF` `c:10-K_0001335258_000133525826000009:IX_CF:0022`):** PRE: font-weight:700;line-height:120%">LIVE NATION ENTERTAINMENT, INC. CONSOLIDATED STATEMENTS OF CASH FLOWS | TOP: <span style="color:#000000;font-family:'Time  
  Row: `Loss on extinguishment of debt 780 2,563 18,504`
- **#195 (LYV `T042` `c:10-K_0001335258_000133525826000009:T042:R20:C17`):** PRE: leOfDebtInstrumentsTextBlock" id="f-963" escape="true"> Long-term debt, which includes finance leases, consisted of the following: | TOP: <td  
  Row: `Less: unamortized discounts and debt issuance costs ( 69,011 ) ( 53,308 )`
- **#196 (LYV `T042` `c:10-K_0001335258_000133525826000009:T042:R19:C17`):** PRE: leOfDebtInstrumentsTextBlock" id="f-963" escape="true"> Long-term debt, which includes finance leases, consisted of the following: | TOP: <td  
  Row: `Total principal amount 8,268,659 6,491,377`
- **#197 (LYV `T046` `c:10-K_0001335258_000133525826000009:T046:R09:C03`):** PRE: ts the estimated fair values of our senior secured notes, senior notes and convertible senior notes at December 31, 2025 and 2024: | TOP: Estimated Fair Value at: </  
  Row: `4.75% Senior Notes due 2027 $ 952,765 $ 919,049`
- **#198 (LYV `T026` `c:10-K_0001335258_000133525826000009:T026:R15:C11`):** PRE: erest payments, and expected payments of contingent and deferred consideration liabilities as of December 31, 2025 are as follows: | TOP: <td st  
  Row: `Total $ 1,578,185 $ 626,702 $ 291,893 $ 202,556 $ 158,808 $ 122,717 $ 175,509`
- **#199 (LYV `T026` `c:10-K_0001335258_000133525826000009:T026:R13:C03`):** PRE: erest payments, and expected payments of contingent and deferred consideration liabilities as of December 31, 2025 are as follows: | TOP: <td st  
  Row: `Estimated interest payments $ 1,262,819 $ 341,245 $ 278,170 $ 191,266 $ 158,483 $ 122,523 $ 171,132`
- **#200 (LYV `T043` `c:10-K_0001335258_000133525826000009:T043:R05:C03`):** PRE: uritiesOfLongTermDebtTableTextBlock" id="f-994" escape="true"> Future maturities of debt at December 31, 2025 are as follows: | TOP: (in thousands) <span style="color:#000000;font  
  Row: `2029 1,119,342`
- **#201 (ACHC `IX_BS` `c:10-K_0001520697_000119312526078266:IX_BS:0055`):** PRE: ;font-size:10pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;">alance Sheets | TOP: <tr style="height:8pt;background-color  
  Row: `Total liabilities and equity $ 5,527,448 $ 5,956,915`
- **#202 (ACHC `IX_BS` `c:10-K_0001520697_000119312526078266:IX_BS:0043`):** PRE: ;font-size:10pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;">alance Sheets | TOP: <tr style="height:8pt;background-color  
  Row: `Total liabilities 3,386,896 2,766,084`
- **#203 (ACHC `IX_CF` `c:10-K_0001520697_000119312526078266:IX_CF:0047`):** PRE: t-size:10pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;">ents of Cash Flows | TOP: <td style="width:1.28%;box-sizing:content-b  
  Row: `Net cash provided by operating activities 131,898 129,693 462,340`
- **#204 (ACHC `IX_CF` `c:10-K_0001520697_000119312526078266:IX_CF:0044`):** PRE: t-size:10pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;">ents of Cash Flows | TOP: <td style="width:1.28%;box-sizing:content-b  
  Row: `Other liabilities 83,297 12,163 10,815`
- **#205 (ACHC `T062` `c:10-K_0001520697_000119312526078266:T062:R07:C08`):** PRE: h:fit-content;">December 31, 2025 and 2024 were as follows (in thousands): | TOP: <td  
  Row: `5.000% Senior Notes due 2029 $ 471,946 $ 471,125 $ 453,540 $ 439,324`
- **#206 (ACHC `T062` `c:10-K_0001520697_000119312526078266:T062:R07:C04`):** PRE: h:fit-content;">December 31, 2025 and 2024 were as follows (in thousands): | TOP: <td  
  Row: `5.000% Senior Notes due 2029 $ 471,946 $ 471,125 $ 453,540 $ 439,324`
- **#207 (ACHC `T046` `c:10-K_0001520697_000119312526078266:T046:R10:C03`):** PRE: idth:fit-content;">Long-term debt consisted of the following (in thousands): | TOP: </tr  
  Row: `5.000 % Senior Notes due 2029 475,000 475,000`
- **#208 (ACHC `T014` `c:10-K_0001520697_000119312526078266:T014:R04:C07`):** PRE: content;">The following table presents a summary of contractual obligations (dollars in thousands): | TOP: <td style="width:1.16  
  Row: `Operating lease liabilities (b) 28,158 49,518 36,658 81,936 196,270`
- **#209 (ACHC `T014` `c:10-K_0001520697_000119312526078266:T014:R04:C10`):** PRE: content;">The following table presents a summary of contractual obligations (dollars in thousands): | TOP: <td style="width:1.16  
  Row: `Operating lease liabilities (b) 28,158 49,518 36,658 81,936 196,270`
- **#210 (ACHC `T014` `c:10-K_0001520697_000119312526078266:T014:R05:C10`):** PRE: content;">The following table presents a summary of contractual obligations (dollars in thousands): | TOP: <td style="width:1.16  
  Row: `Finance lease liabilities 1,089 2,178 2,305 18,428 24,000`
- **#211 (WYNN `IX_BS` `c:10-K_0001174922_000117492226000013:IX_BS:0051`):** PRE: mes New Roman',serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (in thousands, except share data) | TOP: December 31, <td c  
  Row: `Long-term operating lease liabilities 1,629,117 1,623,890`
- **#212 (WYNN `IX_BS` `c:10-K_0001174922_000117492226000013:IX_BS:0050`):** PRE: mes New Roman',serif;font-size:9pt;font-weight:700;line-height:120%">CONSOLIDATED BALANCE SHEETS (in thousands, except share data) | TOP: December 31, <td c  
  Row: `Long-term operating lease liabilities 1,629,117 1,623,890`
- **#213 (WYNN `IX_CF` `c:10-K_0001174922_000117492226000013:IX_CF:0041`):** PRE: style="text-align:center"> CONSOLIDATED STATEMENTS OF CASH FLOWS (in thousands) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom  
  Row: `Accounts payable and accrued expenses 3,282 ( 38,923 ) 93,663`
- **#214 (WYNN `IX_CF` `c:10-K_0001174922_000117492226000013:IX_CF:0012`):** PRE: style="text-align:center"> CONSOLIDATED STATEMENTS OF CASH FLOWS (in thousands) | TOP: <td colspan="15" style="padding:2px 1pt;text-align:center;vertical-align:bottom  
  Row: `Stock-based compensation expense 91,927 59,029 64,515`
- **#215 (WYNN `T038` `c:10-K_0001174922_000117492226000013:T038:R26:C03`):** PRE: t="f-760-2"> Long-term debt consisted of the following (in thousands): | TOP: <span style="color:#000000;font-family:'Times New Roman',serif;font-size:8pt;font-weight:700;line-  
  Row: `Total long-term debt, net of current portion $ 10,537,402 $ 10,500,484`
- **#216 (WYNN `T038` `c:10-K_0001174922_000117492226000013:T038:R06:C08`):** PRE: t="f-760-2"> Long-term debt consisted of the following (in thousands): | TOP: <span style="color:#000000;font-family:'Times New Roman',serif;font-size:8pt;font-weight:700;line-  
  Row: `WML 5 1/2% Senior Notes, due 2027 750,000 750,000`
- **#217 (WYNN `T038` `c:10-K_0001174922_000117492226000013:T038:R16:C08`):** PRE: t="f-760-2"> Long-term debt consisted of the following (in thousands): | TOP: <span style="color:#000000;font-family:'Times New Roman',serif;font-size:8pt;font-weight:700;line-  
  Row: `WLV 5 1/4% Senior Notes, due 2027 880,000 880,000`
- **#218 (WYNN `T039` `c:10-K_0001174922_000117492226000013:T039:R08:C03`):** PRE: tBlock" id="f-896" escape="true"> Scheduled maturities of long-term debt as of December 31, 2025 were as follows (in thousands): | TOP: Years Ending December 31, <span style="color:#000000;font-famil  
  Row: `10,632,410`
- **#219 (WYNN `T021` `c:10-K_0001174922_000117492226000013:T021:R14:C18`):** PRE: ntractual Commitments The following table summarizes our scheduled contractual commitments as of December 31, 2025 (in thousands): | TOP: <t  
  Row: `Total contractual commitments $ 1,391,733 $ 7,243,921 $ 3,451,608 $ 6,931,332 $ 19,018,594`
- **#220 (WYNN `T039` `c:10-K_0001174922_000117492226000013:T039:R10:C03`):** PRE: tBlock" id="f-896" escape="true"> Scheduled maturities of long-term debt as of December 31, 2025 were as follows (in thousands): | TOP: Years Ending December 31, <span style="color:#000000;font-famil  
  Row: `Unamortized debt issuance costs and original issue discounts and premium, net ( 118,184 )`
- **#221 (OLN `IX_BS` `c:10-K_0000074303_000007430326000027:IX_BS:0016`):** PRE: w Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Balance Sheets ($ in millions, except per share data) | TOP: December 31,</span  
  Row: `Operating lease assets, net 298.6 302.2`
- **#222 (OLN `IX_BS` `c:10-K_0000074303_000007430326000027:IX_BS:0036`):** PRE: w Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Balance Sheets ($ in millions, except per share data) | TOP: December 31,</span  
  Row: `Current operating lease liabilities 59.7 64.8`
- **#223 (OLN `IX_CF` `c:10-K_0000074303_000007430326000027:IX_CF:0022`):** PRE: ily:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Statements of Cash Flows ($ in millions) | TOP: <td colspan="15" style="border-bottom:1pt solid #000;padding:2px 1pt;text-align  
  Row: `Qualified pension plan contributions ( 0.7 ) ( 1.3 ) ( 1.1 )`
- **#224 (OLN `IX_CF` `c:10-K_0000074303_000007430326000027:IX_CF:0033`):** PRE: ily:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">Consolidated Statements of Cash Flows ($ in millions) | TOP: <td colspan="15" style="border-bottom:1pt solid #000;padding:2px 1pt;text-align  
  Row: `Income taxes receivable/payable ( 179.8 ) ( 1.6 ) 45.8`
- **#225 (OLN `T051` `c:10-K_0000074303_000007430326000027:T051:R05:C03`):** PRE: ="f-782-2" continuedAt="f-782-3"> The following table summarizes the AR Facilities activity: | TOP: December 31, <td colspan="3" style="border-top:1pt solid #000000;padding:2px 1pt;text-align:center;vertical-a  
  Row: `Gross receivables sold 552.1`
- **#226 (OLN `T050` `c:10-K_0000074303_000007430326000027:T050:R11:C08`):** PRE: ="us-gaap:DebtDisclosureTextBlock" id="f-782" continuedAt="f-782-1" escape="true"> NOTE 11. DEBT | TOP: December 31,</span  
  Row: `Term Loan Facilities ( 5.438 % and 6.057 % at December 31, 2025 and 2024, respectively) 637.8 332.5`
- **#227 (OLN `T024` `c:10-K_0000074303_000007430326000027:T024:R09:C08`):** PRE: ne">Financing Activities During 2025 and 2024, activity with respect to our outstanding debt included: | TOP: <span style="color:#000000;font-fami  
  Row: `Total borrowings 2,755.0 1,081.9`
- **#228 (OLN `T028` `c:10-K_0000074303_000007430326000027:T028:R05:C23`):** PRE: ily:'Times New Roman',serif;font-size:10pt;font-weight:400;line-height:120%;text-decoration:underline"> Table of Contents | TOP: <td st  
  Row: `Operating leases $ 72.3 $ 113.7 $ 79.6 $ 120.7 $ 386.3`
- **#229 (OLN `T028` `c:10-K_0000074303_000007430326000027:T028:R08:C03`):** PRE: ily:'Times New Roman',serif;font-size:10pt;font-weight:400;line-height:120%;text-decoration:underline"> Table of Contents | TOP: <td st  
  Row: `Raw materials / utilities 720.2 1,187.8 1,020.3 2,631.1 5,559.4`
- **#230 (OLN `T027` `c:10-K_0000074303_000007430326000027:T027:R06:C13`):** PRE: ommitments associated with debt, contingent tax liabilities, pension and other postretirement benefits consisted of the following: | TOP: <td st  
  Row: `Contingent tax liability 7.0 16.0 2.9 3.0 28.9`
- **#231 (EQT `IX_BS` `c:10-K_0000033213_000003321326000018:IX_BS:0050`):** PRE: LANCE SHEETS DECEMBER 31, | TOP: <td colspan="3" style="padding:2px 1pt;text-align:center;ve  
  Row: `Total liabilities 14,432,726 15,552,119`
- **#232 (EQT `IX_BS` `c:10-K_0000033213_000003321326000018:IX_BS:0029`):** PRE: LANCE SHEETS DECEMBER 31, | TOP: <td colspan="3" style="padding:2px 1pt;text-align:center;ve  
  Row: `Current portion of debt $ 507,119 $ 320,800`
- **#233 (EQT `IX_CF` `c:10-K_0000033213_000003321326000018:IX_CF:0049`):** PRE: s New Roman',serif;font-size:11pt;font-weight:700;line-height:120%">STATEMENTS OF CONSOLIDATED CASH FLOWS YEARS ENDED DECEMBER 31, | TOP: <span style="color:#000000;font-family:'  
  Row: `Other current assets 45,191 ( 77,343 ) 98,907`
- **#234 (EQT `IX_CF` `c:10-K_0000033213_000003321326000018:IX_CF:0057`):** PRE: s New Roman',serif;font-size:11pt;font-weight:700;line-height:120%">STATEMENTS OF CONSOLIDATED CASH FLOWS YEARS ENDED DECEMBER 31, | TOP: <span style="color:#000000;font-family:'  
  Row: `Net cash provided by operating activities 5,125,952 2,826,973 3,178,850`
- **#235 (EQT `T070` `c:10-K_0000033213_000003321326000018:T070:R05:C23`):** PRE: tInstrumentsTextBlock" id="f-1542" escape="true"> The table below summarizes the Company's outstanding debt. | TOP: <td st  
  Row: `EQT's revolving credit facility maturing July 23, 2030 $ 75,000 $ 75,000 $ 75,000 $ 150,000 $ 150,000 $ 150,000`
- **#236 (EQT `T070` `c:10-K_0000033213_000003321326000018:T070:R17:C03`):** PRE: tInstrumentsTextBlock" id="f-1542" escape="true"> The table below summarizes the Company's outstanding debt. | TOP: <td st  
  Row: `EQT's 5.00 % notes due January 15, 2029 318,494 316,448 322,902 318,494 315,785 314,357`
- **#237 (EQT `T070` `c:10-K_0000033213_000003321326000018:T070:R18:C23`):** PRE: tInstrumentsTextBlock" id="f-1542" escape="true"> The table below summarizes the Company's outstanding debt. | TOP: <td st  
  Row: `EQM's 4.50 % notes due January 15, 2029 — — — 742,923 711,754 711,297`
- **#238 (EQT `T071` `c:10-K_0000033213_000003321326000018:T071:R14:C08`):** PRE: height:120%">. The Company repaid, redeemed or repurchased the following debt during the year ended December 31, 2025. | TOP: <td  
  Row: `Total $ 1,401,616 $ 26,684 $ 15,274 $ 1,443,574`
- **#239 (EQT `T071` `c:10-K_0000033213_000003321326000018:T071:R05:C18`):** PRE: height:120%">. The Company repaid, redeemed or repurchased the following debt during the year ended December 31, 2025. | TOP: <td  
  Row: `EQT's 3.900 % notes due October 1, 2027 (a) 233,345 ( 2,842 ) 4,070 234,573`
- **#240 (EQT `T071` `c:10-K_0000033213_000003321326000018:T071:R08:C03`):** PRE: height:120%">. The Company repaid, redeemed or repurchased the following debt during the year ended December 31, 2025. | TOP: <td  
  Row: `EQM's 4.50 % notes due January 15, 2029 (c) 8,338 27 17 8,382`
- **#241 (KRC `IX_BS` `c:10-K_0001025996_000162828026007051:IX_BS:0016`):** PRE: 0;line-height:120%">CONSOLIDATED BALANCE SHEETS (in thousands, except share data) | TOP: December 31, 2025 <td cols  
  Row: `Cash and cash equivalents 179,316 165,690`
- **#242 (KRC `IX_BS` `c:10-K_0001025996_000162828026007051:IX_BS:0034`):** PRE: 0;line-height:120%">CONSOLIDATED BALANCE SHEETS (in thousands, except share data) | TOP: December 31, 2025 <td cols  
  Row: `Unsecured debt, net 3,996,774 3,999,566`
- **#243 (KRC `IX_CF` `c:10-K_0001025996_000162828026007051:IX_CF:0002`):** PRE: mily:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (in thousands) | TOP: <  
  Row: `Net income $ 302,640 $ 232,954 $ 238,288`
- **#244 (KRC `IX_CF` `c:10-K_0001025996_000162828026007051:IX_CF:0028`):** PRE: mily:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">CONSOLIDATED STATEMENTS OF CASH FLOWS (in thousands) | TOP: <  
  Row: `Amortization of right of use ground lease assets 1,106 1,066 1,024`
- **#245 (KRC `T085` `c:10-K_0001025996_000162828026007051:T085:R06:C18`):** PRE: tes issued by the Operating Partnership and outstanding, including unamortized discounts and unamortized deferred financing costs: | TOP: <td st  
  Row: `Unsecured Senior Notes February 2027 3.350 % 3.416 % 175,000 175,000`
- **#246 (KRC `T084` `c:10-K_0001025996_000162828026007051:T084:R05:C23`):** PRE: leTextBlock" id="f-1064" continuedAt="f-1064-1" escape="true"> The following table sets forth the composition of our secured debt: | TOP: <td  
  Row: `Mortgage note payable 4.48 % 4.57 % July 2027 76,627 79,020`
- **#247 (KRC `T084` `c:10-K_0001025996_000162828026007051:T084:R05:C18`):** PRE: leTextBlock" id="f-1064" continuedAt="f-1064-1" escape="true"> The following table sets forth the composition of our secured debt: | TOP: <td  
  Row: `Mortgage note payable 4.48 % 4.57 % July 2027 76,627 79,020`
- **#248 (KRC `T088` `c:10-K_0001025996_000162828026007051:T088:R09:C03`):** PRE:  table summarizes the stated debt maturities and scheduled amortization payments for all outstanding debt as of December 31, 2025: | TOP: Year (in thousand  
  Row: `Less: unamortized net discounts and deferred financing costs (1) ( 35,983 )`
- **#249 (KRC `T088` `c:10-K_0001025996_000162828026007051:T088:R02:C03`):** PRE:  table summarizes the stated debt maturities and scheduled amortization payments for all outstanding debt as of December 31, 2025: | TOP: Year (in thousand  
  Row: `2026 $ 601,317`
- **#250 (KRC `T088` `c:10-K_0001025996_000162828026007051:T088:R07:C03`):** PRE:  table summarizes the stated debt maturities and scheduled amortization payments for all outstanding debt as of December 31, 2025: | TOP: Year (in thousand  
  Row: `Thereafter 2,400,000`
- **#251 (UHS `IX_BS` `c:10-K_0000352915_000119312526071676:IX_BS:0070`):** PRE: ld;font-size:8pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;">ALANCE SHEETS | TOP: <tr style="height:7pt;background-col  
  Row: `Long-term debt 4,004,393 4,464,482`
- **#252 (UHS `IX_BS` `c:10-K_0000352915_000119312526071676:IX_BS:0003`):** PRE: ld;font-size:8pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;">ALANCE SHEETS | TOP: <tr style="height:7pt;background-col  
  Row: `Cash and cash equivalents $ 137,797 $ 125,983`
- **#253 (UHS `IX_CF` `c:10-K_0000352915_000119312526071676:IX_CF:0095`):** PRE: t-size:10pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;">ENTS OF CASH FLOWS | TOP: <td style="width:1.261%;box-sizing:content-  
  Row: `Profit distributions to noncontrolling interests ( 11,734 ) ( 6,508 ) ( 6,830 )`
- **#254 (UHS `IX_CF` `c:10-K_0000352915_000119312526071676:IX_CF:0080`):** PRE: t-size:10pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;">ENTS OF CASH FLOWS | TOP: <td style="width:1.261%;box-sizing:content-  
  Row: `Additional borrowings 285,536 2,210,248 185,100`
- **#255 (UHS `T068` `c:10-K_0000352915_000119312526071676:T068:R14:C01`):** PRE: fDebtInstrumentsTextBlock" escape="true"> A summary of long-term debt follows: | TOP: </  
  Row: `Less-Unamortized financing costs ( 15,710 ) ( 19,825 )`
- **#256 (UHS `T068` `c:10-K_0000352915_000119312526071676:T068:R11:C01`):** PRE: fDebtInstrumentsTextBlock" escape="true"> A summary of long-term debt follows: | TOP: </  
  Row: `4.625 % Senior Secured Notes due 2029 , net of unamortized discount of $ 161 in 2025 and net of unamortized discount of $ 204 in 2024 499,839 499,796`
- **#257 (UHS `T068` `c:10-K_0000352915_000119312526071676:T068:R15:C03`):** PRE: fDebtInstrumentsTextBlock" escape="true"> A summary of long-term debt follows: | TOP: </  
  Row: `Total debt after unamortized financing costs 4,752,551 4,504,541`
- **#258 (UHS `T069` `c:10-K_0000352915_000119312526071676:T069:R06:C01`):** PRE: te scheduled maturities of our total debt outstanding as of December 31, 2025, before unamortized financing costs, are as follows: | TOP: <td style="padding-top:0in;padding-left:0in;vertical-align:bottom;padding-bottom:0in;padding-right:0in;  
  Row: `2030 812,167`
- **#259 (UHS `T069` `c:10-K_0000352915_000119312526071676:T069:R09:C01`):** PRE: te scheduled maturities of our total debt outstanding as of December 31, 2025, before unamortized financing costs, are as follows: | TOP: <td style="padding-top:0in;padding-left:0in;vertical-align:bottom;padding-bottom:0in;padding-right:0in;  
  Row: `Less-Unamortized financing costs ( 15,710 )`
- **#260 (UHS `T069` `c:10-K_0000352915_000119312526071676:T069:R08:C01`):** PRE: te scheduled maturities of our total debt outstanding as of December 31, 2025, before unamortized financing costs, are as follows: | TOP: <td style="padding-top:0in;padding-left:0in;vertical-align:bottom;padding-bottom:0in;padding-right:0in;  
  Row: `Total maturities before unamortized financing costs 4,768,261`
- **#261 (SBAC `IX_BS` `c:10-K_0001034054_000103405426000002:IX_BS:0001`):** PRE: rmal;margin: 0;padding: 0;"> | TOP: <td style="bo  
  Row: `Cash and cash equivalents $ 264,568 $ 189,841`
- **#262 (SBAC `IX_BS` `c:10-K_0001034054_000103405426000002:IX_BS:0018`):** PRE: rmal;margin: 0;padding: 0;"> | TOP: <td style="bo  
  Row: `Operating lease right-of-use assets, net 2,540,229 2,292,459`
- **#263 (SBAC `IX_CF` `c:10-K_0001034054_000103405426000002:IX_CF:0033`):** PRE: rmal;margin: 0;padding: 0;"> | TOP: <td style="border-  
  Row: `billings on uncompleted contracts, net ( 56,247 ) 18,109 44,386`
- **#264 (SBAC `IX_CF` `c:10-K_0001034054_000103405426000002:IX_CF:0008`):** PRE: rmal;margin: 0;padding: 0;"> | TOP: <td style="border-  
  Row: `Non-cash asset impairment and decommission costs 174,085 91,279 154,947`
- **#265 (SBAC `T074` `c:10-K_0001034054_000103405426000002:T074:R18:C14`):** PRE: yle: normal;font-weight: normal;margin: 0;padding: 0;"> | TOP: <td style="border-  
  Row: `2020 Senior Notes Feb. 15, 2027 1,500,000 1,488,615 1,496,240 1,500,000 1,440,270 1,493,039`
- **#266 (SBAC `T076` `c:10-K_0001034054_000103405426000002:T076:R21:C10`):** PRE: ="white-space:pre-wrap; font-size: 10pt;font-style: normal;font-weight: normal;margin: 0;padding: 0;"> ‎ | TOP: <td style="border-  
  Row: `2020 Senior Notes 3.875 % 58,125 397 58,125 383 58,125 367`
- **#267 (SBAC `T076` `c:10-K_0001034054_000103405426000002:T076:R14:C06`):** PRE: ="white-space:pre-wrap; font-size: 10pt;font-style: normal;font-weight: normal;margin: 0;padding: 0;"> ‎ | TOP: <td style="border-  
  Row: `2020-2C Tower Securities 2.328 % 14,159 — 14,159 — 14,159 —`
- **#268 (SBAC `T075` `c:10-K_0001034054_000103405426000002:T075:R05:C03`):** PRE: le="white-space:pre-wrap; font-size: 10pt;font-style: normal;font-weight: normal;margin: 0;padding: 0;"> ‎ | TOP: <td style="border-  
  Row: `2028 1,473,000`
- **#269 (SBAC `T075` `c:10-K_0001034054_000103405426000002:T075:R03:C03`):** PRE: le="white-space:pre-wrap; font-size: 10pt;font-style: normal;font-weight: normal;margin: 0;padding: 0;"> ‎ | TOP: <td style="border-  
  Row: `2026 $ 1,938,000`
- **#270 (SBAC `T075` `c:10-K_0001034054_000103405426000002:T075:R07:C03`):** PRE: le="white-space:pre-wrap; font-size: 10pt;font-style: normal;font-weight: normal;margin: 0;padding: 0;"> ‎ | TOP: <td style="border-  
  Row: `2030 23,000`
- **#271 (APA `IX_BS` `c:10-K_0001841666_000184166626000015:IX_BS:0038`):** PRE: center"> APA CORPORATION AND SUBSIDIARIES CONSOLIDATED BALANCE SHEET | TOP:   
  Row: `LONG-TERM DEBT ( Note 8 ) 4,280 5,991`
- **#272 (APA `IX_BS` `c:10-K_0001841666_000184166626000015:IX_BS:0031`):** PRE: center"> APA CORPORATION AND SUBSIDIARIES CONSOLIDATED BALANCE SHEET | TOP:   
  Row: `Current debt 213 53`
- **#273 (APA `IX_CF` `c:10-K_0001841666_000184166626000015:IX_CF:0004`):** PRE: Roman',serif;font-size:9pt;font-weight:700;line-height:120%">APA CORPORATION AND SUBSIDIARIES STATEMENT OF CONSOLIDATED CASH FLOWS | TOP: <td colspan="3" style="padding:2px 1pt;text-  
  Row: `Unrealized derivative instrument (gains) losses, net 77 8 ( 51 )`
- **#274 (APA `IX_CF` `c:10-K_0001841666_000184166626000015:IX_CF:0091`):** PRE: Roman',serif;font-size:9pt;font-weight:700;line-height:120%">APA CORPORATION AND SUBSIDIARIES STATEMENT OF CONSOLIDATED CASH FLOWS | TOP: <td colspan="3" style="padding:2px 1pt;text-  
  Row: `Fixed rate debt borrowings 846 — —`
- **#275 (APA `T085` `c:10-K_0001841666_000184166626000015:T085:R09:C03`):** PRE: stsNetTableTextBlock" id="f-898" escape="true"> The following table presents the components of the Company’s financing costs, net: | TOP: <td colspan="3" style="padding:2px 1pt;text-  
  Row: `Interest income ( 25 ) ( 12 ) ( 10 )`
- **#276 (APA `T083` `c:10-K_0001841666_000184166626000015:T083:R23:C03`):** PRE:  id="f-808" escape="true"> The following table presents the carrying value of the Company’s debt as of December 31, 2025 and 2024: | TOP:   
  Row: `Notes and debentures before unamortized discount and debt issuance costs (5)(6) 4,511 4,835`
- **#277 (APA `T083` `c:10-K_0001841666_000184166626000015:T083:R21:C03`):** PRE:  id="f-808" escape="true"> The following table presents the carrying value of the Company’s debt as of December 31, 2025 and 2024: | TOP:   
  Row: `6.75 % notes due 2055 (2) 500 —`
- **#278 (APA `T084` `c:10-K_0001841666_000184166626000015:T084:R02:C03`):** PRE: turities for the Company’s notes and debentures excluding discount and debt issuance costs as of December 31, 2025 are as follows: | TOP: (In millions)  
  Row: `2026 $ 211`
- **#279 (APA `T084` `c:10-K_0001841666_000184166626000015:T084:R07:C03`):** PRE: turities for the Company’s notes and debentures excluding discount and debt issuance costs as of December 31, 2025 are as follows: | TOP: (In millions)  
  Row: `Thereafter 3,170`
- **#280 (APA `T084` `c:10-K_0001841666_000184166626000015:T084:R08:C03`):** PRE: turities for the Company’s notes and debentures excluding discount and debt issuance costs as of December 31, 2025 are as follows: | TOP: (In millions)  
  Row: `Notes and debentures, excluding discounts and debt issuance costs $ 4,511`
- **#281 (PCG `IX_BS` `c:10-K_0001004980_000100498026000009:IX_BS:0032`):** PRE: nt-weight:700;line-height:120%">CORPORATION CONSOLIDATED BALANCE SHEETS (in millions) | TOP: <td colspan="3" s  
  Row: `Financing lease ROU asset and other 2 814`
- **#282 (PCG `IX_BS` `c:10-K_0001004980_000100498026000009:IX_BS:0053`):** PRE: nt-weight:700;line-height:120%">CORPORATION CONSOLIDATED BALANCE SHEETS (in millions) | TOP: <td colspan="3" s  
  Row: `TOTAL ASSETS $ 141,611 $ 133,660`
- **#283 (PCG `IX_CF` `c:10-K_0001004980_000100498026000009:IX_CF:0012`):** PRE: 000000;font-family:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">(in millions) | TOP: <span style="color:#000000;font-family:'  
  Row: `Allowance for equity funds used during construction ( 219 ) ( 184 ) ( 179 )`
- **#284 (PCG `IX_CF` `c:10-K_0001004980_000100498026000009:IX_CF:0094`):** PRE: 000000;font-family:'Times New Roman',serif;font-size:10pt;font-weight:700;line-height:120%">(in millions) | TOP: <span style="color:#000000;font-family:'  
  Row: `Short-term debt matured ( 1,000 ) — —`
- **#285 (PCG `T078` `c:10-K_0001004980_000100498026000009:T078:R06:C03`):** PRE: span style="color:#000000;font-family:'Times New Roman',serif;font-size:10pt;font-weight:400;line-height:112%">109 | TOP: SB 901 secu  
  Row: `Balance at December 31 $ ( 6,010 ) $ ( 6,295 )`
- **#286 (PCG `T074` `c:10-K_0001004980_000100498026000009:T074:R02:C06`):** PRE: G&E Corporation’s and the Utility’s outstanding borrowings and availability under their credit facilities as of December 31, 2025: | TOP: <td s  
  Row: `Utility revolving credit facility June 2030 $ 5,400 (1) $ ( 1,575 ) $ ( 639 ) $ 3,186`
- **#287 (PCG `T074` `c:10-K_0001004980_000100498026000009:T074:R05:C06`):** PRE: G&E Corporation’s and the Utility’s outstanding borrowings and availability under their credit facilities as of December 31, 2025: | TOP: <td s  
  Row: `Total credit facilities $ 7,800 $ ( 3,325 ) $ ( 639 ) $ 3,836`
- **#288 (PCG `T076` `c:10-K_0001004980_000100498026000009:T076:R16:C06`):** PRE: nd the Utility’s combined stated long-term debt principal repayment amounts at December 31, 2025 are reflected in the table below: | TOP: <td st  
  Row: `Total consolidated debt $ 821 $ 7,130 $ 4,015 $ 2,350 $ 4,360 $ 39,070 $ 57,746`
- **#289 (PCG `T075` `c:10-K_0001004980_000100498026000009:T075:R18:C11`):** PRE: "f-1633" continuedAt="f-1633-1" escape="true"> The following table summarizes PG&E Corporation’s and the Utility’s Long-term debt: | TOP: <t  
  Row: `2029 4.20 % - 6.10 % 2,100 2,100`
- **#290 (PCG `T075` `c:10-K_0001004980_000100498026000009:T075:R36:C03`):** PRE: "f-1633" continuedAt="f-1633-1" escape="true"> The following table summarizes PG&E Corporation’s and the Utility’s Long-term debt: | TOP: <t  
  Row: `2054 5.90 % 750 750`
- **#291 (TRGP `IX_BS` `c:10-K_0001389170_000119312526059296:IX_BS:0024`):** PRE: n style="font-kerning:none;min-width:fit-content;"> | TOP: <td sty  
  Row: `Total assets (2) $ 12,685.2 $ 7,777.8 $ 20,463.0 $ 4.2 $ 204.6 $ 20,671.8`
- **#292 (TRGP `IX_BS` `c:10-K_0001389170_000119312526059296:IX_BS:0025`):** PRE: nt-size:10pt;font-family:Times New Roman;font-kerning:none;min-width:fit-content;">ALANCE SHEETS | TOP: <tr style="height:8pt;background-color:#ffffff;word-break:break-word;white-space:pre-wrap  
  Row: `Total assets $ 25,218.4 $ 22,734.1`
- **#293 (TRGP `IX_CF` `c:10-K_0001389170_000119312526059296:IX_CF:0090`):** PRE: ;" id="consolidated_statements_cash_flows"> | TOP: <td style="width:1.22%;box-sizing:content-box;  
  Row: `Shares tendered for tax withholding obligations ( 67.3 ) ( 56.4 ) ( 55.8 )`
- **#294 (TRGP `IX_CF` `c:10-K_0001389170_000119312526059296:IX_CF:0081`):** PRE: ;" id="consolidated_statements_cash_flows"> | TOP: <td style="width:1.22%;box-sizing:content-box;  
  Row: `Principal payments of finance leases ( 76.5 ) ( 50.1 ) ( 42.9 )`
- **#295 (TRGP `T054` `c:10-K_0001389170_000119312526059296:T054:R25:C02`):** PRE:  | TOP:   
  Row: `6.250 % fixed rate, due July 2052 500.0 500.0`
- **#296 (TRGP `T024` `c:10-K_0001389170_000119312526059296:T024:R05:C03`):** PRE: font-style:italic;font-kerning:none;min-width:fit-content;">Cash Flows from Financing Activities | TOP: <tr style="height:8pt;background-color:#ffffff;word-break:break-word;white-space:pre-wrap;tex  
  Row: `Debt, including financing costs $ 3,101.1 $ 1,149.9`
- **#297 (TRGP `T054` `c:10-K_0001389170_000119312526059296:T054:R40:C01`):** PRE:  | TOP:   
  Row: `Total debt obligations $ 17,432.5 $ 14,174.6`
- **#298 (TRGP `T056` `c:10-K_0001389170_000119312526059296:T056:R07:C01`):** PRE: min-width:fit-content;">December 31, 2025, for the next five years, and in total thereafter: | TOP:   
  Row: `Total $ 17,240.2 $ 679.3 $ 750.0 $ 700.3 $ 1,750.0 $ 1,860.6 $ 11,500.0`
- **#299 (TRGP `T056` `c:10-K_0001389170_000119312526059296:T056:R06:C19`):** PRE: min-width:fit-content;">December 31, 2025, for the next five years, and in total thereafter: | TOP:   
  Row: `Partnership’s Senior unsecured notes 4,329.2 679.3 — 700.3 — 949.6 2,000.0`
- **#300 (TRGP `T056` `c:10-K_0001389170_000119312526059296:T056:R07:C10`):** PRE: min-width:fit-content;">December 31, 2025, for the next five years, and in total thereafter: | TOP:   
  Row: `Total $ 17,240.2 $ 679.3 $ 750.0 $ 700.3 $ 1,750.0 $ 1,860.6 $ 11,500.0`
