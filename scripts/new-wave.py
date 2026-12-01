#!/usr/bin/env python3
"""Create a measurement-wave scaffold from a skill's scenario catalog."""

import argparse
import hashlib
import os
import re
import shlex
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RUNNER = Path("skills/hypothesis-driven-analysis/tests/run_arm.py")
PROTOCOL = RUNNER.with_name("PROTOCOL.md")
MARKER = "<!-- wave-prereg:v1 -->"
CELL_ID = r"(?:DA-S|CS|S|T|B|E)[0-9]+[a-z]?"
HEADING = re.compile(
    rf"^(#{{2,3}}) (?:Scenario (\d+[a-z]?)|({CELL_ID}))(?=[: (\u2014\u2013])", re.M
)
PROMPT = re.compile(r"^\*\*Prompt(?: \([^\n]*?\))?:?\*\*(?P<tail>[^\n]*)$", re.M)
FIXTURE = re.compile(r"^\*?\*?Fixture[: (][^\n]*", re.M)
CODE_SPAN = re.compile(r"`([^`\n]+)`")


@dataclass
class Packet:
    cell: str
    fixture: Path
    prompt: Path
    prompt_bytes: bytes


def catalog(text: str) -> dict[str, str]:
    matches = list(HEADING.finditer(text))
    cells = {}
    for heading in matches:
        cell = heading[3] or f"S{heading[2]}"
        body = text[heading.end() :]
        # Stop at the next section of the same or a higher level.
        boundary = re.search(rf"^#{{1,{len(heading[1])}}} ", body, re.M)
        cells[cell.upper()] = body[: boundary.start()] if boundary else body
    return cells


def existing(root: Path, path: Path) -> bool:
    return path.resolve().is_relative_to(root) and path.exists()


def fixture_path(tests: Path, section: str, prompt: str) -> Path | None:
    fixtures = tests / "fixtures"
    declaration = FIXTURE.search(section)
    if declaration:
        for value in CODE_SPAN.findall(declaration[0]):
            name = value.removeprefix("tests/").removeprefix("fixtures/")
            path = fixtures / name
            if existing(fixtures, path) and path != fixtures:
                return path
    # An inline file reference can identify the packet's directory.
    names = set(re.findall(r"(?:tests/)?fixtures/([\w.-]+(?:/[\w.-]+)*)", prompt))
    paths = [fixtures / name for name in sorted(names)]
    if paths and all(existing(fixtures, path) for path in paths):
        parents = [path if path.is_dir() else path.parent for path in paths]
        packet = Path(os.path.commonpath(parents))
        if packet != fixtures:
            return packet
    return None


def prompt_file(tests: Path, cell: str, declaration: str) -> Path | None:
    reference = re.search(
        r"\*\*\s*`(?:tests/)?((?:fixtures|runs/artifacts)/[^`]+\.txt)`", declaration
    )
    if reference:
        path = tests / reference[1]
        if not existing(tests, path) or not path.is_file():
            raise ValueError(f"prompt file is missing for {cell}: {path.relative_to(REPO)}")
        return path
    name = f"{cell.lower()}.txt"
    candidates = [
        path
        for pattern in (f"fixtures/**/{name}", f"runs/artifacts/*/prompts/{name}")
        for path in tests.glob(pattern)
        if existing(tests, path) and path.is_file()
    ]
    return candidates[0] if len(candidates) == 1 else None


def inline_prompt(section: str, declaration: re.Match[str]) -> str | None:
    tail = section[declaration.start("tail") :]
    quoted = re.match(r'[ \t]*"(.+?)"(?=[ \t]*(?:\n|$))', tail, re.S)
    block = re.match(r"\n\n((?:>[^\n]*\n?)+)", section[declaration.end() :])
    if quoted:
        return quoted[1]
    if block:
        return "\n".join(line.removeprefix(">").removeprefix(" ") for line in block[1].splitlines())
    return None


def stage_inline_prompt(prompt: str, fixture: Path, tests: Path) -> bytes:
    fixture_reference = fixture.relative_to(tests).as_posix()
    prompt = re.sub(
        rf"(?<![\w/.-])(?:tests/)?{re.escape(fixture_reference)}(?![\w.-])",
        "{FIXTURE_PATH}",
        prompt,
    )
    return (prompt + "\n").encode("utf-8")


