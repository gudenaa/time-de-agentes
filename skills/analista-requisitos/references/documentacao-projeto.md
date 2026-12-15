# Documentação do projeto

`docs/memoria/` é o diário: conta o que foi feito em cada tarefa e só cresce.
`docs/projeto/` é o retrato: diz como o sistema é **hoje** e é atualizado a cada mudança.

Os dois existem porque respondem perguntas diferentes. Sem o retrato, quem quiser saber como uma regra funciona agora precisa ler todo o histórico e adivinhar qual versão ainda vale. Sem o diário, ninguém sabe por que a regra é assim.

**Estes documentos são a fonte principal do time.** Foram feitos para decidir rápido, então cada um responde uma pergunta, é curto e aponta o caminho do código em vez de copiá-lo. Documento longo que ninguém atualiza é pior que nenhum, porque engana.

## Quem cuida de quê

| Documento | Dono |
|---|---|
| Visão, requisitos, regras de negócio, glossário, definição de pronto | você (analista) |
| Índice (`docs/README.md`) e índice de decisões | você (analista) |
| Mapa do código, arquitetura e contratos de API | tech lead |
| Design system | designer de produto |
| Regressão (`regressao.md`) | QA |

Você não escreve a parte dos outros; só aplica, no fechamento, o texto que o tech lead deixou pronto em "Mudanças na documentação". Se notar que a arquitetura ou o design system ficou desatualizado, registre como pendência no plano.

## Estrutura

```
docs/
├── README.md               índice: qual documento responde cada pergunta
├── memoria/                diário: planos/, passagens/, decisoes/ (com _indice.md)
└── projeto/                como é hoje

docs/projeto/
├── mapa.md             onde fica cada módulo, quem depende de quem, o que quebra junto
├── arquitetura.md      stack, camadas e padrões, com o motivo
├── contratos/          rotas e formatos, um arquivo por módulo
├── visao.md            o que é o produto, para quem, problema que resolve, o que não faz
├── glossario.md        termos do domínio, um significado cada
├── definicao-de-pronto.md   o que toda tarefa precisa cumprir (modelo em registro.md)
└── requisitos/
    ├── _indice.md      lista dos módulos e o prefixo de cada um
    └── <modulo>.md     requisitos e regras de um módulo
```

Crie só o que tem conteúdo de verdade. Arquivo vazio ou com campo do modelo por preencher não entra.

Se o projeto já tiver documentação em outro lugar ou formato (por exemplo, um padrão RF/RN/UC definido no CLAUDE.md ou por uma skill do projeto), siga o que já existe em vez de criar esta estrutura paralela, e faça o `docs/README.md` apontar para ela.

### docs/README.md

A porta de entrada. Qualquer agente começa por ele e abre só o que precisa.

```markdown
# Documentação

Última atualização: AAAA-MM-DD

| Quero saber | Onde está |
|---|---|
| O que é o produto e para quem | projeto/visao.md |
| Onde fica uma coisa no código e o que quebra se eu mudar | projeto/mapa.md |
| Que tecnologia e padrão usar | projeto/arquitetura.md |
| Que regra vale para <módulo> | projeto/requisitos/<modulo>.md |
| O formato de uma rota | projeto/contratos/<modulo>.md |
| Quando uma tarefa está pronta | projeto/definicao-de-pronto.md |
| Por que escolhemos algo | memoria/decisoes/_indice.md |
| Como era feito antes (documentação antiga) | <caminho, e se está atual> |

## Situação dos módulos
| Módulo | Requisitos | Contratos | Observação |
|---|---|---|---|
| <módulo> | pronto / parcial / só no código | pronto / falta | <o que está em aberto> |
```

Liste só o que existe. A situação dos módulos é importante: avisa quem lê que, onde diz "só no código", só o código responde. Atualize a linha do módulo a cada tarefa que passar por ele.

### docs/memoria/decisoes/_indice.md

Uma linha por decisão, a mais nova em cima, para achar sem abrir todas:

