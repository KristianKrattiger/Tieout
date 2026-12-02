# M1-v2 Preregistration — Prospective Confirmation on Fresh Sealed Reserve (`reserve_v2_30.json`)

> **Status:** `LOCKED — Pre-Redesign (2026-12-01)`  
> **Prior Result:** [`docs/M1_V1_VERDICT.md`](./M1_V1_VERDICT.md) (`M1-v1 FAIL` at `m1-freeze` `a6ab2a5d254a3e93e9997d77623da4e767eb2025`)  
> **Architecture Reference:** [`docs/TIEOUT_PRODUCT_ARCHITECTURE.md`](./TIEOUT_PRODUCT_ARCHITECTURE.md) (`LOCKED — v1.0`)  
> **Scope:** Phase 1 Layer 1 Parser & Canonicalizer only (**zero LLM inference**).

---

## 1. Split Manifest & Sealing Protocol

Following the formal `M1-v1 FAIL` verdict, the retired `reserve_30.json` cohort was folded with `dev_20.json` into a 50-issuer calibration pool ([`data/splits/dev_50.json`](../data/splits/dev_50.json)), and **30 brand-new, strictly issuer-disjoint active US leveraged / high-yield domestic 10-K issuers** were verified against SEC `company_tickers.json` (zero filings downloaded or inspected) and sealed into [`data/splits/reserve_v2_30.json`](../data/splits/reserve_v2_30.json):

| Split File | Count | Status | SHA-256 Digest | Usage Rule |
| :--- | :---: | :--- | :--- | :--- |
| [`data/splits/dev_50.json`](../data/splits/dev_50.json) | 50 | `OPEN_FOR_ENGINEERING` | `98664f427b443cd322e79bfe11739d14f50386d1a5d8d97a6736be7426b05087` | Calibration and regression testing covering Workiva, DFIN/Donnelley, and Toppan Merrill HTML templates. |
| [`data/splits/reserve_v2_30.json`](../data/splits/reserve_v2_30.json) | 30 | `SEALED_DO_NOT_INSPECT_UNTIL_M1_FREEZE_V2` | `24eb8de9135ead9a6312c712ae7bec2e24fee6e021f8b4240686ae7cb81dfafa` | **Strictly sealed.** Enforced by default in `EdgarPinner(allow_reserve=False)`. Do NOT pin, download, parse, or inspect until `m1-freeze-v2` is tagged. |

**Sector Distribution (`reserve_v2_30.json`):** `energy_power: 5`, `healthcare: 4`, `industrials: 5`, `media: 3`, `reits_cre: 5`, `retail_leisure: 4`, `telecom_cable: 4` (`30` total; `0` CIK overlap with `dev_50.json`).

---

## 2. Targeted Redesign Scope (M1-v1 → M1-v2)

M1-v2 specifically addresses the three structural out-of-sample Track B failure classes documented in [`docs/M1_V1_VERDICT.md`](./M1_V1_VERDICT.md):
1. Zero-width spaces (`\u200b`–`\u200d`, `\ufeff`) and hidden `height:1pt` / `overflow:hidden` vendor spacer rows/divs breaking header detection (`AR`, `AMC`, `CCOI`, `OI`).
2. Missed pre-table/section scale banners and page-break table continuations lacking repeated headers/banners (`AAL`, `CNK`, `CHTR`, `SSP`, `BXP`, `GTN`).
3. Unit/footnote/header-year leakage: adjacent `%` cells (`JBLU`), property/aircraft count columns (`JBLU`, `DHC`), standalone sibling footnote cells `(2)` (`VNO`), and `(In millions) | 2025 | 2024` header rows emitted as data (`AMC`).

---

## 3. Preregistered M1-v2 Pass Bars (Unchanged from M1-v1)

Evaluated prospectively on `data/splits/reserve_v2_30.json` at tagged commit **`m1-freeze-v2`** (zero post-tag edits to `src/tieout/`):

- **M1-A — Exact Typed Cell Accuracy (`≥ 95.0%`):** Commit-seeded (`int(freeze_v2_sha[:16], 16)`) stratified audit of `N = 300` cells (`10` per issuer: `2` A-BS, `2` A-CF, `3` B-FAC, `3` B-MAT). Exact match required on `(decimal_value, scale_exp, unit, period, row_header_path, col_header_path)` **`≥ 285 / 300`** (`≥ 95.0%`) with Wilson 95% CI reported and **`0`** silent column-shift corruptions.
- **M1-B — Raw Byte-Offset Round-Trip Integrity (`100.0%`):** Exhaustive check across 100% of emitted cells and spans (`0` failures, `30/30` bijective `HandleAliasMap`).
- **M1-C — Zero Silent Table/Image Drops (`0` silent drops):** Every target `<table>` and `<img>` in Item 7 Liquidity / Item 8 Debt, Leases, Subsequent Events accounted for in either `cells` or `not_read`.

---

## 4. Verdict & Freeze Procedure

1. Iterate on `data/splits/dev_50.json` until `100.00%` M1-B, `0` M1-C drops, clean anomaly scan, and clean dev spot-audit are achieved.
2. Verify `reserve_v2_30.json` SHA-256 (`24eb8de9...`) and `0` cached `reserve_v2_30` CIKs.
3. Commit and create annotated tag **`m1-freeze-v2`**.
4. Run prospective evaluation untouched on `reserve_v2_30.json` and grade the commit-seeded `N = 300` audit sheet.
   - **PASS:** Advance to Phase 2 (Layer 2 zero-LLM verification & M2).
   - **FAIL (`M1-A < 90.0%`, OR any silent column shift, OR `M1-B < 100%`, OR `M1-C > 0`):** Record formal negative result; do not retroactively patch `reserve_v2_30.json`.
