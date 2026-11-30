from __future__ import annotations

import re
import sqlite3
import unicodedata
from collections.abc import Callable

from ubuntu_ai.fast_path.query_text import normalize_query
from ubuntu_ai.fast_path.system_facts import SystemFactResponder
from ubuntu_ai.gui.conversation_context import TOPIC_QUERIES
from ubuntu_ai.memory.topic_aliases import TopicAliases

_COMMAND = re.compile(r"^(aprenda|esqueça|esqueca)\s+atalho(?:\s+(.*))?$", re.IGNORECASE)


def alias_word(value: str) -> str | None:
    word = unicodedata.normalize("NFC", value.strip().rstrip("?.!"))
    if word.isalpha() and 2 <= len(word) <= 24:
        normalized = normalize_query(word)
        if normalized.isalpha():
            return normalized
    return None


class LearnedQueries:
    """Ensina atalhos explícitos para consultas factuais do computador local."""

    def __init__(self, aliases: TopicAliases | None = None) -> None:
        self._aliases = aliases or TopicAliases()

    def manage(self, request: str, is_available: Callable[[str], bool]) -> str | None:
        command = _COMMAND.fullmatch(request.strip())
        if command is None:
            return None
        arguments = command[2] or ""
        word, separator, query = arguments.partition("=")
        key = alias_word(word)
        try:
            if command[1].casefold() == "aprenda":
                if not key or not separator:
                    return "Para ensinar, use “aprenda atalho capacidade = espaço livre no disco”."
                topic = SystemFactResponder.topic_for(query)
                if topic not in TOPIC_QUERIES:
                    return "Escolha uma consulta conhecida, como memória RAM ou versão do kernel."
                if not is_available(key):
                    return "Essa palavra já é uma consulta reconhecida. Escolha outro atalho."
                self._aliases.save(key, topic)
                return f"Atalho “{key}” salvo para “{TOPIC_QUERIES[topic]}” no computador local."
            if not key or separator:
                return "Para apagar um atalho, use “esqueça atalho capacidade”."
            if self._aliases.forget(key):
                return f"Atalho “{key}” apagado."
            return f"Atalho “{key}” ainda não cadastrado."
        except (OSError, sqlite3.Error):
            return "O armazenamento local de atalhos está indisponível."

    def expand(self, request: str) -> str | None:
        key = alias_word(request)
        if key is None:
            return None
        try:
            topic = self._aliases.find(key)
        except (OSError, sqlite3.Error):
            return None
        return TOPIC_QUERIES.get(topic) if topic is not None else None
