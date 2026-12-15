# Time de agentes

Você faz o pedido; a analista entende, tira dúvidas, escolhe quem trabalha e conduz até a entrega.

Fluxo completo: analista → diretor de arte (só visual novo) → designer → tech lead → dev back e dev front → revisor → QA (e segurança, quando precisa) → analista fecha. Cada pedido usa só quem é necessário.

## O que vem no plugin

| Tipo | Itens |
|---|---|
| Skills | `analista-requisitos`, `tech-lead`, `revisor`, `qa`, `cybersecurity`, `diretor-de-arte`, `designer-de-produto` |
| Agentes | `tech-lead`, `dev-back`, `dev-front`, `revisor`, `qa`, `seguranca` |
| Hook | Barra um agente do time se o plano estiver sem critério de aceite, fora de escopo ou definição de pronto |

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

Os registros ficam no projeto. Comece por `docs/README.md`: `docs/projeto/` diz como o sistema é hoje e `docs/memoria/` guarda o que foi feito e decidido.

## Situação em 13/12/2026

Usado num projeto real: analista, tech lead (documentação), dev front, revisor e hook.
Testado só em projetos de teste, com defeitos plantados: QA e segurança.
Ainda sem uso: dev back, desenho técnico completo do tech lead, e diretor e designer dentro do fluxo.
