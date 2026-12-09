"""Micro-module: Hybrid Combinatorial Topic & Title Generator (Zero Repeats)."""

from __future__ import annotations

import hashlib
import random
from typing import Any

_SUBJECTS: tuple[tuple[str, str, str], ...] = (
    ("coffee", "Morning Coffee", "rage_bait"),
    ("shopping", "Online Carts", "curiosity"),
    ("phone", "Phone Charging", "curiosity"),
    ("career", "Job Interviews", "rage_bait"),
    ("fitness", "Day-One Workouts", "rage_bait"),
    ("money", "Grocery Bills", "curiosity"),
    ("sleep", "Midnight Scrolling", "curiosity"),
    ("food", "Restaurant Menus", "curiosity"),
    ("rent", "Rent Deposits", "curiosity"),
    ("travel", "Weekend Flights", "rage_bait"),
    ("cooking", "Home Pasta", "curiosity"),
    ("study", "Exam Notes", "rage_bait"),
    ("cars", "Car AC", "curiosity"),
    ("tech", "Slow Wi-Fi", "curiosity"),
    ("habits", "Alarm Snoozing", "rage_bait"),
    ("social", "First Impressions", "curiosity"),
    ("delivery", "Food Delivery", "rage_bait"),
    ("focus", "Desk Clutter", "curiosity"),
    ("shoes", "Running Shoes", "rage_bait"),
    ("water", "Plastic Bottles", "curiosity"),
    ("email", "Work Emails", "rage_bait"),
    ("laundry", "White Shirts", "curiosity"),
    ("audio", "Cheap Earbuds", "rage_bait"),
    ("tea", "Milk Tea", "curiosity"),
)

_FRAMES: tuple[str, ...] = (
    "Stop Making This {s} Mistake",
    "The Weird Truth About {s}",
    "The Hidden Way {s} Costs You",
    "The 5-Second {s} Fix",
    "What Nobody Notices About {s}",
    "3 Signs Your {s} Is Wrong",
    "What Happens When You Change {s}",
    "The Hidden Rule Behind {s}",
)


def build_clear_title_and_pov(keyword: str, seed_text: str = "") -> tuple[str, str]:
    """Return a natural, spoken-style (title, pov_overlay) without slicing headlines."""
    words = [w for w in keyword.strip().split() if w]
    if not words:
        return ("Everyday Habits That Cost You", "Most people miss this every single day")
    full_title = " ".join(w.capitalize() if w.islower() else w for w in words)
    idx = int(hashlib.md5((seed_text or full_title).lower().encode()).hexdigest(), 16)

    if len(words) >= 4:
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
    """Synthesize fresh, non-repeating topics from 24 subjects x 8 frames (192 combinations)."""
    rng = random.Random(seed) if seed is not None else random.Random()
    pool = list(_SUBJECTS)
    if niche.strip():
        needle = niche.strip().lower()
        filtered = [s for s in pool if needle in s[0] or needle in s[1].lower()]
        if filtered:
            pool = filtered
    rng.shuffle(pool)

    frames = list(_FRAMES)
    out: list[dict[str, Any]] = []
    for idx in range(max(1, min(count, len(pool)))):
        n_key, subj, h_type = pool[idx]
        frame = rng.choice(frames)
        topic = frame.format(s=subj)
        out.append({"niche": n_key, "subject": subj, "topic": topic, "hook_type": h_type})
    return out
