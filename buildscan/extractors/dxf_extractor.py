"""Extract data from DXF/DWG AutoCAD files."""
import logging
from pathlib import Path
from typing import Union, List, Dict, Optional

from buildscan.models import TextBlock, PageData, DrawingData

logger = logging.getLogger(__name__)


class DXFExtractor:
    """Extract text, dimensions and entities from DXF files.
    
    Requires: pip install ezdxf
    DWG files need conversion to DXF first (ODA File Converter or LibreDWG).
    """

    def __init__(self):
        try:
            import ezdxf
            self._ezdxf = ezdxf
        except ImportError:
            logger.warning("ezdxf not installed. Run: pip install ezdxf")
            self._ezdxf = None

    def extract_drawing(self, dxf_path: Union[str, Path]) -> DrawingData:
        """Extract all data from a DXF file."""
        if not self._ezdxf:
            raise ImportError("ezdxf required: pip install ezdxf")
        
        dxf_path = Path(dxf_path)
        if not dxf_path.exists():
            raise FileNotFoundError(f"DXF not found: {dxf_path}")
        
        doc = self._ezdxf.readfile(str(dxf_path))
        msp = doc.modelspace()
        
        blocks = []
        dimensions = []
        
        for entity in msp:
            # Text entities
            if entity.dxftype() in ("TEXT", "MTEXT"):
                text = entity.dxf.text if entity.dxftype() == "TEXT" else entity.text
                if text and text.strip():
                    pos = entity.dxf.insert if hasattr(entity.dxf, "insert") else (0, 0, 0)
                    blocks.append(TextBlock(
                        text=text.strip(),
                        x=pos[0] if pos else 0,
                        y=pos[1] if pos else 0,
                        font_size=entity.dxf.height if hasattr(entity.dxf, "height") else 0,
                        confidence=1.0,
                    ))
            
            # Dimension entities
            elif entity.dxftype() == "DIMENSION":
                try:
                    measurement = entity.dxf.actual_measurement
                    dimensions.append({
                        "value": round(measurement, 1),
                        "text": entity.dxf.text if hasattr(entity.dxf, "text") else "",
                        "type": entity.dxf.dimtype if hasattr(entity.dxf, "dimtype") else 0,
                    })
                except Exception:
                    pass
        
        page = PageData(
            page_number=0,
            width=0, height=0,
            text_blocks=blocks,
        )
        
        metadata = {
            "format": "DXF",
            "version": str(doc.dxfversion),
            "layers": [layer.dxf.name for layer in doc.layers],
            "dimension_count": len(dimensions),
            "entity_count": len(list(msp)),
        }
        
        return DrawingData(
            path=str(dxf_path),
            filename=dxf_path.name,
            pages=[page],
            metadata=metadata,
        )

    def extract_layers(self, dxf_path: Union[str, Path]) -> List[Dict]:
        """List all layers in a DXF file."""
        if not self._ezdxf:
            raise ImportError("ezdxf required")
        doc = self._ezdxf.readfile(str(dxf_path))
        return [{"name": l.dxf.name, "color": l.dxf.color, "on": l.is_on()} for l in doc.layers]

    def extract_blocks(self, dxf_path: Union[str, Path]) -> List[Dict]:
        """List all block definitions (symbols, components)."""
        if not self._ezdxf:
            raise ImportError("ezdxf required")
        doc = self._ezdxf.readfile(str(dxf_path))
        result = []
        for block in doc.blocks:
            if not block.name.startswith("*"):  # skip anonymous
                result.append({
                    "name": block.name,
                    "entity_count": len(list(block)),
                    "base_point": tuple(block.base_point) if block.base_point else (0,0,0),
                })
        return result
