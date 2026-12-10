"""Read and calculate drawing scale for measurement."""
import re
import logging
from typing import Optional, Dict, Tuple, Union, List
from pathlib import Path
from buildscan.models import TextBlock

logger = logging.getLogger(__name__)

# Scale text patterns
SCALE_TEXT_PATTERN = re.compile(
    r"1\s*:\s*(\d{1,4})(?:\s*(?:@|at)\s*(A[0-4]))?", re.IGNORECASE
)

# Standard paper sizes in mm
PAPER_SIZES = {
    "A0": (1189, 841),
    "A1": (841, 594),
    "A2": (594, 420),
    "A3": (420, 297),
    "A4": (297, 210),
}


class ScaleReader:
    """Read drawing scale and convert between drawing units and real-world mm."""

    def __init__(self):
        self.scale_ratio = None     # e.g. 20 for 1:20
        self.paper_size = None      # e.g. "A3"
        self.page_width_pt = None   # PDF page width in points
        self.page_height_pt = None  # PDF page height in points
        self.px_per_mm = None       # pixels per real-world mm at given DPI

    def detect_scale(self, text_blocks: List[TextBlock],
                     page_width: float = 0, page_height: float = 0) -> Dict:
        """Auto-detect scale from drawing text and page dimensions."""
        result = {
            "scale_ratio": None,
            "scale_text": "",
            "paper_size": "",
            "page_width_pt": page_width,
            "page_height_pt": page_height,
            "px_per_mm_at_72dpi": None,
            "px_per_mm_at_200dpi": None,
        }

        # Find scale text in blocks
        for block in text_blocks:
            match = SCALE_TEXT_PATTERN.search(block.text)
            if match:
                self.scale_ratio = int(match.group(1))
                result["scale_ratio"] = self.scale_ratio
                result["scale_text"] = match.group(0)
                if match.group(2):
                    self.paper_size = match.group(2).upper()
                    result["paper_size"] = self.paper_size
                break

        # Detect paper size from page dimensions if not found
        if not self.paper_size and page_width > 0:
            self.paper_size = self._detect_paper_from_pts(page_width, page_height)
            result["paper_size"] = self.paper_size or ""

        # Calculate px per real-world mm
        if self.scale_ratio and self.paper_size and page_width > 0:
            paper_mm = PAPER_SIZES.get(self.paper_size)
            if paper_mm:
                # PDF points to paper mm ratio
                pw_mm = max(paper_mm)  # landscape width
                pts_per_paper_mm = page_width / pw_mm if pw_mm else 0
                # At scale 1:20, 1mm on paper = 20mm in reality
                # So pts_per_real_mm = pts_per_paper_mm / scale_ratio
                if pts_per_paper_mm > 0:
                    pts_per_real_mm = pts_per_paper_mm / self.scale_ratio
                    result["px_per_mm_at_72dpi"] = round(pts_per_real_mm, 4)
                    result["px_per_mm_at_200dpi"] = round(pts_per_real_mm * 200 / 72, 4)
                    self.px_per_mm = pts_per_real_mm
                    self.page_width_pt = page_width
                    self.page_height_pt = page_height

        return result

    def pts_to_mm(self, distance_pts: float) -> Optional[float]:
        """Convert a distance in PDF points to real-world mm."""
        if self.px_per_mm and self.px_per_mm > 0:
            return round(distance_pts / self.px_per_mm, 1)
        return None

    def mm_to_pts(self, distance_mm: float) -> Optional[float]:
        """Convert real-world mm to PDF points."""
        if self.px_per_mm and self.px_per_mm > 0:
            return round(distance_mm * self.px_per_mm, 2)
        return None

    def measure_between(self, x1: float, y1: float, x2: float, y2: float) -> Optional[float]:
        """Measure real-world distance (mm) between two PDF points."""
        import math
        dist_pts = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
        return self.pts_to_mm(dist_pts)

    @staticmethod
    def _detect_paper_from_pts(width_pt: float, height_pt: float) -> Optional[str]:
        """Guess paper size from PDF page dimensions in points."""
        # 1 point = 1/72 inch = 0.3528 mm
        w_mm = width_pt * 0.3528
        h_mm = height_pt * 0.3528
        big = max(w_mm, h_mm)
        small = min(w_mm, h_mm)
        
        for name, (pw, ph) in PAPER_SIZES.items():
            if abs(big - pw) < 15 and abs(small - ph) < 15:
                return name
        return None
