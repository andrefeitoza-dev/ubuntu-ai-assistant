from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from pathlib import Path

from ubuntu_ai.memory.database import default_app_directory


class TopicAliases:
    """Persiste palavras ensinadas e identificadores de consultas locais."""

    def __init__(self, path: Path | None = None) -> None:
        self._path = path or default_app_directory() / "topic_aliases.db"

    def find(self, word: str) -> str | None:
        if not self._path.is_file():
            return None
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT topic FROM topic_aliases WHERE word = ?", (word,),
            ).fetchone()
        return row[0] if row else None

    def save(self, word: str, topic: str) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        descriptor = os.open(self._path, os.O_CREAT | os.O_RDWR, 0o600)
        os.close(descriptor)
        with closing(self._connect()) as connection, connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS topic_aliases (
                    word TEXT PRIMARY KEY,
                    topic TEXT NOT NULL
                )
            """)
            connection.execute("""
                INSERT INTO topic_aliases (word, topic) VALUES (?, ?)
                ON CONFLICT(word) DO UPDATE SET topic = excluded.topic
            """, (word, topic))

    def forget(self, word: str) -> bool:
        if not self._path.is_file():
            return False
        with closing(self._connect()) as connection, connection:
            cursor = connection.execute("DELETE FROM topic_aliases WHERE word = ?", (word,))
        return cursor.rowcount > 0

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self._path, timeout=0.25)
