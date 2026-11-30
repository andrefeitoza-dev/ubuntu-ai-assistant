"""Manual básico distribuído com o aplicativo e disponível sem rede ou IA."""

from importlib.resources import files


def function_book_sections() -> tuple[tuple[str, str], ...]:
    text = files(__package__).joinpath("livro-de-funcoes.md").read_text(encoding="utf-8")
    sections = []
    for chapter in ("\n" + text).split("\n## ")[1:]:
        title, _, body = chapter.partition("\n")
        sections.append((title, body.replace("**", "").replace("`", "").strip()))
    return tuple(sections)


MANUAL = """Manual básico — Ubuntu AI Assistant

Primeiros passos
Escreva um pedido no campo inferior e clique em Enviar. No menu superior,
Computador seleciona o destino; confira o destino antes de uma ação remota.
Recursos e ajuda apresenta categorias e exemplos. Cuidados oferece consultas
sobre desempenho, disco, atualizações e segurança. Agentes e progresso mostra
as tarefas e os controles disponíveis para acompanhar sua execução.
Agenda diária abre os compromissos pessoais. Em Recursos e ajuda → Abrir manual,
selecione um assunto à esquerda; use as setas para navegar e Esc para fechar.
O manual está incluído no aplicativo e funciona sem internet e sem modelo de IA.

Consultas locais
Experimente: “que dia é hoje?”, “que horas são?”, “como está este computador?”,
“quais programas tenho instalados?” e “quais atualizações estão disponíveis?”.
Data e hora vêm do relógio configurado no Ubuntu. Se o relógio do sistema
estiver errado, confira Data e hora nas Configurações do Ubuntu.

Depois de perguntar “quanta RAM tenho?”, escreva “livre?” para consultar a
memória disponível ou “e o disco?” para trocar de assunto. Para guardar uma
palavra entre sessões, escreva “aprenda atalho capacidade = espaço livre no disco”.
Depois digite “capacidade” para consultar o dado atual deste computador. Para apagar
o atalho, escreva “esqueça atalho capacidade”.

Arquivos e aplicativos
Descreva o arquivo, a pasta ou o aplicativo desejado. Antes de mover, excluir,
instalar ou alterar algo, confira o plano, os caminhos e o computador de destino.
Exemplo de consulta: “explique o comando chmod”. A organização avançada de
arquivos e as integrações com aplicativos continuam em desenvolvimento.

Agenda diária
Abra Agenda diária no menu superior. A lista inicia no dia atual do Ubuntu.

Em Cuidados → Central diária, ou pelo chat com “resumo de hoje”, consulte os
compromissos de hoje, o estado deste computador e as atualizações indicadas pelo
cache local do APT. O resumo usa este computador mesmo com um destino SSH selecionado.
Use Dia anterior, Próximo dia ou Hoje; também pode digitar DD/MM/AAAA e clicar
em Mostrar. Os compromissos aparecem por horário, com seu número e estado.
Para criar, clique em Novo, preencha título, data e hora e clique em Salvar
compromisso. A data aceita DD/MM/AAAA, hoje ou amanhã; a hora usa HH:MM (24 horas).
O título pode ter até 200 caracteres. Informe um horário futuro.
Exemplo: título “Consulta”, data “amanhã”, hora “14:30”.
A agenda é pessoal e fica neste computador mesmo se um destino SSH estiver
selecionado. Seus compromissos não são enviados à IA ou a calendários externos.

Agenda pelo chat
No chat da interface gráfica, escreva “minha agenda hoje”, “minha agenda amanhã”
ou “minha agenda 25/12/2026”. Para registrar um lembrete, use:
• “agende Consulta amanhã às 14:30”
• “lembre-me de Telefonar hoje às 18:00”
• “agende Reunião para 25/12/2026 às 09:00”.
O assistente confirma o número, o título e o horário salvo. Pedidos sem data ou
hora recebem instruções; não criam registros. O texto do compromisso é apenas
um lembrete: “agende atualizar o Ubuntu amanhã às 10:00” não executa atualizações.
Nesta etapa, use a janela da agenda para editar, concluir ou cancelar.

Editar e concluir
Selecione um compromisso e clique em Editar (ou pressione Enter na lista).
Confira o número mostrado no formulário, altere os campos e salve. Para criar
outro compromisso, clique em Novo. Concluir mantém o registro como concluído.
Cancelar compromisso mantém o registro como cancelado e impede seu aviso.
Reabrir recupera um compromisso concluído ou cancelado. Se já venceu, ele volta
a gerar um lembrete; edite o horário para reagendá-lo para o futuro.

Lembretes e privacidade
Os avisos aparecem na conversa do assistente, no horário do compromisso,
com uma verificação a cada 30 segundos. O aplicativo precisa estar aberto.
Fechar o aplicativo ou suspender o computador interrompe essa verificação;
ao reabrir ou retomar, lembretes vencidos ainda não exibidos são apresentados.
Um aviso exibido fica registrado para evitar repetição ao reiniciar. Isso não
conclui o compromisso: use Concluir na agenda. Compromissos cancelados ou
concluídos não geram avisos. A lista continua acessível após o aviso.
Data e hora usam o fuso do Ubuntu; ao mudar de fuso, o instante do compromisso
é preservado e seu horário de exibição é convertido para o novo fuso.
Os dados ficam em ~/.ubuntu_ai/agenda.db, com acesso restrito ao seu usuário.
Não há sincronização online, repetição automática, alerta sonoro nem serviço de
lembretes com o aplicativo fechado nesta etapa.

Agenda, tarefas e automações
Consulte “mostre meus agendamentos”, “quais tarefas estão em execução?” e
“mostre minhas automações” para acompanhar tarefas do assistente.
Agendamentos de automação e compromissos pessoais possuem registros separados.
Use Agentes e progresso para acompanhar tarefas e os controles de pausa,
retomada e cancelamento. Não presuma que fechar o aplicativo mantém tarefas
executando em segundo plano. Rotinas recorrentes continuam em desenvolvimento.

IA e instalação
Instale o pacote Debian e abra Ubuntu AI Assistant pelo menu de aplicativos.
O configurador gráfico auxilia na preparação do Ollama e dos modelos locais.
Selecione um modelo instalado e teste antes de ativar. Consultas locais simples
não precisam do Ollama; perguntas abertas dependem de um modelo disponível.
Provedores externos com chaves de API ainda estão no roteiro de desenvolvimento.

Voz
Use o botão de microfone para falar e o controle de áudio para leitura das
respostas. Configure o modelo português no configurador gráfico: seu download
precisa de internet; o reconhecimento preparado funciona localmente. Confira
as permissões do microfone e o dispositivo de entrada se não houver captura.

Confirmações e permissões
Leia a prévia e o nível de risco antes de confirmar uma alteração. Ações
administrativas podem exigir autenticação do Ubuntu por pkexec ou sudo.
Não envie senhas no chat. Cancelar interrompe cooperativamente a tarefa;
isso não desfaz etapas que já terminaram. Confira o resultado e consulte
“mostre o histórico de ações” para acompanhar a auditoria.

Solução de problemas
Para lentidão, pergunte “por que meu computador está lento?”. Para falhas de IA,
confira o Ollama e o modelo selecionado no configurador. Para atualizações,
o painel Cuidados consulta o cache do APT; a lista depende de sua atualização.
Se um compromisso não aparecer, confira o dia selecionado e clique em Mostrar.
Se o horário estiver errado, confira o fuso e o relógio nas Configurações do Ubuntu.
Se não conseguir salvar, verifique título, data futura e hora no formato HH:MM.
Um aviso de falha ao acessar a agenda indica que os dados locais não puderam ser
lidos ou gravados; tente novamente e confira o espaço disponível no computador.
A Central diária inteligente e diagnósticos mais completos são próximos passos.
"""


