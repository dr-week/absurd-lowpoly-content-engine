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
            assert not any(spoken_lower.endswith(d) for d in _DANGLING_ENDINGS), (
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
