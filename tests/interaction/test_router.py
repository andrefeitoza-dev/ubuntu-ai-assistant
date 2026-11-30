import pytest

from ubuntu_ai.benchmark import BenchmarkService
from ubuntu_ai.context import SystemHealthService, SystemMetrics
from ubuntu_ai.fast_path import LocalResponder
from ubuntu_ai.interaction import InteractionRoute, InteractionRouter
from ubuntu_ai.planner.builtin import BuiltinPlanner, SafeFileOperationPlanner
from ubuntu_ai.version import get_version


class FakeLearningService:
    def __init__(self, approved: bool) -> None:
        self.approved = approved

    def approved_recommendations(self, request: str, *, limit: int):
        assert request
        assert limit == 1
        return (object(),) if self.approved else ()


@pytest.fixture
def router() -> InteractionRouter:
    return InteractionRouter()


@pytest.mark.parametrize(
    ("phrase", "expected"),
    [
        ("que dia é hoje?", InteractionRoute.LOCAL),
        ("bom dia, que dia é hoje?", InteractionRoute.LOCAL),
        ("date", InteractionRoute.LOCAL),
        ("abrir manual", InteractionRoute.LOCAL),
        ("livro de funções", InteractionRoute.LOCAL),
        ("que mês estamos?", InteractionRoute.LOCAL),
        ("mostre o dia e mês atuais", InteractionRoute.LOCAL),
        ("qual é o ano atual?", InteractionRoute.LOCAL),
        ("mostre as horas", InteractionRoute.LOCAL),
        ("como está este computador?", InteractionRoute.LOCAL),
        ("analise por que o disco está cheio", InteractionRoute.LOCAL),
        ("faça uma auditoria básica de segurança deste computador", InteractionRoute.LOCAL),
        ("qual a versão do Ubuntu?", InteractionRoute.LOCAL),
        ("qual é o kernel deste computador?", InteractionRoute.LOCAL),
        ("qual é o IP local deste computador?", InteractionRoute.LOCAL),
        ("qual é meu IP?", InteractionRoute.LOCAL),
        ("mostre meu endereço IP", InteractionRoute.LOCAL),
        ("informe o IP deste computador", InteractionRoute.LOCAL),
        ("quanto tenho de memória?", InteractionRoute.LOCAL),
        ("mostre os principais comandos Linux", InteractionRoute.LOCAL),
        ("explique o comando chmod", InteractionRoute.LOCAL),
        ("o que você pode fazer?", InteractionRoute.LOCAL),
        ("quem é você?", InteractionRoute.LOCAL),
        ("quais perguntas posso fazer?", InteractionRoute.LOCAL),
        ("quais programas tenho instalados?", InteractionRoute.LOCAL),
        ("qual a memória?", InteractionRoute.LOCAL),
        ("mostre os processos", InteractionRoute.ACTION),
        ("mostre a configuração desse computador", InteractionRoute.ACTION),
        ("mostre os discos e partições", InteractionRoute.ACTION),
        ("quais serviços estão ativos?", InteractionRoute.ACTION),
        ("existem serviços com falha?", InteractionRoute.LOCAL),
        ("mostre o gateway padrão", InteractionRoute.ACTION),
        ("mostre os arquivos ocultos", InteractionRoute.ACTION),
        ("encontre o arquivo pyproject.toml", InteractionRoute.ACTION),
        ("procure a pasta Downloads", InteractionRoute.ACTION),
        ("acesse o site ubuntu.com", InteractionRoute.ACTION),
        ("abra o Firefox", InteractionRoute.ACTION),
        ("instale o Docker", InteractionRoute.ACTION),
        ("faça uma limpeza segura de pacotes", InteractionRoute.ACTION),
        ("atualize os pacotes", InteractionRoute.ACTION),
        ("atualize os programas", InteractionRoute.ACTION),
        ("atualizações", InteractionRoute.LOCAL),
        ("Abra o Firefox.", InteractionRoute.ACTION),
        ("Como instalar o Firefox?", InteractionRoute.CHAT),
        ("execute as atualizações", InteractionRoute.ACTION),
        ("atualizar", InteractionRoute.ACTION),
        ("ative o firewall", InteractionRoute.ACTION),
        ("sudo apt update", InteractionRoute.ACTION),
        ("o que é memória RAM?", InteractionRoute.CHAT),
        ("como instalar Docker?", InteractionRoute.CHAT),
        ("qual é a capital de Portugal?", InteractionRoute.CHAT),
        ("escreva um resumo sobre Linux", InteractionRoute.CHAT),
    ],
)
def test_routes_requests(
    router: InteractionRouter,
    phrase: str,
    expected: InteractionRoute,
) -> None:
    assert router.route(phrase).route is expected


