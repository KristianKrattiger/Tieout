"""Audited Excel (.xlsx) workpaper exporter with live AST-compiled formulas.

Every derived metric on ``Derived_Metrics_Live`` is compiled deterministically from
``DerivedMetricAST.formula_expr`` into a live Excel formula referencing exact cells on
``Bound_Source_Cells`` (or topologically upstream rows on ``Derived_Metrics_Live``) —
zero hardcoded metric outputs.
"""

from __future__ import annotations

import ast
from collections.abc import Mapping
from decimal import Decimal
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from tieout.export.bundle import WorkpaperBundle

_NAVY_FILL = PatternFill("solid", fgColor="10243E")
_SLATE_FILL = PatternFill("solid", fgColor="1E3A5F")
_SUBHEADER_FILL = PatternFill("solid", fgColor="E9EFF6")
_ZEBRA_FILL = PatternFill("solid", fgColor="F7F9FC")
_OK_FILL = PatternFill("solid", fgColor="E6F4EA")
_AST_FILL = PatternFill("solid", fgColor="E8F0FE")
_SPAN_FILL = PatternFill("solid", fgColor="F3F0FF")
_WARN_FILL = PatternFill("solid", fgColor="FEF7E0")
_GAP_FILL = PatternFill("solid", fgColor="FCE8E6")

_WHITE_BOLD = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
_TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
_SUBTITLE_FONT = Font(name="Calibri", size=10, color="D6E2F0")
_SECTION_FONT = Font(name="Calibri", size=11, bold=True, color="10243E")
_BODY_FONT = Font(name="Calibri", size=10, color="1A1F29")
_MONO_FONT = Font(name="Consolas", size=9, color="1A1F29")
_LINK_FONT = Font(name="Calibri", size=9, color="1A56DB", underline="single")
_BOLD_FONT = Font(name="Calibri", size=10, bold=True, color="1A1F29")

_THIN_BORDER_SIDE = Side(style="thin", color="D5DCE4")
_CELL_BORDER = Border(
    left=_THIN_BORDER_SIDE,
    right=_THIN_BORDER_SIDE,
    top=_THIN_BORDER_SIDE,
    bottom=_THIN_BORDER_SIDE,
)

_EXCEL_FUNC_MAP: dict[str, str] = {
    "abs": "ABS",
    "min": "MIN",
    "max": "MAX",
}

_BADGE_STYLE: dict[str, tuple[PatternFill, Font]] = {
    "CELL_BOUND": (_OK_FILL, Font(name="Calibri", size=9, bold=True, color="137333")),
    "FORMULA_CHECKED": (_AST_FILL, Font(name="Calibri", size=9, bold=True, color="1967D2")),
    "SPAN_QUOTED": (_SPAN_FILL, Font(name="Calibri", size=9, bold=True, color="5B21B6")),
    "CONFLICT_FLAGGED": (_WARN_FILL, Font(name="Calibri", size=9, bold=True, color="B06000")),
    "WITHHELD": (_GAP_FILL, Font(name="Calibri", size=9, bold=True, color="C5221F")),
}


def ast_to_excel_formula(formula_expr: str, var_to_excel_ref: Mapping[str, str]) -> str:
    """Translate a restricted Tieout ``DerivedMetricAST`` formula into a live Excel formula."""
    tree = ast.parse(formula_expr.strip(), mode="eval")

    def _emit(node: ast.AST, parent_prec: int = 0) -> str:
        if isinstance(node, ast.Expression):
            return _emit(node.body, 0)
        if isinstance(node, ast.Name):
            if node.id not in var_to_excel_ref:
                raise ValueError(f"Unknown AST operand variable {node.id!r} in {formula_expr!r}")
            return var_to_excel_ref[node.id]
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(
            node.value, bool
        ):
            return str(node.value)
        if isinstance(node, ast.UnaryOp):
            if isinstance(node.op, ast.UAdd):
                return f"+{_emit(node.operand, 3)}"
            if isinstance(node.op, ast.USub):
                return f"-{_emit(node.operand, 3)}"
            raise ValueError(f"Unsupported unary operator: {type(node.op).__name__}")
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Add):
                op, prec = "+", 1
            elif isinstance(node.op, ast.Sub):
                op, prec = "-", 1
            elif isinstance(node.op, ast.Mult):
                op, prec = "*", 2
            elif isinstance(node.op, ast.Div):
                op, prec = "/", 2
            else:
                raise ValueError(  # noqa: TRY004 — callers catch ValueError for unsupported AST ops
                    f"Unsupported binary operator: {type(node.op).__name__}"
                )
            left = _emit(node.left, prec)
            right_prec = prec + 1 if op in ("-", "/") else prec
            right = _emit(node.right, right_prec)
            expr = f"{left}{op}{right}"
            return f"({expr})" if prec < parent_prec else expr
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            fname = node.func.id.lower()
            if fname not in _EXCEL_FUNC_MAP:
                raise ValueError(f"Unsupported AST function {node.func.id!r}")
            args = ",".join(_emit(arg, 0) for arg in node.args)
            return f"{_EXCEL_FUNC_MAP[fname]}({args})"
        raise ValueError(f"Unsupported AST node {type(node).__name__} in {formula_expr!r}")

    return f"={_emit(tree)}"


