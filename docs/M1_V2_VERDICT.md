# M1-v2 Prospective Verdict — `PASS (96.0%) / CONDITIONAL (94.0% Strict)` → Advance to Phase 2

> **Date:** `2026-12-01`  
> **Frozen Commit (`m1-freeze-v2`):** `0e7e5c78daab1253ad4e0a4e5b004c66e0f4617b` *(untouched)*  
> **Preregistration:** [`docs/M1_V2_PREREG.md`](./M1_V2_PREREG.md)  
> **Prior Baseline:** [`docs/M1_V1_VERDICT.md`](./M1_V1_VERDICT.md) (`m1-freeze` `a6ab2a5d254a3e93e9997d77623da4e767eb2025`, *untouched*)  
> **Evaluated Reserve Split:** [`data/splits/reserve_v2_30.json`](../data/splits/reserve_v2_30.json) (`SHA-256: 24eb8de9135ead9a6312c712ae7bec2e24fee6e021f8b4240686ae7cb81dfafa`)  
> **Frozen Run Artifacts:** [`data/runs/m1_v2_reserve/summary.json`](../data/runs/m1_v2_reserve/summary.json), [`data/runs/m1_v2_reserve/m1_a_audit_300.md`](../data/runs/m1_v2_reserve/m1_a_audit_300.md), [`data/runs/m1_v2_reserve/m1_a_audit_300.json`](../data/runs/m1_v2_reserve/m1_a_audit_300.json) *(preserved unmodified)*

---

## 1. Formal Prospective Verdict

Per [`docs/M1_V2_PREREG.md`](./M1_V2_PREREG.md), **M1-v2** was evaluated strictly out-of-sample on 30 brand-new, issuer-disjoint US domestic 10-K issuers (`reserve_v2_30.json`, PRNG seed `0x0e7e5c78daab1253`):

| M1 Gate | Preregistered Bar | Prospective Result (`reserve_v2_30.json`, 30 Unseen Issuers) | Status |
| :--- | :--- | :--- | :---: |
| **M1-B — Raw Byte-Offset Round-Trip Integrity** | `100.0%` (`0` failures) | **`100.00%`** (`15,609 / 15,609` cells + spans: `7,861` Track A, `5,299` Track B, `2,449` narrative spans; `30 / 30` bijective `HandleAliasMap`) | **PASS** |
| **M1-C — Zero Silent Table/Image Drops** | `0` silent drops | **`0` silent drops** across `374` target tables and `7` target images (`109` explicit `not_read` records: `63` `UNSUPPORTED_FORMAT`, `37` `EXCLUDED_EXHIBIT`, `7` `IMAGE_TABLE`, `2` `UNPARSEABLE_SCALE`) | **PASS** |
| **M1-A — Exact Typed Cell Accuracy (`N = 300`)** | `≥ 95.0%` PASS; `90.0%–94.9%` CONDITIONAL; `< 90.0%` FAIL | **`288 / 300` (`96.0%`)** excluding 6 borderline period labels, or **`282 / 300` (`94.0%`)** under strict period grading (`120 / 120` Track A exact; **`0` silent column shifts**). Pre-grading `OK` rose from `82.33%` (M1-v1) → `89.67%` (M1-v2). | **PASS / CONDITIONAL (Strict)** |

### Out-of-Sample Structural Lift vs. M1-v1

| Full-Corpus Anomaly Class | M1-v1 (`reserve_30`) | M1-v2 (`reserve_v2_30`) | Reduction |
| :--- | ---: | ---: | ---: |
| `scale0_large_usd_debt` | `101` cells / `9` issuers | **`18` cells / `2` issuers** (`OXY: 14`, `MSGE: 4`) | **-82.2%** |
| `placeholder_col_header` | `888` cells / `20` issuers | **`113` cells / `11` issuers** | **-87.3%** |
| `unlabeled_row` | `121` cells / `14` issuers | **`59` cells / `14` issuers** | **-51.2%** |
| `unknown_period_debt_mat` | `722` cells / `28` issuers | **`520` cells / `28` issuers** | **-28.0%** |
| `unit_other_monetary` | `0` cells / `0` issuers | **`0` cells / `0` issuers** | **0%** |

---

## 2. Audited Hard Errors (`12 / 300` Cells) & Borderline Period Labels (`6 / 300`)

