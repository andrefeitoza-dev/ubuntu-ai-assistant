# Ubuntu AI Assistant — Development Checkpoint

> Última atualização: 2026-08-30

## Estado atual

- Última versão estável: `2.0.2`;
- Branch de desenvolvimento: `develop/v2.1`;
- Commit-base: `1ec6df8`;
- CI e Release da `v2.0.2`: aprovados;
- Artefatos da `v2.0.2`: publicados e verificados;
- Ciclo atual: `v2.1 — Qualidade arquitetural e manutenção`.

## Objetivo da v2.1

Reduzir dívida técnica e fortalecer a manutenção da plataforma sem alterar
comportamento, políticas de segurança ou compatibilidade da versão estável.

## Incremento atual

### V2.1-P1 — Contratos e dependências acíclicas

- separar contratos de contexto do pacote `agent`;
- eliminar a dependência `context -> agent`;
- separar `PlanningProfile` do pacote `planner`;
- eliminar a dependência `decision -> planner`;
- preservar os caminhos públicos anteriores;
- impedir regressões com verificações automatizadas.

## Linha de base

- 887 testes aprovados após o V2.1-P1;
- Ruff aprovado;
- verificações arquiteturais aprovadas;
- ciclos de alto nível reduzidos de um para zero;
- maior arquivo: `src/ubuntu_ai/gui/app.py`, com 2.213 linhas.

## Resultado do V2.1-P1

- contratos de contexto extraídos para área neutra;
- dependências `context -> agent` e `decision -> planner` removidas;
- imports públicos anteriores preservados por fachadas;
- regras arquiteturais automatizadas;
- 887 testes aprovados;
- zero ciclos entre pacotes de alto nível.

## Resultado do V2.1-P2-R1

- funções puras extraídas para `gui/presentation.py`;
- métodos anteriores preservados como fachadas;
- 50 testes específicos aprovados;
- suíte completa com 911 testes aprovados;
- `gui/app.py` reduzido de 2.213 para 2.151 linhas;
- comportamento visual e contratos do backend preservados;
- zero ciclos entre pacotes de alto nível.

## Resultado do V2.1-P2-R2

- tokens visuais centralizados em `gui/theme.py`;
- construção do painel extraída para `gui/capabilities_panel.py`;
- 57 testes específicos aprovados;
- suíte completa com 911 testes aprovados;
- `gui/app.py` reduzido de 2.151 para 2.065 linhas;
- redução acumulada de 2.213 para 2.065 linhas;
- zero ciclos entre pacotes de alto nível;
- layout, callbacks e backend preservados.

## Resultado do V2.1-P2-R3

- painel visual extraído para `gui/automation_panel.py`;
- apresentação de tarefas e métricas extraída;
- consultas e controles preservados no coordenador;
- 31 testes específicos aprovados;
- suíte completa com 913 testes aprovados;
- `gui/app.py` reduzido de 2.065 para 1.995 linhas;
- redução acumulada de 2.213 para 1.995 linhas;
- zero ciclos entre pacotes de alto nível.

## Resultado do V2.1-P2-R4

- controles visuais extraídos para `gui/remote_controls.py`;
- destino selecionado permanece sempre visível;
- cadastro, seleção e diagnóstico preservados no coordenador;
- validações e segurança preservadas no backend remoto;
- 35 testes específicos aprovados;
- suíte completa com 915 testes aprovados;
- `gui/app.py` reduzido de 1.995 para 1.942 linhas;
- redução acumulada de 2.213 para 1.942 linhas;
- zero ciclos entre pacotes de alto nível.

## Último incremento concluído

### V2.1-P2-R5 — Cartões de plano e execução

- construção visual delegada a `gui/execution_cards.py`;
- confirmação, cancelamento e coordenação preservados em `UbuntuAIApp`;
- contrato público das constantes do tema preservado;
- testes específicos e suíte completa aprovados;
- auditoria arquitetural permaneceu com zero ciclos;
- `gui/app.py` reduzido para 1.614 linhas.

## Último incremento concluído

