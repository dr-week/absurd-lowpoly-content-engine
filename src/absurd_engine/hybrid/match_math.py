"""Micro-module: Reusable Fuzzy Match, Pacing Math & Retention Score Calculator."""

from __future__ import annotations

import re
from typing import Any

_WORD_RE = re.compile(r"[a-z0-9']+")


def _tokens(text: str) -> list[str]:
    return _WORD_RE.findall(text.lower())


def _stem(tok: str) -> str:
    if len(tok) > 4 and tok.endswith(("ing", "ies")):
        return tok[:-3]
    if len(tok) > 3 and tok.endswith(("es", "ed")):
        return tok[:-2]
    if len(tok) > 3 and tok.endswith("s"):
        return tok[:-1]
    return tok


def fuzzy_match_score(query: str, target: str) -> float:
    """Compute 0.0-1.0 similarity using stemmed containment + bigram overlap."""
    q_toks = {_stem(t) for t in _tokens(query)}
    t_toks = {_stem(t) for t in _tokens(target)}
    if not q_toks or not t_toks:
        return 0.0
    tok_overlap = len(q_toks & t_toks) / min(len(q_toks), len(t_toks))

    q_clean = re.sub(r"\s+", " ", query.lower().strip())
    t_clean = re.sub(r"\s+", " ", target.lower().strip())
    q_bi = {q_clean[i : i + 2] for i in range(max(0, len(q_clean) - 1))}
    t_bi = {t_clean[i : i + 2] for i in range(max(0, len(t_clean) - 1))}
    bi_sim = (len(q_bi & t_bi) / len(q_bi | t_bi)) if (q_bi and t_bi) else 0.0
    substr_bonus = 0.2 if (q_clean in t_clean or t_clean in q_clean) else 0.0
    return round(min(1.0, 0.65 * tok_overlap + 0.25 * bi_sim + substr_bonus), 3)


def calculate_pacing_metrics(
    text_or_words: str | int,
    target_seconds: int = 10,
    beat_count: int = 4,
    words_per_sec: float = 2.3,
) -> dict[str, Any]:
    """Calculate spoken duration, word budget, pacing ratio, and beat allocation."""
    word_count = (
        text_or_words
        if isinstance(text_or_words, int)
        else len(_tokens(text_or_words))
    )
    target_sec = max(3, min(180, target_seconds))
    beats = max(1, min(12, beat_count))
    target_words = max(4, round(target_sec * words_per_sec))
    est_sec = round(word_count / words_per_sec, 1)
    ratio = round(word_count / max(1, target_words), 2)
    status = "optimal" if 0.75 <= ratio <= 1.15 else ("under" if ratio < 0.75 else "over")
    return {
        "word_count": word_count,
        "target_words": target_words,
        "words_per_beat": round(target_words / beats, 1),
        "target_seconds": target_sec,
        "estimated_seconds": est_sec,
        "delta_seconds": round(est_sec - target_sec, 1),
        "pacing_ratio": ratio,
        "fit_status": status,
    }


def calculate_retention_score(
    beat_tags: list[str],
    signals_present: int = 6,
    pacing_ratio: float = 1.0,
) -> dict[str, Any]:
    """Score a script (0-100) from 3-step open-loop tags, 6-signal coverage, and pacing."""
    has_ask = bool(beat_tags and beat_tags[0].startswith("[ASK - "))
    has_strengthen = "[STRENGTHEN]" in beat_tags[1:-1] if len(beat_tags) >= 3 else True
    has_answer = bool(beat_tags and beat_tags[-1] == "[ANSWER]")
    loop_pts = (15 if has_ask else 0) + (10 if has_strengthen else 0) + (15 if has_answer else 0)
    signal_pts = min(6, max(0, signals_present)) * 6  # up to 36 pts
    pacing_pts = 24 if 0.75 <= pacing_ratio <= 1.15 else (14 if 0.5 <= pacing_ratio <= 1.35 else 6)
    total = min(100, loop_pts + signal_pts + pacing_pts)
    return {
        "total_score": total,
        "open_loop_pts": loop_pts,
        "signal_pts": signal_pts,
        "pacing_pts": pacing_pts,
    }
