"""Confidence scoring for extracted data — flag uncertain values for review."""
import logging
import re
from typing import List, Dict

logger = logging.getLogger(__name__)


class ConfidenceScorer:
    """Score confidence of extracted data and flag items needing manual review."""

    # Thresholds
    HIGH = 0.9
    MEDIUM = 0.6
    LOW = 0.3

    def score_title_block(self, title_block: Dict) -> Dict:
        """Score confidence of title block extraction."""
        scores = {}
        
        dwg = title_block.get("drawing_number", "")
        if re.match(r"\d{4}[/_-]", dwg):
            scores["drawing_number"] = {"value": dwg, "confidence": self.HIGH, "flag": ""}
        elif dwg:
            scores["drawing_number"] = {"value": dwg, "confidence": self.MEDIUM, "flag": "Pattern doesn't match standard"}
        else:
            scores["drawing_number"] = {"value": "", "confidence": self.LOW, "flag": "NOT FOUND — manual review"}
        
        scale = title_block.get("scale", "")
        if re.match(r"1:\d{1,4}", scale):
            scores["scale"] = {"value": scale, "confidence": self.HIGH, "flag": ""}
        else:
            scores["scale"] = {"value": scale, "confidence": self.LOW if not scale else self.MEDIUM, 
                              "flag": "NOT FOUND" if not scale else "Unusual format"}
        
        arch = title_block.get("architect", "")
        scores["architect"] = {
            "value": arch, 
            "confidence": self.HIGH if arch else self.LOW,
            "flag": "" if arch else "NOT FOUND"
        }
        
        return scores

    def score_level(self, level: Dict) -> float:
        """Score confidence of a level extraction."""
        score = 0.5  # base
        
        # Has a known type (FCL, FFL etc.)
        if level.get("type") in ("FCL", "FFL", "SSL", "RIDGE", "PARAPET"):
            score += 0.3
        
        # Has a valid value
        value = level.get("value_mm")
        if value and 50000 < value < 100000:  # reasonable building level range
            score += 0.2
        elif value:
            score -= 0.1  # unusual value
        
        return min(score, 1.0)

    def score_size(self, size: Dict) -> float:
        """Score confidence of a size extraction."""
        w = size.get("width", 0)
        h = size.get("height", 0)
        
        # Reasonable construction dimensions
        if 10 <= w <= 10000 and 10 <= h <= 10000:
            return self.HIGH
        elif w > 0 and h > 0:
            return self.MEDIUM
        return self.LOW

    def score_all(self, scan_result: Dict) -> Dict:
        """Score all extractions and return items needing review."""
        needs_review = []
        
        # Title block
        tb_scores = self.score_title_block(scan_result.get("title_block", {}))
        for field, data in tb_scores.items():
            if data["confidence"] < self.MEDIUM:
                needs_review.append({
                    "type": "title_block",
                    "field": field,
                    "value": data["value"],
                    "confidence": data["confidence"],
                    "flag": data["flag"],
                })
        
        # Levels
        for lv in scan_result.get("levels", []):
            conf = self.score_level(lv)
            lv["confidence"] = conf
            if conf < self.MEDIUM:
                needs_review.append({
                    "type": "level",
                    "value": f"{lv.get('type', '')} +{lv.get('value_raw', '')}",
                    "confidence": conf,
                    "flag": "Unusual value or missing type",
                })
        
        # Sizes
        for s in scan_result.get("sizes", []):
            conf = self.score_size(s)
            s["confidence"] = conf
            if conf < self.MEDIUM:
                needs_review.append({
                    "type": "size",
                    "value": s.get("text", ""),
                    "confidence": conf,
                    "flag": "Unusual dimensions",
                })
        
        return {
            "total_items": (
                len(scan_result.get("levels", [])) +
                len(scan_result.get("sizes", [])) +
                len(scan_result.get("rooms", []))
            ),
            "needs_review": needs_review,
            "review_count": len(needs_review),
            "confidence_summary": {
                "high": sum(1 for n in needs_review if n["confidence"] >= self.HIGH),
                "medium": sum(1 for n in needs_review if self.LOW < n["confidence"] < self.HIGH),
                "low": sum(1 for n in needs_review if n["confidence"] <= self.LOW),
            }
        }
