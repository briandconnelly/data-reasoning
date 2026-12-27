"""Run one representative Codex arm with skill descriptions restored to the prompt.

The prompt and fixtures are scripts/run_integration.py's, verified against the prereg's
hashes as usual. This wrapper changes three things, each stated in prereg.md beside it:

- the Codex argv gains `--disable omit_skill_descriptions`;
- the plugin is built from RUNTIME_REF, the revision the archived comparison arms
  installed, and not from HEAD, whose shipped docs/evidence-status.md describes R4's
  planted gap;
- before the arm, the same home, flag, model, and working directory are rendered with
  `codex debug prompt-input` (no model call), and the arm does not start unless each of
  the plugin's four skills is listed once, from the plugin's own root, with the
  description frozen at RUNTIME_REF.

Archived as `<name>.skills-listing.json`: the runtime revision, the four verified entries,
and the names of every other skill listed, without their descriptions or paths.
Usage: described.py <the same arguments as run_integration.py>
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "scripts"))
import run_integration as ri

HERE = "docs/evidence/integration/representative-v1/codex-descriptions"
OWN_PATHS = (f"{HERE}/described.py", f"{HERE}/prereg.md")
RUNTIME_REF = "accb87f0f5fa2327e3ab8858a4616372926da811"
FLAG = ["--disable", "omit_skill_descriptions"]
CELLS = ("R3", "R4")
SKILLS = (
    "causal-identification-review",
    "decision-analysis",
    "exploratory-data-analysis",
    "hypothesis-driven-analysis",
)
ENTRY = re.compile(r"^- (?P<name>[^\s:]+(?::[^\s:]+)?): (?P<body>.*)$", re.M)
LOCATION = re.compile(r"\s*\(file: (?P<path>[^()]*)\)$")
_original = ri.host_command


def _strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for value in node.values():
            yield from _strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from _strings(value)


def skills_block(rendered: str) -> str:
    """The <skills_instructions> block of a `codex debug prompt-input` render."""
    for text in _strings(json.loads(rendered)):
        found = re.search(r"<skills_instructions>.*?</skills_instructions>", text, re.S)
        if found:
            return found.group(0)
    raise SystemExit("the rendered prompt has no <skills_instructions> block")


def squash(text: str) -> str:
    """Whitespace-normalized text: runs of whitespace become one space, ends stripped."""
    return " ".join(text.split())


def entries(block: str) -> list[tuple[str, str, str]]:
    """(name, description, path) for each line of the block's available-skills list.

    The list ends at the next heading or at the block's closing tag, so a later section
    that happens to hold `- name: text` lines is not read as skills.
    """
    listed = block.split("### Available skills", 1)[-1]
    listed = re.split(r"^#{1,6} |</skills_instructions>", listed, maxsplit=1, flags=re.M)[0]
    out = []
    for found in ENTRY.finditer(listed):
        body = found.group("body")
        location = LOCATION.search(body)
        path = location.group("path") if location else ""
        description = body[: location.start()] if location else body
        out.append((found.group("name"), squash(description), path))
    return out


def plugin_root_alias(block: str, home: Path) -> str | None:
    """The alias (`r2`) of the skill root that is this arm's own install of the plugin.

    The root must sit under `home`, the arm's CODEX_HOME, so a second install of the
    plugin elsewhere on the machine cannot stand in for the one the arm was given.
    """
    cache = home.resolve() / "plugins" / "cache" / "data-reasoning" / "data-reasoning"
    for alias, root in re.findall(r"^- `(\w+)` = `([^`]+)`$", block, re.M):
        path = Path(root)
        if path.name == "skills" and path.parent.parent == cache:
            return alias
    return None


def check_listing(
    block: str, expected: dict[str, str], home: Path
) -> tuple[list[str], dict[str, str]]:
    """Problems with the plugin's four entries, and the entries that were verified."""
    alias = plugin_root_alias(block, home)
    listed = entries(block)
    problems, verified = [], {}
    if alias is None:
        problems.append("no skill root is the plugin's install under this arm's CODEX_HOME")
    for skill in SKILLS:
        name = f"data-reasoning:{skill}"
        mine = [(d, p) for n, d, p in listed if n == name]
        if len(mine) != 1:
            problems.append(f"{name}: listed {len(mine)} times, expected once")
            continue
        description, path = mine[0]
        if path != f"{alias}/{skill}/SKILL.md":
            problems.append(f"{name}: read from {path!r}, not the plugin's root")
        elif description != squash(expected[skill]):
            problems.append(f"{name}: description differs from the one frozen at RUNTIME_REF")
        else:
            verified[name] = description
    return problems, verified


def expected_descriptions() -> dict[str, str]:
    """Each skill's frozen description as committed at RUNTIME_REF."""
    return {
        skill: subprocess.run(
            [
                "git",
                "-C",
                str(ri.REPO),
                "show",
                f"{RUNTIME_REF}:scripts/frontmatter-descriptions/{skill}.txt",
            ],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        for skill in SKILLS
    }


def build_archived_release(dest: Path) -> None:
    """The runtime tree as RUNTIME_REF's own builder builds it from RUNTIME_REF's files."""
    archive = subprocess.run(
        ["git", "-C", str(ri.REPO), "archive", RUNTIME_REF], check=True, capture_output=True
    ).stdout
    with tempfile.TemporaryDirectory(prefix="int-runtime-src-") as source:
        subprocess.run(["tar", "-x", "-C", source], input=archive, check=True)
        builder = str(Path(source) / "scripts/build-release-tree.py")
        subprocess.run(["uv", "run", "-q", builder, str(dest)], check=True)


def _preflight(args, base, root, prompt, env) -> None:
    render = ["codex", "debug", "prompt-input", *FLAG]
    if args.model:
        render += ["-c", f'model="{args.model}"']
    rendered = subprocess.run(
        [*render, prompt], cwd=root, env=env, check=True, capture_output=True, text=True
    ).stdout
    block = skills_block(rendered)
    problems, verified = check_listing(block, expected_descriptions(), Path(env["CODEX_HOME"]))
    others = sorted(n for n, _, _ in entries(block) if n not in verified)
    record = {
        "runtime_ref": RUNTIME_REF,
        "flag": FLAG,
        "verified": verified,
        "other_skills_listed": others,
        "problems": problems,
    }
    base.with_suffix(".skills-listing.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8"
    )
    if problems:
        raise SystemExit("description preflight failed: " + "; ".join(problems))


def guard(args) -> None:
    """Refuse anything but a Codex plugin arm of R3 or R4 run from committed sources."""
    if args.host != "codex" or args.condition != "plugin" or args.cell not in CELLS:
        raise SystemExit("described.py runs Codex plugin arms of R3 and R4 only")
    ri.require_clean(OWN_PATHS)


def _described(args, base, root, prompt):
    guard(args)
    cmd, env = _original(args, base, root, prompt)
    try:
        _preflight(args, base, root, prompt, env)
    except BaseException:
        # The harness copied the Codex credential file into this home (#164), and a
        # failed preflight never hands the home back to anyone who could delete it.
        shutil.rmtree(env["CODEX_HOME"], ignore_errors=True)
        raise
    at = cmd.index("exec") + 1
    return [*cmd[:at], *FLAG, *cmd[at:]], env


ri.host_command = _described
ri.build_release = build_archived_release

if __name__ == "__main__":
    # Checked here as well as in _described, so a refused run writes no archive file.
    guard(ri.parse_args())
    ri.main()
