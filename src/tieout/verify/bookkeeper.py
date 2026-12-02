"""Sole-writer Bookkeeper orchestrating the 4-stage zero-LLM verification cascade.

Pure, zero-LLM, zero-I/O admission boundary:
1. ``HandleAliasMap`` expansion (short session aliases ``c1``/``s1``/``m1`` -> canonical IDs).
2. Stage 2.1 — Handle existence, raw ``ByteAnchor`` bounds, canonical entity/alias check,
   and deterministic entity-number swap guard.
3. Stage 2.2 — Restricted ``Decimal`` DAG evaluation over ``DerivedMetricAST[]``.
4. Stage 2.3 — Prose anti-smuggling numeric scanner.
5. Stage 2.4 — Cross-table conflict detector (face vs. carrying debt; cash vs. restricted cash).
6. Artifact-only ``diagnose()`` + ``D_only`` policy -> categorical ``TrustTier`` admission
   (``DETERMINISTIC_EXACT``, ``DERIVED_AST``, ``CONFLICT_FLAGGED``, or clean block-level
   ``UNVERIFIED_WITHHELD`` — never splicing ``[REDACTED]`` holes mid-sentence).
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from tieout.schemas import (
    CreditModule,
    DerivedMetricAST,
    FilingLedger,
    HandleAliasMap,
    RepairTrace,
    TrustTier,
    TypedCell,
    WorkpaperClaim,
)
from tieout.verify.anti_smuggling import scan_prose_for_smuggled_numbers
from tieout.verify.ast_eval import evaluate_metric_dag
from tieout.verify.conflicts import (
    LedgerConflictPair,
    detect_ledger_conflicts,
    find_conflicts_for_claim,
)
from tieout.verify.diagnose import ViolationEvent, diagnose_claim

_SHORT_HANDLE_RE = re.compile(r"^(c|s|m)[1-9][0-9]*$")
_INLINE_CANONICAL_RE = re.compile(r"\[@(cell|span|metric):([^\]]+)\]")
_INLINE_SHORT_RE = re.compile(r"\[@((?:c|s|m)[1-9][0-9]*)\]")
_YEAR_RE = re.compile(r"\b(20[1-4]\d)\b")
_CLAUSE_YEAR_CUE_RE = re.compile(r"\b(?:due|in|for|by|maturing\s+in)\s+(20[1-4]\d)\b", re.IGNORECASE)

_STOPWORDS: frozenset[str] = frozenset(
    {
        "the",
        "and",
        "for",
        "with",
        "from",
        "that",
        "this",
        "were",
        "was",
        "are",
        "has",
        "have",
        "had",
        "its",
        "our",
        "their",
        "per",
        "due",
        "net",
        "less",
        "total",
        "as",
        "of",
        "at",
        "in",
        "on",
        "to",
        "by",
        "is",
        "be",
        "an",
        "a",
        "item",
        "note",
        "footnote",
        "consolidated",
        "statement",
        "statements",
        "balance",
        "sheet",
        "millions",
        "thousands",
        "billions",
        "dollars",
        "usd",
    }
)


class ClaimProposal(BaseModel):
    """Unverified LLM proposer claim payload entering Layer 2 verification."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    claim_id: str = Field(..., min_length=1)
    module: CreditModule
    prose_template: str = Field(..., min_length=1)
    cited_cell_ids: tuple[str, ...] = Field(default_factory=tuple)
    cited_span_ids: tuple[str, ...] = Field(default_factory=tuple)
    cited_metric_ids: tuple[str, ...] = Field(default_factory=tuple)
    referenced_entities: tuple[str, ...] = Field(default_factory=tuple)
    expected_cell_labels: dict[str, str] = Field(default_factory=dict)


