"""Prospective M2 & M3 reserve runner over data/splits/reserve_v2_30.json (Gemini + Claude).

Executes the frozen ``m2-m3-freeze`` proposer + zero-LLM verifier + paired Gate v2.1
redaction baseline across all 30 reserve issuers x 2 model families (60 runs total),
with per-run resumability, bounded concurrency, Holm-Bonferroni paired A/B statistics,
and commit-seeded (``m2-m3-freeze[:16]``) blind G2b audit sheet generation (30 denied
+ 50 admitted claims).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from tieout.ledger.builder import build_filing_ledger
from tieout.propose import (
    ClaudeProvider,
    GeminiProvider,
    LLMProvider,
    LLMProviderError,
    ProposerRunResult,
    load_provider_config,
    run_proposer_pipeline,
)
from tieout.schemas import FilingLedger, HandleAliasMap, PinnedFiling

_DEFAULT_SPLIT = Path("data/splits/reserve_v2_30.json")
_DEFAULT_SHA256 = "24eb8de9135ead9a6312c712ae7bec2e24fee6e021f8b4240686ae7cb81dfafa"
_DEFAULT_TAG = "m2-m3-freeze"
_DEFAULT_OUT_DIR = Path("data/runs/m2_m3_reserve")

# Indicative per-1M-token USD pricing for rough cost estimation only.
_EST_PRICING_PER_1M: dict[str, tuple[float, float]] = {
    "gemini": (0.15, 0.60),
    "claude": (0.80, 4.00),
}


def _estimate_cost_usd(provider: str, in_tok: int, out_tok: int) -> float:
    in_rate, out_rate = _EST_PRICING_PER_1M.get(provider, (0.0, 0.0))
    return (in_tok * in_rate + out_tok * out_rate) / 1_000_000.0


def _resolve_git_tag_sha(tag: str) -> str:
    res = subprocess.run(
        ["git", "rev-parse", f"{tag}^{{commit}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Failed to resolve git tag {tag!r}: {res.stderr.strip()}")
    return res.stdout.strip()


def _exact_two_sided_sign_p(wins: int, losses: int) -> float:
    """Exact two-sided binomial sign-test p-value for paired wins vs. losses."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2**n)
    return min(1.0, 2.0 * tail)


def _holm_bonferroni(raw_p_by_key: dict[str, float]) -> dict[str, float]:
    """Holm-Bonferroni step-down adjusted p-values across families."""
    ordered = sorted(raw_p_by_key.items(), key=lambda kv: kv[1])
    m = len(ordered)
    adjusted: dict[str, float] = {}
    running_max = 0.0
    for idx, (key, p_val) in enumerate(ordered):
        adj = min(1.0, p_val * (m - idx))
        running_max = max(running_max, adj)
        adjusted[key] = round(running_max, 6)
    return adjusted


def _build_claim_evidence_context(
    claim_dict: dict[str, Any],
    metrics_by_id: dict[str, Any],
    ledger: FilingLedger,
    alias_map: HandleAliasMap,
) -> dict[str, Any]:
    """Attach compact ground-source snippets for human G2b grading."""
    cells_ctx: list[dict[str, Any]] = []
    for cid in claim_dict.get("cited_cell_ids", []):
        cell = ledger.cells.get(cid)
        if cell is not None:
            cells_ctx.append(
                {
                    "short": alias_map.canonical_to_short.get(cid, cid),
                    "cell_id": cid,
                    "raw_text": cell.raw_text,
                    "decimal_value": str(cell.decimal_value),
                    "scale_exp": cell.scale_exp,
                    "unit": cell.unit,
                    "period": f"{cell.period_type}/{cell.period_end}",
                    "row": " > ".join(cell.row_header_path),
                    "col": " / ".join(cell.col_header_path),
                }
            )
    spans_ctx: list[dict[str, Any]] = []
    for sid in claim_dict.get("cited_span_ids", []):
        span = ledger.spans.get(sid)
        if span is not None:
            spans_ctx.append(
                {
                    "short": alias_map.canonical_to_short.get(sid, sid),
                    "span_id": sid,
                    "section": " > ".join(span.section_path),
                    "text": span.canonical_text[:500],
                }
            )
    metrics_ctx: list[dict[str, Any]] = []
    for mid in claim_dict.get("cited_metric_ids", []):
        m = metrics_by_id.get(mid)
        if m is not None:
            metrics_ctx.append(
                {
                    "metric_id": mid,
                    "label": m.get("label"),
                    "formula_expr": m.get("formula_expr"),
                    "computed_decimal": m.get("computed_decimal"),
                    "claimed_display": m.get("claimed_display"),
                    "result_unit": m.get("result_unit"),
                    "status": m.get("verification_status"),
                }
            )
    return {"cells": cells_ctx, "spans": spans_ctx, "metrics": metrics_ctx}