```markdown
| Data | Decisão | Assunto | Vigência |
|---|---|---|---|
| 2026-12-13 | Cancelamento só até 30 minutos | pedidos | [vigente](2026-12-13-prazo-cancelamento.md) |
```

Só você escreve neste arquivo, ao fechar a tarefa, para dois agentes não o editarem ao mesmo tempo.

## Montar a base

O conjunto mínimo de documentos que todo projeto precisa ter, criado uma vez. Se o projeto **já tem código**, siga "Projeto que já começou", que usa estes passos e acrescenta o que é próprio de quem já tem história.

1. **Veja o que já existe** (README, CLAUDE.md, wiki, OpenAPI, comentários de arquitetura) e aproveite.
2. **Você escreve** a parte de negócio: `visao.md` curta, `glossario.md` com os termos que já apareceram, `definicao-de-pronto.md` e os requisitos **só dos módulos que a demanda toca**. O que não estiver claro vira pergunta, não texto.
3. **O tech lead escreve** a parte técnica: `mapa.md` com todos os módulos, em nível geral, e `arquitetura.md`. Chame-o mesmo que a tarefa não precisasse dele, e anote o motivo no plano ("montar a base técnica, uma vez por projeto"). Se ele já está na equipe, faz na mesma chamada do desenho. O plano precisa estar gravado antes, porque o briefing cita o caminho dele; sem demanda junto, grave um plano curto só para a base.
4. **Você fecha** com o `docs/README.md` e o `_indice.md`, e mostra ao usuário o que foi criado e o que ficou sem documentação.

**Projeto novo, ainda sem código:** não há o que mapear. Crie a sua parte; a arquitetura e o mapa nascem no fechamento da primeira entrega, com o texto que o tech lead deixou na passagem.

Não documente o projeto inteiro de uma vez por conta própria: a base cobre o mapa geral e o que a tarefa toca, e o resto cresce a cada tarefa. Documentar tudo só quando o usuário pedir.

Se o projeto tem `CLAUDE.md`, proponha ao usuário acrescentar uma linha apontando para `docs/README.md`. Não altere esse arquivo sem ele aceitar.

## Formato de um módulo

```markdown
# <Módulo>

Última atualização: AAAA-MM-DD · Plano: docs/memoria/planos/<arquivo>.md

## Requisitos funcionais
### RF-<PREFIXO>-001 · <nome curto>
<Comportamento esperado, em frase completa.>
Origem: <usuário em AAAA-MM-DD | plano | código: caminho>

## Regras de negócio
### RN-<PREFIXO>-001 · <nome curto>
<A regra, com os valores exatos: limites, prazos, quem pode o quê.>
Origem: <...>
Usada por: RF-<PREFIXO>-001

## Decidido, ainda não construído
| Código | O que deve valer | Como é hoje | Decisão |
|---|---|---|---|
| D-<PREFIXO>-01 | <a regra nova> | <o que o código faz> | <link em docs/memoria/decisoes/> |

## Em aberto
- <Ponto que ninguém decidiu ainda>

## Defeitos conhecidos
- <O que não funciona como deveria, onde, e se foi executado ou só lido>
```

Tire as três últimas seções quando estiverem vazias.

Regras de escrita:

- **Um código nunca é reaproveitado.** Um requisito removido continua no arquivo, marcado como `Removido em AAAA-MM-DD (plano: <arquivo>)`. Assim, um código citado em plano antigo ainda leva a algum lugar.
- **RF e RN são o comportamento atual**, sem histórico. O "como era antes" fica no diário.
- **Regra decidida que o código ainda não cumpre é `D`**, nunca RN. Misturar as duas faz o próximo agente achar que já funciona. Marque a regra atual com "Vai mudar: D-...", registre a decisão e, no índice de decisões, a vigência "vigente, não construída".
- **Quando a decisão for entregue,** a regra sobe para RF ou RN, a linha sai da tabela e o índice passa para "vigente".
- **Cite a função ou o arquivo, não a linha.** O número da linha envelhece na primeira mudança.
- **Termo novo vai para o glossário** na mesma tarefa em que aparece.

