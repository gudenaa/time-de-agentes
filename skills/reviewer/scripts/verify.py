#!/usr/bin/env python3
"""Runs the commands of the project's definition of done and returns the evidence ready for the handoff.

Usage: python verify.py <project> [--ui] [--api] [--limit 600] [--output file.md]

- Reads docs/project/definition-of-done.md and executes each command in backticks from the lines of the
  sections "Always" (always), "When there is a screen" (--ui) and "When there is an API or database" (--api).
- It only runs what the project itself declared there. It does not make up commands and does not install anything.
- Prints the "Checks run" table that the reviewer and QA paste into the handoff.
- Exit code: 0 everything passed · 1 some command failed or timed out · 2 there is no command to run.
  The same script works as a gatekeeper in CI (see templates/verify-ci.yml).
"""
import argparse
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

KNOWN = {
    "npm", "npx", "pnpm", "yarn", "node", "bun", "deno", "dotnet", "python", "python3", "py", "pytest",
    "tox", "ruff", "mypy", "flake8", "make", "mvn", "mvnw", "./mvnw", "gradle", "gradlew", "./gradlew",
    "go", "cargo", "composer", "phpunit", "bundle", "rake", "rspec", "mix", "sbt", "eslint", "tsc",
}


def plain(text):
    no_accent = unicodedata.normalize("NFKD", text)
    return "".join(c for c in no_accent if not unicodedata.combining(c)).lower().strip()


def list_commands(file, ui, api):
    """[(section, command, line)] and [lines with a template field left to fill in]."""
    commands, to_fill, section = [], [], None
    for line in file.read_text(encoding="utf-8-sig").splitlines():
        heading = re.match(r"^#{2}\s+(.*)$", line)
        if heading:
            name = plain(heading.group(1))
            if name.startswith("always"):
                section = "always"
            elif name.startswith("when there is a screen"):
                section = "ui" if ui else None
            elif name.startswith("when there is an api"):
                section = "api" if api else None
            else:
                section = None
            continue
        if section is None or not re.match(r"^\s*[-*+]\s", line):
            continue
        for span in re.findall(r"`([^`]+)`", line):
            span = span.strip()
            if re.search(r"<[^>]*>", span):
                to_fill.append(line.strip())
                continue
            first = span.split()[0] if span.split() else ""
            if first in KNOWN or (" " in span and "/" not in first):
                commands.append((section, span, line.strip()))
    return commands, to_fill


def run(command, root, limit):
    start = time.monotonic()
    try:
        p = subprocess.run(command, cwd=root, shell=True, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=limit)
        return p.returncode, (p.stdout or "") + (p.stderr or ""), time.monotonic() - start
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"")
        out = out.decode("utf-8", "replace") if isinstance(out, bytes) else out
        return None, out, time.monotonic() - start


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Runs the commands of the project's definition of done.")
    ap.add_argument("project")
    ap.add_argument("--ui", action="store_true", help='includes "When there is a screen"')
    ap.add_argument("--api", action="store_true", help='includes "When there is an API or database"')
    ap.add_argument("--limit", type=int, default=600, help="seconds per command (default 600)")
    ap.add_argument("--output", help="writes the table to this file, besides printing it")
    a = ap.parse_args()

    root = Path(a.project).resolve()
    file = root / "docs" / "project" / "definition-of-done.md"
    if not file.is_file():
        print(f"## Checks run\n\nNo automated checks: {file} does not exist.")
        sys.exit(2)

    commands, to_fill = list_commands(file, a.ui, a.api)
    if not commands:
        reason = "the file has a template field left to fill in" if to_fill else \
            "the definition of done declares no command"
        print(f"## Checks run\n\nNo automated checks: {reason}.")
        for l in to_fill:
            print(f"- to fill in: {l}")
        sys.exit(2)

    lines = ["## Checks run", "", "| Command | Exit code | Result |", "|---|---|---|"]
    failures = []
    for section, cmd, _ in commands:
        code, out, secs = run(cmd, root, a.limit)
        if code is None:
            lines.append(f"| `{cmd}` | timeout | exceeded {a.limit}s |")
            failures.append((cmd, out))
        elif code == 0:
            lines.append(f"| `{cmd}` | 0 | passed ({secs:.1f} s) |")
        else:
            lines.append(f"| `{cmd}` | {code} | FAILED ({secs:.1f} s) |")
            failures.append((cmd, out))
    for cmd, out in failures:
        tail = "\n".join(out.strip().splitlines()[-15:]) or "(no output)"
        lines += ["", f"End of the output of `{cmd}`:", "", "```", tail, "```"]
    for l in to_fill:
        lines.append(f"\nTo fill in in the definition of done, did not run: {l}")

    text = "\n".join(lines) + "\n"
    print(text)
    if a.output:
        Path(a.output).write_text(text, encoding="utf-8")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