def _serialize_run(res: ProposerRunResult) -> dict[str, Any]:
    t0_tot = res.turn0_claims_total
    t0_pass = res.turn0_passed_count
    d_trig = res.d_only_triggered_claims
    t1_resc = res.turn1_rescued_claims
    fin_tot = len(res.final_claims)
    fin_adm = res.final_admitted_count

    return {
        "status": "ok",
        "ticker": res.ticker,
        "cik": res.cik,
        "issuer_name": res.issuer_name,
        "provider": res.provider,
        "model": res.model,
        "rendered": {
            "char_count": res.rendered.char_count,
            "approx_tokens": res.rendered.approx_tokens,
            "track_a_tables": res.rendered.track_a_tables,
            "track_b_tables": res.rendered.track_b_tables,
            "cell_count": res.rendered.cell_count,
            "span_count": res.rendered.span_count,
            "not_read_count": res.rendered.not_read_count,
        },
        "telemetry": {
            "turn0_in_tokens": res.turn0_response.input_tokens,
            "turn0_out_tokens": res.turn0_response.output_tokens,
            "turn0_latency_ms": res.turn0_response.latency_ms,
            "turn1_in_tokens": res.turn1_response.input_tokens if res.turn1_response else 0,
            "turn1_out_tokens": res.turn1_response.output_tokens if res.turn1_response else 0,
            "turn1_latency_ms": res.turn1_response.latency_ms if res.turn1_response else 0,
            "total_in_tokens": res.total_input_tokens,
            "total_out_tokens": res.total_output_tokens,
            "total_latency_ms": res.total_latency_ms,
            "est_cost_usd": round(
                _estimate_cost_usd(res.provider, res.total_input_tokens, res.total_output_tokens), 6
            ),
        },
        "metrics_summary": {
            "turn0_claims_total": t0_tot,
            "turn0_passed": t0_pass,
            "turn0_pass_pct": round(100.0 * t0_pass / t0_tot, 2) if t0_tot else 0.0,
            "turn0_violations": res.turn0_violation_counts,
            "d_only_triggered": d_trig,
            "repair_called": res.repair_called,
            "turn1_rescued": t1_resc,
            "turn1_rescue_pct": round(100.0 * t1_resc / d_trig, 2) if d_trig else 0.0,
            "final_claims_total": fin_tot,
            "final_admitted": fin_adm,
            "final_admitted_pct": round(100.0 * fin_adm / fin_tot, 2) if fin_tot else 0.0,
            "final_tiers": res.final_tier_counts,
            "conflict_flagged_count": res.final_tier_counts.get("CONFLICT_FLAGGED", 0),
            "redaction_claim_retention_pct": round(
                100.0 * res.redaction_baseline.claim_retention_rate, 2
            ),
            "redaction_sentence_retention_pct": round(
                100.0 * res.redaction_baseline.sentence_retention_rate, 2
            ),
            "redaction_total_sentences": res.redaction_baseline.total_sentences,
            "redaction_retained_sentences": res.redaction_baseline.retained_sentences,
            "redaction_partially_redacted": res.redaction_baseline.partially_redacted_claims,
            "redaction_fully_redacted": res.redaction_baseline.fully_redacted_claims,
            "parse_warnings": list(res.parse_warnings),
        },
        "final_claims": [c.model_dump(mode="json") for c in res.final_claims],
        "final_metrics": {k: m.model_dump(mode="json") for k, m in res.final_metrics.items()},
        "redaction_records": [
            {
                "claim_id": r.claim_id,
                "retained_sentences": r.retained_sentences,
                "redacted_sentences": r.redacted_sentences,
                "redacted_prose": r.redacted_prose,
            }
            for r in res.redaction_baseline.records
        ],
    }


