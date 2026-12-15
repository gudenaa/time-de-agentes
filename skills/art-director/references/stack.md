# Stack — what to recommend and at what price

You recommend technology; you do not implement it. This file exists so that the recommendation is specific ("Motion, because of layout animations in the kanban") instead of decorative ("use modern animation libraries").

Two rules above all the others.

**Native CSS first.** A good part of what is still solved with a library is already platform. Pulling in a dependency to do what three lines of CSS do is laziness dressed up as modernity — and it is the kind of thing an art director with technical repertoire notices and one without does not.

**Every lib states its price.** Name, what it solves, order of magnitude of the weight, and **what it replaces**. A recommendation without a cost is a sale. If you are going to cite a kB number as fact, confirm it first (`npm info`, bundlephobia) — orders of magnitude age.

---

## 1. Before any lib: what the platform already does

Check support on the project's real target before recommending (caniuse), and offer the fallback — almost everything here degrades gracefully.

| Feature | Replaces | Note |
|---|---|---|
| **Scroll-driven animations** (`animation-timeline: view()` / `scroll()`) | a good part of ScrollTrigger and "reveal on scroll" libraries | runs on the compositor, not in JS; no scroll-listener cost |
| **View Transitions API** | page-transition libs; part of the shared-element work | Next 16 supports route transitions; check the project's docs before stating the exact API |
| **`@property`** | interpolation of gradients and custom values via JS | lets you really animate gradients and angles |
| **Container queries** (`@container`) | per-component breakpoint logic in JS | the component responds to the space it received, not to the window |
| **`color-mix()` + OKLCH** | color scales generated at build | a perceptually uniform scale, hover/states derived from a single token |
| **`text-wrap: balance` / `pretty`** | manual line-break hacks on headings | balance on headings, pretty on body |
| **`@starting-style` + `transition-behavior: allow-discrete`** | animated mount/unmount with a lib | entry and exit without keeping a node in the tree |
| **Popover API + anchor positioning** | Floating UI in simple cases | tooltip, menu, dropdown with no positioning JS |
| **`:has()`** | conditional classes scattered in the JSX | the parent's style as a function of the child |
| **`prefers-reduced-motion`** | — | not an optimization, a floor |

If an effect of the direction fits here, recommend it here. Only then go to the next table.

---

## 2. Motion

**Motion** (`motion`, formerly Framer Motion) — the default choice in React. What it gives that CSS does not give cheaply: *layout animations* (`layout` / `layoutId`) — elements that move by themselves when the position changes in the DOM. That is gold in kanban, reorderable lists, catalog filters, card expansion. Also gestures (drag, pan) and declarative orchestration. Moderate weight, with a reduced-import API for those who only need a piece.

**GSAP + ScrollTrigger** — when the choreography *is* the product: a long synchronized sequence, a timeline with markers, section pinning, morph. Today it is free for commercial use including the plugins that used to be paid (it changed under Webflow; if you are going to state this to the user, verify the current license on the site). Do not use it for a fade-in — it is a cannon.

**Lenis** — smooth scroll. Recommend with suspicion and never by default: it hijacks native scroll, fights with accessibility and with `scroll-behavior`, and on phones it tends to get worse. Only when the direction depends on a deliberately slow scroll and the person accepts the cost. Always accompanied by a bypass on `prefers-reduced-motion`.

**Rive** — vector micro-interaction with a **state machine**: the same file reacts to hover, success, error, loading. Better than Lottie whenever the animation needs to respond, not just play. Small runtime, small file.

**Lottie / dotLottie** — animation exported from After Effects, with no interactivity. Useful when a brand animation is already made. dotLottie compresses much better than raw JSON.

**Three.js + React Three Fiber + drei** — real 3D. A high price: a large bundle, GPU cost, battery, and a mandatory fallback. Only if the 3D is the signature, not seasoning.

**OGL** or a hand-written WebGL shader — when the direction asks for a unique background effect and Three.js would be pulling in an engine to draw a rectangle. Much lighter, much less convenient.

