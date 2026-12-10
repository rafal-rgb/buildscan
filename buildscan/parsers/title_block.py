"""Parse title block data from construction drawings (UK format)."""
import re
import logging
from typing import Optional, List, Dict
from buildscan.models import TextBlock

logger = logging.getLogger(__name__)

# Common UK architectural practices
KNOWN_PRACTICES = {
    "carver farshi": "Carver Farshi LLP",
    "carverfarshi": "Carver Farshi LLP",
    "carnell warren": "Carnell Warren",
    "carnellwarren": "Carnell Warren",
}

# Drawing number patterns: 2405_300A, 2382_M_202_C0, 2405/J/100
DWG_NUM_PATTERN = re.compile(
    r"\b(\d{4}[/_-](?:[A-Z]_?)?\d{2,4}(?:[/_-][A-Z]\d?)?(?:[/_-]\d{2})?)\b", re.IGNORECASE
)

# Revision patterns: Rev A, Rev 01, -A, C0, C1
REVISION_PATTERN = re.compile(
    r"(?:rev(?:ision)?[\s.:]*([A-Z]\d?|\d{1,2})|[_-]([A-Z]\d?)$)", re.IGNORECASE
)

# Scale patterns: 1:20 @ A3, 1:50 @ A2, NTS
SCALE_PATTERN = re.compile(
    r"(1\s*:\s*\d{1,4})(?:\s*(?:@|at)\s*(A[0-4]))?|\b(NTS)\b", re.IGNORECASE
)

# Date patterns: 17.11.25, 28.05.26, 2026-06-17
DATE_PATTERN = re.compile(
    r"(\d{1,2}[./]\d{1,2}[./]\d{2,4}|\d{4}-\d{2}-\d{2})"
)


class TitleBlockParser:
    """Extract drawing metadata from title block text blocks."""

    def parse(self, text_blocks: List[TextBlock], page_width: float = 0, page_height: float = 0) -> Dict:
        """Parse title block from positioned text blocks.
        
        Title blocks are typically in the bottom-right corner of the drawing.
        """
        result = {
            "drawing_number": "",
            "revision": "",
            "title": "",
            "scale": "",
            "paper_size": "",
            "date": "",
            "architect": "",
            "project": "",
            "client": "",
            "status": "",  # FOR TENDER, FOR CONSTRUCTION, etc.
        }

        # Title block is usually in bottom 25% and right 60% of page
        if page_width > 0 and page_height > 0:
            tb_blocks = [b for b in text_blocks 
                        if b.y > page_height * 0.70 or b.x > page_width * 0.50]
        else:
            tb_blocks = text_blocks

        all_text = " ".join(b.text for b in tb_blocks)
        all_text_full = " ".join(b.text for b in text_blocks)

        # Drawing number
        for block in tb_blocks:
            match = DWG_NUM_PATTERN.search(block.text)
            if match:
                result["drawing_number"] = match.group(1)
                break
        
        # If not found in title block area, search all text
        if not result["drawing_number"]:
            match = DWG_NUM_PATTERN.search(all_text_full)
            if match:
                result["drawing_number"] = match.group(1)

        # Revision
        for block in tb_blocks:
            match = REVISION_PATTERN.search(block.text)
            if match:
                result["revision"] = match.group(1) or match.group(2) or ""
                break

        # Scale
        match = SCALE_PATTERN.search(all_text)
        if match:
            result["scale"] = match.group(1) or match.group(3) or ""
            if match.group(2):
                result["paper_size"] = match.group(2)

        # Date
        dates = DATE_PATTERN.findall(all_text)
        if dates:
            result["date"] = dates[0]

        # Architect / Practice
        lower_text = all_text.lower()
        for key, name in KNOWN_PRACTICES.items():
            if key in lower_text:
                result["architect"] = name
                break

        # Project name — look for text near "project" label
        for i, block in enumerate(tb_blocks):
            if "project" in block.text.lower() and i + 1 < len(tb_blocks):
                result["project"] = tb_blocks[i + 1].text.strip()
                break

        # Drawing title — look for "drawing title" label
        for i, block in enumerate(tb_blocks):
            if "drawing title" in block.text.lower():
                # Title is usually the next block or nearby
                for j in range(i + 1, min(i + 4, len(tb_blocks))):
                    candidate = tb_blocks[j].text.strip()
                    if candidate and len(candidate) > 3 and candidate.lower() not in ("project", "scale", "rev"):
                        result["title"] = candidate
                        break
                break

        # Client
        for i, block in enumerate(tb_blocks):
            if "client" in block.text.lower() and i + 1 < len(tb_blocks):
                result["client"] = tb_blocks[i + 1].text.strip()
                break

        # Status (FOR TENDER, FOR CONSTRUCTION, PRELIMINARY)
        for block in text_blocks:
            upper = block.text.upper().strip()
            if upper in ("FOR TENDER", "FOR CONSTRUCTION", "PRELIMINARY", "DRAFT", "ISSUED FOR CONSTRUCTION"):
                result["status"] = upper
                break
            if "FOR TENDER" in upper:
                result["status"] = "FOR TENDER"
                break
            if "FOR CONSTRUCTION" in upper or "ISSUED FOR CONSTRUCTION" in upper:
                result["status"] = "FOR CONSTRUCTION"
                break

        return result
