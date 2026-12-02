"""Artifact-only deterministic diagnose() and Backstop D_only repair policy.

Pure, zero-LLM, zero-I/O, zero-ground-truth diagnostic engine:
- Constructs structured ``RepairTrace`` objects strictly from failing claim fragments,
  Stage 2.1-2.3 violation records, and the immutable ``FilingLedger`` / ``HandleAliasMap``.
- Enforces the Backstop ``D_only`` invariant:
  ``repair_triggered = (deterministic_hint is not None and turn_index == 0)``.
- Implements Architecture Lock #3 (zero-LLM alias handling): ``UNGROUNDED_ENTITY`` emits
  a deterministic instruction to substitute the canonical term from the cited ``span_id`` /
  ``cell_id`` or cite the ``span_id`` defining the alias.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

from tieout.schemas import (
    FilingLedger,
    HandleAliasMap,
    RepairOutcome,
    RepairTrace,
    TypedCell,
    ViolationCode,
)
from tieout.verify.anti_smuggling import SmuggledNumberFinding
from tieout.verify.ast_eval import ASTViolation, parse_claimed_display

_MAX_RELATIVE_ROUNDING_ERR = Decimal("0.005")  # 0.5% cap prevents $2.0B matching $1,959M (2.05%)
_SHARP_MATH_DIVERGENCE_RATIO = Decimal("0.25")  # >25% divergence -> verify operands first!
_SHORT_HANDLE_RE = re.compile(r"^(c|s|m)[1-9][0-9]*$")

_DIR_NEG_KWS: tuple[str, ...] = (
    "decrease",
    "decline",
    "drop",
    "lower",
    "fall",
    "downside",
    "reduction",
)
_DIR_POS_KWS: tuple[str, ...] = (
    "increase",
    "rise",
    "higher",
    "gain",
    "upside",
    "expansion",
)

# Explicit cross-category blockers preventing Candidate-Cell Stuffing (e.g., EPS/receivables/tax/
# ROU assets/capex suggested for debt/revolver/interest/runway clauses).
_CROSS_CATEGORY_GATES: dict[str, tuple[str, ...]] = {
    "eps": (
        "earnings per share",
        "loss per share",
        "per share",
        "basic -",
        "diluted",
        "discontinued operations",
    ),
    "receivables": ("receivable", "receivables", "accounts receivable", "allowance"),
    "tax": (
        "income tax",
        "income taxes",
        "provision for income tax",
        "benefit for income tax",
        "benefit (provision) for income tax",
        "deferred tax",
    ),
    "rou": ("rou asset", "rou assets", "right-of-use", "right of use"),
    "capex": (
        "capital expenditure",
        "capital expenditures",
        "capex",
        "additions to property",
        "additions to oil and gas",
        "purchases of property",
    ),
    "inventory": ("inventory", "inventories"),
    "goodwill": ("goodwill", "intangible"),
    "dividends": ("dividend", "dividends", "distribution", "distributions", "repurchase"),
}

# Canonical financial domain concepts for semantic clause <-> TypedCell alignment.
_DOMAIN_CONCEPTS: dict[str, tuple[str, ...]] = {
    "revolver": (
        "revolver",
        "revolving",
        "credit facility",
        "credit agreement",
        "availability",
        "available",
        "undrawn",
        "borrowing capacity",
        "borrowing base",
        "letter of credit",
        "letters of credit",
        "delayed-draw",
        "delayed draw",
    ),
    "debt": (
        "debt",
        "note",
        "notes",
        "bond",
        "bonds",
        "borrowing",
        "borrowings",
        "principal",
        "maturit",
        "maturing",
        "tranche",
        "debenture",
        "term loan",
        "senior",
        "unsecured",
        "secured",
        "indenture",
        "schedule",
    ),
    "cash": ("cash", "liquidity", "equivalents", "marketable", "restricted"),
    "interest": ("interest", "coupon", "yield", "sofr", "libor", "spread", "rate"),
    "lease": ("lease", "leases", "rent", "rental"),
    "operating": (
        "ebitda",
        "operating income",
        "operating cash",
        "cash flow",
        "revenue",
        "revenues",
        "margin",
        "leverage",
        "coverage",
    ),
    "capex": (
        "capex",
        "capital expenditure",
        "capital expenditures",
        "additions to property",
        "additions to oil",
    ),
    "tax": ("tax", "taxes"),
    "receivables": ("receivable", "receivables"),
    "dividends": ("dividend", "dividends", "distribution", "distributions"),
}

_DIAG_STOPWORDS: frozenset[str] = frozenset(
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
        "totaled",
        "stood",
        "approximately",
        "million",
        "millions",
        "thousand",
        "thousands",
        "billion",
        "billions",
        "dollars",
        "usd",
        "item",
        "note",
        "footnote",
        "statement",
        "statements",
        "consolidated",
        "balance",
        "sheet",
        "reported",
        "company",
    }
)


@dataclass(frozen=True)
class ViolationEvent:
    """Unified verification violation handed from Stages 2.1-2.3 into ``diagnose_claim``."""

    violation_code: ViolationCode
    offending_fragment: str
    detail: str
    smuggled: SmuggledNumberFinding | None = None
    ast_violation: ASTViolation | None = None
    cited_span_ids: tuple[str, ...] = ()
    cited_cell_ids: tuple[str, ...] = ()
    candidate_refs: tuple[str, ...] = ()
    clause_context: str = ""


def _norm_diag(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip().lower()


def _diag_tokens(text: str) -> set[str]:
    return {
        t
        for t in re.findall(r"[a-z0-9]+", _norm_diag(text))
        if len(t) >= 3 and t not in _DIAG_STOPWORDS and not t.isdigit()
    }


def _extract_concepts(norm_text: str) -> set[str]:
    found: set[str] = set()
    for concept, keywords in _DOMAIN_CONCEPTS.items():
        if any(kw in norm_text for kw in keywords):
            found.add(concept)
    return found


def _has_directional_conflict(clause_norm: str, hdr_norm: str) -> bool:
    """Block opposite-direction sensitivity suggestions (e.g., '10% decline' vs 'Increase in Price')."""
    clause_neg = any(kw in clause_norm for kw in _DIR_NEG_KWS)
    clause_pos = any(kw in clause_norm for kw in _DIR_POS_KWS)
    hdr_neg = any(kw in hdr_norm for kw in _DIR_NEG_KWS)
    hdr_pos = any(kw in hdr_norm for kw in _DIR_POS_KWS)
    if clause_neg and not clause_pos and hdr_pos and not hdr_neg:
        return True
    return bool(clause_pos and not clause_neg and hdr_neg and not hdr_pos)


def _cell_semantically_aligned(cell: TypedCell, clause_context: str) -> bool:
    """Fail-closed semantic, directional, and cross-category guard against Candidate-Cell Stuffing."""
    if not clause_context.strip():
        return False

    clause_norm = _norm_diag(clause_context)
    row_norm = _norm_diag(" ".join(cell.row_header_path))
    hdr_norm = _norm_diag(" ".join((*cell.row_header_path, *cell.col_header_path)))

    # 1. Explicit cross-category blocker (blocks EPS/receivables/tax/ROU/capex/inventory/goodwill/
    #    dividends unless the surrounding prose clause itself explicitly discusses that category).
    for keywords in _CROSS_CATEGORY_GATES.values():
        cell_in_cat = any(kw in row_norm for kw in keywords)
        if cell_in_cat:
            clause_in_cat = any(kw in clause_norm for kw in keywords)
            if not clause_in_cat:
                return False

    # 2. Directional alignment guard (decline/decrease vs. increase/rise).
    if _has_directional_conflict(clause_norm, hdr_norm):
        return False

    # 3. Require positive financial domain or meaningful non-numeric content-token overlap.
    clause_concepts = _extract_concepts(clause_norm)
    cell_concepts = _extract_concepts(hdr_norm)
    if clause_concepts & cell_concepts:
        return True

    clause_toks = _diag_tokens(clause_norm)
    cell_toks = _diag_tokens(hdr_norm)
    return bool(clause_toks & cell_toks)


def _format_ref(canonical_id: str, alias_map: HandleAliasMap | None) -> str:
    if alias_map is not None and canonical_id in alias_map.canonical_to_short:
        return alias_map.canonical_to_short[canonical_id]
    return canonical_id


def _find_candidate_cells_for_smuggled(
    finding: SmuggledNumberFinding,
    ledger: FilingLedger,
    alias_map: HandleAliasMap | None,
    *,
    clause_context: str = "",
    max_candidates: int = 5,
) -> tuple[str, ...]:
    """Search ``FilingLedger.cells`` for unit- and semantically-aligned matches to a smuggled number."""
    if finding.parsed_decimal is None:
        return ()

    # Candidate-Cell Stuffing Guard: NEVER suggest monetary/percent/EPS cells for unitless bare
    # scalars like "1", "12", or "1.0" (e.g., Year 1, 12-month, 2.0 to 1.0).
    if finding.inferred_unit is None:
        return ()

    target_val = finding.parsed_decimal
    target_scale = finding.inferred_scale_exp
    target_scaled = target_val * (Decimal(10) ** target_scale)

    # Half-ULP tolerance at the smuggled fragment's displayed decimal precision.
    s_norm = format(target_val.normalize(), "f")
    places = len(s_norm.split(".", 1)[1]) if "." in s_norm else 0
    half_ulp = Decimal("0.5") * (Decimal(10) ** (-places))

    scored: list[tuple[int, str, str]] = []
    for cell in ledger.cells.values():
        if cell.unit != finding.inferred_unit:
            continue
        if not _cell_semantically_aligned(cell, clause_context):
            continue

        # Tier 0: Exact scaled value match (same sign).
        if cell.scaled_value == target_scaled:
            scored.append((0, cell.cell_id, _format_ref(cell.cell_id, alias_map)))
            continue

        # Tier 1: Exact magnitude match (e.g., accounting negative vs. prose magnitude).
        if abs(cell.scaled_value) == abs(target_scaled):
            scored.append((1, cell.cell_id, _format_ref(cell.cell_id, alias_map)))
            continue

        # Tier 2: Half-ULP display-rounded match bounded by strict <=0.5% relative error
        # (prevents "$2.0 billion" matching "$1,959M" which is 2.05% off).
        cell_at_target_scale = cell.scaled_value / (Decimal(10) ** target_scale)
        within_half_ulp = (
            abs(cell_at_target_scale - target_val) <= half_ulp
            or abs(abs(cell_at_target_scale) - abs(target_val)) <= half_ulp
        )
        if within_half_ulp and target_scaled != 0:
            rel_err = abs(abs(cell.scaled_value) - abs(target_scaled)) / abs(target_scaled)
            if rel_err <= _MAX_RELATIVE_ROUNDING_ERR:
                scored.append((2, cell.cell_id, _format_ref(cell.cell_id, alias_map)))
                continue

        # Tier 3: Exact raw unscaled decimal match when smuggled currency omitted scale suffix.
        if (
            target_scale == 0
            and finding.inferred_unit in ("USD", "EUR", "GBP")
            and (cell.decimal_value == target_val or abs(cell.decimal_value) == abs(target_val))
        ):
            scored.append((3, cell.cell_id, _format_ref(cell.cell_id, alias_map)))

    scored.sort(key=lambda item: (item[0], item[1]))
    seen: set[str] = set()
    out: list[str] = []
    for _, _, ref in scored:
        if ref not in seen:
            seen.add(ref)
            out.append(ref)
        if len(out) >= max_candidates:
            break
    return tuple(out)


def _build_hint_and_candidates(
    event: ViolationEvent,
    ledger: FilingLedger,
    alias_map: HandleAliasMap | None,
) -> tuple[str | None, tuple[str, ...]]:
    """Produce ``(deterministic_hint, candidate_refs)`` strictly from ledger artifacts."""
    code = event.violation_code

    if code == "SMUGGLED_NUMBER":
        if event.smuggled is None:
            return None, ()
        candidates = _find_candidate_cells_for_smuggled(
            event.smuggled,
            ledger,
            alias_map,
            clause_context=event.clause_context,
        )
        if not candidates:
            # Backstop D_only: zero unit- and semantically-aligned cells match -> withhold cleanly
            # rather than baiting candidate-cell stuffing with unrelated handles.
            return None, ()
        handle_list = ", ".join(f"[@{ref}]" for ref in candidates)
        hint = (
            f"Unbound numeric literal {event.offending_fragment!r} detected in prose. "
            f"Replace it with a bound ledger handle from candidate_refs: {handle_list}."
        )
        return hint, candidates

    if code in ("MATH_MISMATCH", "SCALE_MISMATCH"):
        av = event.ast_violation
        if av is None:
            return None, ()
        if av.ast_status == "CYCLE_ERROR":
            # Circular DAG definition has no single deterministic value correction.
            return None, ()
        if av.computed_decimal is None:
            return None, ()
        m_ref = _format_ref(av.metric_id, alias_map)
        if code == "SCALE_MISMATCH":
            hint = (
                f"Metric [{m_ref}] scale mismatch: exact computed value is "
                f"{av.computed_decimal} ({av.result_unit}), whereas claimed_display "
                f"{av.claimed_display!r} is off by a power of 10. Update claimed_display "
                f"to match the exact computed scale."
            )
            return hint, (m_ref,)

        # Guard against overwriting claimed_display when a huge divergence (>25%) signals a wrong operand handle!
        parsed_disp = parse_claimed_display(av.claimed_display or "")
        sharp_divergence = False
        if parsed_disp is not None:
            claimed_scaled = parsed_disp.scaled_value
            denom = max(abs(av.computed_decimal), abs(claimed_scaled))
            if denom > 0 and (av.computed_decimal * claimed_scaled >= 0):
                rel_div = abs(av.computed_decimal - claimed_scaled) / denom
                sharp_divergence = rel_div > _SHARP_MATH_DIVERGENCE_RATIO

        if sharp_divergence:
            hint = (
                f"Metric [{m_ref}] sharp math divergence (>25%): exact computed Decimal value is "
                f"{av.computed_decimal} ({av.result_unit}) vs. claimed_display {av.claimed_display!r}. "
                f"FIRST verify that every operand cell handle in operands[] points to the exact intended "
                f"line item and period in the FilingLedger—do NOT blindly overwrite claimed_display if "
                f"an operand handle is misbound; fix the operand handle or formula instead."
            )
            return hint, (m_ref,)

        hint = (
            f"Metric [{m_ref}] math mismatch: exact computed Decimal value is "
            f"{av.computed_decimal} ({av.result_unit}), which does not match "
            f"claimed_display {av.claimed_display!r} within half-ULP rounding. "
            f"Correct claimed_display or fix the formula/operands."
        )
        return hint, (m_ref,)

    if code == "ID_UNKNOWN":
        frag = event.offending_fragment
        if alias_map is not None:
            m_short = _SHORT_HANDLE_RE.match(frag)
            prefix = m_short.group(1) if m_short else None
            if prefix is not None:
                valid = [k for k in alias_map.short_to_canonical if k.startswith(prefix)]
                if valid:
                    hint = (
                        f"Handle {frag!r} does not exist in HandleAliasMap. "
                        f"Use a valid '{prefix}' handle (count={len(valid)}, e.g. {prefix}1..{prefix}{len(valid)})."
                    )
                    return hint, ()
        if ledger.cells or ledger.spans:
            hint = (
                f"Invalid or unknown reference {frag!r}. Cite only existing handles present "
                f"in the pinned FilingLedger / HandleAliasMap."
            )
            return hint, ()
        return None, ()

    if code == "UNGROUNDED_ENTITY":
        # Lock #3: Zero-LLM alias handling via deterministic D_only instruction.
        formatted_cands = tuple(_format_ref(r, alias_map) for r in event.candidate_refs)
        cited_spans_fmt = tuple(_format_ref(sid, alias_map) for sid in event.cited_span_ids)

        if formatted_cands:
            cands_str = ", ".join(f"[@{c}]" for c in formatted_cands[:5])
            hint = (
                f"Entity/label {event.offending_fragment!r} does not match the cited cell/span "
                f"canonical headers ({event.detail}). Rebind to a matching canonical handle "
                f"({cands_str}) or substitute the exact canonical term from the cited span/cell."
            )
            return hint, formatted_cands[:5]

        canonical_aliases = list(ledger.issuer_aliases[:3])
        if ledger.issuer_name and ledger.issuer_name not in canonical_aliases:
            canonical_aliases.insert(0, ledger.issuer_name)
        alias_hint = (
            f" Canonical issuer terms: {', '.join(repr(a) for a in canonical_aliases[:3])}."
            if canonical_aliases
            else ""
        )
        span_hint = (
            f" Cited span(s): {', '.join(f'[@{s}]' for s in cited_spans_fmt[:3])}."
            if cited_spans_fmt
            else ""
        )
        hint = (
            f"Ungrounded entity or alias {event.offending_fragment!r}: not found in cited "
            f"CanonicalSpan text, cited TypedCell headers, or issuer aliases. Substitute the "
            f"exact canonical term from the cited span_id or cite the span_id where the filing "
            f"defines this alias.{alias_hint}{span_hint}"
        )
        return hint, cited_spans_fmt[:5]

    if code == "MISSING_OPERAND":
        av = event.ast_violation
        if av is not None and av.missing_ref_id:
            hint = (
                f"DerivedMetricAST [{_format_ref(av.metric_id, alias_map)}] references missing or "
                f"unverified operand {av.missing_ref_id!r}. Replace with a valid handle from the "
                f"FilingLedger or verified upstream metric."
            )
            return hint, ()
        return None, ()

    if code == "UNIT_MISMATCH":
        av = event.ast_violation
        if av is not None:
            m_ref = _format_ref(av.metric_id, alias_map)
            hint = (
                f"Unit mismatch in metric [{m_ref}]: {av.detail} Align operand units and "
                f"result_unit ({av.result_unit})."
            )
            return hint, (m_ref,)
        return None, ()

    return None, ()


def diagnose_claim(
    *,
    claim_id: str,
    turn_index: Literal[0, 1],
    violations: Sequence[ViolationEvent],
    ledger: FilingLedger,
    alias_map: HandleAliasMap | None = None,
) -> tuple[RepairTrace, ...]:
    """Build artifact-only ``RepairTrace`` records enforcing the Backstop ``D_only`` invariant."""
    traces: list[RepairTrace] = []
    for idx, event in enumerate(violations, start=1):
        hint, cand_refs = _build_hint_and_candidates(event, ledger, alias_map)
        repair_triggered = hint is not None and turn_index == 0
        outcome: RepairOutcome | None
        if repair_triggered:
            outcome = None
        elif turn_index == 1:
            outcome = "STILL_FAILED"
        else:
            outcome = "WITHHELD"

        traces.append(
            RepairTrace(
                trace_id=f"rt:{claim_id}:t{turn_index}:{idx:02d}",
                turn_index=turn_index,
                target_claim_id=claim_id,
                violation_code=event.violation_code,
                offending_fragment=event.offending_fragment or "<empty>",
                deterministic_hint=hint,
                candidate_refs=cand_refs,
                repair_triggered=repair_triggered,
                post_repair_outcome=outcome,
            )
        )
    return tuple(traces)
