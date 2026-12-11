from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings
from absurd_engine.schemas import KeywordScriptBeat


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


def test_ten_second_scripts_stay_within_spoken_budget_and_market_danger_labs(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "shorts.db"))
    client = TestClient(app)
    response = client.post(
        "/scripts/from-keyword",
        json={"query": "random marketing for Danger.Labs 10s", "duration_seconds": 10},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["target_duration_seconds"] == 10
    assert data["total_words"] <= 23
    assert data["estimated_duration_seconds"] <= 10
    assert "Danger.Labs" in data["full_script"]
    assert any("social" in beat["spoken_line"].lower() or "website" in beat["spoken_line"].lower() for beat in data["beats"])


def test_keyword_script_defaults_to_ten_seconds_and_honors_explicit_duration(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "default-duration.db"))
    client = TestClient(app)

    default = client.post("/scripts/from-keyword", json={"query": "Danger.Labs social media and website services"})
    assert default.status_code == 200
    assert default.json()["target_duration_seconds"] == 10
    assert default.json()["total_words"] <= 23
    assert default.json()["estimated_duration_seconds"] <= 10

    explicit = client.post("/scripts/from-keyword", json={"query": "Danger.Labs website 15s"})
    assert explicit.status_code == 200
    assert explicit.json()["target_duration_seconds"] == 15

    hyphenated = client.post("/scripts/from-keyword", json={"query": "Danger.Labs website 15-second"})
    assert hyphenated.status_code == 200
    assert hyphenated.json()["target_duration_seconds"] == 15


def test_chat_defaults_to_ten_and_honors_hyphenated_refinement_duration_and_parts(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "chat-default.db"))
    client = TestClient(app)

    default = client.post("/chat", json={"messages": [{"role": "user", "content": "Write a script about an office printer"}]})
    assert default.status_code == 200
    assert default.json()["script"]["target_duration_seconds"] == 10

    refined = client.post(
        "/chat",
        json={
            "messages": [
                {"role": "user", "content": "Danger.Labs website service"},
                {"role": "assistant", "content": "Previous draft"},
                {"role": "user", "content": "Make it a 15-second script split into 3 parts"},
            ]
        },
    )
    assert refined.status_code == 200
    assert refined.json()["script"]["target_duration_seconds"] == 15
    assert len(refined.json()["script"]["beats"]) == 3


def test_spoken_profanity_is_replaced_with_a_beep_marker():
    beat = KeywordScriptBeat(
        beat_number=1,
        time_window="0s-3s",
        spoken_line="Damn, this shit failed.",
        word_count=5,
    )
    assert beat.spoken_line == "[BEEP], this [BEEP] failed."
