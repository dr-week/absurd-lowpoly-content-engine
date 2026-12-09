"""Tests for the external-app Public API (/v1/*)."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_public_v1_health_generate_and_validate(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "pub.db"))
    client = TestClient(app)

    h = client.get("/v1/health")
    assert h.status_code == 200
    assert h.json()["status"] == "ok"
    assert h.json()["version"] == "v1"

    gen = client.post(
        "/v1/scripts/generate",
        json={"prompt": "D2C skincare ad 10s", "hook_type": "rage_bait", "format": "both"},
    )
    assert gen.status_code == 200
    body = gen.json()
    assert body["ok"] is True
    assert body["hook_type"] == "rage_bait"
    assert body["duration_seconds"] == 10
    assert body["beats"][0]["beat_tag"] == "[ASK - RAGE BAIT]"
    assert body["algorithm_signals"] is not None
    assert "yaml_script" in body

    val_ok = client.post(
        "/v1/scripts/validate",
        json={
            "beat_tags": [b["beat_tag"] for b in body["beats"]],
            "algorithm_signals": body["algorithm_signals"],
        },
    )
    assert val_ok.status_code == 200
    assert val_ok.json() == {"valid": True, "issues": []}

    val_bad = client.post(
        "/v1/scripts/validate",
        json={"beat_tags": ["[STRENGTHEN]"], "algorithm_signals": None},
    )
    assert val_bad.status_code == 200
    assert val_bad.json()["valid"] is False


def test_public_v1_optional_api_key_auth(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("ABSURD_PUBLIC_API_KEY", "secret-app-key")
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "auth.db"))
    client = TestClient(app)

    denied = client.post("/v1/scripts/generate", json={"prompt": "coffee 10s"})
    assert denied.status_code == 401

    ok_header = client.post(
        "/v1/scripts/generate",
        headers={"X-API-Key": "secret-app-key"},
        json={"prompt": "coffee 10s", "format": "json"},
    )
    assert ok_header.status_code == 200
    assert "yaml_script" not in ok_header.json()

    ok_bearer = client.post(
        "/v1/scripts/generate",
        headers={"Authorization": "Bearer secret-app-key"},
        json={"prompt": "coffee 10s"},
    )
    assert ok_bearer.status_code == 200


def test_public_v1_dictionary_endpoints(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "dict.db"))
    client = TestClient(app)

    all_items = client.get("/v1/dictionary?q=delulu")
    assert all_items.status_code == 200
    assert all_items.json()["count"] >= 1
    assert all_items.json()["items"][0]["meaning"]

    word = client.get("/v1/dictionary/Jugaad")
    assert word.status_code == 200
    assert word.json()["category"] == "hinglish"
    assert word.json()["example_dialog"]

    added = client.post(
        "/v1/dictionary",
        json={
            "term": "Chai-Break",
            "category": "hinglish",
            "meaning": "An urgent 5-minute tea pause that lasts 45 minutes.",
            "example_dialog": "Quick chai-break—see you next quarter.",
            "best_beat": "payoff",
        },
    )
    assert added.status_code == 200
    assert client.get("/v1/dictionary/Chai-Break").status_code == 200
    assert client.get("/v1/dictionary/Aura").status_code == 200
    assert client.get("/v1/dictionary/Bawaal").status_code == 200
    assert client.get("/v1/dictionary/Pattern Interrupt").status_code == 200


def test_public_v1_clear_topic_suggestions(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "topics.db"))
    client = TestClient(app)

    res = client.get("/v1/topics/suggest?count=10")
    assert res.status_code == 200
    data = res.json()
    assert data["count"] == 10
    assert all("Just Broke the Script" not in t["topic"] for t in data["topics"])

    wed = client.post("/v1/scripts/hybrid", json={"prompt": "Indian wedding DJ 10s"})
    assert wed.status_code == 200
    assert "dian" not in wed.json()["yaml_script"].lower() or "indian" in wed.json()["yaml_script"].lower()

    audit = client.get("/v1/topics/audit?count=10")
    assert audit.status_code == 200
    audit_data = audit.json()
    assert audit_data["count"] == 10
    assert audit_data["clean_count"] == 10

    b1 = client.get("/v1/trends/baits?count=10").json()
    b2 = client.get("/v1/trends/baits?count=10").json()
    assert b1["count"] == 10
    assert b1["clean_count"] == 10
    assert [x["topic"] for x in b1["items"]] != [x["topic"] for x in b2["items"]]
