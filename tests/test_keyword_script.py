from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_keyword_script_scales_with_random_keywords_and_timeframes(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "kw.db"))
    client = TestClient(app)

    cases = [
        ("samosa 8s", 8),
        ("coffee 15s", 15),
        ("startup", 30),
        ("AI agents 60 sec", 60),
    ]
    for query, expected_sec in cases:
        payload = {"query": query}
        if query == "startup":
            payload["duration_seconds"] = 30
        res = client.post("/scripts/from-keyword", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["target_duration_seconds"] == expected_sec
        assert abs(data["estimated_duration_seconds"] - expected_sec) <= 1.5
        assert len(data["beats"]) == 4
        for p in ("Part 1", "Part 2", "Part 3", "Part 4"):
            assert p in data["full_script"]
