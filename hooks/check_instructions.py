"""PreToolUse hook (Agent tool): checks the instructions before a team agent starts.

It only acts when the briefing belongs to the team, that is, when it cites docs/memory/ or starts with
"You are the <role> for this task". Any other agent passes straight through.

In the plan it checks: acceptance criteria, out of scope and definition of done.
For devs it also checks that each of the tech lead's tasks has "Done when".
Before QA and security, it also checks that the reviewer approved and left the evidence of the
checks they ran (the "Checks run" table in their handoff).
Before the devs, it checks that back and front do not touch the same files when they work in parallel.

It checks presence and obvious vagueness. It cannot tell whether a criterion is right.
When it blocks, it records the reason in docs/memory/agent-log.jsonl (see audit_log.py).
"""
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

import audit_log

EMPTY = {
    "", "-", "...", "?", "to be defined", "to be agreed", "to fill in", "fill in", "define", "define later",
    "later", "pending", "tbd", "todo", "n/a", "na", "not applicable",
}
NOTHING = re.compile(r"^(none|nothing|no)\b")
VAGUE = re.compile(
    r"(works|working|work) (correctly|well|properly|fine|perfectly|as expected)"
    r"|^(it )?(should )?work(s)?\.?$|(everything|system|screen|page) (is )?(ok|okay|fine|working)"
    r"|intuitive|user.?friendly|easy to use|good experience|nice|pretty|beautiful|adequate(ly)?|properly"
    r"|without (any )?(errors|bugs|problems)\.?$|^validate\b|^test\b"
)
# Sign that the criterion describes a concrete situation, even if it uses a vague word.
CONCRETE = re.compile(r"\d|[\"'`“”]|\b(on|when|if|after|with|without) \w+.*[,:]")


def plain(text):
    no_accent = unicodedata.normalize("NFKD", text)
    return "".join(c for c in no_accent if not unicodedata.combining(c)).lower().strip()


def read(path):
    text = path.read_text(encoding="utf-8-sig")
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def section(text, name):
    """Content of the '## <name>' section (name is an accent-free regex), or None if it does not exist."""
    lines, inside = [], False
    for line in text.splitlines():
        heading = re.match(r"^(#{1,2})\s+(.*)$", line)
        if heading:
            if inside:
                break
            inside = bool(re.match(name, plain(heading.group(2))))
            continue
        if inside:
            lines.append(line)
    return "\n".join(lines) if inside or lines else None


def items(text):
    """List items or loose lines; an indented line continues the previous item."""
    out = []
    for line in text.splitlines():
        if not line.strip() or re.match(r"^\s*#{3,}\s", line):
            continue
        marker = re.match(r"^\s*(?:[-*+]|\d+[.)])(?:\s+|$)(?:\[[ xX]\]\s*)?(.*)$", line)
        if marker:
            out.append(marker.group(1).strip())
        elif out and line[0].isspace():
            out[-1] += " " + line.strip()
        else:
            out.append(line.strip())
    return out


def empty(item):
    text = plain(item).strip("*_ ").rstrip(".")
    return text in EMPTY or text.startswith("to be defined") or bool(re.fullmatch(r"<[^>]*>", text))


def only_nothing(item, words=2):
    """"None", "nothing more": says there is nothing, without explaining."""
    text = plain(item)
    return bool(NOTHING.match(text)) and len(text.split()) <= words


def find(prompt, cwd, folder, suffix=""):
    """Files from docs/memory/<folder>/ cited in the briefing: list of (cited text, Path or None)."""
    text = prompt.replace("\\", "/")
    pattern = rf"docs/memory/{folder}/[^\s\"'`<>()\[\]]*{suffix}[^\s\"'`<>()\[\]]*\.md"
    found = {}
    for m in re.finditer(pattern, text):
        relative = m.group(0)
        candidates = []
        line = text[text.rfind("\n", 0, m.start()) + 1 : m.start()]
        absolute = re.search(r"(?:[A-Za-z]:/|(?<![\w.])/)[^\"'`<>]*$", line)
        if absolute:
            candidates.append(Path(absolute.group(0) + relative))
        bases = [Path(cwd), *Path(cwd).parents]
        if os.environ.get("CLAUDE_PROJECT_DIR"):
            bases.append(Path(os.environ["CLAUDE_PROJECT_DIR"]))
        candidates += [b / relative for b in bases]
        found[relative] = next((c for c in candidates if c.is_file()), None)
    return list(found.items())


