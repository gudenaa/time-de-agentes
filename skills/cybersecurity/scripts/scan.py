#!/usr/bin/env python3
"""Local scan for secrets and dangerous files. Read-only on the project.

Usage: python scan.py <project> [--history] [--internet] [--output <folder>]

- Works with Python alone. Uses gitleaks, trufflehog, npm, pnpm, pip-audit, dotnet, osv-scanner and trivy
  only if they are already installed; it never installs anything.
- Masks every secret and writes the result outside the project.
- Never tests whether a key it found works.
- --internet allows the tools that send package names and versions out.
- --history also searches old commits (may take a while).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKIP = {".git", "node_modules", "vendor", ".venv", "venv", "dist", "build", "target", ".next",
        "__pycache__", ".gradle", ".idea", "coverage", "graphify-out"}
MAX_SIZE = 1_000_000
LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "cargo.lock", "go.sum", "composer.lock"}

CONFIG_ONLY = "secret in configuration"
# (type, regex; group 1 is the secret)
PATTERNS = [(n, re.compile(p)) for n, p in [
    ("private key", r"(-----BEGIN (?:[A-Z]+ )*PRIVATE KEY(?: BLOCK)?-----)"),
    ("AWS key", r"\b((?:AKIA|ASIA)[0-9A-Z]{16})\b"),
    ("GitHub token", r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b"),
    ("GitLab token", r"\b(glpat-[A-Za-z0-9_-]{20,})"),
    ("Google key", r"\b(AIza[0-9A-Za-z_-]{35})"),
    ("Slack token", r"\b(xox[abprs]-[0-9A-Za-z-]{10,})"),
    ("Stripe key", r"\b((?:sk|rk)_(?:live|test)_[0-9A-Za-z]{16,})"),
    ("AI key", r"\b(sk-(?:ant-|proj-)?[A-Za-z0-9_-]{24,})"),
    ("JWT token", r"\b(eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,})"),
    ("password in URL", r"\b[a-z][a-z0-9+.-]{2,20}://[^\s:/@\"'`]{1,80}:([^\s@/\"'`]{3,200})@"),
    ("secret in code", r"(?i)(?:senha|password|passwd|pwd|secret|segredo|token|api[_-]?key|access[_-]?key|private[_-]?key)"
                       r"[\"']?\s*(?::|=>|=)\s*[\"'`]([^\"'`\s]{8,})[\"'`]"),
    (CONFIG_ONLY, r"(?i)^\s*(?:export\s+)?[A-Z0-9_.-]*(?:SENHA|PASSWORD|PASSWD|SECRET|TOKEN|API_?KEY|ACCESS_?KEY|PRIVATE_?KEY)"
                  r"[A-Z0-9_.-]*\s*[=:]\s*([^\s\"'#$<{][^\s\"'#]{7,})\s*$"),
]]
EXAMPLE = re.compile(r"(?i)exempl|example|changeme|change_me|your[_-]|seu[_-]|sua[_-]|placeholder|xxxx|\*\*\*|^<.*>$|^\$|\$\{|\{\{"
                     r"|process\.env|os\.environ|getenv|^(?:string|undefined|null|true|false|password|senha)$")
DANGEROUS = re.compile(r"(?i)^(?:\.env(?:\..+)?|.*\.(?:pem|key|p12|pfx|jks|keystore|kdbx|ppk|dump|bak)|id_(?:rsa|dsa|ecdsa|ed25519)"
                       r"|credentials(?:\.json)?|service[-_]?account.*\.json|.*(?:dump|backup).*\.sql|\.npmrc|\.pypirc|\.netrc)$")
ENV_TEMPLATE = re.compile(r"(?i)^\.env\.(?:example|exemplo|sample|template|dist)$")


def mask(value):
    if value.startswith("-----BEGIN"):
        return value
    return f"{value[:4]}**** ({len(value)} characters)" if len(value) >= 12 else f"**** ({len(value)} characters)"


def mask_text(text):
    for _, pattern in PATTERNS:
        text = pattern.sub(lambda m: m.group(0).replace(m.group(1), mask(m.group(1))), text)
    return text


def execute(cmd, cwd, limit=300):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=limit)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return None, "", f"exceeded {limit}s"
    except OSError as e:
        return None, "", str(e)


def findings_in_line(line, configuration):
    seen = set()
    for kind, pattern in PATTERNS:
        if kind == CONFIG_ONLY and not configuration:
            continue
        for m in pattern.finditer(line):
            value = m.group(1)
            if EXAMPLE.search(value) or any(value in v or v in value for v in seen):
                continue
            seen.add(value)
            yield kind, value


def is_config(name):
    n = name.lower()
    return n.startswith(".env") or n.endswith((".env", ".ini", ".cfg", ".conf", ".properties", ".yml", ".yaml", ".toml", ".tfvars"))


def files(root):
    for folder, subfolders, names in os.walk(root):
        subfolders[:] = [s for s in subfolders if s not in SKIP]
        for name in names:
            yield Path(folder) / name


def scan_files(root):
    secrets, dangerous, skipped = [], [], 0
    for file in files(root):
        rel = file.relative_to(root).as_posix()
        if DANGEROUS.match(file.name) and not ENV_TEMPLATE.match(file.name):
            dangerous.append(rel)
        if file.name.lower() in LOCKFILES or file.is_symlink():
            continue
        try:
            if file.stat().st_size > MAX_SIZE:
                skipped += 1
                continue
            data = file.read_bytes()
        except OSError:
            skipped += 1
            continue
        if b"\0" in data[:4096]:
            continue
        config = is_config(file.name)
        for n, line in enumerate(data.decode("utf-8", "replace").splitlines(), 1):
            for kind, value in findings_in_line(line[:5000], config):
                secrets.append({"type": kind, "file": rel, "line": n, "value": mask(value)})
    return secrets, dangerous, skipped


def scan_history(root):
    found, commit, file, seen = [], "", "", set()
    code, out, err = execute(["git", "log", "--all", "-p", "--unified=0", "--no-color", "--no-ext-diff",
                              "--no-textconv", "--format=commit %h %as"], root, 600)
    if code != 0:
        return None, mask_text(err.strip())[:200]
    for line in out.splitlines():
        if line.startswith("commit "):
            commit = line[7:]
        elif line.startswith("+++ "):
            file = line[6:] if line.startswith("+++ b/") else ""
        elif line.startswith("+") and file and Path(file).name.lower() not in LOCKFILES \
                and not SKIP.intersection(Path(file).parts):
            for kind, value in findings_in_line(line[1:5000], is_config(Path(file).name)):
                if (file, value) not in seen:
                    seen.add((file, value))
                    found.append({"type": kind, "file": file, "commit": commit, "value": mask(value)})
    return found, ""


def tools(root, git, internet, output):
    names = {a.name.lower() for a in files(root)}
    everything = list(files(root))
    dotnet = next((a for a in everything if a.suffix == ".sln"), None) or next((a for a in everything if a.suffix == ".csproj"), None)
    # (name, program, arguments, applies, uses internet)
    listing = [
        ("gitleaks", "gitleaks", ["detect", "--source", str(root), "--no-banner", "--redact", "-v"] + ([] if git else ["--no-git"]), True, False),
        ("trufflehog", "trufflehog", ["filesystem", str(root), "--json", "--no-verification", "--no-update"], True, False),
        ("npm audit", "npm", ["audit", "--json"], (root / "package-lock.json").is_file(), True),
        ("pnpm audit", "pnpm", ["audit", "--json"], (root / "pnpm-lock.yaml").is_file(), True),
        ("dotnet vulnerable", "dotnet", ["list", str(dotnet), "package", "--vulnerable", "--include-transitive"], dotnet is not None, True),
        ("pip-audit", "pip-audit", ["-r", "requirements.txt", "--disable-pip", "--no-deps", "-f", "json"], (root / "requirements.txt").is_file(), True),
        ("osv-scanner", "osv-scanner", ["-r", str(root)], bool(names & LOCKFILES), True),
        ("trivy", "trivy", ["fs", "--scanners", "vuln,misconfig", str(root)], True, True),
    ]
    summary = []
    for name, program, args, applies, network in listing:
        path = shutil.which(program)
        if not applies:
            summary.append((name, "does not apply to this project"))
        elif not path:
            summary.append((name, "not installed: check by hand"))
        elif network and not internet:
            summary.append((name, "did not run: needs --internet (sends package names and versions)"))
        else:
            code, out, err = execute([path, *args], root)
            if name == "trufflehog":  # the original output carries the whole secret
                lines = []
                for text in out.splitlines():
                    try:
                        d = json.loads(text)
                    except ValueError:
                        continue
                    if "DetectorName" in d:
                        lines.append(json.dumps({"type": d["DetectorName"], "where": d.get("SourceMetadata", {}).get("Data", {})}))
                out = "\n".join(lines)
            target = output / (name.replace(" ", "-") + ".txt")
            target.write_text(mask_text(out + ("\n--- messages ---\n" + err if err else "")), encoding="utf-8")
            summary.append((name, f"failed: {mask_text(err.strip())[:150]}" if code is None
                            else f"ran (code {code}): {target}"))
    return summary


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Local scan for secrets and dangerous files.")
    ap.add_argument("project")
    ap.add_argument("--history", action="store_true")
    ap.add_argument("--internet", action="store_true")
    ap.add_argument("--output")
    a = ap.parse_args()
    root = Path(a.project).resolve()
    if not root.is_dir():
        sys.exit(f"Folder not found: {root}")
    if a.output:
        output = Path(a.output).resolve()
        if output == root or root in output.parents:
            sys.exit("The output must be outside the project, so it does not end up in git.")
        output.mkdir(parents=True, exist_ok=True)
    else:
        output = Path(tempfile.mkdtemp(prefix="scan-"))

    code, _, _ = execute(["git", "rev-parse", "--is-inside-work-tree"], root)
    git = code == 0
    secrets, dangerous, skipped = scan_files(root)
    tracked = set()
    if git:
        _, out, _ = execute(["git", "ls-files", "-z"], root)
        tracked = set(out.split("\0"))

    def status(file):
        if not git:
            return "project without git"
        if file in tracked:
            return "IS IN GIT"
        c, _, _ = execute(["git", "check-ignore", "-q", file], root)
        return "ignored by git" if c == 0 else "outside git, but NOT in .gitignore"

    print(f"Project: {root}\n\n## Secrets in files: {len(secrets)}")
    for s in secrets:
        s["status"] = status(s["file"])
        print(f"- {s['type']}: {s['file']}:{s['line']} [{s['status']}] {s['value']}")
    print(f"\n## Files that should not go into git: {len(dangerous)}")
    for p in dangerous:
        print(f"- {p}: {status(p)}")

    history = None
    if git and a.history:
        history, error = scan_history(root)
        print(f"\n## Secrets in git history: {len(history) if history is not None else 'failed: ' + error}")
        for s in history or []:
            print(f"- {s['type']}: {s['file']} (commit {s['commit']}) {s['value']}")
    elif git:
        print("\n## Git history: not checked (use --history)")

    summary = tools(root, git, a.internet, output)
    print("\n## Other tools")
    for name, state in summary:
        print(f"- {name}: {state}")
    if skipped:
        print(f"\n{skipped} file(s) above 1 MB or unreadable were not checked.")
    (output / "scan.json").write_text(json.dumps(
        {"secrets": secrets, "dangerous": dangerous, "history": history, "tools": summary},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nResult (masked): {output}\nFinding nothing does not mean safe: this does not see permissions or business rules.")


if __name__ == "__main__":
    main()
