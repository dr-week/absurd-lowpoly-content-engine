import json
import os
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_mcp_full_app_control_tools(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "mcp.db"))
    client = TestClient(app)

    list_res = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert list_res.status_code == 200
    names = {t["name"] for t in list_res.json()["result"]["tools"]}
    expected = {
        "list_visual_engines",
        "search_comedy_knowledge",
        "generate_keyword_script",
        "generate_viral_episode",
        "generate_random_anime_reel",
        "run_ab_hook_arena",
        "generate_event_reel",
        "generate_retention_script",
        "list_anime_reels",
        "get_anime_reel_bundle",
        "record_reel_metrics",
        "list_winning_reels",
        "audit_prompt",
        "stealth_sales_reply",
        "evaluate_ad_buying",
    }
    assert expected <= names

    # 1. Keyword script via MCP
    kw_res = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "generate_keyword_script", "arguments": {"query": "chai stall 15s"}},
        },
    ).json()
    kw_data = kw_res["result"]["content"][0]["json"]
    assert kw_data["target_duration_seconds"] == 15
    assert len(kw_data["beats"]) == 4

    default_kw = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 22,
            "method": "tools/call",
            "params": {"name": "generate_keyword_script", "arguments": {"query": "Danger.Labs social media and website services"}},
        },
    ).json()["result"]["content"][0]["json"]
    assert default_kw["target_duration_seconds"] == 10
    assert default_kw["total_words"] <= 23

    # 2. Random anime reel + bundle + metrics + winners via MCP
    reel_res = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "generate_random_anime_reel", "arguments": {"save_to_db": True}},
        },
    ).json()
    reel = reel_res["result"]["content"][0]["json"]
    reel_id = reel["reel_id"]
    assert reel_id

    bundle_res = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "get_anime_reel_bundle", "arguments": {"reel_id": reel_id}},
        },
    ).json()
    assert "voiceover_srt" in bundle_res["result"]["content"][0]["json"]

    metrics_res = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "record_reel_metrics",
                "arguments": {"reel_id": reel_id, "views": 50000, "saves": 3200, "ctr": 4.2, "cpa": 12.0},
            },
        },
    ).json()
    assert metrics_res["result"]["content"][0]["json"]["views"] == 50000

    # 3. A/B Hook Arena via MCP
    ab_res = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 6,
            "method": "tools/call",
            "params": {"name": "run_ab_hook_arena", "arguments": {"topic": "freelancer invoice"}},
        },
    ).json()
    ab_data = ab_res["result"]["content"][0]["json"]
    assert len(ab_data["variants"]) == 3
    assert ab_data["winner_index"] in (0, 1, 2)

    # 4. Audit, stealth sales, ad buying via MCP
    audit_res = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 7,
            "method": "tools/call",
            "params": {"name": "audit_prompt", "arguments": {"prompt": "1998 PS1 low-poly chai stall"}},
        },
    ).json()
    assert "passed" in audit_res["result"]["content"][0]["json"]

    ad_res = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 8,
            "method": "tools/call",
            "params": {
                "name": "evaluate_ad_buying",
                "arguments": {"spend_today": 500, "ctr_percent": 2.5, "actual_cpa": 35, "target_cpa": 50, "roas": 3.5},
            },
        },
    ).json()
    assert "action" in ad_res["result"]["content"][0]["json"]


def test_mcp_stdio_transport_end_to_end(tmp_path: Path) -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "generate_keyword_script", "arguments": {"query": "metro rush 20s"}},
        },
        {"jsonrpc": "2.0", "id": 4, "method": "shutdown"},
    ]
    stdin_payload = "\n".join(json.dumps(r) for r in requests) + "\n"
    proc = subprocess.run(
        [sys.executable, "-m", "absurd_engine.mcp_server"],
        input=stdin_payload,
        capture_output=True,
        text=True,
        check=True,
        env={
            **os.environ,
            "ABSURD_LLM_PROVIDER": "mock",
            "ABSURD_DB_PATH": str(tmp_path / "stdio.db"),
            "PATH": "",
        },
        cwd=Path(__file__).resolve().parents[1],
    )
    lines = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
    assert len(lines) == 4  # notification produces no response
    assert lines[0]["result"]["serverInfo"]["name"] == "absurd-studio-mcp"
    assert len(lines[1]["result"]["tools"]) >= 15
    kw_data = lines[2]["result"]["content"][0]["json"]
    assert kw_data["target_duration_seconds"] == 20
    assert len(kw_data["beats"]) == 4


