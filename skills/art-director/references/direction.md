# The direction — building the signature

The report is the UX specialist speaking. The direction is the artist. If this part comes out cautious, the whole job was an expensive audit report.

## The thesis comes before the color

Start with a sentence that mentions no visual decision: **what this product is, said in a way that excludes something.** A thesis that fits any competitor is not a thesis.

- Weak: "a modern, friendly delivery app"
- Thesis: "the counter of a neighborhood grocery, where they know you by name — not a marketplace where you are a ZIP code"

The second already excludes things: it excludes the neutral-platform aesthetic, it excludes uniform cards from an infinite catalog, it excludes stock photography. A good thesis closes doors. If yours closed none, rewrite it.

After that, every visual decision answers to the thesis, and you can justify each one without saying "I thought it was pretty".

## Where the specific comes from: the world of the subject

The antidote to generic design is not boldness, it is **specificity**. And specificity comes from the product's real world — materials, instruments, artifacts, vocabulary, rituals, physical constraints.

A professional kitchen has paper tickets skewered on the rail, a thermal receipt, a timer, a whiteboard, heat, brushed steel, the voice calling the order. A mixing studio has faders, VU meters, waveforms, a timeline ruler. A workshop has numbered wrenches, service orders, grease, a lathe. Accounting has the ledger, the double rule under the total, a negative number in red and in parentheses, newsprint.

Spend twenty minutes listing the material vocabulary of the subject **before** opening the palette. That is where the decision nobody else would have made comes from — the status ruler that behaves like a ticket rail, the table whose total uses a double rule because that is how a cash book is closed, the ticket that is literally a ticket.

This is the opposite of a decorative theme. It is not about drawing a kitchen on the screen; it is about borrowing the **logic** of an artifact that has been solving that problem for a hundred years.

## References: steal the mechanism, not the look

The person mentioned Awwwards and Dribbble. Use them like this:

- If there is a network, really search (WebSearch/WebFetch) and **cite what you found by name and URL**. A specific reference is an argument; "inspired by award-winning sites" is decoration.
- If there is no network, cite from memory with concrete names — studios, sites, systems, magazines, graphic artists — and **say it is from memory**. Never invent an award, a URL or a year.

And the rule that separates direction from plagiarism: **describe the mechanism, not the appearance.** Not "I want that Locomotive look"; rather "that site uses a single persistent element that crosses all the sections and keeps changing role — that solves continuity without a page transition, and here the order could be that element".

A wider repertoire pulls references from outside the web: airport signage (Massimo Vignelli), Swiss editorial, record sleeves (Blue Note, Factory Records, Hipgnosis), Japanese packaging, subway maps, old cartography, technical manuals, library catalog cards, train-ticket typography. A delivery app that borrows the logic of a subway map is more interesting than a delivery app that borrows the logic of another delivery app — and that is where the signature is born.

## The tokens

After the thesis and the repertoire, and not before, write the system. Exact format, because this will become CSS later:

**Color** — 4 to 6 values named semantically, in hex or OKLCH, with the role of each.
```
ink         #14110E   text and dark surfaces
paper       #F7F3EC   background
ember       #C2410C   primary action, the only warm accent
market-green #1F5F3E  confirmation and "on the way" status
smoke       #8A8178   secondary text, rules
```
Rules: one accent only carries action; status has its own palette and does not borrow from the brand; every declared text/background pair passes AA (4.5:1 in body, 3:1 in display) and AAA on field surfaces. If you did not check the contrast, you did not choose the color — you gambled.

**Typography** — two to three roles, with a declared scale.
```
display  [family]  weights [x, y]  used sparingly, only on H1/H2
body     [family]  400/500/600   16px base, 1.5 line height
utility  [mono or condensed grotesque family] numbers, codes, timers
scale    12 / 14 / 16 / 20 / 28 / 40 / 64  (ratio declared)
```
The choice of display is where personality lives — and where the generic attacks most. Do not repeat the family you would use on any project. Consider variable fonts (one file, continuous axes, more expression per kB), and if the project has a zero budget for paid fonts, there are foundries with free licenses of real quality (Fontshare, Fontsource, variable catalogs from Google). State the license if you recommend a paid font — a proposal the person cannot use is a wasted proposal.

