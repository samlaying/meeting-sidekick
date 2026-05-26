from __future__ import annotations
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from models.session import SessionModel
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class SQLiteSessionRepo:

    def __init__(self, db_path: Path = None):
        self._db_path = db_path or settings.db_path
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    topic TEXT DEFAULT '',
                    status TEXT DEFAULT 'active',
                    started_at TEXT NOT NULL,
                    ended_at TEXT,
                    transcript_segments TEXT DEFAULT '[]',
                    suggestions TEXT DEFAULT '[]',
                    metadata TEXT DEFAULT '{}'
                );
            """)

    def save(self, session: SessionModel):
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO sessions
                (id, title, topic, status, started_at, ended_at,
                 transcript_segments, suggestions, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session.id, session.title, session.topic, session.status,
                session.started_at.isoformat(),
                session.ended_at.isoformat() if session.ended_at else None,
                json.dumps(session.transcript_segments, ensure_ascii=False),
                json.dumps(session.suggestions, ensure_ascii=False),
                json.dumps(session.metadata, ensure_ascii=False),
            ))

    def find_by_id(self, session_id: str) -> SessionModel | None:
        with self._get_conn() as conn:
            row = conn.execute(
                "SELECT * FROM sessions WHERE id = ?", (session_id,)
            ).fetchone()
            if row is None:
                return None
            return self._row_to_model(row)

    def find_all(self, limit: int = 50, offset: int = 0) -> list[SessionModel]:
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM sessions ORDER BY started_at DESC LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()
            return [self._row_to_model(r) for r in rows]

    def delete(self, session_id: str):
        with self._get_conn() as conn:
            conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))

    def _row_to_model(self, row) -> SessionModel:
        return SessionModel(
            id=row["id"],
            title=row["title"],
            topic=row["topic"],
            status=row["status"],
            started_at=datetime.fromisoformat(row["started_at"]),
            ended_at=datetime.fromisoformat(row["ended_at"]) if row["ended_at"] else None,
            transcript_segments=json.loads(row["transcript_segments"]),
            suggestions=json.loads(row["suggestions"]),
            metadata=json.loads(row["metadata"]),
        )