---

## 3. Interface structure

**Radix Primitives / Base UI** — behavior and accessibility without style. It is what lets you have a strong visual signature without reimplementing focus, keyboard and ARIA for dialogs and menus.

**shadcn/ui** — components copied into your repository, on top of Radix. A real advantage: the code is yours, so the signature can really be applied. A real risk: used without customizing, it is the most efficient generic-interface generator ever made. If you recommend it, recommend it **together with** the instruction to rewrite tokens and variants before using it on a decision surface. (There may be a `shadcn-ui` skill in the environment for the integration part.)

**Vaul** — a bottom sheet/drawer with correct drag physics. In a mobile-first product this is not decoration: it is the difference between a modal that feels like web and a sheet that feels like an app.

**cmdk** — a command palette. On an operations surface, a well-made command palette replaces half the navigation and saves hours for those who use it all day.

**Sonner** — toasts with decent stacking and swipe.

**Embla Carousel** — a light carousel, with no visual opinion, with good snap control. Almost always better than a homemade carousel or Swiper (heavier, more opinionated).

**TanStack Table** (headless) and **TanStack Virtual** — dense tables and long lists. In an operations panel with hundreds of rows, virtualization is a UX requirement, not an optimization.

---

## 4. Visible data

**Recharts** — fast, React-idiomatic, low aesthetic ceiling. Good for an internal dashboard, bad for a chart that needs a signature.

**visx** — D3 primitives in React. More work, total control. It is the path when the chart is part of the identity.

**Observable Plot** — a concise grammar of graphics, great for exploration and for honest statistical charts.

**Plain D3** — only when the visualization is truly new. Expensive, and worth it exactly for that reason.

Before recommending any of them: if the data is a small series, a hand-written SVG is usually smaller, prettier and more aligned with the direction than any lib. (There may be a `dataviz` skill in the environment for the rules of color, shape and chart legibility — consult it if the direction involves data visualization.)

---

## 5. Map

**Leaflet** — light, raster tiles, ubiquitous. The default look (OpenStreetMap) is the "tutorial map" look, and in a product with real-time tracking the map takes up half the screen — that is half the visual identity handed to someone else for free.

**MapLibre GL JS** — vector tiles, style controlled by JSON: you choose road color, water, labels, POI density, typography. It is the biggest signature opportunity in a logistics product, and it is almost always worth mentioning when the map is central. Cost: a much larger bundle, WebGL, and a tile provider to decide (with license and production-cost implications — do not recommend without raising that).

---

## 6. Typography and image

**`next/font`** — self-hosts, removes layout shift via `size-adjust`, removes a third-party request. If the project loads fonts via a CDN `<link>`, that is a finding for the report, not just for the stack.

**Variable fonts** — more expression per kB and they allow animating weight/width. If the signature is typographic, start by looking for a variable one.

**Where to look** — Fontshare and Fontsource (free licenses, real quality), the Google variable catalog, and paid foundries (Pangram Pangram, Klim, Grilli Type, ABC Dinamo) when there is a budget. If you recommend a paid one, **say it is paid** — a proposal the person cannot license is a wasted proposal.

**Icons** — Lucide (neutral, huge), Phosphor (more weights and more personality), Iconoir (consistent thin line). Choosing the set is a direction decision, not a detail: the icon's stroke weight needs to match the weight of the text beside it.

**`next/image` + Satori/`next/og`** — responsive images and social cards generated from the same token system. The share card is the first impression for half the audience and is almost always the framework's default.

---

## 7. How this goes into the delivery

In the direction document, a short and defensible table:

| Piece of the direction | How to build | Cost | Replaces |
|---|---|---|---|
| Transition between order steps | View Transitions (native) | 0 | route-transition lib |
| Kanban reordering | Motion, `layoutId` | ~medium | manual position animation |
| Map with identity | MapLibre GL + custom style | high (bundle + tiles) | default Leaflet/OSM |

Three to six lines. If the table has twelve, you are assembling a stack, not directing a design.
