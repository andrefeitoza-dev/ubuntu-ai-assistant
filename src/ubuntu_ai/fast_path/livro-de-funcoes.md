## O que posso pedir?

Use este livro como referência para escrever pedidos no chat do Ubuntu AI Assistant. Cada capítulo mostra o que pedir e o que esperar da resposta. Para começar, experimente “Quanto de RAM ainda resta?” ou “Quais atualizações estão disponíveis?”.

Se ainda estiver decidindo o que pedir, digite apenas o assunto, como **“Firefox”**, **“agenda”** ou **“arquivos”**. O assistente mostra exemplos para você escolher e digitar o pedido completo.

- **Consultar** mostra o estado atual do computador, como memória ou espaço em disco.
- **Explicar** traz orientação. Perguntas abertas dependem de um modelo Ollama disponível. Algumas explicações conhecidas, como a do comando chmod, estão no próprio assistente.
- **Agir** abre um aplicativo, procura um arquivo ou propõe uma mudança. Quando houver prévia, confira a ação e o destino antes de aprovar.

## Computador, memória e disco

Termos para explorar: `data`, `hora`, `Ubuntu`, `kernel`, `CPU`, `RAM`, `disco`, `processos`, `bateria`.

- **“Que horas são?” ou “Qual a data de hoje?”** usam o relógio configurado no Ubuntu.
- **“Qual é a versão do Ubuntu?” ou “Qual é o kernel deste computador?”** mostram as versões detectadas.
- **“Qual processador eu tenho?”** consulta o processador.
- **“RAM total”, “Quanto de RAM ainda resta?” ou “Quanto de RAM meu PC está usando?”** pedem medidas diferentes da memória. Depois de perguntar sobre RAM, você pode continuar com **“e em uso?”**.
- **“Quanto ainda resta de espaço no disco?”** mostra o espaço disponível no sistema de arquivos da sua pasta pessoal.
- **“Quantos processos estão rodando?”** mostra a contagem. **“Quais processos usam mais memória?”** lista os maiores consumidores.
- **“Quanto resta de bateria?”** consulta a carga quando o computador fornece essa informação.

## Diagnóstico e atualizações

Termos para explorar: `lentidão`, `falha`, `logs`, `atualizações`, `programas`, `central`.

- **“Por que meu computador está lento?”** consulta indicadores como CPU, RAM, swap e disco e sugere o que investigar.
- **“Existem serviços com falha?”** consulta o estado dos serviços do sistema. **“Mostre os logs do serviço Docker.”** consulta registros disponíveis ao usuário.
- **“Quais atualizações estão disponíveis?”** lê o cache local do APT. O resultado depende da última atualização do cache.
- **“Programas instalados”** ou **“Mostre os programas instalados.”** consultam a mesma lista de pacotes registrados pelo dpkg e mostram uma amostra.
- **“Atualize os pacotes.”** prepara uma ação administrativa. Revise a prévia e autentique-se se o Ubuntu solicitar.
- **“Central diária”** reúne a agenda de hoje, o estado do computador e um resumo das atualizações. Também está em **Cuidados → Central diária**.

## Arquivos, pastas e aplicativos

Termos para explorar: `arquivo`, `PDF`, `tamanho da pasta`, `Downloads`, `Firefox`, `pasta`, `copiar`, `mover`, `renomear`.

- **“Cadê o arquivo orçamento.pdf?”** procura o nome no diretório pessoal.
- **“Localize arquivos PDF em Documentos.”** procura PDFs na pasta Documentos.
- **“Qual pasta ocupa mais espaço?”** compara o tamanho das pastas no primeiro nível da pasta pessoal.
- **“Abra a pasta Downloads.”** abre a pasta no gerenciador de arquivos. **“Abra o Firefox.”** abre o navegador, quando instalado.
- **“Crie uma pasta Projetos.”** pede a criação da pasta Projetos. Para copiar ou mover um arquivo, informe a origem e o destino. Para renomear um item na raiz da pasta pessoal, informe o nome atual e o novo nome. Confira os caminhos na prévia.

## Rede, serviços e servidores

Termos para explorar: `IP`, `Wi-Fi`, `portas`, `SSH`, `Docker`, `Python`, `servidor`, `serviços`.

**Usar o computador local**

1. Abra **☰ → Computador** e escolha **local** em **Destino**.
2. Pergunte **“Qual é meu IP?”**, **“O serviço SSH está ativo?”**, **“O Docker está instalado?”** ou **“Qual a versão do Python?”** para consultar esta máquina.
3. Em **Cuidados**, escolha **Estado do Wi-Fi** ou **Portas em escuta**. No chat, os pedidos equivalentes são **“Verifique o Wi-Fi.”** e **“Mostre as portas em escuta.”**

