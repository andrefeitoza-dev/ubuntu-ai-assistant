from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock

from ubuntu_ai.agenda import AgendaService
from ubuntu_ai.agenda.repository import AgendaRepository
from ubuntu_ai.gui.agenda_controller import AgendaControllerMixin
from ubuntu_ai.gui.backend import GUIBackend
from ubuntu_ai.gui.manual_window import manual_sections
from ubuntu_ai.interaction import InteractionRoute


def test_gui_agenda_bypasses_model_and_executors_even_with_remote_selected(tmp_path):
    backend = GUIBackend.__new__(GUIBackend)
    backend._selected_target = "remote"
    backend._agenda = AgendaService(AgendaRepository(tmp_path / "agenda.db"),
                                    now=lambda: datetime(2026, 9, 9, 8, tzinfo=UTC))
    backend._router = Mock(side_effect=AssertionError("Agenda must not use model routing"))
    result = backend.route("agende Consulta amanhã às 14:30")
    assert result.route == InteractionRoute.LOCAL
    assert "agenda pessoal local" in result.response
    assert "Consulta" in backend.route("minha agenda amanhã").response
    backend._router.route.assert_not_called()


def test_reminders_are_acknowledged_only_after_delivery():
    agenda = Mock()
    calls = []
    agenda.acknowledge.side_effect = lambda items: calls.append("ack")
    controller = AgendaControllerMixin()
    controller.root = Mock()
    controller._backend = SimpleNamespace(agenda=agenda)
    controller._add_system_message = lambda *args, **kwargs: calls.append("display")
    entries = (SimpleNamespace(id=1, title="Consulta", starts_at=datetime.now(UTC)),)
    controller._deliver_agenda(entries)
    assert calls == ["display", "ack"]
    controller.root.after.assert_called_once_with(30_000, controller._poll_agenda)


def test_unavailable_agenda_retries_without_flooding_chat():
    controller = AgendaControllerMixin()
    controller.root = Mock()
    controller._add_system_message = Mock()
    controller._deliver_agenda(None)
    controller._deliver_agenda(None)
    assert controller._add_system_message.call_count == 1
    assert controller.root.after.call_count == 2


def test_manual_topics_have_content_and_include_agenda_limits():
    sections = dict(manual_sections())
    assert "Agenda diária" in sections
    assert "30 segundos" in sections["Lembretes e privacidade"]
    assert "aplicativo fechado" in sections["Lembretes e privacidade"]
    assert all(title and body for title, body in sections.items())
