"""Backend mirror of `web/src/engine/chat/script_laws.ts`.

Adds a named cast, `speaker:` / `to:` labels, one venue with distinct corners and a
rotating paint style to a generated YAML script, so the local API obeys the same
script laws as the browser chat.
"""

from __future__ import annotations

import random
import re
from typing import Any
from absurd_engine.script_laws_format import mark_sections

from absurd_engine.script_laws_data import (
    HINGLISH_WORDS,
    LEAD_MEN,
    LEAD_WOMEN,
    MAX_WORDS,
    NPC_MEN,
    NPC_WOMEN,
    PAINT_STYLES,
    REAL_LOOK_RE,
    VENUES,
)

_SPOKEN_RE = re.compile(r'^(\s*(?:-\s*)?spoken\s*:\s*)"([^"\n]*)"', re.M)
_STYLE_CURSOR = 0

TIMING_RE = re.compile(r"^\s*(?:-\s*)?(?:duration|time|timestamp|seconds|start|end|start_time|end_time)\s*:.*$", re.M)
YOUNG_RE = re.compile(r"\b(intern|student|teen|college|kid|young|new\s+joiner|apprentice)\b", re.I)
OLD_RE = re.compile(r"\b(uncle|aunty|grand|landlord|professor|boss|manager|principal|senior|retired)\b", re.I)


def pick_cast(
    rng: random.Random, topic: str = ""
) -> tuple[tuple[str, str], tuple[str, str]]:
    """Pick a young lead for a young topic, and an older side character."""
    if YOUNG_RE.search(topic):
        lead_pool = [(n, lk) for n, age, lk in LEAD_MEN + LEAD_WOMEN if age <= 30]
        npc_pool = [(n, lk) for n, age, lk in NPC_MEN + NPC_WOMEN if age >= 40]
    elif OLD_RE.search(topic):
        lead_pool = [(n, lk) for n, age, lk in LEAD_MEN + LEAD_WOMEN if age >= 26]
        npc_pool = [(n, lk) for n, age, lk in NPC_MEN + NPC_WOMEN]
    else:
        lead_pool = [(n, lk) for n, age, lk in LEAD_MEN + LEAD_WOMEN if 26 <= age <= 45]
        npc_pool = [(n, lk) for n, age, lk in NPC_MEN + NPC_WOMEN if age >= 40]
    return rng.choice(lead_pool), rng.choice(npc_pool)


def pick_venue(topic: str, rng: random.Random) -> dict[str, Any]:
    for venue in VENUES:
        if re.search(venue["match"], topic or "", re.I):
            return venue
    return rng.choice(VENUES)


def _shorten(body: str) -> str:
    """Cut at a sentence or clause end, never mid-phrase."""
    words = body.split()
    if len(words) <= MAX_WORDS:
        return body
    head = " ".join(words[:MAX_WORDS])
    best = max(head.rfind(p) for p in (". ", "! ", "? "))
    if best > 0:
        return head[: best + 1].strip()
    comma = head.rfind(", ")
    if comma > 0:
        return head[:comma].strip().rstrip(",") + "."
    return body


def _shorten_spoken(text: str) -> str:
    return _SPOKEN_RE.sub(lambda m: f'{m.group(1)}"{_shorten(m.group(2))}"', text)


def _with_yaar(body: str) -> str:
    if len(body.split()) >= MAX_WORDS:
        return ""
    if body.endswith((".", "!", "?")):
        return body[:-1] + ", yaar."
    return body + ", yaar."


def _ensure_light_mix(text: str) -> str:
    """Add one Hindi word to a spoken line when the template is pure English."""
    if HINGLISH_WORDS.search(text):
        return text
    for match in list(_SPOKEN_RE.finditer(text))[1:]:
        mixed = _with_yaar(match.group(2).strip())
        if mixed:
            start, end = match.span(2)
            return text[:start] + mixed + text[end:]
    return text


def _scene_labels(scene: int, lead: str, npc: str) -> tuple[str, str]:
    return (lead, npc) if scene % 2 == 0 else (npc, lead)


def apply_script_laws(full_script: str, topic: str = "", seed: int | None = None) -> str:
    """Return the YAML script with a cast block, speaker/to labels and a varied style."""
    if "```yaml" not in full_script:
        return full_script
    global _STYLE_CURSOR
    rng = random.Random(seed if seed is not None else full_script + topic)
    (lead_name, lead_look), (npc_name, npc_look) = pick_cast(rng, topic)
    zones = pick_venue(topic, rng)["zones"]
    if REAL_LOOK_RE.search(topic):
        style = PAINT_STYLES[2]
    else:
        style = PAINT_STYLES[_STYLE_CURSOR % 2]
        _STYLE_CURSOR += 1
    cast_block = [
        "cast:",
        f'  - name: "{lead_name}"',
        f'    look: "{lead_look}"',
        f'  - name: "{npc_name}"',
        f'    look: "{npc_look}"',
    ]
    out: list[str] = []
    scene = 0
    in_scenes = False
    for line in full_script.splitlines():
        if line.startswith("```"):
            scene, in_scenes = 0, False
        if line.startswith("scenes:"):
            in_scenes = True
        if line.startswith("style:"):
            line = f'style: "{style}"'
        elif line.startswith("characters:"):
            out.extend(cast_block)
        elif line.startswith("  character_a:"):
            line = f'  character_a: "{lead_name}, {lead_look}"'
        elif line.startswith("  character_b:"):
            line = f'  character_b: "{npc_name}, {npc_look}"'
        elif re.match(r"\s*-\s*part:", line):
            speaker, listener = _scene_labels(scene, lead_name, npc_name)
            out.extend([
                line,
                f'    shot: "{scene + 1}"',
                f'    location: "{zones[scene % 5]}"',
                f'    left: "{lead_name}"',
                f'    right: "{npc_name}"',
                f'    speaker: "{speaker}"',
                f'    to: "{listener}"',
            ])
            scene += 1
            continue
        elif line.lstrip().startswith("spoken:") and not in_scenes:
            speaker, listener = _scene_labels(scene, lead_name, npc_name)
            indent = line[: len(line) - len(line.lstrip())]
            out.extend([
                f'{indent}shot: "{scene + 1}"',
                f'{indent}location: "{zones[scene % 5]}"',
                f'{indent}left: "{lead_name}"',
                f'{indent}right: "{npc_name}"',
                f'{indent}speaker: "{speaker}"',
                f'{indent}to: "{listener}"',
            ])
            scene += 1
        out.append(line)
    text = TIMING_RE.sub("", _ensure_light_mix(_shorten_spoken("\n".join(out))))
    return mark_sections(text)
