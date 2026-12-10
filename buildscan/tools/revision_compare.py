"""Compare two revisions of the same drawing — highlight changes."""
import logging
from pathlib import Path
from typing import Union, Dict, List, Tuple
from buildscan.scanner import DrawingScanner
from buildscan.models import TextBlock

logger = logging.getLogger(__name__)


class RevisionComparer:
    """Compare Rev A vs Rev B of a drawing and find differences."""

    def __init__(self):
        self.scanner = DrawingScanner()

    def compare(self, pdf_a: Union[str, Path], pdf_b: Union[str, Path]) -> Dict:
        """Compare two PDFs and return differences."""
        result_a = self.scanner.scan_file(pdf_a)
        result_b = self.scanner.scan_file(pdf_b)

        blocks_a = {b.text.strip().lower() for p in result_a["drawing_data"].pages for b in p.text_blocks if b.text.strip()}
        blocks_b = {b.text.strip().lower() for p in result_b["drawing_data"].pages for b in p.text_blocks if b.text.strip()}

        added = blocks_b - blocks_a
        removed = blocks_a - blocks_b
        unchanged = blocks_a & blocks_b

        # Compare specific data
        sizes_a = {s["text"] for s in result_a.get("sizes", [])}
        sizes_b = {s["text"] for s in result_b.get("sizes", [])}

        levels_a = {(l["type"], l["value_raw"]) for l in result_a.get("levels", [])}
        levels_b = {(l["type"], l["value_raw"]) for l in result_b.get("levels", [])}

        rooms_a = {r["ref"] for r in result_a.get("rooms", [])}
        rooms_b = {r["ref"] for r in result_b.get("rooms", [])}

        tb_a = result_a.get("title_block", {})
        tb_b = result_b.get("title_block", {})

        return {
            "file_a": Path(pdf_a).name,
            "file_b": Path(pdf_b).name,
            "rev_a": tb_a.get("revision", "?"),
            "rev_b": tb_b.get("revision", "?"),
            "summary": {
                "text_added": len(added),
                "text_removed": len(removed),
                "text_unchanged": len(unchanged),
                "change_ratio": round(len(added | removed) / max(len(blocks_a | blocks_b), 1) * 100, 1),
            },
            "text_added": sorted(added)[:50],
            "text_removed": sorted(removed)[:50],
            "sizes_added": sorted(sizes_b - sizes_a),
            "sizes_removed": sorted(sizes_a - sizes_b),
            "levels_added": sorted(levels_b - levels_a),
            "levels_removed": sorted(levels_a - levels_b),
            "rooms_added": sorted(rooms_b - rooms_a),
            "rooms_removed": sorted(rooms_a - rooms_b),
            "title_block_changes": {
                k: {"was": tb_a.get(k, ""), "now": tb_b.get(k, "")}
                for k in set(list(tb_a.keys()) + list(tb_b.keys()))
                if tb_a.get(k) != tb_b.get(k)
            },
        }

    def compare_visual(self, pdf_a: Union[str, Path], pdf_b: Union[str, Path],
                       output_path: Union[str, Path], page: int = 0, dpi: int = 150) -> str:
        """Create a visual diff image showing changes between two revisions."""
        import numpy as np
        from PIL import Image, ImageDraw
        from buildscan.extractors.pdf_extractor import PDFExtractor

        ext = PDFExtractor()
        img_a = np.array(ext.render_page(pdf_a, page, dpi))
        img_b = np.array(ext.render_page(pdf_b, page, dpi))

        # Resize to same dimensions
        h = min(img_a.shape[0], img_b.shape[0])
        w = min(img_a.shape[1], img_b.shape[1])
        img_a = img_a[:h, :w]
        img_b = img_b[:h, :w]

        # Compute difference
        import cv2
        gray_a = cv2.cvtColor(img_a, cv2.COLOR_RGB2GRAY)
        gray_b = cv2.cvtColor(img_b, cv2.COLOR_RGB2GRAY)
        diff = cv2.absdiff(gray_a, gray_b)
        _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)

        # Highlight changes on Rev B
        result = img_b.copy()
        # Red overlay on changed areas
        result[thresh > 0] = [255, 80, 80]

        # Side by side: Rev A | Diff | Rev B
        spacer = np.ones((h, 10, 3), dtype=np.uint8) * 200
        combined = np.hstack([img_a, spacer, result, spacer, img_b])

        output_path = Path(output_path)
        Image.fromarray(combined).save(str(output_path))
        logger.info(f"Visual diff saved: {output_path}")
        return str(output_path)
