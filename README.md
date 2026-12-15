# Time de agentes

Você faz o pedido; a analista entende, tira dúvidas, escolhe quem trabalha e conduz até a entrega.

Fluxo completo: analista → diretor de arte (só visual novo) → designer → tech lead → dev back e dev front → revisor → QA (e segurança, quando precisa) → analista fecha. Cada pedido usa só quem é necessário.

## O que vem no plugin

| Tipo | Itens |
|---|---|
| Skills | `analista-requisitos`, `tech-lead`, `revisor`, `qa`, `cybersecurity`, `diretor-de-arte`, `designer-de-produto` |
| Agentes | `tech-lead`, `dev-back`, `dev-front`, `revisor`, `qa`, `seguranca` |
| Hooks | Antes do agente: barra se o plano estiver sem critério de aceite, fora de escopo ou definição de pronto; barra o QA e a segurança se o revisor não aprovou com as verificações rodadas; barra devs de back e front que mexem no mesmo arquivo. Depois do agente: grava o registro de auditoria |
| Scripts | `verifica.py` (roda a definição de pronto e devolve a evidência), `varredura.py` (segredos e dependências vulneráveis), `divide_documento.py` |
| Modelos | `templates/verifica-ci.yml`: o mesmo gatekeeper no CI do GitHub |

Dev back e dev front não têm skill: as instruções estão no agente, e os padrões vêm do projeto e do tech lead.

## Instalar

Precisa do Claude Code e do Python 3, com o comando `python` funcionando no terminal. Sem o Python, tudo funciona, menos o hook e os scripts.

**Pelo GitHub**, com uma conta que tenha acesso ao repositório:

```
claude plugin marketplace add gudenaa/time-de-agentes
claude plugin install time-de-agentes@time-de-agentes-local
```

**Por uma pasta:**

1. Baixe a pasta `time-de-agentes` para um lugar fixo. O Claude Code lê o plugin direto dela: não mova nem apague.
2. No terminal, troque o caminho pelo da sua pasta:

```
claude plugin marketplace add "<caminho>/time-de-agentes"
claude plugin install time-de-agentes@time-de-agentes-local
```

3. Abra uma sessão nova.

Para experimentar sem instalar: `claude --plugin-dir "<caminho>/time-de-agentes"`.

**Se você já tem as skills, os agentes ou o hook soltos em `~/.claude/`**, tire-os depois de instalar. Com os dois, cada pedido encontra duas versões da mesma skill, e o hook roda duas vezes.

## Usar

- No projeto, peça normalmente: "quero que o cliente possa cancelar o pedido". Se a analista não entrar sozinha, use `/time-de-agentes:analista-requisitos`.
- Projeto que já começou: "coloca esse projeto na nossa estrutura". O código não muda.
- Também funcionam sozinhas: "testa essa tela" (`qa`), "revisa meu diff" ou "revisa o PR 100" (`revisor`), "isso está seguro?" (`cybersecurity`).

## Gatekeeper, paralelo seguro e auditoria

- **Evidência, não palavra.** O revisor e o QA rodam `verifica.py`, que executa os comandos declarados em `docs/projeto/definicao-de-pronto.md` e devolve a tabela com o código de saída de cada um. Comando que falha reprova. O hook só deixa o QA e a segurança começarem depois que o revisor aprovou com essa tabela na passagem.
- **No CI também.** Hook local pode ser pulado. Copie `verifica.py` para o projeto e use `templates/verifica-ci.yml` para o mesmo bloqueio no pull request.
- **Segurança.** A varredura cobre segredos (e `gitleaks`, se instalado) e dependências vulneráveis com `npm`, `pnpm`, `pip-audit`, `dotnet`, `osv-scanner` e `trivy`. As dependências só vão para a internet com autorização no briefing ou no `CLAUDE.md`. A conferência de dado pessoal (LGPD) faz parte de toda revisão de segurança.
- **Back e front em paralelo** exigem `Arquivos` declarados em cada tarefa e nenhum arquivo dividido. Worktree é opcional, para volume grande.
- **Auditoria.** `docs/memoria/registro-agentes.jsonl` guarda uma linha por evento (agente, plano, veredito, motivo de cada barrada), sem o texto dos briefings nem das respostas. Desligue com `TIME_DE_AGENTES_LOG=0`.

Os registros ficam no projeto. Comece por `docs/README.md`: `docs/projeto/` diz como o sistema é hoje e `docs/memoria/` guarda o que foi feito e decidido.

## Situação em 15/12/2026

Usado num projeto real: analista, tech lead (documentação), dev front, revisor e hook.
Testado só em projetos de teste, com defeitos plantados: QA e segurança.
Ainda sem uso: dev back, desenho técnico completo do tech lead, e diretor e designer dentro do fluxo.
Novidades da versão 1.2.0 (`verifica.py`, trava do revisor, conferência de arquivos em paralelo, registro de auditoria, dependências .NET e pnpm): cobertas por testes automáticos dos hooks e do script, ainda não usadas num projeto real.
