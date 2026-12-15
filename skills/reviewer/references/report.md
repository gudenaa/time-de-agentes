# Reviewer formats

## Problem

```markdown
### P1 · <what goes wrong and in what situation>
- Blocks: yes | no (suggestion) · Certainty: confirmed | probable (<what is missing to prove it>)
- Where: `<file>:<line>`
- Situation: <concrete input or sequence>
- Consequence: <what goes wrong, and for whom>
- Violates: <criterion, contract, project rule, or "general quality">
- Path to the fix: <one sentence> · Who fixes: backend dev | frontend dev | tech lead
```

One problem per item, from the most serious to the least. The same cause in several places is one problem with several `Where`.

## Reviewer handoff (inside the team)

File: `docs/memory/handoffs/YYYY-MM-DD-<subject>-reviewer.md`

```markdown
# Handoff: reviewer · <subject>

Date: YYYY-MM-DD · Plan: docs/memory/plans/<file>.md
Status: approved | rejected | blocked
Review: 1st | 2nd | 3rd · Files read: <all that changed>

## Acceptance criteria
| Criterion | Where it is met | Result |
|---|---|---|
| <text from the plan> | `<file>:<line>` | met / not met / only QA confirms |

## Checks
| Check | What I looked at | Result |
|---|---|---|
| Request × code | | ok / P<n> / not applicable |
| Contract × code | | |
| Who already used it | <functions changed and the uses found> | |
| Scope | | |
| Outside data | | |
| Error path | | |
| At the same time | | |
| Tests | <which I read and whether they would fail> | |
| Definition of done executed | <table below> | |

## Problems
<in the format above, or "none">

## Suggestions
- <up to five, or "none">

## Checks run
<output of `verify.py`, pasted unedited. With no declared command: "No automated checks: <reason>".>

| Command | Exit code | Result |
|---|---|---|
| `<command>` | 0 | passed |

## Other proofs I ran
- `<command or proof script>` — <result>

## What I did not verify
- <what and the impediment>

## What QA should look at closely
- <concrete situation>
```

On a change of a few lines, the checks table may have a single line for the ones that do not apply. The "Checks run" section can never be missing: a hook does not let QA start without it.
Only write `Status: approved` with every exit code equal to 0.

Reply to whoever called: up to 12 lines, starting with APPROVED, REJECTED or STATUS: blocked, with one problem per line, what was not verified and the path of the handoff.

## Direct conversation with the user

No handoff and no tables: the verdict ("can go on" or "not yet"), the problems from the most serious to the least with file and line, up to five suggestions, and what was not verified.
