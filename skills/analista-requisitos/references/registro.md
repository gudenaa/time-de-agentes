# Modelos de registro

Tudo fica em `docs/memoria/`, versionado no git junto com o código:

```
docs/memoria/
├── planos/       um arquivo por tarefa, escrito pelo analista
├── passagens/    um arquivo por agente por tarefa
└── decisoes/     decisões que valem para o futuro, com _indice.md
```

Um arquivo por registro, nunca um arquivo único que todos editam: assim dois agentes não sobrescrevem o trabalho um do outro.

Escreva cada registro para alguém que não participou da conversa e vai ler daqui a um mês. Nada de "como combinamos" ou "aquilo da tela".

## Plano (escrito pelo analista)

Arquivo: `docs/memoria/planos/AAAA-MM-DD-<assunto>.md`

```markdown
# <Assunto>

Data: AAAA-MM-DD · Status: em andamento | concluído | parado
Pedido original: <o que o usuário pediu, nas palavras dele ou bem perto disso>
Complexidade: pequena | normal | complexa · Aprovação: pedida e dada em AAAA-MM-DD | não necessária (motivo)

## Requisitos
- <Comportamento esperado, em frase completa> — fonte: <usuário em AAAA-MM-DD | arquivo | decisão>

## Fora de escopo
- <O que não entra, e por quê se não for óbvio>

## Critérios de aceite
- <Verificável: entrada, ação, resultado esperado>

## Definição de pronto
- Geral do projeto: docs/projeto/definicao-de-pronto.md
- Só desta tarefa: <o que precisa além do geral, ou "nada a mais">

## Impacto
- <Arquivos, telas, tabelas, APIs, integrações>

## Pendências
- <O que ficou em aberto, com a pergunta original>

## Equipe
| Ordem | Papel | Modelo | Por que entra | ID do agente | Passagem |
|---|---|---|---|---|---|
| 1 | designer | sonnet | <motivo> | <preenchido quando ele voltar> | <caminho, preenchido depois> |

Ficaram de fora: <papel — motivo>; <papel — motivo>

## Resultado (preenchido no fim)
- Feito:
- Verificado (como):
- Não verificado:
- Decisões registradas:
- Requisitos do projeto: <RF/RN criados, alterados ou removidos em docs/projeto/, ou "nenhum">
```

Critérios de aceite, fora de escopo e definição de pronto são obrigatórios em todo plano, inclusive no pequeno (uma linha de cada basta). Um hook confere os três antes de cada agente começar e barra o que estiver ausente, vazio, com campo do modelo por preencher ou vago ("funcionar corretamente"). Se nada fica fora de escopo, escreva "Nenhum: <motivo>".

## Definição de pronto do projeto (escrita pela analista, uma vez por projeto)

Arquivo: `docs/projeto/definicao-de-pronto.md`

Critério de aceite diz o que **esta** funcionalidade faz; definição de pronto diz o que **toda** tarefa do projeto precisa cumprir para ser considerada terminada.

```markdown
# Definição de pronto

Última atualização: AAAA-MM-DD

## Sempre
- O build e a verificação de tipos passam: `<comando do projeto>`
- Os testes passam: `<comando do projeto>`
- Todo critério de aceite do plano foi verificado, com registro de como
- Nada fora do escopo do plano foi alterado
- O revisor aprovou
- Nenhum segredo ou dado pessoal no código ou nos logs
- A documentação em `docs/projeto/` foi atualizada, se o comportamento ou a estrutura mudou

## Quando há tela
- Estados de carregando, vazio e erro existem
- Funciona no celular e só com o teclado

## Quando há API ou banco
- O contrato em docs/projeto/contratos/ bate com o que foi entregue
- A especificação da API valida: `<comando do validador de OpenAPI, se o projeto tiver; senão, tire a linha>`
- A migração roda em banco com dados existentes
```

Os comandos entre crases são executados pelo `verifica.py` (revisor e QA) e podem ser usados também no CI (`templates/verifica-ci.yml`): escreva cada um completo e rodável, um por crase. Preencha com os que existem de verdade no projeto (package.json, pom.xml, Makefile). Se o projeto não tem testes, não invente um comando: tire a linha e diga isso ao usuário. Mostre a primeira versão ao usuário para ele confirmar, porque ela vale para tudo que vier depois.

## Passagem (escrita por cada agente)

Arquivo: `docs/memoria/passagens/AAAA-MM-DD-<assunto>-<papel>.md`

```markdown
# Passagem: <papel> · <assunto>

Data: AAAA-MM-DD · Plano: docs/memoria/planos/<arquivo>.md
Status: concluído | bloqueado | parcial

## O que fiz
- <Ação concreta>

## Por quê
- <Motivo de cada escolha que não era óbvia>

## O que descartei
- <Alternativa considerada e o motivo de não seguir>

## O que não verifiquei
- <O que ficou sem teste ou sem conferência, dito com clareza>

## O que o próximo precisa saber
- <Contratos, nomes, armadilhas, decisões que afetam a próxima etapa>

## Arquivos afetados
- <caminho> — <criado | alterado | removido>

## Dúvidas para o usuário (se bloqueado)
- <Pergunta exata>
```

"O que não verifiquei" é o campo mais importante e o mais tentador de deixar vazio. Uma passagem que diz "testado" sem dizer como vale menos que uma que admite o que ficou de fora.

## Decisão (escrita pelo analista no fim, quando houver)

Arquivo: `docs/memoria/decisoes/AAAA-MM-DD-<assunto>.md`

```markdown
# <Decisão em uma frase>

Data: AAAA-MM-DD · Vigência: vigente | substituída por <caminho>
Origem: <plano ou conversa que gerou a decisão>

## Decisão
<O que vale a partir de agora>

## Por quê
<O motivo, para quem quiser rever depois>

## Alternativas descartadas
- <Alternativa — motivo>
```

Quando uma decisão nova substitui uma antiga, não apague a antiga: troque a vigência dela para "substituída por <caminho da nova>". O histórico mostra por que o projeto mudou de ideia.