### V2.1-P2-R6 — Estrutura visual e conversa

- estrutura principal delegada a `gui/interface.py`;
- conversa e boas-vindas delegadas a `gui/conversation_view.py`;
- apresentação do estado ocupado isolada;
- backend e coordenação preservados em `UbuntuAIApp`;
- contratos tipográficos preservados;
- suíte completa e arquitetura aprovadas.

## Pacote atual

### V2.1-P3-R1 — CI moderno e proteção arquitetural

- atualizar actions para runtimes Node.js 24;
- preservar checkout, uv, testes, artefatos e provenance;
- impedir que `gui/app.py` ultrapasse 1.400 linhas;
- verificar automaticamente os componentes visuais obrigatórios;
- executar testes, documentação e arquitetura antes da publicação.

## Validação remota concluída

- CI aprovado no commit `e4d8572`;
- CodeQL aprovado no commit `e4d8572`;
- actions Node.js 24 confirmadas no GitHub;
- proteção arquitetural da GUI ativa.

## Pacote atual

### V2.1-P4-R1 — Matriz de homologação

- 20 recursos catalogados;
- 39 perguntas anunciadas identificadas;
- 8 casos negativos complementares definidos;
- 47 casos aguardando execução funcional;
- matriz protegida contra divergência pelo CI.

## Próxima etapa

Executar os casos pela interface, registrar evidências e corrigir qualquer
diferença entre o comportamento observado e o recurso anunciado.

## V2.1-P4-R5 — Consultas e coordenação operacional

- H16, H20, H27–H32, H35 e H36 alinhados às APIs reais;
- consultas de tarefas, agendamentos, perfis e plugins executadas localmente;
- diagnóstico SSH e cancelamento mantidos sob seleção explícita na GUI;
- rede e armazenamento integrados ao planejamento multiagente;
- consulta ao APT limitada ao cache local e sem alterações;
- recorrência semanal retirada dos exemplos até possuir implementação completa;
- arquitetura permanece sem ciclos;
- evidência: `docs/releases/v2.1-p4-r5-operational-queries-validation.md`.

## V2.1-P4-R6 — Entrega assíncrona e ações anunciadas

- fila segura criada entre workers e a thread principal do Tkinter;
- chamadas diretas `root.after(0, ...)` removidas dos workers;
- entrega corrigida para ações, chat, SSH, multiagente e confirmação;
- H09, H10, H11 e H18 receberam planos determinísticos corretos;
- variações naturais mantêm rota segura e independente do Ollama;
- homologação visual confirmou cartões, resultados e retorno ao estado Pronto;
- evidência: `docs/releases/v2.1-p4-r6-thread-delivery-actions-validation.md`.

## V2.1-P4-R7 — Homologação funcional local

- 38 casos anunciados aprovados pela GUI;
- 6 casos negativos complementares aprovados;
- 44 aprovações, nenhuma falha e três pendências SSH;
- Ollama, automação, confirmação, cancelamento e bloqueio crítico validados;
- resultados persistidos separadamente do catálogo;
- `capability_matrix.py --write` preserva resultados e evidências;
- evidência: `docs/releases/v2.1-p4-r7-local-homologation-validation.md`.

## Próxima evolução — Ações naturais seguras

A v2.2.0 deverá ampliar o assistente de consultas para operação cotidiana do
Ubuntu por linguagem natural, incluindo aplicativos instalados, sites e pastas
XDG. A execução continuará subordinada à política de risco, confirmação,
bloqueios críticos e auditoria.

Especificação: `docs/natural-actions-roadmap.md`.

## Candidata v2.1.0

- metadados promovidos de `2.0.2` para `2.1.0`;
- changelog e notas da release preparados;
- roadmap histórico corrigido para o estado atual;
- 44 de 47 casos homologados, sem falhas;
- H16, N07 e N08 aguardam um segundo computador SSH;
- próxima etapa: suíte, build, auditoria e instalação;
- nenhuma tag deve ser criada antes da validação final.

## RC2 instalada e homologada