O estado do Wi-Fi mostra se os adaptadores estão conectados, desconectados ou indisponíveis. A lista de portas mostra os endereços locais onde serviços TCP e UDP aguardam tráfego. Por exemplo, `127.0.0.1` indica um endereço de loopback. Descobrir se uma porta é acessível por outro computador depende também do firewall e do roteamento.

**Conectar a um servidor por SSH**

1. Antes de cadastrar, confirme que você tem autorização para acessar o servidor, que ele aceita sua chave pública e que a identidade dele foi verificada no arquivo `known_hosts` do seu computador.
2. Em **☰ → Computador**, clique em **+**. Informe um nome para identificar o destino, o hostname ou IP, o usuário SSH e a porta do servidor. A porta padrão é **22**.
3. Se usar arquivos diferentes dos padrões do seu SSH, informe o caminho absoluto da chave local e do `known_hosts` correspondente. O campo da chave recebe um caminho de arquivo. Mantenha senhas e o conteúdo da chave privada fora do chat.
4. Selecione o servidor em **Destino** e clique em **Diagnosticar**, ou digite **“Diagnostique o servidor selecionado.”** O resultado inclui sistema, CPU, memória, disco, rede e serviços em falha.
5. Quando quiser voltar a consultar este computador, selecione **local** em **Destino**.

Se a conexão falhar, confira hostname, porta, usuário, chave autorizada e a identidade do servidor. Para instalar pacotes, editar configurações ou reiniciar serviços no servidor, use uma sessão SSH própria.

## Agenda, contexto e atalhos

Termos para explorar: `agenda`, `compromisso`, `lembretes`, `editar compromisso`, `repetir consulta`, `atalhos`.

- **“Minha agenda hoje.”** lista os compromissos do dia. Troque “hoje” por “amanhã” ou por uma data no formato **DD/MM/AAAA**.
- **“Agende Consulta amanhã às 14:30.”** cria um compromisso local. Em **Agenda diária**, você pode editar, concluir, cancelar ou reabrir o compromisso.
- **“Repita a consulta.”** faz novamente a consulta anterior registrada para o mesmo computador.
- **“Aprenda atalho capacidade = espaço livre no disco.”** ensina uma palavra que fica salva entre sessões. Depois, digite **“capacidade”** para consultar o espaço atual. Para remover, diga **“Esqueça atalho capacidade.”**
- Os lembretes aparecem enquanto o aplicativo está aberto. Ao reabrir, aparecem os avisos vencidos que ainda não foram exibidos.

## Tarefas, comandos Linux e voz

Termos para explorar: `automação`, `agendamentos`, `progresso`, `pausar tarefa`, `retomar tarefa`, `cancelar tarefa`, `histórico`, `assistente`, `comandos Linux`, `chmod`, `microfone`, `áudio`.

- **“Mostre minhas automações.”** lista as tarefas do assistente. **“Mostre meus agendamentos.”** consulta as tarefas agendadas do runtime. Os compromissos pessoais ficam em **Agenda diária**.
- Em **Agentes e progresso**, acompanhe a execução e use os controles de pausa, retomada ou cancelamento quando disponíveis.
- **“Mostre o histórico de ações.”** consulta as ações registradas. **“Qual é a versão do assistente?”** mostra a versão em uso.
- **“Mostre os principais comandos Linux.”** abre uma referência de comandos. **“Explique o comando chmod.”** descreve o que ele faz e mostra exemplos.
- Para falar, use o **microfone**. Para ouvir a resposta, use o **controle de áudio**. Prepare o modelo de voz em português no configurador.

## IA local e na nuvem

Termos para explorar: `Ollama`, `modelo de IA`.

O assistente usa o Ollama em `http://localhost:11434` por padrão. Se você já tem acesso a um servidor Ollama em outra máquina ou na nuvem, pode usar o modelo desse servidor.

1. Feche o assistente e abra `~/.config/ubuntu-ai/config.toml`. Se você usa `XDG_CONFIG_HOME`, procure o arquivo em `$XDG_CONFIG_HOME/ubuntu-ai/config.toml`.
2. Na seção `[ai]`, mantenha `provider = "ollama"`. Em `base_url`, coloque o endereço-base do seu servidor. Em `model`, informe o nome exato de um modelo que o servidor disponibiliza.
3. Reabra o assistente e faça uma pergunta aberta para testar a conexão. Para voltar à IA local, restaure `base_url = "http://localhost:11434"` e escolha um modelo disponível na máquina.

A troca de endereço funciona com a API do Ollama. A configuração atual só oferece o Ollama como provedor padrão. APIs de OpenAI, Gemini e Claude exigem integração própria no aplicativo.

As consultas locais, como **“Programas instalados”** e **“RAM total”**, continuam usando os dados deste computador. Quando o chat usa o modelo remoto, ele envia a pergunta e pode incluir trechos recentes da conversa. Quando o planejamento usa o modelo remoto, também pode incluir contexto do sistema e trechos relevantes da base de conhecimento local. Use um servidor de confiança para esses pedidos.
