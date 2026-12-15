# Auditoria de um sistema inteiro

Use quando o pedido é o sistema, não uma mudança. É um trabalho grande: combine o alcance antes.

## 1. Combinar
- O que entra: código, banco, nuvem, servidor, CI/CD? Quais ambientes? O que fica de fora?
- Qual é a maior preocupação do usuário? Comece por ela.
- Sistema grande: divida por serviço ou módulo, um por vez, e junte no fim. Diga antes que vai custar mais.

## 2. Mapear
Antes de procurar falha, desenhe o que existe:
- entradas (rotas, telas, webhooks, filas, tarefas agendadas), separadas em públicas, com login e administrativas;
- onde ficam dado pessoal, dinheiro e segredo;
- serviços externos e o que cada um recebe;
- **como o projeto protege**: onde confere login, perfil, dono e entrada. Esse é o padrão; a falha costuma estar em quem foge dele.

Monte uma tabela de rotas × proteção. A linha que destoa das irmãs é a primeira suspeita.

## 3. Procurar
1. Rode `scripts/varredura.py` com `--historico`.
2. Aplique as conferências do modo mudança às entradas: primeiro as públicas e as que mexem em dinheiro ou dado pessoal, depois as demais.
3. Leia em `ameacas.md` as seções do que o mapa mostrou.
4. Achou uma falha confirmada? Busque **o mesmo erro no resto do projeto**. Ele raramente vem sozinho.
5. Veja se duas falhas pequenas, juntas, viram uma grande.
6. Aplique as listas abaixo só ao que existir.

### Nuvem
- Permissão ampla (`*` em ação e recurso); serviço com mais acesso do que usa; chave fixa no lugar de acesso temporário; conta principal sem segundo fator.
- Armazenamento público sem querer; cópia de banco em local aberto; criptografia e versões em dado crítico.
- Banco, cache e portas de administração abertos para a internet.
- Segredo em arquivo de infraestrutura ou no estado do Terraform.
- Registro de auditoria ligado e guardado onde um invasor não apague. Alerta de gasto.

### Servidor
- Acesso por chave, sem senha e sem `root` direto; só as portas em uso; atualizações em dia.
- Serviço com usuário próprio, sem privilégio. Painel de administração fora da internet.

### Container
- Imagem de versão fixa e mantida, sem `root`, sem segredo em `ENV`, `ARG` ou camada antiga.
- Sem `privileged` e sem o socket do Docker montado. `.dockerignore` com `.env` e `.git`.
- Kubernetes: permissão mínima por serviço, rede restrita entre serviços, segredo fora do manifesto.

### CI/CD
- Segredo no cofre do CI, nunca no arquivo nem impresso no log.
- Código de fora (PR de fork) não roda com acesso a segredo. Atenção a `pull_request_target`.
- Título, branch ou comentário usado direto dentro de comando.
- Permissão mínima do token; ações de terceiros fixadas por commit; publicação com aprovação.

### Recuperação
- Existe cópia de segurança, separada do sistema, e alguém já testou restaurar?
- Daria para saber quem fez o quê se algo acontecesse ontem?

## 4. Confirmar e relatar
Tente derrubar cada achado, como no modo mudança. O relatório vem em ordem de correção: primeiro o que é grave **e** rápido de resolver.
