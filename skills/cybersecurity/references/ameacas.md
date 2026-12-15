# Ameaças por assunto

Leia só as seções do que está em análise. São perguntas para investigar, não achados prontos.

## Login e sessão
- Senha guardada com argon2, bcrypt ou scrypt? Comparação de token em tempo constante?
- Há limite de tentativas por conta **e** por origem, em login, código e recuperação?
- "Usuário não existe" e "senha errada" respondem igual, no texto, no status e no tempo?
- A sessão muda de identificador ao entrar e morre no servidor ao sair, trocar a senha ou perder o acesso?
- Cookie com `HttpOnly`, `Secure` e `SameSite`? Ação que muda dado por cookie está protegida contra pedido forjado por outro site?
- JWT: algoritmo fixado no servidor, assinatura, prazo, emissor e destino conferidos? Perfil dentro do token continua valendo depois de revogado?

## Recuperação de senha, convite e código
- Token aleatório de verdade (`crypto.randomBytes`, `secrets`), nunca `Math.random`, data ou sequência.
- Guardado com hash, com prazo curto, de uso único, e cancelado ao pedir outro.
- O token volta na resposta, no log ou num endereço que vaza para outro site?
- O link usa o domínio configurado ou o cabeçalho `Host`, que o atacante controla?
- Trocar a senha encerra as outras sessões?

## Permissão e vários clientes no mesmo sistema
- O filtro por dono ou empresa está na consulta, e não só na tela?
- Vale também para exportação, busca, contagem, arquivo, tarefa em segundo plano e cache?
- O código da empresa vem da sessão ou do pedido?
- Supabase, Firebase e parecidos: a regra por linha está ligada em **toda** tabela exposta? A chave de administrador está só no servidor?
- Código difícil de adivinhar reduz o risco, mas não substitui a checagem.

## Injeção
- **Banco:** valor sempre por parâmetro. Nome de coluna e ordenação vêm de lista fixa? Em NoSQL, um objeto no lugar do texto muda a consulta?
- **HTML:** `innerHTML`, `dangerouslySetInnerHTML`, `v-html` ou `|safe` com dado de usuário. Link `javascript:`? Markdown convertido é limpo?
- **Comando:** nunca montar texto para o shell; lista de argumentos, e cuidado com valor que começa com `-`.
- **Modelo de página e desserialização:** texto do usuário virando modelo, `eval`, `pickle`, YAML inseguro.

## Arquivo
- **Caminho:** nome vindo do usuário com `../` ou caminho absoluto. O caminho final é conferido depois de resolvido?
- **Envio:** tipo conferido pelo conteúdo, limite de tamanho, nome gerado pelo servidor, guardado fora da pasta pública, servido como download. SVG e HTML executam script.
- **Compactado:** caminho dentro do zip e tamanho depois de aberto.
- **Acesso:** quem tem o link baixa? Deveria? O link expira?

## Servidor que chama endereço do usuário
- Só destinos de uma lista? Bloqueia rede interna, `localhost` e o endereço de metadados da nuvem, inclusive depois de redirecionamento?

## Pagamento e dinheiro
- Preço, desconto, frete e total calculados no servidor.
- Quantidade negativa, zero ou enorme; cupom repetido; estorno duplo; moeda trocada.
- A confirmação vem do provedor, com assinatura e valor conferidos, nunca da tela de "sucesso".
- Cada aviso de pagamento é processado uma vez só.
- Dado de cartão não passa nem fica no sistema.

## Webhook e integração
- Assinatura conferida sobre o corpo original, com prazo contra repetição?
- Processamento que aguenta aviso repetido e fora de ordem?
- A resposta do serviço externo é validada como entrada não confiável?

## Regra de negócio
- Dá para pular etapa chamando a última rota direto?
- Duas chamadas ao mesmo tempo passam pela mesma conferência (saldo, estoque, limite, cupom)?
- Quem ganha ao cancelar, repetir, dividir ou juntar operações?
- Limite por pessoa burlado com várias contas?

## Dado pessoal e LGPD
Aponte o risco técnico; a interpretação jurídica é de um advogado ou do encarregado de dados.
- **Necessidade:** cada dado coletado tem uso real? O que sobra não deveria ser pedido.
- **Finalidade:** o dado está sendo usado para algo que a pessoa não foi informada?
- **Sensível** (saúde, biometria, religião) ou de criança: acesso mais restrito e registro de quem viu?
- **Direitos:** dá para ver, corrigir, exportar e apagar os dados de uma pessoa, inclusive em backup, log e serviço externo?
- **Retenção:** há prazo para apagar?
- **Terceiros:** quais serviços recebem o dado, e só o necessário? Vai em ferramenta de erro, análise ou IA?
- **Resposta da API:** devolve só os campos que a tela usa?
- **Incidente:** com risco relevante às pessoas, a ANPD e os afetados precisam ser comunicados em prazo curto (3 dias úteis pela Resolução 15/2024; confirme a regra vigente). Avise o usuário na hora.

## Recurso com IA
- Texto de usuário, página, e-mail ou documento pode dar ordem ao modelo? Parta do princípio de que sim.
- O que o modelo **pode fazer** com isso? Cada ferramenta confere a permissão do usuário, não a do sistema?
- Ação que gasta, apaga, envia ou publica pede confirmação?
- A resposta do modelo é tratada como entrada não confiável antes de virar HTML, SQL ou comando?
- O contexto mistura dado de clientes diferentes? As instruções internas têm segredo?
- Há limite de uso por pessoa, para não virar conta alta?

## Dependência e cadeia de fornecimento
- Pacote novo: nome certo (e não um parecido), mantido, com arquivo de travamento de versão?
- Script que roda na instalação? Ação de CI fixada por código do commit?
- Falha conhecida: o projeto usa mesmo a parte afetada, em produção?

## Configuração e erro
- CORS com credencial aceitando qualquer origem ou devolvendo a origem recebida.
- Modo de depuração, painel, `.git`, `.env`, mapa de código ou documentação interna expostos.
- Erro que mostra consulta, caminho ou versão. Erro na checagem de permissão **libera** em vez de negar?
- Log com senha, token, CPF ou corpo inteiro do pedido.
