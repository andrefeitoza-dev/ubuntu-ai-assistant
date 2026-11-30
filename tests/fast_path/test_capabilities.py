from importlib.resources import files

from ubuntu_ai.fast_path import CapabilityCatalog, LocalResponder
from ubuntu_ai.fast_path.query_text import normalize_query


def test_capability_catalog_exposes_all_main_areas() -> None:
    response = CapabilityCatalog().respond("o que voce pode fazer")

    assert response is not None
    assert "Informações do computador" in response
    assert "Comandos Linux" in response
    assert "Rede e SSH — Administração remota" in response
    assert "Automações" in response
    assert "Integração com VS Code" in response
    assert len(CapabilityCatalog().topics) == 20
    assert "Você pode perguntar:" in response
    assert "comandos por voz" in response
    assert "configuração da IA" in response
    assert "Em evolução:" not in response


def test_every_capability_area_has_a_short_subject_with_examples():
    catalog = CapabilityCatalog()
    assert {topic.code for topic in catalog.topics} == set(catalog._TOPIC_TERMS)
    for terms in catalog._TOPIC_TERMS.values():
        for term in terms:
            assert catalog.subject_examples(term)


def test_all_short_terms_printed_in_the_book_offer_options_in_the_local_responder():
    book = files("ubuntu_ai.fast_path").joinpath("livro-de-funcoes.md").read_text(encoding="utf-8")
    labels = [line for line in book.splitlines() if line.startswith("Termos para explorar: ")]
    assert len(labels) == book.count("\n## ")
    responder = LocalResponder()
    for label in labels:
        for term in label.split("`")[1::2]:
            examples = CapabilityCatalog.subject_examples(normalize_query(term))
            result = responder.respond(term)
            assert examples and result is not None, term
            assert all(f"• {example}" in result.text for example in examples), term


def test_book_terms_offer_requests_about_the_named_function():
    examples = {
        "bateria": "Quanto resta de bateria?",
        "cpu": "Qual processador eu tenho?",
        "data": "Qual a data de hoje?",
        "logs": "Mostre os logs do serviço Docker.",
        "pdf": "Localize arquivos PDF em Documentos.",
        "renomear": "Renomeie o arquivo orçamento.pdf para orçamento-novo.pdf.",
        "lembretes": "Como editar um compromisso?",
        "progresso": "Como acompanhar uma automação?",
        "audio": "Como ouvir as respostas?",
    }
    for term, example in examples.items():
        assert example in CapabilityCatalog.subject_examples(term)


def test_capability_catalog_accepts_natural_requests_for_question_examples() -> None:
    for request in (
        "o que eu posso perguntar",
        "quais perguntas posso fazer",
        "me de uma lista do que voce pode fazer",
        "me diga o que voce pode fazer",
        "me mostre o que posso perguntar",
        "quais sao suas capacidades",
    ):
        response = CapabilityCatalog().respond(request)

        assert response is not None
        assert "Você pode perguntar:" in response


def test_topic_help_returns_example() -> None:
    response = CapabilityCatalog().respond("ajuda sobre rede")

    assert response is not None
    assert response.startswith("Rede")
    assert "interfaces de rede" in response
    assert "Risco:" in response
    assert "Disponibilidade:" in response


def test_topic_can_be_selected_by_number() -> None:
    response = CapabilityCatalog().detail("04")

    assert response.startswith("Comandos Linux")
    assert "Explique o comando chmod" in response
