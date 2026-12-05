"""Module: Any-Keyword & Custom-Duration Script Generator (2.3 words/sec pacing)."""

from __future__ import annotations

import re

from absurd_engine.llm.base import BaseLLMProvider
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.schemas import (
    KeywordScriptBeat,
    KeywordScriptRequest,
    KeywordScriptResult,
)

WORDS_PER_SECOND = 2.3
_TIME_RE = re.compile(r"\b(\d{1,3})\s*(?:s|sec|secs|second|seconds)\b", re.IGNORECASE)


def parse_keyword_and_duration(query: str, explicit_seconds: int | None = None) -> tuple[str, int]:
    """Extract clean keyword and target duration in seconds from any user query."""
    duration = explicit_seconds
    cleaned = query.strip()
    match = _TIME_RE.search(cleaned)
    if match:
        if duration is None:
            duration = max(3, min(180, int(match.group(1))))
        cleaned = _TIME_RE.sub("", cleaned).strip(" -,:;")
    return (cleaned or "everyday chaos"), (duration or 20)


def _pad_or_trim_words(text: str, target_words: int) -> str:
    words = text.split()
    extensions = [
        "Everyone nods like this is completely normal.",
        "Nobody wants to check the actual numbers on screen.",
        "The backup plan is literally a torn sticky note.",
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


def _fetch_online_keyword_fact(keyword: str) -> str:
    """Lightweight, zero-key online lookup (1.2s timeout) so random keywords get real-world grounding."""
    clean = keyword.strip()
    if len(clean) < 2:
        return ""
    try:
        import httpx
        from urllib.parse import quote

        slug = quote(clean.replace(" ", "_"))
        resp = httpx.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}",
            timeout=1.2,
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
    """Generate a spoken script from any keyword scaled to the requested duration."""
    keyword, target_sec = parse_keyword_and_duration(req.query, req.duration_seconds)
    target_total_words = max(8, round(target_sec * WORDS_PER_SECOND))
    beat_count = 4
    part_titles = ["Part 1", "Part 2", "Part 3", "Part 4"]

    if isinstance(provider, MockLLMProvider):
        online_fact = _fetch_online_keyword_fact(keyword)
        setup_line = (
            f"{online_fact} Yet someone still turned {keyword} into a crisis."
            if online_fact
            else f"At first {keyword} looks simple, then someone adds one absurd rule."
        )
        templates = [
            f"Wait—why does {keyword} always turn into a full emergency?",
            setup_line,
            f"Now everyone is staring at {keyword} like it controls the whole building.",
            f"Wait—was the real fix for {keyword} sitting right in front of us?",
        ]
        base_per_beat = target_total_words // beat_count
        remainder = target_total_words % beat_count
        beats: list[KeywordScriptBeat] = []
        cursor = 0.0
        step = target_sec / beat_count
        for i in range(beat_count):
            w_target = base_per_beat + (1 if i < remainder else 0)
            line = _pad_or_trim_words(templates[i], w_target)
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
        wants_split = bool(re.search(r"\b(split|divide|4\s*parts|in\s*parts|separate\s*parts)\b", req.query, re.I))
        if wants_split:
            blocks = [
                f"#### {part_titles[i]} ({b.time_window})\n```text\n{b.spoken_line}\n```"
                for i, b in enumerate(beats)
            ]
            full_script = "\n\n".join(blocks)
        else:
            transitions = ["hard-cut", "snap-zoom-in", "whip-pan", "deadpan-freeze"]
            cameras = ["wide-eye-level", "tight-45mm", "dutch-tilt", "static-deadpan"]
            actions = [
                f'Character A freezes holding a blinking tablet on "{keyword}"',
                "Character B slaps a crooked sticky note onto a towering dashboard",
                "Red warning light pulses across the monitor while paper slips scatter",
                "Both characters stare deadpan straight into the lens without blinking",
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
                '  style: "1998 PS1 low-poly / 2D anime-meets-reality, flat shading"',
                '  kinetic_ui: "cubic-bezier(0.16, 1, 0.3, 1), 2-5 word badges"',
                "viral_mechanics:",
                '  viral_score: "96%"',
                '  curiosity_gap: "Shows the operational mistake 2 seconds before impact"',
                f'  pov_overlay: "POV: {keyword}"',
                "characters:",
                '  character_a: "Deadpan founder in navy hoodie, round glasses, iced coffee"',
                '  character_b: "Panicked 3D mascot with clipboard, visor & blinking red timer"',
                "scenes:",
                *[
                    f'  - part: "{part_titles[i]} ({b.time_window})"\n    action: "{actions[i]}"\n    camera: "{cameras[i]}"\n    transition: "{transitions[i]}"\n    spoken: "{b.spoken_line}"'
                    for i, b in enumerate(beats)
                ],
                'sfx: "kettle whistle, mechanical click, tension riser, deadpan room tone"',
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

    return provider.generate_structured(
        system_prompt=(
            f"Write a {target_sec}-second ({beat_count}-beat, ~{target_total_words} spoken words at 2.3 w/s) "
            f"conversational script for the keyword '{keyword}' in tone '{req.tone}'."
        ),
        user_prompt=f"Keyword: {keyword}\nTarget duration: {target_sec} seconds\nTarget total words: {target_total_words}",
        schema=KeywordScriptResult,
        temperature=0.85,
    )
