# Agent team

You make the request; the analyst understands it, asks the questions, chooses who works and leads the way to delivery.

Full flow: analyst → art director (new visuals only) → designer → tech lead → backend dev and frontend dev → reviewer → QA (and security, when needed) → analyst closes. Each request uses only the people it needs.

## What comes in the plugin

| Type | Items |
|---|---|
| Skills | `requirements-analyst`, `tech-lead`, `reviewer`, `qa`, `cybersecurity`, `art-director`, `product-designer` |
| Agents | `tech-lead`, `backend-dev`, `frontend-dev`, `reviewer`, `qa`, `security` |
| Hooks | Before the agent: blocks if the plan has no acceptance criteria, out of scope or definition of done; blocks QA and security if the reviewer did not approve with the checks run; blocks backend and frontend devs who touch the same file. After the agent: writes the audit log |
| Scripts | `verify.py` (runs the definition of done and returns the evidence), `scan.py` (secrets and vulnerable dependencies), `split_document.py` |
| Templates | `templates/verify-ci.yml`: the same gatekeeper in GitHub CI |

Backend dev and frontend dev have no skill: the instructions are in the agent, and the patterns come from the project and from the tech lead.

## Install

You need Claude Code and Python 3, with the `python` command working in the terminal. Without Python, everything works except the hooks and the scripts.

**From GitHub**, with an account that has access to the repository:

```
claude plugin marketplace add gudenaa/time-de-agentes
claude plugin install agent-team@agent-team-local
```

**From a folder:**

1. Download the `agent-team` folder to a fixed place. Claude Code reads the plugin straight from it: do not move or delete it.
2. In the terminal, replace the path with your folder's:

```
claude plugin marketplace add "<path>/agent-team"
claude plugin install agent-team@agent-team-local
```

3. Open a new session.

To try it without installing: `claude --plugin-dir "<path>/agent-team"`.

**If you already have the skills, agents or hook loose in `~/.claude/`**, remove them after installing. With both, each request finds two versions of the same skill, and the hook runs twice.

## Use

- In the project, ask normally: "I want customers to be able to cancel their order". If the analyst does not step in on her own, use `/agent-team:requirements-analyst`.
- A project that has already started: "put this project in our structure". The code does not change.
- These also work on their own: "test this screen" (`qa`), "review my diff" or "review PR 100" (`reviewer`), "is this secure?" (`cybersecurity`).

## Gatekeeper, safe parallel work and audit

- **Evidence, not word.** The reviewer and QA run `verify.py`, which executes the commands declared in `docs/project/definition-of-done.md` and returns a table with the exit code of each one. A failing command rejects. The hook only lets QA and security start after the reviewer approved with that table in the handoff.
- **In CI too.** A local hook can be skipped. Copy `verify.py` into the project and use `templates/verify-ci.yml` for the same block on the pull request.
- **Security.** The scan covers secrets (and `gitleaks`, if installed) and vulnerable dependencies with `npm`, `pnpm`, `pip-audit`, `dotnet`, `osv-scanner` and `trivy`. Dependencies only go to the internet with authorization in the briefing or in `CLAUDE.md`. The personal data check (privacy law) is part of every security review.
- **Backend and frontend in parallel** require declared `Files` in each task and no shared file. A worktree is optional, for large volume.
- **Audit.** `docs/memory/agent-log.jsonl` keeps one line per event (agent, plan, verdict, reason for each block), without the text of the briefings or the responses. Turn it off with `AGENT_TEAM_LOG=0`.

The records live in the project. Start with `docs/README.md`: `docs/project/` says how the system is today and `docs/memory/` keeps what was done and decided.

## Status on 2026-12-15

Used in a real project: analyst, tech lead (documentation), frontend dev, reviewer and hooks.
Tested only in test projects, with planted defects: QA and security.
Not yet used: backend dev, the tech lead's complete technical design, and the director and designer inside the flow.
Version 1.2.0 news (`verify.py`, the reviewer gate, the parallel-files check, the audit log, .NET and pnpm dependencies): covered by automated tests of the hooks and the script, not yet used in a real project.

## Languages

This is the English version. A Portuguese (Brazil) version of the plugin, with the same behavior, is kept separately.
