"""Automated Randomized Script Quality & Unified DB Regression Suite."""

from __future__ import annotations

from pathlib import Path

from absurd_engine.generators.topic_improver import suggest_clear_topics
from absurd_engine.hybrid.db_unified import UnifiedContentDB
from absurd_engine.hybrid.hybrid_assembler import generate_hybrid_script

_FORBIDDEN_ENDINGS = ("got.", "the.", "and.", "or.", "with.", "to.", "a.", "an.", "for.")
_FORBIDDEN_LEAKS = (
    "viral_score:",
    "cubic-bezier",
    "1080x1920",
    "thick grey draw-distance fog",
)


def test_automated_random_and_unseen_script_quality(tmp_path: Path) -> None:
    topics = suggest_clear_topics(count=10, seed=7) + [
        {"topic": "midnight maggi", "hook_type": "auto"},
        {"topic": "parents vs air fryer", "hook_type": "auto"},
        {"topic": "messy study table", "hook_type": "auto"},
        {"topic": "late night noodles", "hook_type": "auto"},
    ]
    db_file = tmp_path / "unified.db"

    for item in topics:
        res = generate_hybrid_script(
            prompt=item["topic"],
            duration_seconds=10,
            hook_type=item["hook_type"],
            db_path=db_file,
        )
        beats = res["beats"]
        assert len(beats) == 4
        assert beats[0]["beat_tag"].startswith("[ASK - ")
        assert beats[-1]["beat_tag"] == "[ANSWER]"
        assert res["summary"]["tldr"]
        assert "TL;DR:" in res["cowriter_note"]
        assert res["ending_check"]["has_clean_closure"] is True
        assert res["ending_check"]["has_premature_ending"] is False
        assert res["total_words"] <= 30

        yaml_text = res["yaml_script"]
        for leak in _FORBIDDEN_LEAKS:
            assert leak not in yaml_text

        first_line = beats[0]["spoken_line"].replace('"', "'")
        assert first_line in yaml_text
        for b in beats:
            low = b["spoken_line"].lower()
            assert not any(low.endswith(f" {bad}") for bad in _FORBIDDEN_ENDINGS), f"Incomplete line: {low}"
            assert "touches parents vs" not in low


def test_unified_content_db_search_and_script_memory(tmp_path: Path) -> None:
    db = UnifiedContentDB(tmp_path / "unified_test.db")
    db.save_script(
        script_id="scr_1",
        topic="Morning Coffee",
        hook_type="curiosity",
        tldr="Wait sixty minutes before coffee.",
        beats=["Coffee right after waking crashes your energy."],
        ig_score=95,
        yt_score=92,
        feedback_score=3,
    )
    res = db.unified_search("coffee", limit=2)
    assert len(res["saved_scripts"]) >= 1
    assert res["saved_scripts"][0]["topic"] == "Morning Coffee"
    kb_res = db.unified_search("hook", limit=2)
    assert len(kb_res["knowledge"]) >= 1


def test_online_research_automation_and_api(tmp_path: Path) -> None:
    from fastapi.testclient import TestClient

    from absurd_engine.api import create_app
    from absurd_engine.config import EngineSettings
    from absurd_engine.hybrid.online_research_auto import auto_research_topics

    auto_res = auto_research_topics(topics=["Morning Coffee", "Desk Clutter"], db_path=tmp_path / "auto.db", limit=2)
    assert auto_res["ok"] is True
    assert auto_res["researched_count"] == 2

    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "auto_api.db"))
    client = TestClient(app)
    resp = client.post("/v1/algo/research-auto", json={"topics": ["White Shirts"], "limit": 1})
    assert resp.status_code == 200
    assert resp.json()["researched_count"] == 1


def test_consecutive_random_topics_do_not_repeat() -> None:
    first = {t["subject"] for t in suggest_clear_topics(count=5)}
    second = {t["subject"] for t in suggest_clear_topics(count=5)}
    assert len(first) == 5
    assert len(second) == 5
    assert first.isdisjoint(second)


def test_duration_and_topic_categorization() -> None:
    res_10 = generate_hybrid_script("Morning Coffee", duration_seconds=10)
    assert res_10["duration_category"]["tier"] == "micro_punch"
    assert res_10["topic_category"] == "food_and_drink"

    res_20 = generate_hybrid_script("Morning Coffee", duration_seconds=20)
    assert res_20["duration_category"]["tier"] == "short_reel"

    res_45 = generate_hybrid_script("Morning Coffee", duration_seconds=45)
    assert res_45["duration_category"]["tier"] == "deep_story"



