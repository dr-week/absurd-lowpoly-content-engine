"""Micro-module: Randomized Visual Design Languages for Hybrid Scripts."""

from __future__ import annotations

import random
from typing import Any

DESIGN_LANGUAGES: tuple[dict[str, Any], ...] = (
    {
        "name": "Warm Editorial Analog",
        "style": "35mm warm window light + crisp 2D anime reaction overlays, 9:16",
        "colors": {"canvas": "#F7F4EF", "ink": "#161618", "accent": "#E85D2A", "gold": "#D4A359"},
        "typography": "High-contrast editorial serif + clean sans captions",
        "sfx": "warm tape click, soft room tone, crisp whoosh, clean bass hit",
    },
    {
        "name": "Midnight Neon Cel",
        "style": "Dark-mode neon rim lighting + cel-shaded anime speedlines, 9:16",
        "colors": {"canvas": "#0B0E17", "ink": "#F1F5F9", "accent": "#00F5D4", "gold": "#FF3E8A"},
        "typography": "Bold condensed grotesque with cyan highlight pills",
        "sfx": "synth sub-drop, electric shutter snap, midnight city ambience",
    },
    {
        "name": "Crisp Studio Minimal",
        "style": "High-key macro studio close-ups + clean kinetic callouts, 9:16",
        "colors": {"canvas": "#FFFFFF", "ink": "#111827", "accent": "#2563EB", "gold": "#F59E0B"},
        "typography": "Geometric sans-serif with sharp 1px badge borders",
        "sfx": "clean UI pop, crisp ceramic tap, tight snare accent",
    },
    {
        "name": "Retro 1998 VHS Print",
        "style": "1998 handheld camcorder grain + punchy stop-motion cuts, 9:16",
        "colors": {"canvas": "#EFE6D5", "ink": "#1E1B18", "accent": "#D9480F", "gold": "#2B8A3E"},
        "typography": "Chunky retro monospace + stamped yellow warning tags",
        "sfx": "VHS tracking click, analog bell ding, dry deadpan pause",
    },
    {
        "name": "Sunlit Botanical Film",
        "style": "Kodak Gold natural daylight + organic handheld texture, 9:16",
        "colors": {"canvas": "#F2F5EA", "ink": "#1B2A1F", "accent": "#D97706", "gold": "#65A30D"},
        "typography": "Warm rounded sans + subtle cream caption box",
        "sfx": "morning breeze, ceramic cup clink, soft acoustic pluck",
    },
    {
        "name": "Cyber-Ink Graphic Novel",
        "style": "Bold halftone comic ink panels + live-action whip-pans, 9:16",
        "colors": {"canvas": "#141414", "ink": "#FAFAFA", "accent": "#EF4444", "gold": "#FACC15"},
        "typography": "Heavy comic uppercase headers + stark white subtitles",
        "sfx": "ink brush slash, dramatic impact thud, crisp chime",
    },
)


def pick_design_language(rng: random.Random | None = None) -> dict[str, Any]:
    """Pick a fresh visual design language (palette, style, typography, sfx)."""
    chooser = rng or random.Random()
    return dict(chooser.choice(DESIGN_LANGUAGES))
