"""Micro-module: Zero-LLM Extractive Summarizer & Natural Co-Writer Communication."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

from absurd_engine.generators.sentence_polisher import polish_sentence

_STOPWORDS = frozenset({
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "is", "are", "was", "were", "be", "been", "this",
    "that", "it", "its", "as", "into", "about", "than", "then", "so", "if",
})

_CUE_WORDS = frozenset({
    "why", "because", "never", "always", "stop", "secret", "instead", "save",
    "fix", "mistake", "actually", "truth", "first", "real", "fast",
})


def _split_sentences(text: str) -> list[str]:
    raw = re.split(r"(?<=[.!?])\s+|\n+", (text or "").strip())
    return [s.strip() for s in raw if len(s.strip()) >= 4]


def summarize_text(text: str, max_sentences: int = 2, max_words: int = 42) -> str:
    """Extractive, frequency + position + cue-weighted summary with polished flow."""
    sentences = _split_sentences(text)
    if not sentences:
        return ""
    if len(sentences) <= max_sentences:
        joined = " ".join(polish_sentence(s) for s in sentences)
        words = joined.split()
        if len(words) <= max_words:
            return joined

    tokens = [
        w.lower().strip(".,!?\"'—")
        for w in re.findall(r"[A-Za-z0-9']+", text)
        if len(w) > 2 and w.lower() not in _STOPWORDS
    ]
    freq = Counter(tokens)
    scored: list[tuple[float, int, str]] = []
    n = len(sentences)
    for idx, sent in enumerate(sentences):
        s_words = [w.lower().strip(".,!?\"'—") for w in re.findall(r"[A-Za-z0-9']+", sent)]
        tf_score = sum(freq.get(w, 0) for w in s_words) / max(1, len(s_words))
        cue_bonus = sum(0.35 for w in s_words if w in _CUE_WORDS)
        pos_bonus = 0.5 if idx == 0 else (0.35 if idx == n - 1 else 0.0)
        scored.append((tf_score + cue_bonus + pos_bonus, idx, sent))

    top = sorted(scored, key=lambda x: x[0], reverse=True)[:max(1, max_sentences)]
    ordered = sorted(top, key=lambda x: x[1])
    out_parts: list[str] = []
    word_total = 0
    for _, _, sent in ordered:
        clean = polish_sentence(sent)
        w_len = len(clean.split())
        if out_parts and word_total + w_len > max_words:
            break
        out_parts.append(clean)
        word_total += w_len
    return " ".join(out_parts) if out_parts else polish_sentence(ordered[0][2])


def summarize_script_beats(
    beats: list[dict[str, Any]] | list[str],
    title: str = "",
) -> dict[str, Any]:
    """Summarize a multi-beat script into a crisp TL;DR and key takeaways."""
    lines: list[str] = []
    for b in beats:
        if isinstance(b, dict):
            line = str(b.get("spoken_line") or b.get("spokenText") or b.get("spoken") or "").strip()
        else:
            line = str(b).strip()
        if line:
            lines.append(polish_sentence(line))

    if not lines:
        return {"tldr": "", "key_points": [], "word_count": 0, "read_time_sec": 0.0}

    hook = lines[0]
    payoff = lines[-1] if len(lines) > 1 else ""
    tldr_raw = f"{hook} {payoff}".strip()
    tldr = f"{title.strip()}: {tldr_raw}" if title.strip() else tldr_raw
    total_words = sum(len(l.split()) for l in lines)
    return {
        "tldr": polish_sentence(tldr),
        "key_points": lines,
        "word_count": total_words,
        "read_time_sec": round(total_words / 2.3, 1),
    }


def format_cowriter_brief(
    topic: str,
    hook_type: str,
    tldr: str,
    tips: list[str] | None = None,
) -> str:
    """Create clear, human-friendly co-writer communication for a generated script."""
    style = "a debate-starting rage-bait hook" if hook_type == "rage_bait" else "a curiosity open-loop hook"
    next_tip = tips[0] if tips else "Deliver the opening line fast and hold a half-second pause before the payoff."
    return (
        f"Here's the angle for {topic}: it opens with {style} and resolves cleanly at the end. "
        f"TL;DR: {polish_sentence(tldr)} Next move: {polish_sentence(next_tip)}"
    )
