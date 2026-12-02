# M1-v1 Prospective Verdict — `FAIL` (Preserved Negative Result)

> **Date:** `2026-12-01`  
> **Frozen Commit (`m1-freeze`):** `a6ab2a5d254a3e93e9997d77623da4e767eb2025` *(untouched)*  
> **Preregistration:** [`docs/M1_PREREG.md`](./M1_PREREG.md)  
> **Evaluated Reserve Split:** [`data/splits/reserve_30.json`](../data/splits/reserve_30.json) (`SHA-256: 927ff34fc0f9e56488f29369f8f411566930667d35f2e253c22e1bca80beca28`)  
> **Frozen Run Artifacts:** [`data/runs/m1_reserve/summary.json`](../data/runs/m1_reserve/summary.json), [`data/runs/m1_reserve/m1_a_audit_300.md`](../data/runs/m1_reserve/m1_a_audit_300.md), [`data/runs/m1_reserve/m1_a_audit_300.json`](../data/runs/m1_reserve/m1_a_audit_300.json) *(preserved unmodified)*

---

## 1. Formal Prospective Verdict

Per [`docs/M1_PREREG.md`](./M1_PREREG.md) §5, **M1-v1 is formally recorded as `FAIL`**:

| M1 Gate | Preregistered Bar | Prospective Result (`reserve_30.json`, 30 Unseen Issuers) | Status |
| :--- | :--- | :--- | :---: |
| **M1-B — Raw Byte-Offset Round-Trip Integrity** | `100.0%` (`0` failures) | **`100.00%`** (`17,302 / 17,302` cells + spans; `30/30` bijective `HandleAliasMap`) | **PASS** |
| **M1-C — Zero Silent Table/Image Drops** | `0` silent drops | **`0` silent drops** across `475` target tables and `2` target images (`KSS`, `SBGI` images logged as `IMAGE_TABLE`; `DVA`/`BXP` conflicting scales logged fail-closed as `UNPARSEABLE_SCALE`) | **PASS** |
| **M1-A — Exact Typed Cell Accuracy (`N = 300`)** | `≥ 95.0%` (`≥ 285/300`); `< 90.0%` kill bar | **`FAIL` (`≤ 82.3%` ceiling pre-grading):** `53 / 300` (`17.7%`) cells auto-flagged before human grading (`UNKNOWN_PERIOD`, `WEAK_HEADER`, `SCALE_0_LARGE_USD`), plus semantic unit/footnote/header-year misses on `OK`-flagged cells (`JBLU`, `DHC`, `VNO`, `AMC`). | **FAIL** |

---

## 2. Out-of-Sample Structural Root Causes Exposed by `reserve_30.json`

Keeping `reserve_30.json` sealed caught three vendor/filing-template failure modes that rarely or never occurred in the initial 20-issuer dev cohort (`dev_20.json`):

1. **Zero-Width Space (`\u200b`) + `height:1pt` Vendor Spacer Template (`AR`, `AMC`, `CCOI`, `OI`):**
   - Full-corpus `placeholder_col_header` jumped from `63` cells (5 dev issuers) to **`888` cells** (20 reserve issuers: `AMC: 267`, `CCOI: 136`, `CHTR: 99`, `AR: 92`, `OI: 80`).
   - DFIN / Toppan / Merrill HTML templates inject zero-width spaces (`\u200b`) and hidden `height:1pt` / `overflow:hidden` spacer rows/divs inside `<table>` headers, causing `_is_header_row` to abort before reaching the real column header rows (`AR T317`, `AMC T248/T252/T253/T261`, `CCOI T142/T220`, `OI T104/T105`).
2. **Missed Scale Banners & Page-Break Table Continuations (`AAL`, `CNK`, `CHTR`, `SSP`, `BXP`, `GTN`):**
   - Full-corpus `scale0_large_usd_debt` jumped from `34` cells (dev) to **`101` cells** across 9 unseen reserve issuers (`AAL: 45`, `CNK: 18`, `SSP: 12`, `AMC: 10`, `DVA: 6`, `OI: 5`, `BXP: 2`, `GTN: 2`, `DHC: 1`).
   - Two mechanisms: (a) missed scale banners (`AAL T082`, `CNK T076`, `SSP T045`, `BXP T048`, `GTN T072`), and (b) multi-page tables split across a bare page-number / running-header break (e.g., `CHTR T024` immediately after page `51`) whose continuation `<table>` repeats neither the column headers nor the scale banner of the preceding table.
3. **Unit, Header-Year, and Standalone Footnote Leakage (`JBLU`, `DHC`, `VNO`, `AMC`):**
   - **Inline `%` cells (`JBLU T039` `#017`):** Cells where `%` sat in an adjacent `<td>` (`4.0 | %`) were misclassified as `e6 USD` instead of `PERCENT`, `scale_exp=0`.
   - **Count columns (`JBLU T020` `#018`, `DHC T060` `#087`):** Aircraft/fleet and property-count columns (`Airbus A220`, `Number of Properties`) were misclassified as `USD` instead of `COUNT`, `scale_exp=0`.
   - **Standalone footnote-marker cells (`VNO T089` `#060`):** Narrow sibling `<td>` cells holding `(2)` immediately after a numeric cell (`1,520,420 | (2)`) were parsed as separate `-2` USD cells instead of attaching `"(2)"` to the preceding cell's `footnote_refs`.
   - **Header years emitted as data (`AMC T248` `#117`):** Rows labeled `(In millions)` with bare 4-digit years (`2025`, `2024`) were parsed as data rows and emitted as `e6 USD` cells.

---

## 3. Binding Protocol Follow-Through

Per [`docs/M1_PREREG.md`](./M1_PREREG.md) §5:
- `reserve_30.json` is permanently retired as a confirmatory split and folded with `dev_20.json` into [`data/splits/dev_50.json`](../data/splits/dev_50.json) for Track B redesign.
- A fresh, strictly issuer-disjoint 30-issuer reserve split ([`data/splits/reserve_v2_30.json`](../data/splits/reserve_v2_30.json)) is sealed **prior** to fixing the three root causes and registered in [`docs/M1_V2_PREREG.md`](./M1_V2_PREREG.md) for prospective confirmation at `m1-freeze-v2`.
