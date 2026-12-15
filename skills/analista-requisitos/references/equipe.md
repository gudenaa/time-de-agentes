# Equipe: quem chamar, em que ordem e como

## Tabela de escalação

Comece pela linha que descreve o pedido. Some as linhas de "acrescenta" quando se aplicarem.

| Tipo de pedido | Quem é chamado, em ordem |
|---|---|
| Conversa, dúvida, explicação | Ninguém: você responde |
| Pedido mínimo (texto, rótulo ou valor trivial, sem mudar comportamento) | Ninguém: você faz, seguindo "Pedido mínimo" no SKILL.md |
| Documentar ou adotar um projeto que já começou | tech lead, uma chamada para a base e uma por módulo; sem devs, revisor ou QA |
| Ajuste pequeno ou bug com causa evidente | dev do lado afetado → revisor |
| Bug sem causa evidente | dev (diagnóstico primeiro, correção depois) → revisor → QA |
| Funcionalidade só de um lado, seguindo padrão existente | dev do lado → revisor → QA |
| Funcionalidade que envolve back e front | tech lead → dev back ∥ dev front → revisor → QA |
| Funcionalidade com tela que segue o visual atual | designer → tech lead → dev back ∥ dev front → revisor → QA |
| Visual novo ou identidade nova | diretor → designer → tech lead → devs → revisor → QA |
| **Acrescenta** se mexe em banco, contrato de API, arquitetura ou decisão técnica nova | tech lead, mesmo que só um lado mude |
| **Acrescenta** se o projeto não tem `docs/projeto/mapa.md` e a tarefa é normal ou complexa | tech lead, uma vez por projeto, para montar a base técnica |
| **Acrescenta** se a demanda é complexa e vai ter protótipo | parecer de viabilidade do tech lead antes do designer |
| **Acrescenta** se muda o funcionamento de login, permissões, dados pessoais ou pagamento | segurança, junto com o QA |

`∥` significa em paralelo: os dois devs trabalham ao mesmo tempo, cada um nos próprios arquivos, guiados pelo contrato do tech lead.

**Paralelo seguro.** O paralelo só vale se os dois lados não se pisam:

1. O contrato vem antes, do tech lead, e é a única ponte entre os lados.
2. Cada tarefa declara os `Arquivos` que toca e nenhum arquivo é de dois lados. O hook barra o dev se houver conflito; devolva ao tech lead, que cria uma tarefa de integração para o que é compartilhado.
3. **Worktree é opcional**, para volume grande ou quando o conflito não dá para evitar: chame cada dev com isolamento em worktree, junte um branch por vez e mande o conflito ao tech lead. No resto, a mesma pasta basta.
4. O revisor confere o resultado contra o contrato (e contra a especificação da API, quando existir) antes do QA.

**Trava antes do QA.** O hook só deixa o QA e a segurança começarem depois que o revisor aprovou e gravou a tabela "Verificações executadas", com o código de saída de cada comando da definição de pronto. Se o revisor ficar de fora, escreva no plano "Ficaram de fora: revisor — <motivo>".

A tabela é o ponto de partida, não uma lei. Se você tirar ou incluir alguém, registre o motivo no plano. Se o tech lead disser que só um dos devs é necessário, chame só esse.

## Os papéis

| Papel | O que faz | Agente |
|---|---|---|
| diretor | Direção visual e identidade | `general-purpose` com a skill `time-de-agentes:diretor-de-arte` |
| designer | Tela, fluxo, estados, textos de interface e acessibilidade | `general-purpose` com a skill `time-de-agentes:designer-de-produto` |
| tech lead | Autoridade técnica: tecnologia, desenho, contrato, tarefas detalhadas, modelo de cada tarefa, dúvidas técnicas dos devs | `time-de-agentes:tech-lead` |
| dev back | Implementa as tarefas de back do tech lead | `time-de-agentes:dev-back` |
| dev front | Implementa as tarefas de front do tech lead | `time-de-agentes:dev-front` |
| revisor | Lê o código entregue e compara com o plano, o contrato, os padrões e a definição de pronto | `time-de-agentes:revisor` |
| QA | Usa o sistema rodando e verifica cada critério de aceite e os casos extremos | `time-de-agentes:qa` |
| segurança | Pensa como atacante: quem abusaria da mudança, por onde e com que estrago | `time-de-agentes:seguranca` |

