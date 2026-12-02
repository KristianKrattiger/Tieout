"""Deterministic byte-level section, table, and image locators for SEC 10-K HTML/iXBRL.

Shared by Track B (HTML table parser), Narrative Canonicalizer, and the M1-C
completeness verifier so all components agree on one exact definition of target
credit sections (Item 7 Liquidity & Capital Resources, Item 8 Primary Statements,
Debt, Leases, and Subsequent Events footnotes).

Supports iXBRL ``continuedAt`` -> ``<ix:continuation id="...">`` chains used by
Workiva/Wdesk and other filing agents.
"""

from __future__ import annotations

import html as html_lib
import re
from dataclasses import dataclass

_IX_NONNUMERIC_RE = re.compile(rb"</?ix:nonNumeric\b[^>]*>", re.IGNORECASE)
_IX_CONT_RE = re.compile(rb"</?ix:continuation\b[^>]*>", re.IGNORECASE)
_ATTR_RE = re.compile(rb"""([A-Za-z_][\w:.-]*)\s*=\s*(?:"([^"]*)"|'([^']*)')""")
_TABLE_TAG_RE = re.compile(rb"</?table\b[^>]*>", re.IGNORECASE)
_IMG_TAG_RE = re.compile(rb"<img\b([^>]*)>", re.IGNORECASE)
_TAG_STRIP_RE = re.compile(rb"<[^>]+>")

_LIQUIDITY_HEADING_RE = re.compile(
    rb">(?:\s|&nbsp;|&#160;|&#xA0;)*(?:[A-Z0-9.\-]+\s+)?"
    rb"Liquidity\s+and\s+Capital\s+Resources(?:\s|&nbsp;|&#160;|&#xA0;)*<",
    re.IGNORECASE,
)
_ITEM_BOUNDARY_RE = re.compile(
    rb">(?:\s|&nbsp;|&#160;|&#xA0;)*(?:ITEM(?:\s|&nbsp;|&#160;|<[^>]+>)+(?:7A|8|15)\b|SIGNATURES\b"
    rb"|Reports?\s+of\s+Independent\s+Registered\s+Public\s+Accounting\s+Firm)",
    re.IGNORECASE,
)
_NEXT_MDA_SECTION_RE = re.compile(
    rb">(?:\s|&nbsp;|&#160;|&#xA0;)*(?:Critical\s+Accounting\s+(?:Policies|Estimates)"
    rb"|ITEM(?:\s|&nbsp;|&#160;|<[^>]+>)+(?:7A|8|15)\b"
    rb"|Quantitative\s+and\s+Qualitative\s+Disclosures\s+About\s+Market\s+Risk"
    rb"|SIGNATURES\b|Index\s+to\s+(?:Consolidated\s+)?Financial\s+Statements"
    rb"|Exhibits\s+and\s+Financial\s+Statement\s+Schedules)",
    re.IGNORECASE,
)

# Standard XBRL disclosure/table TextBlock keywords for credit-relevant footnotes.
_DEBT_BLOCK_KW = (
    "debtdisclosuretextblock",
    "longtermdebttextblock",
    "shorttermdebttextblock",
    "scheduleofdebtinstrumentstextblock",
    "scheduleofmaturitiesoflongtermdebttabletextblock",
    "debtinstrument",
    "lineofcredit",
    "creditfacility",
    "borrowings",
)
_LEASE_BLOCK_KW = (
    "lesseeoperatingleasestextblock",
    "lesseefinanceleasestextblock",
    "lesseeoperatingandfinanceleases",
    "leasesoflesseedisclosuretextblock",
    "leasestextblock",
    "leasecosttabletextblock",
    "operatingleaseliabilitymaturitytabletextblock",
    "financeleaseliabilitymaturitytabletextblock",
    "leaseliabilitymaturitytabletextblock",
    "leaseterminformation",
    "supplementalcashflowinformationrelatedto",
)
_SUBSEQ_BLOCK_KW = ("subsequentevent",)


@dataclass(frozen=True)
class SectionSpan:
    """Named byte range in raw EDGAR HTML corresponding to a target credit section."""

    section_key: str  # e.g., "ITEM7_LIQUIDITY", "NOTE_DEBT", "NOTE_LEASES", "NOTE_SUBSEQUENT"
    section_label: str
    byte_start: int
    byte_end: int
    source_tag: str


