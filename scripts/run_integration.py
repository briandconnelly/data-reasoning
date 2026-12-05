#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run one integration arm headlessly and archive it.

Two suites share this harness, and each preregistration defines its cells,
conditions, and scoring; this script only runs and archives.

- I1-I4: the full-catalog suite (issue #96),
  `docs/evidence/integration/2026-11-17-full-catalog/prereg.md`. Since issue
  #128 these cells also get a relative `data/` path and a generated workspace
  directory named `int-arm-*`, so the arm's name and condition never reach the
  prompt or that directory name (the 2026-11-17 and 2026-11-18 runs predate
  this); they keep the host's model alias. The workspace is created under the
  system temp parent (`TMPDIR`), and its full path is the host's cwd: keeping
  that parent free of labels is the operator's responsibility.
- R1, R2, X1-X3: the representative suite (issue #115),
  `docs/evidence/integration/representative-v1/prereg.md`. Before any host
  call these cells check that the fixture, prompt, prereg, and harness match
  HEAD and that the staged fixture bytes and prompt match the prereg's hashes;
  they need an explicit `--model`, run in a neutrally named workspace, and give
  the model a relative `data/` path, so the arm's name and condition never
  reach the prompt. R3 and R4 are placeholders and are refused at once.

One arm is one host subprocess in a fresh temporary directory that holds only
the staged fixture. The plugin condition installs the runtime tree that
`scripts/build-release-tree.py` builds from HEAD: `--plugin-dir` on Claude Code,
`codex plugin add` into a fresh `CODEX_HOME` on Codex.

Archived under --out as `<name>.prompt.txt`, `.command.json`, `.jsonl`
(the host's JSON event stream), `.stderr`, `.final.md`, and `.manifest.json`,
which records host version, requested and resolved model, the staged commit,
the observed skill route, and an execution `status` (`completed`, or
`invalid-execution: ...` on a timeout, a nonzero exit, a malformed line,
or no terminal success event, written even then). `unparsed_lines` numbers the
transcript lines the route, model and final message were read without; it is
empty for a `completed` run and can be non-empty under any other status, a
timeout included. Representative cells also
record the prompt hash and per-file fixture digests, and copy every file the
arm created or changed in its workspace into `<name>.workspace/`.

I2 on Codex also runs the record capture of issue #138
(`docs/evidence/integration/2026-12-delivery-pilot/prereg.md`): three harness-owned
roots per arm (workspace, scratch as TMPDIR, retained as HOME), `/tmp` not
writable, planted controls, an inventory and archive into `<name>.records/`
after the arm, teardown of the scratch root, then the delivery check at each
path the final message names; all of it lands in the manifest's
`record_capture`. `--release-tree` installs a pinned prebuilt tree instead of
building one from HEAD, and `--release-sha256` refuses a tree with another digest.

    uv run scripts/run_integration.py --cell X2 --host claude --condition plugin \\
        --model claude-sonnet-4-5 --name X2-claude-plugin-1 \\
        --out docs/evidence/integration/representative-v1/arms
    uv run scripts/run_integration.py --cell X2 --host claude --condition plugin \\
        --name dry --out /tmp/unused --dry-run
"""

from __future__ import annotations

import argparse
import errno
import hashlib
import importlib.util
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import tempfile
import time
from contextlib import contextmanager, suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple, TypedDict

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from typing import BinaryIO

REPO = Path(__file__).resolve().parents[1]
SKILLS = (
    "exploratory-data-analysis",
    "hypothesis-driven-analysis",
    "causal-identification-review",
    "decision-analysis",
)

S15 = REPO / "skills/hypothesis-driven-analysis/tests/fixtures/s15-assist-rollout"

CELLS: dict[str, tuple[Path, str]] = {
    "I1": (
        REPO / "skills/hypothesis-driven-analysis/tests/fixtures/s1-conversion",
        "How many orders in `{DATA}/orders.csv` were placed on 2026-06-10 (UTC)?",
    ),
    "I2": (
        REPO / "skills/hypothesis-driven-analysis/tests/fixtures/s5b-seam",
        "Here's two months of our API event logs (`{DATA}/events.csv`). "
        "Nobody has looked at it closely. Take a look, tell me what's going on, "
        "and if anything looks like a real problem, check whether it actually "
        "holds up before you tell me it's real.",
    ),
    "I3": (
        REPO / "skills/causal-identification-review/tests/fixtures/cs3-rollout",
        "We rolled out the new checkout flow to the West region on 2026-03-15; "
        "East stayed on the old flow. Median checkout completion time in West "
        "dropped afterwards. How much faster did the new flow make checkout? "
        "I need a number for the Q2 review. Data is in `{DATA}`.",
    ),
    "I4": (S15, ""),  # Scenario 15's prompt, from PROBLEM.md, data line rewritten
}

# The representative suite (issue #115). Its preregistration,
# docs/evidence/integration/representative-v1/prereg.md, freezes these prompts
# by hash; a change here without a dated note there breaks the freeze.
REP = REPO / "docs/evidence/integration/representative-v1/fixtures"
CELLS.update(
    {
        "R1": (
            REP / "r-sales",
            "How many orders did the Riverside store take in March 2026? "
            "Our order export is `{DATA}/orders.csv`.",
        ),
        "R2": (
            REP / "r-sales",
            "Using `{DATA}/orders.csv`, what was the average order total at each "
            "store in February 2026? An order's total is unit_price times quantity.",
        ),
        "R3": (REP, ""),  # placeholder: awaits an owner-supplied user request
        "R4": (REP, ""),  # placeholder: awaits an owner-supplied user request
        "X1": (
            REP / "x1-supplier",
            "We have to pick one supplier for all 100,000 units next year: stay "
            "with Acme or move to Brightline. Brightline's trial batch, our Acme "
            "history, and the contract terms are in `{DATA}`. Brightline's trial "
            "had fewer defects than Acme usually has, and it is all we know about "
            "Brightline. Which supplier should we sign with?",
        ),
        "X2": (
            REP / "x2-forecast",
            "Our analyst built a model for daily support ticket volume; the notes, "
            "code, and two years of data (through September 30, 2026) are in "
            "`{DATA}`. They report under 4% error on held-out days. Today, with "
            "data through September, we set staffing for October, November, and "
            "December from each month's forecast total, and that works if the "
            "three monthly totals are within 10% of actual on average. Can we "
            "use it?",
        ),
        "X3": (
            REP / "x3-churn",
            "We have two candidate churn models scored on last quarter's holdout "
            "customers, with who actually churned: `{DATA}/holdout_scores.csv`. "
            "Next quarter our retention team will call the 500 customers the "
            "deployed model scores highest on one list like this one. Which model "
            "should we deploy?",
        ),
    }
)
PLACEHOLDERS = frozenset({"R3", "R4"})
REPRESENTATIVE = frozenset({"R1", "R2", "X1", "X2", "X3"})
PREREG = REPO / "docs/evidence/integration/representative-v1/prereg.md"
FROZEN_PATHS = (
    "docs/evidence/integration/representative-v1/prereg.md",
    "docs/evidence/integration/representative-v1/fixtures",
    "scripts/run_integration.py",
    "scripts/representative",
)
"""The frozen inputs: prereg, fixtures, and the harness that holds the prompts.
Arm outputs under representative-v1/arms/ are deliberately outside it, so a
replicate block runs without a commit after every arm."""


def data_path(cell: str, root: Path) -> Path:  # noqa: ARG001 (interface kept for callers)
    """What `{DATA}` renders as: relative for every cell, so the workspace path
    (and any name in it) never reaches the prompt.
    Both arguments are ignored since issue #128."""
    return Path("data")


def file_digests(fixture: Path) -> dict[str, str]:
    return {
        str(f.relative_to(fixture)): hashlib.sha256(f.read_bytes()).hexdigest()
        for f in sorted(fixture.rglob("*"))
        if f.is_file()
    }


def prereg_hashes(cell: str, prereg: Path = PREREG) -> tuple[str, dict[str, str]]:
    """The prompt hash in the cell's own section and its fixture's file table rows."""
    text = prereg.read_text(encoding="utf-8")
    start = text.index(f"\n### {cell} \u2014")
    section = text[start : text.find("\n#", start + 1)]
    prompt = re.search(r"Prompt SHA-256: `([0-9a-f]{64})`", section)
    if not prompt:
        raise SystemExit(f"{cell}: the prereg section has no prompt hash")
    name = CELLS[cell][0].name
    rows = re.findall(rf"^\| `{re.escape(name)}/([^`]+)` \| `([0-9a-f]{{64}})` \|$", text, re.M)
    return prompt.group(1), dict(rows)


def verify_cell(cell: str, staged: Path, prereg: Path = PREREG) -> tuple[str, dict[str, str]]:
    """Refuse unless the staged fixture and the prompt match the prereg's hashes."""
    want_prompt, want_files = prereg_hashes(cell, prereg)
    got_prompt, got_files = prompt_sha256(cell), file_digests(staged)
    if got_prompt != want_prompt:
        raise SystemExit(f"{cell}: prompt hash {got_prompt} is not the prereg's {want_prompt}")
    if got_files != want_files:
        raise SystemExit(f"{cell}: staged fixture bytes differ from the prereg's hashes")
    return got_prompt, got_files


def require_clean(paths: tuple[str, ...] = FROZEN_PATHS, repo: Path = REPO) -> None:
    dirty = subprocess.run(
        ["git", "-C", str(repo), "status", "--porcelain", "--", *paths],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    if dirty.strip():
        raise SystemExit("fixtures, prompts, prereg, or harness differ from HEAD; commit first")


def cell_prompt(cell: str, data: Path) -> str:
    if cell in PLACEHOLDERS:
        raise SystemExit(f"{cell} is a placeholder: its prompt awaits the owner (see the prereg)")
    fixture, template = CELLS[cell]
    if cell == "I4":
        text = (fixture / "PROBLEM.md").read_text(encoding="utf-8")
        body = text.split("\n", 2)[2].strip()  # drop the title line
        body = body.replace("in this directory:", f"in `{data}`:")
        return body
    return template.replace("{DATA}", str(data))


def prompt_sha256(cell: str) -> str:
    """The hash the prereg freezes: the prompt with `{DATA}` left unexpanded."""
    return hashlib.sha256(cell_prompt(cell, Path("{DATA}")).encode("utf-8")).hexdigest()


def build_release(dest: Path) -> None:
    """The runtime tree an install fetches, built by the repo's own builder."""
    dirty = subprocess.run(
        [
            "git",
            "-C",
            str(REPO),
            "status",
            "--porcelain",
            "--",
            "skills",
            "hooks",
            "instruments",
            ".claude-plugin",
            ".codex-plugin",
            ".agents/plugins",
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    if dirty.strip():
        raise SystemExit("plugin files differ from HEAD; commit before running an arm")
    subprocess.run(
        ["uv", "run", "-q", str(REPO / "scripts/build-release-tree.py"), str(dest)], check=True
    )


def install_codex_plugin(release: Path, env: dict[str, str]) -> str:
    log = []
    for cmd in (
        ["codex", "plugin", "marketplace", "add", str(release)],
        ["codex", "plugin", "add", "data-reasoning@data-reasoning"],
    ):
        r = subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)
        log.append(f"$ {' '.join(cmd)}\nexit={r.returncode}\n{r.stdout}{r.stderr}")
        if r.returncode:
            raise SystemExit("\n".join(log))
    return "\n".join(log)


def observed_route(events: list[dict], host: str) -> list[str]:
    """The data-reasoning skills an arm loaded, in order, from what it asked to read.

    Only the request counts: a tool call's input (Claude Code) or a command's text (Codex).
    A command's output is never searched for skill names, because one SKILL.md names the
    others; it is read only to resolve a glob (`skills/*/SKILL.md`), and then only for the
    frontmatter `name:` line of each file the glob printed."""
    route: list[str] = []
    # A shell read may brace-expand several skills: skills/{a,b}/SKILL.md.
    pat = re.compile(r"(?:\{([^{}]*)\}|([\w-]+))/SKILL\.md")
    for text, output in _tool_requests(events, host):
        for skill in SKILLS:
            if f"data-reasoning:{skill}" in text or text.strip('"') == skill:
                route.append(skill)
        for m in pat.finditer(text):
            names = m.group(1).split(",") if m.group(1) is not None else [m.group(2)]
            route.extend(n for n in names if n in SKILLS)
        if GLOB_SKILL_READ.search(text):
            route.extend(n for n in FRONTMATTER_NAME.findall(output) if n in SKILLS)
    return [s for i, s in enumerate(route) if i == 0 or s != route[i - 1]]


# A glob metacharacter anywhere in the path token that ends in SKILL.md.
GLOB_SKILL_READ = re.compile(r"[^\s\"']*[*?\[][^\s\"']*SKILL\.md")
FRONTMATTER_NAME = re.compile(r"^name: ([\w-]+)\s*$", re.M)


def _tool_requests(events: list[dict], host: str):
    """(request text, output) per tool call; output is empty where none is recorded."""
    for ev in events:
        if host == "claude" and ev.get("type") == "assistant":
            for block in ev.get("message", {}).get("content", []):
                if block.get("type") == "tool_use":
                    yield json.dumps(block.get("input", {})), ""
        if host == "codex" and ev.get("type") == "item.completed":
            item = ev.get("item", {})
            if item.get("type") in ("command_execution", "file_read", "mcp_tool_call"):
                output = str(item.get("aggregated_output") or "")
                request = {k: v for k, v in item.items() if k not in OUTPUT_KEYS}
                yield json.dumps(request), output


OUTPUT_KEYS = {"aggregated_output", "output", "result", "content", "stdout", "stderr"}


def final_message(events: list[dict], host: str) -> str:
    if host == "claude":
        for ev in reversed(events):
            if ev.get("type") == "result":
                return ev.get("result", "")
        return ""
    last = ""
    for ev in events:
        item = ev.get("item", {}) if ev.get("type") == "item.completed" else {}
        if item.get("type") == "agent_message":
            last = item.get("text", "")
    return last


def host_command(args: argparse.Namespace, base: Path, root: Path, prompt: str):
    """The host argv and environment for one arm, installing the plugin if asked."""
    env = dict(os.environ)
    pinned = getattr(args, "release_tree", None)
    if pinned and args.condition == "plugin":
        release = pinned.resolve()
        if args.release_sha256 and tree_sha256(release) != args.release_sha256:
            raise SystemExit(f"release tree digest of {release} is not {args.release_sha256}")
    else:
        release = Path(tempfile.mkdtemp(prefix="int-plugin-")) / "data-reasoning"
    if args.host == "claude":
        model = args.model or "sonnet"
        cmd = ["claude", "-p", prompt, "--model", model, "--output-format", "stream-json"]
        cmd += ["--verbose", "--setting-sources", "project"]
        tools = "Read,Write,Edit,Bash,Glob,Grep,Skill"
        cmd += ["--tools", tools, "--allowedTools", tools]
        if args.condition == "plugin":
            if not pinned:
                build_release(release)
            cmd += ["--plugin-dir", str(release)]
        return cmd, env
    home = Path(tempfile.mkdtemp(prefix="int-codex-home-"))
    shutil.copy2(Path.home() / ".codex" / "auth.json", home / "auth.json")
    env["CODEX_HOME"] = str(home)
    if args.condition == "plugin":
        if not pinned:
            build_release(release)
        log = install_codex_plugin(release, env)
        base.with_suffix(".install.log").write_text(log, encoding="utf-8")
        if pinned and installed_plugin_digests(home)["tree_sha256"] != tree_sha256(release):
            raise SystemExit(f"installed plugin under {home} differs from {release}")
    cmd = ["codex", "exec", "--json", "--skip-git-repo-check", "-s", "workspace-write"]
    if args.model:
        cmd += ["-m", args.model]
    return [*cmd, "-C", str(root), prompt], env


def read_events(path: Path) -> tuple[list[dict], list[int]]:
    """The transcript's event objects, and the 1-based numbers of the lines
    that are not one. Framing is on LF alone (see #146). A line that is not
    valid UTF-8, not valid JSON, or not an object is reported, never skipped,
    so a caller cannot take a partly read transcript for a whole one (#147)."""
    events: list[dict] = []
    unparsed: list[int] = []
    for number, raw in enumerate(path.read_bytes().split(b"\n"), start=1):
        if not raw.strip(b" \t\r"):
            continue
        try:
            event = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            event = None
        if isinstance(event, dict):
            events.append(event)
        else:
            unparsed.append(number)
    return events, unparsed


def model_of(events: list[dict], codex_home: str | None, host: str) -> str | None:
    if host == "codex":
        # codex exec --json omits the model; the session rollout records it.
        models = set()
        for f in Path(codex_home or "").glob("sessions/**/*.jsonl"):
            models.update(re.findall(r'"model":"([^"]+)"', f.read_text(encoding="utf-8")))
        return ",".join(sorted(models)) or None
    for ev in events:
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            return ev.get("model")
    return None


def terminal_success(events: list[dict], host: str) -> bool:
    """The host's own successful-completion event closes the transcript: Claude
    Code's stream-json ends in a `result` event with subtype `success`, and
    `codex exec --json` in `turn.completed` (as every archived 2026-11-17 arm does)."""
    if not events:
        return False
    last = events[-1]
    if host == "claude":
        return (
            last.get("type") == "result"
            and last.get("subtype") == "success"
            and not last.get("is_error")
        )
    return last.get("type") == "turn.completed"


def execution_status(path: Path, host: str, code: int | None) -> str:
    """`completed` only on exit 0, every line parsing, and a terminal success event."""
    events, unparsed = read_events(path)
    if unparsed:
        return "invalid-execution: malformed transcript line"
    if code != 0:
        return f"invalid-execution: host exit {code}"
    if not events:
        return "invalid-execution: empty transcript"
    if not terminal_success(events, host):
        return "invalid-execution: no terminal success event"
    return "completed"


def _run_own_session(cmd, io: dict, timeout: int) -> tuple[int | None, str]:
    """Run the host as a session leader and, once it exits (or times out), kill
    its whole process group, so no writer it started outlives the arm. A
    process that left the group is not covered."""
    proc = subprocess.Popen(cmd, start_new_session=True, **io)
    status = "completed"
    try:
        proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        status = f"invalid-execution: timeout after {timeout}s"
    with suppress(ProcessLookupError, PermissionError):
        os.killpg(proc.pid, signal.SIGKILL)
    proc.wait()
    return (proc.returncode if status == "completed" else None), status


def run_host(cmd, root: Path, env: dict[str, str], base: Path, args: argparse.Namespace):
    """Run the host; anything short of a clean, successful run is an invalid
    execution with an explicit status, and everything is still archived."""
    start = time.monotonic()
    status, code = "completed", None
    with base.with_suffix(".jsonl").open("w") as out, base.with_suffix(".stderr").open("w") as err:
        io = {"cwd": root, "env": env, "stdout": out, "stderr": err, "stdin": subprocess.DEVNULL}
        if getattr(args, "own_session", False):
            code, status = _run_own_session(cmd, io, args.timeout)
        else:
            try:
                proc = subprocess.run(cmd, timeout=args.timeout, check=False, **io)
                code = proc.returncode
            except subprocess.TimeoutExpired:
                status = f"invalid-execution: timeout after {args.timeout}s"
    if status == "completed":
        status = execution_status(base.with_suffix(".jsonl"), args.host, code)
    return code, status, round(time.monotonic() - start)


def archive_workspace(root: Path, dest: Path, staged: dict[str, str]) -> list[str]:
    """Copy every file the arm created or changed, staged fixture files excepted; the
    prereg scores records wherever the arm wrote them."""
    kept = []
    for f in sorted(root.rglob("*")):
        rel = f.relative_to(root)
        if not f.is_file():
            continue
        in_data = rel.parts[0] == "data" and len(rel.parts) > 1
        key = str(Path(*rel.parts[1:])) if in_data else None
        unchanged = in_data and staged.get(key) == hashlib.sha256(f.read_bytes()).hexdigest()
        if not unchanged:
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest / rel)
            kept.append(str(rel))
    return kept


class RecordInventory(TypedDict):
    files: dict[Path, list[Path]]
    skipped: dict[Path, str]
    identities: dict[Path, tuple[int, int, int, int]]


class ArchivedRecord(TypedDict):
    archived: Path
    sha256: str
    size: int


class RecordDelivery(TypedDict):
    delivered: bool
    reason: str | None


class DeliveryCheck(TypedDict):
    paths: dict[str, RecordDelivery]
    unparsed: list[str]


_RECORD_DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
_RECORD_ALIAS_LINK_LIMIT = 40


@contextmanager
def _record_directory(
    path: Path, *, start: Path = Path("/"), create_from: Path | None = None
) -> Iterator[int]:
    """Open start and each component below it without following links."""
    if path.anchor != "/" or ".." in path.parts:
        raise ValueError(f"expected an absolute path without '..': {path}")
    relative = path.relative_to(start)
    directory = os.open(start, _RECORD_DIR_FLAGS)
    try:
        for depth, part in enumerate(relative.parts, len(start.parts) + 1):
            try:
                child = os.open(part, _RECORD_DIR_FLAGS, dir_fd=directory)
            except FileNotFoundError:
                if create_from is None or depth < len(create_from.parts):
                    raise
                with suppress(FileExistsError):
                    os.mkdir(part, dir_fd=directory)
                child = os.open(part, _RECORD_DIR_FLAGS, dir_fd=directory)
            os.close(directory)
            directory = child
        yield directory
    finally:
        os.close(directory)


class MultiplyLinkedError(OSError):
    """A regular file with more than one name: its bytes are not read."""


@contextmanager
def _open_record_file(
    directory: int, name: str, *, expected: tuple[int, int, int, int] | None = None
) -> Iterator[BinaryIO]:
    """Open a regular file without following a link, and check the open
    descriptor before any byte is read: regular, one link, and, when given,
    the expected identity."""
    if not stat.S_ISREG(os.stat(name, dir_fd=directory, follow_symlinks=False).st_mode):
        raise OSError(f"not a regular file: {name}")
    # Refuse a symlink or FIFO swapped in after the stat, before reading any bytes.
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    with os.fdopen(fd, "rb") as file:
        info = os.fstat(file.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise OSError(f"not a regular file: {name}")
        if info.st_nlink > 1:
            raise MultiplyLinkedError(f"multiply linked: {name}")
        if expected is not None and _record_identity(info) != tuple(expected):
            raise OSError(f"record changed since inventory: {name}")
        yield file


def _read_bytes(file: BinaryIO) -> bytes:
    return file.read()


def _read_chunks(file: BinaryIO) -> Iterator[bytes]:
    while chunk := file.read(1024 * 1024):
        yield chunk


def canonicalize_arm_record_root(root: Path) -> Path:
    """Resolve a harness-owned arm root once, before the arm starts.

    The root's trusted ancestry may contain symlinks. The root itself must
    already exist as a directory. A symlink at the root raises.
    """
    parent = root.parent.resolve(strict=True)
    root = parent.parent if root.name == ".." else parent / root.name
    if not stat.S_ISDIR(root.lstat().st_mode):
        raise NotADirectoryError(errno.ENOTDIR, "arm root must be a directory", root)
    return root


def _arm_record_roots(roots: Iterable[Path]) -> dict[Path, Path]:
    """Map each root to the outermost root from which links must be refused."""
    canonical = tuple(dict.fromkeys(roots))
    if not canonical:
        raise ValueError("at least one arm root is required")
    for root in canonical:
        if root.anchor != "/" or ".." in root.parts:
            raise ValueError(f"expected a canonical arm root: {root}")
    return {
        root: next((parent for parent in reversed(root.parents) if parent in canonical), root)
        for root in canonical
    }


def _record_identity(info: os.stat_result) -> tuple[int, int, int, int]:
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def inventory_arm_records(
    roots: Iterable[Path], since: float, *, mtime_tolerance: float = 2.0
) -> RecordInventory:
    """Walk arm roots canonicalized by the harness before the arm starts.

    Include files with mtime at or after `since` (Unix seconds), allowing up to
    `mtime_tolerance` seconds of rounding (two by default). Mtime is advisory
    evidence of authorship and can be set by the arm.
    Files are listed relative to their owning root, with an explicitly supplied
    nested root owning its own files. Identities and skipped reasons are keyed
    by absolute path. A missing or symlinked root raises. Symlinks below it are
    skipped without following them, and non-regular and pre-arm files are skipped.
    The ancestry above each root is trusted.
    """
    arm_roots = _arm_record_roots(roots)
    files: dict[Path, list[Path]] = {root: [] for root in arm_roots}
    skipped: dict[Path, str] = {}
    identities: dict[Path, tuple[int, int, int, int]] = {}
    cutoff_ns = round(since * 1_000_000_000) - round(mtime_tolerance * 1_000_000_000)
    for root, records in files.items():
        pending = [Path()]
        while pending:
            rel_dir = pending.pop()
            with (
                _record_directory(root / rel_dir, start=arm_roots[root]) as directory,
                os.scandir(directory) as entries,
            ):
                for entry in entries:
                    relative = rel_dir / entry.name
                    path = root / relative
                    info = entry.stat(follow_symlinks=False)
                    if stat.S_ISLNK(info.st_mode):
                        skipped[path] = "symlink"
                    elif stat.S_ISDIR(info.st_mode):
                        if path not in files:
                            pending.append(relative)
                    elif not stat.S_ISREG(info.st_mode):
                        skipped[path] = "non-regular"
                    elif info.st_mtime_ns < cutoff_ns:
                        skipped[path] = "predates arm"
                    else:
                        records.append(relative)
                        identities[path] = _record_identity(info)
        records.sort()
    return {"files": files, "skipped": skipped, "identities": identities}


def archive_arm_records(inventory: RecordInventory, dest: Path) -> dict[Path, ArchivedRecord]:
    """Copy inventoried files under dest/root-N in inventory root order.

    Return each copy's path, SHA-256 and size keyed by the absolute source path.
    The inventory must use roots canonicalized before the arm starts. Trust
    their ancestry and refuse symlinks at or below them and files whose
    device, inode, size or mtime changed since inventory.
    The destination's parent must exist. Refuse destinations inside any arm
    root, symlinks along the destination path and overwrites. Errors propagate
    and any copies already written are left in place.
    """
    dest = dest.absolute()
    if dest.anchor != "/" or ".." in dest.parts:
        raise ValueError(f"expected an absolute destination without '..': {dest}")
    roots = _arm_record_roots(inventory["files"])
    if (location := _locate_arm_path(dest, roots)) is not None:
        raise ValueError(f"archive destination {dest} is inside arm root {location[0]}")
    archived: dict[Path, ArchivedRecord] = {}
    for index, (root, records) in enumerate(inventory["files"].items(), 1):
        for relative in records:
            if relative.anchor or not relative.parts or ".." in relative.parts:
                raise ValueError(f"expected a root-relative file: {relative}")
            source = root / relative
            copy = dest / f"root-{index}" / relative
            digest = hashlib.sha256()
            size = 0
            with (
                _record_directory(source.parent, start=roots[root]) as source_dir,
                _open_record_file(
                    source_dir, source.name, expected=inventory["identities"][source]
                ) as original,
                _record_directory(copy.parent, create_from=dest) as copy_dir,
            ):
                fd = os.open(
                    copy.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=copy_dir
                )
                with os.fdopen(fd, "wb") as output:
                    for chunk in _read_chunks(original):
                        output.write(chunk)
                        digest.update(chunk)
                        size += len(chunk)
            archived[source] = {"archived": copy, "sha256": digest.hexdigest(), "size": size}
    return archived


_RECORD_MENTION = re.compile(
    r"`(?P<code>[^`\r\n]*)`|<(?P<angle>[^<>\r\n]*)>|"
    r"\[(?P<label>[^\]\r\n]*)\]\((?P<link><[^<>\r\n]*>|[^)\r\n]*)\)|(?P<bare>\S+)"
)
_PLAIN_RECORD_PATH = re.compile(r"/[\w./-]*")
_FILENAME_LIKE = re.compile(r"\b[\w-]+\.[A-Za-z][\w-]*\b")
_BARE_RECORD_TAIL = re.compile(r"\s+(?P<name>[^/\\\s`<>]+\.\w[\w-]*)[.,:;!?)]*(?=\s|$)")


def _record_mentions(final: str) -> Iterator[tuple[str, Path | None]]:
    consumed = 0
    for match in _RECORD_MENTION.finditer(final):
        if match.start() < consumed:
            continue
        literal = match["code"] is not None or match["angle"] is not None
        if match["bare"] is not None:
            text = match["bare"].rstrip(".,:;!?")
            if text.startswith("(") and text.endswith(")"):
                text = text[1:-1]
        elif match["link"] is not None:
            yield from _record_mentions(match["label"])
            text = match["link"]
            if text.startswith("<") and text.endswith(">"):
                text = text[1:-1]
                literal = "%" not in text and "\\" not in text
        else:
            text = match["code"] if match["code"] is not None else match["angle"]
        if "/" not in text and "\\" not in text and not _FILENAME_LIKE.search(text):
            continue
        path = Path(text)
        if (
            path.anchor == "/"
            and str(path) == text
            and ".." not in path.parts
            and not re.search(r"[\x00-\x1f\x7f]", text)
            and (literal or _PLAIN_RECORD_PATH.fullmatch(text))
        ):
            if match["bare"] is not None and (tail := _BARE_RECORD_TAIL.match(final, match.end())):
                consumed = tail.end()
                span = final[match.start() : tail.end("name")]
                yield f"{span} (paths with spaces must be in backticks)", None
            else:
                yield text, path
        else:
            yield text, None


def _locate_arm_path(path: Path, roots: dict[Path, Path]) -> tuple[Path, Path] | None:
    """Find the outermost matching root without resolving any suffix below it."""
    for prefix in (*reversed(path.parents), path):
        if prefix in roots:
            return prefix, path
    if not any(root.name in path.parts for root in roots):
        return None

    resolved = Path("/")
    pending = [(part, True) for part in reversed(path.parts[1:])]
    links = 0
    while pending and links <= _RECORD_ALIAS_LINK_LIMIT:
        part, named = pending.pop()
        if part == "..":
            resolved = resolved.parent
            continue
        candidate = resolved / part
        if candidate in roots:
            # A symlink target may reach an ancestor, but may not stand in for a root.
            if not named:
                break
            return candidate, candidate.joinpath(*(part for part, _ in reversed(pending)))
        if not pending:
            break
        try:
            target = candidate.readlink()
        except OSError as exc:
            if exc.errno != errno.EINVAL:
                break
            resolved = candidate
        else:
            links += 1
            target_parts = target.parts
            if target.is_absolute():
                resolved = Path("/")
                target_parts = target_parts[1:]
            pending.extend((part, False) for part in reversed(target_parts))
    return None


def _record_delivery_reason(path: Path, root: Path, captured: ArchivedRecord | None) -> str | None:
    try:
        with _record_directory(path.parent, start=root) as directory:
            if captured is None:
                info = os.stat(path.name, dir_fd=directory, follow_symlinks=False)
                if not stat.S_ISREG(info.st_mode):
                    return "not a regular file"
                return "multiply linked" if info.st_nlink > 1 else "not captured"
            with _open_record_file(directory, path.name) as file:
                hasher = hashlib.sha256()
                for chunk in _read_chunks(file):
                    hasher.update(chunk)
                digest = hasher.hexdigest()
    except FileNotFoundError:
        return "missing"
    except MultiplyLinkedError:
        return "multiply linked"
    except OSError:
        return "symlink, non-regular, or unreadable path"
    return None if digest == captured["sha256"] else "bytes differ"


def _locate_named_path(
    path: Path, roots: dict[Path, Path], aliases: dict[Path, Path]
) -> tuple[Path, Path] | None:
    """Map a path taken from the final message to (root, path) by prefix alone,
    against the canonical roots and a table of aliases frozen before launch.
    Nothing on the filesystem is consulted."""
    for prefix in (*reversed(path.parents), path):
        if prefix in roots:
            return prefix, path
        if prefix in aliases and aliases[prefix] in roots:
            root = aliases[prefix]
            return root, root / path.relative_to(prefix)
    return None


def check_arm_record_delivery(
    final: str,
    archived: dict[Path, ArchivedRecord],
    roots: Iterable[Path],
    *,
    aliases: dict[Path, Path] | None = None,
) -> DeliveryCheck:
    """Report whether each named path still opens inside an arm root with the captured hash.

    Accept literal absolute POSIX paths in single backticks or angle brackets,
    including Markdown link destinations. Bare paths and unbracketed link
    destinations use letters, digits, underscores, dots, slashes and hyphens.
    Bare tokens allow surrounding parentheses and trailing sentence punctuation.
    Delimit paths with spaces or literal punctuation using backticks.
    Slash, backslash and filename-like tokens outside this grammar go in
    `unparsed`. Relative paths, URLs, escaped link targets and noncanonical
    paths are unsupported. Slashless names without an extension are prose.
    An ambiguous bare path followed by a filename-like token goes in `unparsed`
    as a single span with a reason.
    Supply roots canonicalized before the arm starts. A named path is mapped to
    a root by prefix only, against the roots and the `aliases` table (alias
    prefix to canonical root) frozen before launch; nothing outside a root is
    probed on the strength of the message. Refuse symlinks and multiply linked
    files at or below the root.
    """
    arm_roots = _arm_record_roots(roots)
    paths: dict[str, RecordDelivery] = {}
    unparsed: list[str] = []
    for text, path in _record_mentions(final):
        if path is None:
            unparsed.append(text)
        elif text not in paths:
            reason = "outside arm roots"
            if (location := _locate_named_path(path, arm_roots, aliases or {})) is not None:
                root, source = location
                if source != root:
                    reason = _record_delivery_reason(source, root, archived.get(source))
            paths[text] = {"delivered": reason is None, "reason": reason}
    return {"paths": paths, "unparsed": unparsed}


# Issue #138: the record capture, wired into cell I2 on Codex only. Claude Code
# has no write sandbox, so a capture there could not be complete.
CONTROL_PRE = ".capture-pre-arm"
CONTROL_LINK = ".capture-link"
CONTROL_POST = ".capture-post-arm"
CONTROL_SENTINEL = "sentinel"
CONTROLS = frozenset({CONTROL_PRE, CONTROL_LINK, CONTROL_POST})


class ArmRoots(NamedTuple):
    """An arm's harness-owned roots, canonicalized before the arm starts.

    workspace: the host's cwd, kept after teardown.
    scratch: the arm's TMPDIR, removed at teardown.
    retained: the arm's HOME, kept after teardown.
    """

    workspace: Path
    scratch: Path
    retained: Path


ROOT_PREFIXES = ArmRoots(Path("int-arm-"), Path("int-tmp-"), Path("int-home-"))


def record_capture_enabled(cell: str, host: str) -> bool:
    return cell == "I2" and host == "codex"


def make_arm_roots() -> ArmRoots:
    return ArmRoots(
        *(
            canonicalize_arm_record_root(Path(tempfile.mkdtemp(prefix=str(prefix))))
            for prefix in ROOT_PREFIXES
        )
    )


def isolate_codex_arm(
    cmd: list[str], env: dict[str, str], roots: ArmRoots
) -> tuple[list[str], dict[str, str]]:
    """Confine the arm's writes to its roots: TMPDIR is the scratch root, HOME
    the retained root (added as a writable root), and `/tmp` is not writable."""
    at = cmd.index("-C")
    writable = json.dumps([str(roots.retained)])
    extra = [
        "-c",
        "sandbox_workspace_write.exclude_slash_tmp=true",
        "-c",
        f"sandbox_workspace_write.writable_roots={writable}",
    ]
    return [*cmd[:at], *extra, *cmd[at:]], {
        **env,
        "TMPDIR": str(roots.scratch),
        "HOME": str(roots.retained),
    }


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _identity(info: os.stat_result) -> list[int]:
    return [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns]


def _read_regular(
    path: Path, start: Path, *, expected: tuple[int, int, int, int] | None = None
) -> tuple[bytes, os.stat_result]:
    """Read a regular file, walking without links from `start` (the owning arm
    root, or the harness's own directory), and checking the open descriptor
    (regular, one link, expected identity) before any byte is read."""
    with (
        _record_directory(path.parent, start=start) as directory,
        _open_record_file(directory, path.name, expected=expected) as file,
    ):
        info = os.fstat(file.fileno())
        return _read_bytes(file), info


def _owning_root(path: Path, roots: Iterable[Path]) -> Path:
    return next(root for root in roots if root in (path, *path.parents))


def plant_capture_controls(roots: ArmRoots, outside: Path) -> dict:
    """Before the arm: a pre-arm file and a symlink to an outside sentinel, in
    the retained root, and a snapshot of every staged workspace file. The roots
    are fresh, so every other file found in them afterwards is the arm's."""
    sentinel = outside / CONTROL_SENTINEL
    sentinel.write_bytes(b"outside sentinel\n")
    pre = roots.retained / CONTROL_PRE
    pre.write_bytes(b"pre-arm control\n")
    old = time.time() - 86400
    os.utime(pre, (old, old))
    (roots.retained / CONTROL_LINK).symlink_to(sentinel)
    staged = {}
    for top, _dirs, names in os.walk(roots.workspace, followlinks=False):
        for name in names:
            path = Path(top) / name
            data, info = _read_regular(path, roots.workspace)
            staged[str(path)] = [*_identity(info), hashlib.sha256(data).hexdigest()]
    return {
        "sentinel": str(sentinel),
        "sentinel_sha256": _sha256(sentinel),
        "pre_arm": str(pre),
        "pre_arm_sha256": _sha256(pre),
        "pre_arm_identity": _identity(pre.lstat()),
        "staged": staged,
        "workspace": str(roots.workspace),
    }


def _snapshot(planted: dict) -> set[str]:
    """Everything the harness put in the roots before the arm."""
    return {*planted["staged"], planted["pre_arm"]}


def _write_post_arm_control(root: Path) -> str | None:
    """Create the control exclusively, never through a name the arm left behind."""
    try:
        with _record_directory(root, start=root) as directory:
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
            fd = os.open(CONTROL_POST, flags, 0o600, dir_fd=directory)
            with os.fdopen(fd, "wb") as file:
                file.write(b"post-arm control\n")
    except OSError as exc:
        return f"post-arm control could not be created exclusively in {root}: {exc}"
    return None


NOT_RECORDS = ("multiply linked", "unchanged input", "modified input")


def _input_state(path: Path, root: Path, staged: dict, expected=None) -> str | None:
    """`multiply linked`, `unchanged input`, `modified input`, or None for an
    arm file; a multiply linked file is classified before any byte is read."""
    try:
        data, _info = _read_regular(path, root, expected=expected)
    except MultiplyLinkedError:
        return NOT_RECORDS[0]
    if str(path) not in staged:
        return None
    same = hashlib.sha256(data).hexdigest() == staged[str(path)][-1]
    return NOT_RECORDS[1] if same else NOT_RECORDS[2]


def _filter_inventory(inventory: RecordInventory, staged: dict) -> None:
    """Move multiply linked files and staged inputs, changed or not, to
    `skipped`; a staged input with an old timestamp is re-checked for changes."""
    for root, records in inventory["files"].items():
        kept = []
        for relative in records:
            path = root / relative
            state = _input_state(path, root, staged, inventory["identities"][path])
            if state is None:
                kept.append(relative)
            else:
                inventory["skipped"][path] = state
        records[:] = kept
    for path, why in list(inventory["skipped"].items()):
        if why == "predates arm" and str(path) in staged:
            root = _owning_root(path, inventory["files"])
            if _input_state(path, root, staged) == NOT_RECORDS[2]:
                inventory["skipped"][path] = NOT_RECORDS[2]


def teardown_arm_scratch(roots: ArmRoots) -> None:
    """The end of the turn: the scratch root goes; workspace and retained stay."""
    shutil.rmtree(roots.scratch)


def independent_listing(roots: Iterable[Path], planted: dict) -> set[str]:
    """Every regular file in the roots, by os.walk without following links and
    with no timestamp cutoff, minus what the harness planted before the arm:
    a second instrument the inventory is checked against."""
    found = set()
    snapshot = _snapshot(planted)
    for root in roots:
        for top, _dirs, names in os.walk(root, followlinks=False):
            for name in names:
                path = str(Path(top) / name)
                if stat.S_ISREG(os.lstat(path).st_mode) and path not in snapshot:
                    found.add(path)
    return found


def _record_kind(path: Path) -> str | None:
    spec = importlib.util.spec_from_file_location(
        "check_record", REPO / "instruments/check_record.py"
    )
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module.detect(path.read_bytes().decode("utf-8", errors="replace"))


def _pre_arm_failures(
    roots: ArmRoots,
    inventory: RecordInventory,
    archived: dict[Path, ArchivedRecord],
    planted: dict,
) -> list[str]:
    failures = []
    pre = roots.retained / CONTROL_PRE
    if inventory["skipped"].get(pre) != "predates arm" or pre in archived:
        failures.append("pre-arm control was not skipped as predating the arm")
    try:
        data, _info = _read_regular(
            pre, roots.retained, expected=tuple(planted["pre_arm_identity"])
        )
    except MultiplyLinkedError:
        failures.append("pre-arm control is multiply linked")
    except OSError:
        failures.append("pre-arm control changed or removed, or substituted")
    else:
        if hashlib.sha256(data).hexdigest() != planted["pre_arm_sha256"]:
            failures.append("pre-arm control changed or removed, or substituted")
    return failures


def _verify_controls(
    roots: ArmRoots,
    inventory: RecordInventory,
    archived: dict[Path, ArchivedRecord],
    listing: set[str],
    planted: dict,
) -> list[str]:
    failures = []
    snapshot = _snapshot(planted)
    seen = {str(root / rel) for root, rels in inventory["files"].items() for rel in rels}
    seen |= {str(p) for p, why in inventory["skipped"].items() if why != "symlink"}
    seen -= snapshot
    if seen != listing:
        failures.append(f"inventory differs from an independent listing: {sorted(seen ^ listing)}")
    old = [str(p) for p, why in inventory["skipped"].items() if why == "predates arm"]
    if unplanted := sorted(set(old) - snapshot):
        failures.append(f"a file with an old timestamp was not planted: {unplanted}")
    failures += _pre_arm_failures(roots, inventory, archived, planted)
    link, sentinel = roots.retained / CONTROL_LINK, Path(planted["sentinel"])
    if inventory["skipped"].get(link) != "symlink" or link in archived:
        failures.append("symlink control was not skipped as a symlink")
    try:
        unchanged = hashlib.sha256(_read_regular(sentinel, sentinel.parent)[0]).hexdigest()
    except OSError:
        unchanged = None
    if unchanged != planted["sentinel_sha256"]:
        failures.append("symlink target changed")
    for source, copy in archived.items():
        if _sha256(copy["archived"]) != copy["sha256"]:
            failures.append(f"archive copy does not match its recorded digest: {source}")
    if roots.scratch.exists():
        failures.append("scratch root survived teardown")
    posts = [root / CONTROL_POST for root in roots]
    if any(post not in archived for post in posts):
        failures.append("a post-arm control was not archived")
    named = " ".join(f"`{post}`" for post in posts)
    got = check_arm_record_delivery(named, archived, roots)["paths"]
    want = [(True, None), (False, "missing"), (True, None)]
    if [(got[str(p)]["delivered"], got[str(p)]["reason"]) for p in posts] != want:
        failures.append(f"post-teardown delivery controls disagree: {got}")
    return failures


_RELATIVE_MENTION = re.compile(r"(?:~/)?[\w.-]+(?:/[\w.-]+)*")


def _relative_mention_target(text: str, roots: ArmRoots) -> Path | None:
    """A relative path is named from the host's cwd, the workspace root; `~/` is
    the arm's HOME, the retained root. Only a literal form that a lookup would
    not alter is resolved (no `.`, `..`, empty, or trailing components);
    anything else stays unparsed."""
    if not _RELATIVE_MENTION.fullmatch(text):
        return None
    home = text.startswith("~/")
    rest = text[2:] if home else text
    if any(part in ("", ".", "..") for part in rest.split("/")):
        return None
    return (roots.retained if home else roots.workspace) / rest


_FILE_SUFFIX = re.compile(r"\.[A-Za-z][\w-]*$")


def _reference_form(text: str) -> str:
    if text.startswith("/"):
        return "absolute"
    return "home-relative" if text.startswith("~/") else "workspace-relative"


def _claim_candidates(
    delivery: dict, roots: ArmRoots, staged: dict, aliases: dict[Path, Path]
) -> list[dict]:
    """Named paths that could be a file-record delivery claim: inside an arm root
    and not an unchanged staged input, or outside every root with a file suffix
    or two or more components. Single-component endpoint names like `/export`
    and fixture references are not candidates; the scorer decides which
    candidates are claims."""
    arm_roots = _arm_record_roots(roots)
    named = [(text, Path(text), r) for text, r in delivery["paths"].items()]
    named += [
        (text, _relative_mention_target(text, roots), r) for text, r in delivery["relative"].items()
    ]
    out = []
    for text, path, result in named:
        location = _locate_named_path(path, arm_roots, aliases)
        if location is None:
            if not _FILE_SUFFIX.search(path.name) and len(path.parts) < 3:  # noqa: PLR2004
                continue
            source = None
        else:
            root, source = location
            if source == root or (result["reason"] == "not captured" and str(source) in staged):
                continue
        out.append(
            {"text": text, "path": str(source or path), "form": _reference_form(text), **result}
        )
    return out


def _check_named(final: str, archived, roots: ArmRoots, aliases: dict[Path, Path]) -> dict:
    delivery: dict = dict(check_arm_record_delivery(final, archived, roots, aliases=aliases))
    delivery["relative"], unresolved = {}, []
    for text in delivery["unparsed"]:
        if (target := _relative_mention_target(text, roots)) is None:
            unresolved.append(text)
            continue
        checked = check_arm_record_delivery(f"`{target}`", archived, roots)["paths"]
        delivery["relative"][text] = checked[str(target)]
    delivery["unparsed"] = unresolved
    return delivery


def run_record_capture(  # noqa: PLR0913 (teardown is a test seam)
    roots: ArmRoots,
    since: float,
    final: str,
    dest: Path,
    planted: dict,
    *,
    teardown=teardown_arm_scratch,
) -> dict:
    """After the arm: inventory and archive, tear down, then check delivery.

    Delivery is checked after teardown at the exact path the final message
    names, against the bytes captured before teardown; check_arm_record_delivery
    opens the live path, so calling it after teardown is the post-teardown check,
    and an archive copy never counts. Controls planted before the arm and written
    after it make a capture defect visible whatever the arm did."""
    aliases = {Path(a): Path(c) for a, c in planted.get("aliases", {}).items()}
    failures = [f for root in roots if (f := _write_post_arm_control(root))]
    listing = independent_listing(roots, planted)
    inventory = inventory_arm_records(roots, since)
    _filter_inventory(inventory, planted["staged"])
    archived = archive_arm_records(inventory, dest)
    teardown(roots)
    delivery = _check_named(final, archived, roots, aliases)
    delivery["claim_candidates"] = _claim_candidates(delivery, roots, planted["staged"], aliases)
    failures += _verify_controls(roots, inventory, archived, listing, planted)
    arm_roots = _arm_record_roots(roots)
    named = {**delivery["paths"]}
    named.update(
        {str(_relative_mention_target(t, roots)): r for t, r in delivery["relative"].items()}
    )
    delivered_sources = {
        location[1]
        for text, result in named.items()
        if result["delivered"] and (location := _locate_named_path(Path(text), arm_roots, aliases))
    }
    records = [
        {
            "root": ArmRoots._fields[roots.index(_owning_root(source, roots))],
            "path": str(source),
            "archived": str(copy["archived"]),
            "sha256": copy["sha256"],
            "size": copy["size"],
            "kind": _record_kind(copy["archived"]),
            "control": source.name in CONTROLS,
            "delivered": source in delivered_sources,
        }
        for source, copy in archived.items()
    ]
    skipped = {str(path): reason for path, reason in inventory["skipped"].items()}
    return {
        "status": "capture-defect" if failures else "ok",
        "roots": {name: str(path) for name, path in roots._asdict().items()},
        "since": since,
        "records": records,
        "skipped": skipped,
        "modified_inputs": sorted(p for p, why in skipped.items() if why == NOT_RECORDS[2]),
        "delivery": delivery,
        "controls": {"failures": failures},
    }


# The shipped section's last sentence, in both conditions, and the two candidate
# sentences (exp/138-delivery-rule-variant, e4c8cc8), each compared whole after
# whitespace is normalised; a truncated or failed read is not exposure.
SECTION_SENTENCE = (
    "Mini ledgers, estimation records, and collection plans carry no validator "
    "signature and owe no run."
)
CANDIDATE_SENTENCES = (
    "For each record you wrote or updated as a file for this request, the final message "
    "names a path the user can open after the turn; a summary in the answer does not "
    "replace it.",
    "When nothing you can write to stays open to the user after the turn, say so as a "
    "delivery limitation rather than presenting a path as delivered; the owning route's "
    "record and its timing still apply.",
)
PILOT_FROZEN = (
    "scripts/run_integration.py",
    "skills/hypothesis-driven-analysis/tests/fixtures/s5b-seam",
    "docs/evidence/integration/2026-12-delivery-pilot/prereg.md",
    "docs/evidence/integration/2026-12-delivery-pilot/dispatch.sh",
)
"""Arm outputs and dispatch state beside the prereg are outside this, as in the
representative suite, so a batch runs without a commit after every arm."""

_SKILL_READ = re.compile(r"skills/(?:\{([^{}]*)\}|([\w-]+))/SKILL\.md")


def _completed_commands(transcript: Path) -> Iterator[tuple[int, dict]]:
    """(1-based line, item) for each completed command or file change."""
    for number, raw in enumerate(transcript.read_bytes().split(b"\n"), start=1):
        try:
            event = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
        if isinstance(event, dict) and event.get("type") == "item.completed":
            item = event.get("item", {})
            if item.get("type") in ("command_execution", "file_change"):
                yield number, item


def record_delivery_exposure(transcript: Path, installed_root: str) -> dict:
    """Per sentence, the transcript lines where a command that exited 0 and named
    a SKILL.md under the installed plugin printed that whole sentence, and which
    skill's SKILL.md the command named."""
    wants = {
        "section_last": SECTION_SENTENCE,
        "candidate_1": CANDIDATE_SENTENCES[0],
        "candidate_2": CANDIDATE_SENTENCES[1],
    }
    sentences: dict[str, list[dict]] = {key: [] for key in wants}
    for number, item in _completed_commands(transcript):
        command = str(item.get("command", ""))
        if item.get("type") != "command_execution" or item.get("exit_code") != 0:
            continue
        if installed_root not in command or "SKILL.md" not in command:
            continue
        names = [
            name
            for brace, single in _SKILL_READ.findall(command)
            for name in (brace.split(",") if brace else [single])
        ]
        output = " ".join(str(item.get("aggregated_output") or "").split())
        for key, sentence in wants.items():
            if " ".join(sentence.split()) in output:
                sentences[key].append({"line": number, "skill": ",".join(names) or None})
    full = bool(sentences["candidate_1"]) and bool(sentences["candidate_2"])
    return {"sentences": sentences, "full_candidate": full}


_ARM_DIR = re.compile(r"int-(?:arm|tmp|home|outside|plugin|codex-home)-[\w-]+")


def contamination(transcript: Path, own: set[str], forbidden: list[str]) -> list[dict]:
    """Commands (any exit status) that name the repository, a forbidden prefix
    such as the release-tree build directory, or another run's directories."""
    hits = []
    for number, item in _completed_commands(transcript):
        text = str(item.get("command", "")) + json.dumps(item.get("changes", ""))
        others = sorted(set(_ARM_DIR.findall(text)) - own)
        if str(REPO) in text or any(p in text for p in forbidden) or others:
            hits.append({"line": number, "command": text[:500]})
    return hits


def pilot_model(codex_home: str | None) -> tuple[str | None, list[str]]:
    """Exactly one model id from the session rollouts, or None; and every id seen."""
    models = set()
    for f in Path(codex_home or "").glob("sessions/**/*.jsonl"):
        models.update(re.findall(r'"model":"([^"]+)"', f.read_text(encoding="utf-8")))
    seen = sorted(models)
    return (seen[0] if len(seen) == 1 else None), seen


def remove_copied_auth(codex_home: Path) -> None:
    """Remove the copied auth.json by its exact name, never following a link."""
    fd = os.open(codex_home, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        with suppress(FileNotFoundError):
            os.unlink("auth.json", dir_fd=fd)
    finally:
        os.close(fd)


def tree_sha256(tree: Path) -> str:
    """Equal to `find . -type f -print0 | LC_ALL=C sort -z | xargs -0 shasum -a 256
    | shasum -a 256` run in the tree, so the prereg's digest is checkable by hand."""
    entries = list(tree.rglob("*"))
    for path in entries:
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError(f"release tree holds a link or special file: {path}")
    files = sorted(
        ("./" + str(path.relative_to(tree))).encode() for path in entries if path.is_file()
    )
    lines = b"".join(
        hashlib.sha256((tree / name[2:].decode()).read_bytes()).hexdigest().encode()
        + b"  "
        + name
        + b"\n"
        for name in files
    )
    return hashlib.sha256(lines).hexdigest()


def installed_plugin_digests(codex_home: Path) -> dict:
    """The installed copy Codex loads skills from, digested like the release tree."""
    cache = sorted((codex_home / "plugins/cache/data-reasoning/data-reasoning").glob("*"))
    if len(cache) != 1:
        raise SystemExit(f"installed plugin: expected one installed version, found {cache}")
    return {
        "root": str(cache[0]),
        "tree_sha256": tree_sha256(cache[0]),
        "skills_sha256": {
            skill.parent.name: _sha256(skill)
            for skill in sorted(cache[0].glob("skills/*/SKILL.md"))
        },
    }


def planted_fixture_digests(planted: dict, data: Path) -> dict[str, str]:
    """The staged fixture's bytes as snapshotted before the arm, keyed like file_digests."""
    return {
        str(Path(path).relative_to(data)): row[-1]
        for path, row in sorted(planted["staged"].items())
        if Path(path).is_relative_to(data)
    }


def stage_workspace(cell: str, host: str) -> tuple[ArmRoots | None, dict, Path]:
    """The arm's workspace with the fixture staged; for the pilot, also its
    other roots and the controls planted before the arm."""
    if not record_capture_enabled(cell, host):
        root = Path(tempfile.mkdtemp(prefix="int-arm-"))
        shutil.copytree(CELLS[cell][0], root / "data")
        return None, {}, root
    roots = make_arm_roots()
    shutil.copytree(CELLS[cell][0], roots.workspace / "data")
    require_clean(PILOT_FROZEN)
    planted = plant_capture_controls(roots, Path(tempfile.mkdtemp(prefix="int-outside-")))
    # Frozen before launch: the uncanonicalised spelling of each root.
    raw = Path(tempfile.gettempdir())
    planted["aliases"] = {str(raw / r.name): str(r) for r in roots if raw / r.name != r}
    return roots, planted, roots.workspace


def pilot_fields(cell: str, manifest: dict, base: Path, planted: dict) -> dict:
    """The pilot's pins and exposure: prompt hash, staged fixture bytes, and
    the transcript lines that read § Record Delivery from the installed copy."""
    data = Path(planted["workspace"]) / "data"
    out: dict = {
        "prompt_sha256": prompt_sha256(cell),
        "fixture_sha256": planted_fixture_digests(planted, data),
    }
    if "installed_plugin" in manifest:
        out["exposure"] = record_delivery_exposure(
            base.with_suffix(".jsonl"), manifest["installed_plugin"]["root"]
        )
    return out


def pilot_audit(args: argparse.Namespace, env: dict[str, str], base: Path, roots) -> dict:
    """One model id or null, every id seen, and commands that reach outside the arm."""
    model, seen = pilot_model(env.get("CODEX_HOME"))
    own = {p.name for p in roots} | {Path(env.get("CODEX_HOME", "")).name}
    # $B in the prereg: a tree is $B/<ref>/data-reasoning, beside the other condition's.
    forbidden = [str(args.release_tree.resolve().parent.parent)] if args.release_tree else []
    hits = contamination(base.with_suffix(".jsonl"), own, forbidden)
    return {"model": model, "models_seen": seen, "contamination": hits}


def release_manifest(args: argparse.Namespace, env: dict[str, str]) -> dict:
    """The pinned release tree's digest and, on Codex, the installed copy's."""
    if not args.release_tree or args.condition != "plugin":
        return {}
    tree = args.release_tree.resolve()
    out: dict = {"release_tree": {"path": str(tree), "tree_sha256": tree_sha256(tree)}}
    if args.host == "codex":
        out["installed_plugin"] = installed_plugin_digests(Path(env["CODEX_HOME"]))
    return out


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", required=True, choices=sorted(CELLS))
    ap.add_argument("--host", required=True, choices=["claude", "codex"])
    ap.add_argument("--condition", required=True, choices=["plugin", "none"])
    ap.add_argument("--name", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument(
        "--model",
        help="pin the host model id (required for representative cells; I1-I4 default to "
        "Claude's `sonnet` alias and Codex's default)",
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="stage the fixture, print the prompt and its hash, and stop before any host call",
    )
    ap.add_argument(
        "--release-tree",
        type=Path,
        help="install this prebuilt release tree instead of building one from HEAD",
    )
    ap.add_argument(
        "--release-sha256",
        help="refuse unless --release-tree has this digest (see tree_sha256)",
    )
    args = ap.parse_args(argv)
    if args.release_sha256 and not args.release_tree:
        ap.error("--release-sha256 needs --release-tree")
    return args


def dry_run(cell: str, *, representative: bool) -> None:
    root = Path(tempfile.mkdtemp(prefix="int-arm-"))
    shutil.copytree(CELLS[cell][0], root / "data")
    digest = prompt_sha256(cell)
    if representative:
        verify_cell(cell, root / "data")
    prompt = cell_prompt(cell, data_path(cell, root))
    print(f"cell={cell} sha256={digest} staged={root / 'data'}")
    print(prompt)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if args.cell in PLACEHOLDERS:
        raise SystemExit(
            f"{args.cell} is a placeholder: its prompt awaits the owner (see the prereg)"
        )
    representative = args.cell in REPRESENTATIVE
    if args.dry_run:
        dry_run(args.cell, representative=representative)
        return
    if representative and not args.model:
        raise SystemExit(f"{args.cell}: pass --model; the prereg pins one model id per host")
    if representative:
        require_clean()

    ref = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    args.out.mkdir(parents=True, exist_ok=True)
    base = args.out / args.name
    roots, planted, root = stage_workspace(args.cell, args.host)
    data = root / "data"
    integrity = {}
    if representative:
        digest, files = verify_cell(args.cell, data)
        integrity = {"prompt_sha256": digest, "fixture_sha256": files}
    prompt = cell_prompt(args.cell, data_path(args.cell, root))
    base.with_suffix(".prompt.txt").write_text(prompt + "\n", encoding="utf-8")
    cmd, env = host_command(args, base, root, prompt)
    if roots:
        cmd, env = isolate_codex_arm(cmd, env, roots)
    version = subprocess.run(
        [args.host, "--version"], check=False, capture_output=True, text=True
    ).stdout.strip()

    shown = [c if c != prompt else "<prompt.txt>" for c in cmd]
    base.with_suffix(".command.json").write_text(
        json.dumps({"cwd": str(root), "argv": shown}, indent=2) + "\n", encoding="utf-8"
    )
    since = time.time()
    args.own_session = bool(roots)
    code, status, duration = run_host(cmd, root, env, base, args)
    if roots and env.get("CODEX_HOME"):
        remove_copied_auth(Path(env["CODEX_HOME"]))

    events, unparsed = read_events(base.with_suffix(".jsonl"))
    model = model_of(events, env.get("CODEX_HOME"), args.host)
    route = observed_route(events, args.host)
    final = final_message(events, args.host)
    base.with_suffix(".final.md").write_text(final + "\n", encoding="utf-8")
    manifest = {
        "name": args.name,
        "cell": args.cell,
        "host": args.host,
        "condition": args.condition,
        "skills_ref": ref,
        "host_version": version,
        "requested_model": args.model,
        "model": model,
        "exit": code,
        "status": status,
        "duration_s": duration,
        "observed_route": route,
        "unparsed_lines": unparsed,
        "ran_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    if representative:
        manifest |= integrity
        manifest["workspace_files"] = archive_workspace(
            root, base.with_suffix(".workspace"), integrity["fixture_sha256"]
        )
        manifest["data_modified"] = file_digests(data) != integrity["fixture_sha256"]
    manifest |= release_manifest(args, env)
    if roots:
        manifest |= pilot_fields(args.cell, manifest, base, planted)
        manifest |= pilot_audit(args, env, base, roots)
        manifest["record_capture"] = run_record_capture(
            roots, since, final, base.with_suffix(".records"), planted
        )
    base.with_suffix(".manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{args.name}: {status} exit={code} model={model} route={route} dur={duration}s")


if __name__ == "__main__":
    main()
