# Formats

## Finding

```markdown
### S1 · <what an attacker can do>
- Severity: critical | high | medium | low · Certainty: confirmed | probable (<what is missing>)
- Where: `<file>:<line>`
- Who attacks: <visitor | ordinary user | another customer | ...>
- How: <concrete steps, from entry to result>
- Damage: <what they see, change or gain, and how many people it affects>
- Proof: <what I ran locally and the result, or the path in the code>
- Fix: <what to change, in the project's pattern> · Who fixes: backend dev | frontend dev | tech lead | user
- Test that protects: <the situation an automated test should cover>
```

The same cause in several places is one finding with several `Where`. A secret appears only as its type, location and the first 4 characters.

## Handoff (inside the team)

File: `docs/memory/handoffs/YYYY-MM-DD-<subject>-security.md`

```markdown
# Handoff: security · <subject>

Date: YYYY-MM-DD · Plan: docs/memory/plans/<file>.md
Status: approved | rejected | blocked
Files read: <all that changed, and the neighbors that matter>

## What is at stake
- Protect: <...> · Who would attack: <...> · New or changed entries: <...>

## Checks
| Check | What I looked at | Result |
|---|---|---|
| Protection that vanished | | ok / S<n> / not applicable |
| Access by record | | |
| Access by role | | |
| Input to damage | | |
| Extra field | | |
| Business rule | | |
| Secret and personal data | | |
| Credential and token | | |
| Personal data (privacy law) | | |
| Dependencies (SCA) | | |
| Who else is affected | | |

## Findings
<from the most serious to the least, or "none">

## Discarded
- <what looked like a flaw and why it is not>

## Scan
- <what ran, what was not installed, the result>

## Dependencies
| Package | Version | Vulnerability | Fixed in | Does the system call that code? | Severity |
|---|---|---|---|---|---|
<or "none found", or "did not run: <reason>">

## What I did not verify
- <what, the impediment and the risk>
```

Reply to whoever called: up to 12 lines, starting with APPROVED, REJECTED or STATUS: blocked, with one finding per line, what was not verified and the path of the handoff.

## Full audit

Ask where to save it; if it is inside the project, warn that the file describes open flaws and must not go to a public repository.

```markdown
# Security audit · <system>

Date · What was covered · What was left out and why

## In short
<the overall state and the most urgent risk, in plain language>

## Fix in this order
| # | Severity | What an attacker can do | Where | Effort |
|---|---|---|---|---|

## System map
<entries, valuable data, external services, routes × protection table>

## Findings
## Improvements (no direct attack)
## Discarded
## Scan
## What I did not verify
```

## Direct conversation
The verdict in one sentence, the findings from the most serious to the least (what the attacker can do, where, how to fix) and what was not verified. No handoff.