- 992 testes aprovados;
- quatro artefatos construídos e auditados;
- atualização real de 2.0.2 para 2.1.0 aprovada;
- RC2 reinstalada após correção das consultas de versão;
- homologação visual e preservação do histórico aprovadas;
- próxima etapa: commit da candidata e validação pelo CI.

## Validação remota da v2.1.0

- commit candidato `7147c28` publicado;
- CI aprovado no GitHub;
- CodeQL aprovado no GitHub;
- suíte local com 992 testes aprovada;
- RC2 instalada e homologada visualmente;
- artefatos e checksums aprovados;
- H16, N07 e N08 permanecem documentados para teste futuro;
- release pronta para o commit final e a tag `v2.1.0`.

## Candidata v2.2.0

- ações naturais seguras para aplicativos, sites e pastas XDG concluídas;
- descoberta dinâmica de aplicativos instalados por entradas `.desktop` confiáveis;
- doze melhorias complementares e estruturais implementadas;
- aprendizado persistente, consumo de memória e auditoria consultáveis pela GUI;
- controles superiores discretos cobertos por testes de hover e foco;
- operações de arquivo limitadas à pasta pessoal, com prévia e confirmação;
- autoria preservada como `Andre Anderson Feitoza` nos metadados de distribuição;
- metadados promovidos de `2.1.0` para `2.2.0` em 31 de agosto de 2026;
- suíte final aprovada com 1.139 testes, Ruff e documentação estrita;
- arquitetura aprovada sem ciclos e GUI aprovada com oito componentes;
- wheel, source archive, pacote Debian e checksums da 2.2.0 aprovados;
- instalação, atualização e remoção aprovadas em ambiente isolado;
- próxima etapa: commit candidato e validação remota pelo CI e CodeQL;
- a tag `v2.2.0` somente poderá ser criada após todas as validações finais.

## Candidata v2.3.0

- apresentação local do assistente e catálogo real de capacidades concluídos;
- cada uma das 20 áreas apresenta ao menos um exemplo do que o usuário pode perguntar;
- configuração gráfica do Ollama, modelo de IA e modelo português de voz concluída;
- configuração incompleta da IA é detectada no primeiro uso sem bloquear recursos locais;
- comando por voz local exige ativação explícita e não exibe nem persiste a transcrição;
- painel de cuidados e correções guiadas para limpeza, atualizações e firewall concluídos;
- metadados, documentação e empacotamento promovidos para `2.3.0`;
- suíte aprovada com 1.197 testes, Ruff e documentação estrita;
- arquitetura aprovada sem ciclos e GUI aprovada com oito componentes;
- wheel, source archive, pacote Debian e checksums da 2.3.0 aprovados;
- instalação, atualização e remoção aprovadas em ambiente isolado;
- próxima etapa: commit candidato, instalação local e validação remota;
- nenhuma tag deve ser criada antes da aprovação do CI e CodeQL.

## Correção v2.3.1

- painel do computador reposicionado abaixo da barra superior;
- criação de arquivo e remoção para a Lixeira incluídas na rota local determinística;
- operações continuam limitadas à Home, sem sobrescrita e com confirmação;
- suíte completa aprovada com 1.205 testes e GUI em 1.396/1.400 linhas.

## Correção v2.3.2

- síntese local opcional adicionada para leitura das respostas;
- navegador padrão e navegadores instalados reconhecidos por linguagem natural;
- criação de arquivos em subpastas existentes da Home corrigida para execução real;
- falsas confirmações conversacionais dessa operação eliminadas;
- suíte completa aprovada com 1.218 testes e GUI em 1.399/1.400 linhas.

## Correção v2.3.3

- controles renomeados para `>> voice input` e `voice output`;
- reconhecimento de voz anterior preservado;
- confirmação de criação agora apresenta o caminho realmente executado;
- orientação `F5` adicionada para atualizar janelas do gerenciador de arquivos;
- suíte aprovada com 1.220 testes e cobertura de 80,12%.

## Correção v2.3.4