def find_packet(tests: Path, wave: Path, cell: str, section: str) -> Packet:
    declaration = PROMPT.search(section)
    inline = inline_prompt(section, declaration) if declaration else None
    try:
        prompt = prompt_file(tests, cell, declaration[0] if declaration else "")
        fixture = fixture_path(tests, section, inline or (declaration[0] if declaration else ""))
        if fixture is None:
            raise ValueError("no existing fixture identified in scenarios.md")
        if prompt is not None:
            return Packet(cell, fixture, prompt, prompt.read_bytes())
        if inline is None:
            raise ValueError("no unambiguous standalone or inline prompt")
        data = stage_inline_prompt(inline, fixture, tests)
    except ValueError as error:
        raise ValueError(f"cannot resolve cell {cell}: {error}") from error
    return Packet(cell, fixture, wave / "prompts" / f"{cell.lower()}.txt", data)


def table(headers: tuple[str, ...], rows: list[tuple]) -> str:
    return "\n".join(
        "| " + " | ".join(map(str, row)) + " |" for row in [headers, ("---",) * len(headers), *rows]
    )


def arm_command(args: argparse.Namespace, packet: Packet, wave: Path, name: str, kind: str) -> str:
    command = [
        "python3",
        str(RUNNER),
        "--name",
        name,
        "--prompt-file",
        str(packet.prompt.relative_to(REPO)),
        "--fixture",
        str(packet.fixture.relative_to(REPO)),
        "--out",
        str(wave.relative_to(REPO)),
        "--model",
        args.model,
    ]
    if kind != "baseline":
        command.extend(["--skill", args.skill])
        ref = args.pre_ref if kind == "pre" else args.post_ref
        if ref:
            command.extend(["--skill-ref", ref])
    return shlex.join(command)


def arms(args: argparse.Namespace, packets: list[Packet], wave: Path) -> str:
    rows = []
    canaries = []
    scored = []
    total = args.retry_reserve
    for packet in packets:
        control = packet.cell in args.controls
        runs = 1 if control else args.repetitions
        baseline = int(args.baseline and not control)
        subtotal = 1 + baseline + 2 * runs
        total += subtotal
        cell = f"{packet.cell} control" if control else packet.cell
        rows.append((cell, 1, baseline, runs, runs, subtotal))
        label = packet.cell.lower()
        canaries.append(arm_command(args, packet, wave, f"canary-{label}-post", "post"))
        for kind, count in (("baseline", baseline), ("pre", runs), ("post", runs)):
            for n in range(1, count + 1):
                name = f"{label}-{kind}-{n}" if count > 1 else f"{label}-{kind}"
                scored.append(arm_command(args, packet, wave, name, kind))
    rows.extend(
        [
            ("Retry reserve", "", "", "", "", f"up to {args.retry_reserve}"),
            ("**Total**", "", "", "", "", f"**{total}**"),
        ]
    )
    return "\n\n".join(
        [
            table(("Cell", "Canary", "Baseline", "Pre", "Post", "Arms"), rows),
            "Commands use repository-root paths.",
            "### Canary commands",
            "\n".join(["```sh", *canaries, "```"]),
            "### Scored arm commands",
            "\n".join(["```sh", *scored, "```"]),
        ]
    )


def render_prereg(args: argparse.Namespace, packets: list[Packet], wave: Path) -> str:
    protocol = os.path.relpath(REPO / PROTOCOL, wave)
    rows = [
        (
            packet.cell,
            f"`{packet.fixture.relative_to(REPO)}`",
            f"`{packet.prompt.relative_to(REPO)}`",
            f"`{hashlib.sha256(packet.prompt_bytes).hexdigest()}`",
            "[[FILL: packet contents and rule]]",
        )
        for packet in packets
    ]
    packets_table = table(("Cell", "Fixture", "Prompt", "Prompt SHA-256", "Packet and rule"), rows)
    assertions = table(
        ("Cell", "Assertion", "Expected outcome"),
        [(p.cell, "[[FILL: assertion]]", "[[FILL: expected outcome]]") for p in packets],
    )
    neutralization = table(
        ("Cell", "Other rule", "Neutralization"),
        [(p.cell, "[[FILL: other rules]]", "[[FILL: neutralization]]") for p in packets],
    )
    canaries = table(
        ("Cell", "Rationale criterion"), [(p.cell, "[[FILL: canary criterion]]") for p in packets]
    )
    dispositions = table(
        ("Outcome", "Disposition", "Reachable without the change?"),
        [("[[FILL: outcome]]", "[[FILL: disposition]]", "[[FILL: yes or no]]")],
    )
    return f"""\
{MARKER}
# Preregistration for {args.date_slug}

[PROTOCOL.md step 1]({protocol}#the-order) and [reachability](reachability.md)

## Estimand

[[FILL: estimand]]

## Step 0

[[FILL: failure evidence]]

## Packets

{packets_table}

## Assertions

{assertions}

## Step 2 neutralization

[PROTOCOL.md step 2]({protocol}#the-order)

{neutralization}

## Arms

{arms(args, packets, wave)}

## Canaries

{canaries}

## Dispositions

{dispositions}
"""


