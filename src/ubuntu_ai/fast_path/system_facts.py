from __future__ import annotations

import platform
import re
import subprocess
from collections.abc import Callable
from dataclasses import dataclass

import psutil

from ubuntu_ai.context.discovery import (
    CpuDetector,
    HostnameDetector,
    KernelDetector,
    MemoryDetector,
    OperatingSystemDetector,
)
from ubuntu_ai.context.health import SystemHealthService, SystemHealthSnapshot
from ubuntu_ai.fast_path.query_text import normalize_query


@dataclass(frozen=True, slots=True)
class SystemFacts:
    operating_system: str
    kernel: str
    architecture: str
    hostname: str
    cpu: str
    memory_mb: int | None
    health: SystemHealthSnapshot
    battery_percent: float | None
    failed_services: int | None


class SystemFactResponder:
    """Responde consultas factuais locais sem shell, sudo ou Ollama."""

    def __init__(
        self,
        *,
        operating_system: OperatingSystemDetector | None = None,
        kernel: KernelDetector | None = None,
        hostname: HostnameDetector | None = None,
        cpu: CpuDetector | None = None,
        memory: MemoryDetector | None = None,
        health: SystemHealthService | None = None,
        battery_provider: Callable[[], float | None] | None = None,
        failed_services_provider: Callable[[], int | None] | None = None,
        local_ipv4_provider: Callable[[], str | None] | None = None,
    ) -> None:
        self._operating_system = operating_system or OperatingSystemDetector()
        self._kernel = kernel or KernelDetector()
        self._hostname = hostname or HostnameDetector()
        self._cpu = cpu or CpuDetector()
        self._memory = memory or MemoryDetector()
        self._health = health or SystemHealthService()
        self._battery_provider = battery_provider or self._battery_percent
        self._failed_services_provider = failed_services_provider or self._failed_services
        self._local_ipv4_provider = local_ipv4_provider or self._local_ipv4

    def respond(self, request: str) -> str | None:
        topic = self.topic_for(request)
        if topic is None:
            return None

        if topic == "ip":
            address = self._safe_optional(self._local_ipv4_provider)
            if address is None:
                return "Não foi possível identificar o IP local deste computador."
            return f"IP local deste computador: {address}."

        if topic == "operating_system":
            return f"Sistema deste computador: {self._operating_system.detect()}."
        if topic == "kernel":
            architecture = platform.machine() or "arquitetura desconhecida"
            return f"Kernel deste computador: {self._kernel.detect()} ({architecture})."
        if topic == "hostname":
            return f"Nome deste computador: {self._hostname.detect()}."
        if topic == "cpu":
            return f"Processador deste computador: {self._cpu.detect()}."
        if topic == "battery":
            percent = self._safe_optional(self._battery_provider)
            if percent is None:
                return "Este computador não informou uma bateria disponível."
            return f"Bateria deste computador: {percent:.0f}%."
        if topic == "services":
            failed = self._safe_optional(self._failed_services_provider)
            if failed is None:
                return "Não foi possível consultar os serviços deste computador."
            if failed == 0:
                return "Não existem serviços do sistema em estado de falha."
            return f"Serviços em estado de falha: {failed}."
        if topic == "summary":
            return self._summary(self._collect())

        if topic == "memory":
            return self._memory_report(request)

        metrics = self._health.snapshot().metrics
        if topic == "disk":
            if metrics is None:
                return "Não foi possível consultar o armazenamento deste computador."
            return (
                f"Disco pessoal: {metrics.disk_percent:.1f}% usado · "
                f"{metrics.disk_free_gb:.1f} GiB livres."
            )
        if topic == "processes":
            if metrics is None:
                return "Não foi possível consultar os processos deste computador."
            return f"Existem {metrics.process_count} processos em execução."
        if metrics is None:
            return "Não foi possível consultar a rede deste computador."
        return (
            "Interfaces de rede ativas, sem contar loopback: "
            f"{metrics.active_network_interfaces}."
        )

    def _memory_report(self, request: str) -> str:
        words = set(normalize_query(request).split())
        if words & {"livre", "disponivel", "resta", "sobrou"}:
            metrics = self._health.snapshot().metrics
            if metrics is None:
                return "Não foi possível consultar a memória RAM disponível."
            return f"Memória RAM disponível: {metrics.memory_available_mb / 1024:.1f} GiB."

        total = self._memory.detect()
        if total is None:
            return "Não foi possível consultar a memória total deste computador."

        if words & {"total", "instalada"}:
            return f"Memória RAM: {total / 1024:.1f} GiB no total."

        metrics = self._health.snapshot().metrics
        if words & {"usada", "uso", "consumo", "usando", "ocupada"}:
            if metrics is None:
                return "Não foi possível consultar o uso da memória RAM."
            used = max(0, total - metrics.memory_available_mb)
            return f"Memória RAM em uso: {used / 1024:.1f} GiB de {total / 1024:.1f} GiB."

        available = (
            f" · {metrics.memory_available_mb / 1024:.1f} GiB disponíveis"
            if metrics is not None
            else ""
        )
        return f"Memória RAM: {total / 1024:.1f} GiB no total{available}."

    @classmethod
    def matches(cls, request: str) -> bool:
        """Indica se a frase solicita um fato do computador selecionado."""

        return cls.topic_for(request) is not None

    @classmethod
    def topic_for(cls, request: str) -> str | None:
        """Retorna o assunto factual sem consultar a máquina."""

        return cls._topic(normalize_query(request))

    def _collect(self) -> SystemFacts:
        return SystemFacts(
            operating_system=self._operating_system.detect(),
            kernel=self._kernel.detect(),
            architecture=platform.machine() or "arquitetura desconhecida",
            hostname=self._hostname.detect(),
            cpu=self._cpu.detect(),
            memory_mb=self._memory.detect(),
            health=self._health.snapshot(),
            battery_percent=self._safe_optional(self._battery_provider),
            failed_services=self._safe_optional(self._failed_services_provider),
        )

    @staticmethod
    def _safe_optional(provider: Callable[[], float | int | str | None]):
        try:
            return provider()
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError):
            return None

    @staticmethod
    def _battery_percent() -> float | None:
        battery = psutil.sensors_battery()
        return None if battery is None else battery.percent

    @staticmethod
    def _failed_services() -> int | None:
        result = subprocess.run(
            ("systemctl", "--failed", "--no-legend", "--plain"),
            check=False,
            capture_output=True,
            text=True,
            timeout=3,
            shell=False,
        )
        if result.returncode not in {0, 1}:
            return None
        return sum(bool(line.strip()) for line in result.stdout.splitlines())

    @staticmethod
    def _local_ipv4() -> str | None:
        commands = (
            ("ip", "-4", "route", "get", "1.1.1.1"),
            ("hostname", "-I"),
        )
        for command in commands:
            try:
                result = subprocess.run(
                    command,
                    check=False,
                    capture_output=True,
                    text=True,
                    timeout=3,
                    shell=False,
                )
            except (OSError, subprocess.SubprocessError):
                continue
            if result.returncode != 0:
                continue
            if command[0] == "ip":
                match = re.search(
                    r"\bsrc\s+(\d{1,3}(?:\.\d{1,3}){3})\b",
                    result.stdout,
                )
                if match:
                    return match.group(1)
                continue
            for candidate in result.stdout.split():
                if re.fullmatch(
                    r"\d{1,3}(?:\.\d{1,3}){3}",
                    candidate,
                ) and not candidate.startswith("127."):
                    return candidate
        return None

    _QUERY_PREFIX = (
        r"(?:(?:qual|quais|que)(?: e| sao)? |"
        r"(?:mostre|mostrar|exiba|exibir|informe|informar|diga|dizer|me diga|"
        r"me diz|me mostra|consulte|consultar|veja) )?"
    )
    _MACHINE = r"(?:(?:meu|este|esse|o) )?(?:computador|pc|notebook)"
    _MACHINE_SUFFIX = r"(?: (?:deste|do meu|do|da minha|no meu|neste) (?:computador|pc|notebook))?"
    _RAM = r"(?:memoria(?: ram)?|ram)"
    _TOPICS = {
        "summary": (
            r"(?:resumo|informacoes(?: gerais)?|configuracao) "
            r"(?:deste|do|do meu) (?:computador|pc|notebook)"
        ),
        "ip": (
            rf"(?:meu )?(?:endereco )?ip(?: local)?{_MACHINE_SUFFIX}"
            r"|ip (?:da minha maquina|da maquina)"
        ),
        "operating_system": (
            rf"(?:versao (?:do )?ubuntu|ubuntu|sistema operacional)"
            rf"(?: (?:esta instalado|instalado|eu uso|estou usando|em uso))?{_MACHINE_SUFFIX}"
        ),
        "kernel": rf"(?:versao (?:do )?)?kernel(?: linux)?{_MACHINE_SUFFIX}",
        "hostname": (
            rf"hostname{_MACHINE_SUFFIX}|nome (?:deste|do meu|do) (?:computador|pc|notebook)"
        ),
        "cpu": (
            rf"(?:modelo (?:da |do )?)?(?:cpu|processador)"
            rf"(?: (?:eu tenho|tenho|{_MACHINE} tem))?{_MACHINE_SUFFIX}"
        ),
        "memory": (
            rf"{_RAM}(?: (?:total|livre|disponivel|instalada|usada|ocupada|em uso))?"
            rf"(?: (?:eu tenho|tenho|{_MACHINE} tem))?{_MACHINE_SUFFIX}"
            rf"|quant[oa] (?:de )?{_RAM}(?: livre| disponivel| total)?"
            rf"(?: (?:eu tenho|tenho|tem(?: {_MACHINE})?|{_MACHINE} tem))?{_MACHINE_SUFFIX}"
            rf"|quanto (?:eu )?(?:tenho|resta|sobrou) de {_RAM}"
            rf"|quant[oa] (?:de )?{_RAM} (?:ainda )?(?:resta|sobrou|esta em uso)"
            rf"|quant[oa] (?:de )?{_RAM} (?:{_MACHINE} esta|estou) usando"
            rf"|(?:uso|consumo) (?:de|da) {_RAM}{_MACHINE_SUFFIX}"
        ),
        "disk": (
            rf"(?:espaco (?:(?:disponivel|livre|usado)(?: (?:no|em) disco)?|(?:no|em) disco)|"
            rf"armazenamento(?: livre| disponivel)?|uso do disco){_MACHINE_SUFFIX}"
            r"|quanto (?:espaco(?: livre| disponivel)?(?: eu tenho| tenho| resta| sobrou)?"
            r"(?: (?:no|em) disco)?|de espaco(?: livre)? (?:eu tenho|tenho|resta))"
            r"|quanto (?:ainda )?(?:resta|sobrou|tem) de espaco (?:no|em) disco"
        ),
        "processes": (
            r"(?:quantos processos(?: estao)?(?: rodando| em execucao| ativos)?|"
            r"numero de processos(?: em execucao)?|processos (?:em execucao|ativos))"
        ),
        "network": (
            r"(?:estado|informacoes) da rede|"
            r"quantas interfaces(?: de rede)?(?: estao)? ativas|interfaces de rede ativas"
        ),
        "battery": (
            rf"(?:nivel (?:de carga )?da |carga da |estado da )?bateria{_MACHINE_SUFFIX}"
            r"|quanto (?:de bateria (?:eu tenho|tenho|resta)|resta de bateria)"
        ),
        "services": (
            r"(?:(?:existem|ha|tem) (?:(?:algum|alguns) )?)?"
            r"servicos?(?: do sistema)? (?:(?:em|com) falhas?|falhando|com erro)"
        ),
    }

    @classmethod
    def _topic(cls, request: str) -> str | None:
        if request == "ubuntu":
            return None
        query = re.sub(cls._QUERY_PREFIX, "", request, count=1)
        query = re.sub(r"^(?:a|o|as|os|um) ", "", query)
        for topic, pattern in cls._TOPICS.items():
            if re.fullmatch(pattern, query):
                return topic
        return None

    @staticmethod
    def _summary(facts: SystemFacts) -> str:
        lines = [
            "Computador: local",
            f"Sistema: {facts.operating_system}",
            f"Kernel: {facts.kernel}",
            f"Arquitetura: {facts.architecture}",
            f"Hostname: {facts.hostname}",
            f"CPU: {facts.cpu}",
        ]
        if facts.memory_mb is not None:
            lines.append(f"Memória: {facts.memory_mb / 1024:.1f} GiB")
        if facts.health.metrics is not None:
            metrics = facts.health.metrics
            lines.extend(
                (
                    f"Disco livre: {metrics.disk_free_gb:.1f} GiB",
                    f"Processos: {metrics.process_count}",
                    f"Interfaces de rede ativas: {metrics.active_network_interfaces}",
                )
            )
        if facts.battery_percent is not None:
            lines.append(f"Bateria: {facts.battery_percent:.0f}%")
        if facts.failed_services is not None:
            lines.append(f"Serviços em falha: {facts.failed_services}")
        return "\n".join(lines)
