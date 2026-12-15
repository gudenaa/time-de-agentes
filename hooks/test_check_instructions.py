"""Hook tests. Run: python test_check_instructions.py"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("check_instructions.py")
CITES = "- General definition: docs/project/definition-of-done.md\n- For this task: nothing more"
CRITERION = "- When saving without a date, 'Enter the date' appears and nothing is saved"


class Hook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="project with space ")
        self.root = Path(self.tmp.name)
        for p in ("docs/memory/plans", "docs/memory/handoffs", "docs/project"):
            (self.root / p).mkdir(parents=True)
        self.general("- The build passes: `npm run build`\n- No secrets in the code")

    def tearDown(self):
        self.tmp.cleanup()

    def general(self, text):
        (self.root / "docs/project/definition-of-done.md").write_text(
            "# Definition of done\n\nLast updated: 2026-12-13\n\n## Always\n" + text, encoding="utf-8")

    def plan(self, criteria=CRITERION, out="- Bulk editing", done=CITES, status="in progress"):
        text = f"# X\n\nDate: 2026-12-13 · Status: {status}\n\n## Requirements\n- A\n"
        for name, body in (("Out of scope", out), ("Acceptance criteria", criteria),
                           ("Definition of done", done)):
            if body is not None:
                text += f"\n## {name}\n{body}\n"
        (self.root / "docs/memory/plans/p.md").write_text(text + "\n## Impact\n- B\n", encoding="utf-8")

    def tasks(self, text):
        (self.root / "docs/memory/handoffs/p-tech-lead.md").write_text(
            "# P\n\n## Tasks\n" + text + "\n\n## Risks\n- r\n", encoding="utf-8")

    def run_hook(self, prompt=None, role="designer", cwd=None):
        if prompt is None:
            prompt = f"You are the {role} for this task.\n\n- Plan: docs/memory/plans/p.md\n"
            if role.endswith("dev"):
                prompt += "- Previous handoff: docs/memory/handoffs/p-tech-lead.md\n"
        entry = {"tool_name": "Agent", "cwd": str(cwd or self.root), "tool_input": {"prompt": prompt}}
        r = subprocess.run([sys.executable, str(HOOK)], capture_output=True,
                           input=json.dumps(entry, ensure_ascii=False).encode("utf-8"))
        self.assertEqual(r.returncode, 0, r.stderr.decode(errors="replace"))
        if not r.stdout.strip():
            return ""
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(out["permissionDecision"], "deny")
        return out["permissionDecisionReason"]

    def passes(self, **k):
        self.assertEqual(self.run_hook(**k), "")

    def blocks(self, fragment, **k):
        self.assertIn(fragment, self.run_hook(**k))

    def test_agent_outside_the_team_passes(self):
        self.passes(prompt="Find where function X is used")

    def test_complete_plan_passes(self):
        self.plan()
        self.passes()

    def test_missing_section(self):
        for field, fragment in (("criteria", "Acceptance criteria"), ("out", "Out of scope"),
                                ("done", "Definition of done")):
            with self.subTest(field):
                self.plan(**{field: None})
                self.blocks(fragment)

    def test_section_without_real_content(self):
        for text in ("", "- ", "- to be defined", "- <fill in>", "- <!-- nothing -->", "- TBD"):
            for field, fragment in (("criteria", "Acceptance criteria"), ("out", "Out of scope"),
                                    ("done", "Definition of done")):
                with self.subTest(text=text, field=field):
                    self.plan(**{field: text})
                    self.blocks(fragment)

    def test_out_of_scope_none(self):
        self.plan(out="- None")
        self.blocks("needs the reason")
        self.plan(out="- None: the change is only the button text")
        self.passes()

    def test_vague_criterion(self):
        for text in ("- The system should work correctly", "- The screen is intuitive", "- Validate the form"):
            with self.subTest(text):
                self.plan(criteria=CRITERION + "\n" + text)
                self.blocks("Vague")

    def test_concrete_criterion_is_not_blocked(self):
        for text in ("- The button on the login screen shows \"Sign in\"",
                     "- With 500 orders, the list opens in under 2 seconds",
                     "- The customer sees only their own orders",
                     "- Without a date, a warning appears",
                     "- Nothing is saved when cancelling",
                     "- [ ] When cancelling, the status changes\n  to cancelled and the stock goes back"):
            with self.subTest(text):
                self.plan(criteria=text)
                self.passes()

    def test_general_definition(self):
        self.plan()
        self.general("- <project build command> passes")
        self.blocks("left to fill in")
        (self.root / "docs/project/definition-of-done.md").unlink()
        self.blocks("does not exist")

    def test_skill_templates(self):
        skills = HOOK.parent.parent / "skills"
        records = (skills / "requirements-analyst/references/records.md").read_text(encoding="utf-8")
        blocks = [b.split("\n```")[0] for b in records.split("```markdown\n")[1:]]
        template = next(b for b in blocks if "## Acceptance criteria" in b)
        general = next(b for b in blocks if b.startswith("# Definition of done"))
        (self.root / "docs/memory/plans/p.md").write_text(template, encoding="utf-8")
        reason = self.run_hook()
        for fragment in ("Acceptance criteria", "Out of scope"):
            self.assertIn(fragment, reason)
        self.plan()
        target = self.root / "docs/project/definition-of-done.md"
        target.write_text(general, encoding="utf-8")
        self.blocks("left to fill in")
        filled = general.replace("<project command>", "npm run check")
        target.write_text(filled, encoding="utf-8")
        self.blocks("left to fill in")  # the API validator line must also be filled in or removed
        filled = re.sub(r"^- The API specification validates:.*\n", "", filled, flags=re.M)
        target.write_text(filled, encoding="utf-8")
        self.passes()
        lead = (skills / "tech-lead/references/formats.md").read_text(encoding="utf-8")
        task = lead[lead.index("### B1 ·"):lead.index("## Expected tests")]
        self.tasks(task)
        self.blocks("Task B1", role="backend dev")
        self.tasks(task.replace("<command or test that proves it>", "`npm test` passes"))
        self.passes(role="backend dev")

    def test_plan_missing_or_not_cited(self):
        self.blocks("does not exist")
        self.blocks("does not cite the plan", prompt="You are the backend dev for this task. Build the endpoint.")

    def test_completed_plan_is_only_a_reference(self):
        self.plan(criteria=None, status="completed")
        self.passes()

    def test_windows_absolute_path_and_subfolder(self):
        self.plan(out=None)
        self.blocks("Out of scope", cwd=tempfile.gettempdir(),
                    prompt=f"- Plan: {self.root}\\docs\\memory\\plans\\p.md")
        self.blocks("Out of scope", cwd=self.root / "docs/project")

    def test_tech_lead_tasks(self):
        self.plan()
        good = "### B1 · Create route\n- Steps:\n  1. x\n- Done when: `npm test` passes\n"
        self.tasks(good)
        self.passes(role="backend dev")
        self.tasks(good + "\n### B2 · Another\n- Steps:\n  1. x\n")
        self.blocks("Task B2", role="backend dev")
        self.tasks(good + "\n### F1 · Screen\n- Done when: <command or test that proves it>\n")
        self.blocks("Task F1", role="frontend dev")
        self.tasks("### B1 · Route\n- Done when:\n  - `npm test` passes\n  - returns 409\n")
        self.passes(role="backend dev")
        self.tasks("nothing")
        self.blocks("has no tasks", role="backend dev")

    # --- reviewer gate, parallel files and log ---

    def reviewer(self, status="approved", checks="| `npm test` | 0 | passed (3.1 s) |"):
        body = f"# Handoff: reviewer · p\n\nDate: 2026-12-13 · Plan: docs/memory/plans/p.md\nStatus: {status}\n"
        if checks is not None:
            body += "\n## Checks run\n\n| Command | Exit code | Result |\n|---|---|---|\n" + checks + "\n"
        (self.root / "docs/memory/handoffs/p-reviewer.md").write_text(body + "\n## Problems\nnone\n", encoding="utf-8")

    def test_qa_only_after_the_reviewer_approves(self):
        self.plan()
        for role in ("qa", "security"):
            with self.subTest(role):
                self.blocks("has not yet looked", role=role)
                self.reviewer(status="rejected")
                self.blocks("has not approved yet", role=role)
                self.reviewer(status="approved | rejected | blocked")
                self.blocks("has not approved yet", role=role)
                self.reviewer(checks=None)
                self.blocks("evidence of the checks", role=role)
                self.reviewer(checks="| `npm test` | 1 | FAILED |")
                self.blocks("command that failed", role=role)
                self.reviewer()
                self.passes(role=role)
                (self.root / "docs/memory/handoffs/p-reviewer.md").unlink()

    def test_reviewer_without_a_command_states_the_reason(self):
        self.plan()
        self.reviewer(checks="No automated checks: the project has no tests.")
        self.passes(role="qa")

    def test_reviewer_left_out_does_not_block_qa(self):
        self.plan()
        plan = self.root / "docs/memory/plans/p.md"
        plan.write_text(plan.read_text(encoding="utf-8")
                        + "\n## Team\nLeft out: reviewer — text-only change; designer — no screen\n", encoding="utf-8")
        self.passes(role="qa")

    def test_back_and_front_on_the_same_file(self):
        self.plan()
        base = "- Files: {}\n- Done when: `npm test` passes\n"
        self.tasks("### B1 · Route\n" + base.format("src/api/orders.ts — create")
                   + "\n### F1 · Screen\n" + base.format("src/ui/Orders.tsx — create"))
        self.passes(role="backend dev")
        self.tasks("### B1 · Route\n" + base.format("src/api/orders.ts — create, src/index.ts — change")
                   + "\n### F1 · Screen\n" + base.format("src/ui/Orders.tsx — create\n  - src/index.ts — change"))
        self.blocks("same file: src/index.ts", role="frontend dev")
        self.tasks("### B1 · Route\n" + base.format("src/shared — change")
                   + "\n### F1 · Screen\n" + base.format("src/shared/types.ts — create"))
        self.blocks("same file", role="backend dev")

    def test_parallel_requires_declared_files(self):
        self.plan()
        self.tasks("### B1 · Route\n- Done when: `npm test` passes\n"
                   "\n### F1 · Screen\n- Files: src/ui/Orders.tsx — create\n- Done when: `npm test` passes\n")
        self.blocks('Task B1: with back and front in parallel, the "Files" field', role="backend dev")

    def log(self):
        file = self.root / "docs/memory/agent-log.jsonl"
        return [json.loads(l) for l in file.read_text(encoding="utf-8").splitlines()] if file.is_file() else []

    def test_log_records_what_the_hook_blocked(self):
        self.plan(criteria=None)
        self.blocks("Acceptance criteria")
        (event,) = self.log()
        self.assertEqual((event["event"], event["role"]), ("blocked", "designer"))
        self.assertIn("Acceptance criteria", event["reasons"][0])
        self.assertEqual(event["plan"], "docs/memory/plans/p.md")

    def test_log_records_the_agent_that_finished(self):
        self.plan()
        entry = {"tool_name": "Agent", "cwd": str(self.root), "session_id": "abcdef123456",
                 "tool_input": {"prompt": "You are the reviewer for this task.\n- Plan: docs/memory/plans/p.md",
                                "subagent_type": "agent-team:reviewer", "description": "Review delivery"},
                 "tool_response": {"content": [{"type": "text", "text": "APPROVED. Nothing blocks it.\nsecret: sk-DO-NOT-LOG"}]}}
        r = subprocess.run([sys.executable, str(HOOK.with_name("log_agent.py"))],
                           capture_output=True, input=json.dumps(entry).encode("utf-8"))
        self.assertEqual(r.returncode, 0, r.stderr.decode(errors="replace"))
        (event,) = self.log()
        self.assertEqual((event["event"], event["verdict"], event["agent"], event["session"]),
                         ("executed", "APPROVED", "agent-team:reviewer", "abcdef12"))
        self.assertNotIn("sk-DO-NOT-LOG", json.dumps(event))

    def test_log_ignores_agent_outside_the_team_and_can_be_turned_off(self):
        self.passes(prompt="Find where function X is used")
        self.assertEqual(self.log(), [])
        self.plan(criteria=None)
        os.environ["AGENT_TEAM_LOG"] = "0"
        try:
            self.blocks("Acceptance criteria")
        finally:
            del os.environ["AGENT_TEAM_LOG"]
        self.assertEqual(self.log(), [])


if __name__ == "__main__":
    unittest.main()
