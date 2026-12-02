# M1 Preregistration — Upstream Typed Filing Ledger Fidelity

> **Status:** `LOCKED — Pre-Implementation (2026-12-01)`  
> **Architecture Reference:** [`docs/TIEOUT_PRODUCT_ARCHITECTURE.md`](./TIEOUT_PRODUCT_ARCHITECTURE.md) (`LOCKED — v1.0`)  
> **Scope:** Phase 1 Layer 1 Parser & Canonicalizer only (**zero LLM inference**).

---

## 1. Objective & Falsification Hypothesis

In `diligence-gate` Stage 5 (`#diligence-gate-stage5-reserve`), freezing a deterministic downstream verifier on 80 calibration issuers (`13.3%` false alarms) and deploying it on 55 unseen SEC issuers pushed manual false alarms to **`46.7%`** due to unnormalized HTML page breaks (`\n99\n`), Unicode curly apostrophes, parenthetical table spacing `( 5,470 )`, and missing table-scale provenance.

**M1 tests whether Tieout's Layer 1 Upstream Typed Filing Ledger generalizes out-of-sample to 30 completely unseen, debt-heavy US 10-K issuers without silent table corruption or byte-offset drift.** Layer 2 LLM integration and Layer 3 UI work remain blocked until M1 clears all three pass bars.

---

## 2. Issuer-Disjoint Split Manifest & Sealing Protocol

A candidate pool of **50 active US domestic SEC-reporting leveraged / high-yield issuers** across 7 sectors (`telecom_cable`, `retail_leisure`, `healthcare`, `energy_power`, `media`, `reits_cre`, `industrials`) was verified against SEC EDGAR's ticker-to-CIK index (`company_tickers.json`, zero filings fetched) and split deterministically by ascending `SHA-256(f"{seed}:{cik}")` with seed `tieout-m1-split-v1-2026-12-01`:

| Split File | Count | Status | SHA-256 Digest | Usage Rule |
| :--- | :---: | :--- | :--- | :--- |
| [`data/splits/dev_20.json`](../data/splits/dev_20.json) | 20 | `OPEN_FOR_ENGINEERING` | `72663405ad27b6f4a2a8e3c7c2d032b7d04c3235066de30acf85136bfb360016` | Used exclusively for Track A (`edgartools`), Track B (HTML table parser), narrative NFKC/byte-map engineering, and parser unit tests. |
| [`data/splits/reserve_30.json`](../data/splits/reserve_30.json) | 30 | `SEALED_DO_NOT_INSPECT_UNTIL_M1_FREEZE` | `927ff34fc0f9e56488f29369f8f411566930667d35f2e253c22e1bca80beca28` | **Strictly sealed.** Do NOT pin, download, parse, or manually inspect any 10-K in `reserve_30.json` until the Layer 1 parser commit is tagged and frozen (`m1-freeze`). |

**Sector Distribution (Deterministic Hash Assignment):**
- `dev_20.json`: `energy_power: 4`, `healthcare: 4`, `industrials: 1`, `media: 1`, `reits_cre: 3`, `retail_leisure: 3`, `telecom_cable: 4` (`20` total).
- `reserve_30.json`: `energy_power: 3`, `healthcare: 3`, `industrials: 6`, `media: 6`, `reits_cre: 4`, `retail_leisure: 5`, `telecom_cable: 3` (`30` total).

---

## 3. Filing & Table Scope (v1 Single-10-K Lock)

Per Architecture Lock #2, M1 evaluates **one latest primary Form 10-K** per issuer (no 10-Q/8-K multi-filing bridging in M1). For each issuer, Layer 1 must ingest and canonicalize:
1. **Track A (`edgartools` iXBRL):** Consolidated Balance Sheet, Consolidated Statement of Operations, Consolidated Statement of Cash Flows, and DEI entity aliases.
2. **Track B (Custom HTML Table Parser):** Debt footnote tables (Debt Maturity Wall / 5-year + `"Thereafter"` principal schedule, tranche-level long-term debt / carrying-vs-principal table, revolving credit facility availability table) and Lease maturity tables where present in HTML.
3. **Narrative Canonicalizer:** Item 7 (Liquidity & Capital Resources) and Item 8 (Debt / Leases / Subsequent Events footnotes) into NFKC-normalized, page-break-stripped `CanonicalSpan`s with strictly monotonic `char_to_raw_byte_map`.
4. **`NotReadManifest`:** Explicit `NotReadEntry` records for every unparseable grid, image-only table, ambiguous scale banner, or excluded exhibit (e.g., Exhibit 4.x / 10.x indentures and credit agreements).

---

## 4. Preregistered M1 Pass Bars

