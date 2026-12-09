"""Micro-module: Natural Spoken Sentence Formation & Flow Polisher."""

from __future__ import annotations

import re

_CONTRACTIONS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bThat is\b"), "That's"),
    (re.compile(r"\bthat is\b"), "that's"),
    (re.compile(r"\bHere is\b"), "Here's"),
    (re.compile(r"\bhere is\b"), "here's"),
    (re.compile(r"\bIt is\b"), "It's"),
    (re.compile(r"\bit is\b"), "it's"),
    (re.compile(r"\bDo not\b"), "Don't"),
    (re.compile(r"\bdo not\b"), "don't"),
    (re.compile(r"\bYou are\b"), "You're"),
    (re.compile(r"\byou are\b"), "you're"),
    (re.compile(r"\bCannot\b"), "Can't"),
    (re.compile(r"\bcannot\b"), "can't"),
    (re.compile(r"\bIn order to\b"), "To"),
    (re.compile(r"\bin order to\b"), "to"),
    (re.compile(r"\bDue to the fact that\b"), "Because"),
    (re.compile(r"\bdue to the fact that\b"), "because"),
)

_ROLE_FOLLOWUPS: dict[str, tuple[str, ...]] = {
    "ask": (
        "Here's the real catch.",
        "Watch what happens next.",
        "Most people miss this.",
    ),
    "strengthen": (
        "And it snowballs fast.",
        "Nobody warns you about this.",
        "That's where things break.",
    ),
    "answer": (
        "Try it once today.",
        "Save this for later.",
        "Share with someone who needs it.",
    ),
}


def polish_sentence(text: str) -> str:
    """Apply natural spoken contractions, clean spacing, and crisp punctuation."""
    s = re.sub(r"\s+", " ", text or "").strip()
    if not s:
        return ""
    for pat, repl in _CONTRACTIONS:
        s = pat.sub(repl, s)
    s = re.sub(r"\s*—\s*", "—", s)
    s = re.sub(r"\s+([,.!?])", r"\1", s)
    s = re.sub(r"([.!?]){2,}", r"\1", s)
    s = re.sub(r"—\.", ".", s)
    s = s[0].upper() + s[1:]
    if not s.endswith((".", "!", "?")):
        s = s.rstrip(",;:-—") + "."
    return s


def pick_role_followup(beat_tag: str, used: set[str] | None = None) -> list[str]:
    """Return beat-role-appropriate follow-up phrases instead of random non-sequiturs."""
    upper = (beat_tag or "").upper()
    if upper.startswith("[ASK"):
        pool = _ROLE_FOLLOWUPS["ask"]
    elif upper == "[ANSWER]":
        pool = _ROLE_FOLLOWUPS["answer"]
    else:
        pool = _ROLE_FOLLOWUPS["strengthen"]
    used_set = used or set()
    return [line for line in pool if line not in used_set]


def polish_beat_sequence(lines: list[str]) -> list[str]:
    """Polish each beat and avoid repetitive consecutive sentence openers."""
    polished = [polish_sentence(line) for line in lines]
    prev_first = ""
    bridges = ("Meanwhile, ", "Plus, ", "Still, ")
    bridge_idx = 0
    for i, line in enumerate(polished):
        words = line.split()
        first = words[0].lower().rstrip(".,!?—") if words else ""
        if i > 0 and first and first == prev_first and len(words) >= 4:
            if first not in {"why", "how", "what", "wait", "stop"}:
                lowered = line[0].lower() + line[1:]
                polished[i] = f"{bridges[bridge_idx % len(bridges)]}{lowered}"
                bridge_idx += 1
        prev_first = polished[i].split()[0].lower().rstrip(".,!?—") if polished[i].split() else ""
    return polished
