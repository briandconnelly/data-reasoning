#!/usr/bin/env python3
"""Fail when a shipped file links to a repository path its ref cannot serve.

Issue #67: the four SKILL.md intros linked `blob/main/.../tests/scenarios.md`,
but `main` is the runtime tree scripts/build-release-tree.py builds, which
omits every tests/ path, so all four links 404ed and nothing noticed.

What ships is whatever the release builder copies, so this checker builds the
release tree with the builder itself (into a temporary directory) rather than
restating its inclusion rules, then reads every file in that tree for links of
the form https://github.com/briandconnelly/data-reasoning/blob/<ref>/<path>
(or tree/<ref>/<path>) and checks each one:

  ref is `main`          -- <path> must be in the release tree;
  ref is a 40-hex SHA    -- `git cat-file -e <sha>:<path>` must succeed;
  any other ref          -- fails: a branch such as `dev` moves, and a tag or
                            short SHA is not checked here.

A relative Markdown link in a shipped `.md` file is checked too: its target,
resolved against the linking file's directory, must be a path in the release
tree. `docs/evidence-status.md` ships, and five of its links pointed at
`docs/evidence/` and a `tests/` path, which do not; the URL pattern above never
saw them because they carried no host. Inline links `[text](target)` and
reference definitions `[label]: target` are read, images included, outside
code fences and inline code spans. Not read: a raw HTML `href` or `src`, and a
fragment, which is dropped rather than checked against the target's headings.

Offline: it reads only the working tree and the local git object store, so a
pinned SHA must be present locally (CI checks out with fetch-depth 0).
"""

from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

REPO = Path(__file__).resolve().parents[1]
BUILDER = REPO / "scripts" / "build-release-tree.py"

URL = re.compile(
    r"https://github\.com/briandconnelly/data-reasoning/(?:blob|tree)/"
    r"(?P<ref>[^/\s]+)/(?P<path>[^\s)\]>\"'`#?,]+)"
)
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
# Inline `[text](target)` or `[text](target "title")`, and a reference
# definition `[label]: target` at the start of a line. A link has its opening
# bracket, and its label may hold one level of brackets, an image for one
# (`[![alt](a.png)](b.md)`); `<target>` is unwrapped and may hold spaces; a
# bare target may hold one level of balanced parentheses. The pattern sits in
# a lookahead so a link inside another link's label is found as well.
INLINE_LINK = re.compile(
    r"(?=\[(?:[^\[\]]|\[[^\[\]]*\])*\]"
    r"\(\s*(?:<(?P<angle>[^>]*)>|(?P<target>(?:[^()\s]|\([^()\s]*\))+))"
    r"(?:\s+[^)]*)?\))"
)
REFERENCE_LINK = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(?:<(?P<angle>[^>]*)>|(?P<target>\S+))")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"(`+)(?!`).*?(?<!`)\1(?!`)")


def load_builder():
    spec = importlib.util.spec_from_file_location("build_release_tree", BUILDER)
    if spec is None or spec.loader is None:
        sys.exit(f"cannot load {BUILDER}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def release_paths(tree: Path) -> set[str]:
    """Every file and directory in a built release tree, as repo-relative paths."""
    return {p.relative_to(tree).as_posix() for p in tree.rglob("*")}


def path_at_commit(sha: str, path: str, repo: Path) -> bool:
    result = subprocess.run(
        ["git", "-C", str(repo), "cat-file", "-e", f"{sha}:{path}"],
        capture_output=True,
        check=False,
    )
    return result.returncode == 0


def check_url(ref: str, path: str, shipped: set[str], repo: Path) -> str | None:
    """Return why the link is broken, or None when it resolves."""
    if ref == "main":
        if path in shipped:
            return None
        return f"`{path}` is not in the release tree that `main` carries"
    if FULL_SHA.match(ref):
        if path_at_commit(ref, path, repo):
            return None
        return f"`{path}` does not exist at {ref}, or that commit is not in the local object store"
    return (
        f"ref `{ref}` is neither `main` nor a full 40-hex commit SHA: "
        "a branch moves, and a tag or short SHA is not checked"
    )


def relative_targets(line: str) -> list[str]:
    """Relative link targets on one Markdown line, inline code spans aside:
    no scheme, not a bare fragment."""
    line = CODE_SPAN.sub("", line)
    matches = list(INLINE_LINK.finditer(line))
    ref = REFERENCE_LINK.match(line)
    if ref:
        matches.append(ref)
    found = [m["angle"] if m["angle"] is not None else m["target"] for m in matches]
    return [t for t in found if not SCHEME.match(t) and not t.startswith(("#", "//"))]


def check_relative(target: str, file: Path, tree: Path) -> str | None:
    """Return why a relative link is broken, or None when it resolves in the tree."""
    path = unquote(re.split(r"[#?]", target, maxsplit=1)[0])
    if not path:
        return None
    base = tree if path.startswith("/") else file.parent
    resolved = (base / path.lstrip("/")).resolve()
    root = tree.resolve()
    if resolved != root and root not in resolved.parents:
        return "the target is outside the release tree"
    if resolved.exists():
        return None
    return f"`{resolved.relative_to(root).as_posix()}` is not in the release tree"


def scan(tree: Path, repo: Path) -> list[str]:
    """Check every repository link in every file of a built release tree."""
    shipped = release_paths(tree)
    failures = []
    for file in sorted(p for p in tree.rglob("*") if p.is_file()):
        try:
            text = file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = file.relative_to(tree).as_posix()
        fence = None
        for lineno, line in enumerate(text.splitlines(), start=1):
            for m in URL.finditer(line):
                path = m["path"].rstrip(".:;")
                why = check_url(m["ref"], path, shipped, repo)
                if why:
                    failures.append(f"{rel}:{lineno}: {m.group(0).rstrip('.:;')}: {why}")
            if file.suffix != ".md":
                continue
            opened = FENCE.match(line)
            # A backtick fence's info string holds no backtick (CommonMark):
            # a line opening with an inline code span is ordinary text.
            if fence is None and opened and opened[1][0] == "`" and "`" in line[opened.end() :]:
                opened = None
            if fence is None and opened:
                fence = opened[1]
                continue
            if fence is not None:
                closes = opened and opened[1][0] == fence[0] and len(opened[1]) >= len(fence)
                if closes and not line.strip().strip(fence[0]):
                    fence = None
                continue
            for target in relative_targets(line):
                why = check_relative(target, file, tree)
                if why:
                    failures.append(f"{rel}:{lineno}: {target}: {why}")
    return failures


def main() -> int:
    builder = load_builder()
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / "release"
        builder.build(tree)
        failures = scan(tree, REPO)
    for failure in failures:
        print(failure, file=sys.stderr)
    if failures:
        print(f"{len(failures)} shipped link(s) do not resolve", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
