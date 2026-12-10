"""Parse NBS/specification documents alongside drawings."""
import re
import logging
from typing import List, Dict
from buildscan.models import TextBlock

logger = logging.getLogger(__name__)

# NBS/specification section patterns
NBS_SECTION_PATTERN = re.compile(
    r"\b([A-Z]\d{2}(?:/\d{1,3})?(?:\s*[-–]\s*.+)?)\b"
)

# Material specification patterns
MATERIAL_PATTERNS = {
    "insulation": re.compile(r"(?:kingspan|celotex|rockwool|knauf|isover|PIR|phenolic|mineral wool)", re.IGNORECASE),
    "plasterboard": re.compile(r"(?:gyproc|british gypsum|fermacell|aquapanel|fireline|soundbloc)", re.IGNORECASE),
    "timber": re.compile(r"(?:softwood|hardwood|oak|walnut|engineered timber|CLT|glulam|C16|C24|TR26)", re.IGNORECASE),
    "steel": re.compile(r"(?:steelwork|universal beam|UB|UC|SHS|RHS|CHS|\d+x\d+x\d+\s*UB)", re.IGNORECASE),
    "concrete": re.compile(r"(?:concrete|C\d{2}/\d{2}|RC\d{2}|reinforced concrete)", re.IGNORECASE),
    "roofing": re.compile(r"(?:slate|tile|zinc|lead|single ply|EPDM|GRP|felt|membrane)", re.IGNORECASE),
    "paint": re.compile(r"(?:RAL\s*\d{4}|farrow|little greene|dulux|emulsion|eggshell|gloss)", re.IGNORECASE),
    "sanitaryware": re.compile(r"(?:duravit|villeroy|hansgrohe|grohe|vola|lefroy|dornbracht)", re.IGNORECASE),
    "ironmongery": re.compile(r"(?:ironmongery|door furniture|handle|lock|hinge|closer)", re.IGNORECASE),
}

# RAL color references
RAL_PATTERN = re.compile(r"RAL\s*\.?\s*(\d{4})", re.IGNORECASE)

# Fire rating patterns  
FIRE_RATING_PATTERN = re.compile(
    r"(\d{2,3})\s*(?:min(?:ute)?s?)?\s*(?:fire\s*)?(?:rat(?:ed|ing)|resistance|integrity|REI|EI|E)",
    re.IGNORECASE
)

# Acoustic rating
ACOUSTIC_PATTERN = re.compile(
    r"(\d{2,3})\s*(?:dB|Rw|DnT,w)", re.IGNORECASE
)

# U-value
UVALUE_PATTERN = re.compile(
    r"[Uu][-\s]?value\s*[:=]?\s*(\d+\.\d{1,3})\s*W/m", re.IGNORECASE
)


class SpecificationParser:
    """Extract specification data from NBS documents and drawing notes."""

    def extract_materials(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Find all material references."""
        materials = []
        for block in text_blocks:
            text = block.text
            for mat_type, pattern in MATERIAL_PATTERNS.items():
                matches = pattern.findall(text)
                for match in matches:
                    materials.append({
                        "type": mat_type,
                        "reference": match if isinstance(match, str) else match[0],
                        "context": text.strip()[:80],
                        "page": block.page,
                    })
        return materials

    def extract_ral_colors(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Find all RAL color references."""
        colors = []
        seen = set()
        for block in text_blocks:
            for match in RAL_PATTERN.finditer(block.text):
                ral = match.group(1)
                if ral not in seen:
                    seen.add(ral)
                    colors.append({
                        "ral": f"RAL {ral}",
                        "context": block.text.strip()[:80],
                        "page": block.page,
                    })
        return colors

    def extract_fire_ratings(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Find fire rating specifications."""
        ratings = []
        for block in text_blocks:
            for match in FIRE_RATING_PATTERN.finditer(block.text):
                ratings.append({
                    "minutes": int(match.group(1)),
                    "text": match.group(0),
                    "context": block.text.strip()[:80],
                    "page": block.page,
                })
        return ratings

    def extract_acoustic_ratings(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Find acoustic performance specifications."""
        ratings = []
        for block in text_blocks:
            for match in ACOUSTIC_PATTERN.finditer(block.text):
                ratings.append({
                    "value_db": int(match.group(1)),
                    "text": match.group(0),
                    "context": block.text.strip()[:80],
                    "page": block.page,
                })
        return ratings

    def extract_u_values(self, text_blocks: List[TextBlock]) -> List[Dict]:
        """Find thermal U-value specifications."""
        values = []
        for block in text_blocks:
            for match in UVALUE_PATTERN.finditer(block.text):
                values.append({
                    "u_value": float(match.group(1)),
                    "context": block.text.strip()[:80],
                    "page": block.page,
                })
        return values

    def extract_all(self, text_blocks: List[TextBlock]) -> Dict:
        """Extract all specification data."""
        return {
            "materials": self.extract_materials(text_blocks),
            "ral_colors": self.extract_ral_colors(text_blocks),
            "fire_ratings": self.extract_fire_ratings(text_blocks),
            "acoustic_ratings": self.extract_acoustic_ratings(text_blocks),
            "u_values": self.extract_u_values(text_blocks),
        }
