from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings

LEAK_MARKERS = [
    "viral_score:",
    "surprise_score:",
    "curiosity_score:",
    "research_grounding:",
    "logical_angle:",
    "hook_strategy:",
    "negative_constraints:",
    "frame_isolation:",
    "surreal_mechanic:",
    "97%",
    "96%",
    "98%",
    "cubic-bezier",
    "1080x1920",
    "Y: 420-1450px",
]

AUDIT_LOG_PATH = Path(__file__).resolve().parents[1] / "logs" / "audit" / "leak_test_report.jsonl"


def _find_leaks(text: str) -> list[str]:
    lowered = text.lower()
    return [marker for marker in LEAK_MARKERS if marker.lower() in lowered]


def _append_audit_entry(entry: dict[str, object]) -> None:
    AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with AUDIT_LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def test_prompts_do_not_leak_internal_eval_or_css_metrics(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "leak_test.db"))
    client = TestClient(app)

    cases: list[tuple[str, str, dict[str, object] | None, list[str]]] = [
        ("keyword_single", "/scripts/from-keyword", {"query": "chai stall 10s"}, ["full_script"]),
        ("keyword_split", "/scripts/from-keyword", {"query": "gym trainer 16s split in 4 parts"}, ["full_script"]),
        ("event_reel", "/event-reels/generate", {"brief": "Goa Job Drive at Sanquelim", "office_only": True, "no_map": True}, ["yaml_prompt"]),
        ("retention_script", "/retention-scripts/generate", {"topic": "Why people self-sabotage", "format": "60-second YouTube Short"}, ["curiosity_hook_line", "rehook_twist_line", "comment_trigger_ending"]),
        ("episode_generate", "/episodes/generate", {"topic": "auto rickshaw in outer space"}, ["full_script"]),
    ]

    for name, endpoint, payload, fields in cases:
        res = client.post(endpoint, json=payload)
        assert res.status_code == 200, f"{name} failed with {res.status_code}: {res.text}"
        data = res.json()
        combined = "\n".join(str(data.get(f, "")) for f in fields)
        leaks = _find_leaks(combined)
        _append_audit_entry(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "case": name,
                "endpoint": endpoint,
                "leaks": leaks,
                "passed": len(leaks) == 0,
            }
        )
        assert leaks == [], f"{name} leaked internal markers: {leaks}"
        if name == "keyword_single":
            assert "aspect_ratio:" in combined
            assert "scenes:" in combined
        if name.startswith("keyword_"):
            assert not combined.rstrip().endswith("Nobody.")


def test_anime_reels_random_has_no_leaks_or_duplicate_titles(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "anime_leak_test.db"))
    client = TestClient(app)

    seen_topics: list[str] = []
    for idx in range(5):
        res = client.post("/anime-reels/random")
        assert res.status_code == 200, f"anime-reels/random run {idx} failed: {res.text}"
        data = res.json()
        topic = str(data.get("topic", ""))
        seen_topics.append(topic)
        prompt_text = str(data.get("yaml_prompt", "") or data.get("full_prompt", "") or json.dumps(data))
        leaks = _find_leaks(prompt_text)
        _append_audit_entry(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "case": f"anime_reel_run_{idx + 1}",
                "endpoint": "/anime-reels/random",
                "topic": topic,
                "leaks": leaks,
                "passed": len(leaks) == 0,
            }
        )
        assert leaks == [], f"anime_reel_run_{idx + 1} leaked internal markers: {leaks}"

    assert len(set(seen_topics)) == len(seen_topics), f"Duplicate anime reel topics found: {seen_topics}"
