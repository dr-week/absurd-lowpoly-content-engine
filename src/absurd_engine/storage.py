"""Phase 4: Lightweight SQLite Episode Store for history, lookup, and anti-duplicate memory."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from absurd_engine.schemas import (
    AnimeReelResult,
    AnimeReelSummary,
    EpisodeBundle,
    EpisodeSummary,
    ReelMetricsRecord,
    ReelMetricsRequest,
)


class EpisodeStore:
    """Persistent SQLite repository for generated episodes."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS episodes (
                    episode_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    title TEXT NOT NULL,
                    mechanic TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    model TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    lint_score INTEGER NOT NULL,
                    lint_passed INTEGER NOT NULL,
                    bundle_json TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS anime_reels (
                    reel_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    constant_pov_line TEXT NOT NULL,
                    character_a TEXT NOT NULL,
                    character_b TEXT NOT NULL,
                    story_logic TEXT NOT NULL,
                    style TEXT NOT NULL,
                    line_count INTEGER NOT NULL,
                    result_json TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS reel_metrics (
                    reel_id TEXT PRIMARY KEY,
                    recorded_at TEXT NOT NULL,
                    views INTEGER NOT NULL,
                    saves INTEGER NOT NULL,
                    ctr_percent REAL NOT NULL,
                    cpa REAL NOT NULL
                )
                """
            )
            conn.commit()

    def save(self, bundle: EpisodeBundle) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO episodes (
                    episode_id, created_at, title, mechanic, provider,
                    model, mode, lint_score, lint_passed, bundle_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    bundle.episode_id,
                    bundle.created_at.isoformat(),
                    bundle.idea.title,
                    bundle.idea.mechanic,
                    bundle.provider,
                    bundle.model,
                    bundle.mode,
                    bundle.lint.score,
                    1 if bundle.lint.passed else 0,
                    bundle.model_dump_json(),
                ),
            )
            conn.commit()

    def get(self, episode_id: str) -> EpisodeBundle | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT bundle_json FROM episodes WHERE episode_id = ?",
                (episode_id,),
            ).fetchone()
        if row is None:
            return None
        return EpisodeBundle.model_validate_json(row["bundle_json"])

    def list_recent(self, limit: int = 20) -> list[EpisodeSummary]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT episode_id, created_at, title, mechanic, provider,
                       model, mode, lint_score, lint_passed
                FROM episodes
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            EpisodeSummary(
                episode_id=r["episode_id"],
                created_at=r["created_at"],
                title=r["title"],
                mechanic=r["mechanic"],
                provider=r["provider"],
                model=r["model"],
                mode=r["mode"],
                lint_score=r["lint_score"],
                lint_passed=bool(r["lint_passed"]),
            )
            for r in rows
        ]

    def recent_titles(self, limit: int = 20) -> list[str]:
        return [row.title for row in self.list_recent(limit=limit)]

    def recent_mechanics(self, limit: int = 6) -> list[str]:
        return [row.mechanic for row in self.list_recent(limit=limit)]

    def save_anime_reel(self, result: AnimeReelResult) -> AnimeReelResult:
        reel_id = result.reel_id or uuid4().hex[:12]
        created_at = result.created_at or datetime.now(timezone.utc).isoformat()
        stored = result.model_copy(update={"reel_id": reel_id, "created_at": created_at})
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO anime_reels (
                    reel_id, created_at, topic, constant_pov_line,
                    character_a, character_b, story_logic, style,
                    line_count, result_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    reel_id,
                    created_at,
                    stored.topic,
                    stored.spec.constant_pov_line,
                    stored.spec.character_a,
                    stored.spec.character_b,
                    stored.spec.story_logic,
                    stored.spec.style,
                    stored.line_count,
                    stored.model_dump_json(),
                ),
            )
            conn.commit()
        return stored

    def get_anime_reel(self, reel_id: str) -> AnimeReelResult | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT result_json FROM anime_reels WHERE reel_id = ?",
                (reel_id,),
            ).fetchone()
        if row is None:
            return None
        return AnimeReelResult.model_validate_json(row["result_json"])

    def list_anime_reels(self, limit: int = 20) -> list[AnimeReelSummary]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT reel_id, created_at, topic, constant_pov_line,
                       character_a, character_b, story_logic, line_count
                FROM anime_reels
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            AnimeReelSummary(
                reel_id=r["reel_id"],
                created_at=r["created_at"],
                topic=r["topic"],
                constant_pov_line=r["constant_pov_line"],
                character_a=r["character_a"],
                character_b=r["character_b"],
                story_logic=r["story_logic"],
                line_count=r["line_count"],
            )
            for r in rows
        ]

    def recent_anime_reel_context(self, limit: int = 10) -> dict[str, list[str]]:
        recent = self.list_anime_reels(limit=limit)
        chars: list[str] = []
        for item in recent:
            chars.extend([item.character_a, item.character_b])
        return {
            "avoid_characters": chars,
            "avoid_story_logic": [item.story_logic for item in recent],
            "avoid_topics": [item.topic for item in recent],
        }

    def save_reel_metrics(self, reel_id: str, metrics: ReelMetricsRequest) -> ReelMetricsRecord:
        recorded_at = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO reel_metrics (
                    reel_id, recorded_at, views, saves, ctr_percent, cpa
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (reel_id, recorded_at, metrics.views, metrics.saves, metrics.ctr_percent, metrics.cpa),
            )
            conn.commit()
        return ReelMetricsRecord(
            reel_id=reel_id,
            recorded_at=recorded_at,
            views=metrics.views,
            saves=metrics.saves,
            ctr_percent=metrics.ctr_percent,
            cpa=metrics.cpa,
        )

    def list_winning_reels(self, limit: int = 10) -> list[ReelMetricsRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT reel_id, recorded_at, views, saves, ctr_percent, cpa
                FROM reel_metrics
                ORDER BY saves DESC, ctr_percent DESC, views DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            ReelMetricsRecord(
                reel_id=r["reel_id"],
                recorded_at=r["recorded_at"],
                views=r["views"],
                saves=r["saves"],
                ctr_percent=r["ctr_percent"],
                cpa=r["cpa"],
            )
            for r in rows
        ]
