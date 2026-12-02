"""Stage 2.3: Deterministic Prose Anti-Smuggling Scanner.

Pure, zero-LLM, zero-I/O verifier preventing numeric literals from appearing in
rendered workpaper prose unless explicitly bound via inline handles (``[@c1]``,
``[@m1]``, ``[@s1]``, or expanded canonical ``[@cell:...]``/``[@metric:...]``/``[@span:...]``)
or covered by the strict structural allowlist:
- Filing fiscal years and calendar dates matching ``FilingLedger`` (or explicitly present
  in cited ``TypedCell`` headers / ``CanonicalSpan`` text).
- SEC form, item, note, exhibit, accounting standard, and lien-priority labels
  (e.g., ``10-K``, ``Note 11``, ``ASC 842``, ``Item 7``, ``1st lien``, ``Rule 144A``).
- Tranche coupon labels (e.g., ``5.500% Senior Notes``) ONLY when verified verbatim
  inside a cited ``CanonicalSpan`` or cited ``TypedCell.row_header_path``.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from tieout.schemas import FilingLedger, UnitType

# Bound inline handles (both short aliases and expanded canonical handles).
_BOUND_HANDLE_RE = re.compile(
    r"\[@(?:(?:c|s|m)[1-9][0-9]*|(?:cell|span|metric):[^\]]+)\]"
)

# Structural SEC / accounting / legal labels (never financial figures).
_STRUCTURAL_PATTERNS: tuple[re.Pattern[str], ...] = (
    # SEC Forms & rules
    re.compile(
        r"\b(?:Form\s+)?(?:10-K(?:/A)?|10-Q(?:/A)?|8-K(?:/A)?|20-F|40-F|S-1|S-3|S-4|DEF\s+14A|Rule\s+144A|144A|Reg(?:ulation)?\s+S)\b",
        re.IGNORECASE,
    ),
    # Accounting standards & statutory references
    re.compile(
        r"\b(?:ASC|ASU|FAS|SAB|Topic)\s+\d{2,4}(?:-\d{1,3})?(?:\.\d+)?\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:Section|Sec\.|Article|Rule|Paragraph|Clause)\s+\d+(?:\.\d+)*(?:\([a-z0-9]+\))*\b",
        re.IGNORECASE,
    ),
    re.compile(r"\bChapter\s+(?:7|11|15)\b", re.IGNORECASE),
    # Filing structure labels: Item 7, Note 11, Notes 8 and 9, Exhibits 4 and 10, Part II, Level 1/2/3, Tier 1
    re.compile(
        r"\b(?:Item\s+\d+[A-Z]?|"
        r"Note\s+\d+[A-Z]?(?!\.\d)(?![%x])|"
        r"Notes\s+\d+[A-Z]?(?!\.\d)(?![%x])(?:\s*(?:and|&|-|–|to)\s*\d+[A-Z]?(?!\.\d)(?![%x]))+|"
        r"Footnotes?\s+\d+(?!\.\d)|"
        r"Exhibits?\s+\d+(?:\.\d+)*(?:(?:\s*,\s*|\s+(?:and|&|to)\s+|\s*[-–]\s*)\d+(?:\.\d+)*)*|"
        r"Part\s+[IVX]+|Level\s+[1-3]|"
        r"Tier\s+[1-3]|Stage\s+[1-5]|Phase\s+[1-4]|Module\s+[1-4])\b",
        re.IGNORECASE,
    ),
    # Fiscal quarter/half/year labels (Q1, Q4 2025, 1Q25, FY25, FY2025, H1, 1H25)
    re.compile(
        r"\b(?:[1-4]Q\d{2,4}|Q[1-4](?:\s*(?:20\d{2}|'\d{2}))?|[1-2]H\d{2,4}|H[1-2]|FY\s*(?:20)?\d{2})\b",
        re.IGNORECASE,
    ),
    # Lien priority & ordinal structural terms
    re.compile(r"\b(?:1st|2nd|3rd)[-\s](?:lien|priority|tier|tranche)\b", re.IGNORECASE),
    # Covenant ratio denominators ("2.0 to 1.0", "4.50 to 1.00") — masks only "to 1.0(0)", never the numerator
    re.compile(r"\bto\s+1(?:\.0{1,2})?\b", re.IGNORECASE),
    # Structural maturity-bucket / liquidity-horizon period labels ("Year 1", "Years 2-3", "Years 4-5", "12-month", "12 months")
    re.compile(r"\bYears?\s+\d+(?:\s*(?:-|–|—|to|&|and)\s*\d+)?\b", re.IGNORECASE),
    re.compile(r"\b(?:next\s+|trailing\s+)?12[-\s]months?\b", re.IGNORECASE),
)

# Full calendar dates: "December 31, 2025", "2025-12-31", "12/31/2025".
_MONTH_DATE_RE = re.compile(
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December|"
    r"Jan\.?|Feb\.?|Mar\.?|Apr\.?|Jun\.?|Jul\.?|Aug\.?|Sep\.?|Sept\.?|Oct\.?|Nov\.?|Dec\.?)"
    r"\s+\d{1,2},?\s+(20\d{2})\b",
    re.IGNORECASE,
)
_ISO_DATE_RE = re.compile(r"\b(20\d{2})-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b")
_SLASH_DATE_RE = re.compile(r"\b(?:0?[1-9]|1[0-2])/(?:0?[1-9]|[12]\d|3[01])/(20\d{2})\b")
_BARE_YEAR_RE = re.compile(r"\b(20[0-5]\d)\b")

# Tranche coupon label pattern (e.g., "5.500% Senior Notes due 2028", "7.375% notes due 2031").
_TRANCHE_LABEL_RE = re.compile(
    r"\b\d+(?:\.\d+)?\s*%\s+(?:Senior\s+|Subordinated\s+|Secured\s+|Unsecured\s+|Convertible\s+|"
    r"First[- ]Lien\s+|Second[- ]Lien\s+|Fixed[- ]Rate\s+|Floating[- ]Rate\s+|Guaranteed\s+)*"
    r"(?:Notes?|Debentures?|Bonds?|Term\s+Loan|Facility)(?:\s+due\s+(?:[A-Za-z]+\s+\d{1,2},?\s+)?20\d{2})?\b",
    re.IGNORECASE,
)

# Securitization / debt series & class identifiers (e.g., "Series 2025-1", "Class A-2", "Tranche B-3").
_SERIES_CLASS_LABEL_RE = re.compile(
    r"\b(?:Series\s+20\d{2}-\d+|Class\s+[A-Z]-\d+|Tranche\s+[A-Z0-9]+-\d+)\b",
    re.IGNORECASE,
)

# Numeric token patterns to catch ALL unbound financial/numeric expressions.
_UNBOUND_NUMERIC_RE = re.compile(
    r"(?:"
    # Monetary: $1,482M, ($125.0M), $1.5 billion, €450M, £200 thousand, USD 500M
    r"(?:[-+]?\s*)?(?:\(\s*)?(?:[$€£]|USD\s+|EUR\s+|GBP\s+)\s*[-+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?(?:\s*(?:billions?|millions?|thousands?|bn|mn|mm|[bmk])\b)?(?:\s*\))?"
    r"|"
    # Percentages: 12.5%, -3.25%, 4.75 percent
    r"(?<![A-Za-z0-9_])[-+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?\s*(?:%|percent\b|pct\b)"
    r"|"
    # Multiples: 4.8x, 12.0x
    r"(?<![A-Za-z0-9_])[-+]?\d+(?:\.\d+)?x\b"
    r"|"
    # Basis points: 475 bps, 250 basis points
    r"(?<![A-Za-z0-9_])[-+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?\s*(?:bps|basis\s+points?)\b"
    r"|"
    # Unit-qualified numbers: 1,482 million, 150.2M shares, 150.2M, 3.2 years
    r"(?<![A-Za-z0-9_])[-+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?(?:\s*(?:billions?|millions?|thousands?|bn|mn|mm|[bmk])\b(?:\s+shares?)?|\s*(?:shares?|years?|yrs?|months?|days?)\b)"
    r"|"
    # Any remaining standalone number (including accounting negatives like (450))
    r"(?<![A-Za-z0-9_])(?:\(\s*\d{1,3}(?:,\d{3})*(?:\.\d+)?\s*\)|[-+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?)(?![A-Za-z0-9_])"
    r")",
    re.IGNORECASE,
)

_SCALE_MAP: dict[str, int] = {
    "k": 3,
    "thousand": 3,
    "thousands": 3,
    "m": 6,
    "mm": 6,
    "mn": 6,
    "million": 6,
    "millions": 6,
    "b": 9,
    "bn": 9,
    "billion": 9,
    "billions": 9,
}


@dataclass(frozen=True)
class SmuggledNumberFinding:
    """Single unbound numeric fragment detected in workpaper prose."""

    fragment: str
    char_start: int
    char_end: int
    parsed_decimal: Decimal | None
    inferred_scale_exp: int
    inferred_unit: UnitType | None


def _norm_ws(text: str) -> str:
    collapsed = re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip().lower()
    # Normalize Track B space-before-percent ("4.50 % Senior Notes" -> "4.50% senior notes").
    return re.sub(r"(?<=\d)\s+%", "%", collapsed)


def _mask_span(chars: list[str], start: int, end: int) -> None:
    for i in range(start, end):
        chars[i] = " "


def _allowed_years_for_claim(
    ledger: FilingLedger,
    cited_span_ids: tuple[str, ...],
    cited_cell_ids: tuple[str, ...],
) -> set[str]:
    years: set[str] = set()
    for filing in ledger.filings.values():
        years.add(str(filing.filing_date.year))
        if filing.period_end is not None:
            yr = filing.period_end.year
            # Allow filing fiscal year and comparative 10-K years (t, t-1, t-2).
            for delta in (0, -1, -2):
                years.add(str(yr + delta))

    for sid in cited_span_ids:
        span = ledger.spans.get(sid)
        if span is not None:
            for ym in _BARE_YEAR_RE.finditer(span.canonical_text):
                years.add(ym.group(1))

    for cid in cited_cell_ids:
        cell = ledger.cells.get(cid)
        if cell is not None:
            if cell.period_end:
                for ym in _BARE_YEAR_RE.finditer(cell.period_end):
                    years.add(ym.group(1))
            if cell.period_start:
                years.add(str(cell.period_start.year))
            for h in (*cell.row_header_path, *cell.col_header_path):
                for ym in _BARE_YEAR_RE.finditer(h):
                    years.add(ym.group(1))
    return years


def _collect_cited_label_corpus(
    ledger: FilingLedger,
    cited_span_ids: tuple[str, ...],
    cited_cell_ids: tuple[str, ...],
) -> tuple[str, ...]:
    corpus: list[str] = []
    for sid in cited_span_ids:
        span = ledger.spans.get(sid)
        if span is not None:
            corpus.append(_norm_ws(span.canonical_text))
    for cid in cited_cell_ids:
        cell = ledger.cells.get(cid)
        if cell is not None:
            corpus.append(_norm_ws(" ".join(cell.row_header_path)))
    return tuple(corpus)


def _collect_cited_span_texts(
    ledger: FilingLedger,
    cited_span_ids: tuple[str, ...],
) -> tuple[str, ...]:
    texts: list[str] = []
    for sid in cited_span_ids:
        span = ledger.spans.get(sid)
        if span is not None:
            texts.append(_norm_ws(span.canonical_text))
    return tuple(texts)


def _fragment_grounded_in_cited_spans(
    fragment: str,
    cited_span_texts: tuple[str, ...],
) -> bool:
    """Return True iff ``fragment`` appears verbatim (boundary-checked) in a cited CanonicalSpan."""
    if not cited_span_texts:
        return False

    norm_frag = _norm_ws(fragment)
    if not norm_frag:
        return False

    # Build strict equivalent surface forms for verbatim currency/percent/scale phrasing
    # (e.g., "$595.6 million" <-> "$ 595.6 million", "$595.6M" <-> "$595.6 million", "7.50%" <-> "7.50 %").
    variants: list[str] = [norm_frag]
    compact_curr = re.sub(r"([$€£])\s+", r"\1", norm_frag)
    spaced_curr = re.sub(r"([$€£])(?=\d)", r"\1 ", compact_curr)
    for v in (compact_curr, spaced_curr):
        if v not in variants:
            variants.append(v)

    compact_pct = re.sub(r"\s+%", "%", compact_curr)
    spaced_pct = re.sub(r"(?<=\d)%", " %", compact_pct)
    for v in (compact_pct, spaced_pct):
        if v not in variants:
            variants.append(v)

    # Shorthand scale suffix equivalence strictly for identical digits (e.g., "$595.6m" <-> "$595.6 million").
    for short_sfx, long_sfx in (
        ("b", "billion"),
        ("bn", "billion"),
        ("m", "million"),
        ("mm", "million"),
        ("mn", "million"),
        ("k", "thousand"),
    ):
        m_sh = re.fullmatch(
            rf"([$€£]?\s*\d[\d,]*(?:\.\d+)?)\s*{short_sfx}",
            compact_curr,
            re.IGNORECASE,
        )
        if m_sh:
            expanded = _norm_ws(f"{m_sh.group(1)} {long_sfx}")
            if expanded not in variants:
                variants.append(expanded)
            expanded_sp = re.sub(r"([$€£])(?=\d)", r"\1 ", expanded)
            if expanded_sp not in variants:
                variants.append(expanded_sp)

    for variant in variants:
        # Boundary-checked verbatim match: forbid adjacent alphanumeric/decimal digits while
        # permitting sentence-ending periods or commas (e.g., "$5.9 billion." at end of span).
        pat = re.compile(
            rf"(?<![a-z0-9])(?<!\d[.,]){re.escape(variant)}(?![a-z0-9%])(?![.,]\d)",
            re.IGNORECASE,
        )
        if any(pat.search(span_txt) for span_txt in cited_span_texts):
            return True
    return False


def _parse_smuggled_fragment(fragment: str) -> tuple[Decimal | None, int, UnitType | None]:
    raw = fragment.strip()
    is_neg = (raw.startswith("(") and raw.endswith(")")) or raw.startswith("-")
    unit: UnitType | None = None
    if "$" in raw or raw.upper().startswith("USD"):
        unit = "USD"
    elif "€" in raw or raw.upper().startswith("EUR"):
        unit = "EUR"
    elif "£" in raw or raw.upper().startswith("GBP"):
        unit = "GBP"
    elif "%" in raw or re.search(r"\b(?:percent|pct)\b", raw, re.IGNORECASE):
        unit = "PERCENT"
    elif re.search(r"\b(?:bps|basis\s+points?)\b", raw, re.IGNORECASE):
        unit = "BPS"
    elif re.search(r"\d\s*x$", raw, re.IGNORECASE):
        unit = "RATIO"
    elif re.search(r"\bshares?\b", raw, re.IGNORECASE):
        unit = "SHARES"
    elif re.search(r"\b(?:years?|yrs?)\b", raw, re.IGNORECASE):
        unit = "YEARS"

    scale_exp = 0
    m_scale = re.search(
        r"(billions?|millions?|thousands?|bn|mn|mm|[bmk])\b",
        raw,
        re.IGNORECASE,
    )
    if m_scale:
        scale_exp = _SCALE_MAP.get(m_scale.group(1).lower(), 0)

    m_num = re.search(r"(\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?)", raw)
    if not m_num:
        return None, scale_exp, unit

    try:
        dec = Decimal(m_num.group(1).replace(",", ""))
    except InvalidOperation:
        return None, scale_exp, unit
    if not dec.is_finite():
        return None, scale_exp, unit
    if is_neg and dec > 0:
        dec = -dec
    return dec, scale_exp, unit


def scan_prose_for_smuggled_numbers(
    prose_template: str,
    ledger: FilingLedger,
    *,
    cited_span_ids: tuple[str, ...] = (),
    cited_cell_ids: tuple[str, ...] = (),
) -> tuple[SmuggledNumberFinding, ...]:
    """Scan ``prose_template`` for any numeric expression outside bound handles & allowlist."""
    normalized = unicodedata.normalize("NFKC", prose_template)
    masked = list(normalized)

    # 1. Mask bound inline handles ([@c1], [@m1], [@s1], [@cell:...], etc.).
    for m in _BOUND_HANDLE_RE.finditer(normalized):
        _mask_span(masked, m.start(), m.end())

    # 2. Mask strict SEC / accounting / structural labels.
    work_str = "".join(masked)
    for pat in _STRUCTURAL_PATTERNS:
        for m in pat.finditer(work_str):
            _mask_span(masked, m.start(), m.end())

    # 3. Mask tranche coupon & series/class labels ONLY if verified verbatim inside cited spans/cells.
    cited_span_texts = _collect_cited_span_texts(ledger, cited_span_ids)
    cited_corpus = _collect_cited_label_corpus(ledger, cited_span_ids, cited_cell_ids)
    if cited_corpus:
        work_str = "".join(masked)
        for label_pat in (_TRANCHE_LABEL_RE, _SERIES_CLASS_LABEL_RE):
            for m in label_pat.finditer(work_str):
                needle = _norm_ws(m.group(0))
                if any(needle in hay for hay in cited_corpus):
                    _mask_span(masked, m.start(), m.end())

    # 4. Mask calendar dates & fiscal years matching FilingLedger or cited evidence.
    allowed_years = _allowed_years_for_claim(ledger, cited_span_ids, cited_cell_ids)
    work_str = "".join(masked)
    for date_pat in (_MONTH_DATE_RE, _ISO_DATE_RE, _SLASH_DATE_RE):
        for m in date_pat.finditer(work_str):
            if m.group(1) in allowed_years:
                _mask_span(masked, m.start(), m.end())

    work_str = "".join(masked)
    for m in _BARE_YEAR_RE.finditer(work_str):
        # Do not allowlist a bare 4-digit year if immediately prefixed by currency (e.g., "$2025")
        # or immediately followed by scale/unit suffix (e.g., "2025 million", "2025%").
        prefix = work_str[max(0, m.start() - 2) : m.start()]
        suffix = work_str[m.end() : min(len(work_str), m.end() + 10)]
        if any(sym in prefix for sym in ("$", "€", "£")):
            continue
        if re.match(r"^\s*(?:%|x\b|bps|million|thousand|billion|[bmk]\b)", suffix, re.IGNORECASE):
            continue
        if m.group(1) in allowed_years:
            _mask_span(masked, m.start(), m.end())

    # 5. Any remaining numeric literal is a SMUGGLED_NUMBER unless verbatim in a cited CanonicalSpan
    #    (or a verbatim coupon percentage in a cited TypedCell's row header, e.g. "4.50 % Senior Notes").
    residual = "".join(masked)
    findings: list[SmuggledNumberFinding] = []
    for m in _UNBOUND_NUMERIC_RE.finditer(residual):
        frag = m.group(0).strip()
        if not frag:
            continue
        if _fragment_grounded_in_cited_spans(frag, cited_span_texts):
            continue
        if "%" in frag and _fragment_grounded_in_cited_spans(frag, cited_corpus):
            continue
        dec, scale_exp, unit = _parse_smuggled_fragment(frag)
        findings.append(
            SmuggledNumberFinding(
                fragment=frag,
                char_start=m.start(),
                char_end=m.end(),
                parsed_decimal=dec,
                inferred_scale_exp=scale_exp,
                inferred_unit=unit,
            )
        )
    return tuple(findings)
