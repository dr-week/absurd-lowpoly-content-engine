"""Micro-module: Topic-Grounded Visual Scene Action Builder (Zero Robotic Boilerplate)."""

from __future__ import annotations

import random
import re


def build_grounded_scene_actions(topic: str, beats: list[str], design_style: str) -> list[str]:
    """Build 4+ distinct, topic-grounded visual actions matching the spoken beats."""
    rng = random.Random(topic.lower())
    is_editorial = "warm" in design_style.lower() or "kodak" in design_style.lower() or "editorial" in design_style.lower()
    mood = "warm sunlit tabletop" if is_editorial else "high-contrast studio frame"

    hooks = [
        f"Tight close-up on character_a reacting to {topic.lower()} in a {mood}",
        f"character_a leans into frame holding a real-world prop for {topic.lower()}",
        f"Quick snap-zoom onto character_a noticing the {topic.lower()} mistake",
    ]
    middles = [
        f"character_b points to the exact {topic.lower()} flaw in crisp focus",
        f"Split-frame contrast showing the wrong vs. right {topic.lower()} move",
        f"Over-the-shoulder shot as character_a spots what went wrong",
        f"character_b raises one eyebrow while the {topic.lower()} detail locks in",
    ]
    payoffs = [
        f"Clean hero shot showing the simple {topic.lower()} fix working instantly",
        f"character_a nods once as the {topic.lower()} payoff lands cleanly",
    ]

    actions: list[str] = []
    for idx in range(len(beats)):
        if idx == 0:
            actions.append(rng.choice(hooks))
        elif idx == len(beats) - 1:
            actions.append(rng.choice(payoffs))
        else:
            actions.append(middles[(idx - 1) % len(middles)])
    return actions


def sync_yaml_actions_and_signals(
    yaml_text: str,
    actions: list[str],
    views_hook: str,
    shares_relatability: str,
    saves_value: str,
) -> str:
    """Replace generic scene actions and stale ig_signals in YAML with synced values."""
    out = yaml_text
    matches = list(re.finditer(r'(\n\s+action:\s*)"([^"]*)"', out))
    for i, m in enumerate(reversed(matches)):
        idx = len(matches) - 1 - i
        if idx < len(actions):
            safe_act = actions[idx].replace('"', "'")
            out = out[: m.start()] + f'{m.group(1)}"{safe_act}"' + out[m.end() :]

    out = re.sub(r'(views_hook:\s*)"[^"]*"', f'\\1"{views_hook.replace(chr(34), chr(39))}"', out, count=1)
    out = re.sub(r'(shares_relatability:\s*)"[^"]*"', f'\\1"{shares_relatability.replace(chr(34), chr(39))}"', out, count=1)
    out = re.sub(r'(saves_value:\s*)"[^"]*"', f'\\1"{saves_value.replace(chr(34), chr(39))}"', out, count=1)
    return out
