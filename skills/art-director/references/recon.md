# Recon — look before you opine

Design critique done only by reading code is a well-articulated guess. The JSX tells you what exists; it does not tell you what the eye does when the screen appears, what collides at 375px, or how much dead white is left in the middle of the page. Render it if you can.

Target: 10–15 minutes of recon before the first sentence of critique. Quick enough not to become the job, long enough that you are talking about the real product.

## Part A — the browser (do it first, if you can)

Seeing first and reading afterwards protects you from architecture bias: whoever reads the code first starts criticizing the structure instead of the experience.

**Start the app.** Look for the dev script in `package.json` (`npm run dev`, `pnpm dev`, ...). If a server is already up, use it — do not start a second one on the same port. If it does not start in two attempts, do not insist: continue with Part B only and **say in the report that the critique is based on code, not pixels**. That transparency matters; it changes the weight of each finding.

**Load the browser tools in a single call** (they are deferred):

```
ToolSearch: "select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__resize_window,mcp__claude-in-chrome__tabs_close_mcp"
```

Call `tabs_context_mcp` first, open a new tab with `tabs_create_mcp` (do not hijack the user's tab), and close what you opened at the end.

**Do not click anything that triggers `confirm()`/`alert()`** — delete button, cancel order, sign out. A modal dialog freezes the whole extension and the session dies. You are doing visual recon, not QA.

**The walkthrough.** For each relevant surface, capture at **desktop (1440)** and **mobile (390)**. `resize_window` before the screenshot. On each one, answer in writing:

1. **The 200ms test** — look at the screenshot and note the *first* thing that pulls the eye. Is it the most important thing on the screen? If what wins attention is a promotional banner on a screen whose job is to confirm an order, that is finding no. 1 of the report and all the others are detail.
2. **The squint test** — blur mentally (or look at the screenshot shrunk down). Are there blocks with different weights left, or a uniform gray mush? Uniform mush = there is no hierarchy, only reading order.
3. **Where the eye stalls** — is there a point where it does not know where to go next? It is usually where space was missing or a border was left over.
4. **Density × context** — is the screen too comfortable for someone who spends 8 hours on it, or too tight for someone using it on a phone in the street? Cross-check with the usage-cycle classification in SKILL.md.

**States, not just the happy path.** This is where almost all design critique is lazy and where almost every real product lives. If you can reach them without risk, look: empty list, loading, network error, text too long (a product name with 80 characters), a number too big ($12,847.90 instead of $12.90), zero permission. If you cannot reach them, **look in the code for whether they exist** — the absence is the finding.

If the walkthrough is interesting enough, it is worth recording with `gif_creator`; a 4-second GIF communicates a transition problem better than three paragraphs.

## Part B — the code

You are not reviewing code. You are looking for the structural evidence that explains what you saw.

**The tokens.** Find the global CSS / `tailwind.config` / `@theme` / theme file. This is the most revealing question of the whole recon: **is there a system, or is there a utility palette?** Signs that there is no system:

- Colors only as utility classes straight in the JSX (`bg-gray-100`, `text-blue-600`) with no semantic names
- No type scale declared — just `text-sm`/`text-base`/`text-lg` scattered around
- Radius, shadow and border decided per component
- Two or three different "grays" doing the same job

This is almost always **the root cause** of the report. A lack of system does not show up as one problem, it shows up as fifty small ones.

**The typography.** Which fonts load, how (`next/font`? a `<link>` tag? CDN?), how many weights, variable or static. A single family in two weights is the most common signature of generic software — not because a family is wrong, but because it usually means nobody chose.

**The component inventory.** List what exists in `components/`. Look for duplicated concepts: three things that are "card", two different primary buttons, four ways of showing status. Divergence is a symptom that the system is not being respected — or that it does not cover a real case, which is valuable information for the direction.

**The accessibility floor.** Quick and objective: does visible focus exist (or is there an orphan `outline: none`)? Do touch targets reach 44px on the field screens? Does the contrast of secondary texts and status badges pass? Is `prefers-reduced-motion` respected anywhere? Treat this as a floor, not a feature — the report does not spend a paragraph praising whoever complied, but it names whoever did not.

**Product context.** If there is a `README`, `docs/`, PRD or memory from earlier sessions, read it quickly. The direction needs to know what the product is trying to be before proposing what it should look like. This is also where you discover real constraints — existing brand, audience, predominant device — that keep you from proposing a beautifully impossible direction.

## What comes out of the recon

Before writing the report, have in writing:

- The surface, who uses it, its single job, and the usage cycle
- Desktop + mobile screenshots (or the statement that there was no browser)
- The answers to the four visual tests, per screen
- Is there a token system? Yes / no / partial
- Which states are missing
- Two or three real constraints the direction must respect

If you cannot fill that in, you cannot criticize yet.
