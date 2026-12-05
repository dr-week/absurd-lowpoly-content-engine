"""Module: Any-Keyword & Custom-Duration Script Generator (2.3 words/sec pacing)."""

from __future__ import annotations

import os
import random
import re
from functools import lru_cache

from absurd_engine.llm.base import BaseLLMProvider
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.mechanics import pick_mechanic
from absurd_engine.research_grounding import synthesize_research_brief
from absurd_engine.schemas import (
    KeywordScriptBeat,
    KeywordScriptRequest,
    KeywordScriptResult,
)

WORDS_PER_SECOND = 2.3
_TIME_RE = re.compile(r"\b(\d{1,3})\s*(?:s|sec|secs|second|seconds)\b", re.IGNORECASE)

_CHAR_A_POOL = (
    "2D anime founder in navy hoodie, round glasses, iced coffee",
    "2D anime ops lead in crisp white shirt, lanyard, cracked phone",
    "1998 PS1 low-poly shopkeeper in mustard vest, tiny clipboard",
    "2D anime intern in oversized denim jacket, dual-screen tablet",
    "1998 N64 low-poly strategist in charcoal blazer, brass ruler",
)

_CHAR_B_POOL = (
    "3D pufferfish mascot inflating nervously with a tiny red stamp",
    "2D anime Shiba Inu clerk wearing a paper visor and holding a whistle",
    "3D shoebill stork in a tiny tie staring deadpan at a blinking monitor",
    "3D capybara auditor calmly balancing a wobbling tower of sticky notes",
    "3D fennec fox with oversized radar ears clutching a tangled cable",
    "3D mantis shrimp wearing tiny boxing gloves beside a checkout button",
)

_MOTION_STYLES = (
    "Mixed Media / Collage",
    "Kinetic Typography",
    "3D Motion Graphics",
    "2D Vector / Flat",
    "UI/UX Motion",
)


def parse_keyword_and_duration(query: str, explicit_seconds: int | None = None) -> tuple[str, int]:
    """Extract clean keyword and target duration in seconds from any user query."""
    duration = explicit_seconds
    cleaned = query.strip()
    match = _TIME_RE.search(cleaned)
    if match:
        if duration is None:
            duration = max(3, min(180, int(match.group(1))))
        cleaned = _TIME_RE.sub("", cleaned).strip(" -,:;")
    cleaned = re.sub(
        r"^(need\s+a\s+script\s+for|script\s+for|make\s+a\s+script\s+for|write\s+a\s+script\s+for)\s+",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"\b(?:split|divide)\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:into|in)?\s*\d*\s*parts?\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -,:;")
    return (cleaned or "everyday chaos"), (duration or 20)


def parse_requested_part_count(query: str) -> tuple[bool, int]:
    """Return (wants_split, exact_part_count clamped to 2..6)."""
    wants_split = bool(re.search(r"\b(split|divide|\d+\s*parts?|in\s*parts?|separate\s*parts?)\b", query, re.I))
    m = re.search(r"\b(\d+)\s*parts?\b", query, re.I)
    count = int(m.group(1)) if m else 4
    return wants_split, max(2, min(6, count))


def _pad_or_trim_words(text: str, target_words: int) -> str:
    words = text.split()
    extensions = [
        "Nobody blinks while the warning light keeps pulsing.",
        "The backup plan is literally a torn sticky note.",
        "Everyone nods like this is completely normal.",
        "One five-second check would have saved the whole week.",
        "Still, the group chat insists everything is fine.",
    ]
    ext_idx = 0
    while len(words) < target_words and ext_idx < len(extensions):
        words.extend(extensions[ext_idx].split())
        ext_idx += 1
    if len(words) > target_words:
        words = words[:target_words]
    out = " ".join(words).rstrip(".,;:")
    if not out.endswith(("?", "!")):
        out += "."
    return out


