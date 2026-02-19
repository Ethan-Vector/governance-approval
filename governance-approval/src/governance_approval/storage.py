from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (
  request_id TEXT PRIMARY KEY,
  requester TEXT NOT NULL,
  role TEXT NOT NULL,
  tool TEXT NOT NULL,
  action TEXT NOT NULL,
  boundary TEXT NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  request_id TEXT NOT NULL,
  actor TEXT NOT NULL,
  event TEXT NOT NULL,
  details TEXT NOT NULL,
  created_at TEXT NOT NULL
);
"""


class SQLiteStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    def connect(self) -> sqlite3.Connection:
        path = Path(self.db_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    def insert_request(self, payload: dict[str, Any]) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO requests(
                  request_id,
                  requester,
                  role,
                  tool,
                  action,
                  boundary,
                  status,
                  created_at
                )
                VALUES(
                  :request_id,
                  :requester,
                  :role,
                  :tool,
                  :action,
                  :boundary,
                  :status,
                  :created_at
                )
                """,
                payload,
            )

    def update_status(self, request_id: str, status: str) -> bool:
        with self.connect() as conn:
            cur = conn.execute(
                "UPDATE requests SET status = ? WHERE request_id = ?",
                (status, request_id),
            )
            return cur.rowcount > 0

    def get_request(self, request_id: str) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM requests WHERE request_id = ?",
                (request_id,),
            ).fetchone()
            return dict(row) if row else None

    def list_requests(self) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM requests ORDER BY created_at DESC").fetchall()
            return [dict(r) for r in rows]

    def append_audit(
        self,
        request_id: str,
        actor: str,
        event: str,
        details: str,
        created_at: str,
    ) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO audit_log(request_id, actor, event, details, created_at)
                VALUES(?, ?, ?, ?, ?)
                """,
                (request_id, actor, event, details, created_at),
            )

    def list_audit(self, limit: int = 50) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM audit_log ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]