def _topo_sort_metrics(metrics: Mapping[str, dict[str, Any]]) -> list[str]:
    """Deterministically topologically sort metrics so upstream dependencies precede dependents."""
    ordered: list[str] = []
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done

    def _visit(mid: str) -> None:
        st = state.get(mid, 0)
        if st == 2 or st == 1:
            return
        state[mid] = 1
        m = metrics.get(mid)
        if m:
            for op in m.get("operands", []):
                if op.get("ref_type") == "METRIC" and op.get("ref_id") in metrics:
                    _visit(op["ref_id"])
        state[mid] = 2
        ordered.append(mid)

    for mid in sorted(metrics.keys()):
        _visit(mid)
    return ordered


def _excel_number_format(unit: str) -> str:
    if unit in ("USD", "EUR", "GBP"):
        sym = {"USD": "$", "EUR": "€", "GBP": "£"}[unit]
        return f'{sym}#,##0;({sym}#,##0);"-"'
    if unit == "PERCENT":
        return '0.00"%"'
    if unit == "RATIO":
        return '0.00"x"'
    if unit == "BPS":
        return '0" bps"'
    if unit == "YEARS":
        return "0"
    return "#,##0.00"


def _set_col_widths(ws: Any, widths: Mapping[int, float]) -> None:
    for col_idx, width in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width


def _style_header_row(ws: Any, row_idx: int, col_count: int) -> None:
    ws.row_dimensions[row_idx].height = 24
    for col in range(1, col_count + 1):
        c = ws.cell(row=row_idx, column=col)
        c.fill = _SLATE_FILL
        c.font = _WHITE_BOLD
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        c.border = _CELL_BORDER


