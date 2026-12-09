"""Micro-module: Spoken-Style, Jargon-Free Topic & Title Improver for Short Reels."""

from __future__ import annotations

import hashlib
from typing import Any

_CLEAR_TOPICS: tuple[dict[str, str], ...] = (
    {"niche": "business", "topic": "The 1 Mistake That Makes Customers Never Come Back", "hook_type": "curiosity", "hook": "A customer buys once—and then vanishes forever."},
    {"niche": "marketing", "topic": "Your Ad Loses Everyone Before Second 3", "hook_type": "rage_bait", "hook": "Your slow logo intro just killed the sale."},
    {"niche": "everyday", "topic": "The Snooze Button Trick That Ruins Your Morning", "hook_type": "curiosity", "hook": "Hitting snooze once actually makes you twice as tired."},
    {"niche": "money", "topic": "You Spent 5,000 Rupees Without Even Noticing", "hook_type": "curiosity", "hook": "Small daily taps drain more cash than big bills."},
    {"niche": "fitness", "topic": "Stop Doing 2-Hour Workouts on Day One", "hook_type": "rage_bait", "hook": "Two-hour gym sessions on day one make you quit."},
    {"niche": "food", "topic": "The 1 Ingredient Restaurants Hide From You", "hook_type": "curiosity", "hook": "One extra spoonful changes the whole dish at home."},
    {"niche": "tech", "topic": "Turn Off This 1 Setting Saving Half Your Battery", "hook_type": "curiosity", "hook": "This hidden phone switch eats battery while you sleep."},
    {"niche": "social", "topic": "Never Run Out of Things to Say Again", "hook_type": "curiosity", "hook": "Ask this one simple question to kill awkward silence."},
    {"niche": "shopping", "topic": "The Hidden Catch Behind 50% Off Sales", "hook_type": "rage_bait", "hook": "Half-price sales usually mean you are overpaying."},
    {"niche": "career", "topic": "Hard Work Alone Never Gets You Promoted", "hook_type": "rage_bait", "hook": "Doing extra work silently just gets you more work."},
)


def build_clear_title_and_pov(keyword: str, seed_text: str = "") -> tuple[str, str]:
    """Return a natural, spoken-style (title, pov_overlay) without essay jargon."""
    words = [w for w in keyword.strip().split() if w]
    short = " ".join(words[:4]) or "Everyday Life"
    title_kw = " ".join(w.capitalize() if w.islower() else w for w in short.split())
    idx = int(hashlib.md5((seed_text or title_kw).lower().encode()).hexdigest(), 16)

    titles = (
        f"The 1 Mistake Everyone Makes With {title_kw}",
        f"Stop Doing {title_kw} Like This",
        f"This Tiny {title_kw} Trick Changes Everything",
        f"Nobody Expects This About {title_kw}",
    )
    povs = (
        f"You just tried {short} for the first time",
        f"Everyone gets {short} wrong until this happens",
        f"Wait until you see what {short} really does",
    )
    return titles[idx % len(titles)], povs[idx % len(povs)]


def suggest_clear_topics(niche: str = "", count: int = 10) -> list[dict[str, Any]]:
    """Return spoken-style, jargon-free topic ideas with punchy hooks."""
    items = list(_CLEAR_TOPICS)
    if niche.strip():
        needle = niche.strip().lower()
        filtered = [t for t in items if needle in t["niche"] or needle in t["topic"].lower()]
        if filtered:
            items = filtered
    return items[: max(1, min(count, len(items)))]
