# Record templates

Everything lives in `docs/memory/`, versioned in git along with the code:

```
docs/memory/
├── plans/        one file per task, written by the analyst
├── handoffs/     one file per agent per task
└── decisions/    decisions that hold for the future, with _index.md
```

One file per record, never a single file everyone edits: that way two agents do not overwrite each other's work.

Write each record for someone who did not take part in the conversation and will read it a month from now. No "as we agreed" or "that thing on the screen".

## Plan (written by the analyst)

File: `docs/memory/plans/YYYY-MM-DD-<subject>.md`

```markdown
# <Subject>

Date: YYYY-MM-DD · Status: in progress | completed | stopped
Original request: <what the user asked, in their words or very close to them>
Complexity: small | normal | complex · Approval: asked and given on YYYY-MM-DD | not needed (reason)

## Requirements
- <Expected behavior, in a full sentence> — source: <user on YYYY-MM-DD | file | decision>

## Out of scope
- <What does not go in, and why if it is not obvious>

## Acceptance criteria
- <Verifiable: input, action, expected result>

## Definition of done
- General for the project: docs/project/definition-of-done.md
- Only for this task: <what is needed beyond the general one, or "nothing more">

## Impact
- <Files, screens, tables, APIs, integrations>

## Pending
- <What was left open, with the original question>

## Team
| Order | Role | Model | Why they join | Agent ID | Handoff |
|---|---|---|---|---|---|
| 1 | designer | sonnet | <reason> | <filled in when they return> | <path, filled in later> |

Left out: <role — reason>; <role — reason>

## Result (filled in at the end)
- Done:
- Verified (how):
- Not verified:
- Decisions recorded:
- Project requirements: <FR/BR created, changed or removed in docs/project/, or "none">
```

Acceptance criteria, out of scope and definition of done are mandatory in every plan, even a small one (one line each is enough). A hook checks all three before each agent starts and blocks whatever is missing, empty, has a template field left to fill in, or is vague ("works correctly"). If nothing is left out of scope, write "None: <reason>".

## Project definition of done (written by the analyst, once per project)

File: `docs/project/definition-of-done.md`

An acceptance criterion says what **this** feature does; the definition of done says what **every** task in the project must meet to be considered finished.

```markdown
# Definition of done

Last updated: YYYY-MM-DD

## Always
- The build and the type check pass: `<project command>`
- The tests pass: `<project command>`
- Every acceptance criterion of the plan was verified, with a record of how
- Nothing outside the scope of the plan was changed
- The reviewer approved
- No secret or personal data in the code or in the logs
- The documentation in `docs/project/` was updated, if behavior or structure changed

## When there is a screen
- Loading, empty and error states exist
- It works on a phone and with the keyboard only

## When there is an API or database
- The contract in docs/project/contracts/ matches what was delivered
- The API specification validates: `<OpenAPI validator command, if the project has one; otherwise remove the line>`
- The migration runs on a database with existing data
```

The commands in backticks are executed by `verify.py` (reviewer and QA) and can also be used in CI (`templates/verify-ci.yml`): write each one complete and runnable, one per backtick pair. Fill in the ones that really exist in the project (package.json, pom.xml, Makefile). If the project has no tests, do not make up a command: remove the line and tell the user. Show the first version to the user to confirm, because it holds for everything that comes after.

## Handoff (written by each agent)

File: `docs/memory/handoffs/YYYY-MM-DD-<subject>-<role>.md`

```markdown
# Handoff: <role> · <subject>

Date: YYYY-MM-DD · Plan: docs/memory/plans/<file>.md
Status: done | blocked | partial

## What I did
- <Concrete action>

## Why
- <Reason for each choice that was not obvious>

## What I discarded
- <Alternative considered and the reason for not following it>

## What I did not verify
- <What was left without a test or check, stated clearly>

## What the next one needs to know
- <Contracts, names, traps, decisions that affect the next stage>

## Files affected
- <path> — <created | changed | removed>

## Questions for the user (if blocked)
- <Exact question>
```

"What I did not verify" is the most important field and the most tempting to leave empty. A handoff that says "tested" without saying how is worth less than one that admits what was left out.

## Decision (written by the analyst at the end, when there is one)

File: `docs/memory/decisions/YYYY-MM-DD-<subject>.md`

```markdown
# <Decision in one sentence>

Date: YYYY-MM-DD · Validity: current | replaced by <path>
Origin: <plan or conversation that produced the decision>

## Decision
<What holds from now on>

## Why
<The reason, for whoever wants to revisit it later>

## Alternatives discarded
- <Alternative — reason>
```

When a new decision replaces an old one, do not delete the old one: change its validity to "replaced by <path of the new one>". The history shows why the project changed its mind.
