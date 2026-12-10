"""BuildScan MCP Server — expose BuildScan tools to AI agents (Hermes, Claude, etc.)."""
import json
import sys
import logging
from pathlib import Path
from typing import Union

logger = logging.getLogger(__name__)


class BuildScanMCP:
    """MCP (Model Context Protocol) server for BuildScan.
    
    Exposes BuildScan capabilities as tools that AI agents can call.
    Run with: python -m buildscan.mcp_server
    """

    def __init__(self):
        from buildscan.scanner import DrawingScanner
        from buildscan.tools.search import DrawingSearch
        from buildscan.tools.material_list import MaterialListGenerator
        from buildscan.tools.cost_estimate import CostEstimator
        from buildscan.tools.measure import MeasureTool
        from buildscan.tools.revision_compare import RevisionComparer
        
        self.scanner = DrawingScanner()
        self.material_gen = MaterialListGenerator()
        self.cost_estimator = CostEstimator()
        self.comparer = RevisionComparer()
        self._scan_cache = {}  # path -> results

    def get_tools(self):
        """Return MCP tool definitions."""
        return [
            {
                "name": "buildscan_scan_file",
                "description": "Scan a single PDF construction drawing and extract all data: title block, dimensions, levels, rooms, doors, windows, joinery, wall finishes, scale.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "pdf_path": {"type": "string", "description": "Absolute path to PDF file"}
                    },
                    "required": ["pdf_path"]
                }
            },
            {
                "name": "buildscan_scan_folder",
                "description": "Scan all PDF drawings in a folder. Returns index of all drawings with extracted data.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "folder_path": {"type": "string", "description": "Absolute path to folder"},
                        "recursive": {"type": "boolean", "description": "Scan subfolders too", "default": True}
                    },
                    "required": ["folder_path"]
                }
            },
            {
                "name": "buildscan_search",
                "description": "Search for text across all previously scanned drawings. Find rooms, dimensions, specs, any text.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Text to search for"},
                        "folder_path": {"type": "string", "description": "Folder to scan (if not already cached)"}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "buildscan_get_levels",
                "description": "Get all structural levels (FCL, FFL, etc.) from a drawing or folder of drawings.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "PDF file or folder path"}
                    },
                    "required": ["path"]
                }
            },
            {
                "name": "buildscan_get_rooms",
                "description": "Get all rooms with references (R0.01 format) from drawings.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "PDF file or folder path"}
                    },
                    "required": ["path"]
                }
            },
            {
                "name": "buildscan_get_sizes",
                "description": "Get all W×H and W×H×D size references from drawings (FCU dims, grille sizes, etc.).",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "PDF file or folder path"}
                    },
                    "required": ["path"]
                }
            },
            {
                "name": "buildscan_materials",
                "description": "Generate material list (doors, windows, joinery counts) from scanned drawings.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "PDF file or folder path"}
                    },
                    "required": ["path"]
                }
            },
            {
                "name": "buildscan_cost_estimate",
                "description": "Generate rough UK London cost estimate from scanned drawing data.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "PDF file or folder path"}
                    },
                    "required": ["path"]
                }
            },
            {
                "name": "buildscan_compare_revisions",
                "description": "Compare two revisions of a drawing. Returns added/removed text, sizes, levels.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "pdf_a": {"type": "string", "description": "Path to older revision"},
                        "pdf_b": {"type": "string", "description": "Path to newer revision"}
                    },
                    "required": ["pdf_a", "pdf_b"]
                }
            },
            {
                "name": "buildscan_measure",
                "description": "Measure real-world distance between two PDF points, given the drawing scale.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "pdf_path": {"type": "string", "description": "Path to PDF"},
                        "x1": {"type": "number"}, "y1": {"type": "number"},
                        "x2": {"type": "number"}, "y2": {"type": "number"},
                    },
                    "required": ["pdf_path", "x1", "y1", "x2", "y2"]
                }
            },
            {
                "name": "buildscan_export_excel",
                "description": "Export scan results to Excel workbook.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Folder of PDFs to scan"},
                        "output": {"type": "string", "description": "Output Excel path"}
                    },
                    "required": ["path", "output"]
                }
            },
        ]

    def call_tool(self, name, arguments):
        """Execute an MCP tool call."""
        try:
            if name == "buildscan_scan_file":
                result = self.scanner.scan_file(arguments["pdf_path"])
                return self._serialize_scan(result)
            
            elif name == "buildscan_scan_folder":
                results = self.scanner.scan_folder(
                    arguments["folder_path"],
                    recursive=arguments.get("recursive", True)
                )
                self._scan_cache[arguments["folder_path"]] = results
                return [self._serialize_scan(r) for r in results]
            
            elif name == "buildscan_search":
                results = self._get_cached_or_scan(arguments.get("folder_path"))
                if not results:
                    return {"error": "No drawings scanned. Provide folder_path."}
                from buildscan.tools.search import DrawingSearch
                search = DrawingSearch(results)
                return search.search_text(arguments["query"])[:50]
            
            elif name == "buildscan_get_levels":
                results = self._ensure_scanned(arguments["path"])
                all_levels = []
                for r in results:
                    for lv in r.get("levels", []):
                        lv["drawing"] = r.get("drawing_data").filename if r.get("drawing_data") else ""
                        all_levels.append(lv)
                return all_levels
            
            elif name == "buildscan_get_rooms":
                results = self._ensure_scanned(arguments["path"])
                all_rooms = []
                for r in results:
                    for rm in r.get("rooms", []):
                        rm["drawing"] = r.get("drawing_data").filename if r.get("drawing_data") else ""
                        all_rooms.append(rm)
                return all_rooms
            
            elif name == "buildscan_get_sizes":
                results = self._ensure_scanned(arguments["path"])
                all_sizes = []
                for r in results:
                    for s in r.get("sizes", []):
                        s["drawing"] = r.get("drawing_data").filename if r.get("drawing_data") else ""
                        all_sizes.append(s)
                return all_sizes
            
            elif name == "buildscan_materials":
                results = self._ensure_scanned(arguments["path"])
                return self.material_gen.generate(results)
            
            elif name == "buildscan_cost_estimate":
                results = self._ensure_scanned(arguments["path"])
                return self.cost_estimator.estimate(results)
            
            elif name == "buildscan_compare_revisions":
                return self.comparer.compare(arguments["pdf_a"], arguments["pdf_b"])
            
            elif name == "buildscan_measure":
                result = self.scanner.scan_file(arguments["pdf_path"])
                sc = result.get("scale", {})
                px_per_mm = sc.get("px_per_mm_at_72dpi")
                if not px_per_mm:
                    return {"error": "Could not detect scale from drawing"}
                import math
                dist_pts = math.sqrt(
                    (arguments["x2"] - arguments["x1"])**2 + 
                    (arguments["y2"] - arguments["y1"])**2
                )
                dist_mm = round(dist_pts / px_per_mm, 1)
                return {"distance_mm": dist_mm, "distance_m": round(dist_mm/1000, 3), "scale": sc}
            
            elif name == "buildscan_export_excel":
                out = self.scanner.scan_and_export(
                    arguments["path"],
                    output_excel=arguments["output"]
                )
                return out
            
            else:
                return {"error": f"Unknown tool: {name}"}
        
        except Exception as e:
            return {"error": str(e)}

    def _ensure_scanned(self, path):
        """Scan a file or folder, using cache if available."""
        p = Path(path)
        if str(p) in self._scan_cache:
            return self._scan_cache[str(p)]
        if p.is_file():
            results = [self.scanner.scan_file(p)]
        elif p.is_dir():
            results = self.scanner.scan_folder(p)
        else:
            return []
        self._scan_cache[str(p)] = results
        return results

    def _get_cached_or_scan(self, folder_path=None):
        """Get cached results or scan if folder provided."""
        if folder_path:
            return self._ensure_scanned(folder_path)
        # Return any cached results
        for results in self._scan_cache.values():
            return results
        return []

    @staticmethod
    def _serialize_scan(result):
        """Make scan result JSON-serializable."""
        dd = result.get("drawing_data")
        return {
            "filename": dd.filename if dd else "",
            "total_blocks": dd.total_blocks if dd else 0,
            "page_count": dd.page_count if dd else 0,
            "title_block": result.get("title_block", {}),
            "scale": result.get("scale", {}),
            "levels": result.get("levels", []),
            "sizes": result.get("sizes", []),
            "rooms": result.get("rooms", []),
            "doors": result.get("doors", []),
            "windows": result.get("windows", []),
            "joinery": result.get("joinery", []),
            "wall_finishes": result.get("wall_finishes", []),
        }


