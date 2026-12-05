"""Full JSON-RPC 2.0 Model Context Protocol (MCP) server for Absurd Low-Poly Content Engine.

Supports BOTH:
1. Stdio transport (`absurd-mcp` or `python -m absurd_engine.mcp_server`) for Claude Desktop,
   Cursor, Antigravity, and CLI agents — no visual browser bot required.
2. HTTP JSON-RPC (`POST /mcp`) via `handle_mcp_request`.
"""

from __future__ import annotations

import asyncio
import json
import sys
from typing import Any

from absurd_engine.ad_buying import AdCampaignMetrics, evaluate_ad_campaign
from absurd_engine.config import EngineSettings
from absurd_engine.generators import (
    generate_anime_reel,
    generate_episode,
    generate_event_reel,
    generate_keyword_script,
    generate_retention_script,
)
from absurd_engine.knowledge_db import KnowledgeBaseDB
from absurd_engine.llm.factory import create_provider
from absurd_engine.playbook import VISUAL_STYLE_PROFILES
from absurd_engine.prompt_auditor import audit_prompt_text
from absurd_engine.schemas import (
    KeywordScriptRequest,
    ReelMetricsRequest,
    RetentionScriptRequest,
)
from absurd_engine.stealth_sales import StealthReplyRequest, build_stealth_reply
from absurd_engine.storage import EpisodeStore
from absurd_engine.ui_controller import UIController
from absurd_engine.viral_bank import pick_random_viral_topic

_UI_CONTROLLERS: dict[str, UIController] = {}


def _get_ui_controller(settings: EngineSettings) -> UIController:
    key = str(settings.db_path)
    if key not in _UI_CONTROLLERS:
        _UI_CONTROLLERS[key] = UIController(settings)
    return _UI_CONTROLLERS[key]

MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "list_visual_engines",
        "description": "List all 16 randomized visual engines (PS1, Gouache Concept Art, 2D Anime, Mixed-Media, etc.).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_comedy_knowledge",
        "description": "Search the SQLite FTS5 comedy, film-editing, and viral marketing knowledge base.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query (e.g. 'Hook Point', 'status reversal')"},
                "limit": {"type": "integer", "default": 5},
            },
            "required": ["query"],
        },
    },
    {
        "name": "generate_keyword_script",
        "description": "Generate a 4-part copyable script (Part 1-4) from any keyword and optional duration in seconds (e.g. 'chai stall 15s' or query='freelancer invoice', duration_seconds=45).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Keyword or phrase, optionally including duration like 'chai stall 15s'"},
                "duration_seconds": {"type": "integer", "description": "Optional explicit target duration in seconds (5-180)"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "generate_viral_episode",
        "description": "Generate a copyright-safe, no-religion, linted 6-frame storyboard + video script episode.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "seed_topic": {"type": "string", "description": "Optional 1-line comedy premise"},
                "visual_style": {"type": "string", "default": "ps1-1998"},
            },
        },
    },
    {
        "name": "generate_random_anime_reel",
        "description": "Generate a randomized 9:16 anime comedy reel with character variations, viral %, surprise %, curiosity %, 4-part script & visual prompts, and save to SQLite.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "description": "Optional viral bank category filter"},
                "save_to_db": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "run_ab_hook_arena",
        "description": "Generate 3 hook variants for one topic side-by-side and return viral %, surprise %, and winner_index.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string", "description": "Topic or premise to test 3 hook variants on"},
                "pov_line": {"type": "string", "description": "Optional POV overlay text"},
            },
            "required": ["topic"],
        },
    },
    {
        "name": "generate_event_reel",
        "description": "Generate an event/trendjack reel for a brief.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brief": {"type": "string", "description": "Event or trend brief"},
                "palette": {"type": "string", "default": "pastel-editorial"},
                "office_only": {"type": "boolean", "default": False},
                "no_map": {"type": "boolean", "default": False},
            },
            "required": ["brief"],
        },
    },
    {
        "name": "generate_retention_script",
        "description": "Generate a retention-engineered script with open loops and payoff beats.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string", "description": "Video topic"},
                "target_seconds": {"type": "integer", "default": 45},
                "audience": {"type": "string", "default": "Indian Gen-Z creators"},
            },
            "required": ["topic"],
        },
    },
    {
        "name": "list_anime_reels",
        "description": "List saved anime reels from the local SQLite EpisodeStore.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "default": 20},
            },
        },
    },
    {
        "name": "get_anime_reel_bundle",
        "description": "Get the full production bundle (YAML prompt, ElevenLabs voiceover SRT, character lock, SFX checklist) for a saved reel_id.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "reel_id": {"type": "string"},
            },
            "required": ["reel_id"],
        },
    },
    {
        "name": "record_reel_metrics",
        "description": "Record real-world performance metrics (views, saves, ctr, cpa) for a saved reel_id in Winners Memory.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "reel_id": {"type": "string"},
                "views": {"type": "integer", "default": 0},
                "saves": {"type": "integer", "default": 0},
                "ctr": {"type": "number", "default": 0.0},
                "cpa": {"type": "number", "default": 0.0},
            },
            "required": ["reel_id"],
        },
    },
    {
        "name": "list_winning_reels",
        "description": "List top-performing winning reels from Winners Memory.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "default": 10},
            },
        },
    },
    {
        "name": "audit_prompt",
        "description": "Audit a prompt string for viral potential, platform rules, and safety guardrails.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "platform": {"type": "string", "default": "reels"},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "stealth_sales_reply",
        "description": "Generate a non-salesy stealth sales reply for a comment or DM.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "comment": {"type": "string"},
                "product_name": {"type": "string", "default": "Absurd Studio"},
                "channel": {"type": "string", "default": "instagram"},
            },
            "required": ["comment"],
        },
    },
    {
        "name": "evaluate_ad_buying",
        "description": "Evaluate ad campaign metrics (ctr_percent, actual_cpa, target_cpa, roas, spend_today) and recommend scale/hold/pause.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "campaign_id": {"type": "string", "default": "camp-1"},
                "channel": {"type": "string", "enum": ["meta", "google", "tiktok", "linkedin"], "default": "meta"},
                "daily_budget": {"type": "number", "default": 1000.0},
                "spend_today": {"type": "number"},
                "target_cpa": {"type": "number", "default": 50.0},
                "actual_cpa": {"type": "number"},
                "roas": {"type": "number", "default": 1.0},
                "ctr_percent": {"type": "number"},
                "frequency": {"type": "number", "default": 1.0},
                "hard_spend_cap": {"type": "number", "default": 2000.0},
            },
            "required": ["spend_today", "ctr_percent", "actual_cpa"],
        },
    },
    {
        "name": "ui_list_controls",
        "description": "List every controllable UI view, navigation tab, slash chip, and button ID so any AI agent can control the full UI/UX.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "ui_get_state",
        "description": "Get the current UI/UX state (active_view, theme, drawer_open, clipboard_text, chat_messages, action_log).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "ui_navigate",
        "description": "Navigate the UI to a specific view tab: chat, studio, stage, saved, viral, or logs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "view": {"type": "string", "enum": ["chat", "studio", "stage", "saved", "viral", "logs"]},
            },
            "required": ["view"],
        },
    },
    {
        "name": "ui_set_theme",
        "description": "Set the UI theme to 'studio' (light) or 'noir' (dark).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "theme": {"type": "string", "enum": ["studio", "noir"]},
            },
            "required": ["theme"],
        },
    },
    {
        "name": "ui_click_button",
        "description": "Click any UI button by button_id (e.g. btn-copy-part-1, btn-random-anime, btn-ab-arena, btn-stage-play, slash-3-hooks, btn-theme-toggle).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "button_id": {"type": "string", "description": "Button ID from ui_list_controls"},
                "payload": {"type": "object", "description": "Optional arguments for the button action"},
            },
            "required": ["button_id"],
        },
    },
    {
        "name": "ui_send_chat",
        "description": "Type and submit any keyword or prompt into the Chat UI and get the 4-part copyable script + updated UI state.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "Keyword or prompt (e.g. 'chai stall 15s')"},
                "duration_seconds": {"type": "integer", "description": "Optional explicit target duration in seconds"},
            },
            "required": ["message"],
        },
    },
    {
        "name": "ui_batch_actions",
        "description": "Execute multiple UI actions (navigate, set_theme, send_chat, click_button) in a single fast MCP call.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "actions": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "op": {"type": "string", "enum": ["navigate", "set_theme", "send_chat", "click_button"]},
                            "view": {"type": "string"},
                            "theme": {"type": "string"},
                            "message": {"type": "string"},
                            "duration_seconds": {"type": "integer"},
                            "button_id": {"type": "string"},
                            "payload": {"type": "object"},
                        },
                        "required": ["op"],
                    },
                },
            },
            "required": ["actions"],
        },
    },
    {
        "name": "mcp_fast_smoke_test",
        "description": "Run a sub-50ms end-to-end smoke test of keyword scripts, split mode, random anime reel, UI batch control, and prompt audit.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "default": "chai stall 10s"},
            },
        },
    },
    {
        "name": "research_topic_grounding",
        "description": "Synthesize a ResearchBrief combining SQLite FTS5 KnowledgeBase, Winners Memory, and free Google News RSS for logical script decisions.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
            },
            "required": ["topic"],
        },
    },
    {
        "name": "get_codebase_index",
        "description": "Automatically scan and return the live modular codebase index (backend Python, frontend TypeScript, SCSS).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_meme_dialogs",
        "description": "Search the SQLite FTS5 database of famous short viral meme, Instagram Reels, and TikTok dialogs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query or topic (e.g. 'budget', 'client', 'hook')"},
                "limit": {"type": "integer", "default": 5},
            },
            "required": ["query"],
        },
    },
]


