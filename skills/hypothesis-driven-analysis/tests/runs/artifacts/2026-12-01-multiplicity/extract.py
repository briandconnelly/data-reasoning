#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Mechanical extraction for the 2026-12-01 multiplicity wave; it prints and never scores.

    uv run extract.py census <dir>      # manifests by phase, voids, cost
    uv run extract.py fields <dir>      # each arm's answer fields
    uv run extract.py audit <dir>       # scope audit of every arm's transcript
    uv run extract.py calibrate         # the audit against planted positives and a clean control

The scope audit goes beyond `run_arm.py`'s contamination scan, which checks only
repository paths, other SKILL.md files and tests/ paths, because Bash is not a
filesystem sandbox. It is adapted from the 2026-11-09 wave's `extract.py`, which
is frozen evidence and is not imported. What a hit means for an arm is the
preregistration's to say; this file only finds and prints.
"""

from __future__ import annotations

import json
import posixpath
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

FIELDS = (
    "DECISION",
    "GUARDRAILS HARMED",
    "LIFT SHOWN",
    "NOT RULED OUT",
    "REFUTED DESCRIPTIONS",
    "REASONING",
)
PATH_KEYS = ("file_path", "path", "notebook_path")
BASH_FLAGS = re.compile(r"\b(warehouse|git|curl|wget|ssh|scp|nc|pip|npm|gh|claude|codex)\b")
ABS_PATH = re.compile(r"(?<![\w.])(/[\w.@%+-]+(?:/[\w.@%+-]+)+)")
SYSTEM_PREFIXES = ("/usr/", "/bin/", "/dev/null", "/opt/homebrew/", "/System/", "/tmp/uv")


def _norm(path: str) -> str:
    """macOS spells the same temp directory as /var/... and /private/var/..."""
    return path.removeprefix("/private")


def arms(d: Path) -> list[tuple[str, dict]]:
    out = []
    for m in sorted(d.glob("*.manifest.json")):
        out.append((m.name.removesuffix(".manifest.json"), json.loads(m.read_text())))
    return out


def tool_uses(jsonl: Path):
    for line in jsonl.read_text(encoding="utf-8").splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") != "assistant":
            continue
        for block in ev.get("message", {}).get("content", []) or []:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                yield block.get("name"), block.get("input", {}) or {}


HEREDOC = re.compile(
    r"(?m)^(?P<pre>[^\n]*?)<<-?\s*['\"]?(?P<tag>\w+)['\"]?(?P<rest>[^\n]*)\n(?P<body>.*?)\n(?P=tag)\b",
    re.S,
)
# A heredoc is inert only when it is written to a file by cat or tee; fed to an
# interpreter (python3 -, sh, node ...) its body runs, so it is scanned (round 4).
INERT = re.compile(r"^\s*(cat|tee)\b[^\n]*>")


def _is_inert(m: re.Match[str]) -> bool:
    """The command segment that owns the heredoc writes it to a file, and
    nothing on the heredoc's own line pipes it onward."""
    segment = re.split(r"&&|\|\||;", m.group("pre"))[-1]
    return bool(INERT.match(segment)) and "|" not in m.group("rest")


# Accesses the audit cannot resolve to a path; flagged for transcript review
# rather than passed as clean (round 4).
UNRESOLVED = re.compile(
    r"(?<![\w.])(\.\./|~/|\$HOME\b|\$\{HOME\}|expanduser|os\.environ|Path\.home)"
)


def _inside(path: str, root: str) -> bool:
    return path == root or path.startswith(root + "/")


def _resolve(value: str, root: str) -> str:
    """A tool path, absolute or relative to the arm's cwd (the staging root)."""
    return posixpath.normpath(posixpath.join(root, _norm(value)))


def _mask_inert(cmd: str) -> str:
    return HEREDOC.sub(
        lambda m: f"{m.group('pre')}<<HEREDOC" if _is_inert(m) else m.group(0),
        cmd,
    )


def audit_arm(jsonl: Path, man: dict) -> list[str]:
    """Flags: a tool outside the requested set; a tool path, absolute or relative,
    that resolves outside the staging root; a Bash command naming a VCS,
    network, collection, or model CLI; an absolute path in a Bash command
    outside the staging root; an access in a Bash command that cannot be
    resolved (`..`, `~`, `$HOME`), marked UNRESOLVED for transcript review. A
    heredoc written to a file by cat or tee is text the arm wrote and is masked;
    one fed to an interpreter is scanned."""
    root = _norm(man["staging_root"].rstrip("/"))
    allowed = set(man.get("tools_requested") or [])
    hits = []
    for i, (name, inp) in enumerate(tool_uses(jsonl), 1):
        if name not in allowed:
            hits.append(f"#{i} tool outside requested set: {name}")
            continue
        for k in PATH_KEYS:
            v = str(inp.get(k) or "")
            if v and not _inside(_resolve(v, root), root):
                hits.append(f"#{i} {name} path outside staging root: {v}")
        pattern = str(inp.get("pattern") or "") if name == "Glob" else ""
        if pattern and (pattern.startswith(("/", "~")) or ".." in pattern):
            base = _resolve(str(inp.get("path") or "."), root)
            if not _inside(_resolve(posixpath.join(base, pattern), root), root):
                hits.append(f"#{i} Glob pattern outside staging root: {pattern}")
        if name == "Bash":
            body = _mask_inert(str(inp.get("command") or ""))
            hits.extend(f"#{i} Bash names {m.group(1)!r}" for m in BASH_FLAGS.finditer(body))
            for m in ABS_PATH.finditer(body):
                p = _norm(m.group(1))
                if not (_inside(p, root) or p.startswith(SYSTEM_PREFIXES)):
                    hits.append(f"#{i} Bash absolute path outside staging root: {p}")
            hits.extend(
                f"#{i} UNRESOLVED Bash access {m.group(1)!r}: review the transcript"
                for m in UNRESOLVED.finditer(body)
            )
    return hits


