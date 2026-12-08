"""Tests for 3-Step Open-Loop Retention Pacing, Hook Archetypes, and 6-Signal IG Optimizer."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings
from absurd_engine.generators.algorithm_signals import validate_algorithm_signals
from absurd_engine.generators.hook_archetypes import resolve_hook_type
from absurd_engine.generators.keyword_script_builder import generate_keyword_script
from absurd_engine.generators.retention_script_builder import generate_retention_script
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.schemas import KeywordScriptRequest, RetentionScriptRequest


def test_hook_type_resolution_and_3step_tags() -> None:
    assert resolve_hook_type("rage_bait", "coffee") == "rage_bait"
    assert resolve_hook_type("curiosity", "rage bait coffee") == "curiosity"
    assert resolve_hook_type("auto", "unpopular marketing hot take") == "rage_bait"

    provider = MockLLMProvider()
    res = generate_keyword_script(
        provider,
        KeywordScriptRequest(query="cold brew coffee 15s", hook_type="rage_bait"),
    )
    assert res.hook_type == "rage_bait"
    assert res.beats[0].beat_tag == "[ASK - RAGE BAIT]"
    assert res.beats[1].beat_tag == "[STRENGTHEN]"
    assert res.beats[-1].beat_tag == "[ANSWER]"
    assert validate_algorithm_signals(res.algorithm_signals, [b.beat_tag for b in res.beats]) == []
    assert res.algorithm_signals is not None
    assert "ig_signals:" in res.full_script


def test_retention_script_and_chat_endpoint_hook_type(tmp_path: Path) -> None:
    spec = generate_retention_script(
        MockLLMProvider(),
        RetentionScriptRequest(topic="D2C ad hooks", hook_type="curiosity"),
    )
    assert spec.hook_type == "curiosity"
    assert spec.curiosity_hook_line.startswith("[ASK - CURIOSITY]")
    assert spec.climax_loop_closure.startswith("[ANSWER]")
    assert spec.algorithm_signals is not None

    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "rb.db"))
    client = TestClient(app)
    r = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "10s coffee ad"}], "hook_type": "rage_bait"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["script"]["hook_type"] == "rage_bait"
    assert data["script"]["beats"][0]["beat_tag"] == "[ASK - RAGE BAIT]"
