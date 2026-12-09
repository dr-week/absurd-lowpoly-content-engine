"""Micro-module: Automated Online Research Integration for Hybrid Engine & Unified DB."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from absurd_engine.config import EngineSettings
from absurd_engine.generators.topic_improver import suggest_clear_topics
from absurd_engine.knowledge_db import KnowledgeBaseDB
from absurd_engine.research_learner import research_and_persist


def auto_research_topics(
    topics: list[str] | None = None,
    db_path: str | Path = "data/absurd_engine.db",
    limit: int = 5,
) -> dict[str, Any]:
    """Run safe, allowlisted background research on random or specified topics."""
    cfg = EngineSettings(db_path=Path(db_path))
    target_topics = [t.strip() for t in (topics or []) if t.strip()]
    if not target_topics:
        target_topics = [item["topic"] for item in suggest_clear_topics(count=max(1, min(limit, 10)))]

    results: list[dict[str, Any]] = []
    for topic in target_topics[: max(1, min(limit, 10))]:
        learned = research_and_persist(topic, cfg)
        results.append({
            "topic": topic,
            "record_id": learned.get("record_id", ""),
            "domain": learned.get("domain", ""),
            "signals_count": len(learned.get("google_news_signals", [])),
        })
    return {"ok": True, "researched_count": len(results), "results": results}


def get_or_learn_grounding(
    topic: str,
    db_path: str | Path = "data/absurd_engine.db",
    auto_fetch: bool = False,
) -> dict[str, Any]:
    """Return cached FTS5 grounding for topic, optionally running safe online research."""
    kb = KnowledgeBaseDB(db_path)
    hits = kb.search(topic, limit=2)
    if not hits and auto_fetch:
        research_and_persist(topic, EngineSettings(db_path=Path(db_path)))
        hits = kb.search(topic, limit=2)

    return {
        "grounded": len(hits) > 0,
        "references": [
            {"id": h.get("id", ""), "title": h.get("title", ""), "summary": h.get("summary", "")}
            for h in hits[:2]
        ],
    }
