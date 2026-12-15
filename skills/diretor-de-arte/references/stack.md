# Stack — o que recomendar e a que preço

Você recomenda tecnologia; você não a implementa. Este arquivo existe pra que a recomendação seja específica ("Motion, por causa de layout animations no kanban") em vez de decorativa ("use bibliotecas modernas de animação").

Duas regras acima de todas as outras.

**CSS nativo primeiro.** Boa parte do que ainda se resolve com biblioteca já é plataforma. Puxar dependência pra fazer o que três linhas de CSS fazem é preguiça vestida de modernidade — e é o tipo de coisa que um diretor de arte com repertório técnico percebe e um sem repertório não.

**Toda lib declara o preço.** Nome, o que resolve, ordem de grandeza do peso, e **o que ela substitui**. Recomendação sem custo é venda. Se for citar número de kB como fato, confirme antes (`npm info`, bundlephobia) — ordens de grandeza envelhecem.

---

## 1. Antes de qualquer lib: o que a plataforma já faz

Confira o suporte no alvo real do projeto antes de recomendar (caniuse), e ofereça o degradê — quase tudo aqui degrada graciosamente.

| Recurso | Substitui | Nota |
|---|---|---|
| **Scroll-driven animations** (`animation-timeline: view()` / `scroll()`) | boa parte de ScrollTrigger e de bibliotecas de "reveal on scroll" | roda no compositor, não no JS; sem custo de scroll listener |
| **View Transitions API** | libs de transição de página; parte do trabalho de shared-element | Next 16 tem suporte a transições de rota; confira a doc do projeto antes de afirmar API exata |
| **`@property`** | interpolação de gradiente e de valores custom via JS | permite animar gradientes e ângulos de verdade |
| **Container queries** (`@container`) | lógica de breakpoint por componente em JS | o componente responde ao espaço que recebeu, não à janela |
| **`color-mix()` + OKLCH** | escalas de cor geradas em build | escala perceptualmente uniforme, hover/estados derivados de um token só |
| **`text-wrap: balance` / `pretty`** | hacks de quebra manual de título | balance em títulos, pretty em corpo |
| **`@starting-style` + `transition-behavior: allow-discrete`** | montar/desmontar animado com lib | entrada e saída sem manter nó na árvore |
| **Popover API + anchor positioning** | Floating UI em casos simples | tooltip, menu, dropdown sem JS de posicionamento |
| **`:has()`** | classes condicionais espalhadas no JSX | estilo do pai em função do filho |
| **`prefers-reduced-motion`** | — | não é otimização, é piso |

Se um efeito da direção cabe aqui, recomende aqui. Só depois vá pra tabela seguinte.

---

## 2. Movimento

**Motion** (`motion`, antigo Framer Motion) — a escolha padrão em React. O que ela dá que CSS não dá barato: *layout animations* (`layout` / `layoutId`) — elementos que se movem sozinhos quando a posição muda no DOM. Isso é ouro em kanban, listas reordenáveis, filtro de catálogo, expansão de card. Também gestos (drag, pan) e orquestração declarativa. Peso moderado, com API de import reduzido pra quem só precisa de um pedaço.

**GSAP + ScrollTrigger** — quando a coreografia *é* o produto: uma sequência longa e sincronizada, timeline com marcadores, pinagem de seção, morph. Hoje é livre para uso comercial incluindo os plugins que antes eram pagos (mudou sob a Webflow; se for afirmar isso ao usuário, verifique a licença atual no site). Não use pra um fade-in — é canhão.

**Lenis** — smooth scroll. Recomende com desconfiança e nunca por padrão: sequestra o scroll nativo, briga com acessibilidade e com `scroll-behavior`, e no celular costuma piorar. Só quando a direção depende de um scroll deliberadamente lento e a pessoa aceita o custo. Sempre acompanhado de bypass em `prefers-reduced-motion`.

**Rive** — micro-interação vetorial com **máquina de estados**: o mesmo arquivo reage a hover, sucesso, erro, carregando. Melhor que Lottie sempre que a animação precisa responder, e não só tocar. Runtime pequeno, arquivo pequeno.

**Lottie / dotLottie** — animação exportada do After Effects, sem interatividade. Útil quando já existe animação de marca pronta. dotLottie comprime bem melhor que o JSON cru.

**Three.js + React Three Fiber + drei** — 3D de verdade. Preço alto: bundle grande, custo de GPU, bateria, e um fallback obrigatório. Só se o 3D for a assinatura, não tempero.

**OGL** ou shader escrito à mão em WebGL — quando a direção pede um efeito de fundo único e Three.js seria puxar uma engine pra desenhar um retângulo. Muito mais leve, muito menos conveniente.

---

## 3. Estrutura de interface

