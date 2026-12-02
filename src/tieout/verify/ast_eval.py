"""Stage 2.2: Restricted exact-Decimal DAG evaluator for DerivedMetricAST.

Pure, zero-LLM, zero-I/O deterministic verifier:
- Topologically sorts ``DerivedMetricAST`` nodes and rejects cycles (``CYCLE_ERROR``).
- Evaluates only restricted operators (``+``, ``-``, ``*``, ``/``, ``abs``, ``min``, ``max``)
  over declared typed ``CELL`` or upstream ``METRIC`` operands (plus explicit structural
  unit/annualization integer constants).
- Enforces dimensional/unit compatibility across ``USD``, ``EUR``, ``GBP``, ``PERCENT``,
  ``RATIO``, ``SHARES``, ``BPS``, ``YEARS``, ``COUNT``, ``OTHER``.
- Normalizes every ``TypedCell`` strictly via ``decimal_value * Decimal(10) ** scale_exp``.
- Validates ``claimed_display`` within exact half-ULP display rounding, distinguishing
  pure scale mismatches (``SCALE_MISMATCH``) from value mismatches (``MATH_MISMATCH``).
"""

from __future__ import annotations

import ast
import re
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Literal

from tieout.schemas import (
    ASTVerificationStatus,
    DerivedMetricAST,
    FilingLedger,
    HandleAliasMap,
    UnitType,
    ViolationCode,
)

# Explicit structural unit/annualization constants allowed as literals inside formulas.
# Arbitrary ungrounded numeric constants are rejected to prevent hidden literal smuggling.
STRUCTURAL_CONSTANTS: frozenset[int] = frozenset({0, 1, 2, 4, 12, 100, 365, 10_000})

