"""Micro-module: Topic & Script Categorization by Duration Tier and Niche."""

from __future__ import annotations

import re
from typing import Any


def categorize_duration(duration_seconds: int) -> dict[str, Any]:
    """Classify script duration into micro_punch (<=10s), short_reel (11-25s), or deep_story (26s+)."""
    sec = max(4, int(duration_seconds))
    if sec <= 10:
        return {
            "tier": "micro_punch",
            "label": "Micro Punch (<=10s)",
            "ideal_beats": 4,
            "target_words": round(sec * 2.3),
            "pacing_note": "Single sharp hook, 2 quick escalations, 1 decisive payoff.",
        }
    if sec <= 25:
        return {
            "tier": "short_reel",
            "label": "Short Reel (11-25s)",
            "ideal_beats": 4,
            "target_words": round(sec * 2.3),
            "pacing_note": "Open-loop hook, rising twist, relatable proof, clear payoff.",
        }
    return {
        "tier": "deep_story",
        "label": "Deep Story (26s+)",
        "ideal_beats": 6,
        "target_words": round(sec * 2.3),
        "pacing_note": "Multi-beat narrative arc with concrete steps worth saving.",
    }


def categorize_topic(topic: str, intent: str = "") -> str:
    """Group any topic into a clean content category."""
    low = f"{topic} {intent}".lower()
    if re.search(r"\b(coffee|tea|chai|pasta|maggi|noodles|pizza|menu|meal|food|air fryer)\b", low):
        return "food_and_drink"
    if re.search(r"\b(wi-?fi|phone|battery|earbuds|charging|checkout|app|tech)\b", low):
        return "tech_and_gear"
    if re.search(r"\b(rent|deposit|grocery|cart|email|interview|cab|split|office|marketing|ad)\b", low):
        return "money_and_work"
    if re.search(r"\b(flight|airport|impression|chat|workout|shoe|gym|travel)\b", low):
        return "travel_and_social"
    return "daily_habits"