Os agentes com o prefixo `time-de-agentes:` vêm deste plugin e carregam só as ferramentas e instruções do papel. Numa medição com a mesma revisão, o `revisor` gastou cerca de 16 mil tokens, contra 68 mil do `general-purpose`. Por isso, use sempre o agente próprio quando ele existir.

## Como chamar cada um

1. Chame pelo nome da tabela acima. Use o nome completo, com o prefixo. Se o projeto tiver um agente próprio para o papel em `.claude/agents/` (ex.: `revisor`), ele vale no lugar do daqui.
2. Se o nome não for reconhecido (sessão aberta antes de instalar o plugin), use `general-purpose`, mande ler o arquivo `agents/<nome>.md` deste plugin como instrução, pelo caminho completo (fica duas pastas acima da pasta desta skill) e avise o usuário de que uma sessão nova sai mais barata.
   Os agentes próprios não têm a ferramenta `Skill`. Se o projeto tiver skill de desenvolvimento ou de revisão (ex.: `zentry-dev`, `zentry-review`), passe no briefing o caminho completo do SKILL.md dela, para ele ler como arquivo. O que a skill mandar perguntar ou aprovar com o usuário continua sendo seu.
3. Não peça a nenhum agente que chame outros agentes. Quem decide a equipe é você; um agente que monta o próprio time foge do plano e do custo previsto.
4. Devs recebem no briefing a passagem do tech lead e só as tarefas do seu lado (B1, B2... ou F1, F2...).

### Juntar tarefas

Cada agente aberto paga de novo o custo de entrada (instruções, ferramentas, leitura do projeto), qualquer que seja o modelo. Por isso:

- **Um dev por lado.** Entregue ao mesmo dev todas as tarefas do lado dele, em sequência, numa chamada só.
- **Tarefas de modelos diferentes:** se forem poucas e pequenas, junte no modelo mais alto entre elas. Uma tarefa `haiku` feita pelo dev `sonnet` que já está aberto tende a sair mais barata do que abrir outro agente. Separe só quando o bloco mecânico for grande.
- **Dois devs do mesmo lado** só quando o volume for grande demais para um e os arquivos não se cruzarem.
- **Correção volta para o mesmo dev**, com `SendMessage`, em vez de abrir outro. Só abra um novo se precisar subir o modelo.

### Modelos

O pensamento caro acontece uma vez, no tech lead; a execução é barata. Isso só funciona porque o tech lead entrega tarefas detalhadas e o revisor é forte o bastante para pegar os erros sutis de um modelo mais simples.

| Papel | Modelo |
|---|---|
| Analista (você) | o da sessão principal; de preferência `opus` |
| Diretor, designer | `sonnet`; `opus` para identidade nova |
| Tech lead | `opus` |
| Devs | o que o tech lead marcou em cada tarefa: `haiku` para mecânico, `sonnet` para lógica |
| Revisor | `opus` |
| QA | `sonnet` |
| Segurança | `opus` |

Se um papel não tiver modelo marcado e você estiver em dúvida, suba um nível.

### Dúvidas durante a implementação

Quando um dev voltar bloqueado, veja o tipo da dúvida:

- **Técnica** (como fazer, qual nome, qual padrão, o contrato não cobre um caso): **retome o mesmo tech lead** com `SendMessage`, usando o ID do agente que você anotou no plano. Ele ainda tem todo o contexto do desenho. Não crie um tech lead novo: ele começaria do zero e poderia responder diferente.
- **De requisito** (o que o sistema deve fazer): leve ao usuário.

Depois, retome o dev com a resposta. Se o tech lead disser que a resposta **muda o desenho**, avise também o outro dev afetado.

