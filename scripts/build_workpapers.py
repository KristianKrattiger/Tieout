"""Build static click-to-verify HTML tearsheets + audited live-formula Excel workbooks.

Usage:
    python scripts/build_workpapers.py \
        --run-dir data/runs/m2_dev_smoke_v4 \
        --provider gemini \
        --tickers UNIT RRC VSAT \
        --repair-mode WITHHOLD_ONLY \
        --out-dir dist/workpapers
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from tieout.export import (
    build_workpaper_bundle,
    export_workpaper_xlsx,
    render_index_html,
    render_workpaper_html,
)
from tieout.ledger.builder import build_filing_ledger
from tieout.schemas import DerivedMetricAST, PinnedFiling, WorkpaperClaim


def _load_issuer_lookup() -> dict[str, dict[str, Any]]:
    lookup: dict[str, dict[str, Any]] = {}
    for split_path in sorted(Path("data/splits").glob("*.json")):
        payload = json.loads(split_path.read_text(encoding="utf-8"))
        for row in payload.get("issuers", []):
            lookup[row["ticker"].upper()] = row
    return lookup


def build_from_run_dir(
    *,
    run_dir: Path,
    tickers: list[str],
    provider: str,
    repair_mode: str,
    out_dir: Path,
) -> list[dict[str, Any]]:
    issuers = _load_issuer_lookup()
    out_dir.mkdir(parents=True, exist_ok=True)
    built_entries: list[dict[str, Any]] = []

    for ticker_raw in tickers:
        ticker = ticker_raw.upper()
        run_file = run_dir / f"{ticker.lower()}_{provider.lower()}.json"
        if not run_file.exists():
            run_file = run_dir / "runs" / f"{ticker.lower()}_{provider.lower()}.json"
        if not run_file.exists():
            raise FileNotFoundError(f"Run artifact not found for {ticker}/{provider} in {run_dir}")

        run_data = json.loads(run_file.read_text(encoding="utf-8"))
        cik = run_data["cik"]
        issuer_name = run_data.get("issuer_name") or issuers.get(ticker, {}).get("issuer_name", ticker)

        manifests = sorted(Path("data/cache", cik).glob("*/manifest.json"))
        if not manifests:
            raise FileNotFoundError(f"Cached 10-K manifest missing for {ticker} ({cik})")
        pinned = PinnedFiling.model_validate_json(manifests[0].read_text(encoding="utf-8"))
        ledger, _ = build_filing_ledger(filing=pinned, issuer_name=issuer_name)

        claims = [WorkpaperClaim.model_validate(c) for c in run_data["final_claims"]]
        metrics = {
            mid: DerivedMetricAST.model_validate(m)
            for mid, m in run_data.get("final_metrics", {}).items()
        }

        xlsx_name = f"{ticker.lower()}_tieout_workpaper.xlsx"
        html_name = f"{ticker.lower()}.html"
        json_name = f"{ticker.lower()}_bundle.json"

        bundle = build_workpaper_bundle(
            ticker=ticker,
            ledger=ledger,
            claims=claims,
            metrics=metrics,
            provider=run_data["provider"],
            model=run_data["model"],
            repair_mode="WITHHOLD_ONLY" if repair_mode == "WITHHOLD_ONLY" else "D_ONLY_1TURN",
            xlsx_filename=xlsx_name,
        )

        (out_dir / json_name).write_text(
            json.dumps(bundle.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8"
        )
        export_workpaper_xlsx(bundle, out_dir / xlsx_name)
        (out_dir / html_name).write_text(
            render_workpaper_html(bundle, index_href="index.html"), encoding="utf-8"
        )

        s = bundle.to_dict()["summary"]
        print(
            f"[OK] {ticker} ({run_data['model']}, {repair_mode}): "
            f"admitted={s['admitted_claims']}/{s['total_claims']} ({s['admitted_pct']}%), "
            f"cells={s['cited_cells_count']}, metrics={s['cited_metrics_count']}, "
            f"not_read={s['not_read_total']} -> {out_dir / html_name}"
        )
        built_entries.append(
            {
                "ticker": ticker,
                "bundle": bundle,
                "html_filename": html_name,
                "xlsx_filename": xlsx_name,
                "json_filename": json_name,
            }
        )

    index_path = out_dir / "index.html"
    index_path.write_text(render_index_html(built_entries), encoding="utf-8")
    print(f"[OK] Portfolio index -> {index_path}")
    return built_entries


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compile Tieout click-to-verify static HTML workpapers & audited Excel workbooks."
    )
    parser.add_argument("--run-dir", type=Path, default=Path("data/runs/m2_dev_smoke_v4"))
    parser.add_argument("--tickers", nargs="+", default=["UNIT", "RRC", "VSAT"])
    parser.add_argument("--provider", choices=["gemini", "claude"], default="gemini")
    parser.add_argument(
        "--repair-mode",
        choices=["WITHHOLD_ONLY", "D_ONLY_1TURN"],
        default="WITHHOLD_ONLY",
    )
    parser.add_argument("--out-dir", type=Path, default=Path("dist/workpapers"))
    args = parser.parse_args(argv)

    build_from_run_dir(
        run_dir=args.run_dir,
        tickers=args.tickers,
        provider=args.provider,
        repair_mode=args.repair_mode,
        out_dir=args.out_dir,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