## Atualizar ao fechar uma tarefa

No passo de fechamento, se a tarefa criou, mudou ou removeu comportamento:

1. Atualize o arquivo do módulo afetado.
2. Escreva no plano quais códigos foram criados, alterados ou removidos (campo "Requisitos do projeto").
   Aplique também o que o tech lead deixou em "Mudanças na documentação".
3. Só registre como requisito o que foi **entregue e verificado**. O que ficou pela metade continua no plano, não no retrato.

Tarefa que não muda comportamento não mexe nos requisitos. Mas se ela mudou a **estrutura** (módulo novo, pasta movida, dependência entre módulos), o mapa e a arquitetura mudam mesmo assim.

Achou um documento errado no meio de outra tarefa? Corrija se for seu e se a resposta for certa; senão, registre como pendência. Documento errado é pior do que documento faltando.

## Projeto que já começou

Use quando há código mas não há esta estrutura: o projeto nasceu com outro jeito de trabalhar. Você conduz e o tech lead acompanha do começo ao fim. O objetivo é trazer **o conhecimento** para dentro da estrutura, sem mexer no código.

Entra em ação:

- **na primeira tarefa normal ou complexa** num projeto assim: passos 1 a 4, o passo 5 só nos módulos que a tarefa toca, e o 7. Depois a tarefa segue;
- **quando o usuário pedir** para documentar ou adotar o projeto: todos os passos.

Em tarefa mínima ou pequena, faça a tarefa e proponha isto no fim, em uma linha.

### 1. Levantar o que já existe

README, `CLAUDE.md`, pastas de documentação, wiki, OpenAPI, comentários, testes e o histórico do git (`git log` dos últimos meses mostra o que mais muda e o que está em andamento). Veja também se há trabalho pela metade: branches abertas e mudanças não commitadas. Não mexa nelas.

Monte uma lista: documento, assunto, parece atual ou velho.

### 2. Combinar com o usuário

Pergunte de uma vez, só o que os arquivos não responderem:

- o que é o produto e quem usa, se não estiver claro;
- quais partes são mais importantes ou dão mais problema (é por elas que se começa);
- o que fazer com a documentação antiga: **manter onde está e apontar no índice** (recomendado), ou trazer o conteúdo para a estrutura nova;
- depois da base, se os outros módulos serão documentados agora, um por vez, ou aos poucos, a cada tarefa (recomendado em projeto grande).

### 3. Base técnica, com o tech lead

Grave o plano e chame o tech lead no modo "Montar a base técnica", **só para a etapa 1** (mapa e arquitetura). O módulo é outra chamada, no passo 5: pedir tudo de uma vez num projeto grande já custou 460 mil tokens.

Meça antes com `git ls-files`. Acima de 100 arquivos de código, avise o usuário em uma linha que essa parte demora e custa mais do que uma tarefa comum.

Diga no briefing o que ele não precisa descobrir: arquivos enormes ou acumulados, documentos velhos que você já leu, pastas a ignorar. Peça também, porque o projeto já tem história:

- os **padrões que convivem** (dois jeitos de validar, de acessar o banco, de nomear) e qual deles o código novo deve seguir;
- as **decisões que dá para ver no código** mas ninguém registrou.

Escolher o padrão do código novo é decisão do usuário quando os dois lados têm peso. Leve a pergunta com a recomendação do tech lead e registre a resposta em `docs/memoria/decisoes/`.

### 4. Base de negócio

Escreva visão, glossário e definição de pronto a partir do que encontrou. A definição de pronto parte do que o projeto **já consegue cumprir**: se não há testes, não exija testes; registre como melhoria e pergunte.

### 5. Módulo por módulo

Comece pelo mais importante ou pelo que a tarefa toca. Em cada um, leia rotas, serviços, validações, telas e tabelas, e separe:

