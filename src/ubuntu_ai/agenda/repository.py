from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Appointment:
    id: int
    title: str
    starts_at: datetime
    status: str
    notified: bool


class AgendaRepository:
    """Conexões curtas por operação permitem uso pela GUI e suas threads."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or Path.home() / ".ubuntu_ai" / "agenda.db"
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        descriptor = os.open(self.path, os.O_CREAT | os.O_RDWR, 0o600)
        os.close(descriptor)
        self.path.chmod(0o600)
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS appointments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    starts_at REAL NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'completed', 'cancelled')),
                    notified INTEGER NOT NULL DEFAULT 0
                )
            """)
            connection.execute(
                "CREATE INDEX IF NOT EXISTS agenda_due ON appointments(status, starts_at)"
            )

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.path, timeout=1)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    @staticmethod
    def _entry(row: sqlite3.Row) -> Appointment:
        return Appointment(
            row["id"], row["title"], datetime.fromtimestamp(row["starts_at"], UTC),
            row["status"], bool(row["notified"]),
        )

    def add(self, title: str, starts_at: datetime) -> Appointment:
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO appointments (title, starts_at) VALUES (?, ?)",
                (title, starts_at.timestamp()),
            )
            row = connection.execute(
                "SELECT * FROM appointments WHERE id = ?", (cursor.lastrowid,),
            ).fetchone()
        return self._entry(row)

    def list(self, start: datetime, end: datetime) -> tuple[Appointment, ...]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM appointments WHERE starts_at >= ? AND starts_at < ? "
                "ORDER BY starts_at, id", (start.timestamp(), end.timestamp()),
            ).fetchall()
        return tuple(self._entry(row) for row in rows)

    def update(self, identifier: int, title: str, starts_at: datetime) -> bool:
        with self._connect() as connection:
            return connection.execute(
                "UPDATE appointments SET title = ?, starts_at = ?, notified = 0 "
                "WHERE id = ? AND status = 'pending'",
                (title, starts_at.timestamp(), identifier),
            ).rowcount == 1

    def set_status(self, identifier: int, status: str) -> bool:
        if status not in {"completed", "cancelled", "pending"}:
            raise ValueError("Estado inválido.")
        with self._connect() as connection:
            return connection.execute(
                "UPDATE appointments SET status = ?, notified = 0 WHERE id = ?",
                (status, identifier),
            ).rowcount == 1

    def due(self, now: datetime) -> tuple[Appointment, ...]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM appointments WHERE status = 'pending' AND notified = 0 "
                "AND starts_at <= ? ORDER BY starts_at, id LIMIT 20", (now.timestamp(),),
            ).fetchall()
        return tuple(self._entry(row) for row in rows)

    def acknowledge(self, entries: tuple[Appointment, ...]) -> None:
        with self._connect() as connection:
            # Uma edição concorrente deve preservar o aviso do novo horário/título.
            connection.executemany(
                "UPDATE appointments SET notified = 1 WHERE id = ? AND starts_at = ? "
                "AND title = ? AND status = 'pending'",
                ((item.id, item.starts_at.timestamp(), item.title) for item in entries),
            )
