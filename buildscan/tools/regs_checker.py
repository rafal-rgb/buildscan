"""Basic UK Building Regulations checker — flag potential issues."""
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

# UK Building Regulations key thresholds (Approved Documents)
UK_REGS = {
    "min_ceiling_height_habitable": 2300,  # mm, Part B/K guidance
    "min_ceiling_height_bathroom": 2100,   # mm
    "min_door_width_accessible": 775,      # mm, Part M
    "min_door_width_internal": 686,        # mm (2'3")
    "min_window_area_ratio": 0.10,         # 10% of floor area (Part L/F)
    "max_travel_distance_escape": 9000,    # mm single direction (Part B)
    "min_stair_width": 800,               # mm (Part K)
    "max_stair_pitch": 42,                # degrees (Part K)
    "min_headroom_stair": 2000,           # mm (Part K)
}


class RegsChecker:
    """Basic UK Building Regulations compliance checker.
    
    DISCLAIMER: This is NOT a substitute for professional Building Control
    assessment. It flags obvious potential issues only.
    """

    def check(self, scan_results: List[Dict], ceiling_heights: Dict = None) -> Dict:
        """Run basic checks against UK Building Regs.
        
        Args:
            scan_results: BuildScan scan results
            ceiling_heights: Optional dict of room_ref -> height_mm from site measurements
        """
        issues = []
        warnings = []
        passes = []

        # Check ceiling heights if provided
        if ceiling_heights:
            for room_ref, height in ceiling_heights.items():
                if height < UK_REGS["min_ceiling_height_habitable"]:
                    issues.append({
                        "reg": "Approved Document K",
                        "room": room_ref,
                        "issue": f"Ceiling height {height}mm < {UK_REGS['min_ceiling_height_habitable']}mm minimum",
                        "severity": "HIGH",
                    })
                elif height < 2400:
                    warnings.append({
                        "reg": "Best practice",
                        "room": room_ref,
                        "issue": f"Ceiling height {height}mm is low (industry standard ≥2400mm)",
                        "severity": "LOW",
                    })
                else:
                    passes.append(f"{room_ref}: ceiling height {height}mm ✓")

        # Check door widths from sizes
        for r in scan_results:
            for d in r.get("doors", []):
                ref = d.get("ref", "")
                # Flag if we can find associated size
                for s in r.get("sizes", []):
                    if ref.lower() in s.get("context", "").lower():
                        w = s.get("width", 0)
                        if 0 < w < UK_REGS["min_door_width_internal"]:
                            issues.append({
                                "reg": "Approved Document M / K",
                                "element": ref,
                                "issue": f"Door width {w}mm < {UK_REGS['min_door_width_internal']}mm minimum",
                                "severity": "MEDIUM",
                            })

        # Count rooms without windows (potential Part F / Part L issue)
        all_rooms = set()
        rooms_with_windows = set()
        for r in scan_results:
            for rm in r.get("rooms", []):
                all_rooms.add(rm["ref"])
            for w in r.get("windows", []):
                # Find which room this window is in (approximate by floor)
                floor = w.get("floor", -1)
                for rm in r.get("rooms", []):
                    if rm.get("floor") == floor:
                        rooms_with_windows.add(rm["ref"])

        rooms_no_windows = all_rooms - rooms_with_windows
        for rm in rooms_no_windows:
            if any(x in rm.lower() for x in ["wc", "bath", "store", "hall", "land"]):
                continue  # These rooms may not need windows
            warnings.append({
                "reg": "Approved Document F / L",
                "room": rm,
                "issue": "No window detected — verify natural ventilation / daylighting",
                "severity": "LOW",
            })

        return {
            "issues": issues,
            "warnings": warnings,
            "passes": passes,
            "summary": {
                "critical_issues": len([i for i in issues if i.get("severity") == "HIGH"]),
                "total_issues": len(issues),
                "total_warnings": len(warnings),
                "total_passes": len(passes),
            },
            "disclaimer": "INDICATIVE ONLY — not a Building Control assessment. "
                         "All items must be verified by a qualified professional.",
        }
