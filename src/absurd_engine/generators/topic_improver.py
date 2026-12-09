"""Micro-module: Randomized, Spoken-Style Topic & Title Improver for Short Reels."""

from __future__ import annotations

import hashlib
import random
from typing import Any

_CLEAR_TOPICS: tuple[dict[str, str], ...] = (
    {"niche": "business", "topic": "The 1 Mistake That Makes Customers Never Come Back", "hook_type": "curiosity"},
    {"niche": "marketing", "topic": "Your Ad Loses Everyone Before Second 3", "hook_type": "rage_bait"},
    {"niche": "everyday", "topic": "The Snooze Button Trick That Ruins Your Morning", "hook_type": "curiosity"},
    {"niche": "money", "topic": "You Spent 5,000 Rupees Without Even Noticing", "hook_type": "curiosity"},
    {"niche": "fitness", "topic": "Stop Doing 2-Hour Workouts on Day One", "hook_type": "rage_bait"},
    {"niche": "food", "topic": "The 1 Ingredient Restaurants Hide From You", "hook_type": "curiosity"},
    {"niche": "tech", "topic": "Turn Off This 1 Setting Saving Half Your Battery", "hook_type": "curiosity"},
    {"niche": "social", "topic": "Never Run Out of Things to Say Again", "hook_type": "curiosity"},
    {"niche": "shopping", "topic": "The Hidden Catch Behind 50% Off Sales", "hook_type": "rage_bait"},
    {"niche": "career", "topic": "Hard Work Alone Never Gets You Promoted", "hook_type": "rage_bait"},
    {"niche": "sleep", "topic": "Scrolling in Bed Tricks Your Brain Into Panic", "hook_type": "curiosity"},
    {"niche": "coffee", "topic": "Drinking Coffee Right After Waking Kills Energy", "hook_type": "rage_bait"},
    {"niche": "habits", "topic": "Your To-Do List Actually Makes You Procrastinate", "hook_type": "curiosity"},
    {"niche": "rent", "topic": "3 Photos That Save Your Entire Rent Deposit", "hook_type": "curiosity"},
    {"niche": "travel", "topic": "Never Book Flights on Friday Evening", "hook_type": "rage_bait"},
    {"niche": "study", "topic": "Reading Notes Twice Is the Worst Way to Study", "hook_type": "rage_bait"},
    {"niche": "cooking", "topic": "Stop Washing Mushrooms Under Running Water", "hook_type": "rage_bait"},
    {"niche": "phone", "topic": "Charging to 100% Overnight Ages Your Battery", "hook_type": "curiosity"},
    {"niche": "cars", "topic": "Warming Up Your Car for 5 Minutes Hurts It", "hook_type": "rage_bait"},
    {"niche": "focus", "topic": "A Messy Desk Actually Steals Half Your Focus", "hook_type": "curiosity"},
)


def build_clear_title_and_pov(keyword: str, seed_text: str = "") -> tuple[str, str]:
    """Return a natural, spoken-style (title, pov_overlay) without slicing headlines."""
    words = [w for w in keyword.strip().split() if w]
    if not words:
        return ("Everyday Habits That Cost You", "Most people miss this every single day")
    full_title = " ".join(w.capitalize() if w.islower() else w for w in words)
    idx = int(hashlib.md5((seed_text or full_title).lower().encode()).hexdigest(), 16)

    if len(words) >= 5:
        povs = (
            "Most people learn this the hard way",
            "Wait until you hear the real reason",
            "Nobody notices this until it is too late",
            "Try this once and watch what happens",
        )
        return full_title, povs[idx % len(povs)]

    short = " ".join(words[:3])
    title_kw = " ".join(w.capitalize() if w.islower() else w for w in short.split())
    titles = (
        f"The 1 Mistake With {title_kw}",
        f"Stop Doing {title_kw} Wrong",
        f"This Tiny {title_kw} Fix Works",
        f"What Nobody Says About {title_kw}",
    )
    povs = (
        f"You just tried {short} for the first time",
        f"Everyone gets {short} wrong at first",
        f"Wait until you see what {short} does",
    )
    return titles[idx % len(titles)], povs[idx % len(povs)]


def suggest_clear_topics(niche: str = "", count: int = 10, seed: int | None = None) -> list[dict[str, Any]]:
    """Return randomized, spoken-style topic ideas with zero repeats."""
    items = [dict(t) for t in _CLEAR_TOPICS]
    if niche.strip():
        needle = niche.strip().lower()
        filtered = [t for t in items if needle in t["niche"] or needle in t["topic"].lower()]
        if filtered:
            items = filtered
    rng = random.Random(seed) if seed is not None else random.Random()
    rng.shuffle(items)
    return items[: max(1, min(count, len(items)))]
