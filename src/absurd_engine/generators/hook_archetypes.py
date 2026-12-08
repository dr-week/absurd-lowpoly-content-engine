"""Micro-module: Selectable hook archetypes (curiosity, rage_bait, auto)."""

from __future__ import annotations

import re
from typing import Literal

HookType = Literal["curiosity", "rage_bait", "auto"]
ResolvedHookType = Literal["curiosity", "rage_bait"]

_RAGE_BAIT_HINT_RE = re.compile(
    r"\b(rage[\s_-]*bait|hot\s*take|unpopular|wrong|lie|scam|myth|stop\s+doing|overrated|fail|trap)\b",
    re.IGNORECASE,
)


def resolve_hook_type(hook_type: str | None, query: str) -> ResolvedHookType:
    """Resolve 'auto' or explicit hook_type into 'curiosity' or 'rage_bait'."""
    normalized = (hook_type or "auto").strip().lower().replace("-", "_")
    if normalized == "rage_bait":
        return "rage_bait"
    if normalized == "curiosity":
        return "curiosity"
    if _RAGE_BAIT_HINT_RE.search(query):
        return "rage_bait"
    return "curiosity"


def get_ask_tag(hook_type: ResolvedHookType) -> str:
    """Return the canonical Open-Loop beat tag for the resolved hook type."""
    return "[ASK - RAGE BAIT]" if hook_type == "rage_bait" else "[ASK - CURIOSITY]"


def apply_hook_archetype(
    topic: str,
    base_line: str,
    hook_type: ResolvedHookType,
) -> tuple[str, str]:
    """Return (beat_tag, hook_line) tailored to the selected hook archetype."""
    clean_topic = topic.strip().rstrip("?.!") or "this"
    line = base_line.strip()
    tag = get_ask_tag(hook_type)
    if hook_type == "rage_bait":
        if "?" in line or line.lower().startswith(("unpopular", "stop ", "nobody ", "most ")):
            return tag, line
        return tag, f"Unpopular truth: most people ruin {clean_topic} in second one—{line[0].lower() + line[1:] if len(line) > 1 else line}"
    return tag, line
