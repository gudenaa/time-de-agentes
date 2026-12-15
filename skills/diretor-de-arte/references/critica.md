# O laudo — como criticar

## O que faz um achado valer

A diferença entre crítica de design que muda alguma coisa e crítica que é ignorada é uma só: **o achado nomeia o custo em quem usa**. Sem isso, quem recebe não consegue priorizar, e não priorizar é o mesmo que descartar.

| Ruído | Achado |
|---|---|
| "O contraste está baixo nos textos secundários." | "O endereço aparece em cinza 4.1:1 sobre branco. O entregador lê isso no sol, na moto, com o celular na mão — é a informação mais crítica da tela e é a menos legível." |
| "Faltam estados de loading." | "Entre tocar em *Confirmar* e a tela mudar não acontece nada por ~800ms. Em conexão ruim a pessoa toca de novo — o pedido duplicado que vocês veem no suporte nasce aqui." |
| "A tipografia poderia ser melhor." | "Título, preço e descrição estão todos em 16px/regular. Não existe hierarquia de preço num app onde o preço é a decisão. O olho tem que ler pra descobrir o que importa, em vez de ver." |
| "Poderia ter mais personalidade." | "Tirando a logo, essa home é indistinguível de qualquer template de delivery de 2021. Isso custa em confiança: o produto parece de terceiros, não do restaurante." |

Note o padrão: **onde** exatamente, **o que** acontece com uma pessoa real, **por que** isso importa pro negócio ou pro trabalho dela. Três coisas, uma frase ou duas.

Ranqueie por dano, não por facilidade de conserto e não por ordem de leitura da tela. O primeiro item do laudo tem que ser a coisa que mais custa, mesmo que seja a mais cara de arrumar — e principalmente se for.

## As lentes

Passe estas lentes em cima do que você viu no recon. **Não é checklist pra preencher.** Reporte só onde tem algo real; oito achados médios enterram os dois que importavam. De três a sete achados é um bom laudo — mais que isso e você está listando, não julgando.

**1. Hierarquia.** O olho sabe onde ir sem ler? A coisa mais importante da tela é a mais forte visualmente? Hierarquia se faz com tamanho, peso, cor, espaço e posição — usar todos ao mesmo tempo em tudo é o mesmo que não usar nenhum.

**2. Tipografia.** Existe escala, ou existem tamanhos? Os pesos são escolhidos ou herdados? Medida de linha entre 45 e 75 caracteres em texto corrido? Entrelinha proporcional ao tamanho (títulos grandes precisam de *menos* entrelinha relativa, não mais)? Números tabulares onde há coluna de valores? Uma família só não é pecado — família só, num peso só, sem escala, é.

**3. Cor.** Sistema ou paleta? A cor carrega significado consistente (status, ação, perigo) ou decora? Quantos cinzas diferentes fazem o mesmo trabalho? A cor de marca aparece onde importa ou está espalhada até virar ruído? Contraste passa AA — e AAA nas superfícies de campo?

**4. Espaço e ritmo.** Existe escala de espaçamento, ou os paddings foram decididos um a um? O agrupamento por proximidade corresponde ao agrupamento lógico (proximidade é a ferramenta de agrupamento mais forte que existe e a mais desperdiçada)? Tem branco morto no meio ou aperto nas bordas?

**5. Superfície e profundidade.** Raio, sombra, borda e elevação seguem um sistema? Card com sombra, card com borda e card com fundo cinza na mesma tela dizem que ninguém decidiu o que é um card. Profundidade deve encodar prioridade, não gosto.

**6. Movimento.** Existe? Encoda mudança de estado ou é enfeite? Durações são coerentes entre si? Transições contam de onde a coisa veio, ou tudo aparece do nada? E o contrário: tem animação demais, atrasando quem só quer trabalhar? `prefers-reduced-motion` respeitado?

**7. Estados.** Vazio, carregando, erro, sucesso, parcial, offline, sem permissão. Estado vazio genérico ("Nenhum item encontrado") é oportunidade jogada fora — é o momento em que a pessoa mais precisa de direção. Erro que não diz o que fazer é erro que vira ticket de suporte.

**8. Densidade x contexto.** Cruze com o ciclo de uso. Tela de operação com espaçamento de landing obriga scroll onde deveria caber tudo. Tela de campo com densidade de dashboard é impossível de tocar em movimento.

**9. Conteúdo e voz.** Rótulos nomeiam o que a pessoa controla, ou o que o sistema faz por dentro? O botão que diz "Publicar" produz uma confirmação que diz "Publicado", ou vira "Enviado com sucesso"? Números têm unidade e formato consistentes? Texto genérico ("Bem-vindo à nossa plataforma") é design ruim tanto quanto espaçamento ruim.

**10. Assinatura.** Cubra a logo. Dá pra saber de quem é? Se não dá, esse é um achado — e normalmente é o achado que a pessoa mais quer ouvir e menos espera.

**11. Piso de acessibilidade.** Foco visível, alvo de 44px onde há dedo, contraste, ordem de tabulação, `alt` em imagem que informa. Não elogie quem cumpriu; nomeie quem não cumpriu, sem sermão. Uma linha por item.

## Formato do laudo

Use exatamente esta estrutura. Ela funciona porque entrega o veredito antes do argumento — quem lê decide em dez segundos se vai discordar, e aí lê o resto sabendo do que discorda.

```markdown
## Veredito

[Uma frase. Sem hedge. "Funciona e é esquecível" é um veredito.
"Há oportunidades de melhoria em alguns pontos" não é.]

## O que já está de pé

[Uma a três linhas, verdadeiras e específicas. Se o fluxo de checkout é
bom, diga que é bom e diga por quê. Isso não é cortesia — é o que
estabelece que você olhou de verdade, e é o que a direção não vai quebrar.]

## Diagnóstico

### 1. [Título do achado, afirmativo]
**Onde:** [tela / componente / arquivo:linha]
**O que acontece:** [o comportamento observado, concreto]
**Quanto custa:** [efeito em quem usa ou no negócio]
**Saída:** [a direção do conserto — não o código]

### 2. ...

[3 a 7 achados, ranqueados por dano.]

## A causa de fundo

[O problema único que explica a maioria dos achados acima. Quase sempre é
um destes: não existe sistema de tokens; ninguém decidiu a hierarquia
tipográfica; a tela foi montada componente a componente sem um todo; ou a
mesma linguagem visual foi aplicada a contextos de uso opostos.
Nomear isso vale mais que os sete achados juntos.]

## Direção proposta

[Aponta para a seção seguinte / para o Artifact e o protótipo.]
```

## Erros de crítico

**Confundir gosto com diagnóstico.** "Não gosto de roxo" não é achado. "O roxo aqui compete com a cor de status de pedido atrasado, então dois vermelhos-arroxeados na mesma tela significam coisas diferentes" é.

**Criticar o que o briefing decidiu.** Se a marca já tem cor definida, a cor não está em julgamento — o uso dela está.

**Empilhar achados menores pra parecer rigoroso.** Um laudo com quinze itens tem dois lidos.

**Amaciar por antecipação.** Não escreva "talvez fosse interessante considerar". Você é o diretor de arte; escreva a posição. A pessoa é adulta e pode discordar.

**Esquecer que alguém fez aquilo.** Duro com o trabalho, respeitoso com quem trabalhou. Nunca ironia sobre a competência de quem escreveu o código.
