"""Recognize room names and references from construction drawings."""
import re
import logging
from typing import List, Dict
from buildscan.models import TextBlock

logger = logging.getLogger(__name__)

# Room reference patterns: R0.01, R1.07, R2.02
ROOM_REF_PATTERN = re.compile(r"\bR(\d)\.(\d{2})\b")

# Room names commonly found in UK residential drawings
ROOM_TYPES = [
    "kitchen", "pantry", "utility", "laundry", "wc", "cloakroom",
    "living", "dining", "family room", "breakfast", "study", "office", "library",
    "hall", "hallway", "entrance", "porch", "vestibule", "landing", "corridor",
    "bedroom", "master bedroom", "dressing", "dressing room", "en suite", "ensuite",
    "bathroom", "shower", "shower room",
    "playroom", "tv room", "cinema", "gym",
    "garage", "store", "storage", "loft", "attic",
    "balcony", "terrace", "garden",
]

# Floor patterns
FLOOR_PATTERN = re.compile(
    r"\b(ground|first|second|third|lower ground|upper ground|basement|loft|roof)\s*floor\b",
    re.IGNORECASE
)

# Door/window refs: D0.08, W1.05
DOOR_PATTERN = re.compile(r"\bD(\d)\.(\d{2})\b")
WINDOW_PATTERN = re.compile(r"\bW(\d)\.(\d{2})\b")

# Wall finish codes: WF25, WF29
WALL_FINISH_PATTERN = re.compile(r"\bWF(\d{2})\b")

# Joinery refs: J0.01, J1.07, J2.03
JOINERY_PATTERN = re.compile(r"\bJ(\d)\.(\d{2})\b")


class RoomParser:
    """Extract room information from drawing text blocks."""

    def extract_rooms(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Find all room references with names and positions."""
        rooms = []
        seen = set()

        for block in text_blocks:
            text = block.text.strip()
            
            # Match R0.01 style references
            match = ROOM_REF_PATTERN.search(text)
            if match:
                floor = int(match.group(1))
                room_num = int(match.group(2))
                ref = f"R{floor}.{room_num:02d}"
                
                if ref in seen:
                    continue
                seen.add(ref)
                
                # Try to find room name in same or adjacent text
                name = self._extract_room_name(text, ref)
                
                rooms.append({
                    "ref": ref,
                    "floor": floor,
                    "floor_name": self._floor_name(floor),
                    "room_number": room_num,
                    "name": name,
                    "full_text": text,
                    "x": block.x,
                    "y": block.y,
                    "page": block.page,
                })
        
        return rooms

    def extract_doors(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Find all door references."""
        items = []
        for block in text_blocks:
            for match in DOOR_PATTERN.finditer(block.text):
                ref = f"D{match.group(1)}.{match.group(2)}"
                items.append({"ref": ref, "floor": int(match.group(1)), 
                            "x": block.x, "y": block.y, "page": block.page})
        return items

    def extract_windows(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Find all window references."""
        items = []
        for block in text_blocks:
            for match in WINDOW_PATTERN.finditer(block.text):
                ref = f"W{match.group(1)}.{match.group(2)}"
                items.append({"ref": ref, "floor": int(match.group(1)),
                            "x": block.x, "y": block.y, "page": block.page})
        return items

    def extract_joinery(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Find all joinery references."""
        items = []
        for block in text_blocks:
            for match in JOINERY_PATTERN.finditer(block.text):
                ref = f"J{match.group(1)}.{match.group(2)}"
                items.append({"ref": ref, "floor": int(match.group(1)),
                            "context": block.text.strip(),
                            "x": block.x, "y": block.y, "page": block.page})
        return items

    def extract_wall_finishes(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Find all wall finish codes."""
        items = []
        seen = set()
        for block in text_blocks:
            for match in WALL_FINISH_PATTERN.finditer(block.text):
                code = f"WF{match.group(1)}"
                if code not in seen:
                    seen.add(code)
                    items.append({"code": code, "context": block.text.strip(),
                                "x": block.x, "y": block.y, "page": block.page})
        return items

    def extract_all(self, text_blocks: List[TextBlock]) -> Dict:
        """Extract all room-related data."""
        return {
            "rooms": self.extract_rooms(text_blocks),
            "doors": self.extract_doors(text_blocks),
            "windows": self.extract_windows(text_blocks),
            "joinery": self.extract_joinery(text_blocks),
            "wall_finishes": self.extract_wall_finishes(text_blocks),
        }

    @staticmethod
    def _extract_room_name(text: str, ref: str) -> str:
        """Try to extract room name from text containing a room ref."""
        # Remove the ref itself
        remaining = text.replace(ref, "").strip()
        # Remove common prefixes/suffixes
        for prefix in ["Elevation", "elevation", "Section", "Detail"]:
            remaining = re.sub(rf"\b{prefix}\s*[A-Z]?\b", "", remaining)
        remaining = remaining.strip(" _-./")
        # Check against known room types
        lower = remaining.lower()
        for rt in ROOM_TYPES:
            if rt in lower:
                return remaining
        return remaining if len(remaining) > 2 else ""

    @staticmethod
    def _floor_name(floor: int) -> str:
        names = {0: "Ground Floor", 1: "First Floor", 2: "Second Floor", 3: "Third Floor"}
        return names.get(floor, f"Floor {floor}")
