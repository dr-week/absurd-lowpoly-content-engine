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
    fillers = [
        "and", "nobody", "stopped", "to", "question", "why", "this", "happens",
        "every", "single", "week", "without", "fail", "right", "in", "front", "of", "us",
    ]
    idx = 0
    while len(words) < target_words:
        words.append(fillers[idx % len(fillers)])
        idx += 1
    if len(words) > target_words:
        words = words[:target_words]
    out = " ".join(words).rstrip(".,;:")
    if not out.endswith(("?", "!")):
        out += "."
    return out


def generate_keyword_script(
    provider: BaseLLMProvider,
    req: KeywordScriptRequest,
) -> KeywordScriptResult:
    """Generate a spoken script from any keyword scaled to the requested duration."""
    keyword, target_sec = parse_keyword_and_duration(req.query, req.duration_seconds)
    target_total_words = max(7, round(target_sec * WORDS_PER_SECOND))
    beat_count = 3 if target_sec <= 12 else (4 if target_sec <= 25 else (5 if target_sec <= 45 else 6))

    if isinstance(provider, MockLLMProvider):
        templates = [
            f"Wait—why does {keyword} always turn into a full emergency?",
            f"At first {keyword} looks simple, then someone adds one tiny rule.",
            f"Now everyone is staring at {keyword} like it controls the whole building.",
            f"Meanwhile the actual fix for {keyword} was sitting right on the desk.",
            f"Nobody wants to admit {keyword} only broke because we overcomplicated it.",
            f"So next time {keyword} shows up, ask one question before panicking.",
        ]
        base_per_beat = target_total_words // beat_count
        remainder = target_total_words % beat_count
        beats: list[KeywordScriptBeat] = []
        cursor = 0.0
        step = target_sec / beat_count
        for i in range(beat_count):
            w_target = base_per_beat + (1 if i < remainder else 0)
            line = _pad_or_trim_words(templates[i % len(templates)], w_target)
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
        return KeywordScriptResult(
            keyword=keyword,
            target_duration_seconds=target_sec,
            estimated_duration_seconds=round(total_words / WORDS_PER_SECOND, 1),
            total_words=total_words,
            beats=beats,
            full_script="\n".join(f"[{b.time_window}] {b.spoken_line}" for b in beats),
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