def render_reachability(args: argparse.Namespace, cells: dict[str, str], wave: Path) -> str:
    roles = dict.fromkeys(args.cells, "cell") | dict.fromkeys(args.controls, "control")
    edits = table(("Edit", "Location"), [("[[FILL: edit]]", "[[FILL: location]]")])
    reachability = table(
        ("Cell", "Wave role", "Decision point", "Edits reached", "Owes a rerun?"),
        [
            (
                cell,
                roles.get(cell, "unselected"),
                "[[FILL: decision point]]",
                "[[FILL: edits reached]]",
                "[[FILL: reachability verdict]]",
            )
            for cell in cells
        ],
    )
    protocol = os.path.relpath(REPO / PROTOCOL, wave)
    return f"""\
# Reachability for {args.date_slug}

[PROTOCOL.md]({protocol}#what-owes-a-rerun) and [preregistration](prereg.md)

## Edits

{edits}

## Cell by cell

{reachability}
"""


def create_wave(args: argparse.Namespace) -> Path:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.skill):
        raise ValueError(f"unknown skill: {args.skill}")
    tests = REPO / "skills" / args.skill / "tests"
    scenarios = tests / "scenarios.md"
    if not existing(tests, scenarios) or not scenarios.is_file():
        raise ValueError(f"unknown skill or missing scenarios.md: {args.skill}")
    if not re.fullmatch(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", args.date_slug):
        raise ValueError("date-slug must use lowercase letters, digits, hyphens or underscores")
    wave = tests / "runs" / "artifacts" / args.date_slug
    if wave.exists() or wave.is_symlink():
        raise ValueError(f"refusing to overwrite {wave.relative_to(REPO)}")
    if wave.resolve() != wave:
        raise ValueError(f"wave path contains a symlink: {wave.relative_to(REPO)}")

    cells = catalog(scenarios.read_text(encoding="utf-8"))
    selected = args.cells + args.controls
    if len(set(selected)) != len(selected):
        raise ValueError("each cell or control may be selected only once")
    packets = []
    for cell in selected:
        if cell not in cells:
            raise ValueError(f"unknown cell {cell} for {args.skill}: {scenarios.relative_to(REPO)}")
        packets.append(find_packet(tests, wave, cell, cells[cell]))
    prompts = {p.prompt: p.prompt_bytes for p in packets if p.prompt.is_relative_to(wave)}
    documents = {
        wave / "prereg.md": render_prereg(args, packets, wave).encode("utf-8"),
        wave / "reachability.md": render_reachability(args, cells, wave).encode("utf-8"),
    }
    with ExitStack() as rollback:
        wave.mkdir(parents=True)
        rollback.callback(wave.rmdir)
        if prompts:
            prompt_dir = wave / "prompts"
            prompt_dir.mkdir()
            rollback.callback(prompt_dir.rmdir)
        for path, data in (prompts | documents).items():
            with path.open("xb") as file:
                rollback.callback(path.unlink)
                file.write(data)
        rollback.pop_all()
    return wave


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill")
    parser.add_argument("date_slug", metavar="date-slug")
    parser.add_argument("--cells", nargs="+", type=str.upper, required=True)
    parser.add_argument("--controls", nargs="*", type=str.upper, default=[])
    parser.add_argument("--pre-ref", required=True)
    parser.add_argument(
        "--retry-reserve", required=True, type=int, help="maximum wave-wide retries"
    )
    parser.add_argument(
        "--post-ref", help="git ref for post arms and canaries (default: working tree)"
    )
    parser.add_argument(
        "--repetitions", type=int, default=3, help="pre and post arms per primary cell"
    )
    parser.add_argument("--baseline", action="store_true", help="add one baseline per primary cell")
    parser.add_argument("--model", default="sonnet")
    args = parser.parse_args()
    if args.retry_reserve < 0 or args.repetitions < 1:
        parser.error("--retry-reserve must be nonnegative and --repetitions must be positive")
    try:
        wave = create_wave(args)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(wave.relative_to(REPO))


if __name__ == "__main__":
    main()
