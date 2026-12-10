"""Extract dimensions and levels from construction drawing text blocks."""
import re
import logging
from typing import List, Dict, Tuple, Optional
from buildscan.models import TextBlock

logger = logging.getLogger(__name__)

# Level patterns: FCL +80,140 / FFL +77,290 / +85,680 Second FCL
LEVEL_PATTERN = re.compile(
    r"(FCL|FFL|SSL|DPC|TOW|BOS|TOF|BOF|CL|FL|SFL|RL)?"
    r"\s*[+]?(\d{2,3}[,.]\d{3})\b",
    re.IGNORECASE
)

# Named level patterns: +80,140 Ground FCL, Second FFL +83,280
NAMED_LEVEL_PATTERN = re.compile(
    r"(?:(Ground|First|Second|Third|Lower|Upper|Main|Lowered)\s+)?"
    r"(FCL|FFL|SSL|Ridge|Parapet)"
    r"(?:\s*[+]?(\d{2,3}[,.]\d{3}))?",
    re.IGNORECASE
)

# Dimension patterns: 1200mm, 2,550, 1.5m, 300, 2400x1200
DIMENSION_MM_PATTERN = re.compile(
    r"\b(\d{2,5})\s*(?:mm)?\b"
)

# Dimension with unit: 2.4m, 1200mm, 300mm
DIMENSION_WITH_UNIT = re.compile(
    r"\b(\d+(?:\.\d+)?)\s*(mm|m|cm)\b", re.IGNORECASE
)

# Size patterns: 1200x600, 2400×1200, 1700 x 140
SIZE_PATTERN = re.compile(
    r"\b(\d{2,5})\s*[x×X]\s*(\d{2,5})(?:\s*[x×X]\s*(\d{2,5}))?\b"
)

# Height patterns: 2550mm high, height 2350, h=300
HEIGHT_PATTERN = re.compile(
    r"(?:height|high|h)\s*[=:]?\s*(\d{3,5})\s*(?:mm)?",
    re.IGNORECASE
)

LEVEL_TYPE_MAP = {
    "FCL": "Finished Ceiling Level",
    "FFL": "Finished Floor Level",
    "SSL": "Structural Slab Level",
    "DPC": "Damp Proof Course",
    "TOW": "Top of Wall",
    "BOS": "Bottom of Slab",
    "TOF": "Top of Foundation",
    "BOF": "Bottom of Foundation",
    "CL": "Ceiling Level",
    "FL": "Floor Level",
    "SFL": "Structural Floor Level",
    "RL": "Reduced Level",
}


class DimensionExtractor:
    """Extract dimensions, levels and sizes from drawing text."""

    def extract_levels(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Extract all level references (FCL, FFL etc.) with values."""
        levels = []
        seen = set()
        
        for block in text_blocks:
            text = block.text.strip()
            
            # Try named level pattern first
            for match in NAMED_LEVEL_PATTERN.finditer(text):
                prefix = match.group(1) or ""
                level_type = match.group(2).upper()
                value = match.group(3) or ""
                
                key = f"{prefix}_{level_type}_{value}"
                if key in seen:
                    continue
                seen.add(key)
                
                entry = {
                    "type": level_type,
                    "prefix": prefix,
                    "full_name": f"{prefix} {level_type}".strip(),
                    "description": LEVEL_TYPE_MAP.get(level_type, level_type),
                    "value_raw": value,
                    "value_mm": self._parse_level_value(value) if value else None,
                    "x": block.x,
                    "y": block.y,
                    "page": block.page,
                }
                levels.append(entry)
            
            # Try simple +XX,XXX pattern
            for match in LEVEL_PATTERN.finditer(text):
                level_type = (match.group(1) or "").upper()
                value = match.group(2)
                
                key = f"{level_type}_{value}"
                if key in seen:
                    continue
                seen.add(key)
                
                if not level_type:
                    # Try to find type from surrounding text
                    level_type = self._guess_level_type(text)
                
                entry = {
                    "type": level_type or "LEVEL",
                    "prefix": "",
                    "full_name": level_type or "LEVEL",
                    "description": LEVEL_TYPE_MAP.get(level_type, "Level"),
                    "value_raw": value,
                    "value_mm": self._parse_level_value(value),
                    "x": block.x,
                    "y": block.y,
                    "page": block.page,
                }
                levels.append(entry)
        
        return levels

    def extract_sizes(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Extract W×H or W×H×D size references."""
        sizes = []
        for block in text_blocks:
            for match in SIZE_PATTERN.finditer(block.text):
                w = int(match.group(1))
                h = int(match.group(2))
                d = int(match.group(3)) if match.group(3) else None
                sizes.append({
                    "width": w,
                    "height": h,
                    "depth": d,
                    "text": match.group(0),
                    "context": block.text.strip(),
                    "x": block.x,
                    "y": block.y,
                    "page": block.page,
                })
        return sizes

    def extract_dimensions_with_units(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Extract explicit dimensioned values (e.g. 2400mm, 1.5m)."""
        dims = []
        for block in text_blocks:
            for match in DIMENSION_WITH_UNIT.finditer(block.text):
                value = float(match.group(1))
                unit = match.group(2).lower()
                mm = value if unit == "mm" else value * 1000 if unit == "m" else value * 10
                dims.append({
                    "value": value,
                    "unit": unit,
                    "value_mm": mm,
                    "context": block.text.strip(),
                    "x": block.x,
                    "y": block.y,
                    "page": block.page,
                })
        return dims

    def extract_all(self, text_blocks: List[TextBlock]) -> Dict:
        """Extract all dimension data from text blocks."""
        return {
            "levels": self.extract_levels(text_blocks),
            "sizes": self.extract_sizes(text_blocks),
            "dimensions": self.extract_dimensions_with_units(text_blocks),
        }

    @staticmethod
    def _parse_level_value(value_str: str) -> Optional[float]:
        """Parse level value like 80,140 to mm (80140.0)."""
        try:
            cleaned = value_str.replace(",", "")
            return float(cleaned)
        except (ValueError, AttributeError):
            return None

    @staticmethod
    def _guess_level_type(text: str) -> str:
        """Guess level type from surrounding text."""
        upper = text.upper()
        if "CEILING" in upper or "FCL" in upper:
            return "FCL"
        if "FLOOR" in upper or "FFL" in upper:
            return "FFL"
        if "RIDGE" in upper:
            return "RIDGE"
        if "PARAPET" in upper:
            return "PARAPET"
        return ""
