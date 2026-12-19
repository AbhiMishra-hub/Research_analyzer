import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


class PaperRepository:
    def __init__(self, database_url: str) -> None:
        path = database_url.removeprefix("sqlite:///")
        self.db_path = Path(path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS papers (
                    id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    title TEXT,
                    abstract TEXT,
                    status TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    vector_path TEXT,
                    error TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def create(self, paper_id: str, filename: str, file_path: str) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO papers (id,filename,status,file_path,created_at,updated_at) VALUES (?,?,?,?,?,?)",
                (paper_id, filename, "uploading", file_path, now, now),
            )
        return self.get(paper_id)  # type: ignore[return-value]

    def get(self, paper_id: str) -> Optional[dict]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM papers WHERE id=?", (paper_id,)).fetchone()
            return dict(row) if row else None

    def list(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM papers ORDER BY created_at DESC").fetchall()
            return [dict(row) for row in rows]

    def update(self, paper_id: str, **fields: object) -> Optional[dict]:
        fields["updated_at"] = datetime.now(timezone.utc).isoformat()
        allowed = {"title", "abstract", "status", "vector_path", "error"}
        values = {key: value for key, value in fields.items() if key in allowed}
        if not values:
            return self.get(paper_id)
        assignments = ", ".join(f"{key}=?" for key in values)
        with self._connect() as conn:
            conn.execute(
                f"UPDATE papers SET {assignments} WHERE id=?",
                [*values.values(), paper_id],
            )
        return self.get(paper_id)

    def delete(self, paper_id: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM papers WHERE id=?", (paper_id,))
            return cursor.rowcount > 0
