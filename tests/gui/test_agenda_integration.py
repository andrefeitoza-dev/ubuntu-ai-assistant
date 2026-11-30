from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock

from ubuntu_ai.agenda import AgendaService
from ubuntu_ai.agenda.repository import AgendaRepository
from ubuntu_ai.gui.agenda_controller import AgendaControllerMixin
from ubuntu_ai.gui.backend import GUIBackend
from ubuntu_ai.gui.manual_window import manual_sections
from ubuntu_ai.gui.panel_controller import PanelControllerMixin
from ubuntu_ai.interaction import InteractionRoute


def test_gui_agenda_bypasses_model_and_executors_even_with_remote_selected(tmp_path):
    backend = GUIBackend.__new__(GUIBackend)
    backend._selected_target = "remote"
    backend._agenda = Mock()
    backend._router = Mock(side_effect=AssertionError("Agenda must not use model routing"))
    options = backend.route("agenda")
    assert "Minha agenda amanhã." in options.response
    assert "Agende Consulta amanhã" in options.response
    backend._agenda.respond.assert_not_called()
    backend._agenda = AgendaService(AgendaRepository(tmp_path / "agenda.db"),
                                    now=lambda: datetime(2026, 9, 9, 8, tzinfo=UTC))
    result = backend.route("agende Consulta amanhã às 14:30")
    assert result.route == InteractionRoute.LOCAL
    assert "agenda pessoal local" in result.response
    assert "Consulta" in backend.route("minha agenda amanhã").response
    added = backend.route("Oi, pode marcar Revisão amanhã às 15:00, por favor?")
    assert "compromisso" in added.response.lower()
    assert "Revisão" in backend.route("Pode listar meus compromissos de amanhã?").response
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
    assert next(iter(sections)) == "O que posso pedir?"
    assert "Quanto de RAM ainda resta?" in sections["Computador, memória e disco"]
    assert "Agende Consulta amanhã" in sections["Agenda, contexto e atalhos"]


def test_daily_summary_uses_local_data_even_with_remote_selected(tmp_path, monkeypatch):
    backend = GUIBackend.__new__(GUIBackend)
    backend._selected_target = "remote"
    backend._agenda = AgendaService(AgendaRepository(tmp_path / "agenda.db"))
    backend._router = Mock(side_effect=AssertionError("Summary must stay local"))
    monkeypatch.setattr(backend, "available_updates", lambda: "2 atualizações\n• pacote")
    monkeypatch.setattr(
        "ubuntu_ai.gui.backend.CareDiagnosticResponder.respond",
        lambda *_: "RAM e disco",
    )
    controller = PanelControllerMixin()
    controller._backend = backend
    controller._begin_operation = Mock(return_value=5)
    controller._post_to_ui = Mock()

    class ImmediateThread:
        def __init__(self, *, target, args, daemon):
            assert daemon
            self.target = target
            self.args = args

        def start(self):
            self.target(*self.args)

    monkeypatch.setattr("ubuntu_ai.gui.panel_controller.threading.Thread", ImmediateThread)

    assert not controller._start_daily_summary_if_requested("resumo de amanhã")
    assert backend.is_daily_summary_request("Boa tarde, pode mostrar o resumo de hoje?")
    assert controller._start_daily_summary_if_requested("Mostre o resumo de hoje!")
    deliver, operation, response = controller._post_to_ui.call_args.args
    assert deliver == controller._deliver_update_query
    assert operation == 5
    assert "computador local" in response
    assert "Nenhum compromisso" in response
    assert "RAM e disco" in response
    assert "2 atualizações" in response
    assert "• pacote" not in response
    backend._router.assert_not_called()