# STDIO MCP protocol handler
def run_stdio_server():
    """Run as MCP server over stdin/stdout (JSON-RPC 2.0)."""
    server = BuildScanMCP()
    
    for line in sys.stdin:
        try:
            msg = json.loads(line.strip())
        except json.JSONDecodeError:
            continue
        
        method = msg.get("method", "")
        msg_id = msg.get("id")
        params = msg.get("params", {})
        
        if method == "initialize":
            response = {
                "jsonrpc": "2.0", "id": msg_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {"name": "buildscan", "version": "0.1.0"},
                    "capabilities": {"tools": {"listChanged": False}},
                }
            }
        elif method == "tools/list":
            response = {
                "jsonrpc": "2.0", "id": msg_id,
                "result": {"tools": server.get_tools()}
            }
        elif method == "tools/call":
            tool_name = params.get("name", "")
            tool_args = params.get("arguments", {})
            result = server.call_tool(tool_name, tool_args)
            response = {
                "jsonrpc": "2.0", "id": msg_id,
                "result": {"content": [{"type": "text", "text": json.dumps(result, default=str)}]}
            }
        elif method == "notifications/initialized":
            continue
        else:
            response = {
                "jsonrpc": "2.0", "id": msg_id,
                "error": {"code": -32601, "message": f"Unknown method: {method}"}
            }
        
        sys.stdout.write(json.dumps(response) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    run_stdio_server()
