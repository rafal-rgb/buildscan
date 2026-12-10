"""Export extracted drawing data to Excel."""
import logging
from pathlib import Path
from typing import List, Dict, Optional, Union
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill

from buildscan.models import DrawingData

logger = logging.getLogger(__name__)

HEADER_FILL = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
HEADER_FONT = Font(name="Arial", bold=True, size=10, color="FFFFFF")
NORMAL_FONT = Font(name="Arial", size=10)
THIN_BORDER = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin"),
)


class ExcelExporter:
    """Export BuildScan results to Excel workbook."""

    def export_drawings(self, drawings: List[Dict], output_path: Union[str, Path]) -> str:
        """Export multiple drawing scan results to one Excel file."""
        wb = openpyxl.Workbook()
        
        # Sheet 1: Drawing Index
        ws = wb.active
        ws.title = "Drawing Index"
        self._write_drawing_index(ws, drawings)
        
        # Sheet 2: Levels
        ws2 = wb.create_sheet("Levels")
        self._write_levels(ws2, drawings)
        
        # Sheet 3: Sizes
        ws3 = wb.create_sheet("Sizes")
        self._write_sizes(ws3, drawings)
        
        # Sheet 4: Rooms
        ws4 = wb.create_sheet("Rooms")
        self._write_rooms(ws4, drawings)
        
        # Sheet 5: Elements (doors, windows, joinery)
        ws5 = wb.create_sheet("Elements")
        self._write_elements(ws5, drawings)
        
        output_path = Path(output_path)
        wb.save(str(output_path))
        logger.info(f"Exported to {output_path}")
        return str(output_path)

    def _write_header(self, ws, headers, row=1):
        for i, h in enumerate(headers, 1):
            cell = ws.cell(row=row, column=i, value=h)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.border = THIN_BORDER
            cell.alignment = Alignment(horizontal="center", vertical="center")

    def _write_drawing_index(self, ws, drawings):
        headers = ["Filename", "Drawing No.", "Revision", "Title", "Scale", "Paper",
                   "Architect", "Status", "Date", "Pages", "Text Blocks"]
        self._write_header(ws, headers)
        
        for r, d in enumerate(drawings, 2):
            tb = d.get("title_block", {})
            dd = d.get("drawing_data")
            vals = [
                dd.filename if dd else "",
                tb.get("drawing_number", ""),
                tb.get("revision", ""),
                tb.get("title", ""),
                tb.get("scale", ""),
                tb.get("paper_size", ""),
                tb.get("architect", ""),
                tb.get("status", ""),
                tb.get("date", ""),
                dd.page_count if dd else 0,
                dd.total_blocks if dd else 0,
            ]
            for c, v in enumerate(vals, 1):
                cell = ws.cell(row=r, column=c, value=v)
                cell.font = NORMAL_FONT
                cell.border = THIN_BORDER
        
        for col in range(1, 12):
            ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 16

    def _write_levels(self, ws, drawings):
        headers = ["Drawing", "Type", "Prefix", "Full Name", "Value", "Value (mm)", "Page"]
        self._write_header(ws, headers)
        r = 2
        for d in drawings:
            fname = d.get("drawing_data", DrawingData("","")).filename
            for lv in d.get("levels", []):
                vals = [fname, lv["type"], lv["prefix"], lv["full_name"],
                       lv["value_raw"], lv["value_mm"], lv["page"]]
                for c, v in enumerate(vals, 1):
                    cell = ws.cell(row=r, column=c, value=v)
                    cell.font = NORMAL_FONT
                    cell.border = THIN_BORDER
                r += 1

    def _write_sizes(self, ws, drawings):
        headers = ["Drawing", "Size", "Width", "Height", "Depth", "Context", "Page"]
        self._write_header(ws, headers)
        r = 2
        for d in drawings:
            fname = d.get("drawing_data", DrawingData("","")).filename
            for s in d.get("sizes", []):
                vals = [fname, s["text"], s["width"], s["height"], s.get("depth"),
                       s["context"], s["page"]]
                for c, v in enumerate(vals, 1):
                    cell = ws.cell(row=r, column=c, value=v)
                    cell.font = NORMAL_FONT
                    cell.border = THIN_BORDER
                r += 1

    def _write_rooms(self, ws, drawings):
        headers = ["Drawing", "Room Ref", "Floor", "Name", "Page"]
        self._write_header(ws, headers)
        r = 2
        for d in drawings:
            fname = d.get("drawing_data", DrawingData("","")).filename
            for rm in d.get("rooms", []):
                vals = [fname, rm["ref"], rm["floor_name"], rm["name"], rm["page"]]
                for c, v in enumerate(vals, 1):
                    cell = ws.cell(row=r, column=c, value=v)
                    cell.font = NORMAL_FONT
                    cell.border = THIN_BORDER
                r += 1

    def _write_elements(self, ws, drawings):
        headers = ["Drawing", "Type", "Ref", "Floor", "Context", "Page"]
        self._write_header(ws, headers)
        r = 2
        for d in drawings:
            fname = d.get("drawing_data", DrawingData("","")).filename
            for item_type in ["doors", "windows", "joinery", "wall_finishes"]:
                for el in d.get(item_type, []):
                    ref = el.get("ref", el.get("code", ""))
                    ctx = el.get("context", "")
                    floor = el.get("floor", "")
                    vals = [fname, item_type.rstrip("s").title(), ref, floor, ctx, el.get("page", 0)]
                    for c, v in enumerate(vals, 1):
                        cell = ws.cell(row=r, column=c, value=v)
                        cell.font = NORMAL_FONT
                        cell.border = THIN_BORDER
                    r += 1
