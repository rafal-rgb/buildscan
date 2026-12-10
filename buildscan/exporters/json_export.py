"""Export extracted drawing data to JSON."""
import json
import logging
from pathlib import Path
from typing import List, Dict, Union

logger = logging.getLogger(__name__)


class JSONExporter:
    """Export BuildScan results to JSON file."""

    def export_drawings(self, drawings: List[Dict], output_path: Union[str, Path]) -> str:
        """Export scan results to JSON."""
        output_path = Path(output_path)
        
        # Make serializable
        clean = []
        for d in drawings:
            entry = {
                "filename": d.get("drawing_data").filename if d.get("drawing_data") else "",
                "title_block": d.get("title_block", {}),
                "levels": d.get("levels", []),
                "sizes": d.get("sizes", []),
                "rooms": d.get("rooms", []),
                "doors": d.get("doors", []),
                "windows": d.get("windows", []),
                "joinery": d.get("joinery", []),
                "wall_finishes": d.get("wall_finishes", []),
            }
            clean.append(entry)
        
        with open(output_path, "w") as f:
            json.dump(clean, f, indent=2, default=str)
        
        logger.info(f"Exported to {output_path}")
        return str(output_path)
