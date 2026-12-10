"""OCR extraction using EasyOCR for scanned drawings and photos."""
import logging
from pathlib import Path
from typing import Optional, Union, List
import numpy as np
from PIL import Image
import io

from buildscan.models import TextBlock

logger = logging.getLogger(__name__)


class OCRExtractor:
    """Extract text from images/scans using EasyOCR (local, no cloud)."""

    def __init__(self, languages=None):
        self._reader = None
        self._languages = languages or ["en"]

    @property
    def reader(self):
        """Lazy-load EasyOCR model (heavy, ~100MB first time)."""
        if self._reader is None:
            import easyocr
            logger.info("Loading EasyOCR model (first time may download ~100MB)...")
            self._reader = easyocr.Reader(self._languages, gpu=False)
            logger.info("EasyOCR model loaded.")
        return self._reader

    def extract_text(self, image_path):
        """OCR an image file and return positioned text blocks."""
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")
        img = np.array(Image.open(image_path))
        return self._ocr_array(img)

    def extract_from_pil(self, image):
        """OCR a PIL Image directly."""
        img = np.array(image)
        return self._ocr_array(img)

    def extract_from_pdf_page(self, pdf_path, page=0, dpi=200):
        """Render a PDF page and OCR it (for scanned/raster PDFs)."""
        from buildscan.extractors.pdf_extractor import PDFExtractor
        extractor = PDFExtractor()
        img = extractor.render_page(pdf_path, page=page, dpi=dpi)
        blocks = self._ocr_array(np.array(img))
        for b in blocks:
            b.page = page
        return blocks

    def _ocr_array(self, img_array):
        """Run OCR on a numpy array image."""
        results = self.reader.readtext(img_array)
        blocks = []
        for bbox_pts, text, confidence in results:
            if not text.strip():
                continue
            xs = [p[0] for p in bbox_pts]
            ys = [p[1] for p in bbox_pts]
            blocks.append(TextBlock(
                text=text.strip(),
                x=min(xs),
                y=min(ys),
                width=max(xs) - min(xs),
                height=max(ys) - min(ys),
                confidence=confidence,
            ))
        return blocks
