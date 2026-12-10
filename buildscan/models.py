"""BuildScan data models for construction drawing extraction."""
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Tuple
from pathlib import Path


@dataclass
class TextBlock:
    """A block of text extracted from a drawing with position data."""
    text: str
    x: float = 0.0
    y: float = 0.0
    width: float = 0.0
    height: float = 0.0
    font_name: str = ""
    font_size: float = 0.0
    page: int = 0
    confidence: float = 1.0

    @property
    def bbox(self) -> Tuple[float, float, float, float]:
        return (self.x, self.y, self.x + self.width, self.y + self.height)

    @property
    def center(self) -> Tuple[float, float]:
        return (self.x + self.width / 2, self.y + self.height / 2)


@dataclass
class PageData:
    """Data for a single page/sheet of a drawing."""
    page_number: int
    width: float
    height: float
    rotation: int = 0
    text_blocks: List[TextBlock] = field(default_factory=list)

    @property
    def full_text(self) -> str:
        return "\n".join(tb.text for tb in self.text_blocks if tb.text.strip())

    @property
    def block_count(self) -> int:
        return len(self.text_blocks)


@dataclass
class DrawingData:
    """Complete extracted data from a construction drawing file."""
    path: str
    filename: str
    pages: List[PageData] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)

    @property
    def page_count(self) -> int:
        return len(self.pages)

    @property
    def total_blocks(self) -> int:
        return sum(p.block_count for p in self.pages)

    @property
    def full_text(self) -> str:
        return "\n\n".join(p.full_text for p in self.pages)
