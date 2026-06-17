#!/usr/bin/env python3
"""
xAI Cost Tracker for BRUTHA Windows
Real-time usage and billing monitoring for xAI/Grok API calls.
Provides local tracking + optional sync with xAI Management API.
"""

import json
import time
from datetime import datetime, date
from pathlib import Path
from typing import Dict, List, Optional

# xAI Pricing (per 1M tokens) - update as needed
XAI_PRICING = {
    "grok-4.3": {"input": 1.25, "output": 2.50, "cached_input": 0.20},
    "grok-4.3-fast": {"input": 0.20, "output": 0.50, "cached_input": 0.05},
    "grok-build-0.1": {"input": 1.00, "output": 2.00, "cached_input": 0.20},
    # Add more models as released
}

USAGE_FILE = Path.home() / ".brutha" / "xai_usage.json"
BUDGET_FILE = Path.home() / ".brutha" / "xai_budget.json"

def _load_usage() -> Dict:
    if USAGE_FILE.exists():
        try:
            return json.loads(USAGE_FILE.read_text())
        except Exception:
            pass
    return {"requests": [], "daily_totals": {}, "monthly_totals": {}}

def _save_usage(data: Dict):
    USAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    USAGE_FILE.write_text(json.dumps(data, indent=2))

def _load_budget() -> Dict:
    if BUDGET_FILE.exists():
        try:
            return json.loads(BUDGET_FILE.read_text())
        except Exception:
            pass
    return {"daily_limit_usd": 5.0, "monthly_limit_usd": 50.0, "alert_threshold": 0.8}

def _save_budget(budget: Dict):
    BUDGET_FILE.parent.mkdir(parents=True, exist_ok=True)
    BUDGET_FILE.write_text(json.dumps(budget, indent=2))

def calculate_cost(model: str, input_tokens: int, output_tokens: int, cached_input_tokens: int = 0) -> float:
    """Calculate cost in USD for a request."""
    pricing = XAI_PRICING.get(model.lower(), XAI_PRICING["grok-4.3"])
    input_cost = (input_tokens / 1_000_000) * pricing["input"]
    output_cost = (output_tokens / 1_000_000) * pricing["output"]
    cached_cost = (cached_input_tokens / 1_000_000) * pricing.get("cached_input", pricing["input"] * 0.16)
    return round(input_cost + output_cost + cached_cost, 6)

def log_usage(model: str, input_tokens: int, output_tokens: int, 
              cached_input_tokens: int = 0, request_id: Optional[str] = None,
              timestamp: Optional[str] = None) -> Dict:
    """Log a new API usage entry and return the cost info."""
    cost = calculate_cost(model, input_tokens, output_tokens, cached_input_tokens)
    entry = {
        "timestamp": timestamp or datetime.now().isoformat(),
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cached_input_tokens": cached_input_tokens,
        "cost_usd": cost,
        "request_id": request_id or f"local-{int(time.time())}"
    }
    
    data = _load_usage()
    data["requests"].append(entry)
    
    # Update daily/monthly aggregates
    day = entry["timestamp"][:10]
    month = entry["timestamp"][:7]
    
    if day not in data["daily_totals"]:
        data["daily_totals"][day] = {"cost": 0.0, "tokens": 0, "requests": 0}
    if month not in data["monthly_totals"]:
        data["monthly_totals"][month] = {"cost": 0.0, "tokens": 0, "requests": 0}
    
    data["daily_totals"][day]["cost"] += cost
    data["daily_totals"][day]["tokens"] += input_tokens + output_tokens
    data["daily_totals"][day]["requests"] += 1
    
    data["monthly_totals"][month]["cost"] += cost
    data["monthly_totals"][month]["tokens"] += input_tokens + output_tokens
    data["monthly_totals"][month]["requests"] += 1
    
    # Keep only last 500 requests to avoid bloat
    if len(data["requests"]) > 500:
        data["requests"] = data["requests"][-500:]
    
    _save_usage(data)
    return entry

def get_current_stats() -> Dict:
    """Get real-time usage statistics."""
    data = _load_usage()
    budget = _load_budget()
    
    today = date.today().isoformat()
    this_month = today[:7]
    
    daily = data["daily_totals"].get(today, {"cost": 0.0, "tokens": 0, "requests": 0})
    monthly = data["monthly_totals"].get(this_month, {"cost": 0.0, "tokens": 0, "requests": 0})
    
    # Recent requests (last 10)
    recent = sorted(data["requests"], key=lambda x: x["timestamp"], reverse=True)[:10]
    
    daily_pct = min((daily["cost"] / budget["daily_limit_usd"]) * 100, 100) if budget["daily_limit_usd"] > 0 else 0
    monthly_pct = min((monthly["cost"] / budget["monthly_limit_usd"]) * 100, 100) if budget["monthly_limit_usd"] > 0 else 0
    
    return {
        "today": {**daily, "limit_usd": budget["daily_limit_usd"], "percent": round(daily_pct, 1)},
        "this_month": {**monthly, "limit_usd": budget["monthly_limit_usd"], "percent": round(monthly_pct, 1)},
        "recent_requests": recent,
        "budget": budget,
        "total_requests": len(data["requests"])
    }

def set_budget(daily_limit: float = None, monthly_limit: float = None, alert_threshold: float = None):
    """Update spending limits."""
    budget = _load_budget()
    if daily_limit is not None:
        budget["daily_limit_usd"] = daily_limit
    if monthly_limit is not None:
        budget["monthly_limit_usd"] = monthly_limit
    if alert_threshold is not None:
        budget["alert_threshold"] = alert_threshold
    _save_budget(budget)
    return budget

def check_budget_alerts() -> Optional[str]:
    """Return alert message if approaching limits."""
    stats = get_current_stats()
    budget = stats["budget"]
    alerts = []
    
    if stats["today"]["percent"] >= budget["alert_threshold"] * 100:
        alerts.append(f"Daily spend at {stats['today']['percent']}% of limit (${stats['today']['cost']:.2f} / ${budget['daily_limit_usd']:.2f})")
    
    if stats["this_month"]["percent"] >= budget["alert_threshold"] * 100:
        alerts.append(f"Monthly spend at {stats['this_month']['percent']}% of limit (${stats['this_month']['cost']:.2f} / ${budget['monthly_limit_usd']:.2f})")
    
    return " | ".join(alerts) if alerts else None

def reset_usage(confirm: bool = False):
    """Reset all usage data (use with caution)."""
    if confirm:
        _save_usage({"requests": [], "daily_totals": {}, "monthly_totals": {}})
        return True
    return False
