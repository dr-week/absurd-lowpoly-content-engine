from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings
from absurd_engine.knowledge_db import KnowledgeBaseDB
from absurd_engine.research_learner import improve_database_from_logs, research_and_persist


def test_research_and_persist_enriches_knowledge_db(tmp_path: Path) -> None:
    db_path = tmp_path / "learn.db"
    settings = EngineSettings(llm_provider="mock", db_path=db_path)

    out = research_and_persist("quantum toaster startup", settings)
    assert out["rec_id"].startswith("learned:")

    kb = KnowledgeBaseDB(db_path)
    hits = kb.search("quantum toaster", limit=5)
    assert any("quantum toaster" in str(h.get("title", "")).lower() for h in hits)


def test_improve_database_from_logs_learns_validated_topics(tmp_path: Path) -> None:
    db_path = tmp_path / "logs_learn.db"
    settings = EngineSettings(llm_provider="mock", db_path=db_path)

    audit_dir = tmp_path / "logs" / "audit"
    audit_dir.mkdir(parents=True)
    (audit_dir / "sample.jsonl").write_text(
        "\n".join(
            [
                json.dumps({"extracted_keyword": "Solar Rickshaw", "passed": True}),
                json.dumps({"extracted_keyword": "Broken Bad Topic", "passed": False}),
            ]
        ),
        encoding="utf-8",
    )

    summary = improve_database_from_logs(settings, logs_root=tmp_path / "logs")
    assert summary["processed_files"] == 1
    assert "solar rickshaw" in summary["learned_topics"]
    assert "broken bad topic" not in summary["learned_topics"]

    kb = KnowledgeBaseDB(db_path)
    hits = kb.search("Solar Rickshaw", limit=5)
    assert len(hits) >= 1


def test_research_learn_and_improve_api_endpoints(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "api_learn.db"))
    client = TestClient(app)

    r1 = client.post("/research/learn", json={"topic": "electric auto rickshaw"})
    assert r1.status_code == 200
    assert r1.json()["learned"]["topic"] == "electric auto rickshaw"

    r2 = client.post("/research/improve-db")
    assert r2.status_code == 200
    assert "learned_topics_count" in r2.json()


def test_learning_guardrails_allowlist_sanitization_and_safe_rollback(tmp_path: Path) -> None:
    from absurd_engine.research_learner import (
        is_allowed_research_url,
        purge_learned_records,
        sanitize_learned_text,
    )

    # 1. Strict HTTPS host allowlist
    assert is_allowed_research_url("https://news.google.com/rss/search?q=chai") is True
    assert is_allowed_research_url("https://en.wikipedia.org/api/rest_v1/page/summary/Chai") is True
    assert is_allowed_research_url("https://suggestqueries.google.com/complete/search?q=chai") is True
    assert is_allowed_research_url("http://news.google.com/rss") is False
    assert is_allowed_research_url("https://evil.example.com/payload") is False

    # 2. Sanitization & anti-leak gate
    assert sanitize_learned_text("<script>alert(1)</script>") == ""
    assert sanitize_learned_text("viral_score: 97% chai stall") == ""
    assert sanitize_learned_text("Create a ad for cold brew +") == ""
    assert sanitize_learned_text("Goa Tech Job Fair") == "Goa Tech Job Fair"

    # 3. Non-destructive rollback preserves core seed records
    db_path = tmp_path / "guard.db"
    settings = EngineSettings(llm_provider="mock", db_path=db_path)
    kb = KnowledgeBaseDB(db_path)
    core_before = kb._conn.execute("SELECT COUNT(*) FROM kb_records WHERE id NOT LIKE 'learned:%'").fetchone()[0]
    assert core_before >= 10

    research_and_persist("electric ferry goa", settings)
    assert kb._conn.execute("SELECT COUNT(*) FROM kb_records WHERE id LIKE 'learned:%'").fetchone()[0] == 1

    app = create_app(settings)
    client = TestClient(app)
    learned_res = client.get("/research/learned")
    assert learned_res.status_code == 200
    assert learned_res.json()["count"] == 1

    purged = purge_learned_records(settings)
    assert purged["kb_purged"] == 1
    core_after = kb._conn.execute("SELECT COUNT(*) FROM kb_records WHERE id NOT LIKE 'learned:%'").fetchone()[0]
    assert core_after == core_before

