# Formatos

## Achado

```markdown
### S1 · <o que um atacante consegue fazer>
- Gravidade: crítica | alta | média | baixa · Certeza: confirmado | provável (<o que falta>)
- Onde: `<arquivo>:<linha>`
- Quem ataca: <visitante | usuário comum | outro cliente | ...>
- Como: <passos concretos, da entrada ao resultado>
- Estrago: <o que ele vê, muda ou ganha, e quantas pessoas atinge>
- Prova: <o que rodei localmente e o resultado, ou o caminho no código>
- Correção: <o que mudar, no padrão do projeto> · Quem corrige: dev back | dev front | tech lead | usuário
- Teste que protege: <a situação que um teste automático deve cobrir>
```

A mesma causa em vários lugares é um achado com vários `Onde`. Segredo aparece só como tipo, local e os 4 primeiros caracteres.

## Passagem (dentro do time)

Arquivo: `docs/memoria/passagens/AAAA-MM-DD-<assunto>-seguranca.md`

```markdown
# Passagem: segurança · <assunto>

Data: AAAA-MM-DD · Plano: docs/memoria/planos/<arquivo>.md
Status: aprovado | reprovado | bloqueado
Arquivos lidos: <todos os que mudaram, e os vizinhos que importam>

## O que está em jogo
- Proteger: <...> · Quem atacaria: <...> · Entradas novas ou alteradas: <...>

## Conferências
| Conferência | O que olhei | Resultado |
|---|---|---|
| Proteção que sumiu | | ok / S<n> / não se aplica |
| Acesso por registro | | |
| Acesso por função | | |
| Entrada até o estrago | | |
| Campo a mais | | |
| Regra de negócio | | |
| Segredo e dado pessoal | | |
| Credencial e token | | |
| Dado pessoal (LGPD) | | |
| Dependências (SCA) | | |
| Quem mais é afetado | | |

## Achados
<do mais grave para o menos, ou "nenhum">

## Descartados
- <o que parecia falha e por que não é>

## Varredura
- <o que rodou, o que não estava instalado, o resultado>

## Dependências
| Pacote | Versão | Vulnerabilidade | Corrigida em | O sistema chama esse código? | Gravidade |
|---|---|---|---|---|---|
<ou "nenhuma encontrada", ou "não rodou: <motivo>">

## O que não verifiquei
- <o quê, o impedimento e o risco>
```

Resposta para quem chamou: até 12 linhas, começando por APROVADO, REPROVADO ou STATUS: bloqueado, com um achado por linha, o que não foi verificado e o caminho da passagem.

## Auditoria completa

Pergunte onde salvar; se for dentro do projeto, avise que o arquivo descreve falhas abertas e não deve ir para repositório público.

```markdown
# Auditoria de segurança · <sistema>

Data · O que foi coberto · O que ficou de fora e por quê

## Em resumo
<o estado geral e o risco mais urgente, em linguagem simples>

## Corrigir nesta ordem
| # | Gravidade | O que um atacante consegue | Onde | Esforço |
|---|---|---|---|---|

## Mapa do sistema
<entradas, dados valiosos, serviços externos, tabela de rotas × proteção>

## Achados
## Melhorias (sem ataque direto)
## Descartados
## Varredura
## O que não verifiquei
```

## Conversa direta
O veredito em uma frase, os achados do mais grave para o menos (o que o atacante consegue, onde, como corrigir) e o que não verificou. Sem passagem.
