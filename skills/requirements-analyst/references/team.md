# Team: who to call, in what order and how

## Staffing table

Start from the row that describes the request. Add the "adds" rows when they apply.

| Type of request | Who is called, in order |
|---|---|
| Conversation, question, explanation | Nobody: you answer |
| Minimal request (text, label or trivial value, no behavior change) | Nobody: you do it, following "Minimal request" in SKILL.md |
| Documenting or adopting a project that already started | tech lead, one call for the base and one per module; no devs, reviewer or QA |
| Small adjustment or bug with an obvious cause | dev on the affected side → reviewer |
| Bug with no obvious cause | dev (diagnosis first, fix afterwards) → reviewer → QA |
| Feature on only one side, following an existing pattern | dev on that side → reviewer → QA |
| Feature involving back and front | tech lead → backend dev ∥ frontend dev → reviewer → QA |
| Feature with a screen that follows the current look | designer → tech lead → backend dev ∥ frontend dev → reviewer → QA |
| New look or new identity | director → designer → tech lead → devs → reviewer → QA |
| **Adds** if it touches the database, an API contract, architecture or a new technical decision | tech lead, even if only one side changes |
| **Adds** if the project has no `docs/project/map.md` and the task is normal or complex | tech lead, once per project, to set up the technical base |
| **Adds** if the request is complex and will have a prototype | tech lead's feasibility opinion before the designer |
| **Adds** if it changes how login, permissions, personal data or payment work | security, alongside QA |

`∥` means in parallel: the two devs work at the same time, each on their own files, guided by the tech lead's contract.

**Safe parallel.** Parallel only works if the two sides do not step on each other:

1. The contract comes first, from the tech lead, and is the only bridge between the sides.
2. Each task declares the `Files` it touches and no file belongs to both sides. The hook blocks the dev if there is a conflict; send it back to the tech lead, who creates an integration task for what is shared.
3. **A worktree is optional**, for large volume or when the conflict cannot be avoided: call each dev with worktree isolation, merge one branch at a time and send the conflict to the tech lead. Otherwise, the same folder is enough.
4. The reviewer checks the result against the contract (and against the API specification, when there is one) before QA.

**Gate before QA.** The hook only lets QA and security start after the reviewer has approved and written the "Checks run" table, with the exit code of each command in the definition of done. If the reviewer is left out, write in the plan "Left out: reviewer — <reason>".

The table is the starting point, not a law. If you remove or add someone, record the reason in the plan. If the tech lead says only one of the devs is needed, call only that one.

## The roles

| Role | What they do | Agent |
|---|---|---|
| director | Visual direction and identity | `general-purpose` with the `agent-team:art-director` skill |
| designer | Screen, flow, states, interface texts and accessibility | `general-purpose` with the `agent-team:product-designer` skill |
| tech lead | Technical authority: technology, design, contract, detailed tasks, the model for each task, the devs' technical questions | `agent-team:tech-lead` |
| backend dev | Implements the tech lead's back tasks | `agent-team:backend-dev` |
| frontend dev | Implements the tech lead's front tasks | `agent-team:frontend-dev` |
| reviewer | Reads the delivered code and compares it with the plan, the contract, the patterns and the definition of done | `agent-team:reviewer` |
| QA | Uses the running system and verifies each acceptance criterion and the edge cases | `agent-team:qa` |
| security | Thinks like an attacker: who would abuse the change, by where and with what damage | `agent-team:security` |

Agents with the `agent-team:` prefix come from this plugin and carry only the tools and instructions of the role. In a measurement with the same review, the `reviewer` spent about 16 thousand tokens, against 68 thousand for `general-purpose`. So always use the dedicated agent when one exists.

## How to call each one

1. Call by the name in the table above. Use the full name, with the prefix. If the project has its own agent for the role in `.claude/agents/` (e.g. `reviewer`), it takes the place of the one here.
2. If the name is not recognized (session opened before installing the plugin), use `general-purpose`, tell it to read this plugin's `agents/<name>.md` file as instructions, by the full path (it sits two folders above this skill's folder), and warn the user that a new session is cheaper.
   The dedicated agents do not have the `Skill` tool. If the project has a development or review skill, pass its SKILL.md full path in the briefing, for them to read as a file. Whatever the skill says to ask or approve with the user is still yours.
3. Do not ask any agent to call other agents. You decide the team; an agent that builds its own team strays from the plan and the expected cost.
4. Devs receive in the briefing the tech lead's handoff and only the tasks of their side (B1, B2... or F1, F2...).

### Grouping tasks

Each agent opened pays the entry cost again (instructions, tools, reading the project), whatever the model. So:

