"""Layer 1: Upstream Typed Filing Ledger ingestion pipeline."""

from tieout.ledger.builder import PARSER_VERSION, build_filing_ledger
from tieout.ledger.html_table_track import HTMLTableTrackResult, extract_html_tables
from tieout.ledger.ixbrl_track import IXBRLTrackResult, extract_ixbrl_facts
from tieout.ledger.narrative import NarrativeTrackResult, extract_canonical_spans

__all__ = [
    "PARSER_VERSION",
    "HTMLTableTrackResult",
    "IXBRLTrackResult",
    "NarrativeTrackResult",
    "build_filing_ledger",
    "extract_canonical_spans",
    "extract_html_tables",
    "extract_ixbrl_facts",
]
