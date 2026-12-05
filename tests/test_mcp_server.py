import json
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
        env={"ABSURD_LLM_PROVIDER": "mock", "ABSURD_DB_PATH": str(tmp_path / "stdio.db"), "PATH": ""},
    )
    lines = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
    assert len(lines) == 4  # notification produces no response
    assert lines[0]["result"]["serverInfo"]["name"] == "absurd-studio-mcp"
    assert len(lines[1]["result"]["tools"]) >= 15
    kw_data = lines[2]["result"]["content"][0]["json"]
    assert kw_data["target_duration_seconds"] == 20
    assert len(kw_data["beats"]) == 4
