# Modelos do tech lead

## Passagem do desenho técnico

Arquivo: `docs/memoria/passagens/AAAA-MM-DD-<assunto>-tech-lead.md`

Segue o formato de passagem do time (o que fiz, por quê, o que descartei, o que não verifiquei, o que o próximo precisa saber, arquivos afetados), com estas seções no lugar de "O que fiz":

```markdown
# Passagem: tech lead · <assunto>

Data: AAAA-MM-DD · Plano: docs/memoria/planos/<arquivo>.md
Status: concluído | bloqueado

## Molde seguido
<O caso parecido já existente no projeto que serviu de modelo, com caminho.>

## Modelo de dados
<Tabelas e campos novos ou alterados, tipos, restrições, índices. Migração: o que acontece com os registros existentes. Ou "sem mudança".>

## Contrato
<Uma seção por rota, no formato abaixo.>

## Tecnologia
<Escolhas novas, cada uma com: problema que resolve, alternativas comparadas, custo, saúde, o que substitui, e o link da decisão em docs/memoria/decisoes/. Ou "nenhuma: usa o que o projeto já tem".>

## Tarefas
Uma seção por tarefa, no formato abaixo. Back: B1, B2... Front: F1, F2...
O front trabalha contra o contrato com dados simulados até a rota existir e troca pela chamada real na última tarefa.

### B1 · <objetivo em uma frase>
- Modelo: haiku | sonnet | opus (motivo, se opus)
- Depende de: <IDs ou "nada">
- Arquivos: <caminho — criar | alterar> (cada arquivo é de uma tarefa só; o que back e front dividem vai para uma tarefa de integração, depois das duas)
- Molde: <arquivo do projeto que serve de exemplo, e o que copiar dele>
- Assinaturas e tipos:
  - `<nome da função ou componente>(<parâmetros com tipo>): <retorno>`
  - <campos, nomes de tabela, nomes de rota>
- Passos:
  1. <passo concreto>
  2. <passo concreto>
- Armadilhas: <o que parece certo e não é neste projeto>
- Testes: <o que testar e onde>
- Pronto quando: <comando ou teste que comprova>

## Testes esperados
- Back: <o que testar>
- Front: <o que testar>
- QA: <critérios de aceite que precisam ser verificados com o sistema rodando>

## Riscos
- <Risco> — <como o desenho se protege>

## Por quê
- <Motivo das escolhas que não eram óbvias>

## O que descartei
- <Alternativa — motivo>

## O que não verifiquei
- <O que ficou sem conferir no código>

## Mudanças na documentação
<Texto pronto para a analista aplicar quando a entrega for aprovada. Uma entrada por arquivo, ou "nenhuma".>
- `docs/projeto/mapa.md`: <linha ou seção nova, como deve ficar>
- `docs/projeto/arquitetura.md`: <o que muda>
- `docs/projeto/contratos/<modulo>.md`: <rotas que passam de proposto para vigente>

## O que o próximo precisa saber
- <Armadilhas, nomes, detalhes que os devs não podem perder>

## Dúvidas respondidas
<Preenchida durante a implementação.>
### AAAA-MM-DD · <dev back | dev front> · <tarefa>
- Pergunta:
- Resposta:
- Por quê:
- Mudou o desenho: não | sim — <o que mudou e quem foi afetado>
```

## Decisão técnica

Arquivo: `docs/memoria/decisoes/AAAA-MM-DD-<assunto>.md`, no formato de decisão do time, com estes campos a mais quando for escolha de tecnologia:

```markdown
## Comparação
| Opção | Resolve o problema? | Custo (peso, desempenho, aprendizado) | Saúde (manutenção, licença, segurança) |
|---|---|---|---|
| <escolhida> | | | |
| <alternativa> | | | |
| Não usar nada | | | |

## Fontes consultadas
- <documentação oficial, versão e data da consulta>

## Aprovação
<"aprovada pelo usuário em AAAA-MM-DD" para escolha difícil de desfazer, ou "decisão do tech lead: escopo localizado">
```

## Contrato de uma rota

Use um formato independente de linguagem. Se o projeto já usa OpenAPI, tipos compartilhados ou outro padrão, escreva lá e só aponte o caminho na passagem.

