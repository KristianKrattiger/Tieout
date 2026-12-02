"""Prospective M1 confirmatory evaluation on sealed data/splits/reserve_30.json.

Enforces docs/M1_PREREG.md strictly:
1. Verifies data/splits/reserve_30.json SHA-256 matches the preregistered digest.
2. Verifies the annotated git tag ``m1-freeze`` exists and ``src/tieout/`` has
   zero diff against ``m1-freeze`` (no post-unsealing parser edits permitted).
3. Pins the latest primary Form 10-K for all 30 reserve issuers via
   ``EdgarPinner(allow_reserve=True)`` and runs ``build_filing_ledger()`` untouched.
4. Executes exhaustive automated M1-B (100% byte-offset round-trip) and M1-C
   (0 silent table/image drops) checks plus the 5-class full-corpus anomaly scan.
5. Generates the commit-seeded N=300 stratified M1-A human gold audit artifacts
   at ``data/runs/m1_reserve/m1_a_audit_300.md`` and ``.json``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import subprocess
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from tieout.edgar.pin import EdgarPinner
from tieout.ledger.builder import build_filing_ledger
from tieout.ledger.sections import (
    find_images,
    find_leaf_tables,
    locate_target_credit_sections,
    strip_html_text,
)
from tieout.schemas import FilingLedger, HandleAliasMap, PinnedFiling, TypedCell

DEFAULT_RESERVE_SPLIT = "data/splits/reserve_v2_30.json"
DEFAULT_OUT_DIR = "data/runs/m1_v2_reserve"
DEFAULT_FREEZE_TAG = "m1-freeze-v2"
DEFAULT_EXPECTED_SHA256 = "24eb8de9135ead9a6312c712ae7bec2e24fee6e021f8b4240686ae7cb81dfafa"
_TR_RE = re.compile(rb"<tr\b[^>]*>[\s\S]*?</tr>", re.IGNORECASE)


@dataclass(frozen=True)
class ReserveIssuerReport:
    ticker: str
    cik: str
    issuer_name: str
    sector: str
    accession: str
    filing_date: str
    period_end: str | None
    track_a_cells: int
    track_b_cells: int
    narrative_spans: int
    not_read_total: int
    not_read_by_reason: dict[str, int]
    m1b_checked: int
    m1b_passed: int
    m1b_failures: list[str]
    m1c_target_tables: int
    m1c_target_images: int
    m1c_silent_drops: int
    m1c_drop_details: list[str]
    alias_bijective: bool
    sampled_audit_cells: int
    elapsed_s: float


def _git(repo_root: Path, *args: str) -> str:
    res = subprocess.run(
        ["git", *args],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {res.stderr.strip()}")
    return res.stdout.strip()


def verify_freeze_boundary(
    repo_root: Path,
    *,
    split_path: Path,
    freeze_tag: str,
    expected_sha256: str,
) -> str:
    """Verify reserve split SHA-256 and confirm src/tieout matches the freeze tag."""
    actual_sha = hashlib.sha256(split_path.read_bytes()).hexdigest()
    if actual_sha != expected_sha256:
        raise RuntimeError(
            f"{split_path.name} SHA-256 mismatch: got {actual_sha}, expected {expected_sha256}"
        )

    freeze_sha = _git(repo_root, "rev-parse", f"{freeze_tag}^{{commit}}")
    diff_src = _git(repo_root, "diff", freeze_tag, "--", "src/tieout")
    if diff_src:
        raise RuntimeError(
            f"FREEZE VIOLATION: src/tieout/ differs from tagged commit {freeze_tag}. "
            "No parser edits are permitted for prospective M1 confirmatory scoring."
        )
    return freeze_sha


def _check_m1b(
    raw_bytes: bytes,
    ledger: FilingLedger,
    alias_map: HandleAliasMap,
) -> tuple[int, int, list[str], bool]:
    checked = 0
    passed = 0
    failures: list[str] = []
    n_bytes = len(raw_bytes)

    for cell in ledger.cells.values():
        checked += 1
        a = cell.source_anchor
        if not (0 <= a.raw_byte_start < a.raw_byte_end <= n_bytes):
            failures.append(f"CELL OOB {cell.cell_id}: [{a.raw_byte_start}:{a.raw_byte_end}] vs {n_bytes}")
            continue
        decoded = raw_bytes[a.raw_byte_start : a.raw_byte_end].decode("utf-8", errors="replace")
        if cell.raw_text not in decoded:
            failures.append(
                f"CELL VERBATIM MISS {cell.cell_id}: raw_text={cell.raw_text!r} not in {decoded[:80]!r}"
            )
            continue
        passed += 1

    for span in ledger.spans.values():
        checked += 1
        a = span.raw_anchor
        if not (0 <= a.raw_byte_start < a.raw_byte_end <= n_bytes):
            failures.append(f"SPAN OOB {span.span_id}: [{a.raw_byte_start}:{a.raw_byte_end}] vs {n_bytes}")
            continue
        prev_c = -1
        prev_b = a.raw_byte_start - 1
        span_ok = True
        for c_idx, b_off in span.char_to_raw_byte_map:
            if not (0 <= c_idx <= len(span.canonical_text)) or c_idx <= prev_c:
                failures.append(f"SPAN BAD CHAR MAP {span.span_id}: c_idx={c_idx}, prev={prev_c}")
                span_ok = False
                break
            if not (a.raw_byte_start <= b_off <= a.raw_byte_end) or b_off < prev_b:
                failures.append(f"SPAN BAD BYTE MAP {span.span_id}: b_off={b_off}, prev={prev_b}")
                span_ok = False
                break
            prev_c = c_idx
            prev_b = b_off
        if span_ok:
            raw_slice = raw_bytes[a.raw_byte_start : a.raw_byte_end].decode("utf-8", errors="replace")
            if not raw_slice.strip():
                failures.append(f"SPAN EMPTY RAW SLICE {span.span_id}")
                continue
            passed += 1

    alias_ok = (
        len(alias_map.short_to_canonical) == len(ledger.cells) + len(ledger.spans)
        and all(
            alias_map.to_short(alias_map.to_canonical(s)) == s
            for s in alias_map.short_to_canonical
        )
    )
    return checked, passed, failures, alias_ok


def _check_m1c(raw_bytes: bytes, ledger: FilingLedger) -> tuple[int, int, list[str]]:
    sections = locate_target_credit_sections(raw_bytes)
    all_tables = find_leaf_tables(raw_bytes)
    all_images = find_images(raw_bytes)

    def _in_target(pos: int) -> bool:
        return any(sec.byte_start <= pos < sec.byte_end for sec in sections)

    cell_anchors = [
        (c.source_anchor.raw_byte_start, c.source_anchor.raw_byte_end)
        for c in ledger.cells.values()
    ]
    nr_anchors = [
        (nr.raw_anchor.raw_byte_start, nr.raw_anchor.raw_byte_end)
        for nr in ledger.not_read
        if nr.raw_anchor is not None
    ]

    target_tables = [t for t in all_tables if _in_target(t.byte_start)]
    target_images = [i for i in all_images if _in_target(i.byte_start)]

    drops: list[str] = []
    for tbl in target_tables:
        has_cell = any(tbl.byte_start <= cs and ce <= tbl.byte_end for cs, ce in cell_anchors)
        has_nr = any(ns == tbl.byte_start and ne == tbl.byte_end for ns, ne in nr_anchors)
        if not (has_cell or has_nr):
            drops.append(f"SILENT_DROP_TABLE T{tbl.table_index:03d} [{tbl.byte_start}:{tbl.byte_end}]")

    for img in target_images:
        has_nr = any(ns == img.byte_start and ne == img.byte_end for ns, ne in nr_anchors)
        if not has_nr:
            drops.append(f"SILENT_DROP_IMG img[{img.image_index}] [{img.byte_start}:{img.byte_end}]")

    return len(target_tables), len(target_images), drops


def _context_snippet(
    raw_bytes: bytes,
    cell: TypedCell,
    tbl_ranges: list[tuple[int, int]],
) -> tuple[str, str]:
    a = cell.source_anchor
    tbl: tuple[int, int] | None = None
    for ts, te in tbl_ranges:
        if ts <= a.raw_byte_start and a.raw_byte_end <= te:
            tbl = (ts, te)
            break
    banner, row_txt = "", ""
    if tbl is not None:
        ts, te = tbl
        pre = strip_html_text(raw_bytes[max(0, ts - 350) : ts])[-130:]
        top = strip_html_text(raw_bytes[ts : min(te, ts + 700)])[:130]
        banner = f"PRE: {pre} | TOP: {top}"
        for tr_m in _TR_RE.finditer(raw_bytes, ts, te):
            if tr_m.start() <= a.raw_byte_start and a.raw_byte_end <= tr_m.end():
                row_txt = strip_html_text(tr_m.group(0))[:160]
                break
    else:
        row_txt = strip_html_text(
            raw_bytes[max(0, a.raw_byte_start - 120) : min(len(raw_bytes), a.raw_byte_end + 120)]
        )[:160]
    return banner, row_txt


def _sample_issuer_cells(
    ledger: FilingLedger,
    rng: random.Random,
) -> list[tuple[str, TypedCell, bool]]:
    """Sample 10 stratified cells per issuer per docs/M1_PREREG.md (2 BS, 2 CF, 3 Fac, 3 Mat)."""
    tbl_has_mat = {
        c.table_id
        for c in ledger.cells.values()
        if c.extraction_source == "HTML_TABLE_PARSER" and c.period_type == "MATURITY_BUCKET"
    }

    bs_pool: list[TypedCell] = []
    cf_pool: list[TypedCell] = []
    fac_pool: list[TypedCell] = []
    mat_pool: list[TypedCell] = []
    other_b_pool: list[TypedCell] = []
    other_a_pool: list[TypedCell] = []

    for c in sorted(ledger.cells.values(), key=lambda x: x.cell_id):
        row_s = " ".join(c.row_header_path).lower()
        col_s = " ".join(c.col_header_path).lower()
        if c.extraction_source == "IXBRL":
            if c.table_id == "IX_BS" and any(
                k in row_s
                for k in ("cash", "debt", "notes", "borrowings", "lease", "total assets", "total liabilities")
            ):
                bs_pool.append(c)
            elif c.table_id == "IX_CF" and any(
                k in row_s
                for k in ("operating", "capital", "depreciation", "interest", "debt", "borrowing", "repayment", "net income")
            ):
                cf_pool.append(c)
            else:
                other_a_pool.append(c)
        else:
            is_debt_sec = "debt" in c.row_header_path[0].lower() or "liquidity" in c.row_header_path[0].lower()
            if c.table_id in tbl_has_mat and is_debt_sec:
                mat_pool.append(c)
            elif is_debt_sec and c.table_id not in tbl_has_mat and any(
                k in row_s or k in col_s
                for k in ("note", "loan", "credit", "facility", "revolving", "debt", "principal", "borrowing", "senior", "unamortized")
            ):
                fac_pool.append(c)
            else:
                other_b_pool.append(c)

    chosen: list[tuple[str, TypedCell, bool]] = []
    chosen_ids: set[str] = set()

    def _draw(bucket: str, pool: list[TypedCell], k: int) -> int:
        avail = [c for c in pool if c.cell_id not in chosen_ids]
        take = min(k, len(avail))
        for c in rng.sample(avail, take):
            chosen.append((bucket, c, False))
            chosen_ids.add(c.cell_id)
        return k - take

    shortfall = 0
    shortfall += _draw("A-BS", bs_pool, 2)
    shortfall += _draw("A-CF", cf_pool, 2)
    shortfall += _draw("B-FAC", fac_pool, 3)
    shortfall += _draw("B-MAT", mat_pool, 3)

    if shortfall > 0:
        fallback_order = [
            ("B-FAC", fac_pool),
            ("B-MAT", mat_pool),
            ("B-OTHER", other_b_pool),
            ("A-BS", bs_pool),
            ("A-CF", cf_pool),
            ("A-OTHER", other_a_pool),
        ]
        for bname, pool in fallback_order:
            if shortfall <= 0:
                break
            avail = [c for c in pool if c.cell_id not in chosen_ids]
            take = min(shortfall, len(avail))
            for c in rng.sample(avail, take):
                chosen.append((bname, c, True))
                chosen_ids.add(c.cell_id)
            shortfall -= take

    return chosen


def _auto_flags(c: TypedCell) -> str:
    fl: list[str] = []
    if c.unit == "USD" and c.scale_exp == 0 and abs(c.decimal_value) >= Decimal(100):
        fl.append("SCALE_0_LARGE_USD")
    if c.period_type == "UNKNOWN":
        fl.append("UNKNOWN_PERIOD")
    if not c.row_header_path or not c.col_header_path or any(
        re.fullmatch(r"col_\d+", x) for x in c.col_header_path
    ):
        fl.append("WEAK_HEADER")
    if c.unit == "OTHER":
        fl.append("UNIT_OTHER")
    return ",".join(fl) if fl else "OK"


def _write_audit_markdown(
    out_path: Path,
    *,
    split_name: str,
    freeze_tag: str,
    freeze_sha: str,
    expected_sha256: str,
    seed_int: int,
    audit_rows: list[dict[str, object]],
) -> None:
    lines: list[str] = [
        f"# M1-A Prospective Gold Audit Sheet (`{split_name}`, N = {len(audit_rows)})",
        "",
        f"- **Frozen Commit (`{freeze_tag}`):** `{freeze_sha}`",
        f"- **Deterministic PRNG Seed:** `0x{freeze_sha[:16]}` (`{seed_int}`)",
        f"- **Reserve Split SHA-256:** `{expected_sha256}`",
        f"- **Total Sampled Cells:** `{len(audit_rows)}` (10 per issuer: 2 A-BS, 2 A-CF, 3 B-FAC, 3 B-MAT)",
        "- **Pass Bar (`docs/M1_V2_PREREG.md` §3):** Exact match on `(decimal_value, scale_exp, unit, period, row/col headers)` `>= 95.0%` (`>= 285 / 300`), `0` silent column-shift corruptions.",
        "",
        "---",
        "",
    ]

    current_ticker = ""
    for row in audit_rows:
        ticker = str(row["ticker"])
        if ticker != current_ticker:
            current_ticker = ticker
            lines.append(f"## {ticker} — {row['issuer_name']} (`{row['accession']}`)")
            lines.append("")
            lines.append(
                "| # | Bucket | Trk | Table | `raw_text` | `decimal_value` | `e` | `unit` | "
                "`period` | `row_header_path` | `col_header_path` | `fn` | Flag | Verdict |"
            )
            lines.append("| :-: | :--- | :-: | :--- | :--- | ---: | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :-: |")

        rh = " > ".join(str(x).replace("|", "/") for x in row["row_header_path"])  # type: ignore[union-attr]
        ch = " > ".join(str(x).replace("|", "/") for x in row["col_header_path"])  # type: ignore[union-attr]
        fn = ", ".join(row["footnote_refs"]) if row["footnote_refs"] else "-"  # type: ignore[arg-type]
        raw_t = str(row["raw_text"]).replace("|", "/")
        lines.append(
            f"| {row['audit_idx']:03d} | {row['bucket']}{'*' if row['backfilled'] else ''} | "
            f"{row['track']} | `{row['table_id']}` | `{raw_t}` | `{row['decimal_value']}` | "
            f"`{row['scale_exp']}` | `{row['unit']}` | `{row['period_type']}/{row['period_end']}` | "
            f"{rh} | {ch} | {fn} | `{row['auto_flag']}` | [ ] |"
        )

    lines.extend(["", "---", "", "## Raw HTML Context Snippets (Banner + Enclosing Row)", ""])
    for row in audit_rows:
        lines.append(
            f"- **#{row['audit_idx']:03d} ({row['ticker']} `{row['table_id']}` `{row['cell_id']}`):** "
            f"{row['banner_context']}  "
        )
        lines.append(f"  Row: `{row['row_context']}`")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run prospective M1 confirmatory evaluation on sealed reserve split")
    parser.add_argument("--split", default=DEFAULT_RESERVE_SPLIT, help="Path to sealed reserve split JSON")
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR, help="Output directory for frozen run artifacts")
    parser.add_argument("--tag", default=DEFAULT_FREEZE_TAG, help="Annotated git freeze tag")
    parser.add_argument("--expected-sha256", default=DEFAULT_EXPECTED_SHA256, help="Expected reserve split SHA-256")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[1]
    split_path = repo_root / args.split
    freeze_sha = verify_freeze_boundary(
        repo_root,
        split_path=split_path,
        freeze_tag=args.tag,
        expected_sha256=args.expected_sha256,
    )
    seed_int = int(freeze_sha[:16], 16)
    rng = random.Random(seed_int)

    reserve_data = json.loads(split_path.read_text(encoding="utf-8"))
    issuers = reserve_data["issuers"]

    out_dir = repo_root / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    reports: list[ReserveIssuerReport] = []
    audit_rows: list[dict[str, object]] = []
    anomalies: dict[str, list[dict[str, object]]] = {
        "scale0_large_usd_debt": [],
        "unknown_period_debt_mat": [],
        "placeholder_col_header": [],
        "unit_other_monetary": [],
        "unlabeled_row": [],
    }
    audit_idx = 0

    with EdgarPinner(cache_dir=repo_root / "data/cache", allow_reserve=True) as pinner:
        for item in issuers:
            t0 = time.perf_counter()
            filing: PinnedFiling = pinner.pin_latest_10k(item["cik"], include_xbrl_companions=True)
            raw_bytes = Path(filing.local_path).read_bytes()
            ledger, alias_map = build_filing_ledger(
                issuer_name=item["issuer_name"],
                filing=filing,
            )

            track_a = sum(1 for c in ledger.cells.values() if c.extraction_source == "IXBRL")
            track_b = sum(
                1 for c in ledger.cells.values() if c.extraction_source == "HTML_TABLE_PARSER"
            )
            nr_reasons: dict[str, int] = {}
            for nr in ledger.not_read:
                nr_reasons[nr.reason] = nr_reasons.get(nr.reason, 0) + 1

            m1b_checked, m1b_passed, m1b_failures, alias_ok = _check_m1b(
                raw_bytes, ledger, alias_map
            )
            n_tbls, n_imgs, m1c_drops = _check_m1c(raw_bytes, ledger)

            # Full-corpus 5-class anomaly scan (identical predicates to dev audit).
            tbl_has_mat = {
                c.table_id
                for c in ledger.cells.values()
                if c.extraction_source == "HTML_TABLE_PARSER" and c.period_type == "MATURITY_BUCKET"
            }
            for c in ledger.cells.values():
                row_s = " ".join(c.row_header_path).lower()
                col_s = " ".join(c.col_header_path).lower()
                if (
                    c.unit == "USD"
                    and c.scale_exp == 0
                    and abs(c.decimal_value) >= Decimal(100)
                    and "debt" in row_s
                    and "per " not in col_s
                ):
                    anomalies["scale0_large_usd_debt"].append(
                        {
                            "ticker": item["ticker"],
                            "table_id": c.table_id,
                            "raw_text": c.raw_text,
                            "decimal_value": str(c.decimal_value),
                            "row": c.row_header_path[-1][:50],
                            "col": list(c.col_header_path),
                        }
                    )
                if (
                    c.extraction_source == "HTML_TABLE_PARSER"
                    and c.period_type == "UNKNOWN"
                    and (c.table_id in tbl_has_mat or "debt" in row_s)
                ):
                    anomalies["unknown_period_debt_mat"].append(
                        {
                            "ticker": item["ticker"],
                            "table_id": c.table_id,
                            "raw_text": c.raw_text,
                            "row": c.row_header_path[-1][:50],
                            "col": list(c.col_header_path),
                        }
                    )
                if any(re.fullmatch(r"col_\d+", ch) for ch in c.col_header_path):
                    anomalies["placeholder_col_header"].append(
                        {
                            "ticker": item["ticker"],
                            "table_id": c.table_id,
                            "raw_text": c.raw_text,
                            "row": c.row_header_path[-1][:50],
                            "col": list(c.col_header_path),
                        }
                    )
                if (
                    c.unit == "OTHER"
                    and ("$" in c.raw_text or "debt" in row_s or "cash" in row_s)
                    and "per share" not in row_s
                    and "eps" not in row_s
                ):
                    anomalies["unit_other_monetary"].append(
                        {
                            "ticker": item["ticker"],
                            "table_id": c.table_id,
                            "raw_text": c.raw_text,
                            "row": c.row_header_path[-1][:50],
                            "xbrl_tag": c.xbrl_tag,
                        }
                    )
                if "unlabeled row" in row_s:
                    anomalies["unlabeled_row"].append(
                        {
                            "ticker": item["ticker"],
                            "table_id": c.table_id,
                            "raw_text": c.raw_text,
                            "row": c.row_header_path[-1],
                            "col": list(c.col_header_path),
                        }
                    )

            # Commit-seeded N=10/issuer stratified sampling for M1-A gold audit.
            sampled = _sample_issuer_cells(ledger, rng)
            tbl_ranges = [(t.byte_start, t.byte_end) for t in find_leaf_tables(raw_bytes)]
            for bucket, cell, backfilled in sampled:
                audit_idx += 1
                banner_ctx, row_ctx = _context_snippet(raw_bytes, cell, tbl_ranges)
                audit_rows.append(
                    {
                        "audit_idx": audit_idx,
                        "ticker": item["ticker"],
                        "cik": item["cik"],
                        "issuer_name": item["issuer_name"],
                        "accession": filing.accession_number,
                        "bucket": bucket,
                        "backfilled": backfilled,
                        "track": "A" if cell.extraction_source == "IXBRL" else "B",
                        "cell_id": cell.cell_id,
                        "table_id": cell.table_id,
                        "raw_text": cell.raw_text,
                        "decimal_value": str(cell.decimal_value),
                        "scale_exp": cell.scale_exp,
                        "unit": cell.unit,
                        "period_type": cell.period_type,
                        "period_start": cell.period_start.isoformat() if cell.period_start else None,
                        "period_end": cell.period_end,
                        "row_header_path": list(cell.row_header_path),
                        "col_header_path": list(cell.col_header_path),
                        "footnote_refs": list(cell.footnote_refs),
                        "raw_byte_start": cell.source_anchor.raw_byte_start,
                        "raw_byte_end": cell.source_anchor.raw_byte_end,
                        "auto_flag": _auto_flags(cell),
                        "banner_context": banner_ctx,
                        "row_context": row_ctx,
                        "human_verdict": None,
                        "error_bucket": None,
                    }
                )

            reports.append(
                ReserveIssuerReport(
                    ticker=item["ticker"],
                    cik=item["cik"],
                    issuer_name=item["issuer_name"],
                    sector=item["sector"],
                    accession=filing.accession_number,
                    filing_date=filing.filing_date.isoformat(),
                    period_end=filing.period_end.isoformat() if filing.period_end else None,
                    track_a_cells=track_a,
                    track_b_cells=track_b,
                    narrative_spans=len(ledger.spans),
                    not_read_total=len(ledger.not_read),
                    not_read_by_reason=nr_reasons,
                    m1b_checked=m1b_checked,
                    m1b_passed=m1b_passed,
                    m1b_failures=m1b_failures,
                    m1c_target_tables=n_tbls,
                    m1c_target_images=n_imgs,
                    m1c_silent_drops=len(m1c_drops),
                    m1c_drop_details=m1c_drops,
                    alias_bijective=alias_ok,
                    sampled_audit_cells=len(sampled),
                    elapsed_s=round(time.perf_counter() - t0, 3),
                )
            )

    # Write persistent artifacts.
    anomaly_summary = {
        k: {
            "count": len(v),
            "issuers": len({x["ticker"] for x in v}),
            "top_issuers": dict(Counter(x["ticker"] for x in v).most_common(10)),
            "examples": v[:5],
        }
        for k, v in anomalies.items()
    }
    summary_payload = {
        "run_at_utc": datetime.now(UTC).isoformat(),
        "freeze_tag": args.tag,
        "freeze_sha": freeze_sha,
        "prng_seed_hex": freeze_sha[:16],
        "reserve_split": split_path.name,
        "reserve_split_sha256": args.expected_sha256,
        "issuer_count": len(reports),
        "totals": {
            "track_a_cells": sum(r.track_a_cells for r in reports),
            "track_b_cells": sum(r.track_b_cells for r in reports),
            "narrative_spans": sum(r.narrative_spans for r in reports),
            "m1b_checked": sum(r.m1b_checked for r in reports),
            "m1b_passed": sum(r.m1b_passed for r in reports),
            "m1c_target_tables": sum(r.m1c_target_tables for r in reports),
            "m1c_target_images": sum(r.m1c_target_images for r in reports),
            "m1c_silent_drops": sum(r.m1c_silent_drops for r in reports),
            "alias_bijective_all": all(r.alias_bijective for r in reports),
            "sampled_audit_cells": len(audit_rows),
        },
        "anomalies": anomaly_summary,
        "issuers": [asdict(r) for r in reports],
    }

    (out_dir / "summary.json").write_text(json.dumps(summary_payload, indent=2) + "\n", encoding="utf-8")
    (out_dir / "m1_a_audit_300.json").write_text(
        json.dumps(
            {
                "freeze_tag": args.tag,
                "freeze_sha": freeze_sha,
                "prng_seed_hex": freeze_sha[:16],
                "reserve_split": split_path.name,
                "reserve_split_sha256": args.expected_sha256,
                "count": len(audit_rows),
                "rows": audit_rows,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    _write_audit_markdown(
        out_dir / "m1_a_audit_300.md",
        split_name=split_path.name,
        freeze_tag=args.tag,
        freeze_sha=freeze_sha,
        expected_sha256=args.expected_sha256,
        seed_int=seed_int,
        audit_rows=audit_rows,
    )

    # Print compact console report.
    print(f"{args.tag} SHA: {freeze_sha}")
    print(f"{split_path.name} SHA-256 verified: {args.expected_sha256}")
    print(f"PRNG seed ({args.tag}[:16]): 0x{freeze_sha[:16]} -> sampled {len(audit_rows)} audit cells\n")

    header = (
        f"{'Ticker':<6} {'Accession':<21} {'TrkA':>5} {'TrkB':>5} {'Spans':>5} "
        f"{'NR':>3} {'M1-B Pass':>16} {'Tbls/Imgs':>9} {'Drops':>5} {'Alias':>5} {'Time':>6}"
    )
    print(header)
    print("-" * len(header))
    any_fail = False
    for r in reports:
        pct = (100.0 * r.m1b_passed / r.m1b_checked) if r.m1b_checked else 100.0
        m1b_str = f"{pct:6.2f}% ({r.m1b_passed}/{r.m1b_checked})"
        print(
            f"{r.ticker:<6} {r.accession:<21} {r.track_a_cells:>5} {r.track_b_cells:>5} "
            f"{r.narrative_spans:>5} {r.not_read_total:>3} {m1b_str:>16} "
            f"{f'{r.m1c_target_tables}/{r.m1c_target_images}':>9} {r.m1c_silent_drops:>5} "
            f"{'OK' if r.alias_bijective else 'FAIL':>5} {r.elapsed_s:>5.2f}s"
        )
        if r.not_read_by_reason:
            print(f"       not_read: {r.not_read_by_reason}")
        if r.m1b_failures or r.m1c_silent_drops > 0 or not r.alias_bijective:
            any_fail = True
            for f in r.m1b_failures[:5]:
                print(f"       M1-B FAIL: {f}")
            for d in r.m1c_drop_details[:5]:
                print(f"       M1-C FAIL: {d}")

    print("\n=== FULL-CORPUS ANOMALY SCAN (reserve_30.json) ===")
    for k, info in anomaly_summary.items():
        print(f"  {k}: {info['count']} cells across {info['issuers']} issuers -> {info['top_issuers']}")
        for ex in info["examples"][:3]:
            print(f"    ex: {ex}")

    print(f"\nArtifacts written to: {out_dir.as_posix()}")
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
