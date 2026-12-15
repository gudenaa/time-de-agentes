#!/usr/bin/env python3
"""Validates a bundle of previews before uploading to Claude Design.

Checks what breaks silently after uploading: a card without the `@dsCard`
marker, an external request the preview will not be able to load, a file too
thin to be a useful card, variants that render identically (the most common
defect of an automatically generated kit) and a tokens block diverging
between files.

Usage:
    python validate_bundle.py <bundle-dir> [--json <path>]

Writes `.render-check.json` in the bundle directory and returns the counters in
the format that `DesignSync method=report_validate` expects. Exits with code 1 if
there is any `bad` -- fix it and run again.

Conventions the validator assumes (documented in references/claude-design.md):
  - first line of each preview:  <!-- @dsCard group="..." -->
  - variants marked with:        data-variant="primary"
  - states marked with:          data-state="focus"
They exist so that the check is possible without rendering anything.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

# ---------------------------------------------------------------- thresholds

# A file below this is almost never a useful card -- it is a placeholder.
MIN_BYTES = 1200
MIN_ELEMENTS = 12
# A component without at least this is not showing the system, only an example.
MIN_VARIANTS = 3
MIN_STATES = 3
# A screen is the whole page, from header to footer, at a real viewport width.
# Counting elements does not distinguish a screen from a crop: an empty state
# is legitimately sparse and a crop of the top can be dense. The direct signal
# is the declared width -- a screen fixes the viewport (390, 1280, 1440),
# a specimen sheet flows with the window.
MIN_BYTES_SCREEN = 4500
MIN_VIEWPORT_WIDTH = 360
RE_WIDTH = re.compile(r"width\s*:\s*(\d{3,4})px")

RE_DSCARD = re.compile(r"<!--\s*@dsCard\b[^>]*-->")
RE_GROUP = re.compile(r'group\s*=\s*"([^"]*)"')
RE_EXTERNAL = re.compile(
    r"""(?:src|href)\s*=\s*["'](?:https?:)?//|url\(\s*["']?(?:https?:)?//""",
    re.IGNORECASE,
)
RE_ROOT = re.compile(r":root\s*\{(.*?)\}", re.DOTALL)
RE_SPACE = re.compile(r"\s+")


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr"}


