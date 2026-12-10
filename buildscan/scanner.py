"""Main BuildScan scanner — scans a folder of drawings and extracts all data."""
import logging
from pathlib import Path
from typing import Union, List, Dict, Optional

from buildscan.extractors.pdf_extractor import PDFExtractor
from buildscan.parsers.title_block import TitleBlockParser
from buildscan.parsers.dimensions import DimensionExtractor
from buildscan.parsers.rooms import RoomParser
from buildscan.annotator.scale_reader import ScaleReader

logger = logging.getLogger(__name__)


class DrawingScanner:
    """Scan construction drawings and extract structured data."""

    def __init__(self):
        self.pdf_extractor = PDFExtractor()
        self.title_parser = TitleBlockParser()
        self.dim_extractor = DimensionExtractor()
        self.room_parser = RoomParser()
        self.scale_reader = ScaleReader()

    def scan_file(self, pdf_path: Union[str, Path]) -> Dict:
        """Scan a single PDF drawing and return all extracted data."""
        pdf_path = Path(pdf_path)
        logger.info(f"Scanning: {pdf_path.name}")

        drawing = self.pdf_extractor.extract_drawing(pdf_path)
        blocks = [b for p in drawing.pages for b in p.text_blocks]

        pw = drawing.pages[0].width if drawing.pages else 0
        ph = drawing.pages[0].height if drawing.pages else 0

        title_block = self.title_parser.parse(blocks, pw, ph)
        dim_data = self.dim_extractor.extract_all(blocks)
        room_data = self.room_parser.extract_all(blocks)
        scale_data = self.scale_reader.detect_scale(blocks, pw, ph)

        return {
            "drawing_data": drawing,
            "title_block": title_block,
            "scale": scale_data,
            "levels": dim_data["levels"],
            "sizes": dim_data["sizes"],
            "dimensions": dim_data["dimensions"],
            "rooms": room_data["rooms"],
            "doors": room_data["doors"],
            "windows": room_data["windows"],
            "joinery": room_data["joinery"],
            "wall_finishes": room_data["wall_finishes"],
        }

    def scan_folder(self, folder_path: Union[str, Path],
                    extensions: tuple = (".pdf",),
                    recursive: bool = True) -> List[Dict]:
        """Scan all drawings in a folder."""
        folder = Path(folder_path)
        if not folder.is_dir():
            raise NotADirectoryError(f"Not a directory: {folder}")

        results = []
        pattern = "**/*" if recursive else "*"
        
        files = sorted([
            f for f in folder.glob(pattern)
            if f.suffix.lower() in extensions and not f.name.startswith(".")
        ])

        logger.info(f"Found {len(files)} drawings in {folder}")

        for pdf_file in files:
            try:
                result = self.scan_file(pdf_file)
                results.append(result)
            except Exception as e:
                logger.warning(f"Failed to scan {pdf_file.name}: {e}")
                results.append({
                    "drawing_data": None,
                    "error": str(e),
                    "filename": pdf_file.name,
                })

        return results

    def scan_and_export(self, folder_path: Union[str, Path],
                       output_excel: Optional[Union[str, Path]] = None,
                       output_json: Optional[Union[str, Path]] = None) -> Dict:
        """Scan a folder and export results to Excel and/or JSON."""
        results = self.scan_folder(folder_path)
        
        output = {"drawings_scanned": len(results), "files": {}}

        if output_excel:
            from buildscan.exporters.excel_export import ExcelExporter
            exp = ExcelExporter()
            path = exp.export_drawings(results, output_excel)
            output["files"]["excel"] = path

        if output_json:
            from buildscan.exporters.json_export import JSONExporter
            exp = JSONExporter()
            path = exp.export_drawings(results, output_json)
            output["files"]["json"] = path

        return output
