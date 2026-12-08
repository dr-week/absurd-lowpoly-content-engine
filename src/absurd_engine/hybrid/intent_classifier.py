"""Micro-module: Lightweight Pure-Python TF-IDF Intent & Niche Classifier (<1ms)."""

from __future__ import annotations

import math
import re
from collections import Counter

_INTENT_PROTOTYPES: dict[str, str] = {
    "human_comedy": "what makes us human relatable everyday overthinking awkward introvert sleep 3am waiter fridge towel text",
    "business_marketing": "random business fail marketing problem ads roas funnel ctr conversion brand retention customer lead",
    "auto_ad": "car bike superbike motorcycle sedan suv scooter headlight exhaust drift highway showroom test drive",
    "event_promo": "job fair hiring walk-in career recruitment event expo workshop festival college fest goa pune promo",
    "food_chai": "chai tea coffee cold brew maggi food samosa pizza biryani cafe stall restaurant street",
    "wedding_desi": "wedding dj baraat sangeet shaadi dance floor uncle dulha dulhan paneer",
    "landlord_rent": "landlord deposit painting charges broker flatmate pg hostel rent",
    "tech_saas": "ai software app saas code bug startup pitch deck founder demo developer",
}

_TOKEN_RE = re.compile(r"[a-z0-9']+")


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def classify_intent(query: str) -> tuple[str, float]:
    """Return (best_intent, confidence_0_to_1) using TF-IDF cosine similarity."""
    q_tokens = _tokenize(query)
    if not q_tokens:
        return ("general", 0.0)

    docs = {k: _tokenize(v) for k, v in _INTENT_PROTOTYPES.items()}
    n_docs = len(docs)
    df: Counter[str] = Counter()
    for toks in docs.values():
        df.update(set(toks))

    def _tfidf(toks: list[str]) -> dict[str, float]:
        tf = Counter(toks)
        total = max(1, len(toks))
        return {
            t: (c / total) * (math.log((n_docs + 1) / (df.get(t, 0) + 1)) + 1.0)
            for t, c in tf.items()
        }

    q_vec = _tfidf(q_tokens)
    q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0

    best_intent = "general"
    best_score = 0.0
    for intent, toks in docs.items():
        d_vec = _tfidf(toks)
        d_norm = math.sqrt(sum(v * v for v in d_vec.values())) or 1.0
        dot = sum(q_vec[t] * d_vec.get(t, 0.0) for t in q_vec)
        score = dot / (q_norm * d_norm)
        if score > best_score:
            best_score = score
            best_intent = intent

    if best_score < 0.08:
        return ("general", round(best_score, 3))
    return (best_intent, round(best_score, 3))
