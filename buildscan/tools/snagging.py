"""Generate snagging/completion checklists per room from drawing data."""
import logging
from typing import List, Dict
from datetime import datetime

logger = logging.getLogger(__name__)

# Standard snagging categories for UK residential
SNAG_CATEGORIES = {
    "structure": [
        "Walls plumb and straight",
        "Ceiling level and flat",
        "Floor level",
        "No cracks in plaster",
    ],
    "joinery": [
        "Doors open/close freely",
        "Door handles operate correctly",
        "Door frames square, no gaps",
        "Skirting boards fixed, no gaps",
        "Architraves aligned",
        "Window boards level",
        "Built-in joinery: doors align, drawers smooth",
    ],
    "decoration": [
        "Walls: even finish, no brush marks",
        "Ceiling: even finish, no sags",
        "Woodwork: smooth finish, even colour",
        "No paint splashes on glass/floors",
        "Touch-up needed areas",
        "Colour correct per schedule",
    ],
    "flooring": [
        "Floor finish complete and level",
        "No scratches or damage",
        "Threshold strips fitted",
        "Skirting junction clean",
    ],
    "electrical": [
        "All sockets working",
        "All switches working",
        "Light fittings complete",
        "Dimmer controls operating",
        "Smoke/heat detectors tested",
        "Data points connected",
    ],
    "plumbing": [
        "Taps: hot left, cold right",
        "No leaks at connections",
        "Drainage flowing freely",
        "Silicone seals complete",
        "Radiators/UFH working",
    ],
    "hvac": [
        "AC unit operational",
        "Grilles clean and fitted",
        "Thermostat responding",
        "No noise/vibration",
        "Commissioning certificate",
    ],
    "glazing": [
        "Windows open/close/lock",
        "No scratches on glass",
        "Seals complete",
        "Ironmongery operating",
        "Trickle vents working",
    ],
    "external": [
        "Drainage covers level",
        "External finishes complete",
        "Landscaping per drawing",
        "External lighting working",
    ],
}


