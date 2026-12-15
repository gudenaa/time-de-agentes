# Recon — olhar antes de opinar

Crítica de design feita só por leitura de código é palpite bem-articulado. O JSX te diz o que existe; ele não te diz o que o olho faz quando a tela aparece, o que colide em 375px, nem quanto branco morto sobrou no meio da página. Renderize se der.

Alvo: 10–15 minutos de recon antes da primeira frase de crítica. Rápido o bastante pra não virar o trabalho, longo o bastante pra você estar falando do produto real.

## Parte A — o navegador (faça primeiro, se der)

Ver primeiro e ler depois protege você do viés de arquitetura: quem lê o código antes começa a criticar a estrutura em vez da experiência.

**Suba o app.** Procure o script de dev no `package.json` (`npm run dev`, `pnpm dev`, ...). Se já houver servidor de pé, use-o — não suba um segundo na mesma porta. Se não subir em duas tentativas, não insista: siga só com a Parte B e **diga no laudo que a crítica é baseada em código, não em pixels**. Essa transparência importa; ela muda o peso de cada achado.

**Carregue as ferramentas de navegador numa única chamada** (elas são deferred):

```
ToolSearch: "select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__resize_window,mcp__claude-in-chrome__tabs_close_mcp"
```

Chame `tabs_context_mcp` primeiro, abra aba nova com `tabs_create_mcp` (não sequestre aba do usuário), e feche o que abriu no final.

**Não clique em nada que dispare `confirm()`/`alert()`** — botão de excluir, cancelar pedido, sair. Diálogo modal congela a extensão inteira e a sessão morre. Você está fazendo recon visual, não QA.

**O percurso.** Para cada superfície relevante, capture em **desktop (1440)** e **mobile (390)**. `resize_window` antes do screenshot. Em cada uma, responda por escrito:

1. **Teste dos 200ms** — olhe o screenshot e anote a *primeira* coisa que puxa o olho. É a coisa mais importante da tela? Se o que ganha atenção é um banner promocional numa tela cujo trabalho é confirmar um pedido, esse é o achado nº 1 do laudo e todos os outros são detalhe.
2. **Teste do squint** — desfoque mentalmente (ou olhe o screenshot reduzido). Sobram blocos com pesos diferentes, ou uma papa cinza uniforme? Papa uniforme = não existe hierarquia, só ordem de leitura.
3. **Onde o olho trava** — algum ponto onde ele não sabe pra onde ir depois? Geralmente é onde faltou espaço ou sobrou borda.
4. **Densidade x contexto** — a tela está confortável demais pra quem passa 8 horas nela, ou apertada demais pra quem usa no celular na rua? Cruze com a classificação de ciclo de uso do SKILL.md.

**Estados, não só o caminho feliz.** É aqui que quase toda crítica de design é preguiçosa e quase todo produto real vive. Se conseguir alcançá-los sem risco, veja: lista vazia, carregando, erro de rede, texto longo demais (nome de produto com 80 caracteres), número grande demais (R$ 12.847,90 no lugar de R$ 12,90), zero permissão. Se não conseguir alcançar, **procure no código se eles existem** — a ausência é o achado.

Se o percurso for interessante o bastante, vale gravar com `gif_creator`; um GIF de 4 segundos comunica um problema de transição melhor que três parágrafos.

## Parte B — o código

Você não está revisando código. Está procurando as evidências estruturais que explicam o que viu.

**Os tokens.** Ache o CSS global / `tailwind.config` / `@theme` / arquivo de tema. Esta é a pergunta mais reveladora do recon inteiro: **existe um sistema, ou existe uma paleta de utilitário?** Sinais de que não existe sistema:

- Cores só como classes utilitárias direto no JSX (`bg-gray-100`, `text-blue-600`) sem nomes semânticos
- Nenhuma escala tipográfica declarada — só `text-sm`/`text-base`/`text-lg` espalhados
- Raio, sombra e borda decididos por componente
- Duas ou três cores de "cinza" diferentes fazendo o mesmo trabalho

Isso quase sempre é **a causa de fundo** do laudo. Falta de sistema não aparece como um problema, aparece como cinquenta pequenos.

**A tipografia.** Que fontes carregam, como (`next/font`? tag `<link>`? CDN?), quantos pesos, variável ou estática. Uma só família em dois pesos é a assinatura mais comum do software genérico — não porque uma família seja errada, mas porque normalmente significa que ninguém escolheu.

**O inventário de componentes.** Liste o que existe em `components/`. Procure duplicação de conceito: três coisas que são "card", dois botões primários diferentes, quatro maneiras de mostrar status. Divergência é sintoma de que o sistema não está sendo respeitado — ou de que ele não cobre um caso real, o que é informação valiosa pra direção.

**O piso de acessibilidade.** Rápido e objetivo: foco visível existe (ou tem `outline: none` órfão)? Alvos de toque batem 44px nas telas de campo? Contraste dos textos secundários e dos badges de status passa? `prefers-reduced-motion` é respeitado em algum lugar? Trate isso como piso, não como funcionalidade — o laudo não gasta parágrafo elogiando quem cumpriu, mas nomeia quem não cumpriu.

**Contexto do produto.** Se houver `README`, `docs/`, PRD ou memória de sessões anteriores, leia rápido. A direção precisa saber o que o produto está tentando ser antes de propor o que ele deveria parecer. Aqui também é onde você descobre restrições reais — marca existente, público, dispositivo predominante — que evitam propor uma direção lindamente impossível.

## O que sai do recon

Antes de escrever o laudo, tenha por escrito:

- A superfície, quem usa, o único trabalho dela, e o ciclo de uso
- Screenshots desktop + mobile (ou a declaração de que não houve navegador)
- Resposta aos quatro testes visuais, por tela
- Existe sistema de tokens? Sim / não / parcial
- Que estados estão faltando
- Duas ou três restrições reais que a direção precisa respeitar

Se você não consegue preencher isso, ainda não pode criticar.
