from types import SimpleNamespace

from ubuntu_ai.context import SystemHealthService, SystemMetrics
from ubuntu_ai.execution.mode import execution_mode
from ubuntu_ai.execution.permissions import capability_permissions
from ubuntu_ai.fast_path import InstalledSoftwareResponder, LocalResponder
from ubuntu_ai.gui.backend import GUIBackend
from ubuntu_ai.gui.conversation_context import ReadOnlyConversationContext
from ubuntu_ai.gui.learned_queries import LearnedQueries
from ubuntu_ai.interaction import InteractionDecision, InteractionRoute, InteractionRouter
from ubuntu_ai.memory.topic_aliases import TopicAliases


def test_repeats_only_last_read_only_query_on_same_target() -> None:
    context = ReadOnlyConversationContext()
    context.remember("quanto espaço livre tenho?", target="local")

    resolution = context.resolve("Repita essa consulta.", target="local")

    assert resolution.request == "quanto espaço livre tenho?"
    assert resolution.message is None


def test_does_not_carry_context_between_computers() -> None:
    context = ReadOnlyConversationContext()
    context.remember("qual a versão do Ubuntu?", target="local")

    resolution = context.resolve("mostre novamente", target="servidor")

    assert resolution.request is None
    assert "destino mudou" in resolution.message


def test_refuses_ambiguous_action_reference() -> None:
    resolution = ReadOnlyConversationContext().resolve("Abra o primeiro.", target="local")

    assert resolution.request is None
    assert "referência ambígua" in resolution.message


def test_explains_when_there_is_no_previous_query() -> None:
    resolution = ReadOnlyConversationContext().resolve("consulte novamente", target="local")

    assert resolution.request is None
    assert "Não há uma consulta" in resolution.message


def test_backend_routes_repeated_local_query_without_turning_it_into_action() -> None:
    calls: list[str] = []
    backend = GUIBackend.__new__(GUIBackend)
    backend._selected_target = "local"
    backend._conversation_context = ReadOnlyConversationContext()
    backend._router = SimpleNamespace(
        route=lambda request: (
            calls.append(request) or InteractionDecision(InteractionRoute.LOCAL, "resposta segura")
        )
    )

    backend.route("que dia é hoje?")
    repeated = backend.route("repita essa consulta")

    assert calls == ["que dia é hoje?", "que dia é hoje?"]
    assert repeated.route is InteractionRoute.LOCAL


def test_backend_controls_and_reports_global_simulation() -> None:
    backend = GUIBackend.__new__(GUIBackend)
    backend._selected_target = "local"
    backend._conversation_context = ReadOnlyConversationContext()
    execution_mode.set_simulation(False)
    try:
        enabled = backend.route("Ative o modo de simulação.")
        status = backend.route("Mostre o modo de execução.")
        disabled = backend.route("Desative o modo de simulação.")

        assert "ativado" in enabled.response
        assert "ativado" in status.response
        assert "desativado" in disabled.response
        assert execution_mode.simulation is False
    finally:
        execution_mode.set_simulation(False)


def test_backend_manages_additional_capability_permissions() -> None:
    backend = GUIBackend.__new__(GUIBackend)
    backend._selected_target = "local"
    backend._conversation_context = ReadOnlyConversationContext()
    capability_permissions.set_allowed("desktop", allowed=True)
    try:
        blocked = backend.route("Bloqueie aplicativos.")
        status = backend.route("Mostre as permissões do assistente.")
        allowed = backend.route("Permita aplicativos.")

        assert "desativada" in blocked.response
        assert "desktop" in status.response
        assert "reativada" in allowed.response
        assert "desktop" not in capability_permissions.denied
    finally:
        capability_permissions.set_allowed("desktop", allowed=True)


def _backend_with_aliases(path, target="local"):
    backend = GUIBackend.__new__(GUIBackend)
    backend._selected_target = target
    backend._conversation_context = ReadOnlyConversationContext()
    backend._learned_queries = LearnedQueries(TopicAliases(path))
    health = SystemHealthService(lambda: SystemMetrics(12, 50, 4096, 0, 60, 80, 2, 140, 3600))
    backend._router = InteractionRouter(local_responder=LocalResponder(health_service=health))
    return backend


def test_single_word_followup_refines_last_local_topic(tmp_path):
    backend = _backend_with_aliases(tmp_path / "aliases.db")
    backend.route("quanto de ram tenho?")
    available = backend.route("Livre?")
    assert available.response == "Memória RAM disponível: 4.0 GiB."

    used = backend.route("E em uso?")
    assert "Memória RAM em uso" in used.response
    assert "Memória RAM disponível" in backend.route("E a RAM livre?").response
    assert "GiB no total" in backend.route("E a RAM?").response

    disk = backend.route("E o disco?")
    assert "80.0 GiB livres" in disk.response

    backend._selected_target = "servidor"
    blocked = backend.route("E livre?")
    assert "destino mudou" in blocked.response


def test_inventory_phrase_in_chat_runs_the_query_without_an_extra_turn(tmp_path):
    backend = _backend_with_aliases(tmp_path / "aliases.db")
    software = InstalledSoftwareResponder(lambda: (("firefox", "1.0"),))
    backend._router = InteractionRouter(local_responder=LocalResponder(software=software))

    assert "O que você gostaria de fazer?" in backend.route("programas").response
    full = backend.route("Mostre os programas instalados.")
    for request in ("Programas instalados", "programa instalado?"):
        short = backend.route(request)
        assert short.route == full.route == InteractionRoute.LOCAL
        assert short.response == full.response
        assert "firefox — 1.0" in short.response


def test_teaches_and_forgets_persistent_read_only_alias(tmp_path):
    path = tmp_path / "aliases.db"
    first = _backend_with_aliases(path)
    assert "salvo" in first.route("Aprenda atalho capacidade = espaço livre no disco").response
    assert path.stat().st_mode & 0o777 == 0o600

    second = _backend_with_aliases(path)
    answer = second.route("Capacidade?")
    assert answer.route == InteractionRoute.LOCAL
    assert "80.0 GiB livres" in answer.response
    assert second.route("Por que a capacidade é importante?").route == InteractionRoute.CHAT
    remote = _backend_with_aliases(path, "servidor")
    assert remote.route("Capacidade?").route == InteractionRoute.CHAT

    assert "apagado" in second.route("Esqueça atalho capacidade").response
    assert _backend_with_aliases(path).route("Capacidade?").route == InteractionRoute.CHAT


def test_learning_rejects_actions_without_creating_a_database(tmp_path):
    path = tmp_path / "aliases.db"
    backend = _backend_with_aliases(path)
    decision = backend.route("Aprenda atalho papel = apague o arquivo versões.txt")

    assert "consulta conhecida" in decision.response
    assert not path.exists()
    assert backend.route("Papel").route == InteractionRoute.CHAT

    conflict = backend.route("Aprenda atalho data = espaço livre no disco")
    assert "já é uma consulta reconhecida" in conflict.response
    assert not path.exists()
