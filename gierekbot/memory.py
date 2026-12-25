from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from platformdirs import user_data_dir

_DB = Path(user_data_dir("GIEREKBOT", appauthor=False)) / "memory.sqlite3"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Memory:
    """Private, offline SQLite store for conversations, profile, tasks and reminders."""

    def __init__(self, path: Path = _DB):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            con.execute("""CREATE TABLE IF NOT EXISTS profile (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fact TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL
            )""")
            con.execute("""CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )""")
            con.execute("""CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                due_at TEXT NOT NULL,
                notified INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )""")
            con.execute("""CREATE TABLE IF NOT EXISTS activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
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
            if role == "user":
                kind = "wyszukiwanie" if any(word in content.casefold() for word in ("szukaj", "wyszukaj", "znajdź", "znajdz", "google", "sprawdź w internecie", "sprawdz w internecie")) else "rozmowa"
                con.execute(
                    "INSERT INTO activity(kind, content, created_at) VALUES (?, ?, ?)",
                    (kind, content, _now()),
                )

    def recent(self, limit: int = 20) -> list[dict[str, str]]:
        limit = max(1, min(int(limit), 100))
        with self._connect() as con:
            rows = con.execute(
                "SELECT role, content FROM messages ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [{"role": r, "content": c} for r, c in reversed(rows)]

    def remember_fact(self, fact: str) -> None:
        fact = fact.strip()
        if not fact:
            return
        with self._connect() as con:
            con.execute("INSERT OR IGNORE INTO profile(fact, created_at) VALUES (?, ?)", (fact, _now()))

    def profile_facts(self, limit: int = 100) -> list[str]:
        with self._connect() as con:
            rows = con.execute("SELECT fact FROM profile ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [r[0] for r in rows]

    def add_task(self, title: str) -> int:
        with self._connect() as con:
            cur = con.execute(
                "INSERT INTO tasks(title, created_at) VALUES (?, ?)", (title.strip(), _now())
            )
            return int(cur.lastrowid)

    def tasks(self, include_done: bool = False) -> list[dict]:
        query = "SELECT id, title, done FROM tasks"
        if not include_done:
            query += " WHERE done = 0"
        query += " ORDER BY id DESC"
        with self._connect() as con:
            rows = con.execute(query).fetchall()
        return [{"id": r[0], "title": r[1], "done": bool(r[2])} for r in rows]

    def complete_task(self, task_id: int) -> None:
        with self._connect() as con:
            con.execute("UPDATE tasks SET done=1 WHERE id=?", (int(task_id),))

    def add_reminder(self, title: str, due_at: datetime) -> int:
        if due_at.tzinfo is None:
            due_at = due_at.astimezone()
        with self._connect() as con:
            cur = con.execute(
                "INSERT INTO reminders(title, due_at, created_at) VALUES (?, ?, ?)",
                (title.strip(), due_at.astimezone(timezone.utc).isoformat(timespec="seconds"), _now()),
            )
            return int(cur.lastrowid)

    def due_reminders(self) -> list[dict]:
        now = _now()
        with self._connect() as con:
            rows = con.execute(
                "SELECT id, title, due_at FROM reminders WHERE notified=0 AND due_at<=? ORDER BY due_at",
                (now,),
            ).fetchall()
        return [{"id": r[0], "title": r[1], "due_at": r[2]} for r in rows]

    def upcoming_reminders(self, limit: int = 50) -> list[dict]:
        with self._connect() as con:
            rows = con.execute(
                "SELECT id, title, due_at FROM reminders WHERE notified=0 ORDER BY due_at LIMIT ?",
                (limit,),
            ).fetchall()
        return [{"id": r[0], "title": r[1], "due_at": r[2]} for r in rows]

    def mark_reminder_notified(self, reminder_id: int) -> None:
        with self._connect() as con:
            con.execute("UPDATE reminders SET notified=1 WHERE id=?", (int(reminder_id),))

    def log_activity(self, kind: str, content: str) -> None:
        with self._connect() as con:
            con.execute(
                "INSERT INTO activity(kind, content, created_at) VALUES (?, ?, ?)",
                (kind, content, _now()),
            )

    def activity(self, limit: int = 100) -> list[dict[str, str]]:
        with self._connect() as con:
            rows = con.execute(
                "SELECT kind, content, created_at FROM activity ORDER BY id DESC LIMIT ?",
                (max(1, min(int(limit), 500)),),
            ).fetchall()
        return [{"kind": r[0], "content": r[1], "created_at": r[2]} for r in rows]

    def clear(self) -> None:
        with self._connect() as con:
            for table in ("messages", "profile", "tasks", "reminders", "activity"):
                con.execute(f"DELETE FROM {table}")