All three bars are evaluated **prospectively** on `data/splits/reserve_30.json` using the frozen `m1-freeze` parser commit (zero post-unsealing code edits permitted for the confirmatory score):

### M1-A — Exact Typed Cell Accuracy (`≥ 95.0%`)
- **Audit Sample:** Across all 30 sealed reserve 10-Ks, deterministically sample **10 credit-critical gold cells per issuer (`N = 300` cells total)** stratified across Balance Sheet (2), Cash Flow (2), Debt Facility Schedule (3), and Debt Maturity Wall (3), using a commit-seeded PRNG derived from the `m1-freeze` SHA.
- **Exact-Match Criterion:** A cell passes *only* if all four attributes match human-verified ground truth from the raw SEC EDGAR 10-K HTML:
  1. `decimal_value` (exact `Decimal` including sign for parenthetical negatives and detached footnote superscripts),
  2. `scale_exp` (exact power of 10 from iXBRL or table banner, e.g., `3` for thousands, `6` for millions),
  3. `period_type` + `period_start`/`period_end` (exact fiscal date or maturity year / `"THEREAFTER"` bucket), and
  4. `row_header_path` + `col_header_path` (semantically complete, unshifted row/column attribution).
- **Pass Bar:** Exact match rate **`≥ 95.0%` (`≥ 285 / 300`)**, reported alongside its Wilson 95% confidence interval and Track A vs. Track B breakdown.

### M1-B — Raw Byte-Offset Round-Trip Integrity (`100.0%`)
- **Automated Exhaustive Check (Every Cell & Every Span across all 30 Reserve 10-Ks):**
  1. `0 <= raw_byte_start < raw_byte_end <= filing.byte_length`.
  2. For every `TypedCell`, `raw_bytes[raw_byte_start:raw_byte_end]` decodes cleanly and contains `cell.raw_text` verbatim.
  3. For every `CanonicalSpan`, `char_to_raw_byte_map` is strictly increasing in character index, non-decreasing in byte offset, bounded inside `[raw_anchor.raw_byte_start, raw_anchor.raw_byte_end]`, and every mapped canonical token locates its raw source slice inside `raw_bytes`.
- **Pass Bar:** **`100.0%`** integrity (**`0`** invalid or out-of-bounds anchors across the entire reserve corpus).

### M1-C — Zero Silent Table Drops (`0` Silent Drops)
- **Automated + Manual Audit Check across all 30 Reserve 10-Ks:**
  - Every `<table>` inside Debt / Liquidity / Primary Financial Statement sections (and every `<img>` table inside those sections) must be accounted for in *either* parsed `FilingLedger.cells` (with intact column alignment) *or* `FilingLedger.not_read` (with explicit `NotReadReason` and `ByteAnchor`).
  - Manual inspection of the Debt & Liquidity footnotes for all 30 reserve issuers verifies that no debt maturity table, facility table, or image table was silently skipped.
- **Pass Bar:** **`0`** silently dropped credit tables (`100.0%` fail-closed coverage) and **`0`** silent column-shift corruptions in the `N = 300` gold audit.

---

## 5. Kill / Rework Criteria & Freeze Procedure

1. **Pre-Freeze Development:** Iterate freely on `data/splits/dev_20.json` until automated round-trip tests and dev manual checks comfortably clear all three bars.
2. **Freeze Commit:** Commit and tag the exact parser state as `m1-freeze` *before* pinning or downloading any filing from `data/splits/reserve_30.json`. Verify `reserve_30.json` SHA-256 matches Section 2.
3. **Prospective Reserve Run:** Pin the 30 latest 10-K accessions, run `build_filing_ledger()` untouched, execute automated M1-B/M1-C checks, and complete the commit-seeded `N = 300` human gold audit for M1-A.
4. **Verdict Rule:**
   - **PASS (`M1-A ≥ 95.0%` AND `M1-B == 100.0%` AND `M1-C == 0 silent drops`):** Advance to Phase 2 (Layer 2 zero-LLM verifier and M2).
   - **FAIL (`M1-A < 90.0%`, OR any silent column-shift corruption, OR `M1-B < 100.0%`, OR `M1-C > 0`):** Record as a negative result, redesign Track B grid/scale parsing on `dev_20.json`, and construct a *fresh* unseen reserve split before re-testing (never re-score `reserve_30.json` as confirmatory after tuning on its errors).
   - **BORDERLINE (`90.0% ≤ M1-A < 95.0%` with `M1-B == 100%` and `M1-C == 0`):** Diagnose error taxonomy transparently; if failures are concentrated in one deterministic class, fix and confirm on a fresh unseen issuer cohort rather than retroactively patching `reserve_30.json`.