@dataclass(frozen=True)
class BookkeeperResult:
    """Sole-writer admission output for a verification turn."""

    claims: tuple[WorkpaperClaim, ...]
    metrics: dict[str, DerivedMetricAST]
    ledger_conflicts: tuple[LedgerConflictPair, ...]
    repair_requests: tuple[RepairTrace, ...]
    claims_needing_repair: tuple[str, ...]

    @property
    def admitted_claims(self) -> tuple[WorkpaperClaim, ...]:
        return tuple(c for c in self.claims if c.trust_tier != "UNVERIFIED_WITHHELD")

    @property
    def withheld_claims(self) -> tuple[WorkpaperClaim, ...]:
        return tuple(c for c in self.claims if c.trust_tier == "UNVERIFIED_WITHHELD")


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip().lower()


def _content_tokens(text: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9]+", _norm(text))
    return {t for t in tokens if len(t) >= 3 and t not in _STOPWORDS and not t.isdigit()}


def _resolve_id(
    raw_id: str,
    expected_prefix: Literal["c", "s", "m"],
    alias_map: HandleAliasMap | None,
) -> tuple[str, bool]:
    """Expand short alias if applicable; returns ``(resolved_id, unknown_alias_flag)``."""
    if _SHORT_HANDLE_RE.match(raw_id):
        if raw_id[0] != expected_prefix:
            return raw_id, True
        if alias_map is None:
            return raw_id, True
        canonical = alias_map.short_to_canonical.get(raw_id)
        if canonical is None:
            return raw_id, True
        return canonical, False
    return raw_id, False


def _validate_byte_anchor(
    filing_id: str,
    byte_start: int,
    byte_end: int,
    ledger: FilingLedger,
) -> bool:
    filing = ledger.filings.get(filing_id)
    if filing is None:
        return False
    return 0 <= byte_start < byte_end <= filing.byte_length


def _build_ledger_row_leaf_index(ledger: FilingLedger) -> dict[str, tuple[str, ...]]:
    """Index normalized distinctive row leaf labels -> tuple of canonical ``cell_id``s."""
    index: dict[str, list[str]] = {}
    for cid, cell in ledger.cells.items():
        if not cell.row_header_path:
            continue
        leaf = _norm(cell.row_header_path[-1])
        tokens = _content_tokens(leaf)
        # Index only distinctive multi-token or specific financial line items.
        if len(tokens) >= 2 or (len(tokens) == 1 and len(next(iter(tokens))) >= 6):
            index.setdefault(leaf, []).append(cid)
    return {k: tuple(sorted(v)) for k, v in index.items()}


def _find_cells_matching_label(label: str, ledger: FilingLedger) -> tuple[str, ...]:
    want_tokens = _content_tokens(label)
    if not want_tokens:
        return ()
    matches: list[tuple[int, str]] = []
    for cid, cell in ledger.cells.items():
        hdr_tokens = _content_tokens(" ".join((*cell.row_header_path, *cell.col_header_path)))
        overlap = len(want_tokens & hdr_tokens)
        if overlap == len(want_tokens):
            matches.append((0, cid))
        elif overlap >= max(1, len(want_tokens) - 1) and overlap >= 2:
            matches.append((1, cid))
    matches.sort()
    return tuple(cid for _, cid in matches[:5])


