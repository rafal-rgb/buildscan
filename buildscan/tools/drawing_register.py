"""Automatic Drawing Register from a folder of drawings."""
import logging
from pathlib import Path
from typing import Union, List, Dict, Optional
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill

from buildscan.scanner import DrawingScanner

logger = logging.getLogger(__name__)

HEADER_FILL = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
HEADER_FONT = Font(name="Arial", bold=True, size=10, color="FFFFFF")
NORMAL = Font(name="Arial", size=10)
BOLD = Font(name="Arial", bold=True, size=10)
RED = Font(name="Arial", size=10, color="C00000")
GREEN = Font(name="Arial", size=10, color="006100")
ORANGE = Font(name="Arial", size=10, color="ED7D31")
THIN = Border(left=Side("thin"), right=Side("thin"), top=Side("thin"), bottom=Side("thin"))


class DrawingRegister:
    """Generate and maintain a drawing register from scanned PDFs.
    
    Tracks: drawing number, revision, title, scale, architect, status, 
    date received, superseded status, missing revisions.
    """

    def __init__(self):
        self.scanner = DrawingScanner()

    def generate(self, folder_path: Union[str, Path], 
                 output_path: Optional[Union[str, Path]] = None,
                 project_name: str = "",
                 project_ref: str = "") -> Dict:
        """Scan a folder and generate a complete drawing register."""
        results = self.scanner.scan_folder(folder_path)
        
        register = []
        dwg_groups = {}  # group by base drawing number for revision tracking
        
        for r in results:
            dd = r.get("drawing_data")
            if not dd:
                continue
            tb = r.get("title_block", {})
            sc = r.get("scale", {})
            
            dwg_num = tb.get("drawing_number", "")
            revision = tb.get("revision", "")
            
            # Strip revision from drawing number to get base
            base_num = dwg_num.rstrip("ABCDEFGHIJ0123456789").rstrip("-_/ ")
            if not base_num:
                base_num = dwg_num
            
            entry = {
                "filename": dd.filename,
                "drawing_number": dwg_num,
                "base_number": base_num,
                "revision": revision,
                "title": tb.get("title", ""),
                "scale": tb.get("scale", ""),
                "paper_size": sc.get("paper_size", ""),
                "architect": tb.get("architect", ""),
                "status": tb.get("status", ""),
                "date": tb.get("date", ""),
                "pages": dd.page_count,
                "text_blocks": dd.total_blocks,
                "received_date": self._file_date(dd.path),
                "is_current": True,  # will update below
            }
            register.append(entry)
            
            if base_num not in dwg_groups:
                dwg_groups[base_num] = []
            dwg_groups[base_num].append(entry)
        
        # Mark superseded revisions
        for base, entries in dwg_groups.items():
            if len(entries) > 1:
                sorted_entries = sorted(entries, key=lambda x: x["revision"])
                for e in sorted_entries[:-1]:
                    e["is_current"] = False
        
        # Detect missing revisions
        missing = self._detect_missing_revisions(dwg_groups)
        
        # Sort register
        register.sort(key=lambda x: (x["drawing_number"], x["revision"]))
        
        summary = {
            "total_drawings": len(register),
            "current_drawings": sum(1 for r in register if r["is_current"]),
            "superseded": sum(1 for r in register if not r["is_current"]),
            "unique_base_numbers": len(dwg_groups),
            "missing_revisions": missing,
            "architects": list(set(r["architect"] for r in register if r["architect"])),
            "register": register,
        }
        
        # Export to Excel if path provided
        if output_path:
            self._export_excel(register, missing, output_path, project_name, project_ref)
            summary["excel_path"] = str(output_path)
        
        return summary

    def _detect_missing_revisions(self, dwg_groups: Dict) -> List[Dict]:
        """Detect gaps in revision sequences."""
        missing = []
        for base, entries in dwg_groups.items():
            revs = sorted(set(e["revision"].upper() for e in entries if e["revision"]))
            if len(revs) < 2:
                continue
            # Check for gaps in letter sequence
            if all(len(r) == 1 and r.isalpha() for r in revs):
                for i in range(len(revs) - 1):
                    expected_next = chr(ord(revs[i]) + 1)
                    if revs[i + 1] != expected_next:
                        missing.append({
                            "base_number": base,
                            "missing_revision": expected_next,
                            "between": f"{revs[i]} and {revs[i+1]}",
                        })
        return missing

    def _file_date(self, filepath: str) -> str:
        """Get file modification date as received date proxy."""
        try:
            p = Path(filepath)
            mtime = p.stat().st_mtime
            return datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
        except Exception:
            return ""

    def _export_excel(self, register, missing, output_path, project_name, project_ref):
        """Export register to formatted Excel."""
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Drawing Register"
        
        # Header
        ws.merge_cells("A1:L1")
        ws["A1"] = f"DRAWING REGISTER — {project_name or 'Project'}"
        ws["A1"].font = Font(name="Arial", bold=True, size=14)
        
        ws["A2"] = f"Project Ref: {project_ref}" if project_ref else ""
        ws["A2"].font = NORMAL
        ws["D2"] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        ws["D2"].font = Font(name="Arial", size=9, color="888888")
        ws["H2"] = f"Total: {len(register)} drawings ({sum(1 for r in register if r['is_current'])} current)"
        ws["H2"].font = BOLD
        
        # Column headers
        headers = ["Drawing No.", "Rev", "Title", "Scale", "Paper", "Architect",
                   "Status", "Date", "Received", "Current?", "File", "Blocks"]
        for i, h in enumerate(headers, 1):
            cell = ws.cell(row=4, column=i, value=h)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.border = THIN
            cell.alignment = Alignment(horizontal="center")
        
        # Data rows
        for row_idx, entry in enumerate(register, 5):
            vals = [
                entry["drawing_number"], entry["revision"], entry["title"],
                entry["scale"], entry["paper_size"], entry["architect"],
                entry["status"], entry["date"], entry["received_date"],
                "CURRENT" if entry["is_current"] else "SUPERSEDED",
                entry["filename"], entry["text_blocks"],
            ]
            for col_idx, val in enumerate(vals, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=val)
                cell.font = NORMAL
                cell.border = THIN
                # Color current/superseded
                if col_idx == 10:
                    cell.font = GREEN if entry["is_current"] else RED
        
        # Missing revisions sheet
        if missing:
            ws2 = wb.create_sheet("Missing Revisions")
            ws2["A1"] = "⚠ MISSING REVISIONS DETECTED"
            ws2["A1"].font = Font(name="Arial", bold=True, size=12, color="C00000")
            headers2 = ["Base Drawing", "Missing Rev", "Between"]
            for i, h in enumerate(headers2, 1):
                cell = ws2.cell(row=3, column=i, value=h)
                cell.font = HEADER_FONT
                cell.fill = HEADER_FILL
                cell.border = THIN
            for r, m in enumerate(missing, 4):
                ws2.cell(row=r, column=1, value=m["base_number"]).font = BOLD
                ws2.cell(row=r, column=2, value=m["missing_revision"]).font = RED
                ws2.cell(row=r, column=3, value=m["between"]).font = NORMAL
        
        # Column widths
        widths = [16, 6, 25, 10, 8, 18, 18, 12, 12, 12, 40, 8]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
        
        wb.save(str(output_path))
        logger.info(f"Register exported: {output_path}")
