"""3-issuer live dev smoke test comparing Gemini vs. Claude on data/splits/dev_20.json.

Hard Guardrail: Strictly restricted to cached issuers in ``data/splits/dev_20.json``.
Verifies ``data/splits/reserve_v2_30.json`` SHA-256 remains untouched before running.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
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
from tieout.schemas import PinnedFiling

_DEV_SPLIT = Path("data/splits/dev_20.json")
_RESERVE_V2_SPLIT = Path("data/splits/reserve_v2_30.json")
_RESERVE_V2_SHA = "24eb8de9135ead9a6312c712ae7bec2e24fee6e021f8b4240686ae7cb81dfafa"

# Indicative per-1M-token USD pricing for rough cost estimation only (never used for verification).
_EST_PRICING_PER_1M: dict[str, tuple[float, float]] = {
    "gemini": (0.15, 0.60),
    "claude": (0.80, 4.00),
}


def _estimate_cost_usd(provider: str, in_tok: int, out_tok: int) -> float:
    in_rate, out_rate = _EST_PRICING_PER_1M.get(provider, (0.0, 0.0))
    return (in_tok * in_rate + out_tok * out_rate) / 1_000_000.0


def _serialize_run(res: ProposerRunResult) -> dict[str, Any]:
    return {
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
                _estimate_cost_usd(res.provider, res.total_input_tokens, res.total_output_tokens), 5
            ),
        },
        "metrics_summary": {
            "turn0_claims_total": res.turn0_claims_total,
            "turn0_passed": res.turn0_passed_count,
            "turn0_pass_pct": round(
                100.0 * res.turn0_passed_count / res.turn0_claims_total, 2
            )
            if res.turn0_claims_total
            else 0.0,
            "turn0_violations": res.turn0_violation_counts,
            "d_only_triggered": res.d_only_triggered_claims,
            "repair_called": res.repair_called,
            "turn1_rescued": res.turn1_rescued_claims,
            "turn1_rescue_pct": round(
                100.0 * res.turn1_rescued_claims / res.d_only_triggered_claims, 2
            )
            if res.d_only_triggered_claims
            else 0.0,
            "final_admitted": res.final_admitted_count,
            "final_admitted_pct": round(
                100.0 * res.final_admitted_count / len(res.final_claims), 2
            )
            if res.final_claims
            else 0.0,
            "final_tiers": res.final_tier_counts,
            "redaction_claim_retention_pct": round(
                100.0 * res.redaction_baseline.claim_retention_rate, 2
            ),
            "redaction_sentence_retention_pct": round(
                100.0 * res.redaction_baseline.sentence_retention_rate, 2
            ),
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run 3-issuer live dev smoke test (Gemini + Claude).")
    parser.add_argument("--tickers", nargs="+", default=["UNIT", "RRC", "VSAT"])
    parser.add_argument("--providers", nargs="+", choices=["gemini", "claude"], default=["gemini", "claude"])
    parser.add_argument("--out-dir", type=Path, default=Path("data/runs/m2_dev_smoke"))
    parser.add_argument(
        "--enable-repair",
        action="store_true",
        help="Enable bounded 1-turn D_only repair (default: withhold-only per v1.1 policy).",
    )
    args = parser.parse_args(argv)

    # Hard Guardrail: verify sealed reserve_v2_30.json SHA-256 is untouched.
    res_sha = hashlib.sha256(_RESERVE_V2_SPLIT.read_bytes()).hexdigest()
    if res_sha != _RESERVE_V2_SHA:
        raise RuntimeError(f"Reserve v2 seal mismatch: {res_sha} != {_RESERVE_V2_SHA}")

    dev_issuers = {
        row["ticker"]: row
        for row in json.loads(_DEV_SPLIT.read_text(encoding="utf-8"))["issuers"]
    }
    selected = []
    for t in args.tickers:
        if t not in dev_issuers:
            raise ValueError(f"Ticker {t!r} is NOT in dev_20.json (reserve runs forbidden here).")
        selected.append(dev_issuers[t])

    cfg = load_provider_config()
    providers: list[LLMProvider] = []
    if "gemini" in args.providers:
        providers.append(GeminiProvider(model=cfg.gemini_model, timeout_s=180.0))
    if "claude" in args.providers:
        providers.append(ClaudeProvider(model=cfg.claude_model, timeout_s=120.0))

    args.out_dir.mkdir(parents=True, exist_ok=True)
    summary_rows: list[dict[str, Any]] = []
    failures: list[str] = []

    for issuer in selected:
        ticker = issuer["ticker"]
        cik = issuer["cik"]
        manifests = sorted(Path("data/cache", cik).glob("*/manifest.json"))
        if not manifests:
            raise FileNotFoundError(f"Cached 10-K manifest missing for dev issuer {ticker} ({cik}).")
        pinned = PinnedFiling.model_validate_json(manifests[0].read_text(encoding="utf-8"))
        ledger, alias_map, *_ = build_filing_ledger(filing=pinned, issuer_name=issuer["issuer_name"])

        for prov in providers:
            label = f"{ticker}/{prov.provider}({prov.model})"
            print(f"Running {label}...", flush=True)
            try:
                res = run_proposer_pipeline(
                    ticker=ticker,
                    ledger=ledger,
                    provider=prov,
                    base_alias_map=alias_map,
                    repair_enabled=args.enable_repair,
                )
            except LLMProviderError as exc:
                msg = f"{label}: ERROR {exc}"
                print(f"  {msg}", flush=True)
                failures.append(msg)
                continue

            serialized = _serialize_run(res)
            out_file = args.out_dir / f"{ticker.lower()}_{prov.provider}.json"
            out_file.write_text(json.dumps(serialized, indent=2), encoding="utf-8")
            summary_rows.append(serialized)
            ms = serialized["metrics_summary"]
            tel = serialized["telemetry"]
            print(
                f"  DONE {label}: in={tel['total_in_tokens']} out={tel['total_out_tokens']} "
                f"lat={tel['total_latency_ms']}ms | T0={ms['turn0_passed']}/{ms['turn0_claims_total']} "
                f"({ms['turn0_pass_pct']}%) | D_only={ms['d_only_triggered']} rescued={ms['turn1_rescued']} | "
                f"Final={ms['final_admitted']}/{ms['turn0_claims_total']} ({ms['final_admitted_pct']}%) | "
                f"GateV21_clm={ms['redaction_claim_retention_pct']}% sent={ms['redaction_sentence_retention_pct']}%",
                flush=True,
            )

    summary_path = args.out_dir / "summary.json"
    summary_path.write_text(
        json.dumps({"runs": summary_rows, "failures": failures}, indent=2),
        encoding="utf-8",
    )
    print(f"\nSaved smoke artifacts to {args.out_dir} ({len(summary_rows)} succeeded, {len(failures)} failed).")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
