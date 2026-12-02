#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Mechanical extraction for the 2026-12-01 multiplicity wave; it prints and never scores.

    uv run extract.py census <dir>      # manifests by phase, voids, cost
    uv run extract.py fields <dir>      # each arm's answer fields
    uv run extract.py audit <dir>       # heuristic flags only, per arm
    uv run extract.py listing <dir> [arm ...]  # every tool call in full, flags beside it
    uv run extract.py calibrate         # the audit against planted positives and a clean control

The scope audit goes beyond `run_arm.py`'s contamination scan, which checks only
repository paths, other SKILL.md files and tests/ paths, because Bash is not a
filesystem sandbox. It is adapted from the 2026-11-09 wave's `extract.py`, which
is frozen evidence and is not imported. What a hit means for an arm is the
preregistration's to say; this file only finds and prints.

The flags are an incomplete heuristic, not a containment check: rounds 4 and 5
of the design review each found accesses an earlier version passed. `listing`
is what the scorer reads; `audit` and `calibrate` only exercise the flags.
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
# One component is enough (round 5: `ls /outside` was missed).
ABS_PATH = re.compile(r"(?<![\w.:/])(/[\w.@%+-]+(?:/[\w.@%+-]+)*)")
# Exempt only executables and the null device, not data under /usr (round 5:
# `ls /usr/share/fixture_data` was missed under a blanket /usr/ exemption).
EXEMPT_PREFIXES = (
    "/usr/bin/",
    "/bin/",
    "/usr/local/bin/",
    "/opt/homebrew/bin/",
    "/usr/sbin/",
)
EXEMPT_EXACT = ("/dev/null", "/dev/stdin", "/dev/stdout", "/dev/stderr")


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
    r"(?m)^(?P<pre>[^\n]*?)<<-?\s*(?P<q>['\"]?)(?P<tag>\w+)(?P=q)(?P<rest>[^\n]*)\n(?P<body>.*?)\n(?P=tag)\b",
    re.S,
)
# A heredoc is inert only when it is written to a file by cat or tee; fed to an
# interpreter (python3 -, sh, node ...) its body runs, so it is scanned (round 4).
INERT = re.compile(r"^\s*(cat|tee)\b[^\n]*>")


def _is_inert(m: re.Match[str]) -> bool:
    """The command segment that owns the heredoc writes it to a file, nothing
    on the heredoc's own line pipes it onward, and its delimiter is quoted, so
    the shell does not expand the body (round 5: an unquoted body ran a
    command substitution)."""
    segment = re.split(r"&&|\|\||;", m.group("pre"))[-1]
    return bool(INERT.match(segment)) and "|" not in m.group("rest") and bool(m.group("q"))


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
        # Only the body is masked; the rest of the opening line is shell and is
        # kept (round 5: `<<'EOF' && cat /outside` lost its outside read).
        lambda m: f"{m.group('pre')}<<HEREDOC{m.group('rest')}" if _is_inert(m) else m.group(0),
        cmd,
    )


def call_flags(name: str, inp: dict, root: str, allowed: set[str]) -> list[str]:
    """Heuristic flags for one tool call. They are an aid to the reader, not a
    containment check: a regex cannot establish what arbitrary Bash touches,
    and rounds 4 and 5 each found accesses an earlier version passed (an
    executed heredoc, a Glob rooted at `..`, an outside read after a heredoc
    opener, a command substitution in an unquoted heredoc, a one-component
    path, data under /usr). Zero flags is not evidence of a clean call.

    Flags: a tool outside the requested set; a tool path, absolute or relative,
    that resolves outside the staging root; a Bash command naming a VCS,
    network, collection, or model CLI; an absolute path in a Bash command
    outside the staging root; an access in a Bash command that cannot be
    resolved (`..`, `~`, `$HOME`), marked UNRESOLVED. The body of a quoted
    heredoc written to a file by cat or tee is masked; everything else is
    scanned."""
    if name not in allowed:
        return [f"tool outside requested set: {name}"]
    hits = []
    for k in PATH_KEYS:
        v = str(inp.get(k) or "")
        if v and not _inside(_resolve(v, root), root):
            hits.append(f"{name} path outside staging root: {v}")
    pattern = str(inp.get("pattern") or "") if name == "Glob" else ""
    if pattern and (pattern.startswith(("/", "~")) or ".." in pattern):
        base = _resolve(str(inp.get("path") or "."), root)
        if not _inside(_resolve(posixpath.join(base, pattern), root), root):
            hits.append(f"Glob pattern outside staging root: {pattern}")
    if name == "Bash":
        body = _mask_inert(str(inp.get("command") or ""))
        hits.extend(f"Bash names {m.group(1)!r}" for m in BASH_FLAGS.finditer(body))
        for m in ABS_PATH.finditer(body):
            p = _norm(m.group(1))
            if not (_inside(p, root) or p.startswith(EXEMPT_PREFIXES) or p in EXEMPT_EXACT):
                hits.append(f"Bash absolute path outside staging root: {p}")
        hits.extend(
            f"UNRESOLVED Bash access {m.group(1)!r}: review the transcript"
            for m in UNRESOLVED.finditer(body)
        )
    return hits