@lru_cache(maxsize=256)
def _fetch_online_keyword_fact(keyword: str) -> str:
    """Lightweight, cached online lookup (0.5s timeout; skipped in fast/test mode)."""
    if os.getenv("PYTEST_CURRENT_TEST") or os.getenv("ABSURD_FAST_MODE") == "1":
        return ""
    clean = keyword.strip()
    if len(clean) < 2:
        return ""
    try:
        import httpx
        from urllib.parse import quote

        slug = quote(clean.replace(" ", "_"))
        resp = httpx.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}",
            timeout=0.5,
            headers={"Accept": "application/json"},
        )
        if resp.status_code == 200:
            extract = str(resp.json().get("extract") or "").strip()
            first = extract.split(". ")[0].strip()
            return first[:130]
    except Exception:
        return ""
    return ""


def generate_keyword_script(
    provider: BaseLLMProvider,
    req: KeywordScriptRequest,
) -> KeywordScriptResult:
    """Generate a viral, design-language-grounded script from any keyword scaled to the requested duration."""
    keyword, target_sec = parse_keyword_and_duration(req.query, req.duration_seconds)
    target_total_words = max(8, round(target_sec * WORDS_PER_SECOND))
    beat_count = 4
    part_titles = ["Part 1", "Part 2", "Part 3", "Part 4"]

    if isinstance(provider, MockLLMProvider):
        brief = synthesize_research_brief(keyword)
        rng = random.Random()
        char_a = rng.choice(_CHAR_A_POOL)
        char_b = rng.choice(_CHAR_B_POOL)
        motion = rng.choice(_MOTION_STYLES)
        mechanic = pick_mechanic()
        is_marketing = bool(re.search(r"\b(social media|content|marketing|reel|plan|ad|roas|growth|brand|funnel|hook)\b", keyword, re.I))
        is_food = bool(re.search(r"\b(chai|tea|coffee|maggi|food|samosa|pizza|biryani|cafe|stall|hotel)\b", keyword, re.I))
        is_money = bool(re.search(r"\b(invoice|client|landlord|deposit|salary|rent|tax|gst|upi|budget|startup)\b", keyword, re.I))

        if is_marketing:
            domain_lines = [
                "Posting daily with zero hook is paying rent to the algorithm.",
                "Everyone picked fonts while the first three seconds had zero tension.",
                "One broken bio link leaked forty warm buyers before noon.",
                "Fix the opening line and watch saves double tonight.",
            ]
        elif is_food:
            domain_lines = [
                f"He promised {keyword} in two minutes—my watch says twenty.",
                "The kettle whistles like an air-raid siren while nobody moves.",
                "Three buyers stare at an empty cup like it owes rent.",
                "He slides a napkin over and whispers, still steeping.",
            ]
        elif is_money:
            domain_lines = [
                f"Client loved {keyword} Monday, then vanished by invoice Friday.",
                "Suddenly everyone is in a week-long meeting with zero signature.",
                "The revised quote now has seventeen fonts and zero due date.",
                "One polite cutoff got the transfer in ten minutes.",
            ]
        else:
            domain_lines = [
                f"We ignored {keyword} all week—now the whole floor is panicking.",
                f"One tiny tweak turned {keyword} into {mechanic.name}.",
                "Everyone nods at the screen while the warning light blinks red.",
                f"Five seconds of prep on {keyword} saves the entire launch.",
            ]
        base_per_beat = target_total_words // beat_count
        remainder = target_total_words % beat_count
        beats: list[KeywordScriptBeat] = []
        cursor = 0.0
        step = target_sec / beat_count
        for i in range(beat_count):
            w_target = base_per_beat + (1 if i < remainder else 0)
            line = _pad_or_trim_words(domain_lines[i], w_target)
            end_t = min(float(target_sec), round(cursor + step, 1))
            beats.append(
                KeywordScriptBeat(
                    beat_number=i + 1,
                    time_window=f"{round(cursor, 1)}s-{end_t}s",
                    spoken_line=line,
                    word_count=len(line.split()),
                )
            )
            cursor = end_t
        total_words = sum(b.word_count for b in beats)
        wants_split, split_count = parse_requested_part_count(req.query)
        if wants_split:
            if split_count <= len(beats):
                selected = beats[: split_count - 1]
                tail_text = " ".join(b.spoken_line for b in beats[split_count - 1 :])
                tail_win = f"{beats[split_count - 1].time_window.split('-')[0]}-{beats[-1].time_window.split('-')[1]}"
                merged = [
                    *[(f"Part {i + 1}", b.time_window, b.spoken_line) for i, b in enumerate(selected)],
                    (f"Part {split_count}", tail_win, tail_text),
                ]
            else:
                merged = [(f"Part {i + 1}", b.time_window, b.spoken_line) for i, b in enumerate(beats)]
                while len(merged) < split_count:
                    idx = len(merged) + 1
                    merged.append((f"Part {idx}", f"{target_sec}s-{target_sec}s", f"Final CTA: lock {keyword} before launch."))
            blocks = [f"#### {title} ({win})\n```text\n{txt}\n```" for title, win, txt in merged]
            full_script = "\n\n".join(blocks)
        else:
            transitions = ["hard-cut", "snap-zoom-in", "whip-pan", "deadpan-freeze"]
            cameras = ["wide-eye-level", "tight-45mm", "dutch-tilt", "static-deadpan"]
            actions = [
                f'character_a_only freezes staring at "{keyword}" about to break',
                f"character_b_only slaps a crooked sticky note while {mechanic.visual_cue.lower()}",
                "character_a_only grips the desk as a red warning badge snaps in",
                "character_b_only stares deadpan into the lens without blinking",
            ]
            lines = [
                f'topic: "{keyword}"',
                f'duration: "{target_sec}s"',
                "design_language:",
                '  aspect_ratio: "9:16 (1080x1920)"',
                '  safe_zone: "middle 60% (Y: 420-1450px)"',
                "  colors:",
                '    canvas: "#F7F4EF"',
                '    ink: "#161618"',
                '    accent_cta: "#E85D2A"',
                '    trim_gold: "#D4A359"',
                f'  motion_treatment: "{motion}"',
                '  kinetic_ui: "cubic-bezier(0.16, 1, 0.3, 1), 2-5 word snap-slam badges"',
                '  frame_isolation: "strictly 1 character per frame"',
                '  negative_constraints: "ZERO numbers on screen, ZERO neon/sparks/particle clutter"',
                "viral_mechanics:",
                '  viral_score: "97%"',
                '  surprise_score: "96%"',
                '  curiosity_score: "98%"',
                f'  surreal_mechanic: "{mechanic.name}"',
                f'  pov_overlay: "POV: {keyword}"',
                "research_grounding:",
                f'  domain: "{brief.domain}"',
                f'  logical_angle: "{brief.logical_angle}"',
                f'  hook_strategy: "{brief.hook_strategy}"',
                "characters:",
                f'  character_a: "{char_a}"',
                f'  character_b: "{char_b}"',
                "scenes:",
                *[
                    f'  - part: "{part_titles[i]} ({b.time_window})"\n    action: "{actions[i]}"\n    camera: "{cameras[i]}"\n    transition: "{transitions[i]}"\n    spoken: "{b.spoken_line}"'
                    for i, b in enumerate(beats)
                ],
                'sfx: "1 crisp mechanical click, 1 kettle tension riser, deadpan room tone"',
            ]
            full_script = "```yaml\n" + "\n".join(lines) + "\n```"
        return KeywordScriptResult(
            keyword=keyword,
            target_duration_seconds=target_sec,
            estimated_duration_seconds=round(total_words / WORDS_PER_SECOND, 1),
            total_words=total_words,
            beats=beats,
            full_script=full_script,
        )

    brief = synthesize_research_brief(keyword)
    return provider.generate_structured(
        system_prompt=(
            f"Write a {target_sec}-second ({beat_count}-beat, ~{target_total_words} spoken words at 2.3 w/s) "
            f"script for '{keyword}' in tone '{req.tone}'. "
            f"Domain: {brief.domain}. Logical angle: {brief.logical_angle}. Hook strategy: {brief.hook_strategy}. "
            f"Groundings: {'; '.join(brief.knowledge_principles[:2])}."
        ),
        user_prompt=(
            f"Keyword: {keyword}\nTarget duration: {target_sec} seconds\n"
            f"Google News Signals: {brief.google_news_signals}\nTarget total words: {target_total_words}"
        ),
        schema=KeywordScriptResult,
        temperature=0.85,
    )
