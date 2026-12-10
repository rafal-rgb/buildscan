"""Generate material lists from drawing data."""
import logging
from typing import List, Dict
from collections import Counter

logger = logging.getLogger(__name__)


class MaterialListGenerator:
    """Auto-generate material lists from scanned drawing data."""

    def generate(self, scan_results: List[Dict]) -> Dict:
        """Generate material counts from all scanned drawings."""
        doors = Counter()
        windows = Counter()
        joinery = Counter()
        wall_finishes = Counter()
        sizes = []

        for r in scan_results:
            for d in r.get("doors", []):
                doors[d["ref"]] += 1
            for w in r.get("windows", []):
                windows[w["ref"]] += 1
            for j in r.get("joinery", []):
                joinery[j["ref"]] += 1
            for wf in r.get("wall_finishes", []):
                wall_finishes[wf["code"]] += 1
            for s in r.get("sizes", []):
                sizes.append(s)

        return {
            "doors": {
                "count": len(doors),
                "items": [{"ref": ref, "mentions": cnt} for ref, cnt in sorted(doors.items())],
            },
            "windows": {
                "count": len(windows),
                "items": [{"ref": ref, "mentions": cnt} for ref, cnt in sorted(windows.items())],
            },
            "joinery": {
                "count": len(joinery),
                "items": [{"ref": ref, "mentions": cnt} for ref, cnt in sorted(joinery.items())],
            },
            "wall_finishes": {
                "count": len(wall_finishes),
                "items": [{"code": code, "mentions": cnt} for code, cnt in sorted(wall_finishes.items())],
            },
            "unique_sizes": len(set(s["text"] for s in sizes)),
            "all_sizes": [{"size": s["text"], "context": s["context"][:60]} for s in sizes],
        }
