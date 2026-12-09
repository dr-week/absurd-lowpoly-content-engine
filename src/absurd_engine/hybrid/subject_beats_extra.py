"""Micro-module: Additional Subject-Grounded 4-Beat Story Arcs."""

from __future__ import annotations

import re

_EXTRA_SUBJECT_BEATS: tuple[tuple[str, tuple[str, str, str, str]], ...] = (
    (r"\b(rent\s+deposits?|security\s+deposits?|landlord|broker)\b", (
        "Moved out spotless—why is the deposit still missing?",
        "Landlords suddenly invent three coats of Italian paint.",
        "One invisible scratch becomes a full renovation bill.",
        "Send move-in photos—your deposit lands in minutes.",
    )),
    (r"\b(restaurant\s+menus?|menus?|ordering\s+food)\b", (
        "Why do huge restaurant menus hide bad food?",
        "Forty dishes mean everything sits frozen in bulk.",
        "The chef's specials are usually yesterday's leftovers.",
        "Pick places with six dishes—fresh food every time.",
    )),
)


def match_extra_subject_beats(prompt: str) -> list[str] | None:
    """Return a logical 4-beat arc for extra subjects if matched."""
    for pattern, beats in _EXTRA_SUBJECT_BEATS:
        if re.search(pattern, prompt, re.IGNORECASE):
            return list(beats)
    return None
