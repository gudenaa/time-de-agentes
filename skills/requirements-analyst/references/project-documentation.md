# Project documentation

`docs/memory/` is the diary: it tells what was done in each task and only grows.
`docs/project/` is the snapshot: it says how the system is **today** and is updated with every change.

Both exist because they answer different questions. Without the snapshot, anyone who wants to know how a rule works now has to read the whole history and guess which version still holds. Without the diary, nobody knows why the rule is the way it is.

**These documents are the team's main source.** They were made for quick decisions, so each one answers one question, is short, and points to the code path instead of copying it. A long document nobody updates is worse than none, because it misleads.

## Who owns what

| Document | Owner |
|---|---|
| Vision, requirements, business rules, glossary, definition of done | you (analyst) |
| Index (`docs/README.md`) and decisions index | you (analyst) |
| Code map, architecture and API contracts | tech lead |
| Design system | product designer |
| Regression (`regression.md`) | QA |

You do not write the others' part; you only apply, at closing, the text the tech lead left ready under "Documentation changes". If you notice that the architecture or the design system is out of date, record it as a pending item in the plan.

## Structure

```
docs/
├── README.md               index: which document answers each question
├── memory/                 diary: plans/, handoffs/, decisions/ (with _index.md)
└── project/                how it is today

docs/project/
├── map.md              where each module lives, who depends on whom, what breaks together
├── architecture.md     stack, layers and patterns, with the reason
├── contracts/          routes and formats, one file per module
├── vision.md           what the product is, for whom, the problem it solves, what it does not do
├── glossary.md         domain terms, one meaning each
├── definition-of-done.md   what every task must meet (template in records.md)
└── requirements/
    ├── _index.md       list of modules and the prefix of each
    └── <module>.md     requirements and rules of a module
```

Create only what has real content. An empty file, or one with a template field left to fill in, does not go in.

If the project already has documentation somewhere else or in another format (for example an FR/BR/UC standard defined in CLAUDE.md or by a project skill), follow what exists instead of creating this parallel structure, and make `docs/README.md` point to it.

### docs/README.md

The front door. Any agent starts here and opens only what it needs.

```markdown
# Documentation

Last updated: YYYY-MM-DD

| I want to know | Where it is |
|---|---|
| What the product is and for whom | project/vision.md |
| Where something lives in the code and what breaks if I change it | project/map.md |
| Which technology and pattern to use | project/architecture.md |
| Which rule applies to <module> | project/requirements/<module>.md |
| The format of a route | project/contracts/<module>.md |
| When a task is done | project/definition-of-done.md |
| Why we chose something | memory/decisions/_index.md |
| How it was done before (old documentation) | <path, and whether it is current> |

## Module status
| Module | Requirements | Contracts | Notes |
|---|---|---|---|
| <module> | done / partial / code only | done / missing | <what is open> |
```

List only what exists. The module status matters: it warns the reader that where it says "code only", only the code answers. Update the module's row with every task that goes through it.

### docs/memory/decisions/_index.md

One line per decision, newest on top, so you can find them without opening all of them:

```markdown
| Date | Decision | Subject | Validity |
|---|---|---|---|
| 2026-12-13 | Cancellation only within 30 minutes | orders | [current](2026-12-13-cancellation-window.md) |
```

Only you write in this file, when closing the task, so two agents do not edit it at the same time.

## Setting up the base

The minimum set of documents every project needs, created once. If the project **already has code**, follow "A project that already started", which uses these steps and adds what is specific to a project with history.

1. **See what already exists** (README, CLAUDE.md, wiki, OpenAPI, architecture comments) and reuse it.
2. **You write** the business side: a short `vision.md`, `glossary.md` with the terms that have already appeared, `definition-of-done.md`, and the requirements **only of the modules the request touches**. What is unclear becomes a question, not text.
3. **The tech lead writes** the technical side: `map.md` with all modules, at a general level, and `architecture.md`. Call them even if the task would not otherwise need them, and note the reason in the plan ("set up the technical base, once per project"). If they are already on the team, they do it in the same call as the design. The plan must be written first, because the briefing cites its path; with no request alongside, write a short plan just for the base.
4. **You close** with `docs/README.md` and `_index.md`, and show the user what was created and what was left undocumented.

