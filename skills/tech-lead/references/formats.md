# Tech lead templates

## Technical design handoff

File: `docs/memory/handoffs/YYYY-MM-DD-<subject>-tech-lead.md`

It follows the team's handoff format (what I did, why, what I discarded, what I did not verify, what the next one needs to know, files affected), with these sections in place of "What I did":

```markdown
# Handoff: tech lead · <subject>

Date: YYYY-MM-DD · Plan: docs/memory/plans/<file>.md
Status: done | blocked

## Model followed
<The similar case already in the project that served as the model, with path.>

## Data model
<New or changed tables and fields, types, constraints, indexes. Migration: what happens to existing records. Or "no change".>

## Contract
<One section per route, in the format below.>

## Technology
<New choices, each with: problem it solves, alternatives compared, cost, health, what it replaces, and the link to the decision in docs/memory/decisions/. Or "none: uses what the project already has".>

## Tasks
One section per task, in the format below. Back: B1, B2... Front: F1, F2...
The front works against the contract with mock data until the route exists and swaps in the real call in the last task.

### B1 · <objective in one sentence>
- Model: haiku | sonnet | opus (reason, if opus)
- Depends on: <IDs or "nothing">
- Files: <path — create | change> (each file belongs to one task only; what back and front share goes to an integration task, after both)
- Example: <project file that serves as the example, and what to copy from it>
- Signatures and types:
  - `<function or component name>(<parameters with type>): <return>`
  - <fields, table names, route names>
- Steps:
  1. <concrete step>
  2. <concrete step>
- Traps: <what seems right and is not in this project>
- Tests: <what to test and where>
- Done when: <command or test that proves it>

## Expected tests
- Back: <what to test>
- Front: <what to test>
- QA: <acceptance criteria that need to be verified with the running system>

## Risks
- <Risk> — <how the design protects itself>

## Why
- <Reason for the choices that were not obvious>

## What I discarded
- <Alternative — reason>

## What I did not verify
- <What was left unchecked in the code>

## Documentation changes
<Ready text for the analyst to apply when the delivery is approved. One entry per file, or "none".>
- `docs/project/map.md`: <new line or section, as it should look>
- `docs/project/architecture.md`: <what changes>
- `docs/project/contracts/<module>.md`: <routes that go from proposed to current>

## What the next one needs to know
- <Traps, names, details the devs cannot miss>

## Questions answered
<Filled in during implementation.>
### YYYY-MM-DD · <backend dev | frontend dev> · <task>
- Question:
- Answer:
- Why:
- Changed the design: no | yes — <what changed and who was affected>
```

## Technical decision

File: `docs/memory/decisions/YYYY-MM-DD-<subject>.md`, in the team's decision format, with these extra fields when it is a technology choice:

```markdown
## Comparison
| Option | Solves the problem? | Cost (weight, performance, learning) | Health (maintenance, license, security) |
|---|---|---|---|
| <chosen> | | | |
| <alternative> | | | |
| Use nothing | | | |

## Sources consulted
- <official documentation, version and date of consultation>

## Approval
<"approved by the user on YYYY-MM-DD" for a hard-to-undo choice, or "tech lead decision: localized scope">
```

## Contract of a route

Use a language-independent format. If the project already uses OpenAPI, shared types or another standard, write there and only point to the path in the handoff.

```markdown
### POST /orders/{id}/cancellation

Status: proposed | current
Permission: customer who owns the order; admin
Requirements: FR-ORD-012, BR-ORD-004

Input:
| Field | Type | Required | Rule |
|---|---|---|---|
| reason | text | yes | 5 to 500 characters |

Output (200):
| Field | Type | Note |
|---|---|---|
| id | integer | |
| status | text | always "cancelled" |
| refund | object or null | null when there was no payment |

Errors:
| Status | Code | When | Message for the user |
|---|---|---|---|
| 403 | ORDER_OF_ANOTHER_CUSTOMER | the order is not the logged-in customer's | You cannot cancel this order. |
| 409 | DEADLINE_PASSED | the cancellation deadline has passed | The deadline to cancel this order has ended. |
| 422 | INVALID_REASON | reason empty or out of size | Tell us in a few words why you are cancelling. |

Example:
Input: { "reason": "I entered the wrong address" }
Output: { "id": 381, "status": "cancelled", "refund": { "amount": 45.90 } }
```

Error codes are for the front to decide what to show; the message is the suggestion aligned with what the designer defined in the error states. If the designer already wrote the text, use theirs.

## docs/project/map.md

It answers two questions: **where it lives** and **what breaks if I change it**. It is the team's most used document, so it must fit a quick read.

```markdown
# Code map

Checked on: YYYY-MM-DD, at commit <short code>

## Entry points
- <e.g. API> — `<path>` · starts with `<command>`
- <e.g. site> — `<path>` · starts with `<command>`

## Modules
| Module | What it does | Where it lives | Depends on | Who depends on it |
|---|---|---|---|---|
| <orders> | <one line> | `<main folders or files>` | <stock, payment> | <reports> |

## If you change this, check that
| If you change | Also check | Why |
|---|---|---|
| `<shared function, table or type>` | `<who uses it>` | <what breaks> |

## Where to do each thing
| I want to | Follow the example of |
|---|---|
| Create a route | `<model file>` |
| Create a screen | `<model file>` |
| Create a table or field | `<model migration>` |
| Write a test | `<model test>` |

## Data
| Table or collection | Owner | Who else reads or writes |
|---|---|---|

## Points of attention
- <fragile part, untested or with two patterns coexisting> — `<path>`

## Not confirmed
- <what could not be verified in the code>
```

Remove the section that does not apply. In a large project, keep only the general table here and create `map-<module>.md` for the module that needs detail.

When applying a change, update the module's row and the date with the commit.

## docs/project/architecture.md

```markdown
# Architecture

Last updated: YYYY-MM-DD

## Overview
<How the parts connect, in a few lines.>

## Stack
| Piece | Technology and version | Why | Decision |
|---|---|---|---|
| <e.g. database> | <e.g. PostgreSQL 17> | <reason in one line> | <path of the decision, if any> |

## Structure and layers
<Where each kind of thing lives and who may call whom.>

## Patterns
<How the project does validation, error handling, authentication, data access, naming. An example path for each.>

## Pattern for new code
<Only when two or more ways of doing the same thing coexist.>
| Subject | Ways that exist | New code follows | Example |
|---|---|---|---|
| <validation> | <in the route; with a schema> | <with a schema> | `<file>` |

Old code stays as it is and changes when a task goes through it.

## Integrations
<External services, what they are for, where they are in the code.>

## Current decisions
- <Decision> — docs/memory/decisions/<file>.md
```

Write what is true today. The history of why it changed lives in the decisions.

## docs/project/contracts/

One file per module (`contracts/<module>.md`), with the routes in the format above. A removed route stays in the file marked `Removed on YYYY-MM-DD (plan: <file>)`.