def test_firefox_topic_offers_choices_without_planning_an_action(router):
    decision = router.route("Oi, Firefox?")

    assert decision.route is InteractionRoute.LOCAL
    assert decision.response is not None
    assert "Abra o Firefox." in decision.response
    assert "Como instalar o Firefox?" in decision.response
    assert router.route("Sobre Firefox").response == decision.response
    assert router.route("A história do Firefox me interessa").route is InteractionRoute.CHAT


@pytest.mark.parametrize(
    ("phrase", "expected", "answer_fragment"),
    [
        ("Oi! Você poderia me dizer qual é meu IP, por gentileza?", "local", "IP local"),
        ("Boa tarde! Quanto de RAM tem meu PC?", "local", "RAM"),
        ("RAM livre", "local", "RAM"),
        ("Quanto de RAM ainda resta?", "local", "RAM disponível"),
        ("Quanto de RAM meu PC está usando?", "local", "RAM em uso"),
        ("Quanto ainda resta de espaço no disco?", "local", "Disco"),
        ("Espaço livre", "local", "GiB livres"),
        ("Versão do Ubuntu", "local", "Sistema deste computador"),
        ("Versão do assistente", "local", "Ubuntu AI Assistant"),
        ("Programas instalados", "local", "dpkg"),
        ("Arquivos PDF em Documentos", "action", None),
        ("Processos que mais usam RAM", "action", None),
        ("Me mostra o uso do disco", "local", "Disco"),
        ("Qual processador eu tenho?", "local", "Processador"),
        ("Quanto resta de bateria?", "local", "Bateria"),
        ("Quantos processos estão rodando?", "local", "processos"),
        ("Tem algum serviço com erro?", "local", "serviços"),
        ("Qual Ubuntu estou usando?", "local", "Sistema deste computador"),
        ("Status do SSH", "local", "SSH"),
        ("Qual Python está instalado?", "local", "Python"),
        ("Exiba os aplicativos instalados", "local", "dpkg"),
        ("Você pode me mostrar as horas?", "local", "Agora são"),
        ("Que ano é agora?", "local", "Estamos em"),
        ("Onde acho exemplos de pedidos?", "local", "Livro de funções"),
        ("O que posso pedir?", "local", "Livro de funções"),
        ("Consegue me explicar como funciona o systemd?", "local", "gerenciador"),
        ("Como usar o microfone?", "local", "microfone"),
        ("Por gentileza, poderia abrir a pasta Documentos?", "action", None),
        ("Oi, pode pesquisar pelo arquivo orçamento.pdf, por favor?", "action", None),
        ("Você poderia atualizar os pacotes, por gentileza?", "action", None),
        ("Cadê o arquivo orçamento.pdf?", "action", None),
        ("Pesquise pela pasta Projetos", "action", None),
        ("Procure o arquivo hostname", "action", None),
        ("Mostre os processos que mais usam RAM", "action", None),
        ("Apague o arquivo disco livre", "action", None),
        ("Onde fica Lisboa?", "chat", None),
        ("Pesquise sobre a história do Ubuntu", "chat", None),
        ("Você pode me explicar para que serve a memória RAM?", "chat", None),
        ("Qual foi o ano da primeira versão do Ubuntu?", "chat", None),
        ("Qual era a hora em Lisboa durante a final?", "chat", None),
    ],
)
def test_natural_variants_resolve_to_the_intended_route(
    phrase: str, expected: str, answer_fragment: str | None, tmp_path, monkeypatch,
) -> None:
    (tmp_path / "disco livre").touch()
    (tmp_path / "Documentos").mkdir()
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)
    health = SystemHealthService(lambda: SystemMetrics(12, 50, 4096, 0, 60, 80, 2, 140, 3600))
    router = InteractionRouter(local_responder=LocalResponder(health_service=health))
    decision = router.route(phrase)
    assert decision.route == expected
    if answer_fragment is not None:
        assert decision.response is not None
        assert answer_fragment.casefold() in decision.response.casefold()


@pytest.mark.parametrize(
    "phrase",
    ("crie um arquivo teste011",),
)
def test_common_file_changes_use_fast_action_route(router: InteractionRouter, phrase: str) -> None:
    assert router.route(phrase).route is InteractionRoute.ACTION


def test_remove_existing_folder_uses_fast_action_route(tmp_path) -> None:
    (tmp_path / "test02").mkdir()
    router = InteractionRouter(
        builtin_planner=BuiltinPlanner(file_operations=SafeFileOperationPlanner(home=tmp_path))
    )

    assert router.route("remova a pasta test02 da Home").route is InteractionRoute.ACTION


