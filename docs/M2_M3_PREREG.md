# M2 & M3 Prospective Evaluation Preregistration — Zero-LLM Verifier Precision & Paired `D_only` Repair

> **Status:** `LOCKED — Pre-Freeze Preregistration (2026-12-01)`  
> **Architecture Lock:** [`docs/TIEOUT_PRODUCT_ARCHITECTURE.md`](./TIEOUT_PRODUCT_ARCHITECTURE.md) (`LOCKED — v1.0`)  
> **Prior Gate:** [`docs/M1_V2_VERDICT.md`](./M1_V2_VERDICT.md) (`m1-freeze-v2`, `0e7e5c78daab1253ad4e0a4e5b004c66e0f4617b`, *untouched*)  
> **Target Freeze Tag:** `m2-m3-freeze` *(zero edits to `src/tieout/verify/` or `src/tieout/propose/` permitted after tagging)*

---

## 1. Prospective Holdout Split & Zero-Peeking Guarantee

- **Confirmatory Split:** [`data/splits/reserve_v2_30.json`](../data/splits/reserve_v2_30.json) (`SHA-256: 24eb8de9135ead9a6312c712ae7bec2e24fee6e021f8b4240686ae7cb81dfafa`), 30 active US domestic leveraged / high-yield 10-K issuers strictly disjoint from all dev calibration issuers (`dev_20.json`, `dev_50.json`).
- **Filing Scope:** Single latest pinned Form 10-K per issuer (already cached immutably under `data/cache/` from M1-v2; zero new EDGAR fetches).
- **Zero-Peeking Discipline:** All proposer prompts, renderer formatting, verifier rules, and `D_only` repair policies were calibrated exclusively on `dev_20.json` (`UNIT`, `RRC`, `VSAT` in `data/runs/m2_dev_smoke/` and `data/runs/m2_dev_smoke_v2/`). Zero LLM inference has touched `reserve_v2_30.json` prior to `m2-m3-freeze`.

---

## 2. Cross-Family Model Roster (Locked)

Every issuer in `reserve_v2_30.json` is evaluated independently across **two distinct model families** (`30 × 2 = 60` total runs):

| Provider | Model ID | Decoding / Structured Output Config |
| :--- | :--- | :--- |
| **Google Gemini** | `gemini-3.5-flash` | `ThinkingConfig(thinking_level="LOW")`, `response_mime_type="application/json"`, `response_json_schema=PROPOSAL_JSON_SCHEMA` |
| **Anthropic Claude** | `claude-haiku-4-5` | `temperature=0.0`, `output_config={"format": {"type": "json_schema", "schema": PROPOSAL_JSON_SCHEMA}}` |

---

## 3. Preregistered M2 Pass Bars (Out-of-Sample Zero-LLM Verifier Precision)

Evaluated strictly on the frozen `m2-m3-freeze` binary over `reserve_v2_30.json`:

| Metric | Measurement Protocol | Pass Bar | Kill / Reconsider Trigger |
| :--- | :--- | :--- | :--- |
| **M2-A — Manual G2b False-Alarm Rate** | Blind human audit of `N = 30` denied claims (`15` Gemini + `15` Claude, backfilling if one family has `<15` denials; seeded from `m2-m3-freeze[:16]`). | **`≤ 15.0%`** false-alarm rate (beating `diligence-gate` Stage 5's `46.7%` reserve FA baseline). | `> 20.0%` FA → audit whether residual non-numeric lexical alias misses drive the gap (sole valid trigger to reconsider a lexical semantic arbiter). |
| **M2-B — Zero Undetected Prose Smuggling** | Blind human audit of `N = 50` admitted claims (`25` Gemini + `25` Claude, stratified across `DETERMINISTIC_EXACT`, `DERIVED_AST`, `CONFLICT_FLAGGED`; seeded from `m2-m3-freeze[:16]`). | **`0 / 50`** undetected smuggled numeric errors in admitted prose. | Any undetected smuggled numeric fabrication in admitted prose → fail M2 and harden Stage 2.3 before Phase 3. |
| **M2-C — `G1` Verified Claim Retention** | Automated verified admission rate (`final_admitted / total_claims`) reported per model family and pooled. | **`≥ 80.0%`** verified retention on at least one model family (reported transparently per family and pooled). | `< 70.0%` across *all* model families → audit abstention/over-rejection before M3/M4. |

---

## 4. Preregistered M3 Pass Bars (Paired `D_only` 1-Turn Repair vs. Gate v2.1 Redaction)

Evaluated as a **strict paired A/B comparison on identical Turn-0 raw drafts** (zero extra inference for the Gate v2.1 post-hoc sentence-redaction control arm):

| Metric | Measurement Protocol | Pass Bar | Falsification / Kill Signal |
| :--- | :--- | :--- | :--- |
| **M3-A — Zero Active-Error Tick-Up** | Compare active errors in repaired/admitted claims vs. raw Turn-0 draft and Gate v2.1 `[REDACTED]` output (reversing Stage 5's `9→16` / `11→17` redaction penalty tick-up). | **`0` net active-error tick-up** over raw draft; whole-block `UNVERIFIED_WITHHELD` emits zero mid-sentence `[REDACTED]` holes. | Repair increases active errors over raw draft → disable repair loop and use block-level withholding only. |
| **M3-B — Verified Retention Lift over Gate v2.1** | Paired issuer-level claim retention delta (`Tieout D_only Final Admitted % − Gate v2.1 Full-Claim Retention %`), with **Holm-Bonferroni** family-wise correction across the 2 model families (`α = 0.05`). | **`≥ +10.0 pp`** verified claim retention lift on model families with Turn-0 repair headroom (`Turn-0 < 90%`), and strict **non-inferiority (`≥ 0.0 pp`)** on families already achieving `Turn-0 ≥ 90%`. | Lift `< +5.0 pp` on families with repair headroom (or significant degradation on any family) → drop repair loop. |
| **M3-C — Repair Regression Ceiling** | Fraction of Turn-1 rescued/admitted claims introducing a *new* unverified error (checked during the M2/M3 manual audit). | **`≤ 2.0%`** new unverified errors on Turn-1 repaired claims. | `> 2.0%` regression rate → drop repair loop. |

---

## 5. Blind Audit Sheet Sampling & Output Isolation

- All prospective outputs write strictly to `data/runs/m2_m3_reserve/`:
  - `data/runs/m2_m3_reserve/runs/<ticker>_<provider>.json` (60 full issuer-provider telemetry + claim + AST + redaction logs)
  - `data/runs/m2_m3_reserve/summary.json` (automated per-provider, pooled, and Holm-Bonferroni paired A/B summary)
  - `data/runs/m2_m3_reserve/m2_g2b_audit.md` and `data/runs/m2_m3_reserve/m2_g2b_audit.json` (commit-seeded `m2-m3-freeze[:16]` blind audit sheet: `30` denied + `50` admitted claims ready for human G2b grading).
- Frozen M1 artifacts (`data/runs/m1_reserve/`, `data/runs/m1_v2_reserve/`) and git tags (`m1-freeze`, `m1-freeze-v2`) remain untouched.
