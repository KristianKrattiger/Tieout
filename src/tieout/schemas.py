"""Strict v1.0 data contracts and epistemic invariants for Tieout.

All numeric values use exact ``decimal.Decimal`` arithmetic (IEEE-754 ``float``
inputs are explicitly rejected to prevent binary rounding drift). Every model is
frozen and rejects unknown fields so ledger and verification boundaries stay
deterministic.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

UnitType = Literal[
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
]
PeriodType = Literal["INSTANT", "DURATION", "MATURITY_BUCKET", "UNKNOWN"]
ExtractionSource = Literal["IXBRL", "HTML_TABLE_PARSER"]
NotReadReason = Literal[
    "IMAGE_TABLE",
    "MALFORMED_TABLE_GRID",
    "EXCLUDED_EXHIBIT",
    "UNSUPPORTED_FORMAT",
    "FETCH_FAILED",
    "UNPARSEABLE_SCALE",
]
MetricBasis = Literal["GAAP", "NON_GAAP_MANAGEMENT", "ANALYST_BRIDGE"]
ASTVerificationStatus = Literal[
    "PENDING",
    "VERIFIED",
    "MATH_MISMATCH",
    "UNIT_MISMATCH",
    "CYCLE_ERROR",
    "MISSING_OPERAND",
]
ViolationCode = Literal[
    "ID_UNKNOWN",
    "SMUGGLED_NUMBER",
    "MATH_MISMATCH",
    "UNIT_MISMATCH",
    "SCALE_MISMATCH",
    "MISSING_OPERAND",
    "UNGROUNDED_ENTITY",
]
RepairOutcome = Literal["RESOLVED", "STILL_FAILED", "WITHHELD"]
CreditModule = Literal[
    "MATURITY_WALL",
    "LIQUIDITY_RUNWAY",
    "LEVERAGE_COVERAGE",
    "COVENANT_TRAPS",
]
# Lock #3 (v1.0): Strict zero-LLM verification — no ARBITRATED_LEXICAL tier in v1.
TrustTier = Literal[
    "DETERMINISTIC_EXACT",
    "DERIVED_AST",
    "SPAN_QUOTED",
    "CONFLICT_FLAGGED",
    "UNVERIFIED_WITHHELD",
]
ConflictType = Literal[
    "FACE_VS_CARRYING",
    "RESTRICTED_VS_UNRESTRICTED_CASH",
    "CROSS_FILING_UPDATE",
    "TABLE_VS_PROSE_MISMATCH",
]

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_SHORT_ALIAS_RE = re.compile(r"^(c|s|m)[1-9][0-9]*$")
_INLINE_ALIAS_RE = re.compile(r"\[@((?:c|s|m)[1-9][0-9]*)\]")


def _parse_strict_decimal(value: Any) -> Decimal:
    """Parse an exact finite Decimal while explicitly rejecting float inputs."""
    if isinstance(value, (bool, float)):
        raise ValueError(  # noqa: TRY004 — Pydantic v2 wraps ValueError into ValidationError
            "Numeric values must be exact Decimal, int, or decimal str; float/bool rejected."
        )
    if isinstance(value, Decimal):
        dec = value
    elif isinstance(value, (int, str)):
        try:
            dec = Decimal(str(value).strip())
        except InvalidOperation as exc:
            raise ValueError(f"Invalid Decimal value: {value!r}") from exc
    else:
        raise ValueError(  # noqa: TRY004 — Pydantic v2 wraps ValueError into ValidationError
            f"Unsupported type for Decimal field: {type(value).__name__}"
        )

    if not dec.is_finite():
        raise ValueError(f"Non-finite Decimal rejected: {dec!r}")
    return dec


class _StrictModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class PinnedFiling(_StrictModel):
    """Immutable record of a pinned primary SEC EDGAR filing."""

    filing_id: str = Field(..., min_length=1)
    cik: str = Field(..., pattern=r"^\d{10}$")
    accession_number: str = Field(..., pattern=r"^\d{10}-\d{2}-\d{6}$")
    form_type: str = Field(..., min_length=1)
    filing_date: date
    period_end: date | None = None
    primary_document: str = Field(..., min_length=1)
    source_url: str = Field(..., min_length=1)
    sha256: str
    byte_length: int = Field(..., gt=0)
    local_path: str = Field(..., min_length=1)
    pinned_at: datetime

    @field_validator("sha256")
    @classmethod
    def _validate_sha256(cls, v: str) -> str:
        lower = v.lower()
        if not _SHA256_RE.match(lower):
            raise ValueError("sha256 must be a 64-character lowercase hex digest")
        return lower


class ByteAnchor(_StrictModel):
    """Lossless byte-offset pointer into a pinned immutable raw SEC filing."""

    filing_id: str = Field(..., min_length=1)
    raw_byte_start: int = Field(..., ge=0)
    raw_byte_end: int = Field(..., gt=0)
    dom_selector: str | None = None

    @model_validator(mode="after")
    def _check_byte_range(self) -> ByteAnchor:
        if self.raw_byte_end <= self.raw_byte_start:
            raise ValueError(
                f"raw_byte_end ({self.raw_byte_end}) must exceed "
                f"raw_byte_start ({self.raw_byte_start})"
            )
        return self

    @property
    def byte_length(self) -> int:
        return self.raw_byte_end - self.raw_byte_start


class TypedCell(_StrictModel):
    """Atomic tabular/numeric datum canonicalized upstream prior to LLM exposure.

    Retains ``filing_id``, ``period_start``, and ``period_end`` (Lock #2) so
    multi-filing 10-Q/8-K LTM bridges plug in cleanly without schema changes.
    """

    cell_id: str = Field(..., min_length=1)
    filing_id: str = Field(..., min_length=1)
    table_id: str = Field(..., min_length=1)
    raw_text: str = Field(..., min_length=1)
    decimal_value: Decimal
    scale_exp: int = Field(..., ge=-6, le=12)
    unit: UnitType
    period_type: PeriodType
    period_start: date | None = None
    period_end: str | None = None  # ISO date string or bucket label (e.g., "2028", "THEREAFTER")
    row_header_path: tuple[str, ...] = Field(..., min_length=1)
    col_header_path: tuple[str, ...] = Field(default_factory=tuple)
    xbrl_tag: str | None = None
    footnote_refs: tuple[str, ...] = Field(default_factory=tuple)
    source_anchor: ByteAnchor
    extraction_source: ExtractionSource

    @field_validator("decimal_value", mode="before")
    @classmethod
    def _strict_decimal(cls, v: Any) -> Decimal:
        return _parse_strict_decimal(v)

    @model_validator(mode="after")
    def _check_anchor_matches_filing(self) -> TypedCell:
        if self.source_anchor.filing_id != self.filing_id:
            raise ValueError(
                f"TypedCell {self.cell_id}: source_anchor.filing_id "
                f"({self.source_anchor.filing_id}) != filing_id ({self.filing_id})"
            )
        return self

    @property
    def scaled_value(self) -> Decimal:
        """Exact scaled Decimal value (``decimal_value * 10**scale_exp``)."""
        return self.decimal_value * (Decimal(10) ** self.scale_exp)


class CanonicalSpan(_StrictModel):
    """NFKC-normalized, page-break-stripped narrative span with raw byte map."""

    span_id: str = Field(..., min_length=1)
    filing_id: str = Field(..., min_length=1)
    section_path: tuple[str, ...] = Field(..., min_length=1)
    canonical_text: str = Field(..., min_length=1)
    raw_anchor: ByteAnchor
    char_to_raw_byte_map: tuple[tuple[int, int], ...] = Field(..., min_length=1)
    prev_span_id: str | None = None
    next_span_id: str | None = None

    @model_validator(mode="after")
    def _validate_span_invariants(self) -> CanonicalSpan:
        if self.raw_anchor.filing_id != self.filing_id:
            raise ValueError(
                f"CanonicalSpan {self.span_id}: raw_anchor.filing_id "
                f"({self.raw_anchor.filing_id}) != filing_id ({self.filing_id})"
            )

        text_len = len(self.canonical_text)
        prev_char = -1
        prev_byte = self.raw_anchor.raw_byte_start - 1
        for char_idx, byte_off in self.char_to_raw_byte_map:
            if char_idx < 0 or char_idx > text_len:
                raise ValueError(
                    f"char_idx {char_idx} out of canonical_text bounds [0, {text_len}]"
                )
            if char_idx <= prev_char:
                raise ValueError("char_to_raw_byte_map char offsets must be strictly increasing")
            if byte_off < self.raw_anchor.raw_byte_start or byte_off > self.raw_anchor.raw_byte_end:
                raise ValueError(
                    f"byte offset {byte_off} outside raw_anchor "
                    f"[{self.raw_anchor.raw_byte_start}, {self.raw_anchor.raw_byte_end}]"
                )
            if byte_off < prev_byte:
                raise ValueError("char_to_raw_byte_map byte offsets must be non-decreasing")
            prev_char = char_idx
            prev_byte = byte_off
        return self


class NotReadEntry(_StrictModel):
    """Explicit accounting record for unparsed tables, image schedules, or excluded exhibits."""

    entry_id: str = Field(..., min_length=1)
    filing_id: str = Field(..., min_length=1)
    reason: NotReadReason
    location_hint: str = Field(..., min_length=1)
    detail: str = Field(..., min_length=1)
    raw_anchor: ByteAnchor | None = None

    @model_validator(mode="after")
    def _check_anchor_matches_filing(self) -> NotReadEntry:
        if self.raw_anchor is not None and self.raw_anchor.filing_id != self.filing_id:
            raise ValueError(
                f"NotReadEntry {self.entry_id}: raw_anchor.filing_id "
                f"({self.raw_anchor.filing_id}) != filing_id ({self.filing_id})"
            )
        return self


class FilingLedger(_StrictModel):
    """Immutable Layer 1 typed intermediate representation for one issuer."""

    ledger_id: str = Field(..., min_length=1)
    issuer_cik: str = Field(..., pattern=r"^\d{10}$")
    issuer_name: str = Field(..., min_length=1)
    issuer_aliases: tuple[str, ...] = Field(default_factory=tuple)
    parser_version: str = Field(..., min_length=1)
    filings: dict[str, PinnedFiling] = Field(..., min_length=1)
    cells: dict[str, TypedCell] = Field(default_factory=dict)
    spans: dict[str, CanonicalSpan] = Field(default_factory=dict)
    not_read: tuple[NotReadEntry, ...] = Field(default_factory=tuple)

    @model_validator(mode="after")
    def _validate_referential_integrity(self) -> FilingLedger:
        for fid, filing in self.filings.items():
            if fid != filing.filing_id:
                raise ValueError(f"filings key {fid!r} != PinnedFiling.filing_id {filing.filing_id!r}")
            if filing.cik != self.issuer_cik:
                raise ValueError(
                    f"PinnedFiling {fid} cik {filing.cik} != ledger issuer_cik {self.issuer_cik}"
                )

        for cid, cell in self.cells.items():
            if cid != cell.cell_id:
                raise ValueError(f"cells key {cid!r} != TypedCell.cell_id {cell.cell_id!r}")
            if cell.filing_id not in self.filings:
                raise ValueError(f"TypedCell {cid} references unknown filing_id {cell.filing_id!r}")
            max_bytes = self.filings[cell.filing_id].byte_length
            if cell.source_anchor.raw_byte_end > max_bytes:
                raise ValueError(
                    f"TypedCell {cid} raw_byte_end ({cell.source_anchor.raw_byte_end}) "
                    f"exceeds filing byte_length ({max_bytes})"
                )

        for sid, span in self.spans.items():
            if sid != span.span_id:
                raise ValueError(f"spans key {sid!r} != CanonicalSpan.span_id {span.span_id!r}")
            if span.filing_id not in self.filings:
                raise ValueError(f"CanonicalSpan {sid} references unknown filing_id {span.filing_id!r}")
            max_bytes = self.filings[span.filing_id].byte_length
            if span.raw_anchor.raw_byte_end > max_bytes:
                raise ValueError(
                    f"CanonicalSpan {sid} raw_byte_end ({span.raw_anchor.raw_byte_end}) "
                    f"exceeds filing byte_length ({max_bytes})"
                )

        for entry in self.not_read:
            if entry.filing_id not in self.filings:
                raise ValueError(
                    f"NotReadEntry {entry.entry_id} references unknown filing_id {entry.filing_id!r}"
                )

        return self


class HandleAliasMap(_StrictModel):
    """Deterministic, strictly bijective per-run alias map (Lock #4).

    Maps canonical ledger IDs (e.g., ``c:10K25:T14:R04:C02``) to short session
    handles (``c1``, ``s1``, ``m1``) exposed to the LLM, then expands them back
    to canonical IDs prior to deterministic verification.
    """

    short_to_canonical: dict[str, str] = Field(default_factory=dict)
    canonical_to_short: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _validate_bijection(self) -> HandleAliasMap:
        for short_id in self.short_to_canonical:
            if not _SHORT_ALIAS_RE.match(short_id):
                raise ValueError(
                    f"Invalid short alias {short_id!r}; expected pattern ^(c|s|m)[1-9][0-9]*$"
                )

        if len(self.short_to_canonical) != len(self.canonical_to_short):
            raise ValueError("HandleAliasMap is not bijective: forward and reverse lengths differ")

        for short_id, canonical_id in self.short_to_canonical.items():
            if not canonical_id:
                raise ValueError(f"Empty canonical ID mapped from {short_id!r}")
            rev = self.canonical_to_short.get(canonical_id)
            if rev != short_id:
                raise ValueError(
                    f"HandleAliasMap bijection broken for {short_id!r} <-> {canonical_id!r}"
                )
        return self

    @classmethod
    def from_ids(
        cls,
        *,
        cell_ids: tuple[str, ...] | list[str] = (),
        span_ids: tuple[str, ...] | list[str] = (),
        metric_ids: tuple[str, ...] | list[str] = (),
    ) -> HandleAliasMap:
        """Build a deterministic bijective HandleAliasMap from sorted unique IDs."""
        s2c: dict[str, str] = {}
        c2s: dict[str, str] = {}

        def _assign(prefix: str, ids: tuple[str, ...] | list[str]) -> None:
            sorted_ids = sorted(ids)
            if len(sorted_ids) != len(set(sorted_ids)):
                raise ValueError(f"Duplicate canonical IDs supplied for prefix {prefix!r}")
            for idx, canonical_id in enumerate(sorted_ids, start=1):
                if canonical_id in c2s:
                    raise ValueError(f"Canonical ID collision across handle groups: {canonical_id!r}")
                short_id = f"{prefix}{idx}"
                s2c[short_id] = canonical_id
                c2s[canonical_id] = short_id

        _assign("c", cell_ids)
        _assign("s", span_ids)
        _assign("m", metric_ids)
        return cls(short_to_canonical=s2c, canonical_to_short=c2s)

    @classmethod
    def from_ledger(
        cls,
        ledger: FilingLedger,
        metric_ids: tuple[str, ...] | list[str] = (),
    ) -> HandleAliasMap:
        """Build a deterministic alias map covering all cells and spans in a FilingLedger."""
        return cls.from_ids(
            cell_ids=list(ledger.cells.keys()),
            span_ids=list(ledger.spans.keys()),
            metric_ids=metric_ids,
        )

    def to_short(self, canonical_id: str) -> str:
        return self.canonical_to_short[canonical_id]

    def to_canonical(self, short_id: str) -> str:
        return self.short_to_canonical[short_id]

    def expand_inline_handles(self, text: str) -> tuple[str, tuple[str, ...]]:
        """Expand inline ``[@c1]``/``[@s1]``/``[@m1]`` handles to canonical IDs.

        Returns ``(expanded_text, unknown_short_handles)``. Unknown handles are
        left intact and returned so Layer 2 emits explicit ``ID_UNKNOWN`` traces.
        """
        unknown: list[str] = []

        def _replace(match: re.Match[str]) -> str:
            short_id = match.group(1)
            canonical = self.short_to_canonical.get(short_id)
            if canonical is None:
                unknown.append(short_id)
                return match.group(0)
            kind = {"c": "cell", "s": "span", "m": "metric"}[short_id[0]]
            return f"[@{kind}:{canonical}]"

        expanded = _INLINE_ALIAS_RE.sub(_replace, text)
        return expanded, tuple(unknown)


class ASTOperand(_StrictModel):
    """Typed operand inside a DerivedMetricAST (no ungrounded raw numeric literals)."""

    ref_type: Literal["CELL", "METRIC"]
    ref_id: str = Field(..., min_length=1)


class DerivedMetricAST(_StrictModel):
    """Acyclic deterministic arithmetic graph over typed cell/metric handles."""

    metric_id: str = Field(..., min_length=1)
    label: str = Field(..., min_length=1)
    basis: MetricBasis
    formula_expr: str = Field(..., min_length=1)
    operands: dict[str, ASTOperand] = Field(..., min_length=1)
    result_unit: UnitType
    computed_decimal: Decimal | None = None
    claimed_display: str = Field(..., min_length=1)
    verification_status: ASTVerificationStatus = "PENDING"

    @field_validator("computed_decimal", mode="before")
    @classmethod
    def _strict_optional_decimal(cls, v: Any) -> Decimal | None:
        if v is None:
            return None
        return _parse_strict_decimal(v)


class RepairTrace(_StrictModel):
    """Artifact-only diagnostic trace enforcing Backstop D_only bounded repair."""

    trace_id: str = Field(..., min_length=1)
    turn_index: Literal[0, 1]
    target_claim_id: str = Field(..., min_length=1)
    violation_code: ViolationCode
    offending_fragment: str = Field(..., min_length=1)
    deterministic_hint: str | None = None
    candidate_refs: tuple[str, ...] = Field(default_factory=tuple)
    repair_triggered: bool = False
    post_repair_outcome: RepairOutcome | None = None

    @model_validator(mode="after")
    def _enforce_d_only_invariant(self) -> RepairTrace:
        if self.repair_triggered:
            if self.deterministic_hint is None or not self.deterministic_hint.strip():
                raise ValueError(
                    "D_only violation: repair_triggered=True requires a non-empty deterministic_hint"
                )
            if self.turn_index != 0:
                raise ValueError(
                    "Bounded 1-turn violation: repair_triggered=True is only permitted on turn_index=0"
                )
        return self


class ClaimConflict(_StrictModel):
    """Explicit cross-table or cross-filing discrepancy attached to a WorkpaperClaim."""

    conflicting_ref_id: str = Field(..., min_length=1)
    conflict_type: ConflictType
    summary: str = Field(..., min_length=1)


class WorkpaperClaim(_StrictModel):
    """Sole-writer admitted claim record powering Layer 3 workpaper rendering."""

    claim_id: str = Field(..., min_length=1)
    module: CreditModule
    prose_template: str = Field(..., min_length=1)
    cited_cell_ids: tuple[str, ...] = Field(default_factory=tuple)
    cited_span_ids: tuple[str, ...] = Field(default_factory=tuple)
    cited_metric_ids: tuple[str, ...] = Field(default_factory=tuple)
    trust_tier: TrustTier
    conflicts: tuple[ClaimConflict, ...] = Field(default_factory=tuple)
    repair_traces: tuple[RepairTrace, ...] = Field(default_factory=tuple)

    @model_validator(mode="after")
    def _check_conflict_tier_consistency(self) -> WorkpaperClaim:
        if self.trust_tier == "CONFLICT_FLAGGED" and not self.conflicts:
            raise ValueError("trust_tier='CONFLICT_FLAGGED' requires at least one ClaimConflict")
        if self.trust_tier == "DERIVED_AST" and not self.cited_metric_ids:
            raise ValueError("trust_tier='DERIVED_AST' requires at least one cited_metric_ids entry")
        return self
