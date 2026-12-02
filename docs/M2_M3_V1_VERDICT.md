# M2 / M3-v1 Prospective Verdict — `FAIL` (Preserved Negative Result)

> **Date:** `2026-12-01`  
> **Frozen Commit (`m2-m3-freeze`):** `9b0d48da337a53b4dc25a52e51f01e2aa1224cf1` *(untouched)*  
> **Preregistration:** [`docs/M2_M3_PREREG.md`](./M2_M3_PREREG.md)  
> **Evaluated Reserve Split:** [`data/splits/reserve_v2_30.json`](../data/splits/reserve_v2_30.json) (`SHA-256: 24eb8de9135ead9a6312c712ae7bec2e24fee6e021f8b4240686ae7cb81dfafa`)  
> **Frozen Run Artifacts:** [`data/runs/m2_m3_reserve/summary.json`](../data/runs/m2_m3_reserve/summary.json), [`data/runs/m2_m3_reserve/m2_g2b_audit.md`](../data/runs/m2_m3_reserve/m2_g2b_audit.md), [`data/runs/m2_m3_reserve/m2_g2b_audit.json`](../data/runs/m2_m3_reserve/m2_g2b_audit.json) *(preserved unmodified; remaining 26 Gemini issuers intentionally NOT resumed under this frozen build)*

---

## 1. Formal Prospective Verdict

