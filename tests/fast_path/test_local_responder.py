from datetime import datetime

import pytest

from ubuntu_ai.context import SystemHealthService, SystemMetrics
from ubuntu_ai.fast_path import InstalledSoftwareResponder, LocalResponder


@pytest.fixture
def responder() -> LocalResponder:
    return LocalResponder(lambda: datetime(2026, 8, 18, 21, 7))


@pytest.mark.parametrize(
    "phrase",
    [
        "que dia é hoje?",
        "bom dia, que dia é hoje?",
        "Olá! Qual a data de hoje, por favor?",
        "date",
        "data",
        "Qual a data de hoje?",
        "hoje é que dia",
        "mostre o dia e mês atuais",
        "informe o dia e o mês atual",
        "qual a data atual?",
    ],
)
def test_date_is_answered_locally(
    responder: LocalResponder,
    phrase: str,
) -> None:
    response = responder.respond(phrase)

    assert response is not None
    assert response.route == "local"
    assert response.text == "Hoje é terça-feira, 18 de agosto de 2026."


@pytest.mark.parametrize(
    "phrase",
    [
        "que mês estamos?",
        "qual é o mês atual?",
        "em que mes estamos?",
        "mês atual",
    ],
)
def test_current_month_is_answered_locally(
    responder: LocalResponder,
    phrase: str,
) -> None:
    response = responder.respond(phrase)

    assert response is not None
    assert response.route == "local"
    assert response.text == "Estamos em agosto de 2026."


@pytest.mark.parametrize(
    "phrase",
    [
        "que ano estamos?",
        "qual é o ano atual?",
        "mostre o ano atual",
    ],
)
def test_current_year_is_answered_locally(
    responder: LocalResponder,
    phrase: str,
) -> None:
    response = responder.respond(phrase)

    assert response is not None
    assert response.route == "local"
    assert response.text == "Estamos em 2026."


@pytest.mark.parametrize(
    "phrase",
    [
        "que horas são?",
        "hora atual",
        "HORÁRIO ATUAL",
        "mostre as horas",
        "informe o horário atual",
    ],
)
def test_time_is_answered_locally(
    responder: LocalResponder,
    phrase: str,
) -> None:
    response = responder.respond(phrase)

    assert response is not None
    assert response.text == "Agora são 21:07."


def test_help_is_answered_locally(responder: LocalResponder) -> None:
    response = responder.respond("help")

    assert response is not None
    assert "Informações do computador" in response.text
    assert "Comandos Linux" in response.text
    assert "confirmação" in response.text


def test_ubuntu_version_is_answered_locally(responder: LocalResponder) -> None:
    response = responder.respond("qual a versão do Ubuntu?")

    assert response is not None
    assert response.route == "local"
    assert "Sistema deste computador:" in response.text


def test_linux_command_help_is_answered_locally(responder: LocalResponder) -> None:
    response = responder.respond("explique o comando chmod")

    assert response is not None
    assert "chmod u+x script.sh" in response.text


def test_installed_programs_are_answered_locally() -> None:
    responder = LocalResponder(software=InstalledSoftwareResponder(lambda: (("firefox", "141.0"),)))

    response = responder.respond("quais programas tenho instalados?")

    assert response is not None
    assert "firefox" in response.text


def test_unknown_request_continues_to_planners(
    responder: LocalResponder,
) -> None:
    assert responder.respond("configure o nginx") is None


def test_system_health_is_answered_locally_without_ollama() -> None:
    sample = SystemMetrics(
        cpu_percent=12.0,
        memory_percent=45.0,
        memory_available_mb=3500,
        swap_percent=5.0,
        disk_percent=60.0,
        disk_free_gb=80.0,
        active_network_interfaces=2,
        process_count=140,
        uptime_seconds=3600,
    )
    responder = LocalResponder(
        health_service=SystemHealthService(lambda: sample),
    )

    response = responder.respond("como está este computador?")

    assert response is not None
    assert "saudável" in response.text
    assert "CPU: 12.0%" in response.text
    assert "RAM: 45.0%" in response.text


def test_slow_computer_uses_current_local_metrics() -> None:
    sample = SystemMetrics(
        cpu_percent=25.0,
        memory_percent=91.0,
        memory_available_mb=700,
        swap_percent=60.0,
        disk_percent=94.0,
        disk_free_gb=8.0,
        active_network_interfaces=2,
        process_count=220,
        uptime_seconds=7200,
    )
    responder = LocalResponder(
        health_service=SystemHealthService(lambda: sample),
    )

    response = responder.respond("Por que meu computador está lento?")

    assert response is not None
    assert response.route == "local"
    assert "Memória elevada: 91.0%" in response.text
    assert "Swap elevada: 60.0%" in response.text
    assert "Disco próximo da capacidade: 94.0%" in response.text
    assert "Processos em execução: 220" in response.text


def test_slow_computer_reports_when_metrics_are_healthy() -> None:
    sample = SystemMetrics(
        cpu_percent=12.0,
        memory_percent=45.0,
        memory_available_mb=4096,
        swap_percent=2.0,
        disk_percent=55.0,
        disk_free_gb=100.0,
        active_network_interfaces=2,
        process_count=130,
        uptime_seconds=3600,
    )
    responder = LocalResponder(
        health_service=SystemHealthService(lambda: sample),
    )

    response = responder.respond("Por que meu computador está lento?")

    assert response is not None
    assert "não indicam sobrecarga elevada" in response.text


@pytest.mark.parametrize("phrase", [
    "qual a data da independência do Brasil?",
    "agende um backup para a data de hoje",
    "date -s 2020-12-20",
])
def test_other_dates_are_not_replaced_with_today(responder, phrase):
    assert not responder._is_date_request(responder._normalize(phrase))


def test_clock_is_read_again_for_each_request():
    moments = iter([datetime(2026, 9, 9, 23, 59), datetime(2026, 9, 10, 0, 0)])
    responder = LocalResponder(lambda: next(moments))
    assert "9 de setembro" in responder.respond("date").text
    assert "10 de setembro" in responder.respond("bom dia, que dia é hoje?").text


@pytest.mark.parametrize("phrase", ["abrir manual", "como usar o assistente"])
def test_manual_is_available_offline(responder, phrase):
    response = responder.respond(phrase)
    assert response.route == "local"
    assert "Agenda, tarefas e automações" in response.text
    assert "Confirmações e permissões" in response.text
