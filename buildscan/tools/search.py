"""Search across all scanned drawings by text, room, level, size."""
import logging
import re
from typing import List, Dict, Optional
from buildscan.models import TextBlock

logger = logging.getLogger(__name__)


class DrawingSearch:
    """Search across extracted drawing data."""

    def __init__(self, scan_results: List[Dict]):
        self.results = scan_results
        self._index = self._build_index()

    def _build_index(self) -> List[Dict]:
        """Build searchable index from scan results."""
        index = []
        for r in self.results:
            dd = r.get("drawing_data")
            if not dd:
                continue
            fname = dd.filename
            for page in dd.pages:
                for block in page.text_blocks:
                    index.append({
                        "text": block.text,
                        "text_lower": block.text.lower(),
                        "filename": fname,
                        "page": block.page,
                        "x": block.x,
                        "y": block.y,
                    })
        return index

    def search_text(self, query: str, case_sensitive: bool = False) -> List[Dict]:
        """Search for text across all drawings."""
        q = query if case_sensitive else query.lower()
        matches = []
        for entry in self._index:
            text = entry["text"] if case_sensitive else entry["text_lower"]
            if q in text:
                matches.append({
                    "text": entry["text"],
                    "filename": entry["filename"],
                    "page": entry["page"],
                    "x": entry["x"],
                    "y": entry["y"],
                })
        return matches

    def search_regex(self, pattern: str) -> List[Dict]:
        """Search with regex pattern."""
        compiled = re.compile(pattern, re.IGNORECASE)
        matches = []
        for entry in self._index:
            if compiled.search(entry["text"]):
                matches.append({
                    "text": entry["text"],
                    "filename": entry["filename"],
                    "page": entry["page"],
                    "match": compiled.search(entry["text"]).group(),
                })
        return matches

    def find_room(self, room_ref: str) -> List[Dict]:
        """Find which drawings contain a specific room reference."""
        return self.search_text(room_ref)

    def find_level(self, level_value: str) -> List[Dict]:
        """Find drawings containing a specific level value."""
        return self.search_text(level_value)

    def find_size(self, size_text: str) -> List[Dict]:
        """Find drawings containing a specific size."""
        return self.search_text(size_text)

    def list_all_rooms(self) -> List[Dict]:
        """Get unique list of all rooms across all drawings."""
        rooms = {}
        for r in self.results:
            for rm in r.get("rooms", []):
                ref = rm["ref"]
                if ref not in rooms:
                    rooms[ref] = rm
                    rooms[ref]["drawings"] = []
                dd = r.get("drawing_data")
                if dd:
                    rooms[ref]["drawings"].append(dd.filename)
        return sorted(rooms.values(), key=lambda x: x["ref"])

    def list_all_levels(self) -> List[Dict]:
        """Get unique list of all levels across all drawings."""
        levels = {}
        for r in self.results:
            for lv in r.get("levels", []):
                key = f"{lv['type']}_{lv['value_raw']}"
                if key not in levels:
                    levels[key] = lv
                    levels[key]["drawings"] = []
                dd = r.get("drawing_data")
                if dd:
                    levels[key]["drawings"].append(dd.filename)
        return sorted(levels.values(), key=lambda x: x.get("value_mm", 0) or 0)