def check_plan(path):
    text = read(path)
    if re.search(r"^.*\bstatus:\s*complet", plain(text), flags=re.M):
        return []  # old plan cited as a reference
    gaps = []

    criteria = section(text, r"acceptance criteri")
    listing = items(criteria or "")
    if not listing or any(empty(i) or only_nothing(i) for i in listing):
        gaps.append(
            "Acceptance criteria: not filled in. Each one must state the action and the expected result."
        )
    else:
        for item in listing:
            s = plain(item)
            if VAGUE.search(s) and not CONCRETE.search(s):
                gaps.append(
                    f'Vague acceptance criterion: "{item}". State the action and a result that can be verified.'
                )

    listing = items(section(text, r"out of scope") or "")
    if not listing or any(empty(i) for i in listing):
        gaps.append('Out of scope: not filled in. If nothing is left out, write "None: <reason>".')
    elif any(only_nothing(i, 3) for i in listing):
        gaps.append('Out of scope: "none" needs the reason, e.g. "None: <reason>".')

    done = section(text, r"definition of done")
    listing = items(done or "")
    if not listing or any(empty(i) for i in listing):
        gaps.append(
            "Definition of done: not filled in. Point to docs/project/definition-of-done.md "
            "and add whatever is specific to this task."
        )
    elif "definition-of-done.md" in done:
        root = path.parents[3]  # <project>/docs/memory/plans/<file>
        general = root / "docs" / "project" / "definition-of-done.md"
        if not general.is_file():
            gaps.append(
                "Definition of done: the plan points to docs/project/definition-of-done.md, but the file "
                "does not exist. Create it from the template in references/records.md of the requirements-analyst."
            )
        else:
            rules = [l for l in read(general).splitlines() if re.match(r"^\s*[-*+]\s", l)]
            content = items("\n".join(rules))
            if not content or any(empty(i) or re.search(r"<[^>]*\s[^>]*>", i) for i in content):
                gaps.append(
                    "Definition of done: docs/project/definition-of-done.md is empty or has a "
                    "template field left to fill in."
                )
    elif all(only_nothing(i, 3) for i in listing):
        gaps.append("Definition of done: cannot be empty; every task has one.")
    return gaps


def task_paths(block):
    """Paths cited in a task's "Files:" field (without the "— create | change")."""
    found = re.search(r"^[ \t]*[-*]?[ \t]*files?:\**[ \t]*(.*(?:\n[ \t]+\S.*)*)", block, flags=re.I | re.M)
    out = set()
    for part in items(found.group(1)) if found else []:
        for path in part.split(","):
            path = re.split(r"\s+[—–-]\s+", path)[0].strip().strip("`*").replace("\\", "/").lower().rstrip("/")
            if path and not empty(path):
                out.add(path)
    return out


def check_parallel(blocks):
    """Back and front in parallel cannot touch the same file: one dev would overwrite the other."""
    sides = {"B": set(), "F": set()}
    without_files = []
    for block in blocks:
        name = re.split(r"\s*·|\n", block.strip())[0].strip()
        if not re.match(r"[BF]\d", name, flags=re.I):
            continue
        found = task_paths(block)
        if not found:
            without_files.append(name)
        sides[name[0].upper()].update(found)
        sides.setdefault("has" + name[0].upper(), True)
    if not (sides.get("hasB") and sides.get("hasF")):
        return []  # only one side works: nothing to cross-check
    gaps = [f'Task {n}: with back and front in parallel, the "Files" field with the paths it touches is missing.'
            for n in without_files]
    for b in sorted(sides["B"]):
        for f in sorted(sides["F"]):
            if b == f or b.startswith(f + "/") or f.startswith(b + "/"):
                gaps.append(
                    f"Back and front touch the same file: {b}. Each file has a single owner: "
                    "the tech lead must assign it to one task, or create an integration task after both."
                )
    return gaps


