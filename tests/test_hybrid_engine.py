"""Tests for the Zero-LLM Hybrid System (TF-IDF + FTS5 Retrieval + Constraints)."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings
from absurd_engine.hybrid.hybrid_assembler import generate_hybrid_script
from absurd_engine.hybrid.intent_classifier import classify_intent
from absurd_engine.hybrid.retrieval_ranker import load_feedback_weights


def test_tfidf_intent_classifier_routes_accurately() -> None:
    intent_h, conf_h = classify_intent("what makes us human relatable waiter overthinking 10s")
    assert intent_h == "human_comedy"
    assert conf_h > 0.1

    intent_b, conf_b = classify_intent("random business marketing fail roas funnel 10s")
    assert intent_b == "business_marketing"
    assert conf_b > 0.1


def test_feedback_weights_and_hybrid_assembler(tmp_path: Path) -> None:
    fb = tmp_path / "feedback.jsonl"
    fb.write_text(
        json.dumps({"vote": "up", "content": "delulu confidence works"}) + "\n"
        + json.dumps({"vote": "down", "content": "boring slow intro"}) + "\n",
        encoding="utf-8",
    )
    weights = load_feedback_weights(fb)
    assert weights["delulu"] == 1
    assert weights["boring"] == -1

    res = generate_hybrid_script(
        "D2C skincare ad 10s",
        hook_type="rage_bait",
        db_path=tmp_path / "h.db",
    )
    assert res["ok"] is True
    assert res["engine"] == "hybrid_zero_llm"
    assert res["constraint_issues"] == []
    assert res["retrieved_slang_cues"]["hook"]
    assert res["retrieved_slang_cues"]["payoff"]


def test_public_v1_hybrid_endpoint(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "pub_h.db"))
    client = TestClient(app)
    r = client.post(
        "/v1/scripts/hybrid",
        json={"prompt": "anime+real what makes us human 10s", "hook_type": "curiosity"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["engine"] == "hybrid_zero_llm"
    assert body["intent"] == "human_comedy"
    assert body["constraint_issues"] == []


def test_hybrid_subject_grounded_logic(tmp_path: Path) -> None:
    pasta = generate_hybrid_script("This Viral Home Pasta Trend Is a Trap 10s", db_path=tmp_path / "p.db")
    pasta_text = " ".join(b["spoken_line"].lower() for b in pasta["beats"])
    assert "pasta" in pasta_text or "sauce" in pasta_text

    shirts = generate_hybrid_script("Stop Falling for This White Shirts Hack 10s", db_path=tmp_path / "s.db")
    shirts_text = " ".join(b["spoken_line"].lower() for b in shirts["beats"])
    assert "bleach" in shirts_text or "cotton" in shirts_text or "cold water" in shirts_text
    assert shirts["design_language"]["name"]
    assert f'design_language: "{shirts["design_language"]["name"]}"' in shirts["yaml_script"]
    assert shirts["pacing_metrics"]["target_seconds"] == 10
    assert shirts["retention_score"]["total_score"] >= 80


def test_match_math_and_calculate_endpoint(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "math.db"))
    client = TestClient(app)
    res = client.post(
        "/v1/math/calculate",
        json={
            "text": "Hot water locks shirt stains in forever. Bleach turns white cotton yellow fast.",
            "target": "white shirts laundry stain",
            "target_seconds": 10,
            "beat_count": 4,
            "beat_tags": ["[ASK - RAGE BAIT]", "[STRENGTHEN]", "[STRENGTHEN]", "[ANSWER]"],
            "signals_present": 6,
            "views_a": 1000,
            "engagements_a": 120,
            "views_b": 1000,
            "engagements_b": 55,
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["match_score"] > 0.35
    assert data["pacing"]["pacing_gaussian"] > 0.0
    assert data["retention"]["total_score"] >= 70
    assert data["retention"]["engagement_velocity_index"] == 1.0
    assert data["ab_comparison"]["winner"] == "A"


def test_platform_algo_insights_and_scoring(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "algo.db"))
    client = TestClient(app)

    ins = client.get("/v1/algo/insights?platform=all")
    assert ins.status_code == 200
    assert "instagram" in ins.json()["insights"]
    assert "youtube" in ins.json()["insights"]

    sc = client.post(
        "/v1/algo/score",
        json={
            "beats": [
                "Hot water locks shirt stains in forever.",
                "Bleach actually turns white cotton yellow fast.",
                "Most people scrub hard and ruin fabric.",
                "Send this to a friend—wash cold.",
            ],
            "beat_tags": ["[ASK - RAGE BAIT]", "[STRENGTHEN]", "[STRENGTHEN]", "[ANSWER]"],
            "pacing_ratio": 1.0,
            "hook_type": "rage_bait",
        },
    )
    assert sc.status_code == 200
    body = sc.json()
    assert body["instagram_reels"]["score"] >= 85
    assert body["youtube_shorts"]["score"] >= 85


def test_sentence_polisher_flow() -> None:
    from absurd_engine.generators.sentence_polisher import polish_beat_sequence, polish_sentence

    cleaned = polish_sentence("  it is true that you are doing this in order to save time.. ")
    assert cleaned == "It's true that you're doing this to save time."

    seq = polish_beat_sequence([
        "Everyone thinks this is fine.",
        "Everyone forgets the second step.",
    ])
    assert not seq[1].startswith("Everyone ")
    assert seq[1].startswith(("Meanwhile, ", "Plus, ", "Still, "))


def test_summarizer_and_api(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "sum.db"))
    client = TestClient(app)

    res = client.post(
        "/v1/summarize",
        json={
            "title": "Morning Coffee Timing",
            "beats": [
                "Coffee right after waking crashes your energy.",
                "Morning cortisol already peaks in hour one.",
                "Wait sixty minutes—your focus lasts twice longer.",
            ],
            "hook_type": "curiosity",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert "Morning Coffee Timing" in body["tldr"]
    assert "TL;DR:" in body["cowriter_note"]
    assert body["word_count"] > 10


def test_no_incomplete_sentences_and_synced_yaml_signals() -> None:
    from absurd_engine.hybrid.hybrid_assembler import generate_hybrid_script

    rent = generate_hybrid_script("Rent Deposits", duration_seconds=10, hook_type="curiosity")
    spoken_lines = [b["spoken_line"] for b in rent["beats"]]
    assert all(not line.endswith("got.") for line in spoken_lines)
    assert any("deposit" in line.lower() for line in spoken_lines)

    shirts = generate_hybrid_script("White Shirts", duration_seconds=10, hook_type="curiosity")
    yaml_text = shirts["yaml_script"]
    assert "Hot water locks shirt stains in forever." in yaml_text
    assert 'views_hook: "0-2s scroll-stopper: \'Hot water locks shirt stains in forever.\'"' in yaml_text
    assert "thick grey draw-distance fog" not in yaml_text



