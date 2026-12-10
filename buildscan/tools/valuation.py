"""Valuation helper — compare completed works against cost plan."""
import logging
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class ValuationHelper:
    """Generate interim valuation drafts by comparing drawing data with cost plan.
    
    Workflow:
    1. Load cost plan (from Excel or dict)
    2. Input completion percentages per room/trade
    3. Generate valuation with amounts
    """

    def __init__(self):
        self.cost_plan = {}
        self.completion = {}

    def load_cost_plan(self, items: List[Dict]):
        """Load cost plan items.
        
        Each item: {ref, description, qty, unit, rate, total, trade, room}
        """
        self.cost_plan = {item["ref"]: item for item in items}

    def set_completion(self, ref: str, percent: float, notes: str = ""):
        """Set completion percentage for a cost plan item."""
        self.completion[ref] = {
            "percent": min(max(percent, 0), 100),
            "notes": notes,
            "date": datetime.now().isoformat(),
        }

    def set_room_completion(self, room_ref: str, percent: float, notes: str = ""):
        """Set completion for all items in a room."""
        for ref, item in self.cost_plan.items():
            if item.get("room", "").upper() == room_ref.upper():
                self.set_completion(ref, percent, notes)

    def set_trade_completion(self, trade: str, percent: float, notes: str = ""):
        """Set completion for all items of a trade."""
        for ref, item in self.cost_plan.items():
            if trade.lower() in item.get("trade", "").lower():
                self.set_completion(ref, percent, notes)

    def generate_valuation(self, valuation_number: int = 1,
                          retention_pct: float = 5.0,
                          previous_certified: float = 0.0) -> Dict:
        """Generate an interim valuation."""
        line_items = []
        gross_total = 0
        
        for ref, item in self.cost_plan.items():
            comp = self.completion.get(ref, {"percent": 0, "notes": ""})
            pct = comp["percent"]
            total = item.get("total", 0)
            valued = round(total * pct / 100, 2)
            gross_total += valued
            
            line_items.append({
                "ref": ref,
                "description": item.get("description", ""),
                "trade": item.get("trade", ""),
                "room": item.get("room", ""),
                "contract_sum": total,
                "completion_pct": pct,
                "valued_amount": valued,
                "notes": comp.get("notes", ""),
            })
        
        retention = round(gross_total * retention_pct / 100, 2)
        net_total = gross_total - retention
        this_certificate = net_total - previous_certified
        
        return {
            "valuation_number": valuation_number,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "line_items": line_items,
            "summary": {
                "contract_sum": sum(item.get("total", 0) for item in self.cost_plan.values()),
                "gross_valuation": gross_total,
                "retention_pct": retention_pct,
                "retention_amount": retention,
                "net_valuation": net_total,
                "previous_certified": previous_certified,
                "this_certificate": this_certificate,
            },
            "trades_summary": self._trades_summary(line_items),
            "rooms_summary": self._rooms_summary(line_items),
        }

    def _trades_summary(self, items: List[Dict]) -> List[Dict]:
        trades = {}
        for item in items:
            t = item.get("trade", "Other")
            if t not in trades:
                trades[t] = {"trade": t, "contract": 0, "valued": 0}
            trades[t]["contract"] += item["contract_sum"]
            trades[t]["valued"] += item["valued_amount"]
        
        for t in trades.values():
            t["completion_pct"] = round(t["valued"] / t["contract"] * 100, 1) if t["contract"] else 0
        
        return sorted(trades.values(), key=lambda x: x["valued"], reverse=True)

    def _rooms_summary(self, items: List[Dict]) -> List[Dict]:
        rooms = {}
        for item in items:
            r = item.get("room", "General")
            if r not in rooms:
                rooms[r] = {"room": r, "contract": 0, "valued": 0}
            rooms[r]["contract"] += item["contract_sum"]
            rooms[r]["valued"] += item["valued_amount"]
        
        for r in rooms.values():
            r["completion_pct"] = round(r["valued"] / r["contract"] * 100, 1) if r["contract"] else 0
        
        return sorted(rooms.values(), key=lambda x: x["room"])
