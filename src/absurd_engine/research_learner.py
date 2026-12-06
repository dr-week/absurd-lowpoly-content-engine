"""Self-Improving Research & Database Learner with Strict Safety Guardrails.

Guardrail Rules:
1. Host Allowlist: Outbound background research only hits read-only HTTPS
   endpoints on `news.google.com`, `en.wikipedia.org`, and
   `suggestqueries.google.com` with <= 0.8s timeout.
2. Seed Protection: Core seeded records (`book:*`, `style:*`, `director:*`,
   `md_01..md_25`) are NEVER modified or deleted. All learned data is isolated
   under `learned:*` / `learned_*` IDs.
3. Sanitization & Anti-Leak Gate: Strips HTML/URLs/control chars and rejects
   internal leak markers or malformed prompt-wrapper strings before DB writes.
4. Bounded Growth & Rollback: Caps `learned:*` rows at MAX_LEARNED_RECORDS and
   provides `purge_learned_records()` for instant safe rollback.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlparse

from absurd_engine.config import EngineSettings
from absurd_engine.knowledge_db import KnowledgeBaseDB
from absurd_engine.meme_dialog_db import MemeDialogDB, MemeDialogEntry
from absurd_engine.research_grounding import synthesize_research_brief

ALLOWED_RESEARCH_HOSTS = frozenset(
    {
        "news.google.com",
        "en.wikipedia.org",
        "suggestqueries.google.com",
    }
)
MAX_LEARNED_RECORDS = 500

_LEAK_OR_UNSAFE_RE = re.compile(
    r"(?:viral_score:|surprise_score:|curiosity_score:|research_grounding:|logical_angle:|hook_strategy:|cubic-bezier|1080x1920|<script|javascript:|https?://)",
    re.IGNORECASE,
)
_NOISY_WRAPPER_RE = re.compile(
    r"(?:\bfrom\s*\.\s*with\b|\bcreate\s+a\s+ad\b|\bgive\s+me\s+a\s+prompt\b|[+{}<>])",
    re.IGNORECASE,
)


def is_allowed_research_url(url: str) -> bool:
    """Enforce HTTPS + strict host allowlist for background internet research."""
    parsed = urlparse(url)
    return parsed.scheme == "https" and (parsed.hostname or "").lower() in ALLOWED_RESEARCH_HOSTS


def sanitize_learned_text(raw: str, max_len: int = 140) -> str:
    """Sanitize and validate text before persisting into SQLite FTS5. Returns '' if rejected."""
    if _LEAK_OR_UNSAFE_RE.search(raw) or _NOISY_WRAPPER_RE.search(raw):
        return ""
    cleaned = re.sub(r"<[^>]+>", " ", raw)
    cleaned = re.sub(r"[\x00-\x1f\x7f]+", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) < 3 or len(cleaned) > max_len:
        return ""
    return cleaned


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48] or "topic"


def _fetch_wiki_fact(topic: str) -> str:
    if os.getenv("PYTEST_CURRENT_TEST") or os.getenv("ABSURD_FAST_MODE") == "1":
        return ""
    clean = sanitize_learned_text(topic, max_len=80)
    if len(clean) < 2:
        return ""
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(clean.replace(' ', '_'))}"
    if not is_allowed_research_url(url):
        return ""
    try:
        import httpx

        resp = httpx.get(url, timeout=0.7, headers={"Accept": "application/json"}, follow_redirects=False)
        if resp.status_code == 200:
            extract = str(resp.json().get("extract") or "").strip()
            return sanitize_learned_text(extract.split(". ")[0], max_len=160)
    except Exception:
        return ""
    return ""


def _fetch_google_suggest(topic: str) -> list[str]:
    if os.getenv("PYTEST_CURRENT_TEST") or os.getenv("ABSURD_FAST_MODE") == "1":
        return []
    clean = sanitize_learned_text(topic, max_len=80)
    if len(clean) < 2:
        return ""
    url = f"https://suggestqueries.google.com/complete/search?client=firefox&q={quote(clean)}"
    if not is_allowed_research_url(url):
        return []
    try:
        import httpx

        resp = httpx.get(url, timeout=0.7, follow_redirects=False)
        if resp.status_code == 200:
            payload = resp.json()
            if isinstance(payload, list) and len(payload) > 1 and isinstance(payload[1], list):
                out: list[str] = []
                for item in payload[1][:4]:
                    safe = sanitize_learned_text(str(item), max_len=80)
                    if safe:
                        out.append(safe)
                return out
    except Exception:
        return []
    return []


def _enforce_learned_cap(kb: KnowledgeBaseDB) -> None:
    rows = kb._conn.execute("SELECT id FROM kb_records WHERE id LIKE 'learned:%'").fetchall()
    overflow = len(rows) - MAX_LEARNED_RECORDS
    if overflow > 0:
        to_prune = [r["id"] for r in rows[:overflow]]
        kb._conn.executemany("DELETE FROM kb_records WHERE id = ?", [(rid,) for rid in to_prune])
        kb._conn.executemany("DELETE FROM kb_fts WHERE id = ?", [(rid,) for rid in to_prune])
        kb._conn.commit()


def research_and_persist(topic: str, settings: EngineSettings) -> dict[str, Any]:
    """Research a topic safely and persist sanitized angles/facts into KnowledgeBaseDB & MemeDialogDB."""
    clean_topic = sanitize_learned_text(topic, max_len=100) or "everyday chaos"
    brief = synthesize_research_brief(clean_topic, settings)
    wiki_fact = _fetch_wiki_fact(clean_topic)
    suggest_hits = _fetch_google_suggest(clean_topic)

    kb = KnowledgeBaseDB(settings.db_path)
    rec_id = f"learned:{_slugify(clean_topic)}"
    summary = sanitize_learned_text(wiki_fact or brief.logical_angle, max_len=160) or f"Creative angle for {clean_topic}"
    payload = {
        "topic": clean_topic,
        "domain": brief.domain,
        "logical_angle": brief.logical_angle,
        "hook_strategy": brief.hook_strategy,
        "wiki_fact": wiki_fact,
        "google_news_signals": [s for s in brief.google_news_signals if sanitize_learned_text(s, 140)],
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
    _enforce_learned_cap(kb)

    added_dialog: dict[str, Any] | None = None
    hook_candidate = (brief.google_news_signals[0] if brief.google_news_signals else "") or wiki_fact
    safe_hook = sanitize_learned_text(hook_candidate, max_len=100)
    if safe_hook and len(safe_hook.split()) >= 4:
        short_hook = " ".join(safe_hook.split()[:12]).rstrip(".,;:-") + "."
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
    """Scan chat & audit JSONL logs, sanitize topics, and enrich KnowledgeBaseDB safely."""
    root = logs_root or (Path(__file__).resolve().parents[2] / "logs")
    kb = KnowledgeBaseDB(settings.db_path)
    seen_topics: set[str] = set()
    rejected_count = 0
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
                    rejected_count += 1
                    continue
                raw_kw = str(
                    row.get("extracted_keyword")
                    or (row.get("meta") or {}).get("keyword")
                    or row.get("brand")
                    or ""
                )
                kw = sanitize_learned_text(raw_kw, max_len=80)
                if not kw:
                    if raw_kw.strip():
                        rejected_count += 1
                    continue
                if kw.lower() not in seen_topics:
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
    _enforce_learned_cap(kb)

    return {
        "processed_files": processed_files,
        "learned_topics_count": len(seen_topics),
        "rejected_count": rejected_count,
        "learned_topics": sorted(seen_topics)[:25],
    }


def purge_learned_records(settings: EngineSettings) -> dict[str, int]:
    """Safely roll back only `learned:*` / `learned_*` rows without touching core seed data."""
    kb = KnowledgeBaseDB(settings.db_path)
    kb_deleted = kb._conn.execute("DELETE FROM kb_records WHERE id LIKE 'learned:%'").rowcount
    kb._conn.execute("DELETE FROM kb_fts WHERE id LIKE 'learned:%'")
    kb._conn.commit()

    mdb = MemeDialogDB(settings.db_path)
    with mdb._connect() as conn:
        md_deleted = conn.execute("DELETE FROM meme_dialogs WHERE dialog_id LIKE 'learned_%'").rowcount
        conn.execute("INSERT INTO meme_dialogs_fts(meme_dialogs_fts) VALUES('rebuild')")
        conn.commit()

    return {"kb_purged": kb_deleted, "meme_dialogs_purged": md_deleted}


def list_learned_records(settings: EngineSettings, limit: int = 30) -> dict[str, Any]:
    """Return sanitized learned topics and latest audit summary without exposing core seeds."""
    kb = KnowledgeBaseDB(settings.db_path)
    rows = kb._conn.execute(
        "SELECT id, title, summary, tags FROM kb_records WHERE id LIKE 'learned:%' ORDER BY rowid DESC LIMIT ?",
        (max(1, min(100, limit)),),
    ).fetchall()
    total = kb._conn.execute("SELECT COUNT(*) FROM kb_records WHERE id LIKE 'learned:%'").fetchone()[0]
    return {
        "count": int(total),
        "items": [dict(r) for r in rows],
    }

