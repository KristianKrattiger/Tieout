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


def _singularize_token(token: str) -> str:
    """Lightweight deterministic singularization for financial nouns (interests -> interest, liabilities -> liability)."""
    if len(token) > 4 and token.endswith("ies"):
        return f"{token[:-3]}y"
    if len(token) > 4 and token.endswith(("ses", "xes", "zes", "ches", "shes")):
        return token[:-2]
    if len(token) > 3 and token.endswith("s") and not token.endswith(("ss", "us", "is")):
        return token[:-1]
    return token


def _content_tokens(text: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9]+", _norm(text))
    return {
        _singularize_token(t)
        for t in tokens
        if len(t) >= 3 and t not in _STOPWORDS and not t.isdigit()
    }


def _norm_singular_phrase(text: str) -> str:
    return " ".join(_singularize_token(t) for t in re.findall(r"[a-z0-9]+", _norm(text)))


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
    """Index normalized distinctive multi-word row leaf labels -> canonical ``cell_id``s."""
    issuer_text = _norm(" ".join((ledger.issuer_name, *ledger.issuer_aliases)))
    index: dict[str, list[str]] = {}
    for cid, cell in ledger.cells.items():
        if not cell.row_header_path:
            continue
        leaf = _norm(cell.row_header_path[-1])
        if leaf.startswith("total / subtotal (unlabeled row"):
            continue
        tokens = _content_tokens(leaf)
        # Index only distinctive multi-token financial line items (never single generic words
        # like "budget" that collide with issuer names such as "Avis Budget").
        if len(tokens) >= 2 and leaf not in issuer_text:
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


# Semantic role rules for DerivedMetricAST CELL operands: maps role -> (var_name cues, required cell cues, forbidden cell/XBRL cues).
_OPERAND_ROLE_RULES: tuple[tuple[str, tuple[str, ...], tuple[str, ...], tuple[str, ...]], ...] = (
    (
        "revolver_availability",
        ("revolver", "revolving", "avail", "undrawn", "borrowing_base", "borrowing_capacity", "unused_commit", "credit_avail"),
        ("revolver", "revolving", "credit facilit", "credit agreement", "availab", "undrawn", "unused", "commitment", "borrowing base", "capacity", "letter of credit", "letters of credit"),
        ("us-gaap:liabilities", "total liabilities", "us-gaap:assets", "total assets", "stockholders", "shareholders", "receivable", "revenue", "income tax", "earnings per share", "capital expenditure"),
    ),
    (
        "cash",
        ("cash", "unrestricted_cash", "cash_equiv", "marketable"),
        ("cash", "equivalent", "marketable", "liquidity", "short-term investment"),
        ("us-gaap:liabilities", "total liabilities", "us-gaap:assets", "total assets", "long-term debt", "senior notes", "interest expense", "receivable", "capital expenditure", "income tax", "operating activities"),
    ),
    (
        "debt",
        ("debt", "notes", "bond", "loan", "borrowing", "principal", "maturit", "tranche", "senior", "secured", "unsecured", "lease_liab"),
        ("debt", "note", "bond", "loan", "borrowing", "principal", "maturit", "credit", "lease", "obligation", "debenture", "payable", "financing", "202", "203", "thereafter", "total"),
        ("us-gaap:liabilities", "total liabilities", "us-gaap:assets", "total assets", "cash and cash equivalents", "us-gaap:cashandcashequivalents", "revenue", "operating income", "capital expenditure", "receivable", "earnings per share", "stockholders"),
    ),
    (
        "ebitda_income",
        ("ebitda", "ebit", "operating_income", "op_inc", "revenue", "sales", "net_income", "depreciation", "amortization"),
        ("ebitda", "operating", "income", "revenue", "sales", "earnings", "loss", "profit", "depreciation", "amortization", "margin", "ebit"),
        ("us-gaap:liabilities", "total liabilities", "us-gaap:assets", "total assets", "cash and cash equivalents", "long-term debt", "stockholders"),
    ),
    (
        "interest",
        ("interest", "int_exp", "coupon"),
        ("interest", "coupon", "financing", "rate", "borrowing cost"),
        ("us-gaap:liabilities", "total liabilities", "us-gaap:assets", "total assets", "cash and cash equivalents", "rou asset", "right-of-use", "income tax", "capital expenditure", "receivable"),
    ),
    (
        "cash_flow",
        ("ocf", "cfo", "operating_cash", "fcf", "capex", "capital_exp"),
        ("operating", "cash flow", "activities", "property", "equipment", "capex", "capital expenditure", "additions", "investing", "purchases of"),
        ("us-gaap:liabilities", "total liabilities", "us-gaap:assets", "total assets", "long-term debt", "senior notes"),
    ),
    (
        "working_capital_item",
        ("current_asset", "current_liab", "working_cap"),
        ("current", "working capital"),
        ("long-term debt", "noncurrent", "operating activities", "investing activities", "revenue"),
    ),
)

