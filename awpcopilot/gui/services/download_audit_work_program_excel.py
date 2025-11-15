from pathlib import Path
from typing import Any, Dict, List
from PySide6.QtWidgets import QFileDialog, QWidget
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Alignment
from awpcopilot.state import snapshot

# open a file save dialog and trigger excel export
def save_awp_excel_via_dialog(parent: QWidget | None = None) -> None:
    path, _ = QFileDialog.getSaveFileName(
        parent,
        "Excel speichern",
        "audit_work_program.xlsx",
        "Excel (*.xlsx)"
    )
    if not path:
        return
    write_awp_to_excel(Path(path))

# export audit work program (awp) state into an excel file
def write_awp_to_excel(path: Path) -> None:
    # get current state snapshot
    data = snapshot()
    areas: List[str] = data.get("areas", [])
    controls_by_area: Dict[str, List[Dict[str, Any]]] = data.get("controls_by_area", {})
    worksteps_by_area: Dict[str, List[str]] = data.get("worksteps_by_area", {})

    # clean up control or workstep text
    def _clean(txt: str | None) -> str:
        return (txt or "").replace("**", "").strip()

    # extract reference string from control metadata
    def _get_ref(c: Dict[str, Any]) -> str | None:
        md = c.get("metadata") or {}
        ref = md.get("reference") or c.get("reference")
        if isinstance(ref, str):
            ref = ref.strip()
            return ref or None
        return None

    # format controls into bullet point text with optional reference
    def _controls_text(ctrls: List[Dict[str, Any]]) -> str:
        lines: List[str] = []
        for c in ctrls:
            txt = _clean(c.get("page_content"))
            ref = _get_ref(c)
            if ref:
                lines.append(f"• {ref}: {txt}")
            else:
                lines.append(f"• {txt}")
        return "\n\n".join(lines)

    # format worksteps into numbered list
    def _worksteps_text(steps: List[str]) -> str:
        return "\n".join(f"{i}. {_clean(ws)}" for i, ws in enumerate(steps, 1))

    # create new workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "AWP"

    # header row
    ws.append(["Nr", "Area", "Controls", "Worksteps"])

    # write data rows per area
    nr = 1
    for area in areas:
        ctrls = controls_by_area.get(area, [])
        steps = worksteps_by_area.get(area, [])
        ws.append([nr, area, _controls_text(ctrls), _worksteps_text(steps)])
        nr += 1

    # set column widths
    ws.column_dimensions[get_column_letter(1)].width = 3   # Nr
    ws.column_dimensions[get_column_letter(2)].width = 25  # Area
    ws.column_dimensions[get_column_letter(3)].width = 100 # Controls
    ws.column_dimensions[get_column_letter(4)].width = 80  # Worksteps

    # set wrap text and vertical alignment for content cells
    wrap = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=4):
        for cell in row:
            cell.alignment = wrap

    # save workbook to given path
    wb.save(path)