"""Micro-module: 3-Step Open-Loop Retention Pacing (Ask -> Strengthen -> Answer)."""

from __future__ import annotations

from absurd_engine.generators.hook_archetypes import (
    ResolvedHookType,
    apply_hook_archetype,
    get_ask_tag,
)

OPEN_LOOP_TAGS = (
    "[ASK - CURIOSITY]",
    "[ASK - RAGE BAIT]",
    "[STRENGTHEN]",
    "[ANSWER]",
)


def assign_open_loop_tag(
    index: int,
    total_beats: int,
    hook_type: ResolvedHookType,
) -> str:
    """Map beat index to 3-step open-loop tag: Ask (0), Strengthen (middle), Answer (final)."""
    if index == 0:
        return get_ask_tag(hook_type)
    if index >= max(1, total_beats - 1):
        return "[ANSWER]"
    return "[STRENGTHEN]"


def tag_open_loop_beats(
    lines: list[str],
    topic: str,
    hook_type: ResolvedHookType,
) -> list[tuple[str, str]]:
    """Apply 3-step open-loop tags and hook framing across all beats."""
    total = len(lines)
    tagged: list[tuple[str, str]] = []
    for idx, raw in enumerate(lines):
        if idx == 0:
            tag, hooked = apply_hook_archetype(topic, raw, hook_type)
            tagged.append((tag, hooked))
        else:
            tagged.append((assign_open_loop_tag(idx, total, hook_type), raw.strip()))
    return tagged


def build_3step_system_prompt(hook_type: str = "auto") -> str:
    """Return system prompt enforcing 3-Step Open-Loop Pacing + 6-Signal IG optimization."""
    return (
        "You are an expert Instagram Reels Retention Architect and Behavioral Scriptwriter.\n"
        f"Requested hook_type={hook_type} (curiosity, rage_bait, or auto).\n"
        "Structure every script with the 3-Step Open-Loop Retention Pacing:\n"
        "1. [ASK - CURIOSITY] or [ASK - RAGE BAIT] (0-3s Hook): Pattern-interrupt open loop with an unresolved premise (no greetings).\n"
        "   - Curiosity: high-stakes mystery or counter-intuitive question.\n"
        "   - Rage Bait: polarizing hot take or minor misconception that invites immediate debate/corrections.\n"
        "2. [STRENGTHEN] (Middle / Escalation): Escalate stakes or add a complication without resolving the 0-3s premise.\n"
        "3. [ANSWER] (Final 3-5s Payoff): Delay the definitive answer or logical justification until the very end, framed around a niche follow promise.\n"
        "Also populate algorithm_signals mapping all 6 Instagram signals: Views (hook), Likes (audience relevance), Comments (debate trigger), Shares (relatable social truth), Saves (actionable framework), and Follows (niche series CTA)."
    )