def export_workpaper_xlsx(bundle: WorkpaperBundle, out_path: Path) -> Path:
    """Export a ``WorkpaperBundle`` to an audited 4-tab ``.xlsx`` workbook with live formulas."""
    data = bundle.to_dict()
    wb = Workbook()

    ws_exec = wb.active
    ws_exec.title = "Executive_Tearsheet"
    ws_metrics = wb.create_sheet("Derived_Metrics_Live")
    ws_cells = wb.create_sheet("Bound_Source_Cells")
    ws_audit = wb.create_sheet("Not_Read_&_Audit_Log")

    # ------------------------------------------------------------------
    # Tab 3 (built first so cell row numbers are known for live formulas)
    # ------------------------------------------------------------------
    cells_headers = [
        "Cell ID",
        "Table ID",
        "Row Header Path",
        "Column Header Path",
        "Period Type",
        "Period End",
        "Exact Scaled Value",
        "Unit",
        "Scale (10^N)",
        "Raw Text",
        "XBRL Tag",
        "Footnotes",
        "Source Track",
        "Raw Byte Range",
        "SEC EDGAR Source",
    ]
    ws_cells.append(cells_headers)
    _style_header_row(ws_cells, 1, len(cells_headers))
    ws_cells.freeze_panes = "A2"
    ws_cells.auto_filter.ref = f"A1:{get_column_letter(len(cells_headers))}1"

    cell_id_to_excel_ref: dict[str, str] = {}
    for idx, (cid, cell) in enumerate(sorted(data["cells"].items()), start=2):
        scaled_num = float(Decimal(cell["scaled_value"]))
        row_vals = [
            cid,
            cell["table_id"],
            " › ".join(cell["row_header_path"]),
            " › ".join(cell["col_header_path"]),
            cell["period_type"],
            cell["period_end"] or "",
            scaled_num,
            cell["unit"],
            cell["scale_exp"],
            cell["raw_text"],
            cell["xbrl_tag"] or "",
            ", ".join(cell["footnote_refs"]),
            cell["extraction_source"],
            f"{cell['raw_byte_start']}..{cell['raw_byte_end']}",
            "Open 10-K on EDGAR",
        ]
        ws_cells.append(row_vals)
        cell_id_to_excel_ref[cid] = f"'Bound_Source_Cells'!G{idx}"
        for col in range(1, len(cells_headers) + 1):
            c = ws_cells.cell(row=idx, column=col)
            c.font = _MONO_FONT if col in (1, 2, 11, 14) else _BODY_FONT
            c.border = _CELL_BORDER
            c.alignment = Alignment(vertical="top", wrap_text=col in (3, 4))
            if idx % 2 == 1:
                c.fill = _ZEBRA_FILL
        val_cell = ws_cells.cell(row=idx, column=7)
        val_cell.number_format = _excel_number_format(cell["unit"])
        val_cell.alignment = Alignment(horizontal="right", vertical="top")
        link_cell = ws_cells.cell(row=idx, column=15)
        link_cell.hyperlink = cell["source_url"]
        link_cell.font = _LINK_FONT

    _set_col_widths(
        ws_cells,
        {
            1: 38,
            2: 11,
            3: 42,
            4: 28,
            5: 14,
            6: 13,
            7: 18,
            8: 9,
            9: 11,
            10: 14,
            11: 36,
            12: 12,
            13: 18,
            14: 18,
            15: 20,
        },
    )

    # ------------------------------------------------------------------
    # Tab 2: Derived_Metrics_Live (live Excel formulas over Bound_Source_Cells)
    # ------------------------------------------------------------------
    metric_headers = [
        "Metric ID",
        "Label",
        "Basis",
        "Symbolic Formula",
        "Operand Bindings (Source Row Headers)",
        "Live Excel Formula Value",
        "Tieout Exact Decimal",
        "Tieout Check",
        "Display String",
        "Unit",
        "Status",
    ]
    ws_metrics.append(metric_headers)
    _style_header_row(ws_metrics, 1, len(metric_headers))
    ws_metrics.freeze_panes = "A2"
    ws_metrics.auto_filter.ref = f"A1:{get_column_letter(len(metric_headers))}1"

    metric_id_to_excel_ref: dict[str, str] = {}
    sorted_mids = _topo_sort_metrics(data["metrics"])

    for idx, mid in enumerate(sorted_mids, start=2):
        m = data["metrics"][mid]
        var_map: dict[str, str] = {}
        op_desc_lines: list[str] = []
        formula_buildable = True
        for op in m["operands"]:
            vname = op["var_name"]
            rid = op["ref_id"]
            if op["ref_type"] == "CELL" and rid in cell_id_to_excel_ref:
                var_map[vname] = cell_id_to_excel_ref[rid]
                op_desc_lines.append(
                    f"{vname} = {op.get('label', rid)} ({op.get('display', '')}) [{cell_id_to_excel_ref[rid]}]"
                )
            elif op["ref_type"] == "METRIC" and rid in metric_id_to_excel_ref:
                var_map[vname] = metric_id_to_excel_ref[rid]
                op_desc_lines.append(
                    f"{vname} = {op.get('label', rid)} ({op.get('display', '')}) [{metric_id_to_excel_ref[rid]}]"
                )
            else:
                formula_buildable = False
                op_desc_lines.append(f"{vname} = {rid} [UNRESOLVED]")

        live_formula: Any = ""
        if formula_buildable:
            try:
                live_formula = ast_to_excel_formula(m["formula_expr"], var_map)
            except ValueError:
                live_formula = ""

        tieout_dec = (
            float(Decimal(m["computed_decimal"])) if m["computed_decimal"] is not None else None
        )
        check_formula = (
            f'=IF(F{idx}="","N/A",IF(ABS(F{idx}-G{idx})<=MAX(1E-6,ABS(G{idx})*0.0001),"OK","DIFF"))'
            if (live_formula and tieout_dec is not None)
            else "N/A"
        )

        ws_metrics.append(
            [
                mid,
                m["label"],
                m["basis"],
                m["formula_expr"],
                "\n".join(op_desc_lines),
                live_formula,
                tieout_dec,
                check_formula,
                m["claimed_display"],
                m["result_unit"],
                m["verification_status"],
            ]
        )
        metric_id_to_excel_ref[mid] = f"F{idx}"

        for col in range(1, len(metric_headers) + 1):
            c = ws_metrics.cell(row=idx, column=col)
            c.font = _MONO_FONT if col in (1, 4) else _BODY_FONT
            c.border = _CELL_BORDER
            c.alignment = Alignment(vertical="top", wrap_text=col in (2, 4, 5))
            if idx % 2 == 1:
                c.fill = _ZEBRA_FILL

        num_fmt = _excel_number_format(m["result_unit"])
        for col in (6, 7):
            nc = ws_metrics.cell(row=idx, column=col)
            nc.number_format = num_fmt
            nc.alignment = Alignment(horizontal="right", vertical="top")
            if col == 6:
                nc.font = _BOLD_FONT

        chk = ws_metrics.cell(row=idx, column=8)
        chk.alignment = Alignment(horizontal="center", vertical="top")
        if m["verification_status"] == "VERIFIED":
            ws_metrics.cell(row=idx, column=11).fill = _OK_FILL

    _set_col_widths(
        ws_metrics,
        {
            1: 32,
            2: 34,
            3: 20,
            4: 26,
            5: 56,
            6: 20,
            7: 20,
            8: 13,
            9: 15,
            10: 10,
            11: 16,
        },
    )

    # ------------------------------------------------------------------
    # Tab 1: Executive_Tearsheet
    # ------------------------------------------------------------------
    issuer = data["issuer"]
    filing = data["filing"]
    summary = data["summary"]
    badges = summary["badge_counts"]

    ws_exec.merge_cells("A1:F1")
    tcell = ws_exec["A1"]
    tcell.value = f"TIEOUT CREDIT WORKPAPER — {issuer['name']} ({issuer['ticker']})"
    tcell.fill = _NAVY_FILL
    tcell.font = _TITLE_FONT
    tcell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_exec.row_dimensions[1].height = 30

    ws_exec.merge_cells("A2:F2")
    mode_label = "Strict Verify" if data["repair_mode"] == "WITHHOLD_ONLY" else "Guided Repair"
    scell = ws_exec["A2"]
    scell.value = (
        f"Form {filing['form_type']} · Filed {filing['filing_date']} · "
        f"Accession {filing['accession_number']} · Mode: {mode_label} · "
        f"SHA-256: {filing['sha256'][:16]}…"
    )
    scell.fill = _NAVY_FILL
    scell.font = _SUBTITLE_FONT
    scell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_exec.row_dimensions[2].height = 20

    meta_rows = [
        ("CIK / Primary Doc", f"{issuer['cik']} / {filing['primary_document']}", "SEC EDGAR URL", filing["source_url"]),
        ("Proposer / Verifier", f"{data['generator']['model']} / Zero-LLM Decimal Kernel", "Admitted Claims", f"{summary['admitted_claims']} / {summary['total_claims']} ({summary['admitted_pct']}%)"),
        ("Badges (Admitted)", f"{badges['CELL_BOUND']} Cell-Bound · {badges['FORMULA_CHECKED']} Formula-Checked · {badges['SPAN_QUOTED']} Span-Quoted", "Conflicts / Withheld", f"{badges['CONFLICT_FLAGGED']} Conflict-Flagged · {badges['WITHHELD']} Withheld"),
        ("Not-Read Accounting", f"{summary['not_read_total']} entries (see Tab 4 — Exhibit 4.x/10.x indentures & unparsed tables)", "Bound Source Cells", f"{summary['cited_cells_count']} cited cells · {summary['cited_metrics_count']} live AST formulas"),
    ]
    for r_off, (k1, v1, k2, v2) in enumerate(meta_rows, start=4):
        ws_exec.cell(row=r_off, column=1, value=k1).font = _BOLD_FONT
        ws_exec.cell(row=r_off, column=1).fill = _SUBHEADER_FILL
        ws_exec.merge_cells(start_row=r_off, start_column=2, end_row=r_off, end_column=3)
        ws_exec.cell(row=r_off, column=2, value=v1).font = _BODY_FONT
        ws_exec.cell(row=r_off, column=4, value=k2).font = _BOLD_FONT
        ws_exec.cell(row=r_off, column=4).fill = _SUBHEADER_FILL
        ws_exec.merge_cells(start_row=r_off, start_column=5, end_row=r_off, end_column=6)
        v2_cell = ws_exec.cell(row=r_off, column=5, value=v2)
        if str(v2).startswith("http"):
            v2_cell.hyperlink = str(v2)
            v2_cell.font = _LINK_FONT
        else:
            v2_cell.font = _BODY_FONT
        for col in range(1, 7):
            ws_exec.cell(row=r_off, column=col).border = _CELL_BORDER

    exec_headers = [
        "Module",
        "Claim ID",
        "Verification Badge",
        "Rendered Credit Tearsheet Prose",
        "Bound Cell / Metric / Span Counts",
        "Conflicts / Withhold Audit Notes",
    ]
    hdr_row = 9
    for col, h in enumerate(exec_headers, start=1):
        ws_exec.cell(row=hdr_row, column=col, value=h)
    _style_header_row(ws_exec, hdr_row, len(exec_headers))
    ws_exec.freeze_panes = "A10"

    cur_row = hdr_row + 1
    for claim in data["claims"]:
        notes: list[str] = []
        for cf in claim["conflicts"]:
            notes.append(f"[CONFLICT: {cf['conflict_type']}] {cf['summary']}")
        if claim["badge_code"] == "WITHHELD":
            seen_note_keys: set[tuple[str, str]] = set()
            for rt in claim["repair_traces"]:
                nkey = (rt["violation_code"], rt["offending_fragment"])
                if nkey in seen_note_keys:
                    continue
                seen_note_keys.add(nkey)
                notes.append(f"[{rt['violation_code']}] '{rt['offending_fragment']}' -> WITHHELD")
        prose_display = (
            claim["plain_prose"]
            if claim["badge_code"] != "WITHHELD"
            else f"[WITHHELD — not admitted in {mode_label} mode]\nDraft preview: {claim['plain_prose']}"
        )
        counts_txt = (
            f"{len(claim['cited_cell_ids'])} cells · "
            f"{len(claim['cited_metric_ids'])} metrics · "
            f"{len(claim['cited_span_ids'])} spans"
        )

        row_vals = [
            claim["module_title"],
            claim["claim_id"],
            claim["badge_label"],
            prose_display,
            counts_txt,
            "\n".join(notes) if notes else "Verified (click HTML viewer for raw byte proof)",
        ]
        for col, val in enumerate(row_vals, start=1):
            c = ws_exec.cell(row=cur_row, column=col, value=val)
            c.font = _BODY_FONT
            c.border = _CELL_BORDER
            c.alignment = Alignment(vertical="top", wrap_text=True)

        bfill, bfont = _BADGE_STYLE[claim["badge_code"]]
        bcell = ws_exec.cell(row=cur_row, column=3)
        bcell.fill = bfill
        bcell.font = bfont
        bcell.alignment = Alignment(horizontal="center", vertical="top")

        est_lines = max(3, len(prose_display) // 90 + 2)
        ws_exec.row_dimensions[cur_row].height = min(145, est_lines * 14)
        cur_row += 1

    _set_col_widths(ws_exec, {1: 26, 2: 18, 3: 18, 4: 78, 5: 22, 6: 44})

    # ------------------------------------------------------------------
    # Tab 4: Not_Read_&_Audit_Log
    # ------------------------------------------------------------------
    audit_headers = ["Category", "Entry / Claim ID", "Reason / Code", "Location / Fragment", "Detail"]
    ws_audit.append(audit_headers)
    _style_header_row(ws_audit, 1, len(audit_headers))
    ws_audit.freeze_panes = "A2"

    arow = 2
    for nr in data["not_read"]:
        ws_audit.append(["NOT_READ", nr["entry_id"], nr["reason"], nr["location_hint"], nr["detail"]])
        for col in range(1, 6):
            c = ws_audit.cell(row=arow, column=col)
            c.font = _BODY_FONT
            c.border = _CELL_BORDER
            c.alignment = Alignment(vertical="top", wrap_text=True)
            if nr["reason"] == "EXCLUDED_EXHIBIT":
                ws_audit.cell(row=arow, column=3).fill = _WARN_FILL
        arow += 1

    seen_audit_traces: set[tuple[str, str, str, str]] = set()
    for claim in data["claims"]:
        if claim["badge_code"] == "WITHHELD":
            for rt in claim["repair_traces"]:
                detail = rt["deterministic_hint"] or "Withheld cleanly (no deterministic hint / strict verify mode)"
                if (
                    rt["violation_code"] == "ID_UNKNOWN"
                    and rt["offending_fragment"] == claim["claim_id"]
                    and "Use a valid 'c' handle" in detail
                ):
                    detail = (
                        f"Invalid or unknown reference {rt['offending_fragment']!r}. "
                        f"Cite only existing handles present in the pinned FilingLedger / HandleAliasMap."
                    )
                tkey = (claim["claim_id"], rt["violation_code"], rt["offending_fragment"], detail)
                if tkey in seen_audit_traces:
                    continue
                seen_audit_traces.add(tkey)
                ws_audit.append(
                    [
                        "WITHHELD_TRACE",
                        claim["claim_id"],
                        rt["violation_code"],
                        rt["offending_fragment"],
                        detail,
                    ]
                )
                for col in range(1, 6):
                    c = ws_audit.cell(row=arow, column=col)
                    c.font = _BODY_FONT
                    c.border = _CELL_BORDER
                    c.alignment = Alignment(vertical="top", wrap_text=True)
                ws_audit.cell(row=arow, column=1).fill = _GAP_FILL
                arow += 1

    _set_col_widths(ws_audit, {1: 18, 2: 26, 3: 22, 4: 34, 5: 72})

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)
    return out_path
