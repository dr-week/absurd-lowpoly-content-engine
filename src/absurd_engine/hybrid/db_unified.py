"""Micro-module: Unified FTS5 Knowledge, Meme, Slang & Winning Scripts DB Facade."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from absurd_engine.knowledge_db import KnowledgeBaseDB
from absurd_engine.meme_dialog_db import MemeDialogDB
from absurd_engine.slang_dictionary import lookup_word


class UnifiedContentDB:
    """Single fast FTS5 query facade across KnowledgeBase, MemeDialogs, Slang, and Scripts."""

    def __init__(self, db_path: str | Path = "data/absurd_engine.db") -> None:
        self.db_path = str(db_path)
        self.kb = KnowledgeBaseDB(self.db_path)
        self.memes = MemeDialogDB(self.db_path)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_scripts_table()

    def _init_scripts_table(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS kb_scripts (
                id TEXT PRIMARY KEY,
                topic TEXT NOT NULL,
                hook_type TEXT NOT NULL,
                ig_score INTEGER NOT NULL DEFAULT 0,
                yt_score INTEGER NOT NULL DEFAULT 0,
                feedback_score INTEGER NOT NULL DEFAULT 0,
                tldr TEXT NOT NULL,
                beats_json TEXT NOT NULL
            );
            CREATE VIRTUAL TABLE IF NOT EXISTS kb_scripts_fts USING fts5(
                id UNINDEXED,
                topic,
                tldr,
                tokenize='porter unicode61'
            );
            """
        )
        self._conn.commit()

    def save_script(
        self,
        script_id: str,
        topic: str,
        hook_type: str,
        tldr: str,
        beats: list[str],
        ig_score: int = 0,
        yt_score: int = 0,
        feedback_score: int = 0,
    ) -> None:
        self._conn.execute(
            """
            INSERT OR REPLACE INTO kb_scripts
            (id, topic, hook_type, ig_score, yt_score, feedback_score, tldr, beats_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (script_id, topic, hook_type, ig_score, yt_score, feedback_score, tldr, json.dumps(beats)),
        )
        self._conn.execute("DELETE FROM kb_scripts_fts WHERE id = ?", (script_id,))
        self._conn.execute(
            "INSERT INTO kb_scripts_fts (id, topic, tldr) VALUES (?, ?, ?)",
            (script_id, topic, tldr),
        )
        self._conn.commit()

    def search_scripts(self, query: str, limit: int = 3) -> list[dict[str, Any]]:
        tokens = [t for t in query.split() if len(t) >= 2]
        if not tokens:
            return []
        fts_q = " OR ".join(f'"{t}"' for t in tokens[:5])
        rows = self._conn.execute(
            """
            SELECT s.id, s.topic, s.hook_type, s.ig_score, s.yt_score, s.feedback_score, s.tldr, s.beats_json
            FROM kb_scripts_fts f
            JOIN kb_scripts s ON s.id = f.id
            WHERE kb_scripts_fts MATCH ?
            ORDER BY (s.feedback_score * 10 + s.ig_score + s.yt_score) DESC
            LIMIT ?
            """,
            (fts_q, limit),
        ).fetchall()
        return [
            {
                "id": r["id"],
                "topic": r["topic"],
                "hook_type": r["hook_type"],
                "ig_score": r["ig_score"],
                "yt_score": r["yt_score"],
                "tldr": r["tldr"],
                "beats": json.loads(r["beats_json"]),
            }
            for r in rows
        ]

    def unified_search(self, query: str, limit: int = 3) -> dict[str, Any]:
        """Query KnowledgeBase, MemeDialogs, Slang Dictionary, and Saved Scripts together."""
        slang_hit = lookup_word(query)
        return {
            "knowledge": self.kb.search(query, limit=limit),
            "meme_dialogs": self.memes.search(query, limit=limit),
            "slang": [slang_hit.model_dump(mode="json")] if slang_hit else [],
            "saved_scripts": self.search_scripts(query, limit=limit),
        }