def manual_response(normalized: str) -> str | None:
    if normalized in {
        "livro de funcoes", "mostre o livro de funcoes", "abrir livro de funcoes",
        "o que posso pedir", "exemplos de pedidos", "onde acho exemplos de pedidos",
    }:
        chapters = "\n".join(f"• {title}" for title, _body in function_book_sections())
        return (
            "Livro de funções do Ubuntu AI Assistant\n\n"
            "Abra Recursos e ajuda → Abrir manual para ver o livro e os exemplos.\n\n"
            + chapters
        )
    if normalized == "como editar um compromisso":
        return (
            "Abra Agenda diária, selecione a data e o compromisso, e clique em Editar. "
            "Você também pode concluir, cancelar ou reabrir o compromisso nessa janela."
        )
    if normalized == "como acompanhar uma automacao":
        return (
            "Abra Agentes e progresso para ver o estado da tarefa e os controles disponíveis "
            "para pausar, retomar ou cancelar."
        )
    if normalized in {
        "como usar a voz", "como usar o microfone", "como falar com o assistente",
        "como ouvir as respostas", "como ativar a leitura em voz alta",
    }:
        return (
            "Use o botão de microfone para ditar um pedido e o controle de áudio para "
            "ouvir as respostas. Se precisar preparar a voz em português, abra o "
            "configurador do Ubuntu AI Assistant."
        )
    if normalized in {
        "manual", "abrir manual", "abra o manual", "mostre o manual",
        "manual do usuario", "como usar o assistente",
    }:
        return MANUAL
    return None