@dataclass(frozen=True)
class RawTableSpan:
    """Byte range of a leaf (non-nested) HTML ``<table>`` element."""

    table_index: int
    byte_start: int
    byte_end: int


@dataclass(frozen=True)
class RawImageSpan:
    """Byte range and metadata of an ``<img>`` element in raw HTML."""

    image_index: int
    byte_start: int
    byte_end: int
    src: str
    alt: str


def _parse_attrs(tag_bytes: bytes) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in _ATTR_RE.finditer(tag_bytes):
        k = m.group(1).decode("ascii", errors="ignore").lower()
        v = m.group(2) if m.group(2) is not None else m.group(3)
        out[k] = html_lib.unescape(v.decode("utf-8", errors="replace"))
    return out


def find_leaf_tables(raw_bytes: bytes) -> list[RawTableSpan]:
    """Locate byte ranges of every leaf ``<table>...</table>`` element in raw HTML."""
    stack: list[tuple[int, bool]] = []
    spans: list[tuple[int, int]] = []
    for m in _TABLE_TAG_RE.finditer(raw_bytes):
        tok = m.group(0)
        if tok[:2].lower() == b"</":
            if stack:
                start, has_child = stack.pop()
                if stack:
                    stack[-1] = (stack[-1][0], True)
                if not has_child:
                    spans.append((start, m.end()))
        else:
            stack.append((m.start(), False))
    spans.sort(key=lambda x: x[0])
    return [RawTableSpan(idx, s, e) for idx, (s, e) in enumerate(spans)]


def find_images(raw_bytes: bytes) -> list[RawImageSpan]:
    """Locate byte ranges of every ``<img>`` tag in raw HTML."""
    out: list[RawImageSpan] = []
    for idx, m in enumerate(_IMG_TAG_RE.finditer(raw_bytes)):
        attrs = _parse_attrs(m.group(1))
        out.append(
            RawImageSpan(
                image_index=idx,
                byte_start=m.start(),
                byte_end=m.end(),
                src=attrs.get("src", ""),
                alt=attrs.get("alt", ""),
            )
        )
    return out


def _index_ix_continuations(raw_bytes: bytes) -> dict[str, tuple[int, int, str | None]]:
    """Index ``<ix:continuation id="..." continuedAt="...">`` byte ranges."""
    stack: list[tuple[int, str, str | None]] = []
    out: dict[str, tuple[int, int, str | None]] = {}
    for m in _IX_CONT_RE.finditer(raw_bytes):
        tok = m.group(0)
        if tok[:2].lower() == b"</":
            if stack:
                start, cid, cont_at = stack.pop()
                if cid:
                    out[cid] = (start, m.end(), cont_at)
        else:
            if tok.rstrip().endswith(b"/>"):
                continue
            attrs = _parse_attrs(tok)
            stack.append((m.start(), attrs.get("id", ""), attrs.get("continuedat")))
    return out


def _index_ix_textblocks(raw_bytes: bytes) -> list[tuple[str, int, int, str | None]]:
    """Index all ``<ix:nonNumeric name="...TextBlock">`` blocks with ``continuedAt``."""
    stack: list[tuple[int, str, str | None]] = []
    out: list[tuple[str, int, int, str | None]] = []
    for m in _IX_NONNUMERIC_RE.finditer(raw_bytes):
        tok = m.group(0)
        if tok[:2].lower() == b"</":
            if stack:
                start, name, cont_at = stack.pop()
                if "textblock" in name.lower():
                    out.append((name, start, m.end(), cont_at))
        else:
            if tok.rstrip().endswith(b"/>"):
                continue
            attrs = _parse_attrs(tok)
            stack.append((m.start(), attrs.get("name", ""), attrs.get("continuedat")))
    return out


def _classify_textblock(name: str) -> tuple[str, str] | None:
    low = name.lower()
    if "policytextblock" in low:
        return None
    if any(k in low for k in _DEBT_BLOCK_KW):
        return ("NOTE_DEBT", "Item 8 - Debt Footnote")
    if any(k in low for k in _LEASE_BLOCK_KW) and "lessor" not in low:
        return ("NOTE_LEASES", "Item 8 - Leases Footnote")
    if any(k in low for k in _SUBSEQ_BLOCK_KW):
        return ("NOTE_SUBSEQUENT", "Item 8 - Subsequent Events")
    return None


