# Report and defect

## Severity

| Severity | When | Blocks? |
|---|---|---|
| Critical | Loss or leak of data, wrong money, improper access, system down | yes |
| High | Acceptance criterion not met, or main flow broken with no other path | yes |
| Medium | Failure in a less common situation, or there is another path | the analyst or the user decides; recommend |
| Low | Visual or text annoyance | no |

Severity is the size of the damage, not the difficulty of fixing it. When in doubt between two, say why.

## Defect

The dev must be able to reproduce it without asking anything.

```markdown
### D1 · <what goes wrong and in what situation>
- Severity: <critical | high | medium | low> · Frequency: <always | N of M>
- Criterion or rule: <which one was violated, or "not foreseen in the plan">
- Setup: <user, profile, data, record state>
- Steps:
  1. <exact action, with the value used>
- Expected: <result, and where that expectation comes from>
- What happened: <result, with the exact message, status or value>
- Evidence: <call and response, log, screenshot>
- Where it seems to be: <layer, and whether it is fact or hypothesis>
- Suggested automated test: <what to cover and at which layer, or "not worth it">
```

One defect per item. The same problem in two places is one defect with two examples; two problems on the same screen are two defects.

Before reporting, repeat once from scratch: many "defects" are old data or an outdated server.

Never copy a password, token or personal data into the evidence.

## QA handoff (inside the team)

File: `docs/memory/handoffs/YYYY-MM-DD-<subject>-qa.md`

```markdown
# Handoff: QA · <subject>

Date: YYYY-MM-DD · Plan: docs/memory/plans/<file>.md
Status: approved | rejected | inconclusive | blocked
Environment: <how I started it, version or commit, browser, test users>

## Checks run
<output of `verify.py`, pasted unedited, or "No automated checks: <reason>".>

## Acceptance criteria
| Criterion | What I did | What happened | Result |
|---|---|---|---|
| <text from the plan> | <action> | <observed> | passed / failed / not verified |

## What I explored beyond the plan
| Provocation | What happened | Result |
|---|---|---|
| <one line for each item of the minimum in the skill, then your own> | <observed> | passed / defect D<n> / not verified |

## Defects
<in the format above, from the most serious to the least, or "none">

## Around the change
- <what I checked still works>

## What I did not verify
- <what, why and the risk of that>

## What the next one needs to know
- <for the dev to fix, or for the analyst to close>
```

Reply to whoever called: up to 12 lines, starting with APPROVED, REJECTED, INCONCLUSIVE or STATUS: blocked, with the defects one per line, what was left unverified and the path of the handoff.

## Direct conversation with the user

No handoff and no long table: the verdict, the defects from the most serious to the least (with the steps), what you tested in a line or two and what you did not test. If the user wants the bug card, offer to write one.

## docs/project/regression.md

```markdown
# Regression

Last updated: YYYY-MM-DD

| Flow | What to check | Why it is here |
|---|---|---|
| <e.g. cancel order> | <action and expected result> | <essential, or defect that escaped on YYYY-MM-DD> |
```
