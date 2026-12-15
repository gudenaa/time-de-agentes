# A direção — construir a assinatura

O laudo é o especialista de UX falando. A direção é o artista. Se essa parte sair prudente, o trabalho inteiro foi um relatório de auditoria caro.

## A tese vem antes da cor

Comece por uma frase que não menciona nenhuma decisão visual: **o que este produto é, dito de um jeito que exclui alguma coisa.** Uma tese que serve pra qualquer concorrente não é tese.

- Fraco: "um app de delivery moderno e amigável"
- Tese: "o balcão de um armazém de bairro, onde te conhecem pelo nome — não um marketplace onde você é um CEP"

A segunda já exclui coisas: exclui a estética de plataforma neutra, exclui cards uniformes de catálogo infinito, exclui a fotografia de banco de imagens. Uma tese boa fecha portas. Se a sua não fechou nenhuma, reescreva.

Depois disso, toda decisão visual responde à tese, e você consegue justificar cada uma sem dizer "achei bonito".

## De onde vem o específico: o mundo do assunto

O antídoto contra design genérico não é ousadia, é **especificidade**. E a especificidade vem do mundo real do produto — materiais, instrumentos, artefatos, vocabulário, rituais, restrições físicas.

Cozinha profissional tem comanda de papel espetada no trilho, tíquete térmico, cronômetro, quadro branco, calor, aço escovado, a voz que canta o pedido. Estúdio de mixagem tem fader, VU meter, forma de onda, régua de tempo. Oficina tem chave numerada, ordem de serviço, graxa, torno. Contabilidade tem razão, fio duplo abaixo do total, número negativo em vermelho e entre parênteses, papel-jornal.

Passe vinte minutos listando o vocabulário material do assunto **antes** de abrir a paleta. É de lá que sai a decisão que ninguém mais teria tomado — a régua de status que se comporta como um trilho de comandas, a tabela cujo total usa fio duplo porque é assim que se fecha um livro-caixa, o tíquete que é literalmente um tíquete.

Isso é o oposto de tema decorativo. Não se trata de desenhar uma cozinha na tela; trata-se de emprestar a **lógica** de um artefato que já resolve aquele problema há cem anos.

## Referências: roube o mecanismo, não o look

A pessoa citou Awwwards e Dribbble. Use-os assim:

- Se houver rede, pesquise de verdade (WebSearch/WebFetch) e **cite o que encontrou por nome e URL**. Referência específica é argumento; "inspirado em sites premiados" é enfeite.
- Se não houver rede, cite de memória com nomes concretos — estúdios, sites, sistemas, revistas, artistas gráficos — e **diga que é de memória**. Nunca invente um prêmio, uma URL ou um ano.

E a regra que separa direção de plágio: **descreva o mecanismo, não a aparência.** Não "quero aquele visual da Locomotive"; sim "aquele site usa um único elemento persistente que atravessa todas as seções e vai mudando de papel — isso resolve continuidade sem transição de página, e aqui o pedido pode ser esse elemento".

Repertório mais largo puxa referência de fora da web: sinalização de aeroporto (Massimo Vignelli), editorial suíço, capa de disco (Blue Note, Factory Records, Hipgnosis), embalagem japonesa, mapas de metrô, cartografia antiga, manual técnico, ficha catalográfica, tipografia de bilhete de trem. Um app de delivery que empresta a lógica de um mapa de metrô é mais interessante que um app de delivery que empresta a lógica de outro app de delivery — e é aí que a assinatura nasce.

## Os tokens

Depois da tese e do repertório, e não antes, escreva o sistema. Formato exato, porque isso vai virar CSS depois:

**Cor** — 4 a 6 valores nomeados semanticamente, em hex ou OKLCH, com o papel de cada um.
```
tinta       #14110E   texto e superfícies escuras
papel       #F7F3EC   fundo
brasa       #C2410C   ação primária, único acento quente
verde-feira #1F5F3E   confirmação e status "a caminho"
fumaça      #8A8178   texto secundário, fios
```
Regras: um acento só carrega ação; status tem paleta própria e não empresta da marca; todo par texto/fundo declarado passa AA (4.5:1 em corpo, 3:1 em display) e AAA nas superfícies de campo. Se você não checou o contraste, você não escolheu a cor — arriscou.

**Tipografia** — dois a três papéis, com escala declarada.
```
display  [família]  pesos [x, y]  usada com parcimônia, só em H1/H2
corpo    [família]  400/500/600   16px base, 1.5 de entrelinha
utilidade [família mono ou grotesca condensada] números, códigos, timers
escala   12 / 14 / 16 / 20 / 28 / 40 / 64  (razão declarada)
```
A escolha do display é onde a personalidade mora — e onde o genérico mais ataca. Não repita a família que você usaria em qualquer projeto. Considere fontes variáveis (um arquivo, eixos contínuos, mais expressão por kB), e se o projeto tiver orçamento zero de fonte paga, há foundries com licenças livres de qualidade real (Fontshare, Fontsource, catálogos variáveis do Google). Declare a licença se recomendar fonte paga — proposta que a pessoa não pode usar é proposta desperdiçada.

