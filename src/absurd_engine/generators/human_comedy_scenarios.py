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
        "title": "Why We Say 'You Too' to Waiters",
        "pov": "Your brain hits autopilot in public",
        "char_a": "2D cel-shaded anime guy in oversized hoodie holding a real-world iced coffee",
        "char_b": "Real-world cafe counter with a blinking tip jar and polite cashier",
        "lines": (
            "Waiter says enjoy—I say 'you too'.",
            "My soul quietly leaves the cafe.",
            "Now I must move cities forever.",
            "I rehearsed that order four minutes.",
            "Still nodded like a calm diplomat.",
            "Humanity is just buffering in public.",
        ),
    },
    {
        "topic": "fridge respawn check",
        "title": "Opening the Fridge Hoping Food Spawned",
        "pov": "Checking the empty fridge at midnight",
        "char_a": "2D cel-shaded anime girl in messy bun and pajamas under real-world fridge glow",
        "char_b": "Real-world kitchen lit only by a half-empty refrigerator shelf",
        "lines": (
            "Nothing was here—why check again?",
            "Standards drop with every single trip.",
            "First trip wants pasta, third wants ketchup.",
            "The fridge light silently judges me.",
            "Closed it like a defeated detective.",
            "Human hope is checking the fridge twice.",
        ),
    },
    {
        "topic": "saying 'on my way' in a towel",
        "title": "Texting '5 Mins Away' in a Towel",
        "pov": "Time stops when you send 'OMW'",
        "char_a": "2D cel-shaded anime friend wrapped in a towel staring at a real-world phone",
        "char_b": "Real-world bedroom mirror with scattered sneakers and a ticking wall clock",
        "lines": (
            "Why text 'leaving now' without socks?",
            "Blaming traffic while still brushing hair.",
            "One shoe vanishes whenever you rush.",
            "Sprinting out pretending nothing happened.",
            "Friends know five minutes means twenty-five.",
            "Confidence is arriving late with iced coffee.",
        ),
    },
    {
        "topic": "overthinking a 2-word text",
        "title": "Editing 'Haha Okay' for 14 Minutes",
        "pov": "Turning two words into a thesis",
        "char_a": "2D cel-shaded anime overthinker curled on a real-world couch under warm lamp light",
        "char_b": "2D anime tiny brain mascot sweating over a giant real-world smartphone keyboard",
        "lines": (
            "Why does one period sound furious?",
            "Fourteen minutes picking 'haha' versus 'lol'.",
            "Deleted three paragraphs, sent 'sounds good'.",
            "Staring at 'typing...' like defusing bombs.",
            "They replied with one thumbs-up anyway.",
            "Overthinking is our free nightly cardio.",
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