- **One dev per side.** Give the same dev all the tasks of their side, in sequence, in a single call.
- **Tasks of different models:** if they are few and small, group them under the highest model among them. A `haiku` task done by the `sonnet` dev who is already open tends to be cheaper than opening another agent. Separate only when the mechanical block is large.
- **Two devs on the same side** only when the volume is too large for one and the files do not cross.
- **A fix goes back to the same dev**, with `SendMessage`, instead of opening another. Only open a new one if you need to raise the model.

### Models

The expensive thinking happens once, in the tech lead; execution is cheap. This only works because the tech lead delivers detailed tasks and the reviewer is strong enough to catch the subtle mistakes of a simpler model.

| Role | Model |
|---|---|
| Analyst (you) | the main session's; preferably `opus` |
| Director, designer | `sonnet`; `opus` for a new identity |
| Tech lead | `opus` |
| Devs | whatever the tech lead marked on each task: `haiku` for mechanical, `sonnet` for logic |
| Reviewer | `opus` |
| QA | `sonnet` |
| Security | `opus` |

If a role has no model marked and you are in doubt, go one level up.

### Questions during implementation

When a dev comes back blocked, look at the type of question:

- **Technical** (how to do it, which name, which pattern, the contract does not cover a case): **resume the same tech lead** with `SendMessage`, using the agent ID you noted in the plan. They still have the whole context of the design. Do not create a new tech lead: they would start from zero and might answer differently.
- **About requirements** (what the system should do): take it to the user.

Then resume the dev with the answer. If the tech lead says the answer **changes the design**, also warn the other affected dev.

### Checking the reviewer's and QA's handoff

Before sending the problems to the dev, moving on to the next one or closing the task, read the tables, the "Checks run" section and the "What I did not verify" section of the handoff. Send it back to the **same** agent, with `SendMessage`, if:

- some acceptance criterion has no result, or the delivery has a screen and it was not opened;
- a line of the minimum in the `qa` skill, or a check in the `reviewer` skill, that applies to the change is missing;
- some file that changed does not appear in the review;
- the reason for not verifying is not a real impediment ("did not use the browser");
- the "Checks run" table is missing, edited by hand, or has a command that failed and was approved anyway.

Say only what is missing and ask them to complete the handoff. It costs less than discovering the rest after the fix. A real impediment (no access, environment, data) goes to the user.

### Rejection by the reviewer or QA

1. **First rejection:** goes back to the dev on that side, with the concrete finding.
2. **Second rejection of the same thing:** raise the task's model one level (haiku → sonnet → opus) and ask the tech lead to revise the task's instruction. Often the repeated error comes from a badly described task, not from the dev.
3. **Third:** stop and take it to the user.

If the problem is in the contract (both sides followed the contract and it still does not work), it goes straight to the tech lead.

### Audit log

A hook writes to `docs/memory/agent-log.jsonl` one line per event: which agent was called, on which plan, the verdict (APPROVED, REJECTED...) and when the hook blocked an agent, with the reason. It does not store the briefing or the response, which may hold secrets or personal data. It serves for post-mortems and for refining the instructions over time. To turn it off: environment variable `AGENT_TEAM_LOG=0`.

## Briefing template

Each agent starts from zero: it only knows what is in the briefing and in the files you tell it to read. Use this structure and keep the first line and the plan path as they are: that is how the hook recognizes a team call and checks the instructions.

```
You are the <role> for this task.

Read before you start:
- Plan: docs/memory/plans/<file>.md
- Previous handoff: docs/memory/handoffs/<file>.md (if any)
- The project's CLAUDE.md
- Documentation this part needs: <only the useful files in docs/project/, e.g. map.md, requirements/orders.md>

Project skill: <full path of the SKILL.md, if there is one; otherwise remove this line>
Use the <name> skill. <only for director and designer, who run on general-purpose>

Your part: <what this agent delivers, in one or two sentences>
You may touch: <files or folders>
Do not touch: <the rest, and what is out of scope in the plan>
Done when: <the acceptance criteria that fall to it> and the plan's definition of done

If you have a question, do not choose on your own: stop and come back with STATUS: blocked,
the exact question and whether it is technical (how to do it) or about requirements (what to do).
You cannot talk to the user or to the tech lead; I take the question
to whoever answers. For devs: the tech lead's handoff is the technical authority;
do not change a name, pattern or contract defined in it on your own.

Before finishing, write your handoff at
docs/memory/handoffs/<YYYY-MM-DD>-<subject>-<role>.md
in the format below. The next agent will only know what is written there.

<paste here the handoff template from references/records.md>
```