_CURRENCY_UNITS: frozenset[str] = frozenset({"USD", "EUR", "GBP"})
_DISPLAY_SCALE_MULTIPLIERS: dict[str, int] = {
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

_CLAIMED_DISPLAY_RE = re.compile(
    r"^\s*(?P<neg_sign>[-+])?\s*(?P<open_paren>\()?\s*"
    r"(?P<curr>[$€£])?\s*"
    r"(?P<inner_sign>[-+])?\s*"
    r"(?P<num>\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?)\s*"
    r"(?P<suffix>billions?|millions?|thousands?|bn|mn|mm|bps|basis\s+points?|years?|yrs?|pct|percent|x|%|[bmk])?"
    r"\s*(?P<close_paren>\))?\s*"
    r"(?P<post_suffix>billions?|millions?|thousands?|bn|mn|mm|bps|basis\s+points?|years?|yrs?|pct|percent|x|%|[bmk])?\s*$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ParsedDisplayValue:
    """Exact parsed representation of a ``DerivedMetricAST.claimed_display`` string."""

    value: Decimal
    scale_exp: int
    decimal_places: int
    unit_hint: UnitType | None

    @property
    def half_ulp(self) -> Decimal:
        """Half unit in the last displayed place (exact Decimal)."""
        return Decimal("0.5") * (Decimal(10) ** (-self.decimal_places))

    @property
    def scaled_value(self) -> Decimal:
        return self.value * (Decimal(10) ** self.scale_exp)


@dataclass(frozen=True)
class ASTViolation:
    """Structured Stage 2.2 violation emitted for downstream Bookkeeper / diagnose()."""

    metric_id: str
    violation_code: ViolationCode
    ast_status: ASTVerificationStatus
    offending_fragment: str
    detail: str
    computed_decimal: Decimal | None = None
    claimed_display: str | None = None
    result_unit: UnitType | None = None
    missing_ref_id: str | None = None


@dataclass(frozen=True)
class ASTEvaluationBatchResult:
    """Complete output of evaluating a ``DerivedMetricAST`` DAG."""

    metrics: dict[str, DerivedMetricAST]
    violations: dict[str, tuple[ASTViolation, ...]]
    evaluation_order: tuple[str, ...]
    cyclic_metric_ids: tuple[str, ...]


class _ASTEvalError(Exception):
    def __init__(
        self,
        violation_code: ViolationCode,
        ast_status: ASTVerificationStatus,
        fragment: str,
        detail: str,
        missing_ref_id: str | None = None,
    ) -> None:
        super().__init__(detail)
        self.violation_code = violation_code
        self.ast_status = ast_status
        self.fragment = fragment
        self.detail = detail
        self.missing_ref_id = missing_ref_id


def parse_claimed_display(claimed_display: str) -> ParsedDisplayValue | None:
    """Parse formatted financial display string (e.g., ``'$1,482.5M'``, ``'4.8x'``, ``'12.5%'``)."""
    m = _CLAIMED_DISPLAY_RE.match(claimed_display.strip())
    if not m:
        return None

    open_p = bool(m.group("open_paren"))
    close_p = bool(m.group("close_paren"))
    if open_p != close_p:
        return None

    num_str = m.group("num").replace(",", "")
    try:
        dec = Decimal(num_str)
    except InvalidOperation:
        return None
    if not dec.is_finite():
        return None

    is_neg = open_p or m.group("neg_sign") == "-" or m.group("inner_sign") == "-"
    if is_neg and dec > 0:
        dec = -dec

    decimal_places = len(num_str.split(".", 1)[1]) if "." in num_str else 0

    suffix_raw = (m.group("suffix") or m.group("post_suffix") or "").strip().lower()
    curr = m.group("curr") or ""

    scale_exp = _DISPLAY_SCALE_MULTIPLIERS.get(suffix_raw, 0)
    unit_hint: UnitType | None = None
    if curr == "$":
        unit_hint = "USD"
    elif curr == "€":
        unit_hint = "EUR"
    elif curr == "£":
        unit_hint = "GBP"

    if suffix_raw in ("%", "percent", "pct"):
        unit_hint = "PERCENT"
    elif suffix_raw == "x":
        unit_hint = "RATIO"
    elif suffix_raw in ("bps", "basis point", "basis points"):
        unit_hint = "BPS"
    elif suffix_raw in ("year", "years", "yr", "yrs"):
        unit_hint = "YEARS"

    return ParsedDisplayValue(
        value=dec,
        scale_exp=scale_exp,
        decimal_places=decimal_places,
        unit_hint=unit_hint,
    )


def _resolve_ref_id(ref_id: str, alias_map: HandleAliasMap | None) -> str:
    if alias_map is not None and ref_id in alias_map.short_to_canonical:
        return alias_map.short_to_canonical[ref_id]
    return ref_id


def _toposort_metrics(
    metrics_by_id: dict[str, DerivedMetricAST],
    alias_map: HandleAliasMap | None,
) -> tuple[list[str], set[str]]:
    """Deterministic topological sort via Kahn's algorithm; returns ``(ordered, cyclic_ids)``."""
    in_degree: dict[str, int] = {mid: 0 for mid in metrics_by_id}
    dependents: dict[str, list[str]] = {mid: [] for mid in metrics_by_id}

    for mid, metric in metrics_by_id.items():
        seen_deps: set[str] = set()
        for operand in metric.operands.values():
            if operand.ref_type != "METRIC":
                continue
            dep_id = _resolve_ref_id(operand.ref_id, alias_map)
            if dep_id in metrics_by_id and dep_id not in seen_deps:
                seen_deps.add(dep_id)
                dependents[dep_id].append(mid)
                in_degree[mid] += 1

    ready = sorted(mid for mid, deg in in_degree.items() if deg == 0)
    ordered: list[str] = []

    while ready:
        cur = ready.pop(0)
        ordered.append(cur)
        for nxt in sorted(dependents[cur]):
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                ready.append(nxt)
                ready.sort()

    cyclic = set(metrics_by_id.keys()) - set(ordered)
    return ordered, cyclic


_ExprUnit = UnitType | Literal["SCALAR"]


def _combine_add_sub(left_u: _ExprUnit, right_u: _ExprUnit, op_label: str) -> _ExprUnit:
    if left_u == right_u:
        return left_u
    if left_u == "SCALAR":
        return right_u
    if right_u == "SCALAR":
        return left_u
    raise _ASTEvalError(
        violation_code="UNIT_MISMATCH",
        ast_status="UNIT_MISMATCH",
        fragment=f"{left_u} {op_label} {right_u}",
        detail=f"Incompatible units for '{op_label}': cannot combine {left_u} and {right_u}.",
    )


def _combine_mul(left_u: _ExprUnit, right_u: _ExprUnit) -> _ExprUnit:
    if left_u == "SCALAR":
        return right_u
    if right_u == "SCALAR":
        return left_u
    if left_u == "RATIO":
        return right_u
    if right_u == "RATIO":
        return left_u
    if left_u in _CURRENCY_UNITS and right_u in ("PERCENT", "SHARES", "COUNT"):
        return left_u
    if right_u in _CURRENCY_UNITS and left_u in ("PERCENT", "SHARES", "COUNT"):
        return right_u
    raise _ASTEvalError(
        violation_code="UNIT_MISMATCH",
        ast_status="UNIT_MISMATCH",
        fragment=f"{left_u} * {right_u}",
        detail=f"Incompatible units for '*': cannot multiply {left_u} by {right_u}.",
    )


def _combine_div(left_u: _ExprUnit, right_u: _ExprUnit) -> _ExprUnit:
    if right_u == "SCALAR":
        return left_u
    if left_u == right_u and left_u != "SCALAR":
        return "RATIO"
    if right_u == "RATIO":
        return left_u
    if left_u in _CURRENCY_UNITS and right_u in ("SHARES", "COUNT", "YEARS"):
        return left_u
    raise _ASTEvalError(
        violation_code="UNIT_MISMATCH",
        ast_status="UNIT_MISMATCH",
        fragment=f"{left_u} / {right_u}",
        detail=f"Incompatible units for '/': cannot divide {left_u} by {right_u}.",
    )


@dataclass(frozen=True)
class _EvalValue:
    value: Decimal
    unit: _ExprUnit
    scaled_by_100: bool = False
    scaled_by_10000: bool = False


def _eval_ast_node(
    node: ast.AST,
    env: dict[str, tuple[Decimal, UnitType]],
) -> _EvalValue:
    if isinstance(node, ast.Expression):
        return _eval_ast_node(node.body, env)

    if isinstance(node, ast.Name):
        if node.id not in env:
            raise _ASTEvalError(
                violation_code="MISSING_OPERAND",
                ast_status="MISSING_OPERAND",
                fragment=node.id,
                detail=f"Formula variable {node.id!r} is not declared in operands.",
                missing_ref_id=node.id,
            )
        val, unit = env[node.id]
        return _EvalValue(val, unit)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, int):
            raise _ASTEvalError(
                violation_code="MATH_MISMATCH",
                ast_status="MATH_MISMATCH",
                fragment=repr(node.value),
                detail=(
                    f"Ungrounded literal {node.value!r} rejected; only declared operands or "
                    f"structural integer constants {sorted(STRUCTURAL_CONSTANTS)} are permitted."
                ),
            )
        if node.value not in STRUCTURAL_CONSTANTS:
            raise _ASTEvalError(
                violation_code="MATH_MISMATCH",
                ast_status="MATH_MISMATCH",
                fragment=str(node.value),
                detail=(
                    f"Ungrounded numeric literal {node.value} rejected; must bind via TypedCell "
                    f"operand or use an allowlisted structural constant {sorted(STRUCTURAL_CONSTANTS)}."
                ),
            )
        return _EvalValue(Decimal(node.value), "SCALAR")

    if isinstance(node, ast.UnaryOp):
        inner = _eval_ast_node(node.operand, env)
        if isinstance(node.op, ast.UAdd):
            return inner
        if isinstance(node.op, ast.USub):
            return _EvalValue(-inner.value, inner.unit, inner.scaled_by_100, inner.scaled_by_10000)
        raise _ASTEvalError(
            violation_code="MATH_MISMATCH",
            ast_status="MATH_MISMATCH",
            fragment=type(node.op).__name__,
            detail=f"Unsupported unary operator: {type(node.op).__name__}",
        )

    if isinstance(node, ast.BinOp):
        left = _eval_ast_node(node.left, env)
        right = _eval_ast_node(node.right, env)
        if isinstance(node.op, ast.Add):
            unit = _combine_add_sub(left.unit, right.unit, "+")
            return _EvalValue(left.value + right.value, unit)
        if isinstance(node.op, ast.Sub):
            unit = _combine_add_sub(left.unit, right.unit, "-")
            return _EvalValue(left.value - right.value, unit)
        if isinstance(node.op, ast.Mult):
            unit = _combine_mul(left.unit, right.unit)
            by_100 = (left.unit == "SCALAR" and left.value == Decimal(100)) or (
                right.unit == "SCALAR" and right.value == Decimal(100)
            )
            by_10000 = (left.unit == "SCALAR" and left.value == Decimal(10_000)) or (
                right.unit == "SCALAR" and right.value == Decimal(10_000)
            )
            return _EvalValue(
                left.value * right.value,
                unit,
                scaled_by_100=left.scaled_by_100 or right.scaled_by_100 or by_100,
                scaled_by_10000=left.scaled_by_10000 or right.scaled_by_10000 or by_10000,
            )
        if isinstance(node.op, ast.Div):
            if right.value == 0:
                raise _ASTEvalError(
                    violation_code="MATH_MISMATCH",
                    ast_status="MATH_MISMATCH",
                    fragment="/ 0",
                    detail="Division by zero during AST evaluation.",
                )
            unit = _combine_div(left.unit, right.unit)
            return _EvalValue(left.value / right.value, unit)
        raise _ASTEvalError(
            violation_code="MATH_MISMATCH",
            ast_status="MATH_MISMATCH",
            fragment=type(node.op).__name__,
            detail=f"Unsupported binary operator: {type(node.op).__name__}",
        )

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.keywords:
            raise _ASTEvalError(
                violation_code="MATH_MISMATCH",
                ast_status="MATH_MISMATCH",
                fragment="call",
                detail="Only restricted calls abs(x), min(a, b, ...), max(a, b, ...) are allowed.",
            )
        fn_name = node.func.id
        if fn_name == "abs":
            if len(node.args) != 1:
                raise _ASTEvalError(
                    violation_code="MATH_MISMATCH",
                    ast_status="MATH_MISMATCH",
                    fragment="abs()",
                    detail="abs() expects exactly 1 argument.",
                )
            arg = _eval_ast_node(node.args[0], env)
            return _EvalValue(abs(arg.value), arg.unit, arg.scaled_by_100, arg.scaled_by_10000)
        if fn_name in ("min", "max"):
            if len(node.args) < 2:
                raise _ASTEvalError(
                    violation_code="MATH_MISMATCH",
                    ast_status="MATH_MISMATCH",
                    fragment=f"{fn_name}()",
                    detail=f"{fn_name}() expects at least 2 arguments.",
                )
            evaled = [_eval_ast_node(a, env) for a in node.args]
            unit = evaled[0].unit
            for item in evaled[1:]:
                unit = _combine_add_sub(unit, item.unit, fn_name)
            vals = [item.value for item in evaled]
            return _EvalValue(min(vals) if fn_name == "min" else max(vals), unit)
        raise _ASTEvalError(
            violation_code="MATH_MISMATCH",
            ast_status="MATH_MISMATCH",
            fragment=fn_name,
            detail=f"Disallowed function call {fn_name!r}; allowed: abs, min, max.",
        )

    raise _ASTEvalError(
        violation_code="MATH_MISMATCH",
        ast_status="MATH_MISMATCH",
        fragment=type(node).__name__,
        detail=f"Disallowed AST expression node: {type(node).__name__}",
    )


def _reconcile_result_unit(eval_res: _EvalValue, declared_unit: UnitType) -> Decimal:
    """Verify evaluated unit matches ``declared_unit`` and normalize RATIO -> PERCENT/BPS."""
    if eval_res.unit == declared_unit:
        return eval_res.value

    if eval_res.unit == "RATIO":
        if declared_unit == "PERCENT":
            return eval_res.value if eval_res.scaled_by_100 else eval_res.value * Decimal(100)
        if declared_unit == "BPS":
            return (
                eval_res.value if eval_res.scaled_by_10000 else eval_res.value * Decimal(10_000)
            )
        if declared_unit == "YEARS":
            # Liquidity runway = Cash / Annual Burn (USD / USD = YEARS).
            return eval_res.value

    if eval_res.unit == "PERCENT" and declared_unit == "BPS":
        return eval_res.value if eval_res.scaled_by_100 else eval_res.value * Decimal(100)

    if eval_res.unit == "SCALAR":
        return eval_res.value

    raise _ASTEvalError(
        violation_code="UNIT_MISMATCH",
        ast_status="UNIT_MISMATCH",
        fragment=f"{eval_res.unit} != {declared_unit}",
        detail=f"Formula evaluates to unit {eval_res.unit}, but result_unit declares {declared_unit}.",
    )


def _check_claimed_display(
    metric: DerivedMetricAST,
    computed: Decimal,
) -> ASTViolation | None:
    parsed = parse_claimed_display(metric.claimed_display)
    if parsed is None:
        return ASTViolation(
            metric_id=metric.metric_id,
            violation_code="MATH_MISMATCH",
            ast_status="MATH_MISMATCH",
            offending_fragment=metric.claimed_display,
            detail=f"Unparseable claimed_display {metric.claimed_display!r} for metric {metric.metric_id}.",
            computed_decimal=computed,
            claimed_display=metric.claimed_display,
            result_unit=metric.result_unit,
        )

    if parsed.unit_hint is not None and parsed.unit_hint != metric.result_unit:
        return ASTViolation(
            metric_id=metric.metric_id,
            violation_code="UNIT_MISMATCH",
            ast_status="UNIT_MISMATCH",
            offending_fragment=metric.claimed_display,
            detail=(
                f"claimed_display {metric.claimed_display!r} implies unit {parsed.unit_hint}, "
                f"conflicting with result_unit={metric.result_unit}."
            ),
            computed_decimal=computed,
            claimed_display=metric.claimed_display,
            result_unit=metric.result_unit,
        )

    computed_in_display_scale = computed / (Decimal(10) ** parsed.scale_exp)
    diff = abs(computed_in_display_scale - parsed.value)
    if diff <= parsed.half_ulp:
        return None

    # Detect exact power-of-10 scale errors (e.g., thousands vs millions) so diagnose() emits SCALE_MISMATCH.
    for exp_shift in (-9, -6, -3, 3, 6, 9):
        shifted = computed / (Decimal(10) ** (parsed.scale_exp + exp_shift))
        if abs(shifted - parsed.value) <= parsed.half_ulp:
            return ASTViolation(
                metric_id=metric.metric_id,
                violation_code="SCALE_MISMATCH",
                ast_status="MATH_MISMATCH",
                offending_fragment=metric.claimed_display,
                detail=(
                    f"Scale mismatch on {metric.metric_id}: computed={computed} ({metric.result_unit}), "
                    f"claimed_display={metric.claimed_display!r} is off by 10^{exp_shift}."
                ),
                computed_decimal=computed,
                claimed_display=metric.claimed_display,
                result_unit=metric.result_unit,
            )

    return ASTViolation(
        metric_id=metric.metric_id,
        violation_code="MATH_MISMATCH",
        ast_status="MATH_MISMATCH",
        offending_fragment=metric.claimed_display,
        detail=(
            f"Math mismatch on {metric.metric_id}: computed={computed_in_display_scale} "
            f"(base={computed} {metric.result_unit}), claimed_display={metric.claimed_display!r} "
            f"exceeds half-ULP tolerance ({parsed.half_ulp})."
        ),
        computed_decimal=computed,
        claimed_display=metric.claimed_display,
        result_unit=metric.result_unit,
    )


def evaluate_metric_dag(
    metrics: Sequence[DerivedMetricAST],
    ledger: FilingLedger,
    *,
    alias_map: HandleAliasMap | None = None,
) -> ASTEvaluationBatchResult:
    """Deterministically evaluate and verify a DAG of ``DerivedMetricAST`` nodes."""
    metrics_by_id: dict[str, DerivedMetricAST] = {}
    # Track unambiguous short-handle aliases declared inside each metric's operands
    # (e.g., operands={'lt_debt': CELL('c12')} lets formula_expr reference either 'lt_debt' or 'c12').
    raw_ref_aliases_by_metric: dict[str, dict[str, str]] = {}
    for m in metrics:
        canonical_mid = _resolve_ref_id(m.metric_id, alias_map)
        ref_to_vars: dict[str, list[str]] = {}
        for var_name, op in m.operands.items():
            ref_to_vars.setdefault(op.ref_id, []).append(var_name)
        raw_ref_aliases_by_metric[canonical_mid] = {
            ref_id: vnames[0]
            for ref_id, vnames in ref_to_vars.items()
            if len(vnames) == 1 and ref_id.isidentifier()
        }
        canonical_ops = {
            k: op.model_copy(update={"ref_id": _resolve_ref_id(op.ref_id, alias_map)})
            for k, op in m.operands.items()
        }
        if canonical_mid != m.metric_id or canonical_ops != m.operands:
            m = m.model_copy(update={"metric_id": canonical_mid, "operands": canonical_ops})
        metrics_by_id[m.metric_id] = m

    ordered, cyclic_ids = _toposort_metrics(metrics_by_id, alias_map)

    evaluated: dict[str, DerivedMetricAST] = {}
    violations: dict[str, tuple[ASTViolation, ...]] = {}

    for cid in sorted(cyclic_ids):
        m = metrics_by_id[cid]
        evaluated[cid] = m.model_copy(
            update={"computed_decimal": None, "verification_status": "CYCLE_ERROR"}
        )
        violations[cid] = (
            ASTViolation(
                metric_id=cid,
                violation_code="MATH_MISMATCH",
                ast_status="CYCLE_ERROR",
                offending_fragment=m.formula_expr,
                detail=f"Cyclic dependency detected in DerivedMetricAST graph involving {cid}.",
                computed_decimal=None,
                claimed_display=m.claimed_display,
                result_unit=m.result_unit,
            ),
        )

    for mid in ordered:
        m = metrics_by_id[mid]
        env: dict[str, tuple[Decimal, UnitType]] = {}
        op_violation: ASTViolation | None = None

        for var_name, operand in m.operands.items():
            resolved_ref = _resolve_ref_id(operand.ref_id, alias_map)
            if operand.ref_type == "CELL":
                cell = ledger.cells.get(resolved_ref)
                if cell is None:
                    op_violation = ASTViolation(
                        metric_id=mid,
                        violation_code="MISSING_OPERAND",
                        ast_status="MISSING_OPERAND",
                        offending_fragment=operand.ref_id,
                        detail=f"Operand {var_name!r} references unknown cell {operand.ref_id!r}.",
                        claimed_display=m.claimed_display,
                        result_unit=m.result_unit,
                        missing_ref_id=operand.ref_id,
                    )
                    break
                env[var_name] = (cell.scaled_value, cell.unit)
            else:
                upstream = evaluated.get(resolved_ref)
                if upstream is None:
                    op_violation = ASTViolation(
                        metric_id=mid,
                        violation_code="MISSING_OPERAND",
                        ast_status="MISSING_OPERAND",
                        offending_fragment=operand.ref_id,
                        detail=f"Operand {var_name!r} references unknown metric {operand.ref_id!r}.",
                        claimed_display=m.claimed_display,
                        result_unit=m.result_unit,
                        missing_ref_id=operand.ref_id,
                    )
                    break
                if upstream.verification_status != "VERIFIED" or upstream.computed_decimal is None:
                    upstream_status: ASTVerificationStatus = (
                        "CYCLE_ERROR"
                        if upstream.verification_status == "CYCLE_ERROR"
                        else "MISSING_OPERAND"
                    )
                    op_violation = ASTViolation(
                        metric_id=mid,
                        violation_code="MISSING_OPERAND",
                        ast_status=upstream_status,
                        offending_fragment=operand.ref_id,
                        detail=(
                            f"Operand {var_name!r} depends on unverified upstream metric "
                            f"{resolved_ref!r} (status={upstream.verification_status})."
                        ),
                        claimed_display=m.claimed_display,
                        result_unit=m.result_unit,
                        missing_ref_id=operand.ref_id,
                    )
                    break
                env[var_name] = (upstream.computed_decimal, upstream.result_unit)

        if op_violation is not None:
            evaluated[mid] = m.model_copy(
                update={"computed_decimal": None, "verification_status": op_violation.ast_status}
            )
            violations[mid] = (op_violation,)
            continue

        # Bind unambiguous declared ref_id aliases (e.g., 'c338' -> env['debt_due_2027']).
        for raw_ref_id, target_var in raw_ref_aliases_by_metric.get(mid, {}).items():
            if raw_ref_id not in env and target_var in env:
                env[raw_ref_id] = env[target_var]

        try:
            tree = ast.parse(m.formula_expr, mode="eval")
        except SyntaxError as exc:
            v = ASTViolation(
                metric_id=mid,
                violation_code="MATH_MISMATCH",
                ast_status="MATH_MISMATCH",
                offending_fragment=m.formula_expr,
                detail=f"Invalid formula syntax in {mid}: {exc.msg}.",
                claimed_display=m.claimed_display,
                result_unit=m.result_unit,
            )
            evaluated[mid] = m.model_copy(
                update={"computed_decimal": None, "verification_status": "MATH_MISMATCH"}
            )
            violations[mid] = (v,)
            continue

        try:
            eval_res = _eval_ast_node(tree, env)
            computed = _reconcile_result_unit(eval_res, m.result_unit)
        except _ASTEvalError as exc:
            v = ASTViolation(
                metric_id=mid,
                violation_code=exc.violation_code,
                ast_status=exc.ast_status,
                offending_fragment=exc.fragment,
                detail=exc.detail,
                claimed_display=m.claimed_display,
                result_unit=m.result_unit,
                missing_ref_id=exc.missing_ref_id,
            )
            evaluated[mid] = m.model_copy(
                update={"computed_decimal": None, "verification_status": exc.ast_status}
            )
            violations[mid] = (v,)
            continue

        disp_violation = _check_claimed_display(m, computed)
        if disp_violation is not None:
            evaluated[mid] = m.model_copy(
                update={
                    "computed_decimal": computed,
                    "verification_status": disp_violation.ast_status,
                }
            )
            violations[mid] = (disp_violation,)
            continue

        evaluated[mid] = m.model_copy(
            update={"computed_decimal": computed, "verification_status": "VERIFIED"}
        )
        violations[mid] = ()

    return ASTEvaluationBatchResult(
        metrics=evaluated,
        violations=violations,
        evaluation_order=tuple(ordered),
        cyclic_metric_ids=tuple(sorted(cyclic_ids)),
    )
