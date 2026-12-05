"""Research & Grounding Engine: combines SQLite FTS5 KnowledgeBase, Winners Memory, and free Google News RSS."""

from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET
from functools import lru_cache
from typing import Any
from urllib.parse import quote

import httpx
from pydantic import BaseModel, Field

from absurd_engine.config import EngineSettings
from absurd_engine.knowledge_db import KnowledgeBaseDB
from absurd_engine.storage import EpisodeStore


class ResearchBrief(BaseModel):
    topic: str
    domain: str
    google_news_signals: list[str] = Field(default_factory=list)
    knowledge_principles: list[str] = Field(default_factory=list)
    winning_patterns: list[str] = Field(default_factory=list)
    logical_angle: str
    hook_strategy: str


@lru_cache(maxsize=128)
def fetch_google_news_signals(topic: str, limit: int = 3) -> tuple[str, ...]:
    """Fetch free Google News RSS headlines for logical topic grounding (0.8s timeout)."""
    if os.getenv("PYTEST_CURRENT_TEST") or os.getenv("ABSURD_FAST_MODE") == "1":
        return ()
    clean = topic.strip()
    if len(clean) < 2:
        return ()
    url = f"https://news.google.com/rss/search?q={quote(clean)}&hl=en-IN&gl=IN&ceid=IN:en"
    try:
        resp = httpx.get(url, timeout=0.8, follow_redirects=True)
        if resp.status_code != 200:
            return ()
        root = ET.fromstring(resp.text)
        titles: list[str] = []
        for item in root.findall("./channel/item/title")[:limit]:
            if item.text:
                # Strip publisher suffix (" - Times of India")
                clean_title = re.sub(r"\s+-\s+[^-]+$", "", item.text.strip())
                if clean_title:
                    titles.append(clean_title[:110])
        return tuple(titles)
    except Exception:
        return ()


def _classify_domain(topic: str) -> str:
    low = topic.lower()
    if re.search(r"\b(social media|content|marketing|reel|plan|ad|roas|growth|brand|funnel|hook)\b", low):
        return "paid_social_marketing"
    if re.search(r"\b(chai|tea|coffee|maggi|food|samosa|pizza|biryani|cafe|stall|hotel)\b", low):
        return "food_street_culture"
    if re.search(r"\b(gym|workout|protein|trainer|diet|leg day|fitness)\b", low):
        return "fitness_comedy"
    if re.search(r"\b(invoice|client|landlord|deposit|salary|rent|tax|gst|upi|budget|startup)\b", low):
        return "money_and_clients"
    return "everyday_operations"


_KB_CACHE: dict[str, KnowledgeBaseDB] = {}
_STORE_CACHE: dict[str, EpisodeStore] = {}


def synthesize_research_brief(topic: str, settings: EngineSettings | None = None) -> ResearchBrief:
    """Ground any topic in KnowledgeBase FTS5, Winners Memory, and free Google News RSS."""
    cfg = settings or EngineSettings()
    domain = _classify_domain(topic)
    db_key = str(cfg.db_path)
    kb = _KB_CACHE.get(db_key)
    if kb is None:
        kb = KnowledgeBaseDB(cfg.db_path)
        _KB_CACHE[db_key] = kb
    kb_hits = kb.search(topic, limit=2) or kb.search("Hook Point curiosity", limit=2)
    principles = [f"{h.get('book_title', 'Playbook')}: {str(h.get('excerpt', ''))[:95]}" for h in kb_hits]

    store = _STORE_CACHE.get(db_key)
    if store is None:
        store = EpisodeStore(cfg.db_path)
        _STORE_CACHE[db_key] = store
    winners = store.list_winning_reels(limit=3)
    winning_patterns = [f"{w.reel_id} ({w.views} views, {w.saves} saves)" for w in winners]

    signals = list(fetch_google_news_signals(topic, limit=3))

    angle_map = {
        "paid_social_marketing": "Expose the silent conversion leak (weak 3s hook or broken funnel step) before pitching the fix.",
        "food_street_culture": "Contrast hyper-serious urgency with a mundane street-food delay to build instant comedic tension.",
        "fitness_comedy": "Escalate normal gym confidence into absurd physical survival stakes.",
        "money_and_clients": "Show the exact moment polite corporate delay collides with a hard boundary.",
        "everyday_operations": "Isolate one ignored tiny mistake 2 seconds before operational chaos hits.",
    }
    hook_map = {
        "paid_social_marketing": "Pattern-interrupt contrarian claim + measurable leak",
        "food_street_culture": "Deadpan timer discrepancy + rising kettle tension",
        "fitness_comedy": "Overconfident promise -> immediate physical regret",
        "money_and_clients": "Silent ghosting contrast -> crisp cutoff punchline",
        "everyday_operations": "Calm surface -> sudden surreal physics escalation",
    }

    return ResearchBrief(
        topic=topic,
        domain=domain,
        google_news_signals=signals,
        knowledge_principles=principles,
        winning_patterns=winning_patterns,
        logical_angle=angle_map[domain],
        hook_strategy=hook_map[domain],
    )