Per [`docs/M2_M3_PREREG.md`](./M2_M3_PREREG.md), **M2/M3-v1 is formally recorded as `FAIL`** after blind manual G2b auditing of the `34 / 60` completed reserve runs (`30 / 30` `claude-haiku-4-5`, `4 / 30` `gemini-3.5-flash` prior to Google AI Studio's Free-Tier `20 RPD` quota limit):

| Gate | Preregistered Bar | Automated Signal (`34/60` Runs) | Blind G2b Audit Outcome (`30` Denied + `50` Admitted) | Status |
| :--- | :--- | :--- | :--- | :---: |
| **M3-C — Repair Regression / Harm Ceiling** | `≤ 2.0%` new unverified errors on repaired turns; `0` net active-error tick-up | Claude appeared to gain `+18.51 pp` (`43.34% → 61.85%`, `82/164` Turn-1 rescues, `26W/4T/0L`, Holm `p < 1e-6`) | **CRITICAL KILL SIGNAL — "Candidate-Cell Stuffing":** **`6 / 9` (`66.7%`)** audited Turn-1 repaired Claude claims were semantically corrupted by stuffing unrelated `TypedCell` handles suggested by `diagnose()`. | **FAIL** |
| **M2-A — Manual G2b False-Alarm Rate** | `≤ 15.0%` FA on `N = 30` denied claims (`> 20%` kill bar) | `172` withheld claims (`3` Gemini, `169` Claude) | **`≥ 12 / 30` (`≥ 40.0%`)** false-alarm rate driven by deterministic verifier bugs (not model errors). | **FAIL** |
| **Stage 2.4 — Cross-Table Conflict Precision** | Surface true `FACE_VS_CARRYING` and same-date `CASH` discrepancies | `17` `CONFLICT_FLAGGED` notices (`13` Claude, `4` Gemini) | Both audited Gemini cash conflicts (`EHC #36`, `BYD #41`) were **false positives** comparing ending cash against beginning-of-year cash or Cash Flow `"Increase in cash"` lines. | **FAIL** |

> **Methodological Validation:** Automated retention metrics alone would have declared Claude's `+18.51 pp` `D_only` lift a huge success. The preregistered blind G2b audit caught a **67% semantic corruption rate inside Turn-1 rescues** ("Candidate-Cell Stuffing"), proving why blind manual auditing of *admitted* and *repaired* claims is non-negotiable.

---

## 2. Root Causes Exposed by the Blind G2b Audit

### Root Cause 1 (Critical — M3-C Kill): "Candidate-Cell Stuffing" in `diagnose.py`
`_find_candidate_cells_for_smuggled()` matched smuggled prose numbers to `FilingLedger.cells` strictly by numeric proximity (including loose `±0.5` integer half-ULP and cross-unit matching) without semantic or unit alignment. During Turn-1 repair, Claude obeyed the verifier's `candidate_refs` hint literally—substituting unrelated cells to pass Stage 2.3:

| Audit Row | Issuer | Smuggled Prose Token (True Meaning) | Unrelated `TypedCell` Suggested & Stuffed on Turn 1 |
| :--- | :--- | :--- | :--- |
| **`#65`** | `APA` | `$2.0 billion` (revolver capacity) | `c3`: `$1,959M` **Receivables, net of allowance** |
| **`#67`** | `MGM` | `$275 million` / `$240 million` (expected cash interest payments) | `c368`: `$275,455k` **ROU lease assets**; `c244`: `$240,093k` **Benefit (provision) for income taxes** |
| **`#69`** | `UAL` | `1.0` (collateral ratio denominator `2.0 to 1.0`) | `c329`: `1.00%` **PSP Notes interest rate** (`PERCENT`) |
| **`#70`** | `MSGE` | `1` (from `"Year 1"` maturity bucket) | `c199`: `$0.78` **Basic EPS** (matched `1` within `±0.5` half-ULP) |
| **`#72`** | `BALL` | `12` (from `"12-month"` liquidity horizon) | `c200`: `$11.73` **Basic EPS — discontinued operations** (matched `12` within `±0.5` half-ULP) |
| **`#78`** | `BYD` | `$400.0 million` (delayed-draw Term A limit) | `c277`: `$400.4M` **2024 Capital expenditures** |

### Root Cause 2 (M2-A FA): `UNGROUNDED_ENTITY` False Alarms in `bookkeeper.py`
`_check_inline_entity_swaps()` fired spurious entity-number swap denials when:
1. A post-modifier of a preceding handle sat between two handles (e.g., `TRGP #13` `"[@c238] in cash on hand, [@c_rev]..."`, `UAL #25` `"[@c346] of contractual principal payments..., including [@c314]"`).
2. A single generic word inside the issuer's own name matched an unrelated table row (e.g., `CAR #09` `"Avis Budget"` matching row leaf `"budget"`).
3. Singular/plural variants (`APA #12` `"distributions to noncontrolling interests"` vs. `"Distributions to noncontrolling interest"`) failed exact matching against cited `TypedCell.row_header_path`.

### Root Cause 3 (M2-A FA): `anti_smuggling.py` Formatting & Allowlist Gaps
1. **Sentence-ending period lookahead bug (`OXY #20`):** Lookahead `(?![a-z0-9.,%])` rejected a trailing period `.` at the end of a cited span sentence, causing `$5.9 billion` to fail verbatim matching against `"between $5.5 billion and $5.9 billion."` in cited span `s4`.
2. **Space-before-`%` mismatch (`EHC #01`, `#16`):** Track B row headers normalized `"4.50 % Senior Notes due 2028"` with a space before `%`, failing substring match against prose `"4.50% Senior Notes due 2028"`.
3. **Ratio denominators & structural period phrases (`BYD #02`, `#03`, `UAL #25`, `MSGE #70`, `BALL #72`):** `"to 1.0"`, `"to 1.00"`, `"Year 1"`, `"Years 2-3"`, `"Years 4-5"`, `"12-month"`, `"12 months"` were not allowlisted structurally.

### Root Cause 4 (Stage 2.4 False Conflicts): Unscoped Cash Comparison in `conflicts.py`
`_find_cash_vs_restricted_pair()` compared latest-year ending unrestricted cash against any positive cash+restricted cell in the same year without requiring `period_type == "INSTANT"`, exact matching `period_end` dates, or excluding beginning-of-year and cash-flow change rows—flagging `EHC #36` (`Cash at beginning of year`) and `BYD #41` (`Increase in cash, cash equivalents and restricted cash`).

---

## 3. Binding Protocol Follow-Through

1. **Preserve Negative Result:** `m2-m3-freeze` (`9b0d48da`) and `data/runs/m2_m3_reserve/` are preserved permanently unmodified. Do **not** resume the remaining 26 Gemini issuers under this broken build.
2. **Deterministic Verifier Redesign (Dev Only):** Fix all 4 deterministic root causes in `src/tieout/verify/` (`diagnose.py`, `bookkeeper.py`, `anti_smuggling.py`, `conflicts.py`), add adversarial regression tests (including a dedicated **Candidate-Cell Stuffing Guard** test), and validate on `dev_20.json` (`UNIT`, `RRC`, `VSAT`) before registering a fresh confirmatory M2/M3-v2 split/freeze.
