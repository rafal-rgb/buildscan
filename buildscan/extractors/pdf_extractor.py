"""PDF text extraction using PyMuPDF — zero cloud cost."""
import logging
from pathlib import Path
from typing import Optional, Union
import pymupdf
from PIL import Image
import io

from buildscan.models import TextBlock, PageData, DrawingData

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extract text and metadata from vector PDF construction drawings."""

    def extract_text_blocks(self, pdf_path: Union[str, Path]) -> list:
        """Extract all text blocks with position data from every page."""
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        blocks: list[TextBlock] = []
        try:
            doc = pymupdf.open(str(pdf_path))
            for page_num, page in enumerate(doc):
                text_dict = page.get_text("dict", flags=pymupdf.TEXT_PRESERVE_WHITESPACE)
                for block in text_dict.get("blocks", []):
                    if block.get("type") != 0:  # text blocks only
                        continue
                    for line in block.get("lines", []):
                        for span in line.get("spans", []):
                            text = span.get("text", "").strip()
                            if not text:
                                continue
                            bbox = span.get("bbox", (0, 0, 0, 0))
                            blocks.append(TextBlock(
                                text=text,
                                x=bbox[0],
                                y=bbox[1],
                                width=bbox[2] - bbox[0],
                                height=bbox[3] - bbox[1],
                                font_name=span.get("font", ""),
                                font_size=span.get("size", 0),
                                page=page_num,
                                confidence=1.0,
                            ))
            doc.close()
        except Exception as e:
            logger.error(f"Failed to extract from {pdf_path}: {e}")
            raise
        return blocks

    def extract_pages(self, pdf_path: Union[str, Path]) -> list:
        """Extract page-level data with text blocks."""
        pdf_path = Path(pdf_path)
        blocks = self.extract_text_blocks(pdf_path)

        doc = pymupdf.open(str(pdf_path))
        pages: list[PageData] = []
        for page_num, page in enumerate(doc):
            page_blocks = [b for b in blocks if b.page == page_num]
            pages.append(PageData(
                page_number=page_num,
                width=page.rect.width,
                height=page.rect.height,
                rotation=page.rotation,
                text_blocks=page_blocks,
            ))
        doc.close()
        return pages

    def extract_drawing(self, pdf_path: Union[str, Path]) -> DrawingData:
        """Full extraction: pages, blocks, metadata."""
        pdf_path = Path(pdf_path)
        pages = self.extract_pages(pdf_path)
        metadata = self.get_metadata(pdf_path)
        return DrawingData(
            path=str(pdf_path),
            filename=pdf_path.name,
            pages=pages,
            metadata=metadata,
        )

    def get_metadata(self, pdf_path: Union[str, Path]) -> dict:
        """Extract PDF metadata (title, author, dates)."""
        pdf_path = Path(pdf_path)
        doc = pymupdf.open(str(pdf_path))
        meta = doc.metadata or {}
        result = {
            "title": meta.get("title", ""),
            "author": meta.get("author", ""),
            "subject": meta.get("subject", ""),
            "creator": meta.get("creator", ""),
            "producer": meta.get("producer", ""),
            "creation_date": meta.get("creationDate", ""),
            "mod_date": meta.get("modDate", ""),
            "page_count": doc.page_count,
        }
        doc.close()
        return result

    def render_page(self, pdf_path: Union[str, Path], page: int = 0, dpi: int = 200) -> Image.Image:
        """Render a PDF page to a PIL Image."""
        doc = pymupdf.open(str(pdf_path))
        if page >= doc.page_count:
            raise ValueError(f"Page {page} out of range (0-{doc.page_count-1})")
        pg = doc[page]
        mat = pymupdf.Matrix(dpi / 72, dpi / 72)
        pix = pg.get_pixmap(matrix=mat)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        doc.close()
        return img

    def has_text_layer(self, pdf_path: Union[str, Path]) -> bool:
        """Check if PDF has an extractable text layer (vector) or needs OCR."""
        blocks = self.extract_text_blocks(pdf_path)
        return len(blocks) > 5  # arbitrary threshold