- **Comportamento claro:** o código faz isso de forma inequívoca. Vira requisito, com a origem "código: caminho".
- **Regra ou acidente?** Pode ser regra de negócio ou só detalhe de implementação (um limite fixo, um status que nunca muda, uma validação só no front). Vira pergunta ao usuário.
- **Contradição:** duas partes do código, ou o código e a documentação antiga, discordam. Vira pergunta, mostrando os dois lados.
- **Não dá para entender lendo:** pergunte ao tech lead que fez aquele módulo, com `SendMessage`. Ele responde o que o código faz; o que ele **deveria** fazer continua sendo com o usuário.

O levantamento do módulo é do tech lead, na etapa 2 dele: contrato, tabela "Regras que vi no código" e dúvidas em ordem de importância. Para cada módulo novo, abra um tech lead novo, que começa pelo `mapa.md`; carregar o contexto do anterior sai mais caro.

Com a passagem em mãos:

1. **Confira por amostra.** Abra no código as regras mais graves e as contradições antes de levá-las ao usuário.
2. **Pergunte no máximo oito**, em duas rodadas, as que mudam dinheiro, acesso ou o que o cliente vê. O resto vai para "Em aberto". Vinte perguntas seguidas fazem a pessoa responder qualquer coisa.
3. **Explique cada pergunta em linguagem comum**, dizendo como é hoje.
4. **Grave.** O que o usuário decidiu diferente do código vira `D` e uma decisão. O que é defeito vira "Defeitos conhecidos"; não corrija aqui.
5. **Resposta que abre outra dúvida** também vai para "Em aberto", com a pergunta já escrita.

O que o código faz não é automaticamente o que o sistema deveria fazer. Um bug documentado como requisito vira regra, e o próximo agente vai protegê-lo.

### 6. Documentação antiga

- **Mantida:** entra no `docs/README.md` com o caminho dela. Não copie o conteúdo, para não haver duas versões.
- **Trazida:** confira com o código antes, escreva no lugar novo e deixe no antigo uma linha apontando para ele.
- **Gigante, misturando regra, histórico e plano:** proponha dividir. O que ainda é plano ou risco vai para `docs/projeto/` (`roadmap.md`, `riscos-em-aberto.md`); o histórico vai para `docs/memoria/`, com uma nota no topo dizendo que é histórico. Faça assim:
  1. Procure no projeto quem cita o documento e como (nome, número da seção). No lugar dele fica um resumo com links que **conserva os números das seções**.
  2. Divida com `scripts/divide_documento.py`, desta skill. Ele confere que nenhuma linha sumiu ou se repetiu e prova que as partes, juntas, são iguais ao original. Não divida copiando à mão nem resumindo.
  3. Só depois da prova, troque o original pelo resumo e ajuste os links internos.
  4. As regras passam para `requisitos/` aos poucos, módulo a módulo, conferidas no código.
- **Velha ou errada:** avise no índice ("desatualizado, vale o código") e proponha apagar. Só apague ou mova com o sim do usuário.

### 7. Fechar

Confira por script, não no olho: todo link dos documentos novos abre, todo arquivo citado existe e `git diff` não mostra nada fora da documentação.

Feche o `docs/README.md` com a situação de cada módulo. É o que permite continuar em outra sessão sem recomeçar:

```markdown
## Situação dos módulos
| Módulo | Requisitos | Contratos | Observação |
|---|---|---|---|
| pedidos | pronto | pronto | |
| estoque | parcial | falta | 3 perguntas em aberto em requisitos/estoque.md |
| relatórios | só no código | falta | |
```

Mostre ao usuário o que foi criado, o que ficou em aberto e os pontos de atenção que o tech lead achou.

### O que não fazer aqui

- **Não refatorar nem "padronizar" o código.** Código antigo fica como está e muda quando uma tarefa passar por ele. Se valer uma reforma, é outra demanda, com plano próprio.
- **Não inventar o passado.** Sem registro do motivo, escreva "motivo não registrado".
- **Não travar a demanda do usuário** para documentar o que ela não toca.

Se um projeto tiver **parte** da estrutura, não recomece: veja no índice o que falta e continue dali.
