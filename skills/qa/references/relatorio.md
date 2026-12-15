# Relatório e defeito

## Gravidade

| Gravidade | Quando | Impede? |
|---|---|---|
| Crítica | Perda ou vazamento de dado, dinheiro errado, acesso indevido, sistema fora do ar | sim |
| Alta | Critério de aceite não cumprido, ou fluxo principal quebrado sem outro caminho | sim |
| Média | Falha em situação menos comum, ou há outro caminho | a analista ou o usuário decide; recomende |
| Baixa | Incômodo visual ou de texto | não |

Gravidade é o tamanho do estrago, não a dificuldade de corrigir. Na dúvida entre duas, diga por quê.

## Defeito

O dev precisa reproduzir sem perguntar nada.

```markdown
### D1 · <o que acontece de errado e em que situação>
- Gravidade: <crítica | alta | média | baixa> · Frequência: <sempre | N de M>
- Critério ou regra: <qual foi descumprido, ou "não previsto no plano">
- Preparação: <usuário, perfil, dados, estado do registro>
- Passos:
  1. <ação exata, com o valor usado>
- Esperado: <resultado, e de onde vem essa expectativa>
- Aconteceu: <resultado, com mensagem, status ou valor exatos>
- Evidência: <chamada e resposta, log, captura>
- Onde parece estar: <camada, e se é fato ou hipótese>
- Sugestão de teste automático: <o que cobrir e em que camada, ou "não compensa">
```

Um defeito por item. O mesmo problema em dois lugares é um defeito com dois exemplos; dois problemas na mesma tela são dois defeitos.

Antes de relatar, repita uma vez do zero: muito "defeito" é dado velho ou servidor desatualizado.

Nunca copie senha, token ou dado pessoal para a evidência.

## Passagem do QA (dentro do time)

Arquivo: `docs/memoria/passagens/AAAA-MM-DD-<assunto>-qa.md`

```markdown
# Passagem: QA · <assunto>

Data: AAAA-MM-DD · Plano: docs/memoria/planos/<arquivo>.md
Status: aprovado | reprovado | inconclusivo | bloqueado
Ambiente: <como subi, versão ou commit, navegador, usuários de teste>

## Verificações executadas
<saída de `verifica.py`, colada sem edição, ou "Nenhuma verificação automática: <motivo>".>

## Critérios de aceite
| Critério | O que fiz | O que aconteceu | Resultado |
|---|---|---|---|
| <texto do plano> | <ação> | <observado> | passou / falhou / não verificado |

## O que explorei além do plano
| Provocação | O que aconteceu | Resultado |
|---|---|---|
| <uma linha para cada item do mínimo da skill, e depois as suas> | <observado> | passou / defeito D<n> / não verificado |

## Defeitos
<no formato acima, do mais grave para o menos, ou "nenhum">

## Em volta da mudança
- <o que conferi que continua funcionando>

## O que não verifiquei
- <o quê, por quê e o risco disso>

## O que o próximo precisa saber
- <para o dev corrigir, ou para a analista fechar>
```

Resposta para quem chamou: até 12 linhas, começando por APROVADO, REPROVADO, INCONCLUSIVO ou STATUS: bloqueado, com os defeitos em uma linha cada, o que ficou sem verificar e o caminho da passagem.

## Conversa direta com o usuário

Sem passagem e sem tabela longa: o veredito, os defeitos do mais grave para o menos (com os passos), o que testou em uma ou duas linhas e o que não testou. Se o usuário quiser o card de bug, ofereça usar a `cards-ado`.

## docs/projeto/regressao.md

```markdown
# Regressão

Última atualização: AAAA-MM-DD

| Fluxo | O que conferir | Por que está aqui |
|---|---|---|
| <ex.: cancelar pedido> | <ação e resultado esperado> | <essencial, ou defeito que escapou em AAAA-MM-DD> |
```