**Space** — the scale and the ratio. `4 / 8 / 12 / 16 / 24 / 40 / 64 / 104` with a note on which step is the screen's default rhythm.

**Surface** — radius, border, shadow, elevation. How many levels exist and what each one means. "Two levels: resting and floating" is a decision. Five different shadows is not.

**Motion** — named durations and curves, and the rule for when motion is allowed. `fast 120ms` / `default 220ms` / `narrative 600ms`, with one curve per family. And the rule: motion marks a state change or orients in space; it never decorates on its own.

## The signature

One element. Not three. It is what makes someone recognize the interface with the logo covered, and it is where you spend the whole boldness budget.

It needs to be: **specific to the subject** (it comes from the material world, not from the effects catalog), **functional** (it does a job the screen needed done anyway), and **repeatable** (it appears on more than one screen, otherwise it is home-page ornament).

Good signature formats: a typographic system taken to the extreme with discipline; an artifact from the subject's world becoming a real component; a color rule that encodes state in a way nobody else uses; a persistent element that crosses the screens changing role; a layout that breaks the grid in one place only, always the same place, for a reason.

Bad signature: an animated background; grain over everything; a custom cursor; a "very different" color; an effect that only exists on the home page.

## The proof of non-generic

Do this in writing, not in your head, and show it in the report:

1. Write in two lines the direction you would make for "any [category] app". That is the baseline.
2. Mark the axes on which your direction differs from it — it must be at least two, and you say which and why.
3. Mentally cover the logo. Can you still tell whose it is?

If your direction *is* the baseline, you did not direct; you reacted. Go back to the thesis.

## Clichés — what you will not use without a reason

They are not prohibitions. They are expensive things that tend to be chosen for free. Each one demands a sentence of justification tied to the thesis.

**The three defaults of AI-generated design** (they appear regardless of the brief — if the request asks for one of them, deliver exactly that; if the axis is free, do not spend the freedom here):
- cream `#F4F1EA` + high-contrast serif + terracotta accent
- near-black + a single acid-green or vermilion accent
- a newspaper layout with 1px rules, zero radius and dense columns

**The "award-winning site" package:** a full-bleed video hero, horizontal scroll, an infinite marquee, a blob that follows the cursor, global noise grain, a giant display with `tracking-tighter`, everything revealing with `fade-up`, a counter that climbs when it enters the viewport, a preloader with a percentage.

**The dashboard tics:** three KPIs in identical cards on top, a purple-blue gradient, a sparkline with no axis, a colored circular icon on each row, a rounded badge for everything.

One of these, chosen because the subject calls for it, is a decision. Six stacked is a moodboard.

## Adapting by usage cycle

The direction is one; the temperature changes. Write explicitly how the same tokens behave on the **decision**, **operations**, **field** and **totem** surfaces (see SKILL.md) — a table with one row per axis (background, display, minimum body, use of color, motion, touch target) and one column per cycle. Usually: the display shrinks and disappears on operations screens, the accent is reserved only for action on field screens, the spacing scale compresses on the dense ones, narrative motion vanishes where someone works, and on the totem the minimum body goes up while the touch target ceases to exist.

A system that knows how to behave differently per context is what separates a design system from a stylesheet.

## Deliverable of this stage

Before building the prototype, have written:

- The thesis (one sentence that excludes something)
- Five to ten items of the subject's material vocabulary
- Two to four named references, with the mechanism you are stealing from each
- The complete tokens: color, type, space, surface, motion
- The signature, in one sentence, with where it appears
- The proof of non-generic, written
- The table of behavior by usage cycle
