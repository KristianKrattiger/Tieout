"""Stage 2.4: Deterministic Cross-Table Conflict Detector.

Pure, zero-LLM, zero-I/O comparator for semantically linked balances inside a
single pinned 10-K ``FilingLedger``:
1. Balance Sheet total debt carrying value vs. Debt Footnote aggregate principal face value
   (``FACE_VS_CARRYING``).
2. Balance Sheet unrestricted Cash & cash equivalents vs. Cash Flow / Note Cash +
   Restricted Cash totals (``RESTRICTED_VS_UNRESTRICTED_CASH``).

Materiality bar (exact Decimal): discrepancy must exceed **both** ``> 1%`` of the larger
balance AND ``> $1,000,000`` (``$1M``). Both handles are preserved side-by-side so claims
receive ``CONFLICT_FLAGGED`` rather than silently selecting one surface.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal

from tieout.schemas import (
    ClaimConflict,
    ConflictType,
    DerivedMetricAST,
    FilingLedger,
    TypedCell,
)

MATERIALITY_MIN_ABS_USD = Decimal(1_000_000)  # > $1M
MATERIALITY_MIN_REL_PCT = Decimal(1)  # > 1%

_TOTAL_DEBT_XBRL_TAGS: frozenset[str] = frozenset(
    {
        "us-gaap:LongTermDebt",
        "us-gaap:LongTermDebtNoncurrent",
        "us-gaap:LongTermDebtAndCapitalLeaseObligations",
        "us-gaap:DebtAndCapitalLeaseObligations",
        "us-gaap:LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities",
    }
)
_CURRENT_DEBT_XBRL_TAGS: frozenset[str] = frozenset(
    {
        "us-gaap:LongTermDebtCurrent",
        "us-gaap:DebtCurrent",
        "us-gaap:ShortTermBorrowings",
        "us-gaap:LongTermDebtAndCapitalLeaseObligationsCurrent",
    }
)
_UNRESTRICTED_CASH_XBRL_TAGS: frozenset[str] = frozenset(
    {
        "us-gaap:CashAndCashEquivalentsAtCarryingValue",
        "us-gaap:Cash",
    }
)
_TOTAL_RESTRICTED_CASH_XBRL_TAGS: frozenset[str] = frozenset(
    {
        "us-gaap:CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
        "us-gaap:CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsIncludingDisposalGroupAndDiscontinuedOperations",
    }
)
_STANDALONE_RESTRICTED_CASH_XBRL_TAGS: frozenset[str] = frozenset(
    {
        "us-gaap:RestrictedCash",
        "us-gaap:RestrictedCashCurrent",
        "us-gaap:RestrictedCashNoncurrent",
        "us-gaap:RestrictedCashAndCashEquivalents",
        "us-gaap:RestrictedCashAndCashEquivalentsAtCarryingValue",
        "us-gaap:RestrictedCashAndCashEquivalentsNoncurrent",
    }
)

_YEAR_RE = re.compile(r"\b(20\d{2})\b")


@dataclass(frozen=True)
class LedgerConflictPair:
    """Material cross-table discrepancy between two surfaces inside one ``FilingLedger``."""

    conflict_type: ConflictType
    surface_a_cell_ids: tuple[str, ...]
    surface_b_cell_ids: tuple[str, ...]
    value_a: Decimal
    value_b: Decimal
    abs_diff: Decimal
    rel_diff_pct: Decimal
    label_a: str
    label_b: str

    def summary_for(self, *, citing_surface: str) -> str:
        val_a_m = (self.value_a / Decimal(1_000_000)).quantize(Decimal("0.1"))
        val_b_m = (self.value_b / Decimal(1_000_000)).quantize(Decimal("0.1"))
        diff_m = (self.abs_diff / Decimal(1_000_000)).quantize(Decimal("0.1"))
        pct = self.rel_diff_pct.quantize(Decimal("0.01"))
        if citing_surface == "A":
            return (
                f"{self.label_a} (${val_a_m}M) differs from {self.label_b} "
                f"(${val_b_m}M) by ${diff_m}M ({pct}%)."
            )
        return (
            f"{self.label_b} (${val_b_m}M) differs from {self.label_a} "
            f"(${val_a_m}M) by ${diff_m}M ({pct}%)."
        )


def is_material_discrepancy(val_a: Decimal, val_b: Decimal) -> tuple[bool, Decimal, Decimal]:
    """Return ``(is_material, abs_diff, rel_diff_pct)`` under strict ``>1%`` and ``>$1M`` bar."""
    abs_diff = abs(val_a - val_b)
    denom = max(abs(val_a), abs(val_b))
    if denom == 0:
        return False, Decimal(0), Decimal(0)
    rel_pct = (abs_diff * Decimal(100)) / denom
    is_mat = abs_diff > MATERIALITY_MIN_ABS_USD and rel_pct > MATERIALITY_MIN_REL_PCT
    return is_mat, abs_diff, rel_pct


def _latest_period_year(ledger: FilingLedger) -> str | None:
    years: list[str] = []
    for f in ledger.filings.values():
        if f.period_end is not None:
            years.append(str(f.period_end.year))
        else:
            years.append(str(f.filing_date.year))
    return max(years) if years else None


def _cell_period_year(cell: TypedCell) -> str | None:
    if cell.period_end:
        m = _YEAR_RE.search(cell.period_end)
        if m:
            return m.group(1)
    for h in cell.col_header_path:
        m = _YEAR_RE.search(h)
        if m:
            return m.group(1)
    return None


def _is_balance_sheet_cell(cell: TypedCell) -> bool:
    row_low = " ".join(cell.row_header_path).lower()
    if cell.extraction_source == "IXBRL" and (
        "balance sheet" in row_low or cell.table_id.upper().startswith("BS")
    ):
        return True
    return "balance sheet" in row_low


def _is_debt_footnote_cell(cell: TypedCell) -> bool:
    row_low = " ".join(cell.row_header_path).lower()
    return cell.extraction_source == "HTML_TABLE_PARSER" and any(
        kw in row_low for kw in ("debt", "borrowing", "senior note", "maturit", "credit facilit")
    )


def _find_bs_carrying_debt(
    ledger: FilingLedger,
    target_year: str | None,
) -> tuple[tuple[TypedCell, ...], Decimal] | None:
    """Locate latest-period Balance Sheet total debt carrying value (single total or current + LT)."""
    bs_usd = [
        c
        for c in ledger.cells.values()
        if c.unit == "USD"
        and c.decimal_value > 0
        and _is_balance_sheet_cell(c)
        and (target_year is None or _cell_period_year(c) == target_year)
    ]
    if not bs_usd:
        return None

    # Prefer explicit "Total debt" / "Total long-term debt" carrying cell if present.
    total_candidates: list[TypedCell] = []
    lt_candidates: list[TypedCell] = []
    curr_candidates: list[TypedCell] = []

    for c in bs_usd:
        leaf = c.row_header_path[-1].lower()
        tag = c.xbrl_tag or ""
        if any(excl in leaf for excl in ("interest", "issuance", "lease", "deferred", "fair value")) and (
            "debt and capital lease" not in leaf and "debt and finance lease" not in leaf
        ):
            continue
        if re.search(r"\btotal\s+(?:long[- ]term\s+)?debt\b", leaf) or tag in (
            "us-gaap:LongTermDebt",
            "us-gaap:LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities",
            "us-gaap:DebtAndCapitalLeaseObligations",
        ):
            total_candidates.append(c)
        elif (
            tag in _CURRENT_DEBT_XBRL_TAGS
            or re.search(r"\b(?:current\s+(?:portion|maturities)\s+of\s+long[- ]term\s+debt|short[- ]term\s+debt)\b", leaf)
        ):
            curr_candidates.append(c)
        elif (
            tag in _TOTAL_DEBT_XBRL_TAGS
            or re.search(r"\blong[- ]term\s+debt\b", leaf)
        ):
            lt_candidates.append(c)

    if total_candidates:
        best = max(total_candidates, key=lambda x: x.scaled_value)
        return (best,), best.scaled_value

    if lt_candidates:
        best_lt = max(lt_candidates, key=lambda x: x.scaled_value)
        if curr_candidates:
            best_cur = max(curr_candidates, key=lambda x: x.scaled_value)
            if best_cur.cell_id != best_lt.cell_id:
                return (best_cur, best_lt), best_cur.scaled_value + best_lt.scaled_value
        return (best_lt,), best_lt.scaled_value

    return None


def _find_footnote_face_debt(
    ledger: FilingLedger,
    target_year: str | None,
) -> tuple[TypedCell, Decimal] | None:
    """Locate Debt Footnote aggregate principal / face value total."""
    candidates: list[tuple[int, TypedCell]] = []
    for c in ledger.cells.values():
        if c.unit != "USD" or c.decimal_value <= 0:
            continue
        if not _is_debt_footnote_cell(c):
            continue
        leaf = c.row_header_path[-1].lower()
        col_low = " ".join(c.col_header_path).lower()
        if any(
            excl in leaf
            for excl in ("carrying", "net of", "less:", "unamortized", "discount", "interest", "lease")
        ):
            continue
        if any(excl in col_low for excl in ("carrying", "fair value")):
            continue

        yr = _cell_period_year(c)
        is_target_period = (
            (c.period_type == "MATURITY_BUCKET" and c.period_end == "TOTAL")
            or (target_year is not None and yr == target_year)
            or (target_year is None)
        )
        if not is_target_period:
            continue

        is_total_row = (
            leaf.startswith("total")
            or "total principal" in leaf
            or "aggregate principal" in leaf
            or "face value" in leaf
        )
        is_principal_col = any(kw in col_low for kw in ("principal", "face", "total"))
        if not is_total_row:
            continue

        # Score specificity: explicit principal/face total > generic total debt/maturities total.
        score = 0
        if "principal" in leaf or "face" in leaf:
            score += 3
        if is_principal_col:
            score += 2
        if "debt" in leaf or "borrowing" in leaf or "maturit" in leaf:
            score += 1
        if score >= 2:
            candidates.append((score, c))

    if not candidates:
        return None
    candidates.sort(key=lambda item: (item[0], item[1].scaled_value), reverse=True)
    best = candidates[0][1]
    return best, best.scaled_value


_CASH_FLOW_EXCLUDE_KWS: tuple[str, ...] = (
    "beginning",
    "start of",
    "increase",
    "decrease",
    "change",
    "effect of exchange",
    "foreign currency",
    "supplemental",
    "reconciliation",
)


def _find_cash_vs_restricted_pair(
    ledger: FilingLedger,
    target_year: str | None,
) -> LedgerConflictPair | None:
    """Compare same-date INSTANT ending unrestricted cash vs. ending cash + restricted cash."""
    unres_by_date: dict[str, list[TypedCell]] = {}
    total_by_date: dict[str, list[TypedCell]] = {}

    for c in ledger.cells.values():
        if c.unit != "USD" or c.decimal_value <= 0:
            continue
        if c.period_type != "INSTANT" or not c.period_end:
            continue
        if target_year is not None and _cell_period_year(c) != target_year:
            continue

        full_row_low = " ".join(c.row_header_path).lower()
        leaf = c.row_header_path[-1].lower()
        if any(excl in full_row_low for excl in _CASH_FLOW_EXCLUDE_KWS):
            continue
        tag = c.xbrl_tag or ""

        if tag in _STANDALONE_RESTRICTED_CASH_XBRL_TAGS:
            continue

        is_combined_restricted_cash = tag in _TOTAL_RESTRICTED_CASH_XBRL_TAGS or (
            "cash" in leaf
            and "restricted" in leaf
            and (
                ("equivalents" in leaf and not leaf.strip().startswith("restricted cash"))
                or "total cash" in leaf
                or "cash and restricted" in leaf
                or "cash, cash equivalents" in leaf
            )
        )
        if is_combined_restricted_cash:
            total_by_date.setdefault(c.period_end, []).append(c)
        elif tag in _UNRESTRICTED_CASH_XBRL_TAGS or (
            "cash and cash equivalents" in leaf and "restricted" not in leaf
        ):
            unres_by_date.setdefault(c.period_end, []).append(c)

    common_dates = sorted(set(unres_by_date.keys()) & set(total_by_date.keys()), reverse=True)
    for period_dt in common_dates:
        best_unres = max(unres_by_date[period_dt], key=lambda x: x.scaled_value)
        best_total = max(total_by_date[period_dt], key=lambda x: x.scaled_value)
        if best_unres.cell_id == best_total.cell_id:
            continue
        is_mat, abs_diff, rel_pct = is_material_discrepancy(
            best_unres.scaled_value, best_total.scaled_value
        )
        if is_mat:
            return LedgerConflictPair(
                conflict_type="RESTRICTED_VS_UNRESTRICTED_CASH",
                surface_a_cell_ids=(best_unres.cell_id,),
                surface_b_cell_ids=(best_total.cell_id,),
                value_a=best_unres.scaled_value,
                value_b=best_total.scaled_value,
                abs_diff=abs_diff,
                rel_diff_pct=rel_pct,
                label_a=f"Unrestricted Cash ({best_unres.row_header_path[-1]}, {period_dt})",
                label_b=f"Total Cash & Restricted Cash ({best_total.row_header_path[-1]}, {period_dt})",
            )

    return None


def detect_ledger_conflicts(ledger: FilingLedger) -> tuple[LedgerConflictPair, ...]:
    """Detect all material cross-table discrepancies inside a pinned ``FilingLedger``."""
    target_year = _latest_period_year(ledger)
    conflicts: list[LedgerConflictPair] = []

    # 1. Balance Sheet Carrying Debt vs. Debt Footnote Aggregate Principal Face Value.
    bs_debt = _find_bs_carrying_debt(ledger, target_year)
    fn_debt = _find_footnote_face_debt(ledger, target_year)
    if bs_debt is not None and fn_debt is not None:
        bs_cells, bs_val = bs_debt
        fn_cell, fn_val = fn_debt
        if fn_cell.cell_id not in {c.cell_id for c in bs_cells}:
            is_mat, abs_diff, rel_pct = is_material_discrepancy(bs_val, fn_val)
            if is_mat:
                conflicts.append(
                    LedgerConflictPair(
                        conflict_type="FACE_VS_CARRYING",
                        surface_a_cell_ids=tuple(c.cell_id for c in bs_cells),
                        surface_b_cell_ids=(fn_cell.cell_id,),
                        value_a=bs_val,
                        value_b=fn_val,
                        abs_diff=abs_diff,
                        rel_diff_pct=rel_pct,
                        label_a="Balance Sheet Debt Carrying Value",
                        label_b="Debt Note Aggregate Principal Face Value",
                    )
                )

    # 2. Unrestricted Cash & Cash Equivalents vs. Cash + Restricted Cash Total.
    cash_conflict = _find_cash_vs_restricted_pair(ledger, target_year)
    if cash_conflict is not None:
        conflicts.append(cash_conflict)

    return tuple(conflicts)


def _collect_claim_cell_footprint(
    cited_cell_ids: tuple[str, ...],
    cited_metric_ids: tuple[str, ...],
    metrics_by_id: dict[str, DerivedMetricAST],
) -> set[str]:
    """Expand direct cell citations + transitive cell operands of cited metrics."""
    cells: set[str] = set(cited_cell_ids)
    visited_metrics: set[str] = set()
    stack = list(cited_metric_ids)
    while stack:
        mid = stack.pop()
        if mid in visited_metrics:
            continue
        visited_metrics.add(mid)
        metric = metrics_by_id.get(mid)
        if metric is None:
            continue
        for op in metric.operands.values():
            if op.ref_type == "CELL":
                cells.add(op.ref_id)
            elif op.ref_type == "METRIC":
                stack.append(op.ref_id)
    return cells


def find_conflicts_for_claim(
    cited_cell_ids: tuple[str, ...],
    cited_metric_ids: tuple[str, ...],
    metrics_by_id: dict[str, DerivedMetricAST],
    ledger_conflicts: tuple[LedgerConflictPair, ...],
) -> tuple[ClaimConflict, ...]:
    """Attach side-by-side ``ClaimConflict`` records for any claim touching a conflicting surface."""
    if not ledger_conflicts:
        return ()

    footprint = _collect_claim_cell_footprint(cited_cell_ids, cited_metric_ids, metrics_by_id)
    if not footprint:
        return ()

    attached: list[ClaimConflict] = []
    seen_keys: set[tuple[str, ConflictType]] = set()

    for pair in ledger_conflicts:
        touches_a = bool(footprint & set(pair.surface_a_cell_ids))
        touches_b = bool(footprint & set(pair.surface_b_cell_ids))
        if not (touches_a or touches_b):
            continue

        if touches_a and not touches_b:
            counterpart_id = pair.surface_b_cell_ids[0]
            summary = pair.summary_for(citing_surface="A")
        elif touches_b and not touches_a:
            counterpart_id = pair.surface_a_cell_ids[0]
            summary = pair.summary_for(citing_surface="B")
        else:
            # Claim already references both surfaces — still surface the explicit conflict notice
            # pointing to the counterpart surface so Layer 3 displays the discrepancy badge.
            counterpart_id = pair.surface_b_cell_ids[0]
            summary = pair.summary_for(citing_surface="A")

        key = (counterpart_id, pair.conflict_type)
        if key not in seen_keys:
            seen_keys.add(key)
            attached.append(
                ClaimConflict(
                    conflicting_ref_id=counterpart_id,
                    conflict_type=pair.conflict_type,
                    summary=summary,
                )
            )
    return tuple(attached)
