"""Annotate PDF drawings with dimensions, notes and overlays."""
import logging
from pathlib import Path
from typing import Union, List, Dict, Optional, Tuple
import pymupdf

logger = logging.getLogger(__name__)

# Colors (RGB 0-1)
BLUE = (0.13, 0.59, 0.95)
RED = (1.0, 0.34, 0.13)
GREEN = (0.0, 0.6, 0.0)
ORANGE = (0.93, 0.49, 0.19)
BLACK = (0, 0, 0)
WHITE = (1, 1, 1)
YELLOW_BG = (1, 1, 0.8)


class PDFAnnotator:
    """Overlay dimensions, labels and shapes on PDF drawings.
    
    NEVER modifies the original file — always saves to a new output path.
    """

    def __init__(self, pdf_path: Union[str, Path]):
        self.pdf_path = Path(pdf_path)
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {self.pdf_path}")
        self.doc = pymupdf.open(str(self.pdf_path))

    def close(self):
        """Close the document."""
        self.doc.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def save(self, output_path: Union[str, Path]) -> str:
        """Save annotated PDF to new file (never overwrites original)."""
        output_path = Path(output_path)
        if output_path.resolve() == self.pdf_path.resolve():
            raise ValueError("Cannot overwrite original PDF. Use a different output path.")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(str(output_path))
        logger.info(f"Saved annotated PDF: {output_path}")
        return str(output_path)

    def add_dimension_line(self, page: int, x1: float, y1: float,
                          x2: float, y2: float, label: str,
                          color: Tuple[float, float, float] = BLUE,
                          font_size: float = 8, offset: float = 15):
        """Draw a dimension line with label between two points."""
        pg = self.doc[page]
        
        # Main line
        pg.draw_line(pymupdf.Point(x1, y1), pymupdf.Point(x2, y2),
                     color=color, width=1.0)
        
        # End ticks (perpendicular marks)
        import math
        angle = math.atan2(y2 - y1, x2 - x1)
        tick = 5
        perp = angle + math.pi / 2
        for px, py in [(x1, y1), (x2, y2)]:
            t1 = pymupdf.Point(px + tick * math.cos(perp), py + tick * math.sin(perp))
            t2 = pymupdf.Point(px - tick * math.cos(perp), py - tick * math.sin(perp))
            pg.draw_line(t1, t2, color=color, width=1.0)
        
        # Label at midpoint
        mx = (x1 + x2) / 2
        my = (y1 + y2) / 2 - offset
        self._add_label(pg, mx, my, label, color=color, font_size=font_size)

    def add_label(self, page: int, x: float, y: float, text: str,
                  color: Tuple[float, float, float] = BLACK,
                  bg_color: Optional[Tuple[float, float, float]] = YELLOW_BG,
                  font_size: float = 8):
        """Add a text label with optional background."""
        pg = self.doc[page]
        self._add_label(pg, x, y, text, color=color, bg_color=bg_color, font_size=font_size)

    def add_rectangle(self, page: int, x: float, y: float,
                      width: float, height: float, label: str = "",
                      color: Tuple[float, float, float] = BLUE,
                      fill_opacity: float = 0.15):
        """Draw a rectangle overlay (e.g. for plenum box, FCU position)."""
        pg = self.doc[page]
        rect = pymupdf.Rect(x, y, x + width, y + height)
        
        # Fill with transparency
        fill_color = color
        pg.draw_rect(rect, color=color, width=1.5)
        # Semi-transparent fill using shape
        shape = pg.new_shape()
        shape.draw_rect(rect)
        shape.finish(color=color, fill=fill_color, fill_opacity=fill_opacity, width=1.5)
        shape.commit()
        
        # Label
        if label:
            self._add_label(pg, x + 3, y + 3, label, color=color, font_size=7)

    def add_arrow(self, page: int, x1: float, y1: float,
                  x2: float, y2: float, label: str = "",
                  color: Tuple[float, float, float] = BLUE):
        """Draw an arrow from (x1,y1) to (x2,y2) with optional label."""
        pg = self.doc[page]
        pg.draw_line(pymupdf.Point(x1, y1), pymupdf.Point(x2, y2),
                     color=color, width=1.5)
        
        # Arrowhead
        import math
        angle = math.atan2(y2 - y1, x2 - x1)
        head_len = 8
        for da in [0.4, -0.4]:
            hx = x2 - head_len * math.cos(angle - da)
            hy = y2 - head_len * math.sin(angle - da)
            pg.draw_line(pymupdf.Point(x2, y2), pymupdf.Point(hx, hy),
                        color=color, width=1.5)
        
        if label:
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2 - 10
            self._add_label(pg, mx, my, label, color=color, font_size=7)

    def add_level_marker(self, page: int, x: float, y: float,
                        level_type: str, value: str,
                        color: Tuple[float, float, float] = RED):
        """Add a level marker (FCL/FFL triangle + value)."""
        pg = self.doc[page]
        
        # Triangle marker
        shape = pg.new_shape()
        shape.draw_line(pymupdf.Point(x - 5, y), pymupdf.Point(x + 5, y))
        shape.draw_line(pymupdf.Point(x + 5, y), pymupdf.Point(x, y - 8))
        shape.draw_line(pymupdf.Point(x, y - 8), pymupdf.Point(x - 5, y))
        shape.finish(color=color, fill=color, width=0.8)
        shape.commit()
        
        # Label
        label = f"{level_type} +{value}"
        self._add_label(pg, x + 8, y - 5, label, color=color, font_size=7)

    def add_title_stamp(self, page: int, text: str, x: float = 20, y: float = 20):
        """Add a title/revision stamp at top of drawing."""
        pg = self.doc[page]
        self._add_label(pg, x, y, text, color=BLACK,
                       bg_color=(1, 1, 0.6), font_size=10, bold=True)

    def overlay_auto_levels(self, page: int, levels: List[Dict],
                           scale_px_per_mm: Optional[float] = None):
        """Automatically overlay detected level markers on the drawing."""
        for lv in levels:
            if lv.get("page") != page:
                continue
            x = lv.get("x", 50)
            y = lv.get("y", 50)
            lt = lv.get("type", "LEVEL")
            val = lv.get("value_raw", "")
            color = RED if "FCL" in lt else GREEN if "FFL" in lt else ORANGE
            self.add_level_marker(page, x - 20, y, lt, val, color=color)

    def overlay_auto_sizes(self, page: int, sizes: List[Dict]):
        """Automatically overlay detected size labels."""
        for s in sizes:
            if s.get("page") != page:
                continue
            x = s.get("x", 0)
            y = s.get("y", 0)
            label = s.get("text", "")
            self.add_label(page, x, y - 12, f"[{label}]", color=BLUE, font_size=7)

    def _add_label(self, pg, x: float, y: float, text: str,
                   color=(0, 0, 0), bg_color=None, font_size: float = 8,
                   bold: bool = False):
        """Internal: add text with optional background box."""
        fontname = "helv"
        
        # Estimate text width
        char_width = font_size * 0.5
        text_width = len(text) * char_width + 6
        text_height = font_size + 6
        
        if bg_color:
            rect = pymupdf.Rect(x - 2, y - 2, x + text_width, y + text_height)
            shape = pg.new_shape()
            shape.draw_rect(rect)
            shape.finish(color=None, fill=bg_color, fill_opacity=0.85, width=0)
            shape.commit()
        
        # Insert text
        pg.insert_text(pymupdf.Point(x + 1, y + font_size),
                      text, fontname=fontname, fontsize=font_size, color=color)
