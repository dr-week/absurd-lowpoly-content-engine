"""Micro-module: Robotic Jargon & Topic Quality Auditor."""

from __future__ import annotations

import re

_JARGON_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("essay_why_how", re.compile(r"^(?:Why|How)\s+", re.IGNORECASE)),
    ("corporate_jargon", re.compile(r"\b(creators/operators|teardowns|fix-it breakdowns|synergy|leverage|optimize|pain point)\b", re.IGNORECASE)),
    ("robotic_template", re.compile(r"\b(Just Broke the Script|5-Second .* Trap|Goes Off-Script|triggers [A-Z])\b")),
    ("generic_filler_beat", re.compile(r"\b(Everything looks fine at first glance|Most people repeat this same mistake)\b", re.IGNORECASE)),
    ("truncated_ending", re.compile(r"\b(the|a|an|with|while|until|and|or|but|for|to|of|in|on|at|my|your|their|you)\.$", re.IGNORECASE)),
)


def audit_topic_output(
    topic: str,
    title: str,
    beats: list[str],
    seen_hooks: set[str] | None = None,
) -> dict[str, object]:
    """Score a generated topic/script and flag robotic jargon, truncation, or duplicates."""
    flags: list[str] = []
    combined = f"{topic}\n{title}\n" + "\n".join(beats)
    for label, pattern in _JARGON_PATTERNS:
        if pattern.search(title if label == "essay_why_how" else combined):
            flags.append(label)
    if len(set(beats)) < len(beats):
        flags.append("duplicate_beats")
    if seen_hooks is not None and beats:
        h_key = beats[0].strip().lower()
        if h_key in seen_hooks:
            flags.append("duplicate_batch_hook")
        seen_hooks.add(h_key)
    score = max(0, 100 - len(flags) * 20)
    return {"score": score, "flags": flags, "clean": len(flags) == 0}
