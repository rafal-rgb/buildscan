"""Measure distances on scaled drawings."""
import math
import logging
from typing import Optional, Tuple
from buildscan.annotator.scale_reader import ScaleReader

logger = logging.getLogger(__name__)


class MeasureTool:
    """Measure real-world distances on scaled construction drawings.
    
    Usage:
        tool = MeasureTool(scale_ratio=20, paper_size="A3", page_width_pt=1190.55)
        distance_mm = tool.measure(x1_pt, y1_pt, x2_pt, y2_pt)
    """

    def __init__(self, scale_ratio: int = 20, paper_size: str = "A3",
                 page_width_pt: float = 0, page_height_pt: float = 0):
        self.scale = ScaleReader()
        self.scale.scale_ratio = scale_ratio
        self.scale.paper_size = paper_size
        
        if page_width_pt > 0:
            # Calculate px_per_mm
            paper_sizes = {"A0": 1189, "A1": 841, "A2": 594, "A3": 420, "A4": 297}
            pw_mm = paper_sizes.get(paper_size, 420)
            pts_per_paper_mm = page_width_pt / pw_mm
            self.scale.px_per_mm = pts_per_paper_mm / scale_ratio

    def measure(self, x1: float, y1: float, x2: float, y2: float) -> Optional[float]:
        """Measure real-world distance in mm between two points (in PDF pts)."""
        return self.scale.measure_between(x1, y1, x2, y2)

    def measure_horizontal(self, x1: float, x2: float) -> Optional[float]:
        """Measure horizontal distance."""
        return self.scale.pts_to_mm(abs(x2 - x1))

    def measure_vertical(self, y1: float, y2: float) -> Optional[float]:
        """Measure vertical distance."""
        return self.scale.pts_to_mm(abs(y2 - y1))

    def area_m2(self, width_mm: float, height_mm: float) -> float:
        """Calculate area in m² from mm dimensions."""
        return round((width_mm / 1000) * (height_mm / 1000), 2)

    def perimeter_m(self, width_mm: float, height_mm: float) -> float:
        """Calculate perimeter in m from mm dimensions."""
        return round(2 * (width_mm + height_mm) / 1000, 2)
