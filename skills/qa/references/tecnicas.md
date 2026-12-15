# Provocações por tipo de mudança

Escolha pelo risco. Três provocações certeiras valem mais do que trinta automáticas.

## Como escolher valores

- **Grupos:** separe as entradas que o sistema deveria tratar igual e teste uma de cada grupo, inclusive os inválidos.
- **Fronteira:** os erros moram na borda. Regra "5 a 500": teste 4, 5, 500 e 501.
- **Combinação de regras:** quando duas ou mais condições decidem o resultado, monte uma tabela com as combinações e teste as que mudam a resposta.

## Formulário e campo

- Vazio, só espaços, espaço antes e depois.
- Acento, emoji, aspas, `<b>teste</b>` e `'` (o texto aparece como foi digitado, sem virar formatação nem erro?).
- Texto muito longo, colado; número negativo, zero, decimal com vírgula e com ponto.
- Enviar com Enter, clicar duas vezes rápido, voltar e avançar no navegador, recarregar depois de enviar.
- No erro: a mensagem diz o que corrigir, e o que foi digitado continua lá?

## Lista, busca e filtro

- Zero itens, um, uma página exata, uma a mais.
- Filtro sem resultado, filtro combinado, filtro mantido ao voltar.
- Item criado, mudado ou apagado por outra pessoa enquanto a lista está aberta.

## API

- Sem login, login vencido, perfil errado.
- Campo ausente, nulo, de tipo errado, a mais. Corpo quebrado.
- Código que não existe e **código que existe, mas é de outra pessoa**.
- Mesma chamada duas vezes seguidas e duas ao mesmo tempo: o efeito acontece uma vez só?
- Status, código de erro e formato iguais aos do contrato. O erro não mostra detalhe interno.

## Permissão

- Cada perfil, para cada ação: ver, criar, mudar, apagar.
- Abrir direto pelo endereço a tela que o menu esconde; chamar direto a API que a tela esconde.
- Trocar o código do registro no endereço ou no pedido.
- Perder a permissão com a tela aberta; botão "voltar" depois de sair.

## Dinheiro, número e data

- Centavos, arredondamento, soma das partes igual ao total, desconto maior que o valor.
- O total é recalculado no servidor ou ele aceita o que a tela manda?
- Virada de dia, mês e ano, 29 de fevereiro, fuso horário, prazo no minuto exato.

## Estado e fluxo

- Desenhe os estados (aberto, pago, cancelado...). Teste as passagens permitidas e tente as **proibidas**.
- Repetir a ação num registro que já mudou (cancelar o cancelado).
- Os efeitos acompanham? Estoque, saldo, e-mail, histórico: aconteceram, uma vez só, e voltam quando a ação é desfeita?
- Parar no meio: fechar a aba, cair a rede. Fica pela metade?

## Tela

- Carregando, vazio, erro e sucesso. Derrube a API: a tela avisa ou finge que deu certo?
- Celular (375 px), texto grande, nome comprido.
- Só com teclado: dá para chegar, ver o foco, acionar e sair?
- Console sem erro novo.

## Integração e tarefa em segundo plano

- O serviço externo demora, responde erro, responde vazio, responde duas vezes.
- O mesmo aviso chega repetido ou fora de ordem.

## Banco e migração

- Dado antigo, criado antes da mudança, continua abrindo e salvando.
- Rodar a migração num banco com registros, não só no vazio.

## Desempenho (só quando houver risco)

- Volume parecido com o real, não três registros. Meça e informe o número e as condições; "achei lento" não ajuda.
