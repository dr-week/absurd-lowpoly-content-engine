from __future__ import annotations

import re
from pathlib import Path

import yaml
from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def _client(tmp_path: Path) -> TestClient:
    return TestClient(create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "laws.db")))


def _yaml_blocks(reply: str) -> list[dict]:
    return [yaml.safe_load(b) for b in re.findall(r"```yaml\s*\n([\s\S]*?)```", reply)]


def _bare(value: str) -> str:
    return re.sub(r"^[\[{(]|[\]})]$", "", value).strip()


def test_chat_reply_has_named_cast_speaker_and_addressee(tmp_path: Path) -> None:
    client = _client(tmp_path)
    res = client.post("/chat", json={"messages": [{"role": "user", "content": "wedding DJ power cut 15s"}]})
    assert res.status_code == 200
    reply = res.json()["reply"]
    parsed = _yaml_blocks(reply)[0]

    names = [c["name"] for c in parsed["cast"]]
    assert len(names) == 2
    assert all(n.startswith("{") and n.endswith("}") for n in names)
    bare_names = {_bare(n) for n in names}
    for scene in parsed["scenes"]:
        assert _bare(scene["speaker"]) in bare_names
        assert _bare(scene["to"]) in bare_names
        assert scene["speaker"] != scene["to"]
        assert scene["location"].startswith("[")
        assert scene["spoken"].startswith("(") and scene["spoken"].endswith(")")
        assert "]" not in scene["spoken"] and "}" not in scene["spoken"]


def test_scenes_use_distinct_corners_of_one_venue(tmp_path: Path) -> None:
    client = _client(tmp_path)
    parsed = _yaml_blocks(client.post("/chat", json={"messages": [{"role": "user", "content": "wedding DJ power cut 15s"}]}).json()["reply"])[0]
    corners = [s["location"] for s in parsed["scenes"]]
    assert len(set(corners)) == len(corners)
    assert all(re.search(r"wedding|DJ|dining|parking|kitchen", c) for c in corners)


def test_style_rotates_and_never_defaults_to_low_poly(tmp_path: Path) -> None:
    client = _client(tmp_path)
    styles = set()
    for topic in ("wedding DJ power cut", "bank cashier 2000 coins", "gym trainer protein scam"):
        parsed = _yaml_blocks(client.post("/chat", json={"messages": [{"role": "user", "content": f"{topic} 12s"}]}).json()["reply"])[0]
        assert "low-poly" not in parsed["style"].lower()
        assert "ps1" not in parsed["style"].lower()
        styles.add(parsed["style"])
    assert len(styles) > 1


def test_split_parts_each_get_speaker_and_addressee(tmp_path: Path) -> None:
    client = _client(tmp_path)
    reply = client.post(
        "/chat",
        json={"messages": [{"role": "user", "content": "zomato 1am delivery 18s split in 3 parts"}]},
    ).json()["reply"]
    blocks = _yaml_blocks(reply)
    assert len(blocks) == 3
    names = {_bare(c["name"]) for c in blocks[0]["cast"]}
    for block in blocks:
        assert _bare(block["speaker"]) in names
        assert _bare(block["to"]) in names
        assert block["location"]
