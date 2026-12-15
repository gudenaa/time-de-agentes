#!/usr/bin/env python3
"""Splits a large document into several, losing nothing.

Usage: python split_document.py <document> <split.json>

split.json: list of new files, with the lines of the original (starting at 1, end included):
[
  {"file": "docs/memory/history/august.md", "note": "# August\\n\\n> History.", "lines": [[1, 120]]},
  {"file": "docs/project/roadmap.md", "note": "# Roadmap", "lines": [[121, 160], [300, 340]]}
]

Paths start from the current folder. The original is not changed. Nothing is written if any line
is left out, appears twice, or if a target file already exists. At the end, it rebuilds the
original from the written files and compares.
"""
import json
import sys
from pathlib import Path

END = "<!-- end of note; below this, original text -->\n\n"


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    source = Path(sys.argv[1])
    text = source.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")
    lines = text.split("\n")
    lines = [l + "\n" for l in lines[:-1]] + ([lines[-1]] if lines[-1] else [])
    split = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig"))

    seen = [0] * len(lines)
    for part in split:
        for a, b in part["lines"]:
            if not 1 <= a <= b <= len(lines):
                sys.exit(f"{part['file']}: range {a}-{b} outside the document (1-{len(lines)})")
            for i in range(a - 1, b):
                seen[i] += 1
    for problem, name in ((0, "left out of the split"), (2, "repeated")):
        bad = [i + 1 for i, v in enumerate(seen) if (v == 0 if problem == 0 else v > 1)]
        if bad:
            sys.exit(f"Nothing written. {len(bad)} lines {name}, the first is line {bad[0]}: {lines[bad[0] - 1].strip()[:80]!r}")
    targets = [Path(p["file"]) for p in split]
    if len({t.resolve() for t in targets}) != len(targets):
        sys.exit("Nothing written. The same file appears twice in the split; merge its ranges.")
    existing = [str(t) for t in targets if t.exists()]
    if existing:
        sys.exit("Nothing written. Already exists: " + ", ".join(existing))

    for part, target in zip(split, targets):
        target.parent.mkdir(parents=True, exist_ok=True)
        body = "".join("".join(lines[a - 1:b]) for a, b in part["lines"])
        target.write_bytes((part.get("note", "").rstrip("\n") + "\n\n" + END + body).encode("utf-8"))

    pieces = {}
    for part, target in zip(split, targets):
        body = target.read_bytes().decode("utf-8").split(END, 1)[1]
        pos = 0
        for a, b in part["lines"]:
            size = sum(len(l) for l in lines[a - 1:b])
            pieces[a] = body[pos:pos + size]
            pos += size
        if pos != len(body):
            sys.exit(f"FAILED: leftover text in {target}")
    if "".join(pieces[k] for k in sorted(pieces)) != text:
        sys.exit("FAILED: the rebuilt text differs from the original. Do not replace the original.")
    print(f"Identical to the original: {len(text)} characters in {len(split)} files.")


if __name__ == "__main__":
    main()