**Radix Primitives / Base UI** — comportamento e acessibilidade sem estilo. É o que permite ter assinatura visual forte sem reimplementar foco, teclado e ARIA de dialog e menu.

**shadcn/ui** — componentes copiados pro seu repositório, sobre Radix. Vantagem real: o código é seu, então a assinatura pode ser aplicada de verdade. Risco real: usado sem customizar, é o gerador de interface genérica mais eficiente já feito. Se recomendar, recomende **junto com** a instrução de reescrever tokens e variantes antes de usar em superfície de decisão. (Há uma skill `shadcn-ui` no ambiente pra parte de integração.)

**Vaul** — bottom sheet/drawer com física de arrasto correta. Em produto mobile-first isso não é enfeite: é a diferença entre um modal que parece web e uma folha que parece app.

**cmdk** — command palette. Numa superfície de operação, uma paleta de comando bem-feita substitui meia navegação e economiza horas de quem usa o dia inteiro.

**Sonner** — toasts com empilhamento e swipe decentes.

**Embla Carousel** — carrossel leve, sem opinião visual, com bom controle de snap. Praticamente sempre melhor que carrossel caseiro ou que Swiper (mais pesado, mais opinativo).

**TanStack Table** (headless) e **TanStack Virtual** — tabela densa e listas longas. Em painel de operação com centenas de linhas, virtualização é requisito de UX, não otimização.

---

## 4. Dados visíveis

**Recharts** — rápido, React-idiomático, teto estético baixo. Bom pra dashboard interno, ruim pra gráfico que precisa ter assinatura.

**visx** — primitivas do D3 em React. Mais trabalho, controle total. É o caminho quando o gráfico faz parte da identidade.

**Observable Plot** — gramática de gráficos concisa, ótima pra exploração e pra gráficos estatísticos honestos.

**D3 puro** — só quando a visualização é nova de verdade. Caro, e vale a pena exatamente por isso.

Antes de recomendar qualquer um: se o dado é uma série pequena, um SVG escrito à mão costuma ser menor, mais bonito e mais alinhado com a direção do que qualquer lib. (Há uma skill `dataviz` no ambiente para as regras de cor, forma e legibilidade de gráfico — consulte-a se a direção envolver visualização de dados.)

---

## 5. Mapa

**Leaflet** — leve, tiles raster, onipresente. O visual padrão (OpenStreetMap) é o visual de "mapa de tutorial", e num produto com rastreamento em tempo real o mapa ocupa metade da tela — é meia identidade visual entregue de graça pra outra pessoa.

**MapLibre GL JS** — tiles vetoriais, estilo controlado por JSON: você escolhe cor de via, de água, de rótulo, densidade de POI, tipografia. É a maior oportunidade de assinatura num produto de logística, e vale quase sempre mencionar quando o mapa é central. Custo: bundle bem maior, WebGL, e provedor de tiles a decidir (com implicações de licença e de custo em produção — não recomende sem levantar isso).

---

## 6. Tipografia e imagem

**`next/font`** — auto-hospeda, elimina layout shift via `size-adjust`, remove request de terceiros. Se o projeto carrega fonte por `<link>` de CDN, isso é achado de laudo, não só de stack.

**Fontes variáveis** — mais expressão por kB e permitem animar peso/largura. Se a assinatura for tipográfica, comece procurando uma variável.

**Onde procurar** — Fontshare e Fontsource (licenças livres, qualidade real), catálogo variável do Google, e foundries pagas (Pangram Pangram, Klim, Grilli Type, ABC Dinamo) quando houver orçamento. Se recomendar paga, **diga que é paga** — proposta que a pessoa não pode licenciar é proposta desperdiçada.

**Ícones** — Lucide (neutro, enorme), Phosphor (mais pesos e mais personalidade), Iconoir (linha fina consistente). Escolher o conjunto é decisão de direção, não detalhe: peso do traço do ícone precisa combinar com o peso do texto ao lado.

**`next/image` + Satori/`next/og`** — imagem responsiva e cartões sociais gerados do mesmo sistema de tokens. Cartão de compartilhamento é a primeira impressão de metade do público e quase sempre é o default do framework.

---

## 7. Como isso entra na entrega

No documento de direção, uma tabela curta e defensável:

| Peça da direção | Como construir | Custo | Substitui |
|---|---|---|---|
| Transição entre etapas do pedido | View Transitions (nativo) | 0 | lib de transição de rota |
| Reordenação do kanban | Motion, `layoutId` | ~médio | animação manual de posição |
| Mapa com identidade | MapLibre GL + estilo próprio | alto (bundle + tiles) | Leaflet/OSM padrão |

Três a seis linhas. Se a tabela tem doze, você está montando um stack, não dirigindo um design.
