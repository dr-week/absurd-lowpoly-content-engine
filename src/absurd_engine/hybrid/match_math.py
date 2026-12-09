"""Micro-module: Mathematical Formulas, Structured Scoring & General System Calculators."""

from __future__ import annotations

import math
import re
from typing import Any, Literal

from pydantic import BaseModel

_WORD_RE = re.compile(r"[a-z0-9']+")
_STOP = frozenset({"the", "a", "an", "is", "are", "to", "of", "in", "on", "for", "with", "and", "or", "this", "that"})


class PacingMetrics(BaseModel):
    word_count: int
    target_words: int
    words_per_beat: float
    avg_word_length: float
    effective_wps: float
    target_seconds: int
    estimated_seconds: float
    delta_seconds: float
    pacing_ratio: float
    pacing_gaussian: float
    fit_status: Literal["under", "optimal", "over"]


class RetentionScore(BaseModel):
    total_score: int
    open_loop_pts: int
    signal_pts: int
    pacing_pts: int
    engagement_velocity_index: float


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
    """Weighted token-rarity containment + Sorensen-Dice bigram similarity (0.0-1.0)."""
    q_toks = {_stem(t) for t in _tokens(query) if t not in _STOP} or {_stem(t) for t in _tokens(query)}
    t_toks = {_stem(t) for t in _tokens(target) if t not in _STOP} or {_stem(t) for t in _tokens(target)}
    if not q_toks or not t_toks:
        return 0.0
    shared = q_toks & t_toks
    weighted_hit = sum(1.0 + 0.15 * min(6, len(t)) for t in shared)
    weighted_den = sum(1.0 + 0.15 * min(6, len(t)) for t in (q_toks if len(q_toks) <= len(t_toks) else t_toks))
    tok_sim = weighted_hit / max(1e-6, weighted_den)

    q_c = re.sub(r"\s+", " ", query.lower().strip())
    t_c = re.sub(r"\s+", " ", target.lower().strip())
    q_bi = {q_c[i : i + 2] for i in range(max(0, len(q_c) - 1))}
    t_bi = {t_c[i : i + 2] for i in range(max(0, len(t_c) - 1))}
    dice = (2.0 * len(q_bi & t_bi) / (len(q_bi) + len(t_bi))) if (q_bi and t_bi) else 0.0
    phrase_bonus = 0.18 if (q_c in t_c or t_c in q_c) else 0.0
    return round(min(1.0, 0.65 * tok_sim + 0.25 * dice + phrase_bonus), 3)


def calculate_pacing_metrics(
    text_or_words: str | int,
    target_seconds: int = 10,
    beat_count: int = 4,
    base_wps: float = 2.3,
) -> dict[str, Any]:
    """Calculate length-adjusted speaking rate, Gaussian pacing fit, and beat allocation."""
    toks = [] if isinstance(text_or_words, int) else _tokens(text_or_words)
    word_count = text_or_words if isinstance(text_or_words, int) else len(toks)
    avg_len = round(sum(len(t) for t in toks) / max(1, len(toks)), 2) if toks else 4.8
    effective_wps = round(max(1.8, min(2.6, base_wps - max(0.0, avg_len - 5.2) * 0.12)), 2)

    target_sec = max(3, min(180, target_seconds))
    beats = max(1, min(12, beat_count))
    target_words = max(4, round(target_sec * effective_wps))
    est_sec = round(word_count / effective_wps, 1)
    ratio = round(word_count / max(1, target_words), 2)
    gaussian = round(math.exp(-((ratio - 1.0) ** 2) / (2.0 * (0.28**2))), 3)
    status: Literal["under", "optimal", "over"] = "optimal" if 0.75 <= ratio <= 1.15 else ("under" if ratio < 0.75 else "over")
    return PacingMetrics(
        word_count=word_count,
        target_words=target_words,
        words_per_beat=round(target_words / beats, 1),
        avg_word_length=avg_len,
        effective_wps=effective_wps,
        target_seconds=target_sec,
        estimated_seconds=est_sec,
        delta_seconds=round(est_sec - target_sec, 1),
        pacing_ratio=ratio,
        pacing_gaussian=gaussian,
        fit_status=status,
    ).model_dump()


def calculate_retention_score(
    beat_tags: list[str],
    signals_present: int = 6,
    pacing_ratio: float = 1.0,
) -> dict[str, Any]:
    """Score (0-100) using 3-step open-loop tags, 6-signal coverage, and Gaussian pacing."""
    has_ask = bool(beat_tags and beat_tags[0].startswith("[ASK - "))
    has_strengthen = "[STRENGTHEN]" in beat_tags[1:-1] if len(beat_tags) >= 3 else True
    has_answer = bool(beat_tags and beat_tags[-1] == "[ANSWER]")
    loop_pts = (15 if has_ask else 0) + (10 if has_strengthen else 0) + (15 if has_answer else 0)
    signal_pts = min(6, max(0, signals_present)) * 6
    gaussian = math.exp(-((pacing_ratio - 1.0) ** 2) / (2.0 * (0.28**2)))
    pacing_pts = round(24 * gaussian)
    loop_norm = loop_pts / 40.0
    sig_norm = signal_pts / 36.0
    evi = round((2 * loop_norm * sig_norm / (loop_norm + sig_norm)) if (loop_norm + sig_norm) > 0 else 0.0, 3)
    return RetentionScore(
        total_score=min(100, loop_pts + signal_pts + pacing_pts),
        open_loop_pts=loop_pts,
        signal_pts=signal_pts,
        pacing_pts=pacing_pts,
        engagement_velocity_index=evi,
    ).model_dump()


def calculate_ab_winner(
    views_a: int,
    engagements_a: int,
    views_b: int,
    engagements_b: int,
) -> dict[str, Any]:
    """Laplace-smoothed engagement rate comparison for A/B Arena and variant ranking."""
    rate_a = (max(0, engagements_a) + 1.0) / (max(0, views_a) + 10.0)
    rate_b = (max(0, engagements_b) + 1.0) / (max(0, views_b) + 10.0)
    winner = "A" if rate_a > rate_b else ("B" if rate_b > rate_a else "tie")
    lift_pct = round((abs(rate_a - rate_b) / max(1e-6, min(rate_a, rate_b))) * 100.0, 1)
    return {"winner": winner, "rate_a": round(rate_a, 4), "rate_b": round(rate_b, 4), "lift_pct": lift_pct}