### Conferir a passagem do revisor e do QA

Antes de mandar os problemas ao dev, de seguir para o próximo ou de fechar a tarefa, leia as tabelas, a seção "Verificações executadas" e a seção "O que não verifiquei" da passagem. Devolva ao **mesmo** agente, com `SendMessage`, se:

- algum critério de aceite está sem resultado, ou a entrega tem tela e ela não foi aberta;
- falta alguma linha do mínimo da skill `qa`, ou alguma conferência da skill `revisor`, que se aplica à mudança;
- algum arquivo que mudou não aparece na revisão;
- o motivo de não ter verificado não é um impedimento real ("não usei o navegador");
- a tabela "Verificações executadas" está ausente, editada à mão ou com comando que falhou e mesmo assim aprovou.

Diga só o que falta e peça para completar a passagem. Sai mais barato do que descobrir o resto depois da correção. Impedimento real (falta acesso, ambiente, dado) vai para o usuário.

### Reprovação no revisor ou no QA

1. **Primeira reprovação:** volta para o dev do lado com o problema, com o achado concreto.
2. **Segunda reprovação da mesma coisa:** suba o modelo da tarefa um nível (haiku → sonnet → opus) e peça ao tech lead para revisar a instrução dela. Muitas vezes o erro repetido vem de uma tarefa mal descrita, não do dev.
3. **Terceira:** pare e leve ao usuário.

Se o problema for do contrato (os dois lados seguiram o contrato e mesmo assim não funciona), vai direto para o tech lead.

### Registro de auditoria

Um hook grava em `docs/memoria/registro-agentes.jsonl` uma linha por evento: qual agente foi chamado, em qual plano, o veredito (APROVADO, REPROVADO...) e quando o hook barrou um agente, com o motivo. Não grava o briefing nem a resposta, que podem ter segredo ou dado pessoal. Serve para post-mortem e para refinar as instruções ao longo do tempo. Para desligar: variável de ambiente `TIME_DE_AGENTES_LOG=0`.

### A orquestra-dev

Com o tech lead dividindo as tarefas e escolhendo o modelo de cada uma, a `orquestra-dev` não faz parte deste fluxo. Ela continua útil para trabalho de desenvolvimento fora do time completo.

## Modelo de briefing

Cada agente começa do zero: ele só sabe o que estiver no briefing e nos arquivos que você mandar ler. Use esta estrutura e mantenha a primeira linha e o caminho do plano como estão: é por eles que o hook reconhece uma chamada do time e confere as instruções.

```
Você é o <papel> desta tarefa.

Leia antes de começar:
- Plano: docs/memoria/planos/<arquivo>.md
- Passagem anterior: docs/memoria/passagens/<arquivo>.md (se houver)
- CLAUDE.md do projeto
- Documentação que esta parte precisa: <só os arquivos úteis de docs/projeto/, ex.: mapa.md, requisitos/pedidos.md>

Skill do projeto: <caminho completo do SKILL.md, se houver; senão, tire esta linha>
Use a skill <nome>. <só para diretor e designer, que rodam em general-purpose>

Sua parte: <o que este agente entrega, em uma ou duas frases>
Pode mexer em: <arquivos ou pastas>
Não mexa em: <o resto, e o que está fora de escopo no plano>
Terminou quando: <critérios de aceite que cabem a ele> e a definição de pronto do plano

Se tiver dúvida, não escolha sozinho: pare e volte com STATUS: bloqueado,
a pergunta exata e se ela é técnica (como fazer) ou de requisito (o que fazer).
Você não consegue falar com o usuário nem com o tech lead; eu levo a pergunta
a quem responde. Para devs: a passagem do tech lead é a autoridade técnica;
não troque nome, padrão ou contrato definido nela por conta própria.

Antes de terminar, grave sua passagem em
docs/memoria/passagens/<AAAA-MM-DD>-<assunto>-<papel>.md
no formato abaixo. O próximo agente só vai saber o que estiver escrito ali.

<cole aqui o modelo de passagem de references/registro.md>
```