def _tool_result(data: Any) -> dict[str, Any]:
    """Return both structured json (for internal/HTTP callers) and standard MCP text."""
    return {
        "content": [
            {"type": "json", "json": data},
            {"type": "text", "text": json.dumps(data, indent=2, ensure_ascii=False)},
        ]
    }


async def handle_mcp_request(payload: dict[str, Any], settings: EngineSettings) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 MCP request (`initialize`, `tools/list`, `tools/call`, etc.)."""
    req_id = payload.get("id")
    method = payload.get("method", "")
    params = payload.get("params") or {}

    if method == "notifications/initialized" or (method.startswith("notifications/") and req_id is None):
        return None

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "shutdown":
        return {"jsonrpc": "2.0", "id": req_id, "result": None}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "absurd-studio-mcp", "version": "4.1.0"},
                "capabilities": {"tools": {}},
            },
        }

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": MCP_TOOLS}}

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}

        try:
            if name == "list_visual_engines":
                data = [{"key": p.key, "label": p.label} for p in VISUAL_STYLE_PROFILES.values()]
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(data)}

            if name == "search_comedy_knowledge":
                db = KnowledgeBaseDB(settings.db_path)
                hits = db.search(str(args.get("query", "")), limit=int(args.get("limit", 5)))
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(hits)}

            if name == "generate_keyword_script":
                llm = create_provider(settings)
                req = KeywordScriptRequest(
                    query=str(args["query"]),
                    duration_seconds=args.get("duration_seconds"),
                )
                res = generate_keyword_script(llm, req)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(res.model_dump(mode="json"))}

            if name == "generate_viral_episode":
                llm = create_provider(settings)
                style = str(args.get("visual_style", "ps1-1998"))
                ep = await generate_episode(
                    llm,
                    seed_topic=args.get("seed_topic"),
                    visual_style=style if style in VISUAL_STYLE_PROFILES else "ps1-1998",  # type: ignore[arg-type]
                    mode="fused",
                )
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(ep.model_dump(mode="json"))}

            if name == "generate_random_anime_reel":
                llm = create_provider(settings)
                store = EpisodeStore(settings.db_path)
                ctx = store.recent_anime_reel_context(limit=15)
                seed = pick_random_viral_topic(
                    category=args.get("category"),
                    avoid_topics=ctx["avoid_topics"],
                )
                res = generate_anime_reel(
                    llm,
                    seed.topic,
                    pov_line=seed.pov_line,
                    avoid_characters=ctx["avoid_characters"],
                    avoid_story_logic=ctx["avoid_story_logic"],
                    avoid_topics=ctx["avoid_topics"],
                )
                if args.get("save_to_db", True):
                    res = store.save_anime_reel(res)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(res.model_dump(mode="json"))}

            if name == "run_ab_hook_arena":
                llm = create_provider(settings)
                store = EpisodeStore(settings.db_path)
                ctx = store.recent_anime_reel_context(limit=10)
                avoid_chars = list(ctx["avoid_characters"])
                avoid_topics = list(ctx["avoid_topics"])
                topic = str(args["topic"])
                pov_line = args.get("pov_line")
                variants = list(
                    await asyncio.gather(
                        *(
                            asyncio.to_thread(
                                generate_anime_reel,
                                llm,
                                topic,
                                pov_line=pov_line,
                                avoid_characters=avoid_chars,
                                avoid_story_logic=ctx["avoid_story_logic"],
                                avoid_topics=avoid_topics + [f"ab-{idx}"],
                            )
                            for idx in range(3)
                        )
                    )
                )
                winner_idx = max(range(3), key=lambda i: (variants[i].viral_score, variants[i].surprise_factor))
                data = {
                    "topic": topic,
                    "winner_index": winner_idx,
                    "variants": [v.model_dump(mode="json") for v in variants],
                }
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(data)}

            if name == "generate_event_reel":
                llm = create_provider(settings)
                res = generate_event_reel(
                    llm,
                    str(args["brief"]),
                    palette=str(args.get("palette", "pastel-editorial")),
                    office_only=bool(args.get("office_only", False)),
                    no_map=bool(args.get("no_map", False)),
                )
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(res.model_dump(mode="json"))}

            if name == "generate_retention_script":
                llm = create_provider(settings)
                req = RetentionScriptRequest(
                    topic=str(args["topic"]),
                    target_seconds=int(args.get("target_seconds", 45)),
                    audience=str(args.get("audience", "Indian Gen-Z creators")),
                )
                res = generate_retention_script(llm, req)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(res.model_dump(mode="json"))}

            if name == "list_anime_reels":
                store = EpisodeStore(settings.db_path)
                items = store.list_anime_reels(limit=int(args.get("limit", 20)))
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result([i.model_dump(mode="json") for i in items])}

            if name == "get_anime_reel_bundle":
                store = EpisodeStore(settings.db_path)
                reel_id = str(args["reel_id"])
                item = store.get_anime_reel(reel_id)
                if item is None:
                    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32004, "message": f"Anime reel not found: {reel_id}"}}
                sfx_list = [s.strip() for s in item.spec.ambience_sfx.split(",") if s.strip()]
                bundle = {
                    "reel_id": reel_id,
                    "topic": item.topic,
                    "yaml_prompt": item.yaml_prompt,
                    "voiceover_srt": item.voiceover_srt,
                    "character_lock": {
                        "character_a": item.spec.character_a,
                        "character_b": item.spec.character_b,
                    },
                    "sfx_checklist": sfx_list,
                }
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(bundle)}

            if name == "record_reel_metrics":
                store = EpisodeStore(settings.db_path)
                reel_id = str(args["reel_id"])
                if store.get_anime_reel(reel_id) is None:
                    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32004, "message": f"Anime reel not found: {reel_id}"}}
                metrics = ReelMetricsRequest(
                    views=int(args.get("views", 0)),
                    saves=int(args.get("saves", 0)),
                    ctr=float(args.get("ctr", 0.0)),
                    cpa=float(args.get("cpa", 0.0)),
                )
                rec = store.save_reel_metrics(reel_id, metrics)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(rec.model_dump(mode="json"))}

            if name == "list_winning_reels":
                store = EpisodeStore(settings.db_path)
                items = store.list_winning_reels(limit=int(args.get("limit", 10)))
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result([i.model_dump(mode="json") for i in items])}

            if name == "audit_prompt":
                issues = audit_prompt_text(str(args["prompt"]), platform=str(args.get("platform", "reels")))
                data = {
                    "passed": not any(i.severity == "critical" for i in issues),
                    "issue_count": len(issues),
                    "issues": [i.model_dump(mode="json") for i in issues],
                }
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(data)}

            if name == "stealth_sales_reply":
                req = StealthReplyRequest(
                    comment=str(args["comment"]),
                    product_name=str(args.get("product_name", "Absurd Studio")),
                    channel=str(args.get("channel", "instagram")),
                )
                res = build_stealth_reply(req)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(res.model_dump(mode="json"))}

            if name == "evaluate_ad_buying":
                metrics = AdCampaignMetrics(
                    campaign_id=str(args.get("campaign_id", "camp-1")),
                    channel=str(args.get("channel", "meta")),  # type: ignore[arg-type]
                    daily_budget=float(args.get("daily_budget", 1000.0)),
                    spend_today=float(args.get("spend_today", args.get("spend", 0.0))),
                    target_cpa=float(args.get("target_cpa", 50.0)),
                    actual_cpa=float(args.get("actual_cpa", args.get("cpa", 40.0))),
                    roas=float(args.get("roas", 1.0)),
                    ctr_percent=float(args.get("ctr_percent", args.get("ctr", 1.5))),
                    frequency=float(args.get("frequency", 1.0)),
                    hard_spend_cap=float(args.get("hard_spend_cap", 2000.0)),
                )
                res = evaluate_ad_campaign(metrics)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(res.model_dump(mode="json"))}

            if name == "ui_list_controls":
                ui = _get_ui_controller(settings)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(ui.list_controls())}

            if name == "ui_get_state":
                ui = _get_ui_controller(settings)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(ui.get_state())}

            if name == "ui_navigate":
                ui = _get_ui_controller(settings)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(ui.navigate(str(args["view"])))}  # type: ignore[arg-type]

            if name == "ui_set_theme":
                ui = _get_ui_controller(settings)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(ui.set_theme(str(args["theme"])))}  # type: ignore[arg-type]

            if name == "ui_click_button":
                ui = _get_ui_controller(settings)
                res = ui.click_button(str(args["button_id"]), payload=args.get("payload"))
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(res)}

            if name == "ui_send_chat":
                ui = _get_ui_controller(settings)
                dur = args.get("duration_seconds")
                res = ui.send_chat(str(args["message"]), duration_seconds=int(dur) if dur is not None else None)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(res)}

            if name == "ui_batch_actions":
                ui = _get_ui_controller(settings)
                res = ui.run_batch(list(args.get("actions") or []))
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(res)}

            if name == "mcp_fast_smoke_test":
                import time

                t0 = time.perf_counter()
                llm = create_provider(settings)
                q = str(args.get("query", "chai stall 10s"))
                kw_single = generate_keyword_script(llm, KeywordScriptRequest(query=q))
                kw_split = generate_keyword_script(llm, KeywordScriptRequest(query=f"{q} split in 4 parts"))
                seed = pick_random_viral_topic()
                reel = generate_anime_reel(llm, seed.topic, pov_line=seed.pov_line)
                ui = _get_ui_controller(settings)
                batch = ui.run_batch(
                    [
                        {"op": "set_theme", "theme": "noir"},
                        {"op": "send_chat", "message": q},
                        {"op": "click_button", "button_id": "btn-copy-part-1"},
                        {"op": "click_button", "button_id": "btn-open-in-stage"},
                    ]
                )
                issues = audit_prompt_text(kw_single.full_script, platform="reels")
                total_ms = round((time.perf_counter() - t0) * 1000, 2)
                report = {
                    "passed": (
                        "aspect_ratio:" in kw_single.full_script
                        and "scenes:" in kw_single.full_script
                        and "#### Part 4" in kw_split.full_script
                        and batch["executed"] == 4
                        and reel.viral_score >= 80
                    ),
                    "total_ms": total_ms,
                    "single_has_scene_spec": "aspect_ratio:" in kw_single.full_script and "scenes:" in kw_single.full_script,
                    "split_parts_count": len(kw_split.beats),
                    "anime_reel_characters": [reel.spec.character_a, reel.spec.character_b],
                    "ui_seq": batch["state"]["seq"],
                    "audit_issues": len(issues),
                }
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(report)}

            if name == "research_topic_grounding":
                from absurd_engine.research_grounding import synthesize_research_brief

                brief = synthesize_research_brief(str(args["topic"]), settings)
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(brief.model_dump(mode="json"))}

            if name == "get_codebase_index":
                from absurd_engine.code_indexer import build_codebase_index

                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(build_codebase_index())}

            if name == "search_meme_dialogs":
                from absurd_engine.meme_dialog_db import MemeDialogDB

                hits = MemeDialogDB(settings.db_path).search(str(args.get("query", "")), limit=int(args.get("limit", 5)))
                return {"jsonrpc": "2.0", "id": req_id, "result": _tool_result(hits)}

            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(exc)}}

    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def _read_stdio_message() -> dict[str, Any] | None:
    """Read one JSON-RPC message from stdin (supports newline-delimited JSON or Content-Length framing)."""
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.lower().startswith(b"content-length:"):
            length = int(stripped.split(b":", 1)[1].strip())
            while True:
                hdr = sys.stdin.buffer.readline()
                if not hdr or hdr.strip() == b"":
                    break
            body = sys.stdin.buffer.read(length)
            return json.loads(body.decode("utf-8"))
        return json.loads(stripped.decode("utf-8"))


async def run_stdio_server(settings: EngineSettings | None = None) -> None:
    """Run the MCP server over stdin/stdout for Claude Desktop, Cursor, and CLI agents."""
    cfg = settings or EngineSettings()
    while True:
        msg = _read_stdio_message()
        if msg is None:
            break
        resp = await handle_mcp_request(msg, cfg)
        if resp is not None:
            out = (json.dumps(resp, ensure_ascii=False) + "\n").encode("utf-8")
            sys.stdout.buffer.write(out)
            sys.stdout.buffer.flush()
        if msg.get("method") == "shutdown":
            break


def main() -> None:
    """CLI entrypoint for `absurd-mcp`."""
    try:
        asyncio.run(run_stdio_server())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