# High-level metric domain families for inline [@metric:...] prose-vs-label alignment.
_METRIC_DOMAIN_CUES: dict[str, tuple[str, ...]] = {
    "working_capital": ("working capital", "current ratio", "current assets", "current liabilities"),
    "cash_flow": ("free cash flow", "fcf", "operating cash flow", "ocf", "capex", "capital expenditure"),
    "debt_maturity": (
        "debt",
        "maturity",
        "maturities",
        "maturing",
        "principal",
        "borrowing",
        "notes",
        "term loan",
        "lease liability",
        "lease obligation",
    ),
    "liquidity": ("liquidity", "revolver", "availability", "unrestricted cash", "cash and cash equivalents", "runway"),
    "leverage": ("leverage", "debt to ebitda", "debt/ebitda"),
    "coverage": ("interest coverage", "coverage ratio", "fixed charge coverage"),
    "interest": ("interest expense", "cash interest", "interest cost"),
    "ebitda": ("ebitda", "operating income", "ebit"),
}


def _match_operand_role(var_name: str) -> tuple[str, tuple[str, ...], tuple[str, ...]] | None:
    v_low = var_name.strip().lower()
    # Skip cash_flow variables ("operating_cash_flow") from matching balance-sheet "cash" role.
    if any(kw in v_low for kw in ("ocf", "cfo", "operating_cash", "cash_flow", "fcf", "capex", "capital_exp")):
        for role, _, req, forb in _OPERAND_ROLE_RULES:
            if role == "cash_flow":
                return role, req, forb
    for role, cues, req, forb in _OPERAND_ROLE_RULES:
        if any(cue in v_low for cue in cues):
            return role, req, forb
    return None


def _check_metric_operand_alignment(
    cited_metric_ids: tuple[str, ...],
    evaluated_metrics: dict[str, DerivedMetricAST],
    ledger: FilingLedger,
) -> list[ViolationEvent]:
    """Verify every DerivedMetricAST CELL operand's semantic role matches its bound TypedCell."""
    violations: list[ViolationEvent] = []
    visited: set[str] = set()
    stack = list(cited_metric_ids)

    while stack:
        mid = stack.pop()
        if mid in visited:
            continue
        visited.add(mid)
        metric = evaluated_metrics.get(mid)
        if metric is None:
            continue

        for var_name, op in metric.operands.items():
            if op.ref_type == "METRIC":
                stack.append(op.ref_id)
                continue
            cell = ledger.cells.get(op.ref_id)
            if cell is None:
                continue

            role_info = _match_operand_role(var_name)
            if role_info is None:
                continue
            role, req_cues, forb_cues = role_info

            cell_meta = _norm(
                " ".join(
                    (
                        *cell.row_header_path,
                        *cell.col_header_path,
                        cell.xbrl_tag or "",
                    )
                )
            )
            tag_low = (cell.xbrl_tag or "").lower()
            leaf_low = _norm(cell.row_header_path[-1]) if cell.row_header_path else ""

            hit_forbidden = any(
                (fc in tag_low if fc.startswith("us-gaap:") else fc in cell_meta)
                for fc in forb_cues
            )
            # Allow generic us-gaap:Liabilities ONLY if the operand explicitly asked for total liabilities.
            if hit_forbidden and "total_liab" in var_name.lower() and "liabilit" in leaf_low:
                hit_forbidden = False

            has_required = any(rc in cell_meta for rc in req_cues)
            if hit_forbidden or not has_required:
                violations.append(
                    ViolationEvent(
                        violation_code="UNGROUNDED_ENTITY",
                        offending_fragment=f"{var_name} -> {op.ref_id}",
                        detail=(
                            f"AST operand semantic mismatch in {mid} ({metric.label!r}): "
                            f"operand {var_name!r} (role={role}) is bound to {op.ref_id} "
                            f"({cell.row_header_path[-1]!r}, xbrl={cell.xbrl_tag!r})."
                        ),
                        cited_cell_ids=(op.ref_id,),
                    )
                )
    return violations