Across the `N = 300` stratified audit (`60 A-BS`, `60 A-CF`, `90 B-FAC`, `90 B-MAT`), Track A achieved **`120 / 120` (`100.0%`)** with zero silent column shifts across either track. Human audit identified **12 hard semantic errors** (plus **6 borderline period-label cases** where non-period attributes or reconciliation rows emitted `UNKNOWN` period):

1. **Safety-Critical Footnote-Swallow Data Loss inside an `OK`-Flagged Row (`1` cell — `#275`):**
   - **`#275` `APA T085` (`B-FAC`, auto-flagged `OK`):** Row `Interest income | ( 25 ) | ( 12 ) | ( 10 )` across 2025/2024/2023 columns (`(In millions)`). The standalone footnote-marker heuristic matched `( 12 )` and `( 10 )` as footnote markers and swallowed both 2024 (`-$12M`) and 2023 (`-$10M`) numeric cells into `footnote_refs=('( 12 )', '( 10 )')` on the 2025 cell. **This is a silent data-loss bug and must be patched before Phase 2.**
2. **Missed Scale Banners on Distant/Item-7 Commitment Tables (`5` cells — `#139`, `#140`, `#148`, `#149`, `#150`):**
   - **`OXY T135` (`#139`, `#140`):** Contractual obligations / maturity payments (`2,197`, `2,111`) missed distant `($ in millions)` scale banner (`scale_exp=0`).
   - **`MSGE T017` / `T018` (`#148`, `#149`, `#150`):** Debt repayments (`487,500`), leases (`47,500`), and total commitments (`10,834`) missed scale banner (`scale_exp=0`); `T017` also did not recognize relative maturity headers `Year 1` and `Years 4-5`.
3. **Bare `"Maturity"` Column Typed as `USD` Instead of `YEARS` (`1` cell — `#117`):**
   - **`#117` `OHI T272` (`B-FAC`):** Column titled bare `"Maturity"` parsed 4-digit maturity year `2028` as `e3 USD` instead of `YEARS`, `scale_exp=0`.
4. **Embedded Footnote Token Emitted as Negative `USD` (`1` cell — `#126`):**
   - **`#126` `XHR T042` (`B-FAC`):** Row `Andaz Napa | Fixed | (3) | 5.72% | ...` emitted `(3)` as `Decimal('-3')` `e3 USD` under placeholder header `col_6`.
5. **Period Precedence & Header-Date Parsing Misses (`4` cells — `#018`, `#027`, `#059`, `#190`):**
   - **`#018` `BYD T077` (`B-MAT`, auto-flagged `OK`):** Row `2027` in single `Total` column took `MATURITY_BUCKET/TOTAL` from column precedence rather than row maturity bucket `2027`.
   - **`#027` `BAX T047` (`B-MAT`):** Column header `"Effective interest rate as of December 31,20251"` (no space before year + fused superscript `1`) failed full-date regex and emitted `UNKNOWN/None`.
   - **`#059` `RLJ T048` (`B-MAT`) & `#190` `PENN T027` (`B-MAT`):** `Total` rows emitted `UNKNOWN/None` instead of `MATURITY_BUCKET/TOTAL`.

---

## 3. Phase Transition Decision

- Under the preregistered thresholds (`≥95.0%` PASS / `90.0%–94.9%` CONDITIONAL / `<90.0%` FAIL), M1-v2 clears **M1-B (`100.00%`)**, **M1-C (`0` drops)**, and achieves **`96.0%` (`288/300`)** on M1-A (`94.0%` / `282/300` under strict period grading) with **`0` silent column shifts** and **`120/120` Track A accuracy**.
- **Decision:** Close Phase 1 formally and **advance to Phase 2** (Layer 2 Pure Zero-LLM Verification Kernel and M2/M3 benchmarks) immediately after applying two surgical pre-Phase 2 Layer 1 safety patches (post-`m1-freeze-v2`, leaving `m1-freeze-v2` and `data/runs/m1_v2_reserve/` untouched):
  1. Fix the `#275` `APA T085` footnote-swallow data-loss bug so parenthesized integers in dated/monetary or numeric-bearing columns are never swallowed as footnote markers.
  2. Fix the `#117` `OHI T272` bare `"Maturity"` column unit classification for 4-digit calendar years (`YEARS`, `scale_exp=0`).
