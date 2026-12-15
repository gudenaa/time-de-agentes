"""Agent audit log: one JSON line per event, in docs/memory/agent-log.jsonl.

It records who was called, on which plan, the verdict, and when the hook blocked (and why).
It does not store the briefing or the response: they may contain secrets or personal data.
Turn it off with the environment variable AGENT_TEAM_LOG=0. It never breaks the hook: write errors are ignored.
"""
import json
import os
import time
from pathlib import Path

FILE = Path("docs") / "memory" / "agent-log.jsonl"


def project_root(cwd, plan=None):
    """Folder that contains docs/memory/, or None if the project does not use the team's structure."""
    if plan is not None:
        return plan.parents[3]
    for base in [Path(cwd), *Path(cwd).parents]:
        if (base / "docs" / "memory").is_dir():
            return base
    return None


def record(root, **event):
    if os.environ.get("AGENT_TEAM_LOG") == "0" or root is None:
        return
    try:
        if not (root / "docs" / "memory").is_dir():
            return
        line = {"when": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **{k: v for k, v in event.items() if v}}
        with open(root / FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
    except OSError:
        pass
