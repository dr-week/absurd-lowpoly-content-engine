"""Micro-module: Extra Subject Arcs, 'vs' Framing & Fuzzy Subject Matching."""

from __future__ import annotations

import re

from absurd_engine.hybrid.match_math import fuzzy_match_score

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
    (r"\b(air[\s-]*fryer)\b", (
        "Parents stare at the air fryer like nuclear tech.",
        "They unplug it twice before pressing one button.",
        "Ten minutes later, they claim it ruins traditional taste.",
        "One crispy samosa later, they order one for Diwali.",
    )),
)

_FUZZY_SUBJECT_HINTS: tuple[tuple[str, str], ...] = (
    ("messy study table cluttered workspace", "desk clutter"),
    ("late night noodles boiling spaghetti", "home pasta"),
    ("dirty collar stain laundry wash", "white shirts"),
    ("battery health overnight charger", "phone charging"),
    ("security deposit landlord flat", "rent deposits"),
    ("slow internet router signal", "slow wi-fi"),
    ("morning espresso caffeine crash", "morning coffee"),
)


def extract_vs_subject(prompt: str) -> str:
    """Extract clean target subject from 'A vs B' comparisons."""
    m = re.search(r"\bvs\.?\s+([A-Za-z0-9\s-]{2,32})", prompt, re.IGNORECASE)
    return m.group(1).strip() if m else prompt


def match_extra_subject_beats(prompt: str) -> list[str] | None:
    """Return a logical 4-beat arc via regex or fuzzy similarity."""
    for pattern, beats in _EXTRA_SUBJECT_BEATS:
        if re.search(pattern, prompt, re.IGNORECASE):
            return list(beats)

    from absurd_engine.hybrid.subject_beats import match_subject_beats

    best_score = 0.0
    best_target = ""
    for hint_terms, canonical in _FUZZY_SUBJECT_HINTS:
        score = fuzzy_match_score(prompt, hint_terms)
        if score > best_score:
            best_score = score
            best_target = canonical
    if best_score >= 0.28 and best_target:
        return match_subject_beats(best_target) or match_extra_subject_beats(best_target)
    return None