def _check_inline_entity_swaps(
    expanded_prose: str,
    ledger: FilingLedger,
    row_leaf_index: dict[str, tuple[str, ...]],
) -> list[ViolationEvent]:
    """Detect deterministic entity-number swaps on inline ``[@cell:<cid>]`` bindings."""
    violations: list[ViolationEvent] = []
    prev_handle_end = 0

    for m in _INLINE_CANONICAL_RE.finditer(expanded_prose):
        window_start = max(prev_handle_end, m.start() - 120)
        prefix_raw = expanded_prose[window_start : m.start()]
        prev_handle_end = m.end()

        if m.group(1) != "cell":
            continue
        cid = m.group(2)
        cell = ledger.cells.get(cid)
        if cell is None:
            continue

        # Isolate immediate clause preceding this cell handle (bounded by prior handle + sentence break).
        clause = re.split(r"[.;:\n]", prefix_raw)[-1]
        clause_norm = _norm(clause)
        cell_hdr_text = _norm(" ".join((*cell.row_header_path, *cell.col_header_path)))
        cell_tokens = _content_tokens(cell_hdr_text)

        # (a) Explicit maturity/fiscal year mismatch in local sub-clause vs. bound cell period.
        # Split on coordinating conjunctions so a prior handle's post-modifier ("[@c1] due in 2026 and [@c2]")
        # is never misattributed to the next handle.
        year_clause = re.split(
            r"[.;:,\n]|\b(?:and|while|versus|vs\.?|followed\s+by|compared\s+to|with)\b",
            prefix_raw,
            flags=re.IGNORECASE,
        )[-1]
        ym_clause = _CLAUSE_YEAR_CUE_RE.search(year_clause)
        if ym_clause and cell.period_end:
            claimed_year = ym_clause.group(1)
            cell_years = set(_YEAR_RE.findall(cell.period_end)) | set(_YEAR_RE.findall(cell_hdr_text))
            if cell_years and claimed_year not in cell_years:
                violations.append(
                    ViolationEvent(
                        violation_code="UNGROUNDED_ENTITY",
                        offending_fragment=f"{ym_clause.group(0)} -> {cid}",
                        detail=(
                            f"Local clause cites year {claimed_year}, but bound cell {cid} "
                            f"is anchored to period {cell.period_end!r} ({cell.row_header_path[-1]})."
                        ),
                        cited_cell_ids=(cid,),
                    )
                )
                continue

        # (b) Cross-cell header-swap guard: local clause explicitly names a distinct line item
        #     that exists in FilingLedger while sharing zero content words with the bound cell.
        best_swap: tuple[int, str, tuple[str, ...]] | None = None
        for other_leaf, other_cids in row_leaf_index.items():
            if cid in other_cids:
                continue
            if other_leaf in clause_norm:
                other_tokens = _content_tokens(other_leaf)
                if other_tokens and not (other_tokens & cell_tokens):
                    cand_score = len(other_tokens)
                    if best_swap is None or cand_score > best_swap[0]:
                        best_swap = (cand_score, other_leaf, other_cids)

        if best_swap is not None:
            _, named_leaf, matching_cids = best_swap
            violations.append(
                ViolationEvent(
                    violation_code="UNGROUNDED_ENTITY",
                    offending_fragment=named_leaf,
                    detail=(
                        f"Entity-number swap detected: prose names {named_leaf!r}, "
                        f"but bound cell {cid} is labeled {cell.row_header_path[-1]!r}."
                    ),
                    cited_cell_ids=(cid,),
                    candidate_refs=matching_cids[:5],
                )
            )
    return violations


def _check_expected_cell_labels(
    expected_labels: dict[str, str],
    alias_map: HandleAliasMap | None,
    ledger: FilingLedger,
) -> list[ViolationEvent]:
    violations: list[ViolationEvent] = []
    for raw_cid, expected_label in expected_labels.items():
        cid, unknown = _resolve_id(raw_cid, "c", alias_map)
        if unknown or cid not in ledger.cells:
            continue
        cell: TypedCell = ledger.cells[cid]
        want_tokens = _content_tokens(expected_label)
        have_tokens = _content_tokens(" ".join((*cell.row_header_path, *cell.col_header_path)))
        if want_tokens and not (want_tokens & have_tokens):
            candidates = _find_cells_matching_label(expected_label, ledger)
            violations.append(
                ViolationEvent(
                    violation_code="UNGROUNDED_ENTITY",
                    offending_fragment=expected_label,
                    detail=(
                        f"Cell {cid} label mismatch: expected {expected_label!r}, "
                        f"actual headers are {cell.row_header_path} / {cell.col_header_path}."
                    ),
                    cited_cell_ids=(cid,),
                    candidate_refs=candidates,
                )
            )
    return violations


