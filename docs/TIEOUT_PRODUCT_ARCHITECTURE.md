# Tieout — Product & System Architecture

> **Status:** `LOCKED — v1.0 (2026-12-01)`  
> **Initial Wedge:** Public Credit & Distressed-Debt Diligence (Click-to-Verify 10-K Credit Tearsheets)  
> **Governing Principle:** *Probabilistic models propose analysis; deterministic systems canonicalize filings, verify provenance and arithmetic, drive bounded repair, and decide what is admitted into a workpaper.*

---

## Locked Architecture Decisions (v1.0)

Five architectural decisions are frozen before Phase 1 engineering begins:

1. **Language & Core Boundary:** **Python 3.12** for Layer 1 (Typed Filing Ledger) and Layer 2 (Deterministic Verification & `D_only` Repair Engine), keeping the verification kernel pure and cleanly decoupled from I/O and LLM providers. Layer 3 (Workpaper UI) is a thin static TypeScript viewer built only after M1–M4 pass.
2. **v1 Filing Scope:** Target a **single latest 10-K** per issuer for M1–M3 (Debt Maturity Wall, Liquidity & Runway, Leverage & Interest Coverage, Footnote/Covenant Traps) before adding multi-filing 10-Q/8-K LTM bridging in M4. Every `TypedCell` retains `filing_id`, `period_start`, and `period_end` so multi-filing bridges plug in without schema breakage.
3. **Strict Zero-LLM Verification (v1):** The quarantined lexical semantic arbiter is **removed from v1**. Residual non-numeric alias misses (`OPEB`, `"The Firm"`) route strictly through the deterministic `D_only` 1-turn repair loop (instructing the proposer to use the filing's canonical term or cite the `CanonicalSpan` defining the alias). A semantic arbiter is reconsidered *only* if M2 empirically proves lexical false alarms degrade coverage below bar.
4. **Short Session Handle Aliases:** `FilingLedger` stores canonical long IDs (`c:10K25:T14:R04:C02`, `s:10K25:N11:P004`), while the LLM interacts strictly with short local aliases (`[c1]`, `[s1]`, `[m1]`) via a deterministic, bijective per-run `HandleAliasMap`. Layer 2 expands short aliases back to canonical IDs before verification, eliminating `ID_UNKNOWN` typo churn.
5. **Track A vs. Track B Parser Split:** Use `edgartools` (MIT) for **Track A** iXBRL fact and primary-statement extraction; concentrate custom engineering on **Track B** (deterministic HTML debt-footnote table grid/scale/superscript parser), NFKC/page-break canonical narrative extraction with lossless raw byte-offset maps, and `NotReadManifest`.

---

## Phase 1: Empirical Audit & Hard Product Design Constraints

Every architectural decision in **Tieout** is grounded in measured outcomes and negative results published in the [`krattiger.dev` engineering ledger](https://krattiger.dev/ledger/) (snapshot built `2026-12-01`; `ledger.json`).

> **Scope & Provenance Note on `Attest`:** An audit of `https://krattiger.dev` (`sitemap.xml`, `ledger.json`, `/projects/`, `/about/`) and local sibling workspaces confirmed that **`Attest` is not published or present**. Per strict ledger discipline, no `Attest` specifications are invented here; all inherited primitives trace strictly to published artifacts in `diligence-gate`, `Receipts + Assay`, `GIN`, `SEAR`, `Latch`, and `Backstop + Diagnosis`.

### Empirical Finding → Product Design Constraint Matrix

| Source Project & Evidence ID | Verified Empirical Finding | Hard Product Design Constraint for Tieout |
| :--- | :--- | :--- |
| **`diligence-gate` (Part 2)** `#diligence-gate-stage5-reserve` | Freezing Gate v2.1 after calibration (`test.jsonl`, `N=79`, `13.3%` FA / `86.7%` precision) and deploying on 55 unseen SEC issuers (`reserve.jsonl`) pushed G2b false alarms from **`13.3% → 46.7%`** (precision `53.3%`, Wilson CI `[36.1%, 69.8%]`) and dropped `glm_base` G1b factual retention to `71.1%`. Unseen failure modes: mid-sentence HTML page numbers (`\n99\n`), Unicode curly apostrophes (`’` vs `'`), table parenthesis spaces (`( 5,470 )`), `1H` vs `H1` shorthand, short dates (`9/30/20`), singular/plural drift. | **C1 — Upstream Canonicalization, Never Downstream Regex Patching:** Canonicalize filings *upstream* (NFKC, page-break strip, typed table extraction with scale/period metadata) into immutable `cell_id`s and `span_id`s before the model sees text. Treat deterministic verifier rules as statistical models requiring issuer-disjoint holdout validation. |
| **`diligence-gate` (Part 2)** `#diligence-gate-nli-negative` | Replaying `cross-encoder/nli-deberta-v3-base` across all `2,119` Stage 3 claims (`1,450` extracted, `669` derived) collapsed into **`71.2%–100.0%` task abstention** across every threshold mode, scoring valid `false_alarm` claims worse than true errors (`quote_ent` `0.053` vs `0.143`). Failure causes: multi-year table contradiction poison (`full_con = 0.700`), unit-scale blindness (`$40,000` in thousands → `$40M` scored `con = 0.999`), SEC first-person pronoun shifts (`"We"` → issuer name scored `con = 0.997`), and derived math (`5.4%` entailment). | **C2 — Zero General-Domain NLI (and Zero-LLM Verifier in v1):** Ban off-the-shelf MNLI cross-encoders entirely. Quantitative grounding uses typed `cell_id` bindings plus a deterministic unit-aware AST evaluator; v1 routes non-numeric lexical alias misses through bounded `D_only` repair rather than learned verifiers. |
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
**Tieout** is an **auditable credit workpaper compiler**, not a RAG chatbot. It compiles pinned SEC EDGAR 10-K filings into a typed intermediate representation (`FilingLedger`), exposes short session aliases (`[c1]`, `[s1]`) to the LLM proposer, verifies every handle, prose number, and `DerivedMetricAST` deterministically (zero LLM in the verifier), executes bounded 1-turn `D_only` repair on deterministic violations, and emits a **click-to-verify workpaper** where every figure snaps directly to its immutable raw EDGAR source cell and calculation proof.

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
        ALIAS["HandleAliasMap<br/>c:10K25:T14:R04:C02 ⇄ c1"]
        PARSE --> LEDGER --> ALIAS
    end

    subgraph PZ["Probabilistic zone — proposes only"]
        LLM["LLM Credit Proposer<br/>tearsheet prose + [@c1] handles<br/>+ DerivedMetricAST"]
    end

    subgraph L2["Layer 2 · Verify & Repair — zero LLM"]
        GATE["Expand aliases → canonical IDs<br/>4-stage cascade: IDs · AST math<br/>smuggling · conflicts"]
        DIAG["diagnose()<br/>→ RepairTrace"]
        BK["Sole-writer<br/>Bookkeeper"]
        GATE -- "pass" --> BK
        GATE -- "violation" --> DIAG
        DIAG -- "no hint or<br/>turn 1 spent" --> BK
    end

    subgraph L3["Layer 3 · Auditable Workpaper — post-M4"]
        BUNDLE[("WorkpaperBundle JSON<br/>claims · ASTs · trust tiers")]
        VIEW["Split-pane viewer<br/>tearsheet ⇄ raw 10-K bytes<br/>NotRead footer"]
        BUNDLE --> VIEW
    end

    EDGAR --> PARSE
    ALIAS -- "short handles only" --> LLM
    LLM -- "proposal" --> GATE
    DIAG -. "repair hint<br/>turn 0 · failing claims only" .-> LLM
    BK -- "WorkpaperClaim + tier" --> BUNDLE
    LEDGER -. "ByteAnchor<br/>click-to-verify" .-> VIEW

    classDef prob fill:#fff4e0,stroke:#d9822b,stroke-width:2px,stroke-dasharray:5 3,color:#3a2a10
    classDef store fill:#eef3fb,stroke:#4a6fa5,color:#13243d
    class LLM prob
    class EDGAR,LEDGER,BUNDLE store
```

The LLM is the only probabilistic component, and it never touches canonical IDs, raw bytes, or the admission decision. It sees short handles going in, its output is checked by deterministic code coming out, and it gets at most one repair turn, only when `diagnose()` gives it a concrete hint. Every admitted figure keeps its `ByteAnchor`, so the viewer can jump straight from any number to its raw EDGAR bytes.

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
   - Canonical ledger IDs (`c:10K25:T14:R04:C02`, `s:10K25:N11:P004`) guarantee global stability across multi-filing future extensions.
   - Before prompting, `HandleAliasMap` builds a deterministic, bijective short-handle view (`c1..cN`, `s1..sM`) so the LLM never suffers typo churn on 24-character canonical IDs.

---

#### Layer 2 — Zero-LLM Verifier-Guided Repair & Cascade Engine (Python 3.12)

Layer 2 enforces strict **zero-LLM verification** in v1: every check in the admission cascade is deterministic Python code over `Decimal` arithmetic and canonical ledger indices.

```mermaid
flowchart TD
    PROP["LLM Credit Proposer<br/>reads short aliases c1, s1<br/>emits tearsheet + handles + ASTs"]
    EXP["Expand via HandleAliasMap<br/>c1, s1 → canonical IDs"]

    subgraph GATE["Deterministic verification cascade — zero LLM"]
        V1["2.1 Handle & canonical-term check<br/>ID_UNKNOWN · UNGROUNDED_ENTITY"]
        V2["2.2 Restricted AST DAG evaluator<br/>CYCLE_ERROR · UNIT_MISMATCH · MATH_MISMATCH"]
        V3["2.3 Prose anti-smuggling scanner<br/>SMUGGLED_NUMBER"]
        V4["2.4 Cross-table conflict detector<br/>face principal vs carrying value"]
        V1 --> V2 --> V3 --> V4
    end

    DIAG{"Artifact-only diagnose()<br/>emits RepairTrace"}
    REP["1-turn D_only repair<br/>failing claims only<br/>verified claims stay frozen"]
    BK["Sole-writer Bookkeeper admission"]

    T1(["DETERMINISTIC_EXACT"])
    T2(["DERIVED_AST"])
    T3(["CONFLICT_FLAGGED<br/>both figures shown"])
    T4(["UNVERIFIED_WITHHELD<br/>gap card, never [REDACTED]"])

    PROP --> EXP --> V1
    V4 -- "all checks pass" --> BK
    GATE -- "any violation" --> DIAG
    DIAG -- "actionable hint AND turn = 0" --> REP
    REP -- "revised failing claims" --> EXP
    DIAG -- "no hint OR turn = 1 spent" --> BK
    BK --> T1 & T2 & T3 & T4

    classDef prob fill:#fff4e0,stroke:#d9822b,stroke-width:2px,stroke-dasharray:5 3,color:#3a2a10
    classDef ok fill:#eaf6ee,stroke:#3d8b57,color:#12301c
    classDef warn fill:#fff8e1,stroke:#c99a1e,color:#3a2e08
    classDef gap fill:#fbeeee,stroke:#b54a4a,color:#3d1313
    class PROP,REP prob
    class T1,T2 ok
    class T3 warn
    class T4 gap
```

1. **Structured Proposal Over Short Aliases:**
   - The LLM reads credit-relevant ledger tables and narrative spans annotated with `[c1]`, `[s1]` handles and emits the 4-module tearsheet with inline handles (`[@c1]`, `[@m1]`, `[@s1]`), `WorkpaperClaim[]`, and `DerivedMetricAST[]`.
2. **Alias Expansion + 4-Stage Deterministic Verification Cascade:**
   - **Stage 2.1 — Handle, Offset & Canonical Term Check:** Expands short aliases via `HandleAliasMap`; checks handle existence (`ID_UNKNOWN`) and exact canonical term/entity presence against cited `CanonicalSpan`s + `FilingLedger.issuer_aliases` (`UNGROUNDED_ENTITY`).
   - **Stage 2.2 — Restricted AST DAG Evaluator:** Topologically sorts `DerivedMetricAST` nodes (rejecting cycles), validates unit compatibility and `Decimal` scaling (`scale_exp`), evaluates exact arithmetic, and checks rendered display strings within half-ULP rounding (`MATH_MISMATCH`, `UNIT_MISMATCH`, `CYCLE_ERROR`).
   - **Stage 2.3 — Prose Anti-Smuggling Scanner:** Scans every numeric literal in rendered prose. Every number must bind explicitly to an admitted `TypedCell` or `DerivedMetricAST` output (excluding allowlisted structural tokens such as filing years, `10-K`, `ASC 842`, `Note 11`). Any unbound literal triggers `SMUGGLED_NUMBER`.
   - **Stage 2.4 — Cross-Table Conflict Detector:** Compares semantically linked balance figures within the 10-K (e.g., Balance Sheet total debt carrying value vs. Debt Note aggregate principal face value; Cash vs. Restricted Cash totals) and attaches `CONFLICT_FLAGGED` notices when discrepancies exceed materiality thresholds rather than letting prose silently pick one number.
3. **Strict Zero-LLM `D_only` 1-Turn Repair Loop:**
   - Artifact-only `diagnose()` builds a `RepairTrace` strictly from the failing fragment and `FilingLedger` state (zero ground truth).
   - **Handles non-numeric alias misses deterministically (Lock #3):** If a prose claim uses an unanchored alias or acronym (e.g., `"OPEB"` or `"The Firm"`), `diagnose()` emits an `UNGROUNDED_ENTITY` repair hint instructing the proposer either to substitute the filing's exact canonical phrase from the cited `span_id` or to cite the `span_id` where the filing defines the alias.
   - **`D_only` Trigger:** Fires **only** when `diagnose()` produces an actionable hint, capped strictly at **1 repair turn**, scoped exclusively to failing claims (already-verified claims remain frozen).
   - **Clean Withholding Fallback:** Any claim still failing after turn 1 (or lacking an actionable hint) is cleanly withheld behind an explicit `UNVERIFIED_WITHHELD` gap card—never excised mid-sentence with `[REDACTED]` holes.

---

#### Layer 3 — Auditable Workpaper & Distribution Surface (Post-M4)

Layer 3 is a thin, static TypeScript split-pane web viewer consuming immutable `WorkpaperBundle` JSON artifacts—built **only after M1–M4 pass**:
- **Left Pane:** 4-Module Credit Tearsheet (`Debt Maturity Wall`, `Liquidity & Runway`, `Leverage & Interest Coverage`, `Footnote & Covenant Traps`) badged strictly by deterministic trust tier (`CELL`, `AST`, `SPAN`, `CONFLICT`, `WITHHELD / NOT READ`).
- **Right Pane:** Synchronized immutable raw EDGAR 10-K HTML viewer scrolling directly to `[raw_byte_start, raw_byte_end]` inside its full table header / paragraph context (`prev`/`next` spans).
- **Expandable AST Proof Drawer:** Clicking any `AST` metric expands the exact symbolic formula, resolved leaf `TypedCell` values and scale conversions, exact `Decimal` result, and one-click CSV/Excel formula export.
- **Persistent `NotRead` Footer:** Displays pinned accession number, SHA-256 digest, verified-vs-withheld counts, and every unparsed table or uningested exhibit (e.g., Exhibit 4.x/10.x credit agreements).
- **Zero-Warm-Intro Distribution Loop:** Static, shareable public teardowns of topical stressed/high-yield 10-K filings published directly to credit communities—letting analysts verify any number in `<500ms` with one click.

---

### 3. Core Data Contracts & Epistemic Invariants

Canonical Python 3.12 Pydantic v2 contracts live in [`src/tieout/schemas.py`](../src/tieout/schemas.py) and use `decimal.Decimal` strictly for all numeric values (never IEEE-754 `float`).

#### Core Models Summary

| Contract | Purpose & Key Invariants |
| :--- | :--- |
| **`PinnedFiling`** | Immutable SEC EDGAR filing record: `filing_id`, `cik`, `accession_number`, `form_type`, `filing_date`, `period_end`, `source_url`, `sha256`, `byte_length`, `local_path`. |
| **`ByteAnchor`** | Lossless raw source pointer: `filing_id`, `raw_byte_start >= 0`, `raw_byte_end > raw_byte_start`, optional `dom_selector`. |
| **`TypedCell`** | Atomic tabular datum: `cell_id`, `filing_id`, `table_id`, `raw_text`, `decimal_value: Decimal`, `scale_exp: int`, `unit`, `period_type`, `period_start`, `period_end`, `row_header_path`, `col_header_path`, `xbrl_tag`, `footnote_refs`, `source_anchor: ByteAnchor`, `extraction_source` (`IXBRL` \| `HTML_TABLE_PARSER`). |
| **`CanonicalSpan`** | Normalized narrative unit: `span_id`, `filing_id`, `section_path`, `canonical_text`, `raw_anchor: ByteAnchor`, strictly monotonic `char_to_raw_byte_map`, `prev_span_id`, `next_span_id`. |
| **`NotReadEntry`** | Explicit accounting for unparsed tables, image schedules, excluded exhibits, or fetch failures (`entry_id`, `filing_id`, `reason`, `location_hint`, optional `raw_anchor`). |
| **`FilingLedger`** | Immutable container binding `issuer_cik`, `issuer_name`, `issuer_aliases`, `parser_version`, `filings`, `cells`, `spans`, `not_read`. |
| **`HandleAliasMap`** | Deterministic, strictly bijective per-run mapping between canonical IDs (`c:...`, `s:...`, `m:...`) and short LLM session handles (`c1`, `s1`, `m1`). |
| **`DerivedMetricAST`** | Acyclic arithmetic node: `metric_id`, `label`, `basis` (`GAAP` \| `NON_GAAP_MANAGEMENT` \| `ANALYST_BRIDGE`), restricted `formula_expr`, typed `operands` (`CELL` \| `METRIC`, no ungrounded raw literals), `result_unit`, deterministically computed `computed_decimal: Decimal | None`, `claimed_display`, `verification_status`. |
| **`RepairTrace`** | Artifact-only diagnostic log: `trace_id`, `turn_index` (`0` \| `1`), `target_claim_id`, `violation_code`, `offending_fragment`, optional `deterministic_hint`, `candidate_refs`, `repair_triggered` (`D_only` invariant: true iff hint exists and `turn_index == 0`), `post_repair_outcome`. |
| **`WorkpaperClaim`** | Sole-writer admitted workpaper unit: `claim_id`, `module`, `prose_template`, `cited_cell_ids`, `cited_span_ids`, `cited_metric_ids`, `trust_tier` (`DETERMINISTIC_EXACT` \| `DERIVED_AST` \| `CONFLICT_FLAGGED` \| `UNVERIFIED_WITHHELD`), `conflicts`, `repair_traces`. |

#### Non-Negotiable Epistemic Invariants
1. **Refusal / Withholding Over Confabulation:** Missing disclosures or claims still failing after turn 1 emit explicit `UNVERIFIED_WITHHELD` or `NOT_READ` gaps—never interpolated guesses.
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

#### Preregistered, Falsifiable Engineering Milestones (Pre-UI Gate)

**Zero Layer 3 UI polish begins until M1–M4 pass on strictly issuer-disjoint sealed reserve splits.** Full M1 protocol is locked in [`docs/M1_PREREG.md`](./M1_PREREG.md).

| Milestone | Scope & Dataset (Issuer-Disjoint) | Pass Bar (Preregistered) | Falsification / Kill Signal |
| :--- | :--- | :--- | :--- |
| **M1 — Upstream Ledger Fidelity** | Single latest 10-K per issuer; calibrate on `data/splits/dev_20.json`, freeze parser, evaluate prospectively on sealed `data/splits/reserve_30.json` (30 unseen HY issuers). | `≥95.0%` exact `(decimal_value, scale_exp, period, row/col header)` accuracy on parsed debt/statement tables; `100.0%` raw byte-offset round-trip integrity; `0` silent table drops (`100%` unparseable tables in `not_read`). | `<90%` cell accuracy or any silent column-shift corruption → redesign Track B HTML grid/scale parser before touching Layer 2. |
| **M2 — Out-of-Sample Zero-LLM Verifier Precision** | Freeze Layer 1 + Layer 2 zero-LLM verifier; run untouched on sealed `reserve_30.json` (single latest 10-K); manual G2b audit of `30` denied + `50` admitted claims. | Out-of-sample G2b manual false-alarm rate **`≤15.0%`** (beating `diligence-gate` Stage 5's `46.7%` baseline); **`0/50`** undetected smuggled prose numbers; `G1` retention `≥80%`. | FA `>20%` → audit whether residual lexical alias misses drive the gap (only empirically valid trigger to reconsider a semantic arbiter). |
| **M3 — `D_only` 1-Turn Repair vs. Post-Hoc Redaction** | Paired A/B test on sealed `reserve_30.json` (single 10-K) comparing Gate v2.1 post-hoc redaction vs. Tieout 1-turn `D_only` repair (Holm-Bonferroni across ≥2 LLM families). | Zero net active-error tick-up over raw draft (reversing Stage 5's `9→16` / `11→17`); `≥+10 pp` higher verified retention vs. redaction; `≤2.0%` new unverified errors on repaired turns. | Repair increases active errors, exceeds `2%` regression rate, or yields `<+5 pp` lift → drop repair loop and use clean block-level withholding. |
| **M4 — Multi-Filing LTM Bridge & Conflict Recall** | Extend Layer 1–2 to latest 10-K + subsequent 10-Q + refinancing 8-Ks on 15 unseen stressed/HY issuers (testing `filing_id` / `period_start` / `period_end` extensibility). | `≥90%` 4-module completeness; `≥95%` AST LTM bridge accuracy vs. Excel gold; **`≥85%`** recall surfacing face-vs-carrying and subsequent-event discrepancies as `CONFLICT_FLAGGED` (beating `sear-demo`'s `1/5`). | Conflict recall `<70%` or LTM bridge accuracy `<90%` → ship v1 strictly as single-10-K snapshots until cross-filing alignment passes. |

---

### 5. Phased Build & Coherence Map

#### Solo-Builder Roadmap
- **Phase 1 — Upstream Typed Filing Ledger & M1 Harness (Active):**
  - Implement SEC-compliant accession pinner (`src/tieout/edgar/pin.py`), Track A (`edgartools` iXBRL extractor), Track B (custom HTML debt-footnote grid/scale/superscript parser), NFKC/page-break narrative canonicalizer with lossless byte maps, and `NotReadManifest` on `dev_20.json`.
  - **Exit Gate:** Freeze parser commit and pass **M1** on sealed `reserve_30.json`.
- **Phase 2 — Zero-LLM Verification Kernel, `D_only` Repair & M2–M4 Benchmarks:**
  - Implement pure decoupled verification kernel (`HandleAliasMap` expansion, ID/offset check, restricted `Decimal` AST DAG evaluator, prose anti-smuggling scanner, cross-table conflict detector, artifact-only `diagnose()`).
  - Run preregistered M2 and M3 single-10-K benchmarks against frozen Gate v2.1 baseline, then extend to multi-filing LTM bridges for M4.
  - **Exit Gate:** Pass **M2**, **M3**, and **M4**.
- **Phase 3 — Static TypeScript Workpaper UI & Live Public Teardowns:**
  - Build static split-pane click-to-verify viewer over `WorkpaperBundle` JSON + pinned EDGAR HTML, with expandable AST proof drawer and CSV/Excel export.
  - Publish 5–10 audited public teardowns on topical stressed/high-yield issuers.

#### Explicit Non-Goals (Scope Firewall)
1. **No open-ended RAG chat box** ("Ask anything about this 10-K").
2. **No price targets, buy/sell recommendations, or DCF valuation models.**
3. **No live market-data terminal or broker integration** (no Bloomberg/FactSet/TRACE feeds in v1).
4. **No full credit-agreement legal parsing or automated LME legal opinions in v1** (unparsed Exhibit 4.x/10.x indentures live transparently in `not_read`).
5. **No multi-node federation, custom local decode-time logits processors, or learned/LLM verification models in v1.**
6. **No opaque "AI Confidence Score" badges**—only categorical, inspectable deterministic provenance tiers.