def test_mcp_ui_controller_every_button_and_random_chats(tmp_path: Path) -> None:
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "ui_mcp.db"))
    client = TestClient(app)

    def mcp_call(req_id: int, name: str, arguments: dict | None = None) -> dict:
        res = client.post(
            "/mcp",
            json={
                "jsonrpc": "2.0",
                "id": req_id,
                "method": "tools/call",
                "params": {"name": name, "arguments": arguments or {}},
            },
        ).json()
        assert "result" in res, f"{name} failed: {res}"
        return res["result"]["content"][0]["json"]

    # 1. Discover all controllable UI buttons
    controls = mcp_call(10, "ui_list_controls")
    control_ids = {c["id"] for c in controls}
    assert len(control_ids) >= 25

    # 2. Test very random chat prompts & timeframes via ui_send_chat
    random_chats = [
        ("auto rickshaw meter 9s", 9),
        ("HR says we are a family 15s", 15),
        ("2am maggi packet 18s", 18),
        ("wifi disconnects during interview 24s", 24),
        ("gym bro protein shaker 30s", 30),
        ("landlord deposit deduction 42s", 42),
        ("freelancer invoice unpaid 55s", 55),
        ("mumbai local window seat", None),
        ("paneer vs chicken debate 12s", 12),
        ("startup pitch in lift 20s", 20),
    ]
    for i, (prompt, expected_sec) in enumerate(random_chats):
        out = mcp_call(20 + i, "ui_send_chat", {"message": prompt})
        script = out["script"]
        assert len(script["beats"]) == 4
        if expected_sec is not None:
            assert script["target_duration_seconds"] == expected_sec
        for part_idx in range(1, 5):
            assert f"Part {part_idx}" in script["full_script"]

    # 3. Click copy buttons for all 4 parts + Copy All + Open in Stage
    for p in range(1, 5):
        c_out = mcp_call(40 + p, "ui_click_button", {"button_id": f"btn-copy-part-{p}"})
        assert c_out["copied"]
    all_out = mcp_call(45, "ui_click_button", {"button_id": "btn-copy-all"})
    assert "Part 1" in all_out["copied"] and "Part 4" in all_out["copied"]
    stage_out = mcp_call(46, "ui_click_button", {"button_id": "btn-open-in-stage"})
    assert stage_out["state"]["active_view"] == "stage"

    # 4. Toggle theme, drawer, slash chips, Studio buttons, Stage play, Saved/Viral/Logs
    assert mcp_call(50, "ui_click_button", {"button_id": "btn-theme-toggle"})["state"]["theme"] == "noir"
    assert mcp_call(51, "ui_set_theme", {"theme": "studio"})["theme"] == "studio"
    assert mcp_call(52, "ui_click_button", {"button_id": "btn-settings-drawer"})["state"]["drawer_open"] is True
    assert mcp_call(53, "ui_click_button", {"button_id": "slash-3-hooks", "payload": {"topic": "chai stall"}})["script"]["beats"]
    assert mcp_call(54, "ui_click_button", {"button_id": "btn-random-anime"})["reel"]["reel_id"]
    assert mcp_call(55, "ui_click_button", {"button_id": "btn-ab-arena", "payload": {"topic": "metro rush"}})["winner_index"] in (0, 1, 2)
    assert mcp_call(56, "ui_click_button", {"button_id": "btn-stage-play"})["state"]["stage_playing"] is True
    assert mcp_call(57, "ui_click_button", {"button_id": "btn-stage-export-srt"})["copied"]
    assert mcp_call(58, "ui_click_button", {"button_id": "btn-refresh-saved"})["count"] >= 1
    assert mcp_call(59, "ui_click_button", {"button_id": "btn-refresh-viral"})["state"]["active_view"] == "viral"
    assert mcp_call(60, "ui_navigate", {"view": "logs"})["active_view"] == "logs"
    assert mcp_call(61, "ui_click_button", {"button_id": "btn-clear-logs"})["state"]["action_log"] == []


