"""SQLite FTS5 Database of Famous Short Viral Meme, Instagram Reels & TikTok Dialogs."""

from __future__ import annotations

import random
import sqlite3
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field


class MemeDialogEntry(BaseModel):
    dialog_id: str
    dialog_line: str
    source_platform: Literal["instagram", "tiktok", "meme"]
    emotion_cue: Literal["deadpan", "shock", "savage", "hype", "panic", "smug"]
    best_beat: Literal["hook", "escalation", "payoff"]
    use_case: str
    word_count: int = Field(default=0)


SEED_MEME_DIALOGS: tuple[dict[str, str], ...] = (
    {"dialog_id": "md_01", "dialog_line": "Khatam. Tata. Goodbye. Gaya.", "source_platform": "meme", "emotion_cue": "deadpan", "best_beat": "payoff", "use_case": "Sudden campaign crash or budget wipeout"},
    {"dialog_id": "md_02", "dialog_line": "Aayein? Baigan.", "source_platform": "instagram", "emotion_cue": "deadpan", "best_beat": "payoff", "use_case": "Confusing client brief or absurd answer"},
    {"dialog_id": "md_03", "dialog_line": "Just looking like a wow!", "source_platform": "instagram", "emotion_cue": "hype", "best_beat": "hook", "use_case": "Over-polishing a broken product or landing page"},
    {"dialog_id": "md_04", "dialog_line": "Hold on—let him cook.", "source_platform": "tiktok", "emotion_cue": "smug", "best_beat": "escalation", "use_case": "Someone about to make a bold risky move"},
    {"dialog_id": "md_05", "dialog_line": "Emotional damage!", "source_platform": "tiktok", "emotion_cue": "shock", "best_beat": "payoff", "use_case": "Brutal honest metric or review drop"},
    {"dialog_id": "md_06", "dialog_line": "Bombastic side eye.", "source_platform": "tiktok", "emotion_cue": "savage", "best_beat": "escalation", "use_case": "Silent judgment during a bad pitch"},
    {"dialog_id": "md_07", "dialog_line": "Paisa hi paisa hoga!", "source_platform": "meme", "emotion_cue": "smug", "best_beat": "hook", "use_case": "Overconfident launch day prediction before reality hits"},
    {"dialog_id": "md_08", "dialog_line": "Abhi maza aayega na bhidu!", "source_platform": "meme", "emotion_cue": "hype", "best_beat": "escalation", "use_case": "Competitor messing up right before your launch"},
    {"dialog_id": "md_09", "dialog_line": "Wait a minute... who are you?", "source_platform": "tiktok", "emotion_cue": "shock", "best_beat": "hook", "use_case": "Unrecognized vendor link or unexpected invoice"},
    {"dialog_id": "md_10", "dialog_line": "Why are you running?", "source_platform": "meme", "emotion_cue": "panic", "best_beat": "escalation", "use_case": "Client ghosting right after asking for a quote"},
    {"dialog_id": "md_11", "dialog_line": "Bhai ne bola karne ka toh karne ka.", "source_platform": "instagram", "emotion_cue": "smug", "best_beat": "hook", "use_case": "Skipping QA or checklists on launch day"},
    {"dialog_id": "md_12", "dialog_line": "Choti bachhi ho kya?", "source_platform": "instagram", "emotion_cue": "savage", "best_beat": "payoff", "use_case": "Calling out rookie marketing mistakes"},
    {"dialog_id": "md_13", "dialog_line": "System hang!", "source_platform": "instagram", "emotion_cue": "panic", "best_beat": "payoff", "use_case": "Overwhelmed team or broken checkout flow"},
    {"dialog_id": "md_14", "dialog_line": "Kya gunda banega re tu?", "source_platform": "meme", "emotion_cue": "savage", "best_beat": "payoff", "use_case": "Weak hook that fails to stop the scroll"},
    {"dialog_id": "md_15", "dialog_line": "Bro really thought that would work.", "source_platform": "tiktok", "emotion_cue": "deadpan", "best_beat": "payoff", "use_case": "Copying competitor ads without research"},
    {"dialog_id": "md_16", "dialog_line": "Yeh toh latest news hai.", "source_platform": "meme", "emotion_cue": "deadpan", "best_beat": "escalation", "use_case": "Discovering a broken bio link weeks too late"},
    {"dialog_id": "md_17", "dialog_line": "Moye moye...", "source_platform": "instagram", "emotion_cue": "deadpan", "best_beat": "payoff", "use_case": "Tragicomic realization after a big buildup"},
    {"dialog_id": "md_18", "dialog_line": "Nobody asked, yet here we are.", "source_platform": "tiktok", "emotion_cue": "deadpan", "best_beat": "hook", "use_case": "Unnecessary 12-slide brand deck"},
    {"dialog_id": "md_19", "dialog_line": "Trust the process—until it catches fire.", "source_platform": "tiktok", "emotion_cue": "panic", "best_beat": "escalation", "use_case": "Unmonitored ad spend overnight"},
    {"dialog_id": "md_20", "dialog_line": "Sab moh maya hai.", "source_platform": "meme", "emotion_cue": "deadpan", "best_beat": "payoff", "use_case": "Giving up on vanity metrics and impressions"},
    {"dialog_id": "md_21", "dialog_line": "It's giving... zero conversions.", "source_platform": "tiktok", "emotion_cue": "savage", "best_beat": "escalation", "use_case": "Pretty aesthetic ads with bad CTR"},
    {"dialog_id": "md_22", "dialog_line": "Dekh raha hai Binod?", "source_platform": "instagram", "emotion_cue": "smug", "best_beat": "hook", "use_case": "Pointing out sneaky hidden fees or leaks"},
    {"dialog_id": "md_23", "dialog_line": "Control, Uday, control!", "source_platform": "meme", "emotion_cue": "panic", "best_beat": "escalation", "use_case": "Holding back before replying to angry comments"},
    {"dialog_id": "md_24", "dialog_line": "Main kya karun, job chhod dun?", "source_platform": "instagram", "emotion_cue": "deadpan", "best_beat": "payoff", "use_case": "Client asking for 19th revision at 11 PM"},
    {"dialog_id": "md_25", "dialog_line": "Wait—check the numbers again.", "source_platform": "tiktok", "emotion_cue": "shock", "best_beat": "hook", "use_case": "Sudden CPA spike or attribution gap"},
    {"dialog_id": "md_26", "dialog_line": "Delulu is the solulu.", "source_platform": "tiktok", "emotion_cue": "smug", "best_beat": "payoff", "use_case": "Playfully delusional founder confidence"},
    {"dialog_id": "md_27", "dialog_line": "Bro got cooked in 4K.", "source_platform": "instagram", "emotion_cue": "savage", "best_beat": "payoff", "use_case": "Publicly caught in a bad marketing claim"},
    {"dialog_id": "md_28", "dialog_line": "Scene sort hai, tension mat le.", "source_platform": "instagram", "emotion_cue": "smug", "best_beat": "payoff", "use_case": "Overconfident reassurance right before chaos"},
    {"dialog_id": "md_29", "dialog_line": "Kalesh incoming in 3... 2...", "source_platform": "meme", "emotion_cue": "panic", "best_beat": "hook", "use_case": "Family or team argument about to erupt"},
    {"dialog_id": "md_30", "dialog_line": "Zero logic, full confidence.", "source_platform": "tiktok", "emotion_cue": "deadpan", "best_beat": "escalation", "use_case": "Shipping a feature without testing"},
    {"dialog_id": "md_31", "dialog_line": "Plot twist nobody ordered.", "source_platform": "instagram", "emotion_cue": "shock", "best_beat": "escalation", "use_case": "Unexpected complication mid-story"},
    {"dialog_id": "md_32", "dialog_line": "Living rent free at 3 AM.", "source_platform": "tiktok", "emotion_cue": "deadpan", "best_beat": "payoff", "use_case": "Awkward human memory replaying at night"},
    {"dialog_id": "md_33", "dialog_line": "Pure tape and jugaad.", "source_platform": "meme", "emotion_cue": "smug", "best_beat": "payoff", "use_case": "Improvised last-minute workaround"},
    {"dialog_id": "md_34", "dialog_line": "Famous last words: chalta hai.", "source_platform": "instagram", "emotion_cue": "deadpan", "best_beat": "hook", "use_case": "Ignoring a tiny warning sign"},
    {"dialog_id": "md_35", "dialog_line": "No cap, that actually worked.", "source_platform": "tiktok", "emotion_cue": "hype", "best_beat": "payoff", "use_case": "Surprising fix that doubled results"},
)


