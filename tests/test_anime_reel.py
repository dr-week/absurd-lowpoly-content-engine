from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_anime_reel_endpoint_returns_under_80_line_yaml_and_persists_context(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "test.db"))
    client = TestClient(app)

    res1 = client.post(
        "/anime-reels/generate",
        json={
            "topic": "ordering a dish that vanished years ago",
            "pov_line": "POV: ordering a dish that vanished years ago",
        },
    )
    assert res1.status_code == 200
    d1 = res1.json()
    assert d1["reel_id"]
    assert d1["line_count"] < 80
    assert "reel_concept:" in d1["yaml_prompt"]
    assert "POV: ordering a dish that vanished years ago" in d1["yaml_prompt"]
    assert len(d1["spec"]["scenes"]) == 3
    assert sum(len(s["spoken_line"].split()) for s in d1["spec"]["scenes"]) <= 20
    assert all(len(s["spoken_line"].split()) <= limit for s, limit in zip(d1["spec"]["scenes"], (6, 7, 7), strict=True))
    assert d1["spec"]["scenes"][0]["keyword_ui"] is None

    # Second call should automatically avoid characters/story_logic from the first saved reel
    res2 = client.post(
        "/anime-reels/generate",
        json={"topic": "Sir Untracked Ad Spend guesses which post brought sales"},
    )
    assert res2.status_code == 200
    d2 = res2.json()
    assert d2["spec"]["character_a"] != d1["spec"]["character_a"]
    assert d2["spec"]["character_b"] != d1["spec"]["character_b"]
    assert d2["spec"]["story_logic"] != d1["spec"]["story_logic"]

    # List & fetch saved context
    listed = client.get("/anime-reels").json()
    assert len(listed) == 2
    fetched = client.get(f"/anime-reels/{d1['reel_id']}").json()
    assert fetched["yaml_prompt"] == d1["yaml_prompt"]


def test_viral_bank_and_random_anime_reel(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "test.db"))
    client = TestClient(app)

    bank = client.get("/viral-bank?category=business_blind_spots")
    assert bank.status_code == 200
    bdata = bank.json()
    assert bdata["count"] >= 5
    assert "social_media" in bdata["client_education_pillars"]

    r1 = client.post("/anime-reels/random?category=impending_pain")
    r2 = client.post("/anime-reels/random?category=impending_pain")
    assert r1.status_code == 200 and r2.status_code == 200
    assert r1.json()["topic"] != r2.json()["topic"]
    assert r1.json()["line_count"] < 80
    assert r2.json()["line_count"] < 80
    assert "00:00:0" in r1.json()["voiceover_srt"]


def test_ab_arena_returns_3_unique_variants_and_winner(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "ab.db"))
    client = TestClient(app)

    res = client.post(
        "/anime-reels/ab-arena",
        json={"topic": "Sir Untracked Ad Spend guesses which post brought sales"},
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data["variants"]) == 3
    assert 0 <= data["winner_index"] < 3
    chars = {v["spec"]["character_a"] for v in data["variants"]}
    assert len(chars) == 3


def test_character_lock_winners_and_production_bundle(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "bundle.db"))
    client = TestClient(app)

    locked_a = "hot relatable cel-shaded anime founder, cobalt trench, sleek ponytail"
    res = client.post(
        "/anime-reels/generate",
        json={
            "topic": "POV: founder automates everything",
            "locked_character_a": locked_a,
        },
    )
    assert res.status_code == 200
    reel_id = res.json()["reel_id"]
    assert res.json()["spec"]["character_a"] == locked_a

    m = client.post(
        f"/anime-reels/{reel_id}/metrics",
        json={"views": 12400, "saves": 410, "ctr_percent": 3.2, "cpa": 14.5},
    )
    assert m.status_code == 200
    winners = client.get("/anime-reels/winners").json()
    assert winners[0]["reel_id"] == reel_id
    assert winners[0]["saves"] == 410

    bundle = client.get(f"/anime-reels/{reel_id}/bundle")
    assert bundle.status_code == 200
    bdata = bundle.json()
    assert bdata["character_lock"]["character_a"] == locked_a
    assert len(bdata["sfx_checklist"]) >= 1
    assert "00:00:0" in bdata["voiceover_srt"]
