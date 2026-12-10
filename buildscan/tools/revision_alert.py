"""Monitor folders for new drawing revisions and alert on changes."""
import logging
import json
import hashlib
from pathlib import Path
from typing import Union, List, Dict, Optional
from datetime import datetime

from buildscan.scanner import DrawingScanner
from buildscan.tools.revision_compare import RevisionComparer

logger = logging.getLogger(__name__)


class RevisionAlert:
    """Monitor a drawing folder and detect new/changed revisions.
    
    Usage:
        alert = RevisionAlert("/path/to/drawings")
        changes = alert.check()  # first run = baseline
        # ... later, after new drawings arrive ...
        changes = alert.check()  # returns what's new/changed
    """

    def __init__(self, folder_path: Union[str, Path], state_file: Optional[str] = None):
        self.folder = Path(folder_path)
        self.state_file = Path(state_file) if state_file else self.folder / ".buildscan_state.json"
        self.scanner = DrawingScanner()
        self.comparer = RevisionComparer()

    def check(self) -> Dict:
        """Check for new or changed drawings since last scan."""
        previous = self._load_state()
        current = self._scan_current()
        
        new_drawings = []
        updated_revisions = []
        unchanged = []
        
        prev_files = {e["filename"]: e for e in previous.get("drawings", [])}
        
        for entry in current:
            fname = entry["filename"]
            if fname not in prev_files:
                new_drawings.append(entry)
            elif entry["hash"] != prev_files[fname].get("hash", ""):
                # File changed
                old = prev_files[fname]
                changes = self._describe_changes(old, entry)
                updated_revisions.append({
                    "filename": fname,
                    "old_revision": old.get("revision", ""),
                    "new_revision": entry.get("revision", ""),
                    "changes": changes,
                })
            else:
                unchanged.append(fname)
        
        # Removed drawings
        current_files = {e["filename"] for e in current}
        removed = [f for f in prev_files if f not in current_files]
        
        # Save new state
        self._save_state(current)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "folder": str(self.folder),
            "new_drawings": new_drawings,
            "updated_revisions": updated_revisions,
            "removed": removed,
            "unchanged_count": len(unchanged),
            "total_current": len(current),
            "has_changes": bool(new_drawings or updated_revisions or removed),
        }
        
        # Generate alert message
        if result["has_changes"]:
            result["alert_message"] = self._format_alert(result)
        
        return result

    def _scan_current(self) -> List[Dict]:
        """Scan folder and create state entries."""
        entries = []
        for pdf in sorted(self.folder.glob("**/*.pdf")):
            if pdf.name.startswith("."):
                continue
            try:
                result = self.scanner.scan_file(pdf)
                tb = result.get("title_block", {})
                dd = result.get("drawing_data")
                entries.append({
                    "filename": pdf.name,
                    "path": str(pdf),
                    "drawing_number": tb.get("drawing_number", ""),
                    "revision": tb.get("revision", ""),
                    "title": tb.get("title", ""),
                    "architect": tb.get("architect", ""),
                    "status": tb.get("status", ""),
                    "blocks": dd.total_blocks if dd else 0,
                    "hash": self._file_hash(pdf),
                    "scanned": datetime.now().isoformat(),
                })
            except Exception as e:
                logger.warning(f"Failed to scan {pdf.name}: {e}")
        return entries

    def _describe_changes(self, old: Dict, new: Dict) -> List[str]:
        """Describe what changed between old and new state."""
        changes = []
        if old.get("revision") != new.get("revision"):
            changes.append(f"Revision: {old.get('revision','-')} → {new.get('revision','-')}")
        if old.get("status") != new.get("status"):
            changes.append(f"Status: {old.get('status','-')} → {new.get('status','-')}")
        if abs(old.get("blocks", 0) - new.get("blocks", 0)) > 5:
            changes.append(f"Content changed ({old.get('blocks',0)} → {new.get('blocks',0)} text blocks)")
        if not changes:
            changes.append("File modified (content may have changed)")
        return changes

    def _format_alert(self, result: Dict) -> str:
        """Format a human-readable alert message."""
        lines = [f"🔔 DRAWING UPDATE — {result['folder']}",
                f"   {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                ""]
        
        if result["new_drawings"]:
            lines.append(f"📄 NEW DRAWINGS ({len(result['new_drawings'])}):")
            for d in result["new_drawings"]:
                lines.append(f"   + {d['filename']} — {d.get('drawing_number','')} {d.get('title','')}")
            lines.append("")
        
        if result["updated_revisions"]:
            lines.append(f"🔄 UPDATED REVISIONS ({len(result['updated_revisions'])}):")
            for u in result["updated_revisions"]:
                lines.append(f"   ⚡ {u['filename']}")
                for c in u["changes"]:
                    lines.append(f"      → {c}")
            lines.append("")
        
        if result["removed"]:
            lines.append(f"❌ REMOVED ({len(result['removed'])}):")
            for r in result["removed"]:
                lines.append(f"   - {r}")
        
        return "\n".join(lines)

    @staticmethod
    def _file_hash(path: Path) -> str:
        """Quick hash of file for change detection."""
        h = hashlib.md5()
        h.update(path.read_bytes()[:8192])  # first 8KB for speed
        h.update(str(path.stat().st_size).encode())
        return h.hexdigest()

    def _load_state(self) -> Dict:
        if self.state_file.exists():
            return json.loads(self.state_file.read_text())
        return {"drawings": []}

    def _save_state(self, entries: List[Dict]):
        state = {"drawings": entries, "last_scan": datetime.now().isoformat()}
        self.state_file.write_text(json.dumps(state, indent=2))