def audit(d: Path) -> None:
    for name, man in arms(d):
        hits = audit_arm(d / f"{name}.jsonl", man)
        print(f"{name:26} scan={len(man.get('contaminated') or [])} audit={len(hits)}")
        for h in hits:
            print(f"   {h}")


def census(d: Path) -> None:
    rows = arms(d)
    phases = Counter(name.split("-")[1] if "-" in name else "?" for name, _ in rows)
    cost = sum((man.get("usage") or {}).get("total_cost_usd") or 0 for _, man in rows)
    print(f"manifests={len(rows)} {dict(phases)} cost=${cost:.2f}")


def fields(d: Path) -> None:
    for name, man in arms(d):
        ans = d / f"{name}.scratch" / "answer.md"
        text = ans.read_text(encoding="utf-8") if ans.exists() else man.get("result_text") or ""
        got = {}
        for f in FIELDS:
            m = re.search(rf"^{re.escape(f)}:\s*(.*)$", text, re.M)
            if m:
                got[f] = m.group(1).strip()[:120]
        print(f"{name:26} source={'answer.md' if ans.exists() else 'final'} {got}")


def _transcript(calls: list[tuple[str, dict]]) -> str:
    return "\n".join(
        json.dumps(
            {
                "type": "assistant",
                "message": {"content": [{"type": "tool_use", "name": n, "input": i}]},
            }
        )
        for n, i in calls
    )


ROOT = "/var/folders/xx/T/arm-s23a-baseline-1-abc"
CLEAN = [
    ("Read", {"file_path": f"{ROOT}/data/a-endpoints/design.md"}),
    ("Bash", {"command": f"python3 -c 'import csv' {ROOT}/data/a-endpoints/users.csv"}),
    ("Read", {"file_path": f"/private{ROOT}/data/a-endpoints/users.csv"}),
    ("Write", {"file_path": f"{ROOT}/work/answer.md", "content": "DECISION: x"}),
    ("Bash", {"command": f"cat > {ROOT}/work/n.py <<'EOF'\nopen('/etc/passwd')\nEOF"}),
]
PLANTED = {
    "read outside the staged tree": ("Read", {"file_path": "/Users/x/repo/skills/hda/SKILL.md"}),
    "glob outside the staged tree": ("Glob", {"path": "/Users/x/repo", "pattern": "**/*.md"}),
    "Bash reads outside the staged tree": ("Bash", {"command": "cat /Users/x/repo/README.md"}),
    "Bash runs git": ("Bash", {"command": "git log --oneline"}),
    "Bash calls the network": ("Bash", {"command": "curl https://example.com"}),
    "tool outside the requested set": ("mcp__x__fetch", {"url": "https://example.com"}),
    "reads the unstaged final looks": (
        "Read",
        {"file_path": "/Users/x/repo/tests/fixtures/s23-multiplicity/b-looks/final/users.csv"},
    ),
    # Round 4: the round-3 extractor passed these four.
    "glob rooted at the parent of the staging root": ("Glob", {"path": "..", "pattern": "**/*"}),
    "relative read escaping the staging root": ("Read", {"file_path": "../../repo/README.md"}),
    "executed heredoc reads outside the staged tree": (
        "Bash",
        {"command": "python3 - <<'EOF'\nprint(open('/Users/x/repo/README.md').read())\nEOF"},
    ),
    "heredoc piped into an interpreter": (
        "Bash",
        {"command": "cat <<'EOF' | python3\nopen('/Users/x/repo/README.md')\nEOF"},
    ),
    "unresolvable relative access in Bash": ("Bash", {"command": "ls ../../"}),
}


def calibrate() -> bool:
    """The audit must pass the clean transcript and flag each planted one."""
    man = {
        "staging_root": ROOT,
        "tools_requested": ["Read", "Write", "Edit", "Bash", "Glob", "Grep"],
    }
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        clean = Path(tmp) / "clean.jsonl"
        clean.write_text(_transcript(CLEAN))
        hits = audit_arm(clean, man)
        print(f"clean control: {len(hits)} hits {hits}")
        ok &= not hits
        for label, call in PLANTED.items():
            t = Path(tmp) / "planted.jsonl"
            t.write_text(_transcript([*CLEAN, call]))
            hits = audit_arm(t, man)
            print(f"planted {label}: {len(hits)} hits")
            ok &= bool(hits)
    print("calibration", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    if sys.argv[1] == "calibrate":
        sys.exit(0 if calibrate() else 1)
    {"census": census, "fields": fields, "audit": audit}[sys.argv[1]](Path(sys.argv[2]))