**New project, no code yet:** there is nothing to map. Create your part; the architecture and the map are born at the close of the first delivery, with the text the tech lead left in the handoff.

Do not document the whole project at once on your own: the base covers the general map and what the task touches, and the rest grows with each task. Document everything only when the user asks.

If the project has a `CLAUDE.md`, propose to the user adding a line pointing to `docs/README.md`. Do not change that file unless they accept.

## Format of a module

```markdown
# <Module>

Last updated: YYYY-MM-DD · Plan: docs/memory/plans/<file>.md

## Functional requirements
### FR-<PREFIX>-001 · <short name>
<Expected behavior, in a full sentence.>
Source: <user on YYYY-MM-DD | plan | code: path>

## Business rules
### BR-<PREFIX>-001 · <short name>
<The rule, with exact values: limits, deadlines, who can do what.>
Source: <...>
Used by: FR-<PREFIX>-001

## Decided, not yet built
| Code | What should hold | How it is today | Decision |
|---|---|---|---|
| D-<PREFIX>-01 | <the new rule> | <what the code does> | <link in docs/memory/decisions/> |

## Open
- <A point nobody has decided yet>

## Known defects
- <What does not work as it should, where, and whether it was executed or only read>
```

Remove the last three sections when they are empty.

Writing rules:

- **A code is never reused.** A removed requirement stays in the file, marked `Removed on YYYY-MM-DD (plan: <file>)`. That way, a code cited in an old plan still leads somewhere.
- **FR and BR are the current behavior**, without history. The "how it was before" stays in the diary.
- **A decided rule that the code does not yet meet is `D`**, never BR. Mixing the two makes the next agent think it already works. Mark the current rule with "Will change: D-...", record the decision and, in the decisions index, the validity "current, not built".
- **When the decision is delivered,** the rule moves up to FR or BR, the row leaves the table and the index changes to "current".
- **Cite the function or the file, not the line.** The line number gets old on the first change.
- **A new term goes into the glossary** in the same task in which it appears.

## Updating when closing a task

In the closing step, if the task created, changed or removed behavior:

1. Update the file of the affected module.
2. Write in the plan which codes were created, changed or removed ("Project requirements" field).
   Also apply what the tech lead left under "Documentation changes".
3. Only record as a requirement what was **delivered and verified**. What was left half done stays in the plan, not in the snapshot.

A task that does not change behavior does not touch the requirements. But if it changed the **structure** (new module, moved folder, dependency between modules), the map and the architecture change anyway.

Found a wrong document in the middle of another task? Fix it if it is yours and you are sure of the answer; otherwise, record it as a pending item. A wrong document is worse than a missing one.

## A project that already started

Use it when there is code but not this structure: the project was born with another way of working. You lead and the tech lead follows from start to finish. The goal is to bring **the knowledge** into the structure, without touching the code.

It kicks in:

- **on the first normal or complex task** in such a project: steps 1 to 4, step 5 only for the modules the task touches, and step 7. Then the task proceeds;
- **when the user asks** to document or adopt the project: all steps.

On a minimal or small task, do the task and propose this at the end, in one line.

### 1. Survey what exists

README, `CLAUDE.md`, documentation folders, wiki, OpenAPI, comments, tests and the git history (the `git log` of the last months shows what changes most and what is in progress). Also check for half-done work: open branches and uncommitted changes. Do not touch them.

Build a list: document, subject, looks current or old.

### 2. Agree with the user

Ask everything at once, only what the files do not answer:

- what the product is and who uses it, if it is not clear;
- which parts are the most important or cause the most trouble (that is where you start);
- what to do with the old documentation: **keep it where it is and point to it in the index** (recommended), or bring the content into the new structure;
- after the base, whether the other modules will be documented now, one at a time, or little by little, with each task (recommended in a large project).

### 3. Technical base, with the tech lead

Write the plan and call the tech lead in "Set up the technical base" mode, **only for stage 1** (map and architecture). The module is another call, in step 5: asking for everything at once in a large project once cost 460 thousand tokens.

