"""Automated M1-B (100% byte-offset fidelity) and M1-C (0 silent drops) harness on dev_20.json.

Strictly enforces the reserve_30.json seal: asserts reserve_30.json SHA-256 matches
docs/M1_PREREG.md and verifies zero reserve CIKs exist in data/cache/.

Usage:
    python scripts/verify_m1_dev.py --limit 3
    python scripts/verify_m1_dev.py --limit 20
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from tieout.edgar.pin import EdgarPinner
from tieout.ledger.builder import build_filing_ledger
from tieout.ledger.sections import (
    find_images,
    find_leaf_tables,
    locate_target_credit_sections,
)
from tieout.schemas import FilingLedger, HandleAliasMap, PinnedFiling

EXPECTED_RESERVE_V2_SHA256 = "24eb8de9135ead9a6312c712ae7bec2e24fee6e021f8b4240686ae7cb81dfafa"


@dataclass(frozen=True)
class IssuerM1Report:
    ticker: str
    cik: str
    accession: str
    track_a_cells: int
    track_b_cells: int
    narrative_spans: int
    not_read_total: int
    not_read_by_reason: dict[str, int]
    m1b_checked: int
    m1b_passed: int
    m1b_failures: tuple[str, ...]
    m1c_target_tables: int
    m1c_target_images: int
    m1c_silent_drops: int
    m1c_drop_details: tuple[str, ...]
    alias_bijective: bool
    elapsed_s: float


def verify_reserve_seal(repo_root: Path) -> None:
    """Hard guardrail: prove reserve_v2_30.json is untouched and zero reserve CIKs are cached."""
    res_path = repo_root / "data/splits/reserve_v2_30.json"
    actual_sha = hashlib.sha256(res_path.read_bytes()).hexdigest()
    if actual_sha != EXPECTED_RESERVE_V2_SHA256:
        raise RuntimeError(
            f"RESERVE SEAL VIOLATION: reserve_v2_30.json sha256={actual_sha}, "
            f"expected {EXPECTED_RESERVE_V2_SHA256}"
        )
    res_data = json.loads(res_path.read_text(encoding="utf-8"))
    cache_dir = repo_root / "data/cache"
    if cache_dir.exists():
        for item in res_data["issuers"]:
            cik_dir = cache_dir / item["cik"]
            if cik_dir.exists():
                raise RuntimeError(
                    f"RESERVE SEAL VIOLATION: sealed reserve_v2 CIK {item['cik']} ({item['ticker']}) "
                    f"found in {cik_dir}"
                )


def _check_m1b(
    filing: PinnedFiling,
    raw_bytes: bytes,
    ledger: FilingLedger,
    alias_map: HandleAliasMap,
) -> tuple[int, int, list[str], bool]:
    """Exhaustive M1-B verification across every TypedCell, CanonicalSpan, and HandleAliasMap."""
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
        # Verify strictly increasing char_idx, non-decreasing byte_off, bounded in raw_anchor.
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
            # Verify raw slice is non-empty UTF-8 decodable text.
            raw_slice = raw_bytes[a.raw_byte_start : a.raw_byte_end].decode("utf-8", errors="replace")
            if not raw_slice.strip():
                failures.append(f"SPAN EMPTY RAW SLICE {span.span_id}")
                continue
            passed += 1

    # Verify HandleAliasMap bijectivity across all cells & spans.
    alias_ok = (
        len(alias_map.short_to_canonical) == len(ledger.cells) + len(ledger.spans)
        and all(
            alias_map.to_short(alias_map.to_canonical(s)) == s
            for s in alias_map.short_to_canonical
        )
    )
    return checked, passed, failures, alias_ok


def _check_m1c(
    raw_bytes: bytes,
    ledger: FilingLedger,
) -> tuple[int, int, list[str]]:
    """Exhaustive M1-C verification: 0 silent drops for tables & images in target sections."""
    sections = locate_target_credit_sections(raw_bytes)
    all_tables = find_leaf_tables(raw_bytes)
    all_images = find_images(raw_bytes)

    def _in_target(pos: int) -> bool:
        return any(sec.byte_start <= pos < sec.byte_end for sec in sections)

    # Collect byte ranges accounted for by parsed cells or not_read entries.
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
        has_nr = any(
            ns == tbl.byte_start and ne == tbl.byte_end for ns, ne in nr_anchors
        )
        if not (has_cell or has_nr):
            drops.append(f"SILENT_DROP_TABLE T{tbl.table_index:03d} [{tbl.byte_start}:{tbl.byte_end}]")

    for img in target_images:
        has_nr = any(ns == img.byte_start and ne == img.byte_end for ns, ne in nr_anchors)
        if not has_nr:
            drops.append(f"SILENT_DROP_IMG img[{img.image_index}] [{img.byte_start}:{img.byte_end}]")

    return len(target_tables), len(target_images), drops


def run_verification(*, split_path: Path, limit: int, repo_root: Path) -> list[IssuerM1Report]:
    verify_reserve_seal(repo_root)
    dev_data = json.loads(split_path.read_text(encoding="utf-8"))
    issuers = dev_data["issuers"][:limit]

    reports: list[IssuerM1Report] = []
    with EdgarPinner(cache_dir=repo_root / "data/cache") as pinner:
        for item in issuers:
            t0 = time.perf_counter()
            filing = pinner.pin_latest_10k(item["cik"], include_xbrl_companions=True)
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
                filing, raw_bytes, ledger, alias_map
            )
            n_tbls, n_imgs, m1c_drops = _check_m1c(raw_bytes, ledger)

            reports.append(
                IssuerM1Report(
                    ticker=item["ticker"],
                    cik=item["cik"],
                    accession=filing.accession_number,
                    track_a_cells=track_a,
                    track_b_cells=track_b,
                    narrative_spans=len(ledger.spans),
                    not_read_total=len(ledger.not_read),
                    not_read_by_reason=nr_reasons,
                    m1b_checked=m1b_checked,
                    m1b_passed=m1b_passed,
                    m1b_failures=tuple(m1b_failures),
                    m1c_target_tables=n_tbls,
                    m1c_target_images=n_imgs,
                    m1c_silent_drops=len(m1c_drops),
                    m1c_drop_details=tuple(m1c_drops),
                    alias_bijective=alias_ok,
                    elapsed_s=time.perf_counter() - t0,
                )
            )
    return reports


def main() -> int:
    parser = argparse.ArgumentParser(description="Run automated M1-B / M1-C harness on dev splits")
    parser.add_argument(
        "--split",
        type=str,
        default="data/splits/dev_50.json",
        help="Path to dev split manifest (e.g., data/splits/dev_50.json)",
    )
    parser.add_argument("--limit", type=int, default=50, help="Number of dev issuers to evaluate (1..50)")
    args = parser.parse_args()
    if not (1 <= args.limit <= 50):
        raise SystemExit("--limit must be between 1 and 50")

    repo_root = Path(__file__).resolve().parents[1]
    split_path = repo_root / args.split
    reports = run_verification(split_path=split_path, limit=args.limit, repo_root=repo_root)

    print(
        f"Reserve Seal Verified: reserve_v2_30.json SHA-256 == "
        f"{EXPECTED_RESERVE_V2_SHA256[:12]}... (0 cached)\n"
    )
    header = (
        f"{'Ticker':<6} {'Accession':<21} {'TrkA':>5} {'TrkB':>5} {'Spans':>5} "
        f"{'NR':>3} {'M1-B Pass':>12} {'Tbls/Imgs':>9} {'Drops':>5} {'Alias':>5} {'Time':>6}"
    )
    print(header)
    print("-" * len(header))
    any_fail = False
    for r in reports:
        pct = (100.0 * r.m1b_passed / r.m1b_checked) if r.m1b_checked else 100.0
        m1b_str = f"{pct:6.2f}% ({r.m1b_passed}/{r.m1b_checked})"
        print(
            f"{r.ticker:<6} {r.accession:<21} {r.track_a_cells:>5} {r.track_b_cells:>5} "
            f"{r.narrative_spans:>5} {r.not_read_total:>3} {m1b_str:>12} "
            f"{f'{r.m1c_target_tables}/{r.m1c_target_images}':>9} {r.m1c_silent_drops:>5} "
            f"{'OK' if r.alias_bijective else 'FAIL':>5} {r.elapsed_s:>5.2f}s"
        )
        if r.not_read_by_reason:
            print(f"       not_read breakdown: {r.not_read_by_reason}")
        if r.m1b_failures or r.m1c_silent_drops > 0 or not r.alias_bijective:
            any_fail = True
            for f in r.m1b_failures[:5]:
                print(f"       M1-B FAIL: {f}")
            for d in r.m1c_drop_details[:5]:
                print(f"       M1-C FAIL: {d}")

    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
