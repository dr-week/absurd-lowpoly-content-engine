"""Adversarial chaos & fuzz tests trying to break Chat, Hybrid, Public v1, and Dictionary APIs."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_adversarial_chaos_inputs_never_500_or_leak(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "chaos.db"))
    client = TestClient(app)

    evil_prompts = [
        " ",
        "!!!???...",
        "🔥🔥🔥😭😭😭",
        "<script>alert(1)</script> 10s",
        '"; DROP TABLE meme_dialogs; -- 15s',
        ("A" * 1500) + " 10s",
        "split in 99 parts car ad 10s",
        "split in 0 parts bike ad 10s",
        "0s coffee ad",
        "999s coffee ad",
    ]

    for prompt in evil_prompts:
        for ep, body in (
            ("/chat", {"messages": [{"role": "user", "content": prompt}]}),
            ("/v1/scripts/generate", {"prompt": prompt}),
            ("/v1/scripts/hybrid", {"prompt": prompt}),
        ):
            res = client.post(ep, json=body)
            assert res.status_code in (200, 422), f"{ep} crashed with {res.status_code}"
            if res.status_code == 200:
                raw = str(res.json())
                assert "POV: POV:" not in raw

    for path in (
        "/v1/dictionary/%3Cscript%3E",
        "/v1/dictionary/nonexistent_term_xyz",
        "/v1/dictionary?q=%27%20OR%201=1",
    ):
        r = client.get(path)
        assert r.status_code in (200, 404)
