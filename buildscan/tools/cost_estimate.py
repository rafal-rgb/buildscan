"""Auto-generate rough cost estimates from drawing data — UK rates."""
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

# Approximate UK London rates 2026 (£ per unit)
UK_RATES = {
    "door_internal": {"rate": 450, "unit": "nr", "desc": "Internal door, supplied and fitted"},
    "door_external": {"rate": 1200, "unit": "nr", "desc": "External door, supplied and fitted"},
    "window_standard": {"rate": 800, "unit": "nr", "desc": "Standard window, supplied and fitted"},
    "window_rooflight": {"rate": 1500, "unit": "nr", "desc": "Rooflight, supplied and fitted"},
    "plasterboard_ceiling": {"rate": 45, "unit": "m2", "desc": "Plasterboard ceiling, tape and joint"},
    "plasterboard_wall": {"rate": 35, "unit": "m2", "desc": "Plasterboard wall, tape and joint"},
    "decoration_walls": {"rate": 12, "unit": "m2", "desc": "Walls: 2 coats emulsion"},
    "decoration_ceiling": {"rate": 14, "unit": "m2", "desc": "Ceiling: 2 coats emulsion"},
    "skirting": {"rate": 18, "unit": "m", "desc": "MDF skirting, supplied and fitted"},
    "architrave": {"rate": 15, "unit": "m", "desc": "MDF architrave, supplied and fitted"},
    "floor_engineered": {"rate": 85, "unit": "m2", "desc": "Engineered timber floor"},
    "floor_tile": {"rate": 95, "unit": "m2", "desc": "Floor tiling, supplied and laid"},
    "wall_tile": {"rate": 80, "unit": "m2", "desc": "Wall tiling, supplied and laid"},
    "joinery_unit": {"rate": 2500, "unit": "nr", "desc": "Bespoke joinery unit, avg"},
}


class CostEstimator:
    """Generate rough cost estimates from scanned drawing data."""

    def estimate(self, scan_results: List[Dict]) -> Dict:
        """Generate a rough cost estimate from drawing scan data."""
        counts = {
            "doors": 0,
            "windows": 0,
            "joinery": 0,
            "rooms": 0,
        }

        for r in scan_results:
            counts["doors"] += len(r.get("doors", []))
            counts["windows"] += len(r.get("windows", []))
            counts["joinery"] += len(r.get("joinery", []))
            counts["rooms"] += len(r.get("rooms", []))

        line_items = []

        if counts["doors"] > 0:
            cost = counts["doors"] * UK_RATES["door_internal"]["rate"]
            line_items.append({
                "item": "Internal Doors",
                "qty": counts["doors"],
                "unit": "nr",
                "rate": UK_RATES["door_internal"]["rate"],
                "total": cost,
                "note": "Approximate — verify spec from door schedule",
            })

        if counts["windows"] > 0:
            cost = counts["windows"] * UK_RATES["window_standard"]["rate"]
            line_items.append({
                "item": "Windows",
                "qty": counts["windows"],
                "unit": "nr",
                "rate": UK_RATES["window_standard"]["rate"],
                "total": cost,
                "note": "Approximate — verify type and size",
            })

        if counts["joinery"] > 0:
            cost = counts["joinery"] * UK_RATES["joinery_unit"]["rate"]
            line_items.append({
                "item": "Bespoke Joinery Units",
                "qty": counts["joinery"],
                "unit": "nr",
                "rate": UK_RATES["joinery_unit"]["rate"],
                "total": cost,
                "note": "Varies widely — get quotes",
            })

        grand_total = sum(item["total"] for item in line_items)

        return {
            "line_items": line_items,
            "subtotal": grand_total,
            "contingency_10pct": round(grand_total * 0.10),
            "grand_total": round(grand_total * 1.10),
            "note": "INDICATIVE ONLY — based on element counts from drawings. "
                    "Not a professional QS valuation. Rates are London 2026 averages.",
            "counts": counts,
        }
