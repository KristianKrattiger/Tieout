"""Structured 4-module Credit Proposer & Bounded 1-Turn D_only Repair Runner.

Pipeline per issuer:
1. Render ``FilingLedger`` + ``HandleAliasMap`` into a compact Markdown ledger view.
2. Turn 0: Prompt the ``LLMProvider`` with strict JSON schema for 4 credit modules
   (``MATURITY_WALL``, ``LIQUIDITY_RUNWAY``, ``LEVERAGE_COVERAGE``, ``COVENANT_TRAPS``),
   inline ``[@cN]``/``[@mN]``/``[@sN]`` handles, and ``DerivedMetricAST`` definitions.
3. Bookkeeper Turn 0: Expand short aliases and run the pure zero-LLM ``verify_workpaper``
   cascade (Stages 2.1-2.4 + artifact-only ``diagnose()``).
4. Paired Gate v2.1 Redaction Baseline: Run post-hoc sentence excision on the exact same
   Turn-0 raw drafts (zero extra inference).
5. Bounded 1-Turn ``D_only`` Repair: Freeze all passing Turn-0 claims; trigger at most 1
   scoped repair turn ONLY for claims with ``repair_triggered == True`` (concrete
   ``deterministic_hint``). Re-verify through Bookkeeper at ``turn_index=1``; anything
   still failing is cleanly admitted as whole-block ``UNVERIFIED_WITHHELD`` (never
   splicing ``[REDACTED]`` mid-sentence).
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Any

from pydantic import ValidationError

from tieout.propose.providers import LLMProvider, LLMResponse
from tieout.propose.redaction_baseline import (
    RedactionBaselineResult,
    run_gate_v21_redaction_baseline,
)
from tieout.propose.render import (
    RenderedLedger,
    render_ledger_for_proposer,
    render_local_repair_context,
)
from tieout.schemas import (
    ASTOperand,
    DerivedMetricAST,
    FilingLedger,
    HandleAliasMap,
    RepairTrace,
    WorkpaperClaim,
)
from tieout.verify import BookkeeperResult, ClaimProposal, verify_workpaper

_SHORT_METRIC_RE = re.compile(r"^m[1-9][0-9]*$")

PROPOSAL_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "derived_metrics": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "metric_id": {"type": "string"},
                    "label": {"type": "string"},
                    "basis": {
                        "type": "string",
                        "enum": ["GAAP", "NON_GAAP_MANAGEMENT", "ANALYST_BRIDGE"],
                    },
                    "formula_expr": {"type": "string"},
                    "operands": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "var_name": {"type": "string"},
                                "ref_type": {"type": "string", "enum": ["CELL", "METRIC"]},
                                "ref_id": {"type": "string"},
                            },
                            "required": ["var_name", "ref_type", "ref_id"],
                            "additionalProperties": False,
                        },
                    },
                    "result_unit": {
                        "type": "string",
                        "enum": [
                            "USD",
                            "EUR",
                            "GBP",
                            "SHARES",
                            "PERCENT",
                            "BPS",
                            "RATIO",
                            "YEARS",
                            "COUNT",
                            "OTHER",
                        ],
                    },
                    "claimed_display": {"type": "string"},
                },
                "required": [
                    "metric_id",
                    "label",
                    "basis",
                    "formula_expr",
                    "operands",
                    "result_unit",
                    "claimed_display",
                ],
                "additionalProperties": False,
            },
        },
        "claims": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "claim_id": {"type": "string"},
                    "module": {
                        "type": "string",
                        "enum": [
                            "MATURITY_WALL",
                            "LIQUIDITY_RUNWAY",
                            "LEVERAGE_COVERAGE",
                            "COVENANT_TRAPS",
                        ],
                    },
                    "prose_template": {"type": "string"},
                    "cited_cell_ids": {"type": "array", "items": {"type": "string"}},
                    "cited_span_ids": {"type": "array", "items": {"type": "string"}},
                    "cited_metric_ids": {"type": "array", "items": {"type": "string"}},
                },
                "required": [
                    "claim_id",
                    "module",
                    "prose_template",
                    "cited_cell_ids",
                    "cited_span_ids",
                    "cited_metric_ids",
                ],
                "additionalProperties": False,
            },
        },
    },
    "required": ["derived_metrics", "claims"],
    "additionalProperties": False,
}

TURN0_SYSTEM_PROMPT = """You are a senior distressed-credit analyst compiling an auditable 10-K credit tearsheet for Tieout.
Your output is verified deterministically by a zero-LLM verifier. Follow these strict grounding rules:

1. COVER ALL 4 CREDIT MODULES (emit 10-14 concise, high-signal claims total, 2-4 per module):
   - MATURITY_WALL: Near-term debt maturities, refinancing cliffs, major tranche schedules.
   - LIQUIDITY_RUNWAY: Unrestricted cash & equivalents, revolver availability, operating cash flow / capex burn.
   - LEVERAGE_COVERAGE: Total carrying/principal debt, net debt, GAAP operating income / EBITDA proxies, leverage & interest coverage ratios (using derived_metrics).
   - COVENANT_TRAPS: Disclosed financial maintenance covenants, springing thresholds, guarantees, lease obligations, subsequent events, and explicit NotReadManifest limitations (e.g., excluded Exhibit 4/10 indentures).

2. ZERO NUMERIC SMUGGLING IN PROSE (CRITICAL):
   - NEVER type raw numbers (dollar figures like "$450M", percentages like "5.5%", multiples like "4.8x", bps like "250 bps", or share counts) directly in prose_template.
   - ALWAYS embed every numeric figure strictly as an inline handle: [@cN] for a TypedCell or [@mN] for a DerivedMetricAST, and [@sN] for narrative CanonicalSpan provenance.
   - Example GOOD prose: "As of December 31, 2025, total long-term debt stood at [@c42] against unrestricted cash of [@c12], implying net debt of [@m2] and leverage of [@m3] per Note 11 [@s18]."
   - Only filing structural labels ("Form 10-K", "Item 7", "Note 11", "ASC 842"), filing fiscal years/dates ("2025", "December 31, 2025"), and tranche names verbatim inside a cited [@sN]/[@cN] may contain digits.

3. DERIVED METRICS (derived_metrics[]):
   - Name metric_id sequentially: "m1", "m2", "m3", ...
   - Allowed formula_expr operators ONLY: +, -, *, /, abs(), min(), max(), declared operand variable names, and structural integer constants {0, 1, 2, 4, 12, 100, 365, 10000}.
   - Every operand in operands[] must bind to an existing CELL ("cN") or upstream METRIC ("mN") with valid Python identifier var_name, and formula_expr MUST reference those exact var_name identifiers (e.g., if operands has var_name="lt_debt" with ref_id="c12" and var_name="cash" with ref_id="c4", write formula_expr="lt_debt - cash").
   - CRITICAL SCALE RULE: The verifier normalizes EVERY TypedCell to base units (decimal_value * 10**scale_exp). So adding a cell from an "($ in thousands)" table and an "($ in millions)" table works automatically in exact dollars! Write claimed_display matching the exact base-unit result (e.g., "$1,482.5M", "$2.35B", "4.8x", "12.5%").
   - Tag basis accurately: GAAP, NON_GAAP_MANAGEMENT, or ANALYST_BRIDGE.

4. STRICT PROVENANCE & HONESTY:
   - Cite ONLY handles ([cN], [sN]) that actually appear in the provided Filing Ledger.
   - Ensure every [@cN] matches the exact line item and period described in your sentence (never swap rows or years).
   - Never guess or fabricate numbers for items listed in NotReadManifest; note excluded exhibits/tables in prose alongside a relevant cited [@sN] span without inventing fake handles (NotReadManifest entries do not have [cN]/[sN] handles).
   - Return strictly valid JSON conforming to the provided schema."""

REPAIR_SYSTEM_PROMPT = """You are performing a scoped 1-turn deterministic D_only repair for Tieout.
Only the failing claims listed below need revision. Already-verified claims are frozen and must NOT be emitted.