class MemeDialogDB:
    """SQLite FTS5 store for short viral meme, Instagram, and TikTok dialogs."""

    def __init__(self, db_path: str | Path = "data/absurd_engine.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_and_seed()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_and_seed(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS meme_dialogs (
                    dialog_id TEXT PRIMARY KEY,
                    dialog_line TEXT NOT NULL,
                    source_platform TEXT NOT NULL,
                    emotion_cue TEXT NOT NULL,
                    best_beat TEXT NOT NULL,
                    use_case TEXT NOT NULL,
                    word_count INTEGER NOT NULL
                );
                CREATE VIRTUAL TABLE IF NOT EXISTS meme_dialogs_fts USING fts5(
                    dialog_id UNINDEXED,
                    dialog_line,
                    source_platform,
                    emotion_cue,
                    best_beat,
                    use_case,
                    content='meme_dialogs',
                    content_rowid='rowid'
                );
                """
            )
            count = conn.execute("SELECT COUNT(*) FROM meme_dialogs").fetchone()[0]
            if count == 0:
                for item in SEED_MEME_DIALOGS:
                    wc = len(item["dialog_line"].split())
                    conn.execute(
                        "INSERT INTO meme_dialogs (dialog_id, dialog_line, source_platform, emotion_cue, best_beat, use_case, word_count) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (
                            item["dialog_id"],
                            item["dialog_line"],
                            item["source_platform"],
                            item["emotion_cue"],
                            item["best_beat"],
                            item["use_case"],
                            wc,
                        ),
                    )
                conn.execute("INSERT INTO meme_dialogs_fts(meme_dialogs_fts) VALUES('rebuild')")
                conn.commit()

    def list_all(
        self,
        platform: str | None = None,
        best_beat: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        sql = "SELECT dialog_id, dialog_line, source_platform, emotion_cue, best_beat, use_case, word_count FROM meme_dialogs WHERE 1=1"
        params: list[Any] = []
        if platform:
            sql += " AND source_platform = ?"
            params.append(platform)
        if best_beat:
            sql += " AND best_beat = ?"
            params.append(best_beat)
        sql += " ORDER BY dialog_id LIMIT ?"
        params.append(limit)
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        tokens = [t for t in query.replace('"', " ").split() if t.isalnum()]
        if not tokens:
            return self.list_all(limit=limit)
        fts_query = " OR ".join(tokens[:6])
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT m.dialog_id, m.dialog_line, m.source_platform, m.emotion_cue, m.best_beat, m.use_case, m.word_count
                FROM meme_dialogs_fts f
                JOIN meme_dialogs m ON m.dialog_id = f.dialog_id
                WHERE meme_dialogs_fts MATCH ?
                ORDER BY rank
                LIMIT ?
                """,
                (fts_query, limit),
            ).fetchall()
        return [dict(r) for r in rows] or self.list_all(limit=limit)

    def pick_random(self, best_beat: str | None = None, platform: str | None = None) -> dict[str, Any]:
        pool = self.list_all(platform=platform, best_beat=best_beat, limit=50)
        if not pool:
            pool = self.list_all(limit=50)
        return random.choice(pool)

    def add_dialog(self, entry: MemeDialogEntry) -> dict[str, Any]:
        wc = entry.word_count or len(entry.dialog_line.split())
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO meme_dialogs (dialog_id, dialog_line, source_platform, emotion_cue, best_beat, use_case, word_count) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    entry.dialog_id,
                    entry.dialog_line,
                    entry.source_platform,
                    entry.emotion_cue,
                    entry.best_beat,
                    entry.use_case,
                    wc,
                ),
            )
            conn.execute("INSERT INTO meme_dialogs_fts(meme_dialogs_fts) VALUES('rebuild')")
            conn.commit()
        return entry.model_copy(update={"word_count": wc}).model_dump(mode="json")
