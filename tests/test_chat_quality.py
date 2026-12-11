from __future__ import annotations

import re
from pathlib import Path

import yaml
from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings

_DANGLING_ENDINGS = (
    "the.", "a.", "an.", "in.", "on.", "at.", "to.", "for.", "of.",
    "with.", "into.", "while.", "now.", "and.", "or.", "but.", "my.", "your.",
)


def _extract_yaml_block(full_script: str) -> str:
    m = re.search(r"```yaml\s*\n([\s\S]*?)```", full_script)
    return m.group(1) if m else full_script


def test_diverse_viral_scripts_have_no_truncation_valid_yaml_and_topic_relevance(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "quality.db"))
    client = TestClient(app)

    prompts = [
        "chai stall 10s",
        "zomato 1am delivery 15s",
        "indian dad wifi router 12s",
        "startup founder pitch deck 20s",
        "gym trainer protein scam 16s split in 4 parts",
        "monsoon pothole BMC 10s",
        "breakup text in Hinglish 15s",
        "wedding DJ bass drop 12s",
    ]

    for query in prompts:
        res = client.post("/scripts/from-keyword", json={"query": query})
        assert res.status_code == 200, f"Failed for {query}: {res.text}"
        data = res.json()
        full_script = data["full_script"]

        assert "whole floor is panicking" not in full_script.lower()
        for beat in data["beats"]:
            spoken_lower = beat["spoken_line"].strip().lower()
            last_tok = spoken_lower.split()[-1] if spoken_lower.split() else ""
            assert last_tok not in _DANGLING_ENDINGS, (
                f"Mid-sentence truncation in '{query}': {beat['spoken_line']}"
            )

        if "split in" not in query:
            parsed = yaml.safe_load(_extract_yaml_block(full_script))
            assert isinstance(parsed, dict)
            assert parsed["aspect_ratio"] == "9:16"
            assert len(parsed["scenes"]) == 4

        if "hinglish" in query.lower():
            assert re.search(r"\b(raat|baje|mein|hai|bhai|chup|gaya|aaya)\b", full_script, re.I), (
                f"Expected Hinglish cues for '{query}', got: {full_script}"
            )


def test_stateful_chat_endpoint_supports_multiturn_refinement(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "chat_state.db"))
    client = TestClient(app)

    r1 = client.post(
        "/chat",
        json={
            "thread_id": "test_thread",
            "messages": [{"role": "user", "content": "zomato 1am delivery 15s"}],
        },
    )
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["is_mock"] is True
    assert "zomato" in d1["keyword"].lower()

    r2 = client.post(
        "/chat",
        json={
            "thread_id": "test_thread",
            "messages": [
                {"role": "user", "content": "zomato 1am delivery 15s"},
                {"role": "assistant", "content": d1["reply"]},
                {"role": "user", "content": "make it Hinglish"},
            ],
        },
    )
    assert r2.status_code == 200
    d2 = r2.json()
    assert "zomato" in d2["keyword"].lower()
    assert re.search(r"\b(bhai|hai|gaya|chup|scene)\b", d2["reply"], re.I)

    r3 = client.post(
        "/chat",
        json={
            "thread_id": "test_thread",
            "active_topic": "zomato 1am delivery",
            "messages": [{"role": "user", "content": "/3-hooks"}],
        },
    )
    assert r3.status_code == 200
    assert "3 Hook Variants" in r3.json()["reply"]


def test_variable_times_and_parts_even_windows_no_duplicates(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "var_parts.db"))
    client = TestClient(app)

    cases = [
        ("breakup text in Hinglish 12s split in 2 parts", 12, 2),
        ("zomato 1am delivery 18s split in 3 parts", 18, 3),
        ("indian dad wifi router 30s split in 5 parts", 30, 5),
        ("gym trainer protein scam 24s divide into 6 parts", 24, 6),
    ]
    for query, expected_sec, expected_parts in cases:
        res = client.post("/chat", json={"messages": [{"role": "user", "content": query}]})
        assert res.status_code == 200
        data = res.json()["script"]
        assert data["target_duration_seconds"] == expected_sec
        assert len(data["beats"]) == expected_parts
        lines = [b["spoken_line"] for b in data["beats"]]
        assert len(set(lines)) == expected_parts, f"Duplicate lines in '{query}': {lines}"
        assert "Final CTA:" not in res.json()["reply"]
        for b in data["beats"]:
            start_s, end_s = [float(x.rstrip("s")) for x in b["time_window"].split("-")]
            assert end_s > start_s, f"Zero-duration window in '{query}': {b['time_window']}"

    # 8s short script has no dangling 'like.' ending
    short_res = client.post("/chat", json={"messages": [{"role": "user", "content": "chai stall 8s"}]})
    assert short_res.status_code == 200
    for b in short_res.json()["script"]["beats"]:
        assert not b["spoken_line"].lower().endswith("like.")

    # 45s long script does not repeat the same padding sentence
    long_res = client.post("/chat", json={"messages": [{"role": "user", "content": "monsoon pothole BMC 45s"}]})
    assert long_res.status_code == 200
    assert long_res.json()["reply"].count("Nobody blinks while the warning light pulses.") <= 1

    # Multi-turn follow-up: 'split in 3 parts' inherits previous topic & 18s duration
    t1 = client.post("/chat", json={"messages": [{"role": "user", "content": "zomato 1am delivery 18s"}]}).json()
    t2 = client.post(
        "/chat",
        json={
            "messages": [
                {"role": "user", "content": "zomato 1am delivery 18s"},
                {"role": "assistant", "content": t1["reply"]},
                {"role": "user", "content": "split in 3 parts"},
            ]
        },
    ).json()
    assert "zomato" in t2["keyword"].lower()
    assert t2["script"]["target_duration_seconds"] == 18
    assert len(t2["script"]["beats"]) == 3