def _check_referenced_entities(
    referenced_entities: tuple[str, ...],
    cited_cell_ids: tuple[str, ...],
    cited_span_ids: tuple[str, ...],
    ledger: FilingLedger,
) -> list[ViolationEvent]:
    if not referenced_entities:
        return []

    grounding_parts: list[str] = [_norm(ledger.issuer_name)]
    grounding_parts.extend(_norm(a) for a in ledger.issuer_aliases)
    for sid in cited_span_ids:
        span = ledger.spans.get(sid)
        if span is not None:
            grounding_parts.append(_norm(span.canonical_text))
    for cid in cited_cell_ids:
        cell = ledger.cells.get(cid)
        if cell is not None:
            grounding_parts.append(_norm(" ".join((*cell.row_header_path, *cell.col_header_path))))
    grounding_corpus = "\n".join(grounding_parts)

    violations: list[ViolationEvent] = []
    for entity in referenced_entities:
        needle = _norm(entity)
        if not needle:
            continue
        if needle not in grounding_corpus:
            # Check if any uncited span in FilingLedger defines or mentions this entity so we can suggest it!
            defining_spans = tuple(
                sid
                for sid, span in sorted(ledger.spans.items())
                if needle in _norm(span.canonical_text)
            )[:5]
            violations.append(
                ViolationEvent(
                    violation_code="UNGROUNDED_ENTITY",
                    offending_fragment=entity,
                    detail=(
                        f"Entity/alias {entity!r} does not appear verbatim in issuer aliases, "
                        f"cited CanonicalSpans, or cited TypedCell headers."
                    ),
                    cited_span_ids=cited_span_ids,
                    cited_cell_ids=cited_cell_ids,
                    candidate_refs=defining_spans,
                )
            )
    return violations