```markdown
### POST /pedidos/{id}/cancelamento

Situação: proposto | vigente
Permissão: cliente dono do pedido; admin
Requisitos: RF-PED-012, RN-PED-004

Entrada:
| Campo | Tipo | Obrigatório | Regra |
|---|---|---|---|
| motivo | texto | sim | 5 a 500 caracteres |

Saída (200):
| Campo | Tipo | Observação |
|---|---|---|
| id | inteiro | |
| status | texto | sempre "cancelado" |
| reembolso | objeto ou nulo | nulo quando não houve pagamento |

Erros:
| Status | Código | Quando | Mensagem para o usuário |
|---|---|---|---|
| 403 | PEDIDO_DE_OUTRO_CLIENTE | o pedido não é do cliente logado | Você não pode cancelar este pedido. |
| 409 | PRAZO_ENCERRADO | passou do prazo de cancelamento | O prazo para cancelar este pedido terminou. |
| 422 | MOTIVO_INVALIDO | motivo vazio ou fora do tamanho | Conte em poucas palavras por que está cancelando. |

Exemplo:
Entrada: { "motivo": "Pedi o endereço errado" }
Saída: { "id": 381, "status": "cancelado", "reembolso": { "valor": 45.90 } }
```

Os códigos de erro são para o front decidir o que mostrar; a mensagem é a sugestão alinhada com o que o designer definiu nos estados de erro. Se o designer já escreveu o texto, use o dele.

## docs/projeto/mapa.md

Responde duas perguntas: **onde fica** e **o que quebra se eu mudar**. É o documento mais usado do time, então precisa caber numa leitura rápida.

```markdown
# Mapa do código

Conferido em: AAAA-MM-DD, no commit <código curto>

## Pontos de entrada
- <ex.: API> — `<caminho>` · sobe com `<comando>`
- <ex.: site> — `<caminho>` · sobe com `<comando>`

## Módulos
| Módulo | O que faz | Onde fica | Depende de | Quem depende dele |
|---|---|---|---|---|
| <pedidos> | <uma linha> | `<pastas ou arquivos principais>` | <estoque, pagamento> | <relatórios> |

## Se mudar isto, confira aquilo
| Se mudar | Confira também | Por quê |
|---|---|---|
| `<função, tabela ou tipo compartilhado>` | `<quem usa>` | <o que quebra> |

## Onde fazer cada coisa
| Quero | Siga o exemplo de |
|---|---|
| Criar uma rota | `<arquivo molde>` |
| Criar uma tela | `<arquivo molde>` |
| Criar uma tabela ou campo | `<migração molde>` |
| Escrever um teste | `<teste molde>` |

## Dados
| Tabela ou coleção | Dono | Quem mais lê ou grava |
|---|---|---|

## Pontos de atenção
- <parte frágil, sem teste ou com dois padrões convivendo> — `<caminho>`

## Não confirmado
- <o que não deu para verificar no código>
```

Tire a seção que não se aplica. Em projeto grande, mantenha aqui só a tabela geral e crie `mapa-<modulo>.md` para o módulo que precisar de detalhe.

Ao aplicar uma mudança, atualize a linha do módulo e a data com o commit.

## docs/projeto/arquitetura.md

```markdown
# Arquitetura

Última atualização: AAAA-MM-DD

## Visão geral
<Como as partes se conectam, em poucas linhas.>

## Stack
| Peça | Tecnologia e versão | Por quê | Decisão |
|---|---|---|---|
| <ex.: banco> | <ex.: PostgreSQL 17> | <motivo em uma linha> | <caminho da decisão, se houver> |

## Estrutura e camadas
<Onde fica cada tipo de coisa e quem pode chamar quem.>

## Padrões
<Como o projeto faz validação, tratamento de erro, autenticação, acesso a dados, nomes. Um exemplo de caminho para cada.>

## Padrão para código novo
<Só quando convivem dois ou mais jeitos de fazer a mesma coisa.>
| Assunto | Jeitos que existem | Código novo segue | Exemplo |
|---|---|---|---|
| <validação> | <na rota; com esquema> | <com esquema> | `<arquivo>` |

O código antigo fica como está e muda quando uma tarefa passar por ele.

## Integrações
<Serviços externos, para que servem, onde estão no código.>

## Decisões vigentes
- <Decisão> — docs/memoria/decisoes/<arquivo>.md
```

Escreva o que é verdade hoje. O histórico de por que mudou fica nas decisões.

## docs/projeto/contratos/

Um arquivo por módulo (`contratos/<modulo>.md`), com as rotas no formato acima. Rota removida continua no arquivo marcada como `Removida em AAAA-MM-DD (plano: <arquivo>)`.
