from __future__ import annotations

import os
import time
from datetime import UTC, datetime

import pytest

from ubuntu_ai.agenda import AgendaService
from ubuntu_ai.agenda.repository import AgendaRepository


@pytest.fixture(autouse=True)
def local_timezone(monkeypatch):
    previous = os.environ.get("TZ")
    monkeypatch.setenv("TZ", "UTC")
    time.tzset()
    yield
    if previous is None:
        os.environ.pop("TZ", None)
    else:
        os.environ["TZ"] = previous
    time.tzset()


@pytest.fixture
def agenda(tmp_path):
    return AgendaService(
        AgendaRepository(tmp_path / "agenda.db"),
        now=lambda: datetime(2026, 9, 9, 8, tzinfo=UTC),
    )


def test_agenda_persists_unicode_and_orders_by_time(agenda):
    later = agenda.save("Reunião com João", "hoje", "15:00")
    earlier = agenda.save("Médico", "hoje", "09:00")
    reopened = AgendaService(AgendaRepository(agenda.repository.path), agenda._now)
    assert [item.id for item in reopened.entries("hoje")] == [earlier.id, later.id]
    assert reopened.entries("hoje")[1].title == "Reunião com João"
    assert agenda.repository.path.stat().st_mode & 0o777 == 0o600


def test_daily_range_excludes_next_midnight(agenda):
    agenda.save("Hoje", "hoje", "23:59")
    agenda.save("Amanhã", "amanhã", "00:00")
    assert [item.title for item in agenda.entries("hoje")] == ["Hoje"]
    assert [item.title for item in agenda.entries("amanhã")] == ["Amanhã"]


@pytest.mark.parametrize(("title", "day", "hour"), [
    ("", "hoje", "09:00"), ("x" * 201, "hoje", "09:00"),
    ("linha\nextra", "hoje", "09:00"), ("Teste", "31/02/2026", "09:00"),
    ("Teste", "hoje", "25:00"), ("Teste", "hoje", "09:99"),
    ("Teste", "hoje", "08:00"), ("Teste", "ontem", "09:00"),
])
def test_invalid_events_are_not_saved(agenda, title, day, hour):
    with pytest.raises(ValueError):
        agenda.save(title, day, hour)
    assert agenda.entries("hoje") == ()


def test_edit_conclude_cancel_and_reopen(agenda):
    item = agenda.save("Consulta", "hoje", "09:00")
    agenda.save("Consulta remarcada", "amanhã", "10:00", item.id)
    assert not agenda.entries("hoje")
    agenda.set_status(item.id, "completed")
    with pytest.raises(ValueError):
        agenda.save("Outra", "hoje", "11:00", item.id)
    agenda.set_status(item.id, "pending")
    agenda.set_status(item.id, "cancelled")
    assert agenda.entries("amanhã")[0].status == "cancelled"
    with pytest.raises(ValueError):
        agenda.set_status(999, "completed")


def test_due_notifications_survive_restart_and_are_acknowledged(agenda):
    item = agenda.save("Consulta", "hoje", "09:00")
    ignored = agenda.save("Cancelado", "hoje", "09:00")
    agenda.set_status(ignored.id, "cancelled")
    assert agenda.due() == ()
    late = AgendaService(AgendaRepository(agenda.repository.path),
                         now=lambda: datetime(2026, 9, 10, 8, tzinfo=UTC))
    due = late.due()
    assert [entry.id for entry in due] == [item.id]
    late.acknowledge(due)
    assert AgendaService(AgendaRepository(agenda.repository.path), late._now).due() == ()
    assert late.entries("09/09/2026")[0].status == "pending"


def test_acknowledgement_does_not_silence_concurrent_edit(agenda):
    item = agenda.save("Consulta", "hoje", "09:00")
    due = agenda.repository.due(datetime(2026, 9, 9, 9, tzinfo=UTC))
    agenda.save("Consulta", "hoje", "10:00", item.id)
    agenda.acknowledge(due)
    assert not agenda.entries("hoje")[0].notified


@pytest.mark.parametrize("phrase", [
    "agende Reunião amanhã às 14:30",
    "lembre-me de Reunião amanhã às 14:30",
    "Agende Reunião para 10/09/2026 as 14:30.",
])
def test_explicit_chat_creates_local_appointment(agenda, phrase):
    assert "salvo na agenda pessoal local" in agenda.respond(phrase)
    assert agenda.entries("amanhã")[0].title == "Reunião"


@pytest.mark.parametrize("phrase", [
    "agende uma reunião", "agende reunião todo dia às 14:00", "agende Reunião amanhã às 99:00",
])
def test_ambiguous_or_recurring_requests_do_not_create_events(agenda, phrase):
    assert "Agenda pessoal local" in agenda.respond(phrase)
    assert not agenda.entries("amanhã")


def test_queries_and_non_agenda_requests(agenda):
    assert "Nenhum compromisso" in agenda.respond("mostre minha agenda hoje")
    assert "DD/MM/AAAA" in agenda.respond("agenda 31/02/2026")
    assert agenda.respond("mostre meus agendamentos") is None
    assert agenda.respond("que dia é hoje?") is None


def test_title_is_plain_data(agenda):
    agenda.save("$(touch /tmp/nao-executar); 'DROP TABLE appointments'", "hoje", "09:00")
    assert len(agenda.entries("hoje")) == 1


def test_day_uses_local_timezone_instead_of_utc(agenda, monkeypatch):
    monkeypatch.setenv("TZ", "America/New_York")
    time.tzset()
    agenda._now = lambda: datetime(2026, 9, 10, 1, tzinfo=UTC)
    assert str(agenda.today()) == "2026-09-09"
    item = agenda.save("Consulta", "amanhã", "09:00")
    assert item.starts_at.astimezone(UTC).hour == 13
    assert len(agenda.entries("amanhã")) == 1


def test_nonexistent_dst_time_is_rejected(agenda, monkeypatch):
    monkeypatch.setenv("TZ", "America/New_York")
    time.tzset()
    agenda._now = lambda: datetime(2026, 3, 1, tzinfo=UTC)
    with pytest.raises(ValueError, match="não existe"):
        agenda.save("Consulta", "08/03/2026", "02:30")
