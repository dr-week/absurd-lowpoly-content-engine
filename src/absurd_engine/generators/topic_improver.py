"""Micro-module: Clear, Jargon-Free Topic & Title Improver for Everyday Audiences."""

from __future__ import annotations

import hashlib
from typing import Any

_CLEAR_TOPICS: tuple[dict[str, str], ...] = (
    {"niche": "business", "topic": "Why Small Shops Lose Repeat Customers", "hook_type": "curiosity", "hook": "Why do first-time buyers never come back?"},
    {"niche": "marketing", "topic": "Why Most Ads Get Skipped in 2 Seconds", "hook_type": "rage_bait", "hook": "Your slow logo intro kills the whole ad."},
    {"niche": "everyday", "topic": "Why We Always Oversleep After One Snooze", "hook_type": "curiosity", "hook": "Why does five more minutes feel like two hours?"},
    {"niche": "money", "topic": "Where Your Monthly Salary Quietly Disappears", "hook_type": "curiosity", "hook": "Small daily habits cost more than big bills."},
    {"niche": "fitness", "topic": "Why Everyone Quits the Gym in Week Two", "hook_type": "rage_bait", "hook": "Starting with a two-hour workout is a mistake."},
    {"niche": "food", "topic": "Why Restaurant Food Tastes Better Than Home", "hook_type": "curiosity", "hook": "One simple kitchen trick changes the entire dish."},
    {"niche": "tech", "topic": "Why Your Phone Battery Dies at 20 Percent", "hook_type": "curiosity", "hook": "One background setting drains half your battery daily."},
    {"niche": "social", "topic": "How to Stop Awkward Silences in 3 Seconds", "hook_type": "curiosity", "hook": "One simple question keeps any conversation flowing."},
    {"niche": "shopping", "topic": "Why Big Discounts Often Mean Cheap Quality", "hook_type": "rage_bait", "hook": "Fifty percent off usually hides a real catch."},
    {"niche": "career", "topic": "Why Good Workers Get Passed Over for Promotions", "hook_type": "rage_bait", "hook": "Working quietly never gets your effort noticed."},
)


def build_clear_title_and_pov(keyword: str, seed_text: str = "") -> tuple[str, str]:
    """Return a plain-English, immediately understandable (title, pov_overlay)."""
    words = [w for w in keyword.strip().split() if w]
    short = " ".join(words[:4]) or "Everyday Habits"
    title_kw = " ".join(w.capitalize() if w.islower() else w for w in short.split())
    idx = int(hashlib.md5((seed_text or title_kw).lower().encode()).hexdigest(), 16)

    titles = (
        f"The Real Reason {title_kw} Fails",
        f"What Nobody Tells You About {title_kw}",
        f"How {title_kw} Actually Works",
        f"The Simple Fix for {title_kw}",
    )
    povs = (
        f"The mistake almost everyone makes with {short}",
        f"What actually happens when you try {short}",
        f"Why {short} feels harder than it should",
    )
    return titles[idx % len(titles)], povs[idx % len(povs)]


def suggest_clear_topics(niche: str = "", count: int = 10) -> list[dict[str, Any]]:
    """Return easy-to-understand, relatable topic ideas with clear hooks."""
    items = list(_CLEAR_TOPICS)
    if niche.strip():
        needle = niche.strip().lower()
        filtered = [t for t in items if needle in t["niche"] or needle in t["topic"].lower()]
        if filtered:
            items = filtered
    return items[: max(1, min(count, len(items)))]