class Collector(HTMLParser):
    """Counts elements and gathers the static visual signature of each variant.

    The signature must cover everything that changes the appearance: the classes
    and style of the element itself, the `data-state` (because `[data-state=...]`
    is a selector that styles), and the same triple of each descendant -- the
    color of a variant is usually on a child, not on the root. Without the
    subtree, the validator flags legitimate variants and becomes noise, which
    is worse than not checking.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.elements = 0
        self.variants: list[tuple[str, str]] = []  # (label, signature)
        self.states: set[str] = set()
        self.has_style = False
        self.visible_text: list[str] = []
        self._ignoring = 0
        self._stack: list[dict] = []   # open elements
        self._open: list[dict] = []    # variant frames being captured

    @staticmethod
    def _descriptor(tag: str, d: dict[str, str]) -> str:
        classes = " ".join(sorted(d.get("class", "").split()))
        style = RE_SPACE.sub(" ", d.get("style", "")).strip().rstrip(";")
        state = d.get("data-state") or d.get("data-estado") or ""
        return f"{tag}|{classes}|{style}|{state}"

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.elements += 1
        d = {k.lower(): (v or "") for k, v in attrs}

        if tag == "style":
            self.has_style = True
        if tag in ("style", "script"):
            self._ignoring += 1

        descriptor = self._descriptor(tag, d)
        for frame in self._open:
            frame["parts"].append(descriptor)

        state = d.get("data-state") or d.get("data-estado")
        if state:
            self.states.add(state)

        label = d.get("data-variant") or d.get("data-variante")
        frame = None
        if label is not None:
            frame = {"label": label, "parts": [descriptor]}
            self._open.append(frame)

        if tag not in VOID:
            self._stack.append({"tag": tag, "frame": frame})
        elif frame is not None:
            self._close(frame)

    def handle_startendtag(self, tag, attrs) -> None:
        d = {k.lower(): (v or "") for k, v in attrs}
        self.elements += 1
        descriptor = self._descriptor(tag, d)
        for f in self._open:
            f["parts"].append(descriptor)
        state = d.get("data-state") or d.get("data-estado")
        if state:
            self.states.add(state)
        label = d.get("data-variant") or d.get("data-variante")
        if label is not None:
            self._close({"label": label, "parts": [descriptor]})

    def _close(self, frame: dict) -> None:
        if frame in self._open:
            self._open.remove(frame)
        self.variants.append((frame["label"], " >> ".join(frame["parts"])))

    def handle_endtag(self, tag: str) -> None:
        if tag in ("style", "script") and self._ignoring:
            self._ignoring -= 1
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i]["tag"] == tag:
                for opened in self._stack[i:]:
                    if opened["frame"] is not None:
                        self._close(opened["frame"])
                del self._stack[i:]
                return

    def close(self) -> None:  # type: ignore[override]
        super().close()
        for opened in self._stack:
            if opened["frame"] is not None:
                self._close(opened["frame"])
        self._stack.clear()

    def handle_data(self, data: str) -> None:
        if not self._ignoring and data.strip():
            self.visible_text.append(data.strip())


def hash_tokens(source: str) -> str | None:
    """Hash of the first :root block, normalized, to compare across files."""
    m = RE_ROOT.search(source)
    if not m:
        return None
    body = RE_SPACE.sub(" ", m.group(1)).strip()
    return hashlib.sha256(body.encode("utf-8")).hexdigest()[:12]


def analyze(path: Path, root: Path) -> dict:
    rel = path.relative_to(root).as_posix()
    source = path.read_text(encoding="utf-8", errors="replace")
    first = source.lstrip().splitlines()[0] if source.strip() else ""

    errors: list[str] = []
    warnings: list[str] = []

    if not RE_DSCARD.match(first.strip()):
        errors.append("first line is not the marker <!-- @dsCard group=\"...\" -->")
        group = None
    else:
        g = RE_GROUP.search(first)
        group = g.group(1) if g else None
        if not group:
            errors.append("@dsCard marker without a group attribute")

    if "<html" not in source.lower() and "<!doctype" not in source.lower():
        errors.append("not a complete HTML document (missing <!doctype>/<html>)")

    for _ in RE_EXTERNAL.findall(source):
        errors.append("external reference: the preview is self-contained, no CDN/remote host")
        break

    c = Collector()
    c.feed(source)
    c.close()

    if not c.has_style:
        warnings.append("no inline <style> -- does the preview have no style of its own?")

    thin = False
    size = len(source.encode("utf-8"))
    if size < MIN_BYTES or c.elements < MIN_ELEMENTS:
        thin = True
        warnings.append(f"thin: {size}B / {c.elements} elements")

    if rel.startswith("screens/"):
        widths = [int(n) for n in RE_WIDTH.findall(source)]
        if not any(w >= MIN_VIEWPORT_WIDTH for w in widths):
            thin = True
            warnings.append(
                "screen without a declared viewport width (>=360px): this is a specimen "
                "sheet, not a screen. Fix 390 / 1280 / 1440 and assemble the whole route"
            )
        if size < MIN_BYTES_SCREEN:
            thin = True
            warnings.append(
                f"incomplete screen: {size}B. A screen goes from the header to the footer, with "
                "the content the real route renders"
            )

    is_component = rel.startswith("components/")
    if is_component:
        if len(c.variants) < MIN_VARIANTS:
            thin = True
            warnings.append(
                f"only {len(c.variants)} variants marked (minimum {MIN_VARIANTS}); "
                "mark with data-variant=\"...\""
            )
        if len(c.states) < MIN_STATES:
            thin = True
            warnings.append(
                f"only {len(c.states)} states marked (minimum {MIN_STATES}: "
                "rest, focus, loading, error, disabled...)"
            )

    # Variants that render identically: same static signature, different
    # label. It almost always means the variant was labeled and not designed.
    seen: dict[str, str] = {}
    identical: list[str] = []
    for label, signature in c.variants:
        previous = seen.get(signature)
        if previous is not None and previous != label:
            identical.append(f"{previous} == {label}")
        else:
            seen.setdefault(signature, label)
    if identical:
        warnings.append("visually identical variants: " + "; ".join(identical))

    return {
        "path": rel,
        "group": group,
        "bytes": size,
        "elements": c.elements,
        "variants": len(c.variants),
        "states": sorted(c.states),
        "identicalVariants": identical,
        "tokensHash": hash_tokens(source),
        "errors": errors,
        "warnings": warnings,
        "bad": bool(errors),
        "thin": thin,
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    p.add_argument("--json", type=Path, default=None)
    args = p.parse_args()

    root: Path = args.bundle.resolve()
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2

    files = sorted(f for f in root.rglob("*.html") if not f.name.startswith("_"))
    if not files:
        print(f"no .html in {root}", file=sys.stderr)
        return 2

    reports = [analyze(f, root) for f in files]

    # Tokens block diverging between files: a symptom of a hand-assembled
    # bundle, and the origin of "in the button preview the color is different".
    hashes: dict[str, list[str]] = {}
    for r in reports:
        if r["tokensHash"]:
            hashes.setdefault(r["tokensHash"], []).append(r["path"])
    tokens_diverge = len(hashes) > 1

    output = args.json or (root / ".render-check.json")
    previous = {}
    if output.exists():
        try:
            previous = json.loads(output.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            previous = {}

    counts = {
        "total": len(reports),
        "bad": sum(1 for r in reports if r["bad"]),
        "thin": sum(1 for r in reports if r["thin"]),
        "variantsIdentical": sum(len(r["identicalVariants"]) for r in reports),
        "iterations": int(previous.get("counts", {}).get("iterations", 0)) + 1,
    }

    result = {
        "counts": counts,
        "tokensDiverge": tokens_diverge,
        "tokenGroups": hashes if tokens_diverge else {},
        "files": reports,
    }
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    for r in reports:
        if not r["errors"] and not r["warnings"]:
            continue
        print(f"\n{r['path']}")
        for e in r["errors"]:
            print(f"  ERROR   {e}")
        for a in r["warnings"]:
            print(f"  warning {a}")

    if tokens_diverge:
        print("\nERROR   :root block diverges between files:")
        for h, paths in hashes.items():
            print(f"  {h}: {', '.join(paths)}")

    print(
        f"\ntotal={counts['total']}  bad={counts['bad']}  thin={counts['thin']}  "
        f"variantsIdentical={counts['variantsIdentical']}  iterations={counts['iterations']}"
    )
    print(f"-> {output}")

    return 1 if (counts["bad"] or tokens_diverge) else 0


if __name__ == "__main__":
    raise SystemExit(main())