def test_mcp_batch_control_and_random_chat_stress(tmp_path: Path) -> None:
    import random

    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "batch_mcp.db"))
    client = TestClient(app)

    # 1. Single-call batch control: set theme -> send chat -> copy part 2 -> open stage -> play
    batch_res = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 100,
            "method": "tools/call",
            "params": {
                "name": "ui_batch_actions",
                "arguments": {
                    "actions": [
                        {"op": "set_theme", "theme": "noir"},
                        {"op": "send_chat", "message": "tiffin box heist 22s"},
                        {"op": "click_button", "button_id": "btn-copy-part-2"},
                        {"op": "click_button", "button_id": "btn-open-in-stage"},
                        {"op": "click_button", "button_id": "btn-stage-play"},
                    ]
                },
            },
        },
    ).json()["result"]["content"][0]["json"]
    assert batch_res["executed"] == 5
    assert batch_res["state"]["theme"] == "noir"
    assert batch_res["state"]["active_view"] == "stage"
    assert batch_res["state"]["stage_playing"] is True
    assert batch_res["state"]["clipboard_text"]

    # 2. Very random 25-prompt chat stress test across varied lengths & phrasing
    rng = random.Random(42)
    topics = [
        "chai tapri wifi", "wedding DJ battery", "landlord painting bill", "startup intern coffee",
        "train upper berth", "gym mirror selfie", "client says quick tweak", "zomato 1am craving",
        "parent WhatsApp forward", "passport photo booth", "haircut regret", "monsoon pothole",
        "office AC war", "credit card reward trap", "dentist small talk", "elevator awkward silence",
        "expired coupon drama", "zoom unmute fail", "hostel maggi tax", "parcel neighbor",
        "rickshaw no change", "meeting could be email", "phone 1% battery", "weekend laundry mountain",
        "free sample hustle",
    ]
    for idx, topic in enumerate(topics):
        sec = rng.choice([8, 12, 15, 20, 25, 30, 45, 60])
        res = client.post(
            "/mcp",
            json={
                "jsonrpc": "2.0",
                "id": 200 + idx,
                "method": "tools/call",
                "params": {"name": "ui_send_chat", "arguments": {"message": f"{topic} {sec}s"}},
            },
        ).json()["result"]["content"][0]["json"]
        script = res["script"]
        assert script["target_duration_seconds"] == sec
        assert len(script["beats"]) == 4
        assert abs(script["estimated_duration_seconds"] - sec) <= 2.0

    smoke = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 300,
            "method": "tools/call",
            "params": {"name": "mcp_fast_smoke_test", "arguments": {"query": "social media plan 10s"}},
        },
    ).json()["result"]["content"][0]["json"]
    assert smoke["passed"] is True
    assert smoke["total_ms"] < 1000
    assert smoke["single_has_scene_spec"] is True
    assert smoke["split_parts_count"] == 4

    ground_mcp = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 301,
            "method": "tools/call",
            "params": {"name": "research_topic_grounding", "arguments": {"topic": "social media plan"}},
        },
    ).json()["result"]["content"][0]["json"]
    assert ground_mcp["domain"] == "paid_social_marketing"
    assert ground_mcp["logical_angle"]
    assert ground_mcp["hook_strategy"]

    ground_rest = client.post("/research/ground", json={"topic": "chai stall"}).json()
    assert ground_rest["domain"] == "food_street_culture"

    idx_mcp = client.post(
        "/mcp",
        json={"jsonrpc": "2.0", "id": 302, "method": "tools/call", "params": {"name": "get_codebase_index"}},
    ).json()["result"]["content"][0]["json"]
    assert idx_mcp["counts"]["backend_modules"] >= 20
    assert idx_mcp["counts"]["frontend_modules"] >= 20
    assert client.get("/codebase/index").status_code == 200

    # Exact part-count control (2 parts, 3 parts) & automatic logs/chat/ creation
    res2 = client.post("/scripts/from-keyword", json={"query": "chai stall 12s split in 2 parts"}).json()
    assert res2["full_script"].count("#### Part ") == 2
    res3 = client.post("/scripts/from-keyword", json={"query": "gym trainer 18s divide into 3 parts"}).json()
    assert res3["full_script"].count("#### Part ") == 3

    logs_res = client.get("/chat/logs")
    assert logs_res.status_code == 200
    assert any(item["thread_id"] == "mcp_ui" and item["lines"] >= 1 for item in logs_res.json())

    # Meme / Instagram / TikTok short dialog DB
    dialogs = client.get("/meme-dialogs").json()
    assert len(dialogs) >= 25
    search_hits = client.get("/meme-dialogs/search", params={"q": "budget"}).json()
    assert len(search_hits) >= 1
    mcp_dialogs = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 303,
            "method": "tools/call",
            "params": {"name": "search_meme_dialogs", "arguments": {"query": "client", "limit": 3}},
        },
    ).json()["result"]["content"][0]["json"]
    assert len(mcp_dialogs) >= 1