Follow each verifier diagnostic hint strictly:
- SMUGGLED_NUMBER: Replace the offending unbound numeric literal in prose_template with an inline handle [@cN] from candidate_refs (or define a valid DerivedMetricAST [@mN]). Never leave raw numeric figures unbound in prose.
- MATH_MISMATCH / SCALE_MISMATCH: Update claimed_display to match the exact computed Decimal value and unit reported by the verifier (or fix the formula_expr / operands).
- ID_UNKNOWN: Replace the invalid handle with a real handle from the provided ledger snippets. If your Turn-1 repair introduces any new [@mN] handle, you MUST declare that metric in derived_metrics[].
- UNGROUNDED_ENTITY: Substitute the exact canonical term/line-item label from the cited span/cell, or rebind to the matching candidate handle, or cite the span defining the alias.

Return strictly valid JSON containing ONLY the revised failing claims (preserving their exact claim_id and module) and any revised/new derived_metrics they reference."""


@dataclass(frozen=True)
class ProposerRunResult:
    """Complete telemetry and verified outputs for one issuer + provider run."""

    ticker: str
    cik: str
    issuer_name: str
    provider: str
    model: str
    rendered: RenderedLedger
    turn0_response: LLMResponse
    turn1_response: LLMResponse | None
    turn0_proposals: tuple[ClaimProposal, ...]
    turn0_result: BookkeeperResult
    turn1_result: BookkeeperResult | None
    final_claims: tuple[WorkpaperClaim, ...]
    final_metrics: dict[str, DerivedMetricAST]
    redaction_baseline: RedactionBaselineResult
    repair_called: bool
    parse_warnings: tuple[str, ...]

    @property
    def total_input_tokens(self) -> int:
        t1 = self.turn1_response.input_tokens if self.turn1_response else 0
        return self.turn0_response.input_tokens + t1

    @property
    def total_output_tokens(self) -> int:
        t1 = self.turn1_response.output_tokens if self.turn1_response else 0
        return self.turn0_response.output_tokens + t1

    @property
    def total_latency_ms(self) -> int:
        t1 = self.turn1_response.latency_ms if self.turn1_response else 0
        return self.turn0_response.latency_ms + t1

    @property
    def turn0_claims_total(self) -> int:
        return len(self.turn0_result.claims)

    @property
    def turn0_passed_count(self) -> int:
        return len(self.turn0_result.admitted_claims)

    @property
    def turn0_violation_counts(self) -> dict[str, int]:
        counts: Counter[str] = Counter()
        for claim in self.turn0_result.withheld_claims:
            for tr in claim.repair_traces:
                counts[tr.violation_code] += 1
        return dict(counts)

    @property
    def d_only_triggered_claims(self) -> int:
        return len(self.turn0_result.claims_needing_repair)

    @property
    def turn1_rescued_claims(self) -> int:
        if self.turn1_result is None:
            return 0
        return len(self.turn1_result.admitted_claims)

    @property
    def final_tier_counts(self) -> dict[str, int]:
        counts: Counter[str] = Counter(c.trust_tier for c in self.final_claims)
        return dict(counts)

    @property
    def final_admitted_count(self) -> int:
        return sum(1 for c in self.final_claims if c.trust_tier != "UNVERIFIED_WITHHELD")


def _extend_alias_map_with_metrics(
    base_map: HandleAliasMap,
    filing_id: str,
    metric_short_ids: list[str],
) -> HandleAliasMap:
    """Add proposed ``m1``, ``m2``, ... short metric IDs bijectively to ``HandleAliasMap``."""
    s2c = dict(base_map.short_to_canonical)
    c2s = dict(base_map.canonical_to_short)
    for raw_mid in metric_short_ids:
        mid = raw_mid.strip()
        if not _SHORT_METRIC_RE.match(mid):
            continue
        if mid in s2c:
            continue
        canonical = f"m:{filing_id}:{mid}"
        if canonical in c2s:
            continue
        s2c[mid] = canonical
        c2s[canonical] = mid
    return HandleAliasMap(short_to_canonical=s2c, canonical_to_short=c2s)


def _parse_wire_payload(
    parsed_json: Any,
) -> tuple[list[ClaimProposal], list[DerivedMetricAST], list[str]]:
    """Parse structured JSON response into typed ``ClaimProposal`` and ``DerivedMetricAST`` lists."""
    warnings: list[str] = []
    if not isinstance(parsed_json, dict):
        warnings.append(f"LLM returned non-object JSON payload: {type(parsed_json).__name__}")
        return [], [], warnings

    metrics: list[DerivedMetricAST] = []
    raw_metrics = parsed_json.get("derived_metrics") or []
    if isinstance(raw_metrics, list):
        for idx, item in enumerate(raw_metrics):
            if not isinstance(item, dict):
                warnings.append(f"derived_metrics[{idx}] is not an object; skipped.")
                continue
            raw_ops = item.get("operands") or []
            ops_dict: dict[str, ASTOperand] = {}
            if isinstance(raw_ops, list):
                for op in raw_ops:
                    if not isinstance(op, dict):
                        continue
                    vname = str(op.get("var_name", "")).strip()
                    rtype = str(op.get("ref_type", "")).strip()
                    rid = str(op.get("ref_id", "")).strip()
                    if vname and rtype in ("CELL", "METRIC") and rid:
                        ops_dict[vname] = ASTOperand(
                            ref_type=rtype,  # type: ignore[arg-type]
                            ref_id=rid,
                        )
            elif isinstance(raw_ops, dict):
                for vname, op in raw_ops.items():
                    if isinstance(op, dict):
                        rtype = str(op.get("ref_type", "")).strip()
                        rid = str(op.get("ref_id", "")).strip()
                        if rtype in ("CELL", "METRIC") and rid:
                            ops_dict[str(vname)] = ASTOperand(
                                ref_type=rtype,  # type: ignore[arg-type]
                                ref_id=rid,
                            )
            if not ops_dict:
                warnings.append(f"derived_metrics[{idx}] has empty operands; skipped.")
                continue
            try:
                metrics.append(
                    DerivedMetricAST(
                        metric_id=str(item.get("metric_id", f"m{idx + 1}")).strip(),
                        label=str(item.get("label", "Derived Metric")).strip(),
                        basis=item.get("basis", "ANALYST_BRIDGE"),
                        formula_expr=str(item.get("formula_expr", "")).strip(),
                        operands=ops_dict,
                        result_unit=item.get("result_unit", "USD"),
                        claimed_display=str(item.get("claimed_display", "")).strip(),
                    )
                )
            except ValidationError as exc:
                warnings.append(f"derived_metrics[{idx}] validation error: {exc.errors()[0]['msg']}")

    proposals: list[ClaimProposal] = []
    raw_claims = parsed_json.get("claims") or []
    if isinstance(raw_claims, list):
        seen_ids: set[str] = set()
        for idx, item in enumerate(raw_claims):
            if not isinstance(item, dict):
                warnings.append(f"claims[{idx}] is not an object; skipped.")
                continue
            cid = str(item.get("claim_id") or f"clm_{idx + 1:02d}").strip()
            if cid in seen_ids:
                cid = f"{cid}_{idx + 1}"
            seen_ids.add(cid)
            try:
                proposals.append(
                    ClaimProposal(
                        claim_id=cid,
                        module=item.get("module", "COVENANT_TRAPS"),
                        prose_template=str(item.get("prose_template", "")).strip(),
                        cited_cell_ids=tuple(str(x).strip() for x in (item.get("cited_cell_ids") or []) if str(x).strip()),
                        cited_span_ids=tuple(str(x).strip() for x in (item.get("cited_span_ids") or []) if str(x).strip()),
                        cited_metric_ids=tuple(str(x).strip() for x in (item.get("cited_metric_ids") or []) if str(x).strip()),
                    )
                )
            except ValidationError as exc:
                warnings.append(f"claims[{idx}] validation error: {exc.errors()[0]['msg']}")

    return proposals, metrics, warnings


def run_proposer_pipeline(
    *,
    ticker: str,
    ledger: FilingLedger,
    provider: LLMProvider,
    base_alias_map: HandleAliasMap | None = None,
    turn0_max_tokens: int = 8192,
    turn1_max_tokens: int = 8192,
    repair_enabled: bool = False,
) -> ProposerRunResult:
    """Execute Turn-0 proposal, Bookkeeper verification, paired redaction, and optional 1-turn repair.

    Per v1.1 withhold-first policy, ``repair_enabled`` defaults to ``False`` (failing Turn-0
    claims stay cleanly ``UNVERIFIED_WITHHELD`` with zero repair calls). Pass
    ``repair_enabled=True`` explicitly to evaluate the bounded 1-turn ``D_only`` repair loop.
    """
    alias_base = base_alias_map if base_alias_map is not None else HandleAliasMap.from_ledger(ledger)
    rendered = render_ledger_for_proposer(ledger, alias_base)
    filing_id = next(iter(ledger.filings.keys()))

    # 1. Turn 0: Generate structured 4-module tearsheet draft.
    turn0_user_prompt = (
        "Analyze the pinned 10-K Filing Ledger below and produce the 4-module credit tearsheet "
        "(MATURITY_WALL, LIQUIDITY_RUNWAY, LEVERAGE_COVERAGE, COVENANT_TRAPS) as strict JSON.\n\n"
        f"{rendered.text}"
    )
    turn0_resp = provider.generate(
        user_prompt=turn0_user_prompt,
        system_prompt=TURN0_SYSTEM_PROMPT,
        json_mode=True,
        json_schema=PROPOSAL_JSON_SCHEMA,
        max_tokens=turn0_max_tokens,
    )

    turn0_proposals, turn0_metrics, warnings = _parse_wire_payload(turn0_resp.parsed_json)
    alias_t0 = _extend_alias_map_with_metrics(
        alias_base, filing_id, [m.metric_id for m in turn0_metrics]
    )

    # 2. Bookkeeper Turn 0 verification.
    turn0_res = verify_workpaper(
        turn0_proposals,
        turn0_metrics,
        ledger,
        alias_map=alias_t0,
        turn_index=0,
    )

    # 3. Paired Gate v2.1 post-hoc redaction baseline on exact Turn-0 raw drafts.
    redaction_res = run_gate_v21_redaction_baseline(
        turn0_proposals, turn0_res, alias_map=alias_t0
    )

    # 4. Bounded 1-Turn D_only Repair (ONLY when repair_enabled=True and repair_triggered=True).
    repair_target_ids = set(turn0_res.claims_needing_repair) if repair_enabled else set()
    turn0_prop_by_id = {p.claim_id: p for p in turn0_proposals}
    turn0_claim_by_id = {c.claim_id: c for c in turn0_res.claims}

    if not repair_target_ids:
        final_t0_claims = turn0_res.claims
        if not repair_enabled and turn0_res.claims_needing_repair:
            # Mark skipped Turn-0 hints cleanly WITHHELD in withhold-only mode.
            final_t0_claims = tuple(
                c.model_copy(
                    update={
                        "repair_traces": tuple(
                            rt.model_copy(update={"post_repair_outcome": "WITHHELD"})
                            if rt.post_repair_outcome is None
                            else rt
                            for rt in c.repair_traces
                        )
                    }
                )
                if c.trust_tier == "UNVERIFIED_WITHHELD"
                else c
                for c in turn0_res.claims
            )
        return ProposerRunResult(
            ticker=ticker,
            cik=ledger.issuer_cik,
            issuer_name=ledger.issuer_name,
            provider=provider.provider,
            model=provider.model,
            rendered=rendered,
            turn0_response=turn0_resp,
            turn1_response=None,
            turn0_proposals=tuple(turn0_proposals),
            turn0_result=turn0_res,
            turn1_result=None,
            final_claims=final_t0_claims,
            final_metrics=turn0_res.metrics,
            redaction_baseline=redaction_res,
            repair_called=False,
            parse_warnings=tuple(warnings),
        )

    failing_payloads: list[dict[str, object]] = []
    traces_by_claim: dict[str, tuple[RepairTrace, ...]] = {}
    for cid in turn0_res.claims_needing_repair:
        prop = turn0_prop_by_id[cid]
        claim = turn0_claim_by_id[cid]
        failing_payloads.append(
            {
                "claim_id": prop.claim_id,
                "module": prop.module,
                "prose_template": prop.prose_template,
                "cited_cell_ids": list(prop.cited_cell_ids),
                "cited_span_ids": list(prop.cited_span_ids),
                "cited_metric_ids": list(prop.cited_metric_ids),
            }
        )
        traces_by_claim[cid] = claim.repair_traces

    repair_context = render_local_repair_context(
        ledger,
        alias_t0,
        failing_claims_payload=failing_payloads,
        traces_by_claim=traces_by_claim,
        metrics_by_id=turn0_res.metrics,
    )
    turn1_resp = provider.generate(
        user_prompt=repair_context,
        system_prompt=REPAIR_SYSTEM_PROMPT,
        json_mode=True,
        json_schema=PROPOSAL_JSON_SCHEMA,
        max_tokens=turn1_max_tokens,
    )
    raw_t1_props, raw_t1_metrics, t1_warnings = _parse_wire_payload(turn1_resp.parsed_json)
    warnings.extend(f"turn1: {w}" for w in t1_warnings)

    # Scope Turn-1 proposals strictly to failing target claim IDs (frozen claims stay untouched).
    repaired_props = [p for p in raw_t1_props if p.claim_id in repair_target_ids]

    # Merge metrics: keep verified Turn-0 metrics frozen; allow revised/new metrics for Turn 1.
    alias_t1 = _extend_alias_map_with_metrics(
        alias_t0, filing_id, [m.metric_id for m in raw_t1_metrics]
    )
    merged_metrics_by_canonical: dict[str, DerivedMetricAST] = {}
    for canonical_mid, m in turn0_res.metrics.items():
        if m.verification_status == "VERIFIED":
            merged_metrics_by_canonical[canonical_mid] = m
    for m in raw_t1_metrics:
        canonical_mid = alias_t1.short_to_canonical.get(m.metric_id, m.metric_id)
        if canonical_mid not in merged_metrics_by_canonical:
            merged_metrics_by_canonical[canonical_mid] = m
    # Keep any un-repaired Turn-0 metrics so references remain resolvable for error attribution.
    for canonical_mid, m in turn0_res.metrics.items():
        if canonical_mid not in merged_metrics_by_canonical:
            merged_metrics_by_canonical[canonical_mid] = m

    turn1_res = verify_workpaper(
        repaired_props,
        list(merged_metrics_by_canonical.values()),
        ledger,
        alias_map=alias_t1,
        turn_index=1,
    )
    t1_claim_by_id = {c.claim_id: c for c in turn1_res.claims}

    # Assemble final workpaper claims in original Turn-0 order.
    final_claims: list[WorkpaperClaim] = []
    for t0_claim in turn0_res.claims:
        cid = t0_claim.claim_id
        if cid not in repair_target_ids:
            # Either already passed on Turn 0 (FROZEN) or D_only skipped (WITHHELD).
            final_claims.append(t0_claim)
            continue

        t1_claim = t1_claim_by_id.get(cid)
        if t1_claim is None:
            # Repair call omitted the claim -> cleanly withhold whole block with STILL_FAILED traces.
            updated_t0_traces = tuple(
                tr.model_copy(update={"post_repair_outcome": "STILL_FAILED"})
                for tr in t0_claim.repair_traces
            )
            final_claims.append(t0_claim.model_copy(update={"repair_traces": updated_t0_traces}))
            continue

        if t1_claim.trust_tier != "UNVERIFIED_WITHHELD":
            # Rescued on Turn 1! Preserve resolved Turn-0 audit traces on the admitted claim.
            resolved_traces = tuple(
                tr.model_copy(update={"post_repair_outcome": "RESOLVED"})
                for tr in t0_claim.repair_traces
            )
            final_claims.append(t1_claim.model_copy(update={"repair_traces": resolved_traces}))
        else:
            # Still failed after Turn 1 -> cleanly withhold whole block with Turn-0 + Turn-1 lineage.
            failed_t0_traces = tuple(
                tr.model_copy(update={"post_repair_outcome": "STILL_FAILED"})
                for tr in t0_claim.repair_traces
            )
            final_claims.append(
                t1_claim.model_copy(
                    update={"repair_traces": (*failed_t0_traces, *t1_claim.repair_traces)}
                )
            )

    return ProposerRunResult(
        ticker=ticker,
        cik=ledger.issuer_cik,
        issuer_name=ledger.issuer_name,
        provider=provider.provider,
        model=provider.model,
        rendered=rendered,
        turn0_response=turn0_resp,
        turn1_response=turn1_resp,
        turn0_proposals=tuple(turn0_proposals),
        turn0_result=turn0_res,
        turn1_result=turn1_res,
        final_claims=tuple(final_claims),
        final_metrics=turn1_res.metrics,
        redaction_baseline=redaction_res,
        repair_called=True,
        parse_warnings=tuple(warnings),
    )
