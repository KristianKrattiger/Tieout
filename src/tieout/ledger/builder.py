"""Layer 1 ledger assembler combining Track A, Track B, narrative, and NotReadManifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from tieout.ledger.html_table_track import extract_html_tables
from tieout.ledger.ixbrl_track import extract_ixbrl_facts
from tieout.ledger.narrative import extract_canonical_spans
from tieout.ledger.sections import locate_target_credit_sections
from tieout.schemas import FilingLedger, HandleAliasMap, NotReadEntry, PinnedFiling

PARSER_VERSION = "0.1.0-phase1"


def _load_excluded_exhibit_entries(filing: PinnedFiling, filing_dir: Path) -> list[NotReadEntry]:
    """Emit explicit ``NotReadEntry`` records for uningested Exhibit 4.x / 10.x indentures."""
    comp_path = filing_dir / "companions.json"
    if not comp_path.exists():
        return []
    comp = json.loads(comp_path.read_text(encoding="utf-8"))
    entries: list[NotReadEntry] = []
    for idx, ex in enumerate(comp.get("excluded_exhibits", []), start=1):
        fname = str(ex.get("filename", "exhibit"))
        url = str(ex.get("url", ""))
        entries.append(
            NotReadEntry(
                entry_id=f"nr:{filing.filing_id}:ex:{idx:03d}",
                filing_id=filing.filing_id,
                reason="EXCLUDED_EXHIBIT",
                location_hint=f"Exhibit file: {fname}",
                detail=(
                    f"Debt indenture / credit-agreement exhibit ({fname}) excluded in v1 single-10-K "
                    f"scope ({url}); contractual basket caps and LME terms unverified."
                ),
            )
        )
    return entries


def build_filing_ledger(
    *,
    issuer_name: str,
    filing: PinnedFiling,
    raw_path: Path | None = None,
) -> tuple[FilingLedger, HandleAliasMap]:
    """Assemble an immutable ``FilingLedger`` and bijective ``HandleAliasMap``.

    Runs Track A (iXBRL via ``edgartools``), Track B (custom HTML debt-footnote
    table parser), and canonical narrative extraction over a single pinned 10-K
    (Architecture Lock #2), verifies raw file SHA-256 integrity before parsing,
    aggregates ``NotReadManifest`` entries (including excluded Exhibit 4.x/10.x
    indentures), and constructs deterministic short session aliases (``c1``, ``s1``).
    """
    resolved_raw_path = raw_path or Path(filing.local_path)
    raw_bytes = resolved_raw_path.read_bytes()
    actual_sha = hashlib.sha256(raw_bytes).hexdigest()
    if actual_sha != filing.sha256 or len(raw_bytes) != filing.byte_length:
        raise ValueError(
            f"Raw filing SHA-256 integrity mismatch for {resolved_raw_path}: "
            f"expected {filing.sha256} ({filing.byte_length}B), "
            f"got {actual_sha} ({len(raw_bytes)}B)"
        )

    filing_dir = resolved_raw_path.parent
    target_sections = locate_target_credit_sections(raw_bytes)

    # Track A: edgartools iXBRL primary statements + DEI aliases + raw byte-offset bridge.
    ix_res = extract_ixbrl_facts(filing, raw_bytes, xbrl_dir=filing_dir / "xbrl")

    # Track B: custom HTML debt/lease/liquidity table parser + fail-closed image/grid accounting.
    hb_res = extract_html_tables(
        filing,
        raw_bytes,
        skip_byte_ranges=ix_res.covered_byte_ranges,
        target_sections=target_sections,
    )

    # Narrative: NFKC + page-break-stripped canonical spans with monotonic raw byte maps.
    nar_res = extract_canonical_spans(filing, raw_bytes, target_sections=target_sections)

    # Excluded exhibits (Exhibit 4.x / 10.x indentures & credit agreements).
    ex_not_read = _load_excluded_exhibit_entries(filing, filing_dir)

    cells_map = {c.cell_id: c for c in ix_res.cells}
    for c in hb_res.cells:
        cells_map[c.cell_id] = c

    spans_map = {s.span_id: s for s in nar_res.spans}
    all_not_read = (*ix_res.not_read, *hb_res.not_read, *nar_res.not_read, *ex_not_read)

    # Combine canonical issuer name + DEI aliases without duplicates.
    aliases_seen: set[str] = set()
    aliases: list[str] = []
    for cand in (issuer_name, *ix_res.issuer_aliases):
        c_str = cand.strip()
        if c_str and c_str.lower() not in aliases_seen:
            aliases_seen.add(c_str.lower())
            aliases.append(c_str)

    ledger_id_src = f"{filing.filing_id}:{filing.sha256}:{PARSER_VERSION}".encode()
    ledger_id = f"ledger_{hashlib.sha256(ledger_id_src).hexdigest()[:16]}"

    ledger = FilingLedger(
        ledger_id=ledger_id,
        issuer_cik=filing.cik,
        issuer_name=issuer_name,
        issuer_aliases=tuple(aliases),
        parser_version=PARSER_VERSION,
        filings={filing.filing_id: filing},
        cells=cells_map,
        spans=spans_map,
        not_read=all_not_read,
    )
    alias_map = HandleAliasMap.from_ledger(ledger)
    return ledger, alias_map
