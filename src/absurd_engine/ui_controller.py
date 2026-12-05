"""Headless + Bridge UI/UX Controller so any AI agent can control every view and button via MCP."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field

from absurd_engine.config import EngineSettings
from absurd_engine.generators import (
    generate_anime_reel,
    generate_keyword_script,
)
from absurd_engine.llm.factory import create_provider
from absurd_engine.schemas import KeywordScriptRequest
from absurd_engine.storage import EpisodeStore
from absurd_engine.viral_bank import pick_random_viral_topic

UIView = Literal["chat", "studio", "stage", "saved", "viral", "logs"]
UITheme = Literal["studio", "noir"]


class UIButtonDef(BaseModel):
    id: str
    view: str
    label: str
    description: str


UI_CONTROLS_CATALOG: list[UIButtonDef] = [
    # Global / Header / Dock
    UIButtonDef(id="nav-chat", view="global", label="Chat", description="Switch to AI Comedy Writers' Room chat view"),
    UIButtonDef(id="nav-studio", view="global", label="Studio", description="Switch to Studio generator view"),
    UIButtonDef(id="nav-stage", view="global", label="Stage", description="Switch to 9:16 Stage preview & code view"),
    UIButtonDef(id="nav-saved", view="global", label="Saved", description="Switch to Saved reels & episodes vault"),
    UIButtonDef(id="nav-viral", view="global", label="Viral", description="Switch to Viral Bank & Winners Memory"),
    UIButtonDef(id="nav-logs", view="global", label="Logs", description="Switch to Live Action & Engine Logs"),
    UIButtonDef(id="btn-theme-toggle", view="global", label="Toggle Theme", description="Toggle between studio (light) and noir (dark) theme"),
    UIButtonDef(id="btn-settings-drawer", view="global", label="Settings Drawer", description="Open or close the BYOK & Engine API settings drawer"),
    # Chat View
    UIButtonDef(id="btn-new-chat", view="chat", label="New Chat", description="Start a fresh chat thread"),
    UIButtonDef(id="btn-send-chat", view="chat", label="Send", description="Send a keyword/prompt (optionally with payload.message & payload.duration_seconds)"),
    UIButtonDef(id="btn-copy-part-1", view="chat", label="Copy Part 1", description="Copy Part 1 — Hook code block to clipboard"),
    UIButtonDef(id="btn-copy-part-2", view="chat", label="Copy Part 2", description="Copy Part 2 — Setup code block to clipboard"),
    UIButtonDef(id="btn-copy-part-3", view="chat", label="Copy Part 3", description="Copy Part 3 — Escalation code block to clipboard"),
    UIButtonDef(id="btn-copy-part-4", view="chat", label="Copy Part 4", description="Copy Part 4 — Payoff code block to clipboard"),
    UIButtonDef(id="btn-copy-all", view="chat", label="Copy All", description="Copy the full 4-part script to clipboard"),
    UIButtonDef(id="btn-open-in-stage", view="chat", label="Open in Stage", description="Promote current chat script/reel to Stage view"),
    UIButtonDef(id="slash-anime-reel", view="chat", label="/ Anime Reel <10s", description="Run /anime-reel slash command in chat"),
    UIButtonDef(id="slash-5-beat", view="chat", label="/ 5-Beat Script", description="Run /5-beat slash command in chat"),
    UIButtonDef(id="slash-hinglish", view="chat", label="/ Hinglish Pass", description="Run /hinglish punch-up on current script"),
    UIButtonDef(id="slash-punch-up", view="chat", label="/ Punch Up Twist", description="Run /twist escalation pass"),
    UIButtonDef(id="slash-3-hooks", view="chat", label="/ 3 Hooks", description="Generate 3 hook variants for the current topic"),
    # Studio View
    UIButtonDef(id="btn-random-anime", view="studio", label="Random Anime Reel", description="Generate a randomized 9:16 anime reel and load it into Stage"),
    UIButtonDef(id="btn-ab-arena", view="studio", label="A/B Hook Arena", description="Run 3-variant A/B Hook Arena on payload.topic"),
    UIButtonDef(id="btn-export-bundle", view="studio", label="Export Bundle", description="Export current reel's YAML + SRT + SFX production bundle"),
    # Stage View
    UIButtonDef(id="btn-stage-play", view="stage", label="Play / Pause Preview", description="Toggle kinetic 9:16 safe-zone preview playback"),
    UIButtonDef(id="btn-stage-copy-sb", view="stage", label="Copy Storyboard", description="Copy storyboard prompt to clipboard"),
    UIButtonDef(id="btn-stage-copy-vid", view="stage", label="Copy Video Prompt", description="Copy video prompt to clipboard"),
    UIButtonDef(id="btn-stage-export-srt", view="stage", label="Export ElevenLabs SRT", description="Copy ElevenLabs voiceover SRT timing sheet"),
    # Saved / Viral / Logs
    UIButtonDef(id="btn-refresh-saved", view="saved", label="Refresh Saved", description="Reload saved reels from SQLite"),
    UIButtonDef(id="btn-refresh-viral", view="viral", label="Refresh Viral", description="Reload top winning reels from Winners Memory"),
    UIButtonDef(id="btn-clear-logs", view="logs", label="Clear Logs", description="Clear the UI action log"),
]


class UIControllerState(BaseModel):
    active_view: UIView = "chat"
    theme: UITheme = "studio"
    drawer_open: bool = False
    stage_playing: bool = False
    active_topic: str = ""
    clipboard_text: str = ""
    last_toast: str = ""
    chat_messages: list[dict[str, Any]] = Field(default_factory=list)
    last_keyword_script: dict[str, Any] | None = None
    last_anime_reel: dict[str, Any] | None = None
    saved_reels_count: int = 0
    seq: int = 0
    action_log: list[dict[str, str]] = Field(default_factory=list)


class UIController:
    """In-process UI/UX state machine controllable by MCP tools and REST endpoints."""

    def __init__(self, settings: EngineSettings | None = None) -> None:
        self.settings = settings or EngineSettings()
        self.state = UIControllerState()

    def _log(self, action: str, detail: str = "") -> None:
        self.state.seq += 1
        self.state.action_log.append(
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "action": action,
                "detail": detail,
            }
        )
        if len(self.state.action_log) > 100:
            self.state.action_log = self.state.action_log[-100:]

    def get_state(self) -> dict[str, Any]:
        return self.state.model_dump(mode="json")

    def list_controls(self) -> list[dict[str, str]]:
        return [c.model_dump() for c in UI_CONTROLS_CATALOG]

    def navigate(self, view: UIView) -> dict[str, Any]:
        self.state.active_view = view
        self.state.last_toast = f"Switched to {view}"
        self._log("navigate", view)
        return self.get_state()

    def set_theme(self, theme: UITheme) -> dict[str, Any]:
        self.state.theme = theme
        self.state.last_toast = f"Theme: {theme}"
        self._log("set_theme", theme)
        return self.get_state()

    def send_chat(self, message: str, duration_seconds: int | None = None, thread_id: str = "mcp_ui") -> dict[str, Any]:
        from absurd_engine.chat_logger import log_chat_turn

        llm = create_provider(self.settings)
        self.state.active_view = "chat"
        self.state.active_topic = message
        self.state.chat_messages.append({"role": "user", "text": message})
        res = generate_keyword_script(
            llm,
            KeywordScriptRequest(query=message, duration_seconds=duration_seconds),
        )
        data = res.model_dump(mode="json")
        self.state.last_keyword_script = data
        self.state.chat_messages.append(
            {
                "role": "assistant",
                "keyword": data["keyword"],
                "target_duration_seconds": data["target_duration_seconds"],
                "estimated_duration_seconds": data["estimated_duration_seconds"],
                "total_words": data["total_words"],
                "beats": data["beats"],
                "full_script": data["full_script"],
            }
        )
        log_chat_turn(
            thread_id,
            message,
            data["full_script"],
            meta={
                "keyword": data["keyword"],
                "target_duration_seconds": data["target_duration_seconds"],
                "total_words": data["total_words"],
            },
        )
        self.state.last_toast = f"Generated script ({data['target_duration_seconds']}s)"
        self._log("send_chat", f"{message} -> {data['target_duration_seconds']}s ({data['total_words']}w)")
        return {"script": data, "state": self.get_state()}

    def click_button(self, button_id: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        args = payload or {}
        valid_ids = {c.id for c in UI_CONTROLS_CATALOG}
        if button_id not in valid_ids:
            raise ValueError(f"Unknown button_id: {button_id}. Call ui_list_controls to see valid IDs.")

        # Dock navigation buttons
        if button_id.startswith("nav-"):
            view = button_id.removeprefix("nav-")
            return {"clicked": button_id, "state": self.navigate(view)}  # type: ignore[arg-type]

        if button_id == "btn-theme-toggle":
            next_theme: UITheme = "noir" if self.state.theme == "studio" else "studio"
            return {"clicked": button_id, "state": self.set_theme(next_theme)}

        if button_id == "btn-settings-drawer":
            self.state.drawer_open = not self.state.drawer_open
            self.state.last_toast = "Settings opened" if self.state.drawer_open else "Settings closed"
            self._log("click_button", f"{button_id} -> drawer_open={self.state.drawer_open}")
            return {"clicked": button_id, "state": self.get_state()}

        if button_id == "btn-new-chat":
            self.state.active_view = "chat"
            self.state.chat_messages = []
            self.state.last_keyword_script = None
            self.state.last_toast = "Started new chat"
            self._log("click_button", button_id)
            return {"clicked": button_id, "state": self.get_state()}

        if button_id == "btn-send-chat":
            msg = str(args.get("message") or self.state.active_topic or "chai stall 15s")
            dur = args.get("duration_seconds")
            out = self.send_chat(msg, duration_seconds=int(dur) if dur is not None else None)
            return {"clicked": button_id, **out}

        if button_id in ("btn-copy-part-1", "btn-copy-part-2", "btn-copy-part-3", "btn-copy-part-4"):
            idx = int(button_id[-1]) - 1
            script = self.state.last_keyword_script
            if not script or idx >= len(script.get("beats", [])):
                raise ValueError("No generated 4-part script available to copy. Send a chat keyword first.")
            beat = script["beats"][idx]
            self.state.clipboard_text = beat["spoken_line"]
            self.state.last_toast = f"✓ Copied Part {idx + 1}"
            self._log("click_button", f"{button_id} ({len(self.state.clipboard_text)} chars)")
            return {"clicked": button_id, "copied": self.state.clipboard_text, "state": self.get_state()}

        if button_id == "btn-copy-all":
            script = self.state.last_keyword_script
            if not script:
                raise ValueError("No script available to copy.")
            self.state.clipboard_text = script["full_script"]
            self.state.last_toast = "✓ Copied Full 4-Part Script"
            self._log("click_button", button_id)
            return {"clicked": button_id, "copied": self.state.clipboard_text, "state": self.get_state()}

        if button_id == "btn-open-in-stage":
            self.state.active_view = "stage"
            self.state.last_toast = "Loaded into Stage"
            self._log("click_button", button_id)
            return {"clicked": button_id, "state": self.get_state()}

        if button_id.startswith("slash-"):
            topic = str(args.get("topic") or self.state.active_topic or "office chai")
            cmd_map = {
                "slash-anime-reel": f"{topic} 10s",
                "slash-5-beat": f"{topic} 30s",
                "slash-hinglish": f"Hinglish punch-up: {topic} 20s",
                "slash-punch-up": f"Absurd escalation twist: {topic} 20s",
                "slash-3-hooks": f"3 viral hooks for {topic} 15s",
            }
            out = self.send_chat(cmd_map[button_id])
            return {"clicked": button_id, **out}

        if button_id == "btn-random-anime":
            llm = create_provider(self.settings)
            store = EpisodeStore(self.settings.db_path)
            ctx = store.recent_anime_reel_context(limit=15)
            seed = pick_random_viral_topic(avoid_topics=ctx["avoid_topics"])
            reel = generate_anime_reel(
                llm,
                seed.topic,
                pov_line=seed.pov_line,
                avoid_characters=ctx["avoid_characters"],
                avoid_story_logic=ctx["avoid_story_logic"],
                avoid_topics=ctx["avoid_topics"],
            )
            reel = store.save_anime_reel(reel)
            self.state.last_anime_reel = reel.model_dump(mode="json")
            self.state.active_topic = reel.topic
            self.state.active_view = "stage"
            self.state.last_toast = f"Generated random reel: {reel.topic}"
            self._log("click_button", f"{button_id} -> {reel.reel_id}")
            return {"clicked": button_id, "reel": self.state.last_anime_reel, "state": self.get_state()}

        if button_id == "btn-ab-arena":
            llm = create_provider(self.settings)
            topic = str(args.get("topic") or self.state.active_topic or "freelancer invoice")
            variants = [generate_anime_reel(llm, topic, avoid_topics=[f"ab-{i}"]) for i in range(3)]
            winner_idx = max(range(3), key=lambda i: (variants[i].viral_score, variants[i].surprise_factor))
            self.state.last_anime_reel = variants[winner_idx].model_dump(mode="json")
            self.state.last_toast = f"A/B Winner: Variant #{winner_idx + 1}"
            self._log("click_button", f"{button_id} -> winner #{winner_idx + 1}")
            return {
                "clicked": button_id,
                "winner_index": winner_idx,
                "variants": [v.model_dump(mode="json") for v in variants],
                "state": self.get_state(),
            }

        if button_id == "btn-export-bundle":
            reel = self.state.last_anime_reel
            if not reel:
                raise ValueError("No active anime reel. Click btn-random-anime first.")
            self.state.clipboard_text = reel.get("yaml_prompt", "")
            self.state.last_toast = "Exported production bundle"
            self._log("click_button", button_id)
            return {"clicked": button_id, "bundle": reel, "state": self.get_state()}

        if button_id == "btn-stage-play":
            self.state.active_view = "stage"
            self.state.stage_playing = not self.state.stage_playing
            self.state.last_toast = "Playing Stage preview" if self.state.stage_playing else "Paused Stage preview"
            self._log("click_button", f"{button_id} -> playing={self.state.stage_playing}")
            return {"clicked": button_id, "state": self.get_state()}

        if button_id in ("btn-stage-copy-sb", "btn-stage-copy-vid", "btn-stage-export-srt"):
            reel = self.state.last_anime_reel
            script = self.state.last_keyword_script
            if button_id == "btn-stage-export-srt" and reel:
                self.state.clipboard_text = reel.get("voiceover_srt", "")
            elif reel:
                self.state.clipboard_text = reel.get("yaml_prompt", "")
            elif script:
                self.state.clipboard_text = script.get("full_script", "")
            else:
                raise ValueError("Nothing loaded in Stage to copy.")
            self.state.last_toast = f"✓ Copied ({button_id})"
            self._log("click_button", button_id)
            return {"clicked": button_id, "copied": self.state.clipboard_text, "state": self.get_state()}

        if button_id == "btn-refresh-saved":
            store = EpisodeStore(self.settings.db_path)
            reels = store.list_anime_reels(limit=20)
            self.state.active_view = "saved"
            self.state.saved_reels_count = len(reels)
            self.state.last_toast = f"Loaded {len(reels)} saved reels"
            self._log("click_button", f"{button_id} -> {len(reels)}")
            return {"clicked": button_id, "count": len(reels), "state": self.get_state()}

        if button_id == "btn-refresh-viral":
            store = EpisodeStore(self.settings.db_path)
            winners = store.list_winning_reels(limit=10)
            self.state.active_view = "viral"
            self.state.last_toast = f"Loaded {len(winners)} winning reels"
            self._log("click_button", f"{button_id} -> {len(winners)}")
            return {"clicked": button_id, "winners": [w.model_dump(mode="json") for w in winners], "state": self.get_state()}

        if button_id == "btn-clear-logs":
            self.state.active_view = "logs"
            self.state.action_log = []
            self.state.last_toast = "Cleared logs"
            return {"clicked": button_id, "state": self.get_state()}

        return {"clicked": button_id, "state": self.get_state()}

    def run_batch(self, actions: list[dict[str, Any]]) -> dict[str, Any]:
        """Execute a sequence of UI actions (navigate, set_theme, send_chat, click_button) in 1 fast call."""
        results: list[dict[str, Any]] = []
        for step in actions:
            op = step.get("op") or step.get("action")
            if op == "navigate":
                self.navigate(str(step["view"]))  # type: ignore[arg-type]
                results.append({"op": "navigate", "view": self.state.active_view})
            elif op == "set_theme":
                self.set_theme(str(step["theme"]))  # type: ignore[arg-type]
                results.append({"op": "set_theme", "theme": self.state.theme})
            elif op == "send_chat":
                dur = step.get("duration_seconds")
                out = self.send_chat(str(step["message"]), duration_seconds=int(dur) if dur is not None else None)
                results.append({"op": "send_chat", "keyword": out["script"]["keyword"], "parts": len(out["script"]["beats"])})
            elif op == "click_button":
                out = self.click_button(str(step["button_id"]), payload=step.get("payload"))
                results.append({"op": "click_button", "button_id": step["button_id"], "toast": self.state.last_toast})
            else:
                raise ValueError(f"Unknown batch op: {op}")
        return {"executed": len(results), "results": results, "state": self.get_state()}
