"""Automatic Chat System Logger — writes structured JSONL logs into `logs/chat/`."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _default_log_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "logs" / "chat"


def _safe_thread_id(thread_id: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", thread_id.strip())
    return cleaned[:64] or "default"


def log_chat_turn(
    thread_id: str,
    user_prompt: str,
    assistant_reply: str,
    meta: dict[str, Any] | None = None,
    log_dir: Path | None = None,
) -> Path:
    """Append a structured chat turn record to `logs/chat/<thread_id>.jsonl`."""
    target_dir = log_dir or _default_log_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    log_file = target_dir / f"{_safe_thread_id(thread_id)}.jsonl"
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "thread_id": _safe_thread_id(thread_id),
        "user_prompt": user_prompt,
        "assistant_reply": assistant_reply,
        "meta": meta or {},
    }
    with log_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return log_file


def list_chat_logs(log_dir: Path | None = None) -> list[dict[str, Any]]:
    """List all chat log files in `logs/chat/`."""
    target_dir = log_dir or _default_log_dir()
    if not target_dir.exists():
        return []
    files = sorted(target_dir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    return [
        {
            "thread_id": p.stem,
            "path": str(p),
            "bytes": p.stat().st_size,
            "lines": len(p.read_text(encoding="utf-8", errors="ignore").splitlines()),
        }
        for p in files
    ]