def _aggregate_provider_stats(runs: list[dict[str, Any]]) -> dict[str, Any]:
    tot_claims = sum(r["metrics_summary"]["turn0_claims_total"] for r in runs)
    t0_passed = sum(r["metrics_summary"]["turn0_passed"] for r in runs)
    d_trig = sum(r["metrics_summary"]["d_only_triggered"] for r in runs)
    t1_resc = sum(r["metrics_summary"]["turn1_rescued"] for r in runs)
    fin_tot = sum(r["metrics_summary"]["final_claims_total"] for r in runs)
    fin_adm = sum(r["metrics_summary"]["final_admitted"] for r in runs)

    in_tok = sum(r["telemetry"]["total_in_tokens"] for r in runs)
    out_tok = sum(r["telemetry"]["total_out_tokens"] for r in runs)
    lat_ms = sum(r["telemetry"]["total_latency_ms"] for r in runs)
    cost = sum(r["telemetry"]["est_cost_usd"] for r in runs)

    red_tot_sent = sum(r["metrics_summary"]["redaction_total_sentences"] for r in runs)
    red_ret_sent = sum(r["metrics_summary"]["redaction_retained_sentences"] for r in runs)
    red_partial = sum(r["metrics_summary"]["redaction_partially_redacted"] for r in runs)
    red_full = sum(r["metrics_summary"]["redaction_fully_redacted"] for r in runs)

    viols: Counter[str] = Counter()
    tiers: Counter[str] = Counter()
    wins = 0
    ties = 0
    losses = 0
    for r in runs:
        ms = r["metrics_summary"]
        viols.update(ms["turn0_violations"])
        tiers.update(ms["final_tiers"])
        delta = ms["final_admitted_pct"] - ms["redaction_claim_retention_pct"]
        if delta > 0.001:
            wins += 1
        elif delta < -0.001:
            losses += 1
        else:
            ties += 1

    t0_pct = round(100.0 * t0_passed / tot_claims, 2) if tot_claims else 0.0
    fin_pct = round(100.0 * fin_adm / fin_tot, 2) if fin_tot else 0.0
    red_clm_pct = t0_pct  # Gate v2.1 full-claim retention equals Turn-0 verified pass rate.
    red_sent_pct = round(100.0 * red_ret_sent / red_tot_sent, 2) if red_tot_sent else 0.0

    return {
        "issuers_completed": len(runs),
        "total_in_tokens": in_tok,
        "total_out_tokens": out_tok,
        "total_latency_ms": lat_ms,
        "est_cost_usd": round(cost, 4),
        "turn0_claims_total": tot_claims,
        "turn0_passed": t0_passed,
        "turn0_pass_pct": t0_pct,
        "turn0_violations": dict(viols.most_common()),
        "d_only_triggered": d_trig,
        "turn1_rescued": t1_resc,
        "turn1_rescue_pct": round(100.0 * t1_resc / d_trig, 2) if d_trig else 0.0,
        "final_admitted": fin_adm,
        "final_admitted_pct": fin_pct,
        "final_tiers": dict(tiers),
        "conflict_flagged_count": tiers.get("CONFLICT_FLAGGED", 0),
        "gate_v21_claim_retention_pct": red_clm_pct,
        "gate_v21_sentence_retention_pct": red_sent_pct,
        "gate_v21_partially_redacted_claims": red_partial,
        "gate_v21_fully_redacted_claims": red_full,
        "d_only_lift_pp": round(fin_pct - red_clm_pct, 2),
        "paired_issuer_wins_ties_losses": {"wins": wins, "ties": ties, "losses": losses},
        "paired_sign_test_p_raw": round(_exact_two_sided_sign_p(wins, losses), 6),
    }


