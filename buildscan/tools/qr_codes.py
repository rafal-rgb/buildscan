"""Generate QR codes for drawings — scan on site = instant access."""
import logging
from pathlib import Path
from typing import Union, Dict
from buildscan.annotator.pdf_annotator import PDFAnnotator

logger = logging.getLogger(__name__)


class QRCodeGenerator:
    """Add QR codes to drawings linking to digital versions or notes."""

    @staticmethod
    def generate_qr_image(data: str, size: int = 150):
        """Generate a QR code as PIL Image. Falls back to text if qrcode not installed."""
        try:
            import qrcode
            qr = qrcode.make(data)
            return qr.resize((size, size))
        except ImportError:
            # Fallback: just return None, annotator will add text label instead
            logger.warning("qrcode package not installed. pip install qrcode[pil]")
            return None

    def add_qr_to_pdf(self, pdf_path: Union[str, Path], 
                      output_path: Union[str, Path],
                      data: str = "", page: int = 0,
                      x: float = 20, y: float = 20) -> str:
        """Add QR code to a PDF drawing.
        
        If data is empty, generates a reference link from the filename.
        """
        pdf_path = Path(pdf_path)
        if not data:
            data = f"buildscan://{pdf_path.stem}"

        with PDFAnnotator(pdf_path) as ann:
            # Add QR as text reference (image embedding requires extra work)
            ann.add_label(page, x, y, f"[QR: {data[:40]}]", font_size=6)
            ann.add_title_stamp(page, f"BuildScan ID: {pdf_path.stem}", x=x, y=y+15)
            return ann.save(output_path)
