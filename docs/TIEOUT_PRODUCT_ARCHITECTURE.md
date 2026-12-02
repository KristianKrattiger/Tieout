# Tieout — Product & System Architecture

> **Status:** `LOCKED — v1.1 Business Validation Pivot (2026-12-02)` *(supersedes v1.0 pre-UI gate)*  
> **Errata v1.1.1 (2026-12-02):** Layer 2 and Layer 3 sections, diagrams, data contracts, and ID examples corrected to match the shipped code at `1b306b6` (withhold-first default, Stage 2.1 semantic-binding guards, Stage 2.4 as post-pass tagging, Python Layer 3 export), plus a fifth `SPAN_QUOTED` tier/badge for clean claims grounded only in narrative spans (extends Lock #4) and a dedicated `RESTRICTED_VS_UNRESTRICTED_CASH` conflict type. No other locked decision changed.  
> **Initial Wedge:** Public Credit & Distressed-Debt Diligence (Click-to-Verify 10-K Tearsheets + Live-Formula Audited Excel Workbooks → Exhibit 4.x/10.x Credit Agreement & Indenture Expansion)  
> **Governing Principle:** *Probabilistic models propose analysis; deterministic systems canonicalize filings, verify provenance, semantic bindings, and arithmetic, withhold cleanly rather than confabulating, and deliver click-to-verify workpapers and live Excel models.*

---

## Locked Architecture Decisions (v1.1 Business Validation Pivot)

Five v1.0 engineering invariants remain locked, updated with five v1.1 business-readiness locks following `M1-v2 PASS` (`m1-freeze-v2`), `M2/M3-v1 FAIL` (`m2-m3-freeze`, which exposed 67% semantic corruption via Candidate-Cell Stuffing during Turn-1 repair), and external product critique:

1. **Language & Core Boundary:** **Python 3.12** for Layer 1 (Typed Filing Ledger), Layer 2 (Pure Zero-LLM Verification Kernel), and Layer 3 Export (`src/tieout/export/`: `WorkpaperBundle`, live-formula audited `.xlsx` workbooks, and zero-dependency static split-pane HTML viewers).
2. **Product-First Build Order (v1.1 Flip):** Drop the v1.0 *"zero Layer 3 UI until M1–M4 pass"* freeze. Ship real, shareable click-to-verify teardowns + live-formula Excel workbooks over pinned 10-Ks (`dist/workpapers/`) **now** to validate analyst demand before investing further cycles in `M3-v2` repair loops or `M4` multi-filing bridges.
3. **Withhold-First Production Default (`repair_enabled=False`):** Turn-1 `D_only` repair is **disabled by default** in `run_proposer_pipeline` and Layer 3 `WorkpaperBundle` exports (`repair_mode="WITHHOLD_ONLY"`). Failing Turn-0 claims stay cleanly behind `WITHHELD` gap cards rather than risking Turn-1 semantic stuffing; repair re-enables only after passing the new **`M2-B2` semantic misbinding bar (`≤ 2.0%` on admitted claims)**.
4. **Epistemically Honest Trust Badges & `<500ms` Semantic Transparency:** Layer 3 maps internal `TrustTier` values to honest user-facing badges—**`CELL_BOUND`** (not "verified truth"), **`FORMULA_CHECKED`**, **`SPAN_QUOTED`** (v1.1.1: narrative-span grounding only), **`CONFLICT_FLAGGED`**, and **`WITHHELD`**—and surfaces the exact bound `row_header_path`, `col_header_path`, `period_end`, and `scale_exp` on instant hover, plus clickable operand trees inside the AST Proof Drawer.
5. **Wedge → Moat Product Roadmap (Excel + Exhibit 4.x/10.x Debt Docs):** Single-10-K tearsheets + live-formula `.xlsx` exports are the **top-of-funnel wedge** (competing on auditability against 9fin/Octus/CapIQ, not raw extraction). Analyst discovery interviews using live teardowns will determine whether the first paid expansion is **(a) Exhibit 4.x/10.x Credit Agreement & Indenture Click-to-Verify Ingestion** (covenants, baskets, LME blockers, unrestricted subsidiaries—currently logged transparently in `not_read`) or **(b) Multi-Filing 10-Q/8-K LTM & Pro Forma Excel Bridges (`M4`)**.

*(Retained v1.0 technical locks: single-10-K v1 scope with multi-filing-ready `filing_id`/`period_start`/`period_end`, strict zero-LLM Layer 2 verification (v1.0 Lock #3's alias-miss repair path is inactive under the withhold-first default: alias misses are withheld), bijective short session aliases via `HandleAliasMap`, and `edgartools` Track A + custom Track B HTML debt-footnote parser.)*

---

## Phase 1: Empirical Audit & Hard Product Design Constraints

Every architectural decision in **Tieout** is grounded in measured outcomes and negative results published in the [`krattiger.dev` engineering ledger](https://krattiger.dev/ledger/) (snapshot built `2026-12-01`; `ledger.json`).

> **Scope & Provenance Note on `Attest`:** An audit of `https://krattiger.dev` (`sitemap.xml`, `ledger.json`, `/projects/`, `/about/`) and local sibling workspaces confirmed that **`Attest` is not published or present**. Per strict ledger discipline, no `Attest` specifications are invented here; all inherited primitives trace strictly to published artifacts in `diligence-gate`, `Receipts + Assay`, `GIN`, `SEAR`, `Latch`, and `Backstop + Diagnosis`.

### Empirical Finding → Product Design Constraint Matrix

| Source Project & Evidence ID | Verified Empirical Finding | Hard Product Design Constraint for Tieout |
| :--- | :--- | :--- |
| **`diligence-gate` (Part 2)** `#diligence-gate-stage5-reserve` | Freezing Gate v2.1 after calibration (`test.jsonl`, `N=79`, `13.3%` FA / `86.7%` precision) and deploying on 55 unseen SEC issuers (`reserve.jsonl`) pushed G2b false alarms from **`13.3% → 46.7%`** (precision `53.3%`, Wilson CI `[36.1%, 69.8%]`) and dropped `glm_base` G1b factual retention to `71.1%`. Unseen failure modes: mid-sentence HTML page numbers (`\n99\n`), Unicode curly apostrophes (`’` vs `'`), table parenthesis spaces (`( 5,470 )`), `1H` vs `H1` shorthand, short dates (`9/30/20`), singular/plural drift. | **C1 — Upstream Canonicalization, Never Downstream Regex Patching:** Canonicalize filings *upstream* (NFKC, page-break strip, typed table extraction with scale/period metadata) into immutable `cell_id`s and `span_id`s before the model sees text. Treat deterministic verifier rules as statistical models requiring issuer-disjoint holdout validation. |
| **`diligence-gate` (Part 2)** `#diligence-gate-nli-negative` | Replaying `cross-encoder/nli-deberta-v3-base` across all `2,119` Stage 3 claims (`1,450` extracted, `669` derived) collapsed into **`71.2%–100.0%` task abstention** across every threshold mode, scoring valid `false_alarm` claims worse than true errors (`quote_ent` `0.053` vs `0.143`). Failure causes: multi-year table contradiction poison (`full_con = 0.700`), unit-scale blindness (`$40,000` in thousands → `$40M` scored `con = 0.999`), SEC first-person pronoun shifts (`"We"` → issuer name scored `con = 0.997`), and derived math (`5.4%` entailment). | **C2 — Zero General-Domain NLI (and Zero-LLM Verifier in v1):** Ban off-the-shelf MNLI cross-encoders entirely. Quantitative grounding uses typed `cell_id` bindings plus a deterministic unit-aware AST evaluator; v1 withholds non-numeric lexical alias misses (`UNGROUNDED_ENTITY`) rather than using learned verifiers; bounded `D_only` repair of these misses is reserved for re-enablement after `M2-B2` passes. |
| **`diligence-gate` (Parts 1 & 2)** `#diligence-gate-stage3-confirmatory`, `#diligence-gate-stage5-reserve` | Spearman correlation between token `mean_logprob` and arithmetic-aware survival was statistically null across both splits (`ρ = +0.0368 / -0.0130` on Stage 3 `N=79`; `ρ = +0.129 / -0.0776` on Stage 5 `N=55`; overall `ρ ∈ [-0.08, +0.13]`). | **C3 — No Confidence-Proxy Gating:** Never use LLM token logprobs, self-rated confidence, or soft probability thresholds to admit, rank, or badge financial claims. |
| **`diligence-gate` (Part 1)** `#diligence-gate-stage3-confirmatory` | Reconstructing answers by concatenating admitted atomic claims (and dropping `assumptions[]`) collapsed `analytical-reasoning` (`0.2495/0.2650 → 0.0007/0.0049`) and drove `risk-awareness` negative (`0.2068/0.2437 → -0.0129/-0.0040`), persisting even at `86–90%` claim survival in Gate v2.0 (`0.0130/0.0178`). | **C4 — Preserve Analytical Structure:** Never stitch isolated atomic claims into a tearsheet. Narrative synthesis, comparative framing, and risk caveats remain intact and tied in situ via inline handles (`[c1]`, `[m1]`, `[s1]`). |
| **`diligence-gate` (Part 2)** `#diligence-gate-v2-1-redaction`, `#diligence-gate-stage5-reserve` | Across `159` Stage 3 proposals, `0/159` answers embedded claim IDs, and **`26.4%` (`1,250/4,728`)** of base and **`29.8%` (`1,739/5,836`)** of RL prose numeric tokens did not appear verbatim in admitted `claims[]`. Gate v2.1 Pass-2 anti-smuggling blocked **`310` smuggled prose numbers** across pooled `N=134` (`1.48×` more on RL). | **C5 — Mandatory Prose Anti-Smuggling Guard:** Every numeric literal in rendered tearsheet prose must bind explicitly to an admitted `TypedCell` or `DerivedMetricAST` output (modulo a strict structural allowlist for form labels/dates/statutes). |
| **`diligence-gate` (Part 2)** `#diligence-gate-stage5-reserve` | Deploying Gate v2.1's post-hoc sentence deletion on `reserve.jsonl` (`N=55`) caused negative-weight active-error penalties to **tick up (`9 → 16` base, `11 → 17` RL)** because deleting a supporting sentence leaves adjacent caveats or qualifiers severed/misleading. | **C6 — Verifier-Guided Repair Over Destructive `[REDACTED]` Holes:** Replace blind post-hoc sentence excision with a bounded **1-turn `D_only` self-repair loop**; if repair fails, cleanly withhold the affected claim block behind an explicit gap card rather than mangling prose mid-sentence. |
| **`diligence-gate` (Parts 1 & 2)** `#diligence-gate-stage3-confirmatory`, `#diligence-gate-stage5-reserve` | Across pooled `N=134`, rubric-RL (`Ultramarine-1-Flash`) kept a `+2.67 pp` raw lift (led by `risk-awareness +4.63 pp`, surviving at `+7.74 pp` gated on reserve) alongside persistent verbatim-quoting drift: **`1.95×` more `NOT_FOUND` quotes** (`78 vs 40`), **`6.50×` more `CHUNK_UNKNOWN` citations** (`13 vs 2`), and **`-2.91 pp` strict verbatim survival** (`-4.07 pp` on reserve). Stage 3 also exposed false alarms from **chained multi-step derivations** (`4/23`) and **thousands-to-millions scaling** (`5/23`). | **C7 — Short Session Aliases + Acyclic Derivation DAGs:** Eliminate verbatim re-transcription and long-ID typo churn by issuing short session handles (`[c1]`, `[s1]`, `[m1]`) mapped bijectively to canonical ledger IDs, and evaluating chained `DerivedMetricAST` DAGs with exact `Decimal` scale arithmetic. |
| **`Backstop + Diagnosis`** `#backstop-stage1-stop-gate`, `#backstop-diagnosis-confirmatory`, `#backstop-diagnosis-hint-only`, `#backstop-diagnosis-cross-family` | Bare stop refusals tripped both harm guardrails. Artifact-only diagnosis (zero ground truth, parsed strictly from runtime error + schema) lifted `qwen2.5:7b` recovery `16.0% → 42.1%` and task success `+5.7 pp`, but blind fallback turns failed G2 (`2.579×` post-fork wrong actions). Dropping blind fallbacks (**`D_only`**) kept 100% of gains (`49 rescued, 0 lost`) and cut wrong actions **`73–79%`**, though gains varied across model families (`ministral-3:8b` null). | **C8 — `D_only` Bounded Diagnostic Repair:** Never run blind retries. Trigger Tieout's 1-turn repair loop *only* when deterministic `diagnose()` emits a structured, artifact-derived `RepairTrace` with a concrete failure code and candidate correction. Benchmark repair lift per model family. |
| **`Latch`** `#latch-pilot-killed`, `#latch-study2-agreement`, `#latch-study3-agent-gate` | Study 1 typed-operator gate on open multi-hop QA was killed at G3 (`37.5%` vs `80.6%` CoT due to `55.6%` abstention; `0/25` admitted on compositional tasks). Study 2 gate agreement added no lift over self-consistency (`+0.32 pp`). Study 3 tool provenance gate cut wrong actions but triggered `9.3%–33.5%` false alarms and cost up to `-5.3 pp` task success. | **C9 — Anchor to Concrete Artifacts, Not Abstract Reasoning DSLs:** Never force open-ended credit reasoning into a rigid operator grammar. Constrain only the **artifact boundary** (typed handles + arithmetic ASTs) while letting analytical prose flow freely, gated on both coverage and precision. |
| **`Receipts + Assay`** `#receipts-pipeline`, `#assay-library`, `#receipts-tesla-ledger`, `#receipts-relation-check`, `#receipts-source-refusals` | Verbatim byte-offset anchoring stops fabricated quotes, and blocked sources (G2 `0/16`, Reddit) are logged explicitly as `"not read"`. However: (a) a verbatim quote can still be a misleading truncation (earlier Tesla `DIVERGENT` row removed after catching a cut Wikipedia sentence), and (b) a frontier relation-measure check denied `30/30` negatives but admitted only `2/5` real relations. | **C10 — Immutable Byte Offsets, Context Windows, and Explicit `NOT_READ` Accounting:** Every `span_id` and `cell_id` retains its raw source byte span plus surrounding table/paragraph context. Unparsed tables or missing exhibits (e.g., indentures) are explicitly surfaced in `not_read` rather than omitted silently. |
| **`GIN` + `SEAR`** `#gin-bookkeeper`, `#gin-sear-decode-constraint`, `#gin-stress-verifier-probes`, `#sear-conflict-fork`, `#sear-poisoned-fork`, `#gin-encoder-sweep`, `#gin-judge-capability` | GIN's sole-writer **Bookkeeper** enforces anchor integrity and DAG acyclicity on admitted state. Crucially: (a) lexical-overlap verification accepted **`15/16` adversarial probes** (entity-number swaps, negation flips, false juxtaposition); (b) in `sear-demo`, conflicting retrieved chunks went undetected in **`4/5` conflict probes**, silently resolving to parametric memory; (c) issue-framing contradiction failed across 5 encoders (`0/4`) and 4 LLM sizes (`2, 1, 2, 0`). | **C11 — Typed Cell Binding + Explicit Conflict Surfacing:** Binding every number to `(row_header_path, col_header_path, period, scale_exp)` prevents entity-number swaps structurally. When two filing surfaces disagree (e.g., balance sheet carrying value vs. Note 11 principal face value), Tieout must detect and display **both** as `CONFLICT_FLAGGED`. |

---

## Phase 2: Complete Product Architecture for `Tieout`

### 1. Product Thesis & Positioning

#### The User Pain
Public credit and distressed-debt analysts (high-yield funds, special situations desks, restructuring advisors, credit research shops) depend on **tie-out precision**. Before forming a thesis on a stressed issuer, an analyst must compile a foundational credit tearsheet from dense SEC filings:
1. **Debt Maturity Wall:** Principal face value by tranche and maturity year (distinct from carrying value net of unamortized issuance costs), coupon/rate type (fixed vs. SOFR + spread), seniority/collateral, and refinancing cliffs.
2. **Liquidity & Runway:** Unrestricted cash & marketable securities (excluding restricted cash/escrow), revolver availability (`Commitment - Drawn - L/Cs`), and operating cash flow / FCF burn runway.
3. **Leverage & Interest Coverage:** Total Gross Debt, Net Debt, Secured/First-Lien Debt (when disclosed), GAAP Operating Income + D&A, management Adjusted EBITDA bridge (every add-back itemized), Leverage multiples, and Interest Coverage.
4. **Footnote & Covenant Traps:** Disclosed maintenance covenants, springing revolver thresholds, change-of-control puts, subsidiary guarantees / unrestricted subsidiary carve-outs, off-balance-sheet leases/guarantees, and subsequent-event debt actions.

#### Why Existing AI Research Wrappers Fail Credit Analysts
Generic RAG chat tools fail credit workflows for four empirically documented reasons:
- **Unverified Prose Smuggling:** Frontier models smuggle **26–30% of prose numbers** outside structured citations, and rubric-RL models amplify `NOT_FOUND` quotes (`1.95×`) and smuggled numbers (`1.48×`) while sounding more fluent.
- **Silent Reconciliation of Conflicts:** When a balance sheet lists `$1,482M` carrying value and Note 11 lists `$1,500M` principal face value, generic RAG silently selects one—often biased toward parametric memory (`4/5` conflict probes in `sear-demo`).
- **Zero Arithmetic & Scale Provenance:** Wrappers mix `(in thousands)` and `(in millions)` tables, blend GAAP and Non-GAAP figures, and hide intermediate arithmetic inside narrative prose.
- **The Audit Tax:** Because analysts cannot trust *which* figures are grounded without re-checking *every* number manually, auditing an AI chat memo destroys its time savings while introducing career-ending IC-memo error risk.

#### The Tieout Wedge: Deterministic Tie-Out Compiler
**Tieout** is an **auditable credit workpaper compiler**, not a RAG chatbot. It compiles pinned SEC EDGAR 10-K filings into a typed intermediate representation (`FilingLedger`), exposes short session aliases (`[c1]`, `[s1]`) to the LLM proposer, verifies every handle, semantic binding, prose number, and `DerivedMetricAST` deterministically (zero LLM in the verifier), cleanly withholds any claim that fails (bounded 1-turn `D_only` repair exists but is disabled by default in v1.1), and emits a **click-to-verify workpaper** where every figure snaps directly to its immutable raw EDGAR source cell and calculation proof.

#### Lineage & Strict Scope Boundary

| Lineage Project | Primitives Inherited by Tieout | Strictly Out of Scope for Tieout |
| :--- | :--- | :--- |
| **`diligence-gate`** | Immutable EDGAR accession pinning; unit-aware half-ULP scaling; acyclic `DerivedMetricAST` DAG evaluator; prose anti-smuggling numeric scanner; issuer-disjoint reserve validation + manual G2b audits. | Post-hoc destructive sentence excision as primary handler; LoRA weight forensics; DeBERTa-v3 NLI gating; LLM rubric-judge evaluation as primary acceptance bar. |
| **`Receipts + Assay`** | Raw byte-offset provenance anchoring; explicit `not_read` accounting for unparsed/excluded exhibits; pure decoupled verification kernel. | General web scraping / vendor marketing audits (NHTSA, IIHS, G2, Reddit); automated LLM cross-source "divergent relation" scoring. |
| **`GIN` + `SEAR`** | Sole-writer **Bookkeeper** admission invariant (structural + provenance + DAG acyclicity checks); explicit refusal/withholding over guessing. | Decode-time local logits masking; mTLS multi-node federation; pgvector peer routing; issue-framing contradiction classifiers. |
| **`Backstop + Diagnosis`** | Artifact-only deterministic `diagnose()` emitting `RepairTrace` hints (zero ground truth); **`D_only`** policy (repair only when an actionable deterministic hint exists). | Multi-turn autonomous agent tool-calling loops; open-ended action planning. |
| **`Latch`** | Hard coverage + precision guardrails (`G1`/`G2` discipline) preventing high-abstention traps. | Rigid typed-operator reasoning DSLs over free-form text (killed at G3). |
| **`Attest`** *(Not published)* | *None assumed.* Immutable `WorkpaperBundle` JSON (SHA-256 content-addressed filings + claims + ASTs) leaves a clean external signing boundary if ever needed. | Cryptographic PKI, third-party signature registries, or notary infrastructure. |

---

### 2. Three-Layer System Architecture

#### High-Level System Overview

```mermaid
flowchart TB
    EDGAR[("SEC EDGAR<br/>10-K HTML + iXBRL<br/>pinned accession · SHA-256")]

    subgraph L1["Layer 1 · Typed Filing Ledger — deterministic"]
        PARSE["Track A iXBRL · Track B HTML tables<br/>NFKC narrative canonicalizer"]
        LEDGER[("FilingLedger<br/>TypedCell · CanonicalSpan<br/>NotReadEntry")]
        ALIAS["HandleAliasMap<br/>c:10-K_…:T014:R04:C02 ⇄ c1"]
        PARSE --> LEDGER --> ALIAS
    end

    subgraph PZ["Probabilistic zone — proposes only"]
        LLM["LLM Credit Proposer<br/>tearsheet prose + [@c1] handles<br/>+ DerivedMetricAST"]
    end

    subgraph L2["Layer 2 · Verify & Withhold — zero LLM"]
        GATE["Expand aliases → canonical IDs<br/>2.1 IDs & semantic binding<br/>2.2 AST math · 2.3 smuggling"]
        DIAG["diagnose()<br/>→ RepairTrace"]
        BK["Sole-writer Bookkeeper<br/>2.4 conflict tagging · trust tier"]
        GATE -- "no violations" --> BK
        GATE -- "violation" --> DIAG
        DIAG -- "withhold<br/>(v1.1 default)" --> BK
    end

    subgraph L3["Layer 3 · Workpaper Export — Python"]
        BUNDLE[("WorkpaperBundle JSON<br/>claims · ASTs · badges<br/>raw byte excerpts")]
        VIEW["Static HTML click-to-verify viewer<br/>+ live-formula .xlsx<br/>NotRead footer"]
        BUNDLE --> VIEW
    end

    EDGAR --> PARSE
    ALIAS -- "short handles only" --> LLM
    LLM -- "proposal" --> GATE
    DIAG -. "repair hint · OFF by default<br/>turn 0 · failing claims only" .-> LLM
    BK -- "WorkpaperClaim + tier" --> BUNDLE
    LEDGER -. "ByteAnchor<br/>click-to-verify" .-> VIEW

    classDef prob fill:#fff4e0,stroke:#d9822b,stroke-width:2px,stroke-dasharray:5 3,color:#3a2a10
    classDef store fill:#eef3fb,stroke:#4a6fa5,color:#13243d
    class LLM prob
    class EDGAR,LEDGER,BUNDLE store
    linkStyle 9 stroke:#9a9a9a,color:#6b6b6b
```

The LLM is the only probabilistic component, and it never touches canonical IDs, raw bytes, or the admission decision. It sees short handles going in, and its output is checked by deterministic code coming out. Under the v1.1 withhold-first default, any claim that fails verification is withheld on turn 0; the grey edge is the bounded 1-turn `D_only` repair path, which stays off until `M2-B2` passes. Every admitted figure keeps its `ByteAnchor`, so the viewer can jump straight from any number to its raw EDGAR bytes.

---

#### Layer 1 — Upstream Typed Filing Ledger (Python 3.12)

Layer 1 eliminates out-of-sample regex drift (`13.3% → 46.7%` FA in `diligence-gate`) by canonicalizing SEC HTML/iXBRL *before* any LLM sees the filing.

```mermaid
flowchart LR
    PIN["Accession Pinner<br/>rate-limited · SHA-256 raw cache"]

    TA["Track A: iXBRL Parser<br/>edgartools (MIT)<br/>primary statements & tagged facts"]
    TB["Track B: HTML Table Parser<br/>grid · scale banner · superscripts<br/>debt maturity & facility footnotes"]
    NAR["Narrative Canonicalizer<br/>NFKC + page-break strip<br/>lossless char → raw-byte map"]
    NR["NotReadManifest<br/>image tables · malformed grids<br/>excluded exhibits"]

    LEDGER[("Immutable FilingLedger<br/>canonical IDs c:… s:…")]
    ALIAS["HandleAliasMap<br/>bijective short aliases c1, s1"]

    PIN --> TA -- "TypedCell (IXBRL)" --> LEDGER
    PIN --> TB -- "TypedCell (HTML_TABLE_PARSER)" --> LEDGER
    PIN --> NAR -- "CanonicalSpan" --> LEDGER
    TB -. "fails closed:<br/>broken grid / image-only" .-> NR
    PIN -. "exhibits not ingested" .-> NR
    NR -- "NotReadEntry" --> LEDGER
    LEDGER --> ALIAS

    classDef store fill:#eef3fb,stroke:#4a6fa5,color:#13243d
    classDef gap fill:#fbeeee,stroke:#b54a4a,color:#3d1313
    class LEDGER store
    class NR gap
```

1. **Immutable Accession Pinning (`src/tieout/edgar/pin.py`):**
   - SEC-compliant rate-limited fetcher (explicit `User-Agent` from `.env`, ≤8 req/s ceiling) downloading primary 10-K HTML/iXBRL documents into `data/cache/` with immutable SHA-256 manifests.
2. **Track A — iXBRL Extraction (`src/tieout/ledger/ixbrl_track.py`):**
   - Uses `edgartools` (MIT) to extract structured iXBRL facts (`ix:nonFraction`, primary financial statements, DEI cover-page entity metadata/aliases, exact `Decimal` values, `scale_exp`, `unit`, and `period_start`/`period_end`), anchoring each fact back to raw file byte offsets.
3. **Track B — Custom HTML Debt-Footnote Table Parser (`src/tieout/ledger/html_table_track.py`):**
   - Targets non-iXBRL credit schedules (debt maturity walls, tranche-level coupon/maturity tables, revolver availability grids).
   - Resolves `rowspan`/`colspan` grids, extracts hierarchical `row_header_path` and `col_header_path`, parses table-level scale banners (`"(in thousands)"`, `"($ in millions)"`), normalizes accounting negatives (`( 5,470 )` → `Decimal("-5470")`), detaches inline superscript footnote markers (`450(a)` → `Decimal("450")`, `footnote_refs=["(a)"]`), and preserves `[raw_byte_start, raw_byte_end]` + DOM selector anchors.
   - Fails closed: any table with broken grid geometry or image-only content routes directly to `NotReadManifest` (zero silent drops).
4. **Canonical Narrative Extraction (`src/tieout/ledger/narrative.py`):**
   - Strips inline page numbers (`\n99\n`) and running headers/footers; applies Unicode NFKC normalization; canonicalizes curly quotes/apostrophes (`’` → `'`) and whitespace.
   - Stores a sparse monotonic `char_to_raw_byte_map` mapping canonical offsets back to exact raw EDGAR HTML byte positions, plus `prev`/`next` `context_span_ids` to prevent clipped-quote distortion.
5. **Deterministic Session Alias Map (`HandleAliasMap`):**
   - Canonical ledger IDs embed the full `filing_id` (`{form}_{cik10}_{accession}`) so they stay globally unique across future multi-filing ledgers: Track B cells `c:10-K_0000885639_000119312526115982:T014:R04:C02`, Track A cells `c:10-K_…:IX_BS:0021`, narrative spans `s:10-K_…:NOTE_DEBT:P0006`, metrics `m:10-K_…:m11`.
   - Before prompting, `HandleAliasMap` builds a deterministic, bijective short-handle view (`c1..cN`, `s1..sM`, `m1..mK`) so the LLM never re-transcribes ~50-character canonical IDs.

---

#### Layer 2 — Zero-LLM Verification Cascade & Withhold-First Admission (Python 3.12)

Layer 2 enforces strict **zero-LLM verification** in v1: every check in the admission cascade is deterministic Python code over `Decimal` arithmetic and canonical ledger indices (`src/tieout/verify/`, orchestrated by `verify_workpaper()` in `bookkeeper.py`). Stages 2.1–2.3 do not short-circuit: all three run on every claim and their violations are collected, then `diagnose()` is called once per failing claim. Stage 2.4 is not a gate; it only tags claims that have already passed.

```mermaid
flowchart TD
    PROP["LLM Credit Proposer<br/>reads short aliases c1, s1<br/>emits ClaimProposal[] + DerivedMetricAST[]"]
    EXP["Expand via HandleAliasMap<br/>c1, s1, m1 → canonical IDs"]

    subgraph GATE["Stages 2.1–2.3 — all run, violations collected (zero LLM)"]
        V1["2.1 Handles, byte anchors & semantic binding<br/>ID_UNKNOWN · UNGROUNDED_ENTITY<br/>entities · expected cell labels<br/>operand roles · entity-number swaps"]
        V2["2.2 Restricted AST DAG evaluator<br/>MATH_MISMATCH · UNIT_MISMATCH<br/>SCALE_MISMATCH · MISSING_OPERAND<br/>cycles rejected"]
        V3["2.3 Prose anti-smuggling scanner<br/>SMUGGLED_NUMBER"]
        V1 --> V2 --> V3
    end

    DIAG{"Artifact-only diagnose()<br/>emits RepairTrace"}
    REP["1-turn D_only repair<br/>OFF by default (v1.1)<br/>failing claims only · verified frozen"]

    subgraph ADMIT["Sole-writer Bookkeeper admission"]
        V4["2.4 Conflict tagging<br/>face vs carrying · same-date cash"]
        T1(["DETERMINISTIC_EXACT<br/>badge: CELL_BOUND"])
        T2(["DERIVED_AST<br/>badge: FORMULA_CHECKED"])
        T3(["CONFLICT_FLAGGED<br/>both figures shown"])
        T5(["SPAN_QUOTED<br/>narrative span only"])
        T4(["UNVERIFIED_WITHHELD<br/>badge: WITHHELD · gap card"])
    end

    PROP --> EXP --> V1
    GATE -- "no violations" --> V4
    GATE -- "any violation" --> DIAG
    V4 -- "conflict found" --> T3
    V4 -- "cites a metric" --> T2
    V4 -- "cites a cell" --> T1
    V4 -- "spans only" --> T5
    DIAG -- "default · no hint · or turn 1" --> T4
    DIAG -. "hint AND turn 0<br/>AND repair_enabled" .-> REP
    REP -. "revised failing claims" .-> EXP

    classDef prob fill:#fff4e0,stroke:#d9822b,stroke-width:2px,stroke-dasharray:5 3,color:#3a2a10
    classDef off fill:#f3f3f3,stroke:#9a9a9a,stroke-dasharray:4 3,color:#555
    classDef ok fill:#eaf6ee,stroke:#3d8b57,color:#12301c
    classDef warn fill:#fff8e1,stroke:#c99a1e,color:#3a2e08
    classDef gap fill:#fbeeee,stroke:#b54a4a,color:#3d1313
    class PROP prob
    class REP off
    class T1,T2,T5 ok
    class T3 warn
    class T4 gap
```

1. **Structured Proposal Over Short Aliases:**
   - The LLM reads credit-relevant ledger tables and narrative spans annotated with `[c1]`, `[s1]` handles and emits the 4-module tearsheet as `ClaimProposal[]` (inline handles `[@c1]`, `[@m1]`, `[@s1]`; cited cell/span/metric IDs; `referenced_entities`; `expected_cell_labels` declaring what each cited cell is supposed to be) plus `DerivedMetricAST[]`.
2. **Alias Expansion + 3-Stage Deterministic Verification + Conflict Tagging:**
   - **Stage 2.1 — Handles, Byte Anchors & Semantic Binding:** Expands short aliases via `HandleAliasMap`; checks that every handle exists and its `ByteAnchor` lies inside the pinned filing (`ID_UNKNOWN`). Then runs the semantic-binding guards added after the M2/M3-v1 audit, all emitting `UNGROUNDED_ENTITY`: (a) referenced entities must appear in cited spans/cells or `FilingLedger.issuer_aliases`; (b) each `expected_cell_labels` entry must share content tokens with the cited cell's `row_header_path` / `col_header_path`; (c) AST operand variable roles inferred from operand names (e.g., an `ocf` or `capex` operand must bind to an operating/investing cash-flow row, never total debt or total assets) must align with the bound cells' headers; (d) inline entity-number swap check (a handle placed next to a label that belongs to a different ledger row). These guards are the deterministic defense measured by `M2-B2`.
   - **Stage 2.2 — Restricted AST DAG Evaluator:** Evaluated once per batch up front. Topologically sorts `DerivedMetricAST` nodes (rejecting cycles via `verification_status = "CYCLE_ERROR"`), validates unit compatibility and `Decimal` scaling (`scale_exp`), evaluates exact arithmetic, and checks rendered display strings within half-ULP rounding. Failures on cited metrics propagate to the claim as `MATH_MISMATCH`, `UNIT_MISMATCH`, `SCALE_MISMATCH`, or `MISSING_OPERAND`.
   - **Stage 2.3 — Prose Anti-Smuggling Scanner:** Scans every numeric literal in rendered prose. A number passes only if it is (a) bound by an inline handle to a `TypedCell` or `DerivedMetricAST` output, (b) found verbatim (boundary-checked) in a cited `CanonicalSpan`, or (c) an allowlisted structural token (filing years/dates, `10-K`, `ASC 842`, `Note 11`, ratio denominators such as `to 1.00`, relative period phrases such as `Year 1`, and tranche coupon labels verified verbatim in a cited span or row header). Anything else triggers `SMUGGLED_NUMBER`.
   - **Stage 2.4 — Cross-Table Conflict Tagging (post-pass, not a gate):** Ledger-wide conflict pairs are detected once up front (Balance Sheet total debt carrying value vs. Debt Note aggregate principal face value; same-date `INSTANT` ending unrestricted cash vs. cash + restricted cash, excluding beginning-of-year and cash-flow change rows). They are attached only to claims with zero violations that cite an involved cell or metric, upgrading the tier to `CONFLICT_FLAGGED` so both figures are shown side by side. A conflict never withholds a claim or triggers `diagnose()`. Clean claims without a conflict are tiered by what they cite: any metric → `DERIVED_AST`; any cell → `DETERMINISTIC_EXACT`; narrative spans only → `SPAN_QUOTED`.
3. **`D_only` 1-Turn Repair Loop (Disabled by Default in v1.1):**
   - Artifact-only `diagnose()` always builds a `RepairTrace` strictly from the failing fragment and `FilingLedger` state (zero ground truth), so withheld claims carry an inspectable reason.
   - **Withhold-First Default (Lock #3):** `run_proposer_pipeline(repair_enabled=False)` withholds every failing Turn-0 claim, and `build_workpaper_bundle(repair_mode="WITHHOLD_ONLY")` reverts any Turn-1 repaired claim to `UNVERIFIED_WITHHELD` before export. Repair re-enables only after `M2-B2` (`≤ 2.0%` semantic misbinding on admitted claims) passes.
   - **When enabled:** fires **only** when `diagnose()` produces an actionable hint on turn 0 (`RepairTrace` refuses `repair_triggered` otherwise), capped at **1 repair turn**, scoped to failing claims (verified claims stay frozen). `UNGROUNDED_ENTITY` hints instruct the proposer to use the filing's canonical phrase or cite the defining `span_id`. `SMUGGLED_NUMBER` candidate cells must share the smuggled number's unit, align semantically with its prose clause, and match within a `0.5%` relative tolerance; unitless bare scalars (`Year 1`, `12-month`, `2.0 to 1.0`) never get candidates, and when nothing aligns none are offered (the Candidate-Cell Stuffing guard).
   - **Clean Withholding:** Any withheld claim appears as an explicit `UNVERIFIED_WITHHELD` gap card, never excised mid-sentence with `[REDACTED]` holes.

---

#### Layer 3 — Workpaper Export & Distribution Surface (Python, Shipping in v1.1)

Per Locks #1 and #2, Layer 3 ships now as a Python export stage (`src/tieout/export/`, driven by `scripts/build_workpapers.py` into `dist/workpapers/`), not as a post-M4 TypeScript app:
- **`WorkpaperBundle` (`bundle.py`):** Self-contained JSON compiled from the ledger, admitted/withheld claims, and evaluated ASTs. Re-verifies the pinned 10-K's SHA-256, embeds raw EDGAR table/passage excerpts annotated with exact `[raw_byte_start, raw_byte_end]`, enforces `WITHHOLD_ONLY` mode by default, and downgrades any legacy `DETERMINISTIC_EXACT` claim with zero cited cells and metrics (from runs saved before v1.1.1) to `SPAN_QUOTED`.
- **Honest Trust Badges (Lock #4):** Internal tiers map to user-facing badges that describe only what deterministic code proved: `DETERMINISTIC_EXACT` → **`CELL_BOUND`**, `DERIVED_AST` → **`FORMULA_CHECKED`**, `SPAN_QUOTED` → **`SPAN_QUOTED`** (numbers appear verbatim in a cited passage; no table-cell binding), `CONFLICT_FLAGGED` → **`CONFLICT_FLAGGED`**, `UNVERIFIED_WITHHELD` → **`WITHHELD`**.
- **Static Split-Pane Viewer (`viewer.py`):** Single self-contained HTML file with no runtime dependencies. Left pane: 4-module credit tearsheet (`Debt Maturity Wall`, `Liquidity & Runway`, `Leverage & Interest Coverage`, `Footnote & Covenant Traps`) with badge filters and instant hover tooltips showing the bound `row_header_path`, `col_header_path`, `period_end`, and `scale_exp`. Right pane: the pinned raw EDGAR excerpt scrolled to the cited byte range. An expandable **AST Proof Drawer** shows each formula with clickable leaf operands.
- **Live-Formula Excel (`excel.py`):** `.xlsx` workbook whose `Derived_Metrics_Live` sheet compiles each `DerivedMetricAST.formula_expr` into a live Excel formula referencing `Bound_Source_Cells`, with zero hardcoded metric outputs.
- **Persistent `NotRead` Footer:** Pinned accession number, SHA-256 digest, badge counts, repair mode (`Strict Verify` = `WITHHOLD_ONLY`), and every unparsed table or uningested exhibit (e.g., Exhibit 4.x/10.x credit agreements).
- **Distribution Loop (P0):** Static, shareable teardowns of topical stressed/high-yield 10-K filings shown to credit analysts for discovery interviews, letting them verify any number with one click.

---

### 3. Core Data Contracts & Epistemic Invariants

Canonical Python 3.12 Pydantic v2 contracts live in [`src/tieout/schemas.py`](../src/tieout/schemas.py) and use `decimal.Decimal` strictly for all numeric values (never IEEE-754 `float`).

#### Core Models Summary

| Contract | Purpose & Key Invariants |
| :--- | :--- |
| **`PinnedFiling`** | Immutable SEC EDGAR filing record: `filing_id`, `cik`, `accession_number`, `form_type`, `filing_date`, `period_end`, `primary_document`, `source_url`, `sha256`, `byte_length`, `local_path`, `pinned_at`. |
| **`ByteAnchor`** | Lossless raw source pointer: `filing_id`, `raw_byte_start >= 0`, `raw_byte_end > raw_byte_start`, optional `dom_selector`. |
| **`TypedCell`** | Atomic tabular datum: `cell_id`, `filing_id`, `table_id`, `raw_text`, `decimal_value: Decimal`, `scale_exp: int`, `unit`, `period_type`, `period_start`, `period_end`, `row_header_path`, `col_header_path`, `xbrl_tag`, `footnote_refs`, `source_anchor: ByteAnchor`, `extraction_source` (`IXBRL` \| `HTML_TABLE_PARSER`). |
| **`CanonicalSpan`** | Normalized narrative unit: `span_id`, `filing_id`, `section_path`, `canonical_text`, `raw_anchor: ByteAnchor`, strictly monotonic `char_to_raw_byte_map`, `prev_span_id`, `next_span_id`. |
| **`NotReadEntry`** | Explicit accounting for unparsed tables, image schedules, excluded exhibits, or fetch failures (`entry_id`, `filing_id`, `reason` (`IMAGE_TABLE` \| `MALFORMED_TABLE_GRID` \| `EXCLUDED_EXHIBIT` \| `UNSUPPORTED_FORMAT` \| `FETCH_FAILED` \| `UNPARSEABLE_SCALE`), `location_hint`, `detail`, optional `raw_anchor`). |
| **`FilingLedger`** | Immutable container binding `ledger_id`, `issuer_cik`, `issuer_name`, `issuer_aliases`, `parser_version`, `filings`, `cells`, `spans`, `not_read`. |
| **`HandleAliasMap`** | Deterministic, strictly bijective per-run mapping between canonical IDs (`c:...`, `s:...`, `m:...`) and short LLM session handles (`c1`, `s1`, `m1`). |
| **`ClaimProposal`** *(in `verify/bookkeeper.py`)* | Unverified proposer claim entering Layer 2: `claim_id`, `module`, `prose_template`, `cited_cell_ids`, `cited_span_ids`, `cited_metric_ids`, `referenced_entities`, `expected_cell_labels` (cell handle → expected row label, checked in Stage 2.1). |
| **`DerivedMetricAST`** | Acyclic arithmetic node: `metric_id`, `label`, `basis` (`GAAP` \| `NON_GAAP_MANAGEMENT` \| `ANALYST_BRIDGE`), restricted `formula_expr`, typed `operands` (`CELL` \| `METRIC`, no ungrounded raw literals), `result_unit`, deterministically computed `computed_decimal: Decimal | None`, `claimed_display`, `verification_status` (`PENDING` \| `VERIFIED` \| `MATH_MISMATCH` \| `UNIT_MISMATCH` \| `CYCLE_ERROR` \| `MISSING_OPERAND`). |
| **`RepairTrace`** | Artifact-only diagnostic log: `trace_id`, `turn_index` (`0` \| `1`), `target_claim_id`, `violation_code` (`ID_UNKNOWN` \| `UNGROUNDED_ENTITY` \| `SMUGGLED_NUMBER` \| `MATH_MISMATCH` \| `UNIT_MISMATCH` \| `SCALE_MISMATCH` \| `MISSING_OPERAND`), `offending_fragment`, optional `deterministic_hint`, `candidate_refs`, `repair_triggered` (`D_only` invariant: true iff hint exists and `turn_index == 0`), `post_repair_outcome`. |
| **`WorkpaperClaim`** | Sole-writer admitted workpaper unit: `claim_id`, `module`, `prose_template`, `cited_cell_ids`, `cited_span_ids`, `cited_metric_ids`, `trust_tier` (`DETERMINISTIC_EXACT` \| `DERIVED_AST` \| `SPAN_QUOTED` \| `CONFLICT_FLAGGED` \| `UNVERIFIED_WITHHELD`), `conflicts` (`ClaimConflict`: `FACE_VS_CARRYING` \| `RESTRICTED_VS_UNRESTRICTED_CASH` \| `CROSS_FILING_UPDATE` \| `TABLE_VS_PROSE_MISMATCH`), `repair_traces`. |
| **`WorkpaperBundle`** *(in `export/bundle.py`)* | Layer 3 export payload: filing metadata + SHA-256, claims with user-facing badges, evaluated ASTs, raw byte-annotated EDGAR excerpts, `not_read`, and `repair_mode` (`WITHHOLD_ONLY` default \| `D_ONLY_1TURN`). |

#### Non-Negotiable Epistemic Invariants
1. **Refusal / Withholding Over Confabulation:** Missing disclosures or claims failing verification (on turn 0 under the v1.1 withhold-first default, or after turn 1 when repair is enabled) emit explicit `UNVERIFIED_WITHHELD` or `NOT_READ` gaps—never interpolated guesses.
2. **Zero Unverified Numeric Smuggling:** No rendered prose may contain an unbound numeric literal outside the explicit structural allowlist.
3. **Immutable Source-Offset Provenance:** Every `cell_id` and `span_id` resolves deterministically to an exact `[raw_byte_start, raw_byte_end]` range inside a SHA-256-pinned SEC EDGAR filing.
4. **DAG Acyclicity & Exact `Decimal` Hygiene:** All `DerivedMetricAST` graphs are acyclic, float-free (`Decimal` only), unit-checked, and scale-normalized strictly from `TypedCell.scale_exp`.
5. **Conflict Preservation Over Silent Reconciliation:** Material discrepancies across filing surfaces (e.g., principal face value vs. balance sheet carrying value) are surfaced side-by-side as `CONFLICT_FLAGGED`.
6. **Explicit `Not-Read` Accounting:** Every unparsed table, image schedule, or uningested exhibit (indentures / credit agreements) is logged visibly; absence of a flag never implies absence of a trap in unread exhibits.
7. **Zero-LLM Verifier Integrity (v1):** No probabilistic model participates in admitting, overriding, or re-scoring claims inside the Layer 2 gate.

---

### 4. Failure Modes, Boundaries & Falsification Plan

#### Hardest Remaining Edge Cases
1. **Messy Non-iXBRL Debt Footnote Tables:** Multi-level `colspan`/`rowspan` headers, inline superscript footnotes (`$450(a)(1)`), mixed currencies (`USD`/`EUR`), floating-rate formulas (`SOFR + 4.75%`), and `"Thereafter"` / unamortized-cost reconciliation rows. Layer 1 fails closed to `not_read` rather than risking a silent column shift.
2. **Non-GAAP EBITDA Add-Backs vs. Credit-Agreement Covenants:** Every `DerivedMetricAST` requires an explicit `basis` tag (`GAAP`, `NON_GAAP_MANAGEMENT`, `ANALYST_BRIDGE`). Unfiled or Exhibit 10.x credit agreements stay explicitly flagged in `not_read`.
3. **Verbatim Quote ≠ Fair Legal Reading:** Layer 3 renders surrounding `prev`/`next` context spans in the right pane and frames Module 4 strictly as *"Disclosed Footnote Flags & Reading Pointers"*—never legal sign-off on LME blockers or covenant compliance.
4. **Cross-Filing Bridges & Subsequent-Event Refinancings (Deferred to M4):** Single-10-K scope isolates M1–M3 from restatement/YTD-subtraction noise while keeping `filing_id`, `period_start`, and `period_end` schema-ready for Phase 2b/M4.

#### Preregistered, Falsifiable Engineering Milestones (v1.1 Re-Ordered for User Validation)

**v1.1 Pivot:** Layer 3 click-to-verify teardowns and live-formula Excel workbooks (`src/tieout/export/`, `dist/workpapers/`) ship **immediately after M1** for credit-analyst discovery in `WITHHOLD_ONLY` mode. Confirmatory `M2-v2` (on a fresh sealed `reserve_v3_30.json` split, adding explicit **`M2-B2` Semantic Misbinding** grading) and `M3`/`M4` execute only in directions validated by analyst interviews. Full M1 protocol is locked in [`docs/M1_PREREG.md`](./M1_PREREG.md) and M2/M3-v1 in [`docs/M2_M3_PREREG.md`](./M2_M3_PREREG.md).

| Milestone | Scope & Dataset (Issuer-Disjoint) | Pass Bar (Preregistered) | Falsification / Kill Signal |
| :--- | :--- | :--- | :--- |
| **M1 — Upstream Ledger Fidelity** *(v2 PASS)* | Single latest 10-K per issuer; `dev_50` calibration → prospective `reserve_v2_30.json` (`m1-freeze-v2`). | `≥95.0%` exact `(decimal_value, scale_exp, period, row/col header)` accuracy; `100.0%` raw byte-offset round-trip integrity; `0` silent table drops. | `<90%` cell accuracy or any silent column-shift corruption. |
| **P0 — Analyst Validation Prototype** *(Active — v1.1)* | 3–5 live click-to-verify 10-K teardowns + live-formula `.xlsx` workbooks (`WITHHOLD_ONLY` mode) shown to 5–10 public/distressed credit analysts. | Qualitative & workflow signal on (a) click-to-verify value vs. 9fin/Octus, (b) live Excel export utility, and (c) priority between Exhibit 4.x/10.x indentures vs. multi-filing LTM bridges. | Analysts view 10-K click-to-verify + Excel export as insufficient wedge → pivot immediately to Exhibit 4.x/10.x debt-document verification before investing in M3/M4. |
| **M2-v2 — Out-of-Sample Verifier Precision & Semantic Binding** | Fresh sealed `reserve_v3_30.json` (disjoint from `dev_50` + retired `reserve_v2_30`); blind audit of `30` denied + `50` admitted claims. | **`M2-A`** G2b FA `≤15.0%`; **`M2-B`** `0/50` undetected smuggled numbers; **`M2-B2` (New)** `≤2.0%` (`≤1/50`) semantic misbinding errors (wrong cell/operand/direction) on admitted claims; **`M2-C`** `G1` retention `≥80%` on ≥1 model family. | `M2-B2 > 2.0%` or `M2-A > 20.0%` → keep `repair_enabled=False` and tighten closed-vocabulary module schemas. |
| **M3 — `D_only` 1-Turn Repair vs. Withholding/Redaction** *(Gated on M2-v2)* | Paired A/B test on sealed `reserve_v3_30.json` (only re-enabled if `M2-B2` passes). | `0` net active-error tick-up; `≥+10 pp` lift on families with `<90%` T0 pass; `≤2.0%` new semantic/unverified errors on repaired turns. | Any semantic stuffing regression `>2%` → permanently keep `WITHHOLD_ONLY` mode. |
| **M4 — Paid Moat Expansion (Exhibit 4.x/10.x Indentures or Multi-Filing LTM)** | Determined by P0 analyst interviews: either byte-anchored Exhibit 4.x/10.x credit-agreement covenant/LME verification OR 10-K + 10-Q + 8-K LTM bridges on 15 unseen HY issuers. | `≥95%` AST LTM accuracy / `≥85%` conflict & covenant-clause recall with `100%` byte-offset provenance. | Recall `<70%` → narrow scope to verified single-surface snapshots. |

---

### 5. Phased Build & Coherence Map

#### Solo-Builder Roadmap (v1.1)
- **Phase 1 — Upstream Typed Filing Ledger & M1 Harness (`DONE — m1-freeze-v2 PASS`):**
  - SEC accession pinner, Track A iXBRL, Track B HTML debt-footnote parser, NFKC narrative canonicalizer with lossless byte maps, and `NotReadManifest`.
- **Phase 2A — Zero-LLM Verification Kernel & Layer 3 Click-to-Verify / Excel Prototype (`ACTIVE — v1.1`):**
  - Pure decoupled verification kernel (`src/tieout/verify/`) with AST operand & metric semantic binding guards; **withhold-first default** (`repair_enabled=False`).
  - Static split-pane click-to-verify HTML viewer + audited live-formula `.xlsx` exporter (`src/tieout/export/`, `scripts/build_workpapers.py`, `dist/workpapers/`) over 3+ real stressed 10-K filings for immediate analyst discovery interviews.
- **Phase 2B — Confirmatory M2-v2 (`M2-B2` Semantic Binding) & Paid Moat Expansion:**
  - Driven directly by P0 analyst feedback: seal fresh `reserve_v3_30.json` for confirmatory `M2-v2`, and prioritize **Exhibit 4.x/10.x Credit Agreement & Indenture Verification** vs. **Multi-Filing LTM Excel Bridges (`M4`)**.

#### Explicit Non-Goals (Scope Firewall)
1. **No open-ended RAG chat box** ("Ask anything about this 10-K").
2. **No price targets, buy/sell recommendations, or DCF valuation models.**
3. **No live market-data terminal or broker integration** (no Bloomberg/FactSet/TRACE feeds in v1).
4. **No full credit-agreement legal parsing or automated LME legal opinions in v1** (unparsed Exhibit 4.x/10.x indentures live transparently in `not_read`).
5. **No multi-node federation, custom local decode-time logits processors, or learned/LLM verification models in v1.**
6. **No opaque "AI Confidence Score" badges**—only categorical, inspectable deterministic provenance tiers.
