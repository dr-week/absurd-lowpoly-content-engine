"""Micro-module: Trendjacking & Viral Bait Generator (Curiosity, Rage, FOMO, Relatable)."""

from __future__ import annotations

import random
from typing import Any

BAIT_TYPES = ("rage_bait", "curiosity_bait", "fomo_bait", "trendjack_bait")

_TRENDJACK_FRAMES: tuple[str, ...] = (
    "Everyone on Reels Does {s} Wrong",
    "This Viral {s} Trend Is a Trap",
    "Stop Falling for This {s} Hack",
    "Nobody Checked This {s} Trend Twice",
    "The {s} Trick Blowing Up Right Now",
    "This 2-Second {s} Shift Went Viral",
)


def build_topic_specific_hook_and_payoff(
    subject: str,
    bait_type: str,
    rng: random.Random,
) -> tuple[str, str]:
    """Generate a unique, topic-anchored hook and payoff with zero generic repetition."""
    hooks_by_bait: dict[str, tuple[str, ...]] = {
        "rage_bait": (
            f"Stop ruining {subject} with bad advice.",
            f"Most {subject} hacks are pure nonsense.",
            f"Your {subject} routine wastes half your time.",
        ),
        "curiosity_bait": (
            f"Wait—what actually breaks {subject} so fast?",
            f"Nobody spotted this {subject} catch yet.",
            f"Look closer at {subject} before tomorrow.",
        ),
        "fomo_bait": (
            f"Everyone switched this {subject} habit except you.",
            f"You are still doing {subject} the old way.",
            f"Missing this {subject} trick costs you daily.",
        ),
        "trendjack_bait": (
            f"That viral {subject} trend quietly backfires.",
            f"Everyone copied this {subject} trend blindly.",
            f"Here is why {subject} blew up this week.",
        ),
    }
    payoffs = (
        f"Fix {subject} once and watch the difference.",
        f"Try this {subject} switch today, thank me later.",
        f"Send this {subject} tip to one friend.",
        f"Save this {subject} rule before it disappears.",
        f"Drop your {subject} take in the comments.",
    )
    pool = hooks_by_bait.get(bait_type, hooks_by_bait["curiosity_bait"])
    return rng.choice(pool), rng.choice(payoffs)


def generate_trendjack_topics(
    subjects: tuple[tuple[str, str, str], ...],
    count: int = 10,
    seed: int | None = None,
) -> list[dict[str, Any]]:
    """Generate randomized trendjacked topics paired with varied bait types."""
    rng = random.Random(seed) if seed is not None else random.Random()
    pool = list(subjects)
    rng.shuffle(pool)
    out: list[dict[str, Any]] = []
    for idx in range(max(1, min(count, len(pool)))):
        niche, subj, _ = pool[idx]
        bait = BAIT_TYPES[idx % len(BAIT_TYPES)]
        topic = rng.choice(_TRENDJACK_FRAMES).format(s=subj)
        hook, payoff = build_topic_specific_hook_and_payoff(subj, bait, rng)
        out.append(
            {
                "niche": niche,
                "subject": subj,
                "topic": topic,
                "bait_type": bait,
                "hook_type": "rage_bait" if bait in ("rage_bait", "trendjack_bait") else "curiosity",
                "hook": hook,
                "payoff": payoff,
            }
        )
    return out