def test_car_viral_ad_anime_cinematic_20s_2_parts(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "car_ad.db"))
    client = TestClient(app)

    q = "Create a script for a car viral add with anime plus realistic cinematic, viral, curious reel script from 20 sec. With 2 parts"
    res = client.post("/chat", json={"messages": [{"role": "user", "content": q}]})
    assert res.status_code == 200
    data = res.json()
    script = data["script"]
    assert script["target_duration_seconds"] == 20
    assert len(script["beats"]) == 2
    assert "from . With" not in data["keyword"]
    assert "algorithm" not in data["reply"].lower()
    assert "headlights" in data["reply"].lower() or "sedan" in data["reply"].lower() or "car" in data["reply"].lower()
    assert data["reply"].count("#### Part ") == 2
    assert "2D anime" in data["reply"]


def test_scrambled_prompt_orders_and_3turn_inheritance(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "scrambled.db"))
    client = TestClient(app)

    r_prefix = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "divide into 5 parts for 25 sec: indian dad wifi router"}]},
    ).json()
    assert r_prefix["keyword"] == "indian dad wifi router"
    assert r_prefix["script"]["target_duration_seconds"] == 25
    assert len(r_prefix["script"]["beats"]) == 5

    r_style = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "10s monsoon pothole BMC cinematic"}]},
    ).json()
    assert r_style["keyword"] == "monsoon pothole BMC"
    assert "cinematic" not in r_style["script"]["beats"][0]["spoken_line"].lower()

    t1 = client.post("/chat", json={"messages": [{"role": "user", "content": "gym trainer protein scam 15s"}]}).json()
    t2 = client.post(
        "/chat",
        json={
            "messages": [
                {"role": "user", "content": "gym trainer protein scam 15s"},
                {"role": "assistant", "content": t1["reply"]},
                {"role": "user", "content": "make it 30s split in 5 parts"},
            ]
        },
    ).json()
    assert t2["keyword"] == "gym trainer protein scam"
    assert t2["script"]["target_duration_seconds"] == 30
    assert len(t2["script"]["beats"]) == 5

    t3 = client.post(
        "/chat",
        json={
            "messages": [
                {"role": "user", "content": "gym trainer protein scam 15s"},
                {"role": "assistant", "content": t1["reply"]},
                {"role": "user", "content": "make it 30s split in 5 parts"},
                {"role": "assistant", "content": t2["reply"]},
                {"role": "user", "content": "make it Hinglish"},
            ]
        },
    ).json()
    assert t3["keyword"] == "gym trainer protein scam"
    assert t3["script"]["target_duration_seconds"] == 30
    assert len(t3["script"]["beats"]) == 5
    assert re.search(r"\b(bhai|hai|gaya|chup|scene)\b", t3["reply"], re.I)


def test_goa_job_fair_20s_two_parts_anime_real_world(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "goa_job_fair.db"))
    client = TestClient(app)

    q = "Give me a prompt of 20 seconds divided in two parts. There is a job fair in Goa, so we want to make a marketing app to promote it. I want a viral script under 20 seconds with mix of anime and real world."
    res = client.post("/chat", json={"messages": [{"role": "user", "content": q}]})
    assert res.status_code == 200
    data = res.json()
    reply = data["reply"]
    assert data["script"]["target_duration_seconds"] == 20
    assert len(data["script"]["beats"]) == 2
    assert reply.count("#### Part ") == 2
    assert data["keyword"] == "job fair in Goa"
    assert "algorithm" not in reply.lower()
    for filler in ("torn sticky note", "warning light pulses", "room goes completely silent", "zero backup plan"):
        assert filler not in reply.lower()

    yaml_blocks = re.findall(r"```yaml\s*\n([\s\S]*?)```", reply)
    assert len(yaml_blocks) == 2
    for block in yaml_blocks:
        parsed = yaml.safe_load(block)
        assert "duration" not in parsed
        assert "time" not in parsed
        assert parsed["aspect_ratio"] == "9:16"
        assert "anime" in parsed["style"].lower()
        assert "real" in parsed["style"].lower()
        assert parsed["pov_overlay"]
        assert parsed["characters"]["character_a"]
        assert parsed["characters"]["character_b"]
        assert parsed["action"]
        assert parsed["camera"]
        assert parsed["transition"]
        assert parsed["spoken"]
        assert parsed["sfx"]


