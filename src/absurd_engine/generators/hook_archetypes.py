"""Micro-module: Selectable hook archetypes (curiosity, rage_bait, auto)."""

from __future__ import annotations

import random
import re
from typing import Literal

HookType = Literal["curiosity", "rage_bait", "auto"]
ResolvedHookType = Literal["curiosity", "rage_bait"]

_RAGE_BAIT_HINT_RE = re.compile(
    r"\b(rage[\s_-]*bait|hot\s*take|unpopular|wrong|lie|scam|myth|stop\s+doing|overrated|fail|trap)\b",
    re.IGNORECASE,
)


def resolve_hook_type(hook_type: str | None, query: str) -> ResolvedHookType:
    """Resolve 'auto' or explicit hook_type into 'curiosity' or 'rage_bait'."""
    normalized = (hook_type or "auto").strip().lower().replace("-", "_")
    if normalized == "rage_bait":
        return "rage_bait"
    if normalized == "curiosity":
        return "curiosity"
    if _RAGE_BAIT_HINT_RE.search(query):
        return "rage_bait"
    return "curiosity"


def get_ask_tag(hook_type: ResolvedHookType) -> str:
    """Return the canonical Open-Loop beat tag for the resolved hook type."""
    return "[ASK - RAGE BAIT]" if hook_type == "rage_bait" else "[ASK - CURIOSITY]"


def _short_subject(topic: str) -> str:
    words = [w for w in topic.strip().rstrip("?.!").split() if w]
    return " ".join(words[:3]) if words else "this"


def apply_hook_archetype(
    topic: str,
    base_line: str,
    hook_type: ResolvedHookType,
) -> tuple[str, str]:
    """Return (beat_tag, punchy_hook_line) with randomized non-repetitive variants."""
    words = [w for w in topic.strip().rstrip("?.!").split() if w]
    subj = _short_subject(topic)
    line = base_line.strip()
    tag = get_ask_tag(hook_type)
    rng = random.Random()

    if hook_type == "rage_bait":
        if len(words) >= 5:
            sentence_variants = (
                "Most people get this completely backwards.",
                "Stop believing this common myth today.",
                "You are doing this wrong daily.",
                "Everyone repeats this bad habit blindly.",
                "This popular advice actually backfires fast.",
                "Stop copying what everyone else does.",
            )
            return tag, rng.choice(sentence_variants)
        variants = (
            f"Stop ruining {subj} with bad hooks.",
            f"Most {subj} advice is completely backwards.",
            f"Hot take: {subj} fails in 2s.",
            f"Your {subj} habit wastes effort daily.",
        )
        return tag, rng.choice(variants)

    if "?" in line and len(line.split()) <= 8:
        return tag, line
    if len(words) >= 5:
        curiosity_sentence_variants = (
            "Wait—why does almost everyone miss this?",
            "Nobody notices this until it hurts.",
            "Here is what actually happens next.",
            "Ever wonder why this keeps happening?",
            "Look closer—this changes everything fast.",
        )
        return tag, rng.choice(curiosity_sentence_variants)
    curiosity_variants = (
        f"Why does {subj} fail in 2s?",
        f"Nobody spotted this {subj} trap yet.",
        f"Wait—what actually broke {subj} here?",
    )
    return tag, rng.choice(curiosity_variants)