class SnaggingGenerator:
    """Generate room-by-room snagging checklists from drawing data."""

    def generate(self, scan_results: List[Dict], 
                 project_name: str = "",
                 include_categories: List[str] = None) -> Dict:
        """Generate snagging checklists for each room found in drawings."""
        
        categories = include_categories or list(SNAG_CATEGORIES.keys())
        
        # Collect all rooms
        rooms = {}
        for r in scan_results:
            for rm in r.get("rooms", []):
                ref = rm["ref"]
                if ref not in rooms:
                    rooms[ref] = {
                        "ref": ref,
                        "name": rm.get("name", ""),
                        "floor": rm.get("floor_name", ""),
                        "drawings": [],
                        "has_door": False,
                        "has_window": False,
                        "has_joinery": False,
                        "wall_finishes": set(),
                    }
                dd = r.get("drawing_data")
                if dd:
                    rooms[ref]["drawings"].append(dd.filename)
            
            # Tag rooms with elements
            for d in r.get("doors", []):
                floor = d.get("floor", -1)
                for ref, rm in rooms.items():
                    if rm.get("floor", "").startswith(str(floor)) or str(floor) in ref:
                        rm["has_door"] = True
            
            for w in r.get("windows", []):
                floor = w.get("floor", -1)
                for ref, rm in rooms.items():
                    if str(floor) in ref:
                        rm["has_window"] = True
            
            for j in r.get("joinery", []):
                floor_num = j.get("floor", -1)
                for ref, rm in rooms.items():
                    if str(floor_num) in ref:
                        rm["has_joinery"] = True
            
            for wf in r.get("wall_finishes", []):
                for ref, rm in rooms.items():
                    rm["wall_finishes"].add(wf.get("code", ""))

        # Generate checklists per room
        checklists = []
        for ref in sorted(rooms.keys()):
            rm = rooms[ref]
            items = []
            item_id = 1
            
            for cat in categories:
                if cat == "glazing" and not rm["has_window"]:
                    continue
                if cat == "external" and not ref.startswith("R0"):
                    continue  # only ground floor gets external
                
                for check in SNAG_CATEGORIES.get(cat, []):
                    items.append({
                        "id": item_id,
                        "category": cat,
                        "check": check,
                        "status": "PENDING",  # PENDING, PASS, SNAG, N/A
                        "snag_detail": "",
                        "photo_ref": "",
                        "assigned_to": "",
                        "resolved": False,
                    })
                    item_id += 1
            
            checklists.append({
                "room_ref": ref,
                "room_name": rm["name"],
                "floor": rm["floor"],
                "drawings": rm["drawings"],
                "wall_finishes": sorted(rm["wall_finishes"]),
                "total_checks": len(items),
                "items": items,
            })

        return {
            "project": project_name,
            "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "total_rooms": len(checklists),
            "total_checks": sum(c["total_checks"] for c in checklists),
            "checklists": checklists,
        }

    def export_excel(self, checklist_data: Dict, output_path: str):
        """Export snagging checklists to Excel."""
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
        
        wb = openpyxl.Workbook()
        
        THIN = Border(left=Side("thin"), right=Side("thin"), top=Side("thin"), bottom=Side("thin"))
        HDR_FILL = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        HDR_FONT = Font(name="Arial", bold=True, size=10, color="FFFFFF")
        
        # Summary sheet
        ws = wb.active
        ws.title = "Summary"
        ws["A1"] = f"SNAGGING CHECKLIST — {checklist_data.get('project', '')}"
        ws["A1"].font = Font(name="Arial", bold=True, size=14)
        ws["A2"] = f"Generated: {checklist_data.get('generated', '')}"
        ws["A3"] = f"Total rooms: {checklist_data['total_rooms']} · Total checks: {checklist_data['total_checks']}"
        
        row = 5
        for h_idx, h in enumerate(["Room Ref", "Room Name", "Floor", "Checks", "Status"], 1):
            cell = ws.cell(row=row, column=h_idx, value=h)
            cell.font = HDR_FONT
            cell.fill = HDR_FILL
            cell.border = THIN
        
        for cl in checklist_data["checklists"]:
            row += 1
            vals = [cl["room_ref"], cl["room_name"], cl["floor"], cl["total_checks"], "PENDING"]
            for i, v in enumerate(vals, 1):
                cell = ws.cell(row=row, column=i, value=v)
                cell.border = THIN
        
        # Per-room sheets
        for cl in checklist_data["checklists"][:30]:  # max 30 sheets
            sheet_name = cl["room_ref"].replace(".", "_")[:31]
            ws_room = wb.create_sheet(sheet_name)
            ws_room["A1"] = f"{cl['room_ref']} — {cl['room_name']}"
            ws_room["A1"].font = Font(name="Arial", bold=True, size=12)
            ws_room["A2"] = f"Floor: {cl['floor']} · WF: {', '.join(cl['wall_finishes'])}"
            
            row = 4
            for h_idx, h in enumerate(["#", "Category", "Check Item", "Status", "Snag Detail", "Photo", "Assigned"], 1):
                cell = ws_room.cell(row=row, column=h_idx, value=h)
                cell.font = HDR_FONT
                cell.fill = HDR_FILL
                cell.border = THIN
            
            for item in cl["items"]:
                row += 1
                vals = [item["id"], item["category"], item["check"], 
                       item["status"], item["snag_detail"], item["photo_ref"], item["assigned_to"]]
                for i, v in enumerate(vals, 1):
                    cell = ws_room.cell(row=row, column=i, value=v)
                    cell.border = THIN
            
            # Column widths
            for col, w in zip("ABCDEFG", [5, 12, 35, 10, 25, 10, 15]):
                ws_room.column_dimensions[col].width = w
        
        wb.save(output_path)
        logger.info(f"Snagging checklist exported: {output_path}")