def test_12_random_prompts_clean_keywords_domains_and_pacing(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "rand12.db"))
    client = TestClient(app)

    r_coffee = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "Create a 30s ad for a cold brew coffee brand divided into 3 parts, anime + real world"}]},
    ).json()
    assert len(r_coffee["script"]["beats"]) == 3
    assert "create a" not in r_coffee["keyword"].lower()
    assert "algorithm" not in r_coffee["reply"].lower()

    r_maggi = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "Write a 20s 2-part horror comedy script about 3am hostel maggi"}]},
    ).json()
    assert len(r_maggi["script"]["beats"]) == 2
    assert "write a" not in r_maggi["keyword"].lower()

    r_dog = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "Give me a 15 sec script for a street dog adopting an IT engineer in Bangalore"}]},
    ).json()
    assert "give me a script" not in r_dog["keyword"].lower()

    r_dj = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "wedding DJ playing sad songs at 1am 18s"}]},
    ).json()
    assert "hunger won" not in r_dj["reply"].lower()
    assert "baraat" in r_dj["reply"].lower() or "bhangra" in r_dj["reply"].lower()

    r_fest = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "college fest promo in Pune 24s divided in three parts with anime style"}]},
    ).json()
    assert len(r_fest["script"]["beats"]) == 3
    assert "with style" not in r_fest["keyword"].lower()
    assert r_fest["script"]["estimated_duration_seconds"] >= 20.0


def test_chat_suggest_endpoint_returns_structured_suggestions(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "suggest.db"))
    client = TestClient(app)

    res = client.get("/chat/suggest", params={"q": "budget"})
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data["suggestions"], list)
    assert len(data["suggestions"]) >= 1
    assert "insertText" in data["suggestions"][0]


def test_relatable_unique_titles_and_i_need_script_prefix(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "titles.db"))
    client = TestClient(app)

    r_car = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "I need script for car ad  of 10 sec 2 parts"}]},
    ).json()
    assert r_car["keyword"] == "car ad"
    assert r_car["script"]["target_duration_seconds"] == 10
    assert len(r_car["script"]["beats"]) == 2
    yb = yaml.safe_load(re.findall(r"```yaml\s*\n([\s\S]*?)```", r_car["reply"])[0])
    assert yb["title"]
    assert yb["title"].lower() != "car ad"
    assert "i car ad" not in r_car["reply"].lower()


def test_cinematic_bike_ad_10s_no_sedan_or_anime_leak(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "bike10.db"))
    client = TestClient(app)

    res = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "Need script for cinematic viral bike ads , of 10 sec"}]},
    )
    assert res.status_code == 200
    data = res.json()
    reply = data["reply"]
    assert data["script"]["target_duration_seconds"] == 10
    assert "sedan" not in reply.lower()
    assert "2d anime" not in reply.lower()
    assert "Wait Meanwhile" not in reply
    assert not any(b["spoken_line"].lower().endswith("before.") for b in data["script"]["beats"])


def test_chat_feedback_records_votes(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "feedback.db"))
    client = TestClient(app)

    up = client.post("/chat/feedback", json={"message_id": "m1", "vote": "up", "content": "great script"})
    assert up.status_code == 200
    assert up.json() == {"logged": True, "vote": "up"}

    down = client.post("/chat/feedback", json={"message_id": "m2", "vote": "down", "content": "weak hook"})
    assert down.status_code == 200
    assert down.json() == {"logged": True, "vote": "down"}

    bad = client.post("/chat/feedback", json={"message_id": "m3", "vote": "meh", "content": "invalid"})
    assert bad.status_code == 422
    root = Path(__file__).resolve().parents[1] / "logs"
    assert (root / "chat" / "feedback.jsonl").exists()
    assert (root / "errors" / "error_findings.jsonl").exists()


def test_random_business_marketing_anime_real_prompt(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "biz.db"))
    client = TestClient(app)

    prompt = "I NEED A RANDOM BUSINESS WHY FAIL IN MARKETING PROBLEMS RANDOM , 10 SEC SCRIPT , ANIME+REAL ANIMATION"
    res = client.post("/chat", json={"messages": [{"role": "user", "content": prompt}]})
    assert res.status_code == 200
    data = res.json()
    reply = data["reply"]
    lower = reply.lower()

    assert data["script"]["target_duration_seconds"] == 10
    assert "need a random" not in lower
    assert "real animation" not in lower
    assert "ps1" not in lower
    assert "n64" not in lower
    assert "draw-distance fog" not in lower
    assert "2d anime" in lower
    assert "real-world" in lower


def test_relatable_human_pov_comedy_anime_real(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "human.db"))
    client = TestClient(app)

    prompt = "anime+real, what makes us human, funny, relatable,  POV comedy 10 sec"
    res = client.post("/chat", json={"messages": [{"role": "user", "content": prompt}]})
    assert res.status_code == 200
    data = res.json()
    lower = data["reply"].lower()

    assert data["script"]["target_duration_seconds"] == 10
    assert "abrupt scale glitch" not in lower
    assert "ad invoices" not in lower
    assert "shop owner" not in lower
    assert "would be quick" not in lower
    assert "2d anime" in lower or "2d cel-shaded anime" in lower
    assert "real-world" in lower