Measure first with `git ls-files`. Above 100 code files, tell the user in one line that this part takes longer and costs more than a regular task.

Say in the briefing what they do not need to discover: huge or accumulated files, old documents you have already read, folders to ignore. Also ask for, because the project has history:

- the **patterns that coexist** (two ways of validating, of accessing the database, of naming) and which one new code should follow;
- the **decisions you can see in the code** that nobody recorded.

Choosing the pattern for new code is the user's decision when both sides carry weight. Bring the question with the tech lead's recommendation and record the answer in `docs/memory/decisions/`.

### 4. Business base

Write the vision, glossary and definition of done from what you found. The definition of done starts from what the project **can already meet**: if there are no tests, do not require tests; record it as an improvement and ask.

### 5. Module by module

Start with the most important one, or the one the task touches. In each, read routes, services, validations, screens and tables, and separate:

- **Clear behavior:** the code does this unambiguously. It becomes a requirement, with the source "code: path".
- **Rule or accident?** It may be a business rule or just an implementation detail (a fixed limit, a status that never changes, a validation only on the front). It becomes a question for the user.
- **Contradiction:** two parts of the code, or the code and the old documentation, disagree. It becomes a question, showing both sides.
- **Cannot be understood by reading:** ask the tech lead who did that module, with `SendMessage`. They answer what the code does; what it **should** do stays with the user.

The module survey is the tech lead's, in their stage 2: contract, "Rules I saw in the code" table and questions in order of importance. For each new module, open a new tech lead, who starts from `map.md`; carrying the previous one's context costs more.

With the handoff in hand:

1. **Spot-check.** Open the most serious rules and the contradictions in the code before taking them to the user.
2. **Ask at most eight**, in two rounds, the ones that change money, access or what the customer sees. The rest goes to "Open". Twenty questions in a row make people answer anything.
3. **Explain each question in plain language**, saying how it is today.
4. **Write it down.** What the user decided differently from the code becomes `D` and a decision. What is a defect becomes "Known defects"; do not fix it here.
5. **An answer that opens another doubt** also goes to "Open", with the question already written.

What the code does is not automatically what the system should do. A bug documented as a requirement becomes a rule, and the next agent will protect it.

### 6. Old documentation

- **Kept:** it goes into `docs/README.md` with its path. Do not copy the content, so there are no two versions.
- **Brought in:** check it against the code first, write it in the new place and leave a line in the old one pointing to it.
- **Giant, mixing rules, history and plan:** propose splitting it. What is still plan or risk goes to `docs/project/` (`roadmap.md`, `open-risks.md`); the history goes to `docs/memory/`, with a note at the top saying it is history. Do it like this:
  1. Search the project for who cites the document and how (name, section number). In its place goes a summary with links that **keeps the section numbers**.
  2. Split with `scripts/split_document.py`, from this skill. It checks that no line vanished or repeated and proves that the parts, together, equal the original. Do not split by copying by hand or summarizing.
  3. Only after the proof, replace the original with the summary and adjust the internal links.
  4. The rules move to `requirements/` little by little, module by module, checked against the code.
- **Old or wrong:** flag it in the index ("outdated, the code rules") and propose deleting it. Only delete or move with the user's yes.

### 7. Close

Check by script, not by eye: every link in the new documents opens, every cited file exists and `git diff` shows nothing outside the documentation.

Close `docs/README.md` with the status of each module. It is what lets you continue in another session without starting over:

```markdown
## Module status
| Module | Requirements | Contracts | Notes |
|---|---|---|---|
| orders | done | done | |
| stock | partial | missing | 3 open questions in requirements/stock.md |
| reports | code only | missing | |
```

Show the user what was created, what stayed open and the points of attention the tech lead found.

### What not to do here

- **Do not refactor or "standardize" the code.** Old code stays as it is and changes when a task goes through it. If a rework is worth it, it is another request, with its own plan.
- **Do not invent the past.** With no record of the reason, write "reason not recorded".
- **Do not hold up the user's request** to document what it does not touch.

If a project has **part** of the structure, do not start over: see in the index what is missing and continue from there.