def _metric_domains(text: str) -> set[str]:
    norm_t = _norm(text)
    out: set[str] = set()
    for dom, cues in _METRIC_DOMAIN_CUES.items():
        if any(c in norm_t for c in cues):
            out.add(dom)
    return out


def _metric_semantic_profile(
    metric: DerivedMetricAST,
    evaluated_metrics: dict[str, DerivedMetricAST],
    ledger: FilingLedger,
) -> set[str]:
    parts: list[str] = [metric.label]
    visited: set[str] = set()
    stack = [metric.metric_id]
    while stack:
        mid = stack.pop()
        if mid in visited:
            continue
        visited.add(mid)
        m = evaluated_metrics.get(mid)
        if m is None:
            continue
        parts.append(m.label)
        for vname, op in m.operands.items():
            parts.append(vname.replace("_", " "))
            if op.ref_type == "METRIC":
                stack.append(op.ref_id)
            else:
                cell = ledger.cells.get(op.ref_id)
                if cell is not None and cell.row_header_path:
                    parts.append(cell.row_header_path[-1])
    return _metric_domains(" ".join(parts))


def _check_inline_entity_swaps(
    expanded_prose: str,
    ledger: FilingLedger,
    row_leaf_index: dict[str, tuple[str, ...]],
    *,
    evaluated_metrics: dict[str, DerivedMetricAST] | None = None,
) -> list[ViolationEvent]:
    """Detect deterministic entity-number swaps on inline ``[@cell:...]`` and ``[@metric:...]`` handles."""
    violations: list[ViolationEvent] = []
    prev_handle_end = 0
    prev_cell_tokens: set[str] = set()

    for m in _INLINE_CANONICAL_RE.finditer(expanded_prose):
        window_start = max(prev_handle_end, m.start() - 120)
        prefix_raw = expanded_prose[window_start : m.start()]
        prev_handle_end = m.end()

        kind = m.group(1)
        if kind == "metric" and evaluated_metrics is not None:
            prev_cell_tokens = set()
            mid = m.group(2)
            metric = evaluated_metrics.get(mid)
            if metric is None:
                continue
            # Inspect immediate clause; for comparative constructions ("compared to [@m7]",
            # "versus [@m7]"), also include the sentence subject before the first handle.
            local_clause = re.split(r"[.;:\n]", prefix_raw)[-1]
            local_doms = _metric_domains(local_clause)
            if not local_doms and re.search(
                r"\b(?:compared\s+(?:to|with)|versus|vs\.?|down\s+from|up\s+from|from)\b",
                local_clause,
                re.IGNORECASE,
            ):
                sent_prefix = re.split(r"[.!\n]", expanded_prose[: m.start()])[-1]
                first_handle = _INLINE_CANONICAL_RE.search(sent_prefix)
                subj = sent_prefix[: first_handle.start()] if first_handle else sent_prefix
                local_doms = _metric_domains(subj)

            if local_doms:
                m_doms = _metric_semantic_profile(metric, evaluated_metrics, ledger)
                # Compatibility exceptions: liquidity metrics naturally combine cash + revolver,
                # leverage combines debt + ebitda, coverage combines ebitda + interest.
                compatible = bool(local_doms & m_doms)
                if not compatible and "liquidity" in local_doms and ("cash_flow" in m_doms or "working_capital" in m_doms):
                    compatible = False
                if not compatible and "leverage" in local_doms and ({"debt_maturity", "ebitda"} <= m_doms):
                    compatible = True
                if not compatible and "coverage" in local_doms and ({"interest", "ebitda"} <= m_doms):
                    compatible = True

                if not compatible:
                    violations.append(
                        ViolationEvent(
                            violation_code="UNGROUNDED_ENTITY",
                            offending_fragment=f"{mid} ({metric.label})",
                            detail=(
                                f"Inline metric label mismatch: prose clause refers to "
                                f"{sorted(local_doms)}, but bound metric {mid} is labeled "
                                f"{metric.label!r} (domains={sorted(m_doms)})."
                            ),
                        )
                    )
            continue

        if kind != "cell":
            prev_cell_tokens = set()
            continue
        cid = m.group(2)
        cell = ledger.cells.get(cid)
        if cell is None:
            prev_cell_tokens = set()
            continue

        prior_tokens = prev_cell_tokens
        cell_hdr_text = _norm(" ".join((*cell.row_header_path, *cell.col_header_path)))
        cell_tokens = _content_tokens(cell_hdr_text)
        prev_cell_tokens = cell_tokens

        # Isolate immediate clause preceding this cell handle (bounded by prior handle + sentence break).
        clause = re.split(r"[.;:\n]", prefix_raw)[-1]
        clause_norm = _norm(clause)
        clause_sing = _norm_singular_phrase(clause)

        # (a) Explicit maturity/fiscal year mismatch in local sub-clause vs. bound cell period.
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

        # Skip unlabeled total rows for cross-cell leaf swap (no descriptive row leaf to compare).
        if cell.row_header_path[-1].lower().startswith("total / subtotal (unlabeled row"):
            continue

        # (b) Cross-cell header-swap guard: local clause explicitly names a distinct line item
        #     that exists in FilingLedger while sharing zero singularized content words with
        #     the bound cell AND NOT merely post-modifying the immediately preceding cell handle
        #     (e.g., "[@c_cash] in cash on hand, [@c_rev] available under Revolver").
        swap_segment = re.split(
            r"[.;:,\n]|\b(?:including|while|versus|vs\.?|followed\s+by|compared\s+to)\b",
            prefix_raw,
            flags=re.IGNORECASE,
        )[-1]
        swap_seg_norm = _norm(swap_segment)
        swap_seg_sing = _norm_singular_phrase(swap_segment)

        best_swap: tuple[int, str, tuple[str, ...]] | None = None
        for other_leaf, other_cids in row_leaf_index.items():
            if cid in other_cids:
                continue
            other_sing = _norm_singular_phrase(other_leaf)
            in_local_seg = other_leaf in swap_seg_norm or (
                bool(other_sing) and other_sing in swap_seg_sing
            )
            if not in_local_seg:
                continue
            other_tokens = _content_tokens(other_leaf)
            if not other_tokens:
                continue
            # If the phrase matches the bound cell (under singular/plural normalization), it is NOT a swap.
            if other_tokens & cell_tokens:
                continue
            # If the phrase sits immediately after a preceding cell handle and matches THAT handle's
            # header (post-modifier like "[@c1] in cash on hand and [@c2]"), skip it!
            if prior_tokens and (other_tokens & prior_tokens) and (
                other_leaf in clause_norm or other_sing in clause_sing
            ):
                continue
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
    grounding_sing_corpus = "\n".join(_norm_singular_phrase(p) for p in grounding_parts)

    violations: list[ViolationEvent] = []
    for entity in referenced_entities:
        needle = _norm(entity)
        needle_sing = _norm_singular_phrase(entity)
        if not needle:
            continue
        if needle not in grounding_corpus and (not needle_sing or needle_sing not in grounding_sing_corpus):
            # Check if any uncited span in FilingLedger defines or mentions this entity so we can suggest it!
            defining_spans = tuple(
                sid
                for sid, span in sorted(ledger.spans.items())
                if needle in _norm(span.canonical_text)
                or (bool(needle_sing) and needle_sing in _norm_singular_phrase(span.canonical_text))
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
            _check_metric_operand_alignment(valid_metrics_t, evaluated_metrics, ledger)
        )
        violations.extend(
            _check_inline_entity_swaps(
                expanded_prose,
                ledger,
                row_leaf_index,
                evaluated_metrics=evaluated_metrics,
            )
        )

        # Stage 2.3: Prose anti-smuggling numeric scanner.
        smuggled_findings = scan_prose_for_smuggled_numbers(
            expanded_prose,
            ledger,
            cited_span_ids=valid_spans_t,
            cited_cell_ids=valid_cells_t,
        )
        for sf in smuggled_findings:
            # Extract local prose clause around the smuggled fragment for semantic candidate alignment.
            left_ctx = expanded_prose[max(0, sf.char_start - 100) : sf.char_start]
            right_ctx = expanded_prose[sf.char_end : min(len(expanded_prose), sf.char_end + 80)]
            left_clause = re.split(r"[.;:\n]", left_ctx)[-1]
            right_clause = re.split(r"[.;:\n]", right_ctx)[0]
            local_clause = f"{left_clause}{sf.fragment}{right_clause}".strip()
            violations.append(
                ViolationEvent(
                    violation_code="SMUGGLED_NUMBER",
                    offending_fragment=sf.fragment,
                    detail=f"Unbound numeric literal {sf.fragment!r} found in workpaper prose.",
                    smuggled=sf,
                    cited_span_ids=valid_spans_t,
                    cited_cell_ids=valid_cells_t,
                    clause_context=local_clause,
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
        elif valid_cells_t:
            trust_tier = "DETERMINISTIC_EXACT"
        else:
            trust_tier = "SPAN_QUOTED"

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
