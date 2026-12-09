"""Micro-module: Instagram Reels & YouTube Shorts Algorithm Push Intelligence."""

from __future__ import annotations

import math
from typing import Any, Literal

Platform = Literal["instagram", "youtube", "all"]

PLATFORM_PUSH_RULES: dict[str, dict[str, Any]] = {
    "instagram": {
        "name": "Instagram Reels",
        "top_signals": [
            "Sends per Reach (DM shares to friends) — #1 non-follower discovery driver",
            "Watch Time & Replay Rate — seamless loop closure boosts distribution",
            "Likes per Reach & Saves — proves niche relevance and bookmarkable value",
            "Originality — unwatermarked 9:16 visuals + native 0-2s hook text",
        ],
        "target_duration_sec": "7-15s for high completion, 20-35s for saves",
    },
    "youtube": {
        "name": "YouTube Shorts",
        "top_signals": [
            "Viewed vs. Swiped Away (>75% staying past 0-3s) — #1 feed gate",
            "Average Percentage Viewed (>100% via replay loop on 10-15s Shorts)",
            "Comment Velocity & Debate — curiosity or polarizing hot-take triggers",
            "Subscribers per 1k Views — clear niche series promise in final 3s",
        ],
        "target_duration_sec": "10-18s for >100% APV, 30-50s for deep story",
    },
}


def score_platform_push(
    beats: list[str],
    beat_tags: list[str],
    pacing_ratio: float = 1.0,
    hook_type: str = "curiosity",
) -> dict[str, Any]:
    """Score script readiness for what Instagram Reels and YouTube Shorts push."""
    hook = beats[0] if beats else ""
    hook_words = len(hook.split())
    has_ask = bool(beat_tags and beat_tags[0].startswith("[ASK - "))
    has_answer = bool(beat_tags and beat_tags[-1] == "[ANSWER]")
    pacing_fit = math.exp(-((pacing_ratio - 1.0) ** 2) / (2.0 * (0.28**2)))

    ig_share_cue = any(w in " ".join(beats).lower() for w in ("friend", "you", "everyone", "save", "share", "send"))
    ig_score = round(min(100, (35 if has_ask else 15) + (25 if ig_share_cue else 10) + (20 if has_answer else 5) + 20 * pacing_fit))

    yt_stay_hook = 38 if (has_ask and 3 <= hook_words <= 9) else 18
    yt_loop = 32 if (has_answer and len(beats) >= 3) else 15
    yt_debate = 15 if hook_type == "rage_bait" or "?" in hook else 10
    yt_score = round(min(100, yt_stay_hook + yt_loop + yt_debate + 15 * pacing_fit))

    tips: list[str] = []
    if not ig_share_cue:
        tips.append("IG Push Tip: Add a relatable 'send to a friend' or 'save this' payoff.")
    if hook_words > 9:
        tips.append("YT Push Tip: Trim opening hook under 8 words to lift Viewed-vs-Swiped.")
    if not has_answer:
        tips.append("Loop Tip: Close the opening question in the final beat ([ANSWER]).")

    return {
        "instagram_reels": {"score": ig_score, "primary_driver": "Sends per Reach + Replay"},
        "youtube_shorts": {"score": yt_score, "primary_driver": "Viewed vs. Swiped + APV"},
        "recommended_platform": "youtube_shorts" if yt_score > ig_score else "instagram_reels",
        "improvise_tips": tips,
    }


def get_platform_insights(platform: Platform = "all") -> dict[str, Any]:
    """Return what Instagram and/or YouTube algorithms are pushing right now."""
    if platform in ("instagram", "youtube"):
        return {"platform": platform, "insights": PLATFORM_PUSH_RULES[platform]}
    return {"platform": "all", "insights": PLATFORM_PUSH_RULES}
