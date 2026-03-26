from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from .leaderboard import score_for


class EventStorage:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    idempotency_key TEXT PRIMARY KEY,
                    actor_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    room_floor TEXT NOT NULL,
                    room_name TEXT NOT NULL,
                    payload TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS leaderboard (
                    actor_id TEXT PRIMARY KEY,
                    score INTEGER NOT NULL DEFAULT 0
                )
                """
            )

    def record_event(self, event: dict) -> bool:
        try:
            with self._connect() as connection:
                connection.execute(
                    """
                    INSERT INTO events (
                        idempotency_key, actor_id, event_type, room_floor, room_name, payload
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        event["idempotency_key"],
                        event["actor_id"],
                        event["event_type"],
                        event["room_floor"],
                        event["room_name"],
                        json.dumps(event["payload"]),
                    ),
                )
                connection.execute(
                    """
                    INSERT INTO leaderboard (actor_id, score)
                    VALUES (?, ?)
                    ON CONFLICT(actor_id) DO UPDATE SET score = score + excluded.score
                    """,
                    (event["actor_id"], score_for(event["event_type"])),
                )
        except sqlite3.IntegrityError:
            return False
        return True

    def count_events(self, idempotency_key: str) -> int:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS count FROM events WHERE idempotency_key = ?",
                (idempotency_key,),
            ).fetchone()
        return int(row["count"])

    def leaderboard(self) -> list[dict]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT actor_id, score FROM leaderboard ORDER BY score DESC, actor_id ASC"
            ).fetchall()
        return [{"actor_id": row["actor_id"], "score": row["score"]} for row in rows]
