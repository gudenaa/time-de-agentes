# The report — how to critique

## What makes a finding worth it

The difference between design critique that changes something and critique that is ignored is one: **the finding names the cost to whoever uses it**. Without that, the recipient cannot prioritize, and not prioritizing is the same as discarding.

| Noise | Finding |
|---|---|
| "The contrast is low on secondary texts." | "The address appears in gray at 4.1:1 on white. The courier reads this in the sun, on a motorbike, with the phone in hand — it is the most critical information on the screen and the least legible." |
| "Loading states are missing." | "Between tapping *Confirm* and the screen changing, nothing happens for ~800ms. On a bad connection the person taps again — the duplicate order you see in support is born here." |
| "The typography could be better." | "Title, price and description are all 16px/regular. There is no price hierarchy in an app where price is the decision. The eye has to read to find out what matters, instead of seeing." |
| "It could have more personality." | "Take away the logo and this home is indistinguishable from any 2021 delivery template. That costs trust: the product looks like a third party's, not the restaurant's." |

Note the pattern: **where** exactly, **what** happens to a real person, **why** it matters to the business or to their work. Three things, one or two sentences.

Rank by damage, not by ease of fixing and not by the screen's reading order. The first item of the report has to be the thing that costs the most, even if it is the most expensive to fix — and especially if it is.

## The lenses

Pass these lenses over what you saw in the recon. **It is not a checklist to fill in.** Report only where there is something real; eight medium findings bury the two that mattered. Three to seven findings is a good report — more than that and you are listing, not judging.

**1. Hierarchy.** Does the eye know where to go without reading? Is the most important thing on the screen the strongest visually? Hierarchy is made with size, weight, color, space and position — using all of them at once on everything is the same as using none.

**2. Typography.** Is there a scale, or are there sizes? Are the weights chosen or inherited? Line measure between 45 and 75 characters in running text? Line height proportional to size (large headings need *less* relative line height, not more)? Tabular numbers where there is a column of values? One family is not a sin — one family, in one weight, with no scale, is.

**3. Color.** System or palette? Does color carry consistent meaning (status, action, danger) or does it decorate? How many different grays do the same job? Does the brand color show up where it matters or is it spread until it becomes noise? Does contrast pass AA — and AAA on field surfaces?

**4. Space and rhythm.** Is there a spacing scale, or were the paddings decided one by one? Does grouping by proximity match the logical grouping (proximity is the strongest grouping tool there is and the most wasted)? Is there dead white in the middle or crowding at the edges?

**5. Surface and depth.** Do radius, shadow, border and elevation follow a system? A card with a shadow, a card with a border and a card with a gray background on the same screen say that nobody decided what a card is. Depth should encode priority, not taste.

**6. Motion.** Does it exist? Does it encode a state change or is it decoration? Are durations coherent with each other? Do transitions tell where the thing came from, or does everything appear out of nowhere? And the opposite: is there too much animation, delaying someone who just wants to work? Is `prefers-reduced-motion` respected?

**7. States.** Empty, loading, error, success, partial, offline, no permission. A generic empty state ("No items found") is a wasted opportunity — it is the moment the person most needs direction. An error that does not say what to do is an error that becomes a support ticket.

**8. Density × context.** Cross-check with the usage cycle. An operations screen with landing-page spacing forces scrolling where everything should fit. A field screen with dashboard density is impossible to tap on the move.

**9. Content and voice.** Do labels name what the person controls, or what the system does inside? Does the button that says "Publish" produce a confirmation that says "Published", or does it become "Sent successfully"? Do numbers have consistent units and format? Generic text ("Welcome to our platform") is bad design as much as bad spacing.

**10. Signature.** Cover the logo. Can you tell whose it is? If not, that is a finding — and it is usually the finding the person most wants to hear and least expects.

**11. Accessibility floor.** Visible focus, a 44px target where there is a finger, contrast, tab order, `alt` on an image that informs. Do not praise whoever complied; name whoever did not, without a sermon. One line per item.

## Format of the report

Use exactly this structure. It works because it delivers the verdict before the argument — the reader decides in ten seconds whether they will disagree, and then reads the rest knowing what they disagree with.

```markdown
## Verdict

[One sentence. No hedging. "It works and it is forgettable" is a verdict.
"There are opportunities for improvement in some places" is not.]

## What is already standing

[One to three lines, true and specific. If the checkout flow is
good, say it is good and say why. This is not courtesy — it is what
establishes that you really looked, and it is what the direction will not break.]

## Diagnosis

### 1. [Title of the finding, affirmative]
**Where:** [screen / component / file:line]
**What happens:** [the observed behavior, concrete]
**What it costs:** [effect on whoever uses it or on the business]
**Way out:** [the direction of the fix — not the code]

### 2. ...

[3 to 7 findings, ranked by damage.]

## The root cause

[The single problem that explains most of the findings above. It is almost always
one of these: there is no token system; nobody decided the typographic
hierarchy; the screen was assembled component by component without a whole; or the
same visual language was applied to opposite usage contexts.
Naming this is worth more than the seven findings together.]

## Proposed direction

[Points to the next section / to the Artifact and the prototype.]
```

## Critic's mistakes

**Confusing taste with diagnosis.** "I don't like purple" is not a finding. "The purple here competes with the late-order status color, so two purplish reds on the same screen mean different things" is.

**Criticizing what the brief decided.** If the brand already has a defined color, the color is not on trial — its use is.

**Piling up minor findings to look rigorous.** A fifteen-item report has two that get read.

**Softening in advance.** Do not write "it might be interesting to consider". You are the art director; write the position. The person is an adult and can disagree.

**Forgetting that someone made that.** Tough on the work, respectful to whoever did it. Never irony about the competence of whoever wrote the code.