- criação de arquivo ou pasta passa a abrir/focalizar automaticamente a pasta pai;
- atualização visual é uma segunda etapa explícita do plano confirmado;
- suíte aprovada com 1.220 testes e cobertura de 80,13%.

## Interface v2.3.5

- entrada de voz convertida em círculo azul com microfone;
- saída de voz convertida em círculo com alto-falante e estado verde;
- dicas de hover e navegação por teclado preservadas;
- suíte aprovada com 1.224 testes e cobertura de 80,01%.

## Pauta de documentação do usuário

- próxima versão relevante deve incluir um manual básico atualizado para a interface gráfica;
- o manual deve ser acessível pelo assistente e publicado no GitHub;
- a revisão documental deve fazer parte da verificação obrigatória antes da próxima release;
- pequenas correções continuam acumuladas em `develop/v2.3`, sem criar uma versão por ajuste.

## Próximo ciclo funcional

- suporte a múltiplas LLMs foi incluído na pauta sem substituir o Ollama local padrão;
- primeira entrega prevista: selecionar, baixar, testar e persistir modelos do Ollama;
- provedores via internet virão depois, com cofre de credenciais, aviso de privacidade e custos;
- a troca de LLM não altera políticas, confirmações nem permissões administrativas;
- continuam na pauta: Central diária, diagnóstico, arquivos, manual, automações,
  integração com aplicativos e evolução da voz;
- pequenas entregas serão salvas em desenvolvimento e agrupadas numa versão relevante.

### Incremento local — seleção de modelo Ollama

- configurador passa a listar os modelos realmente instalados no Ollama;
- modelo selecionado é verificado pelo Ollama antes de ser salvo;
- configuração persistida passa a alimentar o runtime principal após reinicialização;
- seleção não instalada é rejeitada e não altera a configuração anterior;
- máquina de desenvolvimento reconheceu `qwen2.5:3b` e `qwen2.5-coder:7b`;
- incremento permanece em desenvolvimento, sem nova versão ou publicação.

### Incremento local — menu único do cabeçalho

- os quatro controles superiores foram consolidados em um botão `☰` sempre visível;
- o botão foi posicionado imediatamente à esquerda do indicador de estado;
- o menu reúne Computador, Agentes e progresso, Recursos e ajuda e Cuidados;
- depois de abrir o menu, passar o mouse sobre um tópico abre suas opções;
- as opções aparecem ao lado do tópico e permanecem estáveis durante a navegação;
- o menu fecha pelo botão, pela tecla Esc ou por clique fora, sem sumir enquanto
  o usuário percorre os tópicos;
- a lista de tópicos permanece na camada superior quando um painel lateral abre;
- as setas para cima e para baixo percorrem os tópicos e mostram suas opções;
- um controlador único acompanha o ponteiro e troca o painel somente quando o
  usuário alcança outro tópico; não existe fechamento automático por tempo;
- eventos `Unmap` de painéis internos são ignorados; somente o `Unmap` da janela
  principal fecha toda a navegação;
- ao escolher uma categoria, seu submenu aparece lateralmente e alinhado ao item escolhido;
- o menu principal permanece organizado e separado do submenu, sem sobreposição entre ambos;
- o painel selecionado permanece aberto até o usuário alcançar outro tópico;
- clique externo, novo clique no menu ou tecla `Esc` fecham a navegação;
- funções, confirmações e painéis anteriores foram preservados.

## Ponto de retomada após v2.3.11

- versão `2.3.11` instalada localmente e publicada no GitHub;
- release, pacote Debian, wheel, código-fonte e `SHA256SUMS` disponíveis;
- suíte completa aprovada com 1.270 testes;
- menu superior homologado pelo usuário após correção do evento `Unmap`;
- próximo item prioritário: criar o manual básico integrado ao aplicativo;
- item seguinte: iniciar a Central diária inteligente;
- permanecem na pauta: diagnóstico e correção guiada, organização avançada de
  arquivos, rotinas e automações, integração com aplicativos, múltiplas LLMs
  via API, evolução da voz, personalização pelo uso e auditoria de recursos e
  segurança;