def check_reviewer(plan):
    """QA and security only start after the reviewer approves, with the evidence of what they ran."""
    if re.search(r"left out:[^\n]*\breviewer", plain(read(plan))):
        return []  # the analyst recorded in the plan that the reviewer is not part of this task
    handoff = plan.parents[1] / "handoffs" / f"{plan.stem}-reviewer.md"
    if not handoff.is_file():
        return [f"The reviewer has not yet looked at this task: docs/memory/handoffs/{handoff.name} is missing. "
                "QA and security come after them."]
    text = read(handoff)
    if not re.search(r"^status:\s*approved\s*$", plain(text), flags=re.M):
        return [f"The reviewer has not approved yet (docs/memory/handoffs/{handoff.name}). "
                "Send the problems back to the dev and call the reviewer again."]
    checks = section(text, r"checks run") or ""
    rows = re.findall(r"^\|\s*`[^`]+`\s*\|\s*(\d+|timeout)\s*\|", checks, flags=re.M)
    none = re.search(r"no automated checks:\s*\S", plain(checks))
    if not rows and not none:
        return [f"The reviewer's handoff (docs/memory/handoffs/{handoff.name}) has no evidence of the checks: "
                'the "## Checks run" section is missing, with each command and its exit code '
                '(generate it with verify.py), or "No automated checks: <reason>".']
    if any(c != "0" for c in rows):
        return ["The reviewer approved, but their checks table has a command that failed. "
                "A reviewer does not approve with a red check: call them again."]
    return []


def team_context(entry):
    """Role, plan and project root of a team call; None if the agent is not part of the team."""
    prompt = (entry.get("tool_input") or {}).get("prompt") or ""
    cwd = entry.get("cwd") or os.getcwd()
    role = re.search(r"you are the (.{1,40}?) for this task", plain(prompt))
    plans = find(prompt, cwd, "plans")
    if not role and not plans:
        return None
    cited, path = next(((c, p) for c, p in plans if p), (plans[0][0] if plans else None, None))
    return {"role": role.group(1) if role else None, "plan": cited,
            "root": audit_log.project_root(cwd, path)}


def check(entry):
    prompt = (entry.get("tool_input") or {}).get("prompt") or ""
    cwd = entry.get("cwd") or os.getcwd()
    s = plain(prompt)
    role = re.search(r"you are the (.{1,40}?) for this task", s)
    plans = find(prompt, cwd, "plans")
    if not role and not plans:
        return []

    if not plans:
        return ["The briefing does not cite the plan (docs/memory/plans/<file>.md). Write the plan and cite its path."]
    gaps = []
    for cited, path in plans:
        if path is None:
            gaps.append(f"The cited plan does not exist: {cited}")
        else:
            gaps += check_plan(path)

    if role and re.search(r"\bdev\b|developer", role.group(1)):
        for cited, path in find(prompt, cwd, "handoffs", "tech-lead"):
            if "feasibility" in cited:
                continue
            if path is None:
                gaps.append(f"The tech lead's handoff does not exist: {cited}")
            else:
                gaps += check_tasks(path)

    if role and re.match(r"qa\b|security|quality", role.group(1)):
        for _, path in plans:
            if path is not None:
                gaps += check_reviewer(path)
    return gaps


def check_tasks(path):
    text = section(read(path), r"tasks")
    blocks = re.split(r"^###\s+", text or "", flags=re.M)[1:]
    if not blocks:
        return ['Tasks: the tech lead\'s handoff has no tasks under "## Tasks" (### B1, ### F1...).']
    gaps = []
    for block in blocks:
        name = re.split(r"\s*·|\n", block.strip())[0].strip()
        found = re.search(r"done when:\**[ \t]*(.*(?:\n[ \t]+\S.*)*)", block, flags=re.I)
        parts = items(found.group(1)) if found else []
        if not parts or any(empty(p) for p in parts):
            gaps.append(f'Task {name}: "Done when" is missing, with a command or test that proves it.')
    return gaps + check_parallel(blocks)


def main():
    entry = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    gaps = check(entry)
    if not gaps:
        return
    ctx = team_context(entry)
    if ctx:
        audit_log.record(ctx["root"], event="blocked", role=ctx["role"], plan=ctx["plan"], reasons=gaps)
    reason = (
        "Agent not started: the instructions are incomplete.\n- "
        + "\n- ".join(gaps)
        + "\n\nFix it and call again. If it is a requirements question, ask the user: "
        "do not make up content just to get past this. If it is about a task, resume the same tech lead."
    )
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))


if __name__ == "__main__":
    main()