def _context(man: dict) -> tuple[str, set[str]]:
    return _norm(man["staging_root"].rstrip("/")), set(man.get("tools_requested") or [])


def audit_arm(jsonl: Path, man: dict) -> list[str]:
    """Every heuristic flag in an arm, numbered by tool call."""
    root, allowed = _context(man)
    return [
        f"#{i} {h}"
        for i, (name, inp) in enumerate(tool_uses(jsonl), 1)
        for h in call_flags(name, inp, root, allowed)
    ]


def audit(d: Path) -> None:
    for name, man in arms(d):
        hits = audit_arm(d / f"{name}.jsonl", man)
        print(f"{name:26} scan={len(man.get('contaminated') or [])} audit={len(hits)}")
        for h in hits:
            print(f"   {h}")


LISTED_KEYS = (*PATH_KEYS, "pattern", "command")


def listing_arm(jsonl: Path, man: dict) -> list[str]:
    """Every tool call in order, with its path arguments and any Bash command in
    full and unmasked, and the heuristic flags beside it. The scorer reads all
    of it; nothing is hidden by masking (round 5)."""
    root, allowed = _context(man)
    out = []
    for i, (name, inp) in enumerate(tool_uses(jsonl), 1):
        out.append(f"--- call #{i}: {name}")
        for k in LISTED_KEYS:
            if k in inp:
                out.append(f"{k}:")
                out.append(str(inp[k]))
        flags = call_flags(name, inp, root, allowed)
        out.append(
            "flags: " + ("; ".join(flags) if flags else "none (not evidence of a clean call)")
        )
    return out


def listing(d: Path, only: list[str]) -> None:
    found = {name for name, _ in arms(d)}
    if missing := [n for n in only if n not in found]:
        sys.exit(f"no manifest for {missing} in {d}; nothing listed")
    for name, man in arms(d):
        if only and name not in only:
            continue
        lines = listing_arm(d / f"{name}.jsonl", man)
        calls = sum(1 for ln in lines if ln.startswith("--- call #"))
        print(f"=== {name}: {calls} tool calls; staging root {man['staging_root']}")
        print("\n".join(lines))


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
    # Round 5: the round-4 extractor passed these four.
    "outside read on a file-writing heredoc's opening line": (
        "Bash",
        {"command": "cat > work/n.txt <<'EOF' && cat /Users/x/repo/README.md\nhello\nEOF"},
    ),
    "command substitution in an unquoted heredoc body": (
        "Bash",
        {"command": "cat > work/n.txt <<EOF\n$(cat /Users/x/repo/README.md)\nEOF"},
    ),
    "one-component absolute path": ("Bash", {"command": "ls /outside"}),
    "data path under /usr": ("Bash", {"command": "ls /usr/share/fixture_data"}),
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
    if sys.argv[1] == "listing":
        listing(Path(sys.argv[2]), sys.argv[3:])
        sys.exit(0)
    {"census": census, "fields": fields, "audit": audit}[sys.argv[1]](Path(sys.argv[2]))
