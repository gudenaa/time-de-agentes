# Formatos do revisor

## Problema

```markdown
### P1 · <o que dá errado e em que situação>
- Impede: sim | não (sugestão) · Certeza: confirmado | provável (<o que falta para provar>)
- Onde: `<arquivo>:<linha>`
- Situação: <entrada ou sequência concreta>
- Consequência: <o que acontece de errado, e para quem>
- Descumpre: <critério, contrato, regra do projeto, ou "qualidade geral">
- Caminho da correção: <uma frase> · Quem corrige: dev back | dev front | tech lead
```

Um problema por item, do mais grave para o menos. A mesma causa em vários lugares é um problema com vários `Onde`.

## Passagem do revisor (dentro do time)

Arquivo: `docs/memoria/passagens/AAAA-MM-DD-<assunto>-revisor.md`

```markdown
# Passagem: revisor · <assunto>

Data: AAAA-MM-DD · Plano: docs/memoria/planos/<arquivo>.md
Status: aprovado | reprovado | bloqueado
Revisão: 1ª | 2ª | 3ª · Arquivos lidos: <todos os que mudaram>

## Critérios de aceite
| Critério | Onde é cumprido | Resultado |
|---|---|---|
| <texto do plano> | `<arquivo>:<linha>` | cumprido / não cumprido / só o QA confirma |

## Conferências
| Conferência | O que olhei | Resultado |
|---|---|---|
| Pedido × código | | ok / P<n> / não se aplica |
| Contrato × código | | |
| Quem já usava | <funções alteradas e os usos encontrados> | |
| Escopo | | |
| Dado de fora | | |
| Caminho de erro | | |
| Ao mesmo tempo | | |
| Testes | <quais li e se falhariam> | |
| Definição de pronto executada | <tabela abaixo> | |

## Problemas
<no formato acima, ou "nenhum">

## Sugestões
- <até cinco, ou "nenhuma">

## Verificações executadas
<saída de `verifica.py`, colada sem edição. Sem comando declarado: "Nenhuma verificação automática: <motivo>".>

| Comando | Código de saída | Resultado |
|---|---|---|
| `<comando>` | 0 | passou |

## Outras provas que rodei
- `<comando ou script de prova>` — <resultado>

## O que não verifiquei
- <o quê e o impedimento>

## O que o QA deve olhar com atenção
- <situação concreta>
```

Em mudança de poucas linhas, a tabela de conferências pode ter uma linha só para as que não se aplicam. A seção "Verificações executadas" nunca pode faltar: um hook não deixa o QA começar sem ela.
Só escreva `Status: aprovado` com todos os códigos de saída iguais a 0.

Resposta para quem chamou: até 12 linhas, começando por APROVADO, REPROVADO ou STATUS: bloqueado, com um problema por linha, o que não foi verificado e o caminho da passagem.

## Conversa direta com o usuário

Sem passagem e sem tabelas: o veredito ("pode seguir" ou "não ainda"), os problemas do mais grave para o menos com arquivo e linha, até cinco sugestões, e o que não verificou.
