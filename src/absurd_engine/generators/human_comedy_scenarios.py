"""Micro-module: Relatable Human Behavior & Everyday POV Comedy Scenarios."""

from __future__ import annotations

import random
import re

_HUMAN_COMEDY_RE = re.compile(
    r"\b(what\s+makes\s+us\s+human|human|relatable|overthink|awkward|introvert|brain|sleep|3\s*am|morning|everyday)\b",
    re.IGNORECASE,
)

_HUMAN_SCENARIOS = (
    {
        "topic": "the 'you too' reflex",
        "title": "Why We Say 'You Too' to the Waiter",
        "pov": "POV: Your brain hits autopilot in public",
        "char_a": "2D cel-shaded anime guy in oversized hoodie holding a real-world iced coffee",
        "char_b": "Real-world cafe counter with a blinking tip jar and polite cashier",
        "lines": (
            "Waiter says enjoy your meal—your mouth says 'you too' instantly.",
            "Two seconds later, your soul quietly leaves the cafe.",
            "Now you have to move to another city forever.",
            "Your brain rehearsed that order for four whole minutes.",
            "Still nodded like a confident diplomat walking out.",
            "Being human is ninety percent buffering in public.",
        ),
    },
    {
        "topic": "fridge respawn check",
        "title": "Opening the Fridge Hoping Food Spawned",
        "pov": "POV: Checking the same empty fridge at midnight",
        "char_a": "2D cel-shaded anime girl in messy bun and pajamas under real-world fridge glow",
        "char_b": "Real-world kitchen lit only by a half-empty refrigerator shelf",
        "lines": (
            "Nothing was in the fridge five minutes ago—why check again?",
            "You lower your standards slightly on every single trip.",
            "First trip wants pasta; third trip eyes cold ketchup.",
            "2D anime sweat-drop forms as the fridge light judges you.",
            "Closing it slowly like a defeated detective.",
            "Human hope is just opening the fridge twice.",
        ),
    },
    {
        "topic": "saying 'on my way' in a towel",
        "title": "Texting '5 Mins Away' Still in a Towel",
        "pov": "POV: Time stops existing when you send 'OMW'",
        "char_a": "2D cel-shaded anime friend wrapped in a towel staring at a real-world phone",
        "char_b": "Real-world bedroom mirror with scattered sneakers and a ticking wall clock",
        "lines": (
            "Why do we text 'leaving now' before wearing socks?",
            "Traffic gets blamed while you are still brushing hair.",
            "One shoe goes missing the exact second you rush.",
            "You sprint out looking calm like nothing happened.",
            "Friend already knows '5 minutes' means twenty-five.",
            "Confidence is arriving late holding an iced drink.",
        ),
    },
    {
        "topic": "overthinking a 2-word text",
        "title": "Editing 'Haha Okay' for 14 Minutes",
        "pov": "POV: Turning a two-word reply into a thesis",
        "char_a": "2D cel-shaded anime overthinker curled on a real-world couch under warm lamp light",
        "char_b": "2D anime tiny brain mascot sweating over a giant real-world smartphone keyboard",
        "lines": (
            "Why does adding one period make a text sound furious?",
            "Fourteen minutes spent choosing between 'haha' and 'lol'.",
            "Typed three paragraphs, deleted all, sent 'sounds good'.",
            "Then stared at 'typing...' like defusing a bomb.",
            "Friend replied with a single thumbs-up emoji anyway.",
            "Overthinking is our free cardio every night.",
        ),
    },
)


def is_relatable_human_query(query: str) -> bool:
    """Return True when the prompt asks for relatable human behavior / everyday POV comedy."""
    return bool(_HUMAN_COMEDY_RE.search(query))


def pick_human_comedy_scenario(rng: random.Random | None = None) -> dict[str, object]:
    """Pick a random relatable human comedy scenario."""
    chooser = rng or random.Random()
    return dict(chooser.choice(_HUMAN_SCENARIOS))
