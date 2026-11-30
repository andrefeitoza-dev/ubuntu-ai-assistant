from __future__ import annotations

import re
import unicodedata


class LinuxKnowledgeResponder:
    """Explicações fundamentais, estáveis e independentes do Ollama."""

    _RESPONSES = {
        "explique como funciona o systemd": (
            "O systemd é o gerenciador de inicialização e serviços usado pelo "
            "Ubuntu. Ele é iniciado como processo PID 1, organiza recursos em "
            "unidades, resolve dependências e pode iniciar serviços em paralelo. "
            "O comando systemctl consulta e controla as unidades; o journalctl "
            "consulta os registros mantidos pelo systemd-journald."
        ),
        "como o systemd trabalha": (
            "O systemd é o gerenciador de inicialização e serviços usado pelo "
            "Ubuntu. Ele é iniciado como processo PID 1, organiza recursos em "
            "unidades, resolve dependências e pode iniciar serviços em paralelo. "
            "O comando systemctl consulta e controla as unidades; o journalctl "
            "consulta os registros mantidos pelo systemd-journald."
        ),
        "o que e um servico": (
            "Um serviço é um processo ou conjunto de processos que fornece uma "
            "função do sistema em segundo plano, como rede, SSH ou impressão. "
            "No Ubuntu, serviços normalmente são representados por unidades "
            ".service do systemd e podem ser consultados, iniciados, parados ou "
            "configurados para iniciar durante o boot."
        ),
        "explique o que significa servico no linux": (
            "Um serviço é um processo ou conjunto de processos que fornece uma "
            "função do sistema em segundo plano, como rede, SSH ou impressão. "
            "No Ubuntu, serviços normalmente são representados por unidades "
            ".service do systemd e podem ser consultados, iniciados, parados ou "
            "configurados para iniciar durante o boot."
        ),
    }

    def respond(self, request: str) -> str | None:
        normalized = self._normalize(request)
        if normalized in {
            "para que serve o systemd", "o que e systemd", "o que e o systemd",
            "como funciona o systemd", "explicar como funciona o systemd",
        }:
            normalized = "explique como funciona o systemd"
        elif normalized in {"o que e um servico no ubuntu", "o que e um servico no linux"}:
            normalized = "o que e um servico"
        return self._RESPONSES.get(normalized)

    @staticmethod
    def _normalize(value: str) -> str:
        normalized = unicodedata.normalize("NFKD", value)
        normalized = normalized.encode("ascii", "ignore").decode().lower()
        normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)
        return " ".join(normalized.split())
