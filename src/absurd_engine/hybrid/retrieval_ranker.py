"""Micro-module: FTS5 Meme/Slang Retrieval + Thumbs Up/Down Feedback Ranker."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from absurd_engine.meme_dialog_db import MemeDialogDB
from absurd_engine.slang_dictionary import list_dictionary


def load_feedback_weights(feedback_path: Path | None = None) -> dict[str, int]:
    """Compute net +1/-1 preference scores from logs/chat/feedback.jsonl."""
    path = feedback_path or (Path(__file__).resolve().parents[3] / "logs" / "chat" / "feedback.jsonl")
    weights: dict[str, int] = defaultdict(int)
    if not path.exists():
        return weights
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except Exception:
            continue
        vote = str(row.get("vote") or "").lower()
        delta = 1 if vote == "up" else (-1 if vote == "down" else 0)
        if delta == 0:
            continue
        content = str(row.get("content") or "").lower()
        for tok in set(content.split()):
            if len(tok) >= 4:
                weights[tok.strip(".,:;\"'")] += delta
    return weights


def retrieve_ranked_dialogs(
    query: str,
    best_beat: str,
    db_path: str | Path = "data/absurd_engine.db",
    limit: int = 3,
) -> list[str]:
    """Retrieve and rank viral dialogs + slang examples for a beat using FTS5 + feedback weights."""
    weights = load_feedback_weights()
    candidates: list[tuple[int, str]] = []

    meme_db = MemeDialogDB(db_path)
    for item in meme_db.search(query, limit=6):
        if item.get("best_beat") == best_beat:
            line = str(item["dialog_line"])
            score = 2 + sum(weights.get(w.lower().strip(".,!?"), 0) for w in line.split())
            candidates.append((score, line))

    for entry in list_dictionary(q=query):
        if entry.best_beat == best_beat:
            score = 3 + sum(weights.get(w.lower().strip(".,!?"), 0) for w in entry.example_dialog.split())
            candidates.append((score, entry.example_dialog))

    if not candidates:
        for entry in list_dictionary():
            if entry.best_beat == best_beat:
                score = sum(weights.get(w.lower().strip(".,!?"), 0) for w in entry.example_dialog.split())
                candidates.append((score, entry.example_dialog))

    candidates.sort(key=lambda x: x[0], reverse=True)
    seen: set[str] = set()
    out: list[str] = []
    for _, line in candidates:
        if line not in seen:
            seen.add(line)
            out.append(line)
        if len(out) >= limit:
            break
    return out
