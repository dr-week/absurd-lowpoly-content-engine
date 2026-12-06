"""Self-Improving Research & Database Learner.

Researches topics (Google News RSS, Wikipedia summary, Google Suggest,
KnowledgeBaseDB, MemeDialogDB) and persists newly discovered angles, facts,
and viral hooks back into SQLite FTS5 so future generations get smarter.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

from absurd_engine.config import EngineSettings
from absurd_engine.knowledge_db import KnowledgeBaseDB
from absurd_engine.meme_dialog_db import MemeDialogDB, MemeDialogEntry
from absurd_engine.research_grounding import synthesize_research_brief


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48] or "topic"


def _fetch_wiki_fact(topic: str) -> str:
    if os.getenv("PYTEST_CURRENT_TEST") or os.getenv("ABSURD_FAST_MODE") == "1":
        return ""
    clean = topic.strip()
    if len(clean) < 2:
        return ""
    try:
        import httpx

        slug = quote(clean.replace(" ", "_"))
        resp = httpx.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}",
            timeout=0.6,
            headers={"Accept": "application/json"},
        )
        if resp.status_code == 200:
            extract = str(resp.json().get("extract") or "").strip()
            return extract.split(". ")[0].strip()[:160]
    except Exception:
        return ""
    return ""


def _fetch_google_suggest(topic: str) -> list[str]:
    if os.getenv("PYTEST_CURRENT_TEST") or os.getenv("ABSURD_FAST_MODE") == "1":
        return []
    clean = topic.strip()
    if len(clean) < 2:
        return []
    try:
        import httpx

        resp = httpx.get(
            f"https://suggestqueries.google.com/complete/search?client=firefox&q={quote(clean)}",
            timeout=0.6,
        )
        if resp.status_code == 200:
            payload = resp.json()
            if isinstance(payload, list) and len(payload) > 1 and isinstance(payload[1], list):
                return [str(x).strip() for x in payload[1][:4] if str(x).strip()]
    except Exception:
        return []
    return []


def research_and_persist(topic: str, settings: EngineSettings) -> dict[str, Any]:
    """Research a topic and persist learned angles/facts/hooks into KnowledgeBaseDB & MemeDialogDB."""
    clean_topic = topic.strip() or "everyday chaos"
    brief = synthesize_research_brief(clean_topic, settings)
    wiki_fact = _fetch_wiki_fact(clean_topic)
    suggest_hits = _fetch_google_suggest(clean_topic)

    kb = KnowledgeBaseDB(settings.db_path)
    rec_id = f"learned:{_slugify(clean_topic)}"
    summary = wiki_fact or brief.logical_angle
    payload = {
        "topic": clean_topic,
        "domain": brief.domain,
        "logical_angle": brief.logical_angle,
        "hook_strategy": brief.hook_strategy,
        "wiki_fact": wiki_fact,
        "google_news_signals": brief.google_news_signals,
        "google_suggest": suggest_hits,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    kb.upsert(
        rec_id=rec_id,
        kind="learned_topic",
        title=clean_topic,
        tags=f"{clean_topic} {brief.domain} {' '.join(suggest_hits[:2])}".strip(),
        summary=summary,
        payload=payload,
    )

    # Also store a fresh hook entry in MemeDialogDB when a crisp news/wiki angle exists
    added_dialog: dict[str, Any] | None = None
    hook_candidate = (brief.google_news_signals[0] if brief.google_news_signals else "") or wiki_fact
    if hook_candidate and len(hook_candidate.split()) >= 4:
        short_hook = " ".join(hook_candidate.split()[:12]).rstrip(".,;:-") + "."
        mdb = MemeDialogDB(settings.db_path)
        added_dialog = mdb.add_dialog(
            MemeDialogEntry(
                dialog_id=f"learned_{_slugify(clean_topic)}",
                dialog_line=short_hook,
                source_platform="instagram",
                emotion_cue="deadpan",
                best_beat="hook",
                use_case=f"Learned hook for {clean_topic}",
            )
        )

    return {"rec_id": rec_id, "learned": payload, "added_dialog": added_dialog}


def improve_database_from_logs(
    settings: EngineSettings,
    logs_root: Path | None = None,
) -> dict[str, Any]:
    """Scan chat & audit JSONL logs to learn new topics and enrich KnowledgeBaseDB."""
    root = logs_root or (Path(__file__).resolve().parents[2] / "logs")
    kb = KnowledgeBaseDB(settings.db_path)
    seen_topics: set[str] = set()
    processed_files = 0

    for sub in ("audit", "chat"):
        folder = root / sub
        if not folder.exists():
            continue
        for file_path in sorted(folder.glob("*.jsonl")):
            processed_files += 1
            for raw_line in file_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                raw_line = raw_line.strip()
                if not raw_line:
                    continue
                try:
                    row = json.loads(raw_line)
                except Exception:
                    continue
                if sub == "audit" and row.get("passed") is False:
                    continue
                kw = str(
                    row.get("extracted_keyword")
                    or (row.get("meta") or {}).get("keyword")
                    or row.get("brand")
                    or ""
                ).strip()
                if kw and kw.lower() not in seen_topics and len(kw) >= 3:
                    seen_topics.add(kw.lower())
                    kb.upsert(
                        rec_id=f"learned:{_slugify(kw)}",
                        kind="learned_topic",
                        title=kw,
                        tags=f"{kw} chat_learned",
                        summary=f"Validated viral script topic from logs: {kw}",
                        payload={
                            "topic": kw,
                            "source": file_path.name,
                            "updated_at": datetime.now(timezone.utc).isoformat(),
                        },
                    )

    return {
        "processed_files": processed_files,
        "learned_topics_count": len(seen_topics),
        "learned_topics": sorted(seen_topics)[:25],
    }
