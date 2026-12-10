"""Link drawings to the emails that transmitted them — audit trail."""
import logging
import re
import json
from pathlib import Path
from typing import Union, List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class EmailDrawingLinker:
    """Link construction drawings to their transmittal emails.
    
    Maintains a registry: which drawing came from which email, when, 
    with what instructions. Essential for contractual records.
    
    Data sources:
    - Drawing filenames (often contain date + sender info)
    - Email metadata (if available from Outlook/mail client)
    - Manual entries
    """

    def __init__(self, registry_path: Optional[Union[str, Path]] = None):
        self.registry_path = Path(registry_path) if registry_path else None
        self.links = []

    def add_link(self, drawing_number: str, filename: str,
                 sender_email: str = "", sender_name: str = "",
                 date_received: str = "", subject: str = "",
                 instructions: str = "", transmittal_ref: str = ""):
        """Add a drawing-to-email link."""
        self.links.append({
            "drawing_number": drawing_number,
            "filename": filename,
            "sender_email": sender_email,
            "sender_name": sender_name,
            "date_received": date_received or datetime.now().strftime("%Y-%m-%d"),
            "subject": subject,
            "instructions": instructions,
            "transmittal_ref": transmittal_ref,
            "logged": datetime.now().isoformat(),
        })

    def auto_link_from_filename(self, filename: str) -> Dict:
        """Try to extract email/sender info from filename conventions.
        
        Common patterns:
        - "8 Dec 26_10WHA_ 2405_internal elevations - Rileys 2.pdf"
        - "Re__AC_Grille (1)/2382_M_201_C3.pdf"
        - "From_Dan@carverfarshi_2405_921A.pdf"
        """
        result = {
            "filename": filename,
            "date_guess": "",
            "project_guess": "",
            "drawing_number_guess": "",
        }
        
        # Date pattern in filename
        date_match = re.search(
            r"(\d{1,2})\s*(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s*(\d{2,4})",
            filename, re.IGNORECASE
        )
        if date_match:
            result["date_guess"] = f"{date_match.group(1)} {date_match.group(2)} {date_match.group(3)}"
        
        # Project code
        proj_match = re.search(r"(10WHA|34LG|52MR|\d{2}[A-Z]{2,4})", filename, re.IGNORECASE)
        if proj_match:
            result["project_guess"] = proj_match.group(1)
        
        # Drawing number
        dwg_match = re.search(r"(\d{4}[/_-](?:[A-Z]_?)?\d{2,4}(?:[/_-][A-Z]\d?)?)", filename)
        if dwg_match:
            result["drawing_number_guess"] = dwg_match.group(1)
        
        # Sender from "Re__" or "From_" prefix
        sender_match = re.search(r"(?:Re__|From_|FW_)(.+?)(?:[/_]|\.pdf)", filename)
        if sender_match:
            result["sender_guess"] = sender_match.group(1).replace("_", " ")
        
        return result

    def find_by_drawing(self, drawing_number: str) -> List[Dict]:
        """Find all email links for a drawing number."""
        return [l for l in self.links if drawing_number.lower() in l["drawing_number"].lower()]

    def find_by_sender(self, sender: str) -> List[Dict]:
        """Find all drawings from a specific sender."""
        s = sender.lower()
        return [l for l in self.links 
                if s in l.get("sender_email", "").lower() or s in l.get("sender_name", "").lower()]

    def find_by_date(self, date_str: str) -> List[Dict]:
        """Find drawings received on a specific date."""
        return [l for l in self.links if l.get("date_received", "").startswith(date_str)]

    def get_audit_trail(self, drawing_number: str) -> str:
        """Get a formatted audit trail for a drawing."""
        links = self.find_by_drawing(drawing_number)
        if not links:
            return f"No transmittal records for {drawing_number}"
        
        lines = [f"AUDIT TRAIL — {drawing_number}", "=" * 40]
        for l in sorted(links, key=lambda x: x.get("date_received", "")):
            lines.append(f"Date: {l['date_received']}")
            lines.append(f"From: {l['sender_name']} <{l['sender_email']}>")
            lines.append(f"Subject: {l['subject']}")
            if l.get("instructions"):
                lines.append(f"Instructions: {l['instructions']}")
            if l.get("transmittal_ref"):
                lines.append(f"Transmittal: {l['transmittal_ref']}")
            lines.append(f"File: {l['filename']}")
            lines.append("-" * 40)
        return "\n".join(lines)

    def save(self, path: Optional[Union[str, Path]] = None):
        """Save registry to JSON."""
        p = Path(path) if path else self.registry_path
        if p:
            p.write_text(json.dumps(self.links, indent=2))
            logger.info(f"Registry saved: {p}")

    def load(self, path: Optional[Union[str, Path]] = None):
        """Load registry from JSON."""
        p = Path(path) if path else self.registry_path
        if p and p.exists():
            self.links = json.loads(p.read_text())
            logger.info(f"Loaded {len(self.links)} links from {p}")