def test_exclude_file_inside_folder_uses_fast_action_route(tmp_path) -> None:
    folder = tmp_path / "TesteUbuntuAI"
    folder.mkdir()
    (folder / "notas.txt").touch()
    router = InteractionRouter(
        builtin_planner=BuiltinPlanner(file_operations=SafeFileOperationPlanner(home=tmp_path))
    )

    request = "exclua o arquivo notas.txt dentro da pasta TesteUbuntuAI"
    assert router.route(request).route is InteractionRoute.ACTION


def test_local_route_contains_response(router: InteractionRouter) -> None:
    decision = router.route("help")

    assert decision.route is InteractionRoute.LOCAL
    assert decision.response is not None


def test_identity_route_introduces_assistant_without_ollama(router: InteractionRouter) -> None:
    decision = router.route("Quem é você?")

    assert decision.route is InteractionRoute.LOCAL
    assert decision.response is not None
    assert decision.response.startswith("Eu sou o Ubuntu AI Assistant")


def test_empty_request_is_rejected(router: InteractionRouter) -> None:
    with pytest.raises(ValueError, match="Digite uma solicitação"):
        router.route("   ")


def test_approved_learning_can_route_unknown_phrase_to_safe_pipeline() -> None:
    router = InteractionRouter(
        learning_service=FakeLearningService(True),  # type: ignore[arg-type]
    )

    assert router.route("exibir os itens deste local").route is InteractionRoute.ACTION


def test_unapproved_learning_does_not_promote_unknown_phrase() -> None:
    router = InteractionRouter(
        learning_service=FakeLearningService(False),  # type: ignore[arg-type]
    )

    assert router.route("exibir os itens deste local").route is InteractionRoute.CHAT


def test_router_records_selected_route_latency() -> None:
    benchmark = BenchmarkService()
    router = InteractionRouter(benchmark_service=benchmark)

    decision = router.route("que dia é hoje?")

    assert decision.duration >= 0
    record = benchmark.report().records[0]
    assert record.operation == "interaction.route.local"
    assert record.success is True


def test_router_refuses_unsafe_file_search_without_action() -> None:
    decision = InteractionRouter().route("encontre o arquivo ../../etc/passwd")

    assert decision.route is InteractionRoute.LOCAL
    assert decision.response is not None
    assert "não executada" in decision.response
    assert "sem caminhos" in decision.response


def test_router_explains_ambiguous_email_without_execution() -> None:
    decision = InteractionRouter().route("abra meu email")

    assert decision.route is InteractionRoute.LOCAL
    assert decision.response is not None
    assert "ambíguo" in decision.response


def test_router_refuses_unsafe_url_without_execution() -> None:
    decision = InteractionRouter().route("abra javascript:alert(1)")

    assert decision.route is InteractionRoute.LOCAL
    assert decision.response is not None
    assert "Site não aberto" in decision.response
    assert "HTTP ou HTTPS" in decision.response


@pytest.mark.parametrize(
    "phrase",
    (
        "Abra o Firefox.",
        "Abra as configurações de rede.",
        "Abra o VS Code.",
    ),
)
def test_catalog_desktop_app_examples_route_to_safe_action(
    phrase: str,
) -> None:
    decision = InteractionRouter().route(phrase)

    assert decision.route is InteractionRoute.ACTION
    assert decision.response is None


@pytest.mark.parametrize(
    "phrase",
    (
        "Qual a versão do assistente?",
        "Qual é a versão do assistente?",
        "Qual a versão do Ubuntu AI?",
        "Que versão do Ubuntu AI está instalada?",
    ),
)
def test_assistant_version_variations_stay_on_local_route(
    phrase: str,
) -> None:
    decision = InteractionRouter().route(phrase)

    assert decision.route is InteractionRoute.LOCAL
    assert decision.response is not None
    assert f"Ubuntu AI Assistant: versão {get_version()}" in decision.response


@pytest.mark.parametrize(
    "phrase",
    (
        "Abra a Calculadora.",
        "Abra o LibreOffice.",
        "Abra o Terminal.",
        "Abra o GitHub no Firefox.",
        "Abra https://ubuntu.com.",
        "Abra minha pasta Downloads.",
    ),
)
def test_v22_natural_open_actions_use_safe_route(
    phrase: str,
    tmp_path,
    monkeypatch,
) -> None:
    (tmp_path / "Downloads").mkdir()
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)

    decision = InteractionRouter().route(phrase)

    assert decision.route is InteractionRoute.ACTION
    assert decision.response is None