def _stratified_sample(
    candidates: list[dict[str, Any]],
    target_n: int,
    rng: random.Random,
) -> list[dict[str, Any]]:
    """Round-robin stratified sample across issuers so no single issuer dominates."""
    by_issuer: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in candidates:
        by_issuer[item["ticker"]].append(item)
    for items in by_issuer.values():
        rng.shuffle(items)
    tickers = sorted(by_issuer.keys())
    rng.shuffle(tickers)

    picked: list[dict[str, Any]] = []
    while len(picked) < target_n:
        progressed = False
        for t in tickers:
            if by_issuer[t] and len(picked) < target_n:
                picked.append(by_issuer[t].pop())
                progressed = True
        if not progressed:
            break
    return picked


def _generate_blind_g2b_audit(
    runs: list[dict[str, Any]],
    ledgers_by_ticker: dict[str, tuple[FilingLedger, HandleAliasMap]],
    *,
    freeze_tag: str,
    freeze_sha: str,
    out_dir: Path,
) -> dict[str, Any]:
    """Generate commit-seeded (freeze_sha[:16]) blind G2b audit: 30 denied + 50 admitted claims."""
    seed_hex = freeze_sha[:16]
    rng = random.Random(int(seed_hex, 16))

    denied_by_prov: dict[str, list[dict[str, Any]]] = {"gemini": [], "claude": []}
    admitted_by_prov: dict[str, list[dict[str, Any]]] = {"gemini": [], "claude": []}

    for r in sorted(runs, key=lambda x: (x["ticker"], x["provider"])):
        prov = r["provider"]
        ticker = r["ticker"]
        ledger, amap = ledgers_by_ticker[ticker]
        for clm in r["final_claims"]:
            entry = {
                "ticker": ticker,
                "provider": prov,
                "model": r["model"],
                "claim_id": clm["claim_id"],
                "module": clm["module"],
                "trust_tier": clm["trust_tier"],
                "prose_template": clm["prose_template"],
                "cited_cell_ids": clm["cited_cell_ids"],
                "cited_span_ids": clm["cited_span_ids"],
                "cited_metric_ids": clm["cited_metric_ids"],
                "conflicts": clm["conflicts"],
                "repair_traces": clm["repair_traces"],
                "evidence": _build_claim_evidence_context(clm, r["final_metrics"], ledger, amap),
            }
            if clm["trust_tier"] == "UNVERIFIED_WITHHELD":
                denied_by_prov[prov].append(entry)
            else:
                admitted_by_prov[prov].append(entry)

    # Target 15 denied per provider (30 total), backfilling if one provider has <15 denials.
    denied_gem = _stratified_sample(denied_by_prov["gemini"], 15, rng)
    denied_cla = _stratified_sample(denied_by_prov["claude"], 15, rng)
    shortfall_d = 30 - (len(denied_gem) + len(denied_cla))
    if shortfall_d > 0:
        used_keys = {(x["ticker"], x["provider"], x["claim_id"]) for x in denied_gem + denied_cla}
        rem_d = [
            x
            for x in (denied_by_prov["gemini"] + denied_by_prov["claude"])
            if (x["ticker"], x["provider"], x["claim_id"]) not in used_keys
        ]
        denied_extra = _stratified_sample(rem_d, shortfall_d, rng)
    else:
        denied_extra = []
    sampled_denied = denied_gem + denied_cla + denied_extra

    # Target 25 admitted per provider (50 total), backfilling if needed.
    adm_gem = _stratified_sample(admitted_by_prov["gemini"], 25, rng)
    adm_cla = _stratified_sample(admitted_by_prov["claude"], 25, rng)
    shortfall_a = 50 - (len(adm_gem) + len(adm_cla))
    if shortfall_a > 0:
        used_a = {(x["ticker"], x["provider"], x["claim_id"]) for x in adm_gem + adm_cla}
        rem_a = [
            x
            for x in (admitted_by_prov["gemini"] + admitted_by_prov["claude"])
            if (x["ticker"], x["provider"], x["claim_id"]) not in used_a
        ]
        adm_extra = _stratified_sample(rem_a, shortfall_a, rng)
    else:
        adm_extra = []
    sampled_admitted = adm_gem + adm_cla + adm_extra

    audit_rows: list[dict[str, Any]] = []
    for idx, item in enumerate(sampled_denied, start=1):
        audit_rows.append(
            {
                "audit_idx": idx,
                "audit_group": "DENIED",
                **item,
                "human_verdict": "",
                "notes": "",
            }
        )
    for idx, item in enumerate(sampled_admitted, start=len(sampled_denied) + 1):
        audit_rows.append(
            {
                "audit_idx": idx,
                "audit_group": "ADMITTED",
                **item,
                "human_verdict": "",
                "notes": "",
            }
        )

    audit_payload = {
        "freeze_tag": freeze_tag,
        "freeze_sha": freeze_sha,
        "prng_seed_hex": seed_hex,
        "denied_count": len(sampled_denied),
        "admitted_count": len(sampled_admitted),
        "denied_by_provider": dict(Counter(x["provider"] for x in sampled_denied)),
        "admitted_by_provider": dict(Counter(x["provider"] for x in sampled_admitted)),
        "rows": audit_rows,
    }
    (out_dir / "m2_g2b_audit.json").write_text(json.dumps(audit_payload, indent=2), encoding="utf-8")

    # Render human-readable Markdown grading sheet.
    md_lines: list[str] = [
        f"# M2 / M3 Blind Manual G2b Audit Sheet (`{freeze_tag}`)",
        "",
        f"> **Freeze SHA:** `{freeze_sha}` | **PRNG Seed:** `0x{seed_hex}`  ",
        f"> **Denied Sample (`N = {len(sampled_denied)}`):** {audit_payload['denied_by_provider']} *(grade `TP_DENIAL` vs `FP_FALSE_ALARM`; pass bar `≤ 15.0%` FA)*  ",
        f"> **Admitted Sample (`N = {len(sampled_admitted)}`):** {audit_payload['admitted_by_provider']} *(grade `VERIFIED_OK` vs `SMUGGLED_ERROR` / `SEMANTIC_ERROR`; pass bar `0 / 50` smuggled)*",
        "",
        "---",
        "",
        f"## Part A: Denied Claims (`N = {len(sampled_denied)}` — G2b False-Alarm Audit)",
        "",
    ]

    for row in audit_rows:
        if row["audit_idx"] == len(sampled_denied) + 1:
            md_lines.extend(
                [
                    "---",
                    "",
                    f"## Part B: Admitted Claims (`N = {len(sampled_admitted)}` — Zero-Smuggling & Precision Audit)",
                    "",
                ]
            )
        md_lines.append(
            f"### #{row['audit_idx']:02d} [{row['audit_group']}] `{row['ticker']}` | "
            f"`{row['provider']}` (`{row['model']}`) | `{row['module']}` | `{row['claim_id']}` | "
            f"tier=`{row['trust_tier']}`"
        )
        md_lines.append(f"- **Prose:** {row['prose_template']}")
        if row["repair_traces"]:
            tr_strs = [
                f"(t{t['turn_index']}) `{t['violation_code']}` on `{t['offending_fragment']}` -> `{t['post_repair_outcome']}`"
                for t in row["repair_traces"][:5]
            ]
            md_lines.append(f"- **Repair Traces:** {'; '.join(tr_strs)}")
        if row["conflicts"]:
            cf_strs = [f"`{c['conflict_type']}`: {c['summary']}" for c in row["conflicts"]]
            md_lines.append(f"- **Conflicts:** {'; '.join(cf_strs)}")
        ev = row["evidence"]
        if ev["cells"]:
            c_strs = [
                f"`{c['short']}`={c['raw_text']} (10^{c['scale_exp']} {c['unit']}, {c['period']}, {c['row']} | {c['col']})"
                for c in ev["cells"][:6]
            ]
            md_lines.append(f"- **Cited Cells:** {' ; '.join(c_strs)}")
        if ev["metrics"]:
            m_strs = [
                f"`{m['metric_id']}` `{m['formula_expr']}` -> computed=`{m['computed_decimal']}` claimed=`{m['claimed_display']}` ({m['status']})"
                for m in ev["metrics"][:4]
            ]
            md_lines.append(f"- **Cited Metrics:** {' ; '.join(m_strs)}")
        if ev["spans"]:
            s_strs = [f"`{s['short']}` ({s['section']}): \"{s['text'][:240]}...\"" for s in ev["spans"][:3]]
            md_lines.append(f"- **Cited Spans:** {' ; '.join(s_strs)}")
        md_lines.append("- **Human Verdict:** `[ ]` | **Notes:** ")
        md_lines.append("")

    (out_dir / "m2_g2b_audit.md").write_text("\n".join(md_lines), encoding="utf-8")
    return {
        "denied_count": len(sampled_denied),
        "admitted_count": len(sampled_admitted),
        "denied_by_provider": audit_payload["denied_by_provider"],
        "admitted_by_provider": audit_payload["admitted_by_provider"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run prospective M2 & M3 evaluation on reserve_v2_30.")
    parser.add_argument("--split", type=Path, default=_DEFAULT_SPLIT)
    parser.add_argument("--expected-sha256", default=_DEFAULT_SHA256)
    parser.add_argument("--tag", default=_DEFAULT_TAG)
    parser.add_argument("--out-dir", type=Path, default=_DEFAULT_OUT_DIR)
    parser.add_argument("--workers", type=int, default=4, help="Concurrent provider workers (default: 4).")
    parser.add_argument("--no-resume", action="store_true", help="Re-run even if per-run JSON already exists.")
    args = parser.parse_args(argv)

    t_wall_start = time.perf_counter()

    # 1. Verify freeze tag and sealed split SHA-256.
    freeze_sha = _resolve_git_tag_sha(args.tag)
    split_sha = hashlib.sha256(args.split.read_bytes()).hexdigest()
    if split_sha != args.expected_sha256:
        raise RuntimeError(f"Split SHA-256 mismatch: {split_sha} != {args.expected_sha256}")

    issuers = json.loads(args.split.read_text(encoding="utf-8"))["issuers"]
    cfg = load_provider_config()

    print(f"Freeze tag {args.tag} SHA : {freeze_sha}", flush=True)
    print(f"Split SHA-256 verified    : {split_sha} ({len(issuers)} issuers)", flush=True)
    print(f"Models                    : gemini={cfg.gemini_model}, claude={cfg.claude_model}", flush=True)

    runs_dir = args.out_dir / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    # 2. Pre-build all 30 deterministic FilingLedgers from local cache (zero EDGAR network calls).
    ledgers_by_ticker: dict[str, tuple[FilingLedger, HandleAliasMap]] = {}
    for row in issuers:
        ticker = row["ticker"]
        cik = row["cik"]
        manifests = sorted(Path("data/cache", cik).glob("*/manifest.json"))
        if not manifests:
            raise FileNotFoundError(f"Missing cached 10-K manifest for {ticker} ({cik}).")
        pinned = PinnedFiling.model_validate_json(manifests[0].read_text(encoding="utf-8"))
        ledger, amap, *_ = build_filing_ledger(filing=pinned, issuer_name=row["issuer_name"])
        ledgers_by_ticker[ticker] = (ledger, amap)
    print(f"Loaded {len(ledgers_by_ticker)} deterministic FilingLedgers from cache.\n", flush=True)

    # 3. Execute all 60 (issuer, provider) jobs with per-run resumability.
    jobs: list[tuple[str, str]] = [
        (row["ticker"], prov_name)
        for row in issuers
        for prov_name in ("gemini", "claude")
    ]

    completed_runs: list[dict[str, Any]] = []
    failures: list[str] = []

    def _run_one(ticker: str, prov_name: str) -> tuple[str, dict[str, Any] | None, str | None]:
        out_path = runs_dir / f"{ticker.lower()}_{prov_name}.json"
        if not args.no_resume and out_path.exists():
            try:
                cached = json.loads(out_path.read_text(encoding="utf-8"))
                if cached.get("status") == "ok":
                    return f"{ticker}/{prov_name} [CACHED]", cached, None
            except json.JSONDecodeError:
                pass

        ledger, amap = ledgers_by_ticker[ticker]
        prov: LLMProvider = (
            GeminiProvider(model=cfg.gemini_model, timeout_s=180.0, max_retries=3)
            if prov_name == "gemini"
            else ClaudeProvider(model=cfg.claude_model, timeout_s=120.0, max_retries=3)
        )
        try:
            res = run_proposer_pipeline(
                ticker=ticker,
                ledger=ledger,
                provider=prov,
                base_alias_map=amap,
            )
            payload = _serialize_run(res)
            out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            ms = payload["metrics_summary"]
            tel = payload["telemetry"]
            msg = (
                f"{ticker}/{prov_name}: T0={ms['turn0_passed']}/{ms['turn0_claims_total']} "
                f"({ms['turn0_pass_pct']}%) | D_only={ms['d_only_triggered']}->{ms['turn1_rescued']} | "
                f"Final={ms['final_admitted']}/{ms['final_claims_total']} ({ms['final_admitted_pct']}%) | "
                f"CF={ms['conflict_flagged_count']} | lat={tel['total_latency_ms']}ms | ${tel['est_cost_usd']:.4f}"
            )
            return msg, payload, None
        except LLMProviderError as exc:
            return f"{ticker}/{prov_name}: ERROR {exc}", None, f"{ticker}/{prov_name}: {exc}"

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        future_map = {pool.submit(_run_one, t, p): (t, p) for t, p in jobs}
        for done_n, fut in enumerate(as_completed(future_map), start=1):
            msg, payload, err = fut.result()
            print(f"[{done_n:02d}/{len(jobs)}] {msg}", flush=True)
            if payload is not None:
                completed_runs.append(payload)
            if err is not None:
                failures.append(err)

    completed_runs.sort(key=lambda r: (r["ticker"], r["provider"]))

    # 4. Compute aggregate per-provider, pooled, and Holm-Bonferroni paired A/B stats.
    by_provider: dict[str, dict[str, Any]] = {}
    raw_p_map: dict[str, float] = {}
    for prov_name in ("gemini", "claude"):
        p_runs = [r for r in completed_runs if r["provider"] == prov_name]
        stats = _aggregate_provider_stats(p_runs)
        by_provider[prov_name] = stats
        raw_p_map[prov_name] = stats["paired_sign_test_p_raw"]

    holm_p = _holm_bonferroni(raw_p_map)
    for prov_name, adj_p in holm_p.items():
        by_provider[prov_name]["paired_sign_test_p_holm"] = adj_p

    pooled_stats = _aggregate_provider_stats(completed_runs)

    # 5. Generate commit-seeded blind G2b audit sheet (30 denied + 50 admitted).
    audit_meta = _generate_blind_g2b_audit(
        completed_runs,
        ledgers_by_ticker,
        freeze_tag=args.tag,
        freeze_sha=freeze_sha,
        out_dir=args.out_dir,
    )

    wall_s = round(time.perf_counter() - t_wall_start, 2)
    summary = {
        "run_at_utc": datetime.now(UTC).isoformat(),
        "freeze_tag": args.tag,
        "freeze_sha": freeze_sha,
        "prng_seed_hex": freeze_sha[:16],
        "reserve_split": args.split.name,
        "reserve_split_sha256": split_sha,
        "models": {"gemini": cfg.gemini_model, "claude": cfg.claude_model},
        "wall_clock_seconds": wall_s,
        "runs_succeeded": len(completed_runs),
        "runs_failed": len(failures),
        "failures": failures,
        "by_provider": by_provider,
        "pooled": pooled_stats,
        "audit_sheet": audit_meta,
    }
    (args.out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\nCompleted in {wall_s}s ({len(completed_runs)}/60 succeeded, {len(failures)} failed).")
    print(f"Summary written to    : {args.out_dir / 'summary.json'}")
    print(f"Blind G2b audit sheet : {args.out_dir / 'm2_g2b_audit.md'}")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