**Espaço** — a escala e a razão. `4 / 8 / 12 / 16 / 24 / 40 / 64 / 104` com a nota de qual passo é o ritmo padrão da tela.

**Superfície** — raio, borda, sombra, elevação. Quantos níveis existem e o que cada um significa. "Dois níveis: apoiado e flutuante" é uma decisão. Cinco sombras diferentes não é.

**Movimento** — durações e curvas nomeadas, e a regra de quando movimento é permitido. `rápido 120ms` / `padrão 220ms` / `narrativo 600ms`, com uma curva por família. E a regra: movimento marca mudança de estado ou orienta no espaço; nunca decora sozinho.

## A assinatura

Um elemento. Não três. É o que faz alguém reconhecer a interface com a logo coberta, e é onde você gasta o orçamento inteiro de ousadia.

Ela precisa ser: **específica do assunto** (sai do mundo material, não do catálogo de efeitos), **funcional** (faz um trabalho que a tela precisava de qualquer jeito), e **repetível** (aparece em mais de uma tela, senão é ornamento de home).

Bons formatos de assinatura: um sistema tipográfico levado ao extremo com disciplina; um artefato do mundo do assunto virando componente de verdade; uma regra de cor que codifica estado de um jeito que ninguém mais usa; um elemento persistente que atravessa as telas mudando de papel; uma diagramação que quebra o grid num lugar só, sempre no mesmo lugar, por um motivo.

Assinatura ruim: fundo animado; grão por cima de tudo; cursor customizado; uma cor "diferentona"; um efeito que só existe na home.

## A prova de não-genérico

Faça isto por escrito, não de cabeça, e mostre no laudo:

1. Escreva em duas linhas a direção que você faria para "um app de [categoria] qualquer". Essa é a linha de base.
2. Marque os eixos em que a sua direção difere dela — precisa ser pelo menos dois, e você diz quais e por quê.
3. Cubra a logo mentalmente. Ainda dá pra saber de quem é?

Se a sua direção *é* a linha de base, você não dirigiu; reagiu. Volte à tese.

## Clichês — o que você não vai usar sem motivo

Não são proibições. São coisas caras que costumam ser escolhidas de graça. Cada uma exige uma frase de justificativa ligada à tese.

**Os três defaults de design gerado por IA** (aparecem independentemente do briefing — se o pedido pede um deles, entregue exatamente isso; se o eixo está livre, não gaste a liberdade aqui):
- creme `#F4F1EA` + serifada de alto contraste + acento terracota
- quase-preto + um acento verde-ácido ou vermelhão
- layout de jornal com fios de 1px, raio zero e colunas densas

**O pacote "site premiado":** hero em vídeo full-bleed, scroll horizontal, marquee infinito, blob que segue o cursor, grão de ruído global, display gigante com `tracking-tighter`, tudo revelando em `fade-up`, contador que sobe quando entra na viewport, preloader com porcentagem.

**Os tiques de dashboard:** três KPIs em cards iguais no topo, gradiente roxo-azul, sparkline sem eixo, ícone circular colorido em cada linha, badge arredondado pra tudo.

Um desses, escolhido porque o assunto pede, é decisão. Seis empilhados são moodboard.

## Adaptar por ciclo de uso

A direção é uma só; a temperatura muda. Escreva explicitamente como os mesmos tokens se comportam nas superfícies de **decisão**, **operação**, **campo** e **totem** (ver SKILL.md) — uma tabela com uma linha por eixo (fundo, display, corpo mínimo, uso da cor, movimento, alvo de toque) e uma coluna por ciclo. Normalmente: o display encolhe e some nas de operação, o acento fica reservado só pra ação nas de campo, a escala de espaço comprime nas densas, o movimento narrativo desaparece onde alguém trabalha, e no totem o corpo mínimo sobe enquanto o alvo de toque deixa de existir.

Um sistema que sabe se comportar diferente por contexto é o que separa design system de folha de estilo.

## Entregável desta etapa

Antes de montar o protótipo, tenha escrito:

- A tese (uma frase que exclui algo)
- Cinco a dez itens do vocabulário material do assunto
- Duas a quatro referências nomeadas, com o mecanismo que você está roubando de cada
- Os tokens completos: cor, tipo, espaço, superfície, movimento
- A assinatura, em uma frase, com onde ela aparece
- A prova de não-genérico, escrita
- A tabela de comportamento por ciclo de uso