- continuar acumulando pequenas melhorias na branch `develop/v2.3` e publicar
  somente quando houver um novo conjunto relevante.


## Continuação em 9 de setembro de 2026 (em desenvolvimento)

- corrigidas consultas de data com saudação e o pedido `date`, usando o relógio
  local em cada consulta, sem depender da IA;
- consultas sobre datas históricas e pedidos de agendamento não são tratados
  como pedidos da data atual;
- manual básico offline disponível em Recursos e ajuda → Abrir manual e pelo
  chat com “abrir manual”; fonte distribuída junto ao pacote;
- manual documentado também em `docs/manual-basico.md`;
- agenda pessoal de compromissos ainda não implementada; agendamentos atuais
  correspondem a tarefas do runtime de automação;
- Central diária inteligente, recorrência e expansão dos diagnósticos continuam
  pendentes. Nenhuma nova versão publicada ou instalada nesta etapa.
- validação: suíte completa com 1.280 testes aprovados fora do isolamento;
  três casos adicionais de roteamento validados separadamente; Ruff e verificações
  de arquitetura aprovados. Interface gráfica ainda depende de homologação visual.


## Agenda diária e manual — continuação em 9 de setembro de 2026

A etapa anterior foi ampliada, ainda sem alterar a instalação 2.3.11:

- Agenda diária no menu abre um editor de compromissos pessoais por dia;
- criar, editar, concluir, cancelar e reabrir preservam os registros em
  `~/.ubuntu_ai/agenda.db` com permissão 0600;
- chat gráfico aceita “minha agenda hoje” e “agende Consulta amanhã às 14:30”;
- compromissos permanecem locais mesmo com um destino SSH selecionado;
- lembretes na conversa são consultados a cada 30 segundos enquanto o aplicativo
  estiver aberto; avisos vencidos não apresentados são recuperados ao reabrir;
- mostrar um lembrete não conclui o compromisso. O aviso é persistido após a
  apresentação; mudanças de horário preservam o novo aviso;
- manual agora possui janela por assuntos, instruções de agenda e cópia navegável
  em `docs/manual-basico.md`;
- verificação real de widgets Tk passou com banco temporário, incluindo salvar,
  editar e concluir. Homologação visual pelo usuário continua pendente;
- próximos passos: homologação da agenda/manual e Central diária inteligente.
  Recorrência, antecedência e serviço de avisos com o aplicativo fechado não fazem
  parte desta etapa. Instalação e publicação continuam para uma atualização futura.
- validação final desta etapa: 1.310 testes aprovados, Ruff, arquitetura e
  consistência da versão 2.3.11 aprovados; smoke test Tk com dados temporários
  aprovado. Nenhum compromisso pessoal foi criado durante a validação.


## Pausa solicitada pelo usuário — 9 de setembro de 2026

- trabalho salvo localmente na branch `develop/v2.3`; sem push, publicação ou
  atualização do aplicativo instalado;
- ao retornar, partir da agenda diária, do manual integrado e da correção de data
  descritos acima; não refazer as implementações já validadas;
- próximo passo: homologar visualmente agenda/manual e definir a próxima entrega
  da Central diária inteligente; preparar atualização somente na etapa adequada;
- o arquivo local `:memory:.ses` já existia antes desta sessão e foi preservado
  fora do commit por ser um artefato de sessão, não código do projeto;
- o usuário pausou o trabalho para atuar em outro projeto.

## Continuação em 30 de novembro de 2026

- Central diária, agenda e Livro de Funções disponíveis na branch `develop/v2.3`.
- O chat aceita mais variações por assunto e preserva nomes de arquivos e pastas
  ao interpretar expressões de cortesia. Consultas rápidas e buscas usam os
  recursos locais disponíveis. Perguntas abertas podem usar o Ollama.
- O contexto de consultas e os atalhos de uma palavra ajudam a reaproveitar
  pedidos. A política de confirmação anterior continua em uso.
- A homologação visual pelo usuário e a atualização da instalação ficam para
  uma próxima etapa.