def verify_workpaper(
    proposals: Sequence[ClaimProposal],
    metrics: Sequence[DerivedMetricAST],
    ledger: FilingLedger,
    *,
    alias_map: HandleAliasMap | None = None,
    turn_index: Literal[0, 1] = 0,
) -> BookkeeperResult:
    """Run the full 4-stage zero-LLM verification cascade and emit sole-writer admissions."""
    # Stage 2.2: Evaluate full DerivedMetricAST DAG once up front.
    ast_result = evaluate_metric_dag(metrics, ledger, alias_map=alias_map)
    evaluated_metrics = ast_result.metrics

    # Stage 2.4: Detect all material cross-table conflicts in FilingLedger once up front.
    ledger_conflicts = detect_ledger_conflicts(ledger)
    row_leaf_index = _build_ledger_row_leaf_index(ledger)

    admitted_or_withheld: list[WorkpaperClaim] = []
    all_repair_requests: list[RepairTrace] = []
    claims_needing_repair: list[str] = []

    for prop in proposals:
        violations: list[ViolationEvent] = []

        # 0. Expand inline short aliases ([@c1], [@s1], [@m1]) -> canonical handles.
        if alias_map is not None:
            expanded_prose, unknown_inline = alias_map.expand_inline_handles(prop.prose_template)
        else:
            expanded_prose = prop.prose_template
            unknown_inline = tuple(m.group(1) for m in _INLINE_SHORT_RE.finditer(prop.prose_template))

        for bad_short in unknown_inline:
            violations.append(
                ViolationEvent(
                    violation_code="ID_UNKNOWN",
                    offending_fragment=bad_short,
                    detail=f"Inline handle [@{bad_short}] is not present in HandleAliasMap.",
                )
            )

        # Collect canonical cited IDs from explicit fields + inline prose handles.
        resolved_cells: list[str] = []
        resolved_spans: list[str] = []
        resolved_metrics: list[str] = []

        for raw_cid in prop.cited_cell_ids:
            cid, bad = _resolve_id(raw_cid, "c", alias_map)
            if bad:
                violations.append(
                    ViolationEvent(
                        violation_code="ID_UNKNOWN",
                        offending_fragment=raw_cid,
                        detail=f"Cited cell handle {raw_cid!r} is not present in HandleAliasMap.",
                    )
                )
            else:
                resolved_cells.append(cid)

        for raw_sid in prop.cited_span_ids:
            sid, bad = _resolve_id(raw_sid, "s", alias_map)
            if bad:
                violations.append(
                    ViolationEvent(
                        violation_code="ID_UNKNOWN",
                        offending_fragment=raw_sid,
                        detail=f"Cited span handle {raw_sid!r} is not present in HandleAliasMap.",
                    )
                )
            else:
                resolved_spans.append(sid)

        for raw_mid in prop.cited_metric_ids:
            mid, bad = _resolve_id(raw_mid, "m", alias_map)
            if bad:
                violations.append(
                    ViolationEvent(
                        violation_code="ID_UNKNOWN",
                        offending_fragment=raw_mid,
                        detail=f"Cited metric handle {raw_mid!r} is not present in HandleAliasMap.",
                    )
                )
            else:
                resolved_metrics.append(mid)

        for m in _INLINE_CANONICAL_RE.finditer(expanded_prose):
            kind, target_id = m.group(1), m.group(2)
            if kind == "cell":
                resolved_cells.append(target_id)
            elif kind == "span":
                resolved_spans.append(target_id)
            elif kind == "metric":
                resolved_metrics.append(target_id)

        unique_cells = tuple(dict.fromkeys(resolved_cells))
        unique_spans = tuple(dict.fromkeys(resolved_spans))
        unique_metrics = tuple(dict.fromkeys(resolved_metrics))

        # Stage 2.1: Handle existence & raw ByteAnchor bounds verification.
        valid_cells: list[str] = []
        for cid in unique_cells:
            cell = ledger.cells.get(cid)
            if cell is None:
                violations.append(
                    ViolationEvent(
                        violation_code="ID_UNKNOWN",
                        offending_fragment=cid,
                        detail=f"Cell ID {cid!r} does not exist in FilingLedger.",
                    )
                )
                continue
            if not _validate_byte_anchor(
                cell.source_anchor.filing_id,
                cell.source_anchor.raw_byte_start,
                cell.source_anchor.raw_byte_end,
                ledger,
            ):
                violations.append(
                    ViolationEvent(
                        violation_code="ID_UNKNOWN",
                        offending_fragment=cid,
                        detail=f"Cell {cid!r} has out-of-bounds raw ByteAnchor.",
                    )
                )
                continue
            valid_cells.append(cid)

        valid_spans: list[str] = []
        for sid in unique_spans:
            span = ledger.spans.get(sid)
            if span is None:
                violations.append(
                    ViolationEvent(
                        violation_code="ID_UNKNOWN",
                        offending_fragment=sid,
                        detail=f"Span ID {sid!r} does not exist in FilingLedger.",
                    )
                )
                continue
            if not _validate_byte_anchor(
                span.raw_anchor.filing_id,
                span.raw_anchor.raw_byte_start,
                span.raw_anchor.raw_byte_end,
                ledger,
            ):
                violations.append(
                    ViolationEvent(
                        violation_code="ID_UNKNOWN",
                        offending_fragment=sid,
                        detail=f"Span {sid!r} has out-of-bounds raw ByteAnchor.",
                    )
                )
                continue
            valid_spans.append(sid)

        valid_metrics: list[str] = []
        for mid in unique_metrics:
            metric = evaluated_metrics.get(mid)
            if metric is None:
                violations.append(
                    ViolationEvent(
                        violation_code="ID_UNKNOWN",
                        offending_fragment=mid,
                        detail=f"Metric ID {mid!r} does not exist in DerivedMetricAST batch.",
                    )
                )
                continue
            valid_metrics.append(mid)
            # Stage 2.2: Propagate any AST verification failures on cited metrics.
            if metric.verification_status != "VERIFIED":
                for av in ast_result.violations.get(mid, ()):
                    violations.append(
                        ViolationEvent(
                            violation_code=av.violation_code,
                            offending_fragment=av.offending_fragment,
                            detail=av.detail,
                            ast_violation=av,
                        )
                    )

        if not (valid_cells or valid_spans or valid_metrics) and not violations:
            violations.append(
                ViolationEvent(
                    violation_code="ID_UNKNOWN",
                    offending_fragment=prop.claim_id,
                    detail="Claim contains zero valid cell, span, or metric citations.",
                )
            )

        valid_cells_t = tuple(valid_cells)
        valid_spans_t = tuple(valid_spans)
        valid_metrics_t = tuple(valid_metrics)

        # Stage 2.1 (continued): Entity grounding & entity-number swap checks.
        violations.extend(
            _check_referenced_entities(
                prop.referenced_entities, valid_cells_t, valid_spans_t, ledger
            )
        )
        violations.extend(
            _check_expected_cell_labels(prop.expected_cell_labels, alias_map, ledger)
        )
        violations.extend(
            _check_inline_entity_swaps(expanded_prose, ledger, row_leaf_index)
        )

        # Stage 2.3: Prose anti-smuggling numeric scanner.
        smuggled_findings = scan_prose_for_smuggled_numbers(
            expanded_prose,
            ledger,
            cited_span_ids=valid_spans_t,
            cited_cell_ids=valid_cells_t,
        )
        for sf in smuggled_findings:
            violations.append(
                ViolationEvent(
                    violation_code="SMUGGLED_NUMBER",
                    offending_fragment=sf.fragment,
                    detail=f"Unbound numeric literal {sf.fragment!r} found in workpaper prose.",
                    smuggled=sf,
                    cited_span_ids=valid_spans_t,
                    cited_cell_ids=valid_cells_t,
                )
            )

        # Diagnosis & Sole-Writer Admission.
        if violations:
            traces = diagnose_claim(
                claim_id=prop.claim_id,
                turn_index=turn_index,
                violations=violations,
                ledger=ledger,
                alias_map=alias_map,
            )
            triggered = [tr for tr in traces if tr.repair_triggered]
            if triggered:
                all_repair_requests.extend(triggered)
                claims_needing_repair.append(prop.claim_id)

            admitted_or_withheld.append(
                WorkpaperClaim(
                    claim_id=prop.claim_id,
                    module=prop.module,
                    prose_template=expanded_prose,
                    cited_cell_ids=valid_cells_t,
                    cited_span_ids=valid_spans_t,
                    cited_metric_ids=valid_metrics_t,
                    trust_tier="UNVERIFIED_WITHHELD",
                    conflicts=(),
                    repair_traces=traces,
                )
            )
            continue

        # Stage 2.4: Cross-table conflict attachment (preserving both handles side-by-side).
        claim_conflicts = find_conflicts_for_claim(
            valid_cells_t, valid_metrics_t, evaluated_metrics, ledger_conflicts
        )

        trust_tier: TrustTier
        if claim_conflicts:
            trust_tier = "CONFLICT_FLAGGED"
        elif valid_metrics_t:
            trust_tier = "DERIVED_AST"
        else:
            trust_tier = "DETERMINISTIC_EXACT"

        admitted_or_withheld.append(
            WorkpaperClaim(
                claim_id=prop.claim_id,
                module=prop.module,
                prose_template=expanded_prose,
                cited_cell_ids=valid_cells_t,
                cited_span_ids=valid_spans_t,
                cited_metric_ids=valid_metrics_t,
                trust_tier=trust_tier,
                conflicts=claim_conflicts,
                repair_traces=(),
            )
        )

    return BookkeeperResult(
        claims=tuple(admitted_or_withheld),
        metrics=evaluated_metrics,
        ledger_conflicts=ledger_conflicts,
        repair_requests=tuple(all_repair_requests),
        claims_needing_repair=tuple(claims_needing_repair),
    )