def _merge_section_spans(spans: list[SectionSpan]) -> list[SectionSpan]:
    """Merge overlapping or adjacent byte spans that share the same ``section_key``."""
    by_key: dict[str, list[SectionSpan]] = {}
    for sp in spans:
        by_key.setdefault(sp.section_key, []).append(sp)

    merged: list[SectionSpan] = []
    for key, group in by_key.items():
        group.sort(key=lambda x: x.byte_start)
        cur = group[0]
        for nxt in group[1:]:
            # Merge overlapping or nearly contiguous blocks (within 4KB) of the same footnote.
            if nxt.byte_start <= cur.byte_end + 4_096:
                cur = SectionSpan(
                    section_key=key,
                    section_label=cur.section_label,
                    byte_start=min(cur.byte_start, nxt.byte_start),
                    byte_end=max(cur.byte_end, nxt.byte_end),
                    source_tag=cur.source_tag,
                )
            else:
                merged.append(cur)
                cur = nxt
        merged.append(cur)

    merged.sort(key=lambda x: x.byte_start)
    return merged


def _find_liquidity_section(raw_bytes: bytes) -> SectionSpan | None:
    """Locate Item 7 Liquidity and Capital Resources body span (excluding TOC links)."""
    n_bytes = len(raw_bytes)
    candidates: list[int] = []
    for m in _LIQUIDITY_HEADING_RE.finditer(raw_bytes):
        pos = m.start()
        # Skip Table of Contents occurrences near the front of the filing or inside <a> tags.
        prefix_window = raw_bytes[max(0, pos - 220) : pos].lower()
        if b"<a " in prefix_window and b"</a>" not in prefix_window:
            continue
        if pos < int(n_bytes * 0.08):
            continue
        candidates.append(pos)

    if not candidates:
        return None

    # Pick the first body Liquidity heading (typically Item 7 MD&A).
    start = candidates[0]
    search_end = min(n_bytes, start + 350_000)
    end = search_end
    for m in _NEXT_MDA_SECTION_RE.finditer(raw_bytes, start + 500, search_end):
        end = m.start()
        break
    else:
        for m in _ITEM_BOUNDARY_RE.finditer(raw_bytes, start + 500, search_end):
            end = m.start()
            break

    return SectionSpan(
        section_key="ITEM7_LIQUIDITY",
        section_label="Item 7 - Liquidity and Capital Resources",
        byte_start=start,
        byte_end=end,
        source_tag="heading:LiquidityAndCapitalResources",
    )


def locate_target_credit_sections(raw_bytes: bytes) -> list[SectionSpan]:
    """Locate deterministic byte spans for Item 7 Liquidity and Item 8 Debt/Lease/Subsequent notes."""
    spans: list[SectionSpan] = []

    liq = _find_liquidity_section(raw_bytes)
    if liq is not None:
        spans.append(liq)

    cont_map = _index_ix_continuations(raw_bytes)
    textblocks = _index_ix_textblocks(raw_bytes)

    for name, start, end, cont_at in textblocks:
        classified = _classify_textblock(name)
        if classified is None:
            continue
        sec_key, sec_label = classified
        spans.append(
            SectionSpan(
                section_key=sec_key,
                section_label=sec_label,
                byte_start=start,
                byte_end=end,
                source_tag=name,
            )
        )
        # Follow iXBRL continuedAt chains (with cycle guard).
        visited: set[str] = set()
        cur_cid = cont_at
        while cur_cid and cur_cid not in visited and cur_cid in cont_map:
            visited.add(cur_cid)
            c_start, c_end, next_cid = cont_map[cur_cid]
            spans.append(
                SectionSpan(
                    section_key=sec_key,
                    section_label=sec_label,
                    byte_start=c_start,
                    byte_end=c_end,
                    source_tag=f"{name}->{cur_cid}",
                )
            )
            cur_cid = next_cid

    return _merge_section_spans(spans)


def strip_html_text(raw_slice: bytes) -> str:
    """Decode raw HTML bytes to normalized single-line text for classification/inspection."""
    txt = html_lib.unescape(_TAG_STRIP_RE.sub(b" ", raw_slice).decode("utf-8", errors="replace"))
    return re.sub(r"\s+", " ", txt).strip()
