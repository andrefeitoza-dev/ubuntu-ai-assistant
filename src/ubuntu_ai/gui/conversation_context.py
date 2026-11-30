from __future__ import annotations

import re
from dataclasses import dataclass

from ubuntu_ai.fast_path.capabilities import CapabilityCatalog
from ubuntu_ai.fast_path.query_text import normalize_query
from ubuntu_ai.fast_path.system_facts import SystemFactResponder

FACT_QUALIFIERS = frozenset({"livre", "disponivel", "total", "usada", "ocupada", "em uso"})

TOPIC_QUERIES = {
    "memory": "Quanto tenho de memória?",
    "disk": "espaço livre no disco",
    "cpu": "qual processador eu tenho",
    "battery": "nível da bateria",
    "ip": "qual é meu IP",
    "kernel": "versão do kernel",
    "operating_system": "versão do Ubuntu",
    "hostname": "nome deste computador",
    "processes": "quantos processos estão em execução",
    "network": "estado da rede",
    "services": "serviços em falha",
    "summary": "resumo do computador",
}


@dataclass(frozen=True, slots=True)
class ContextResolution:
    request: str | None = None
    message: str | None = None


class ReadOnlyConversationContext:
    """Resolve referências curtas sem reutilizar ações ou trocar de destino."""

    _REPEAT = frozenset(
        {
            "repita a consulta",
            "repita essa consulta",
            "consulte novamente",
            "mostre novamente",
            "mostre isso novamente",
        }
    )
    _AMBIGUOUS_ACTION = frozenset(
        {
            "abra o primeiro",
            "abra o segundo",
            "execute novamente",
            "faca novamente",
            "faca isso",
            "repita a acao",
        }
    )

    def __init__(self) -> None:
        self._last_request: str | None = None
        self._last_target: str | None = None
        self._topic: str | None = None

    def remember(self, request: str, *, target: str) -> None:
        normalized = request.strip()
        if normalized:
            self._last_request = normalized
            self._last_target = target.strip().casefold()
            self._topic = SystemFactResponder.topic_for(normalized)

    def clear_topic(self) -> None:
        self._topic = None

    def resolve(self, request: str, *, target: str) -> ContextResolution:
        normalized = normalize_query(request)
        if normalized in self._AMBIGUOUS_ACTION:
            return ContextResolution(
                message=(
                    "Não vou repetir ou escolher uma ação por referência ambígua. "
                    "Informe explicitamente o aplicativo, arquivo, site ou operação."
                )
            )
        followup = re.fullmatch(r"e (?:(?:o|a|os|as) )?(.+)", normalized)
        refinement = followup[1] if followup else normalized
        if followup and refinement == "disco":
            refinement = TOPIC_QUERIES["disk"]
        related_topic = SystemFactResponder.topic_for(refinement) if followup else None
        qualifier = refinement if refinement in FACT_QUALIFIERS else None
        if normalized not in self._REPEAT and related_topic is None and qualifier is None:
            return ContextResolution(request=request)
        if self._last_request is None:
            return ContextResolution(
                message="Não há uma consulta local anterior nesta sessão para repetir."
            )
        if self._last_target != target.strip().casefold():
            return ContextResolution(
                message=(
                    "O destino mudou desde a consulta anterior. Faça uma nova pergunta "
                    "explícita para evitar misturar computadores."
                )
            )
        if normalized in self._REPEAT:
            return ContextResolution(request=self._last_request)

        if related_topic is not None and self._topic is not None:
            if CapabilityCatalog.subject_examples(refinement):
                refinement = TOPIC_QUERIES[related_topic]
            return ContextResolution(request=refinement)
        if qualifier is not None and self._topic == "memory":
            return ContextResolution(request=f"memória RAM {qualifier}")
        if qualifier in {"livre", "disponivel"} and self._topic == "disk":
            return ContextResolution(request=TOPIC_QUERIES["disk"])
        return ContextResolution(message=(
            "Qual informação do computador você quer consultar? "
            "Por exemplo, diga “memória RAM livre” ou “espaço livre no disco”."
        ))
