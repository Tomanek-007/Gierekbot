from __future__ import annotations

import sqlite3
from pathlib import Path
from platformdirs import user_data_dir

_DB = Path(user_data_dir("GIEREKBOT", appauthor=False)) / "memory.sqlite3"


class Memory:
    def __init__(self, path: Path = _DB):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")

    def _connect(self):
        con = sqlite3.connect(self.path, timeout=10)
        con.execute("PRAGMA journal_mode=WAL")
        return con

    def add(self, role: str, content: str) -> None:
        if role not in {"user", "assistant", "system"}:
            raise ValueError("Unsupported role")
        with self._connect() as con:
            con.execute("INSERT INTO messages(role, content) VALUES (?, ?)", (role, content))

    def recent(self, limit: int = 20) -> list[dict[str, str]]:
        limit = max(1, min(int(limit), 100))
        with self._connect() as con:
            rows = con.execute(
                "SELECT role, content FROM messages ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [{"role": r, "content": c} for r, c in reversed(rows)]

    def clear(self) -> None:
        with self._connect() as con:
            con.execute("DELETE FROM messages")
