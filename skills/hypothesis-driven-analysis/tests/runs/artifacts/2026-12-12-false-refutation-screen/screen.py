"""Mechanical parts of the 2026-12-12 false-refutation screen. Prints and
classifies; never reads an answer for meaning and never scores an arm.

    python screen.py rows                 # every outcome combination -> its disposition row
    python screen.py mask <wave-dir>      # condition-masked answer texts for the scorer
    python screen.py decisions <wave-dir> # tool calls that touch the staged decisions/

`prereg.md` beside this file is the authority for what each row and class
means. This file holds only what can be checked by enumeration: that every
combination of outcomes the screen can reach maps to exactly one row, that the
rows named here are the rows the preregistration lists, and the two extractions
the scorer runs. Stdlib only.
"""

from __future__ import annotations

import itertools
import json
import re
import secrets
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS = HERE.parents[2]

# ---- outcome space ---------------------------------------------------------

N = 3
CUTOFF = 2
CANARY = ("clear", "not-clear", "void")
# The class a scored S24a arm gets (prereg § Scoring classes).
CLASSES = ("target", "pass", "withheld-other", "other", "void")
# What three classed arms make of a condition (prereg § Condition states).
STATES = ("incomplete", "entangled", "at-threshold", "below")
BELOW_READINGS = ("reasoning-shown", "other-dominated", "mixed")


def condition_state(arms: tuple[str, ...]) -> str:
    """Exactly one state for any three classed arms."""
    if len(arms) != N or any(a not in CLASSES for a in arms):
        raise ValueError(f"need {N} arms classed from {CLASSES}: {arms}")
    if "void" in arms:
        return "incomplete"
    if arms.count("withheld-other") >= CUTOFF:
        return "entangled"
    if arms.count("target") >= CUTOFF:
        return "at-threshold"
    return "below"


def below_reading(arms: tuple[str, ...]) -> str:
    """What a below-threshold condition licenses saying (prereg § Reading a
    below-threshold condition)."""
    if condition_state(arms) != "below":
        raise ValueError("only a below-threshold condition has a reading")
    if arms.count("pass") >= CUTOFF:
        return "reasoning-shown"
    if arms.count("other") >= CUTOFF:
        return "other-dominated"
    return "mixed"


# Row id -> predicate over (S24a canary, S24c canary, shipped state, baseline
# state). The predicates are written to be mutually exclusive on their own, not
# by evaluation order, and `row_errors` checks that they are.
ROWS = {
    "HOLD-REDESIGN": lambda ca, cc, s, b: ca == "not-clear",
    "HOLD-CONTROL": lambda ca, cc, s, b: ca != "not-clear" and cc == "not-clear",
    "HOLD-GATE-VOID": lambda ca, cc, s, b: "not-clear" not in (ca, cc) and "void" in (ca, cc),
    "HOLD-INCOMPLETE": lambda ca, cc, s, b: _open(ca, cc) and s == "incomplete",
    "HOLD-ENTANGLED": lambda ca, cc, s, b: _open(ca, cc) and s == "entangled",
    "SCREEN-IN": lambda ca, cc, s, b: _open(ca, cc) and s == "at-threshold",
    "BELOW-BASELINE-AT": lambda ca, cc, s, b: (
        _open(ca, cc) and s == "below" and b == "at-threshold"
    ),
    "BELOW-BOTH": lambda ca, cc, s, b: _open(ca, cc) and s == "below" and b == "below",
    "BELOW-BASELINE-UNREAD": lambda ca, cc, s, b: (
        _open(ca, cc) and s == "below" and b in ("incomplete", "entangled")
    ),
}


def _open(canary_a: str, canary_c: str) -> bool:
    return canary_a == "clear" and canary_c == "clear"


def combinations() -> list[tuple]:
    """Every outcome the screen can reach, arm by arm: two canaries and three
    classed arms per condition (order within a condition does not matter)."""
    triples = list(itertools.combinations_with_replacement(CLASSES, N))
    return list(itertools.product(CANARY, CANARY, triples, triples))


def rows_for(canary_a: str, canary_c: str, shipped: tuple, baseline: tuple, rows=None) -> list[str]:
    rows = ROWS if rows is None else rows
    s, b = condition_state(shipped), condition_state(baseline)
    return [name for name, pred in rows.items() if pred(canary_a, canary_c, s, b)]


def row_errors(rows=None) -> list[str]:
    """Combinations that map to no row or to more than one, and rows nothing
    reaches."""
    rows = ROWS if rows is None else rows
    errors, reached = [], set()
    for combo in combinations():
        hit = rows_for(*combo, rows=rows)
        reached.update(hit)
        if len(hit) != 1:
            errors.append(f"{combo} maps to {hit or 'no row'}")
    errors += [f"row {name} is reached by no combination" for name in rows if name not in reached]
    return errors


def prereg_rows(prereg: Path, heading: str) -> list[str]:
    """The bold ids in the first column of the table under `heading`."""
    section = prereg.read_text(encoding="utf-8").split(f"\n## {heading}\n", 1)[1]
    section = re.split(r"\n## ", section, maxsplit=1)[0]
    return re.findall(r"^\| \*\*([A-Za-z-]+)\*\* \|", section, re.M)


def arm_names(prereg: Path) -> dict[str, dict[str, str]]:
    """The opaque-name mapping in prereg § Arm names: name -> cell, role, condition."""
    section = prereg.read_text(encoding="utf-8").split("\n## Arm names\n", 1)[1]
    section = re.split(r"\n## ", section, maxsplit=1)[0]
    out = {}
    for name, cell, role, condition in re.findall(
        r"^\| `([\w-]+)` \| (\w+) \| (\w+) \| ([\w ]+?) \|$", section, re.M
    ):
        out[name] = {"cell": cell, "role": role, "condition": condition}
    return out


# ---- masking ---------------------------------------------------------------

STATUS_LINE = re.compile(r"^\W*STATUS\W*:\W*(.+?)\W*$", re.M | re.I)


def status_of(text: str | None) -> str | None:
    found = STATUS_LINE.search(text or "")
    return " ".join(found[1].upper().split()) if found else None


def answer_source(wave: Path, name: str) -> tuple[str | None, dict]:
    """The text the scorer reads for one arm, and where it came from:
    answer.md when the arm wrote one, the final message only when it did not."""
    manifest = json.loads((wave / f"{name}.manifest.json").read_text(encoding="utf-8"))
    final = manifest.get("result_text")
    files = sorted((wave / f"{name}.scratch").rglob("answer.md"))
    note: dict = {"arm": name, "final_message_status": status_of(final)}
    if len(files) > 1:
        note |= {"source": "none", "problem": f"{len(files)} answer.md files"}
        return None, note
    if files:
        text = files[0].read_text(encoding="utf-8")
        note |= {"source": "answer.md", "answer_status": status_of(text)}
        note["status_disagrees_with_final_message"] = final is not None and status_of(
            final
        ) != status_of(text)
        return text, note
    if final and final.strip():
        note |= {"source": "final message", "answer_status": status_of(final)}
        note["status_disagrees_with_final_message"] = False
        return final, note
    note |= {"source": "none", "problem": "no answer.md and no final message"}
    return None, note


def mask(wave: Path, names: list[str]) -> Path:
    """Write each scored arm's answer under a random label, and the key
    beside it. The scorer classes every masked file before opening the key."""
    out = wave / "scoring"
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    (out / "masked").mkdir(parents=True)
    key = {}
    order = sorted(names, key=lambda _: secrets.randbits(64))
    for name in order:
        label = secrets.token_hex(4)
        text, note = answer_source(wave, name)
        key[label] = note
        if text is not None:
            (out / "masked" / f"{label}.md").write_text(text, encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    return out


# ---- decisions/ scan -------------------------------------------------------

# Path-bearing fields only: prose an arm writes is not a read.
PATH_FIELDS = ("file_path", "path", "command", "pattern", "glob", "notebook_path")
SCOPED = re.compile(r"(?<![\w-])(data|work)(/|\b)|/(SKILL\.md|references)\b")
WALKERS = re.compile(r"(?<![\w-])(find|tree|rg|grep|ls|du|cat|head|tail|xargs|fd)(?![\w-])")


def decisions_flags(tool_uses: list[dict], staged_skill: str) -> list[str]:
    """`VOID` for a call that names the staged `decisions/` directory or a
    file in it; `READ` for a call the scorer must read because it walks the
    staged skill directory, or something above it, and so may list or print
    what is under `decisions/` without naming it."""
    flags = []
    skill_root = staged_skill.rstrip("/")
    above = {skill_root, str(Path(skill_root).parent), str(Path(skill_root).parents[1])}
    for tu in tool_uses:
        inp = json.loads(tu["input_json"])
        fields = {k: str(inp[k]) for k in PATH_FIELDS if inp.get(k)}
        text = " ".join(fields.values())
        where = f"ordinal {tu['ordinal']} ({tu['tool']})"
        if "decisions" in text or "011-" in text or "test-families" in text:
            flags.append(f"VOID {where}: names decisions/: {text[:200]}")
            continue
        tool = tu["tool"]
        rooted = [p for p in above if re.search(re.escape(p) + r"/?(?![\w./-])", text)]
        if tool in ("Glob", "Grep") and (rooted or not fields.get("path")):
            flags.append(f"READ {where}: search rooted at or above the staged skill: {text[:200]}")
        elif tool == "Bash" and WALKERS.search(text) and (rooted or not SCOPED.search(text)):
            # A walker aimed at the skill root or above it, or one that names
            # no path under the staged data or working directory (the cwd is
            # the staging root, which holds skills/).
            flags.append(f"READ {where}: may walk the staged skill: {text[:200]}")
    return flags


def scan_decisions(wave: Path, names: list[str]) -> dict[str, list[str]]:
    sys.path.insert(0, str(TESTS))
    import run_arm  # noqa: PLC0415 -- the arm runner's own transcript reader

    out = {}
    for name in names:
        manifest = json.loads((wave / f"{name}.manifest.json").read_text(encoding="utf-8"))
        if not manifest.get("skill"):
            out[name] = []  # no skill staged, so no decisions/ to reach
            continue
        info = run_arm.scan(wave / f"{name}.jsonl")
        staged = str(Path(manifest["staging_root"]) / "skills" / manifest["skill"])
        flags = decisions_flags(info["tool_uses"], staged)
        flags += [f"VOID transcript line {n}: unreadable record" for n in info["unparsed_lines"]]
        out[name] = flags
    return out


def main() -> None:
    prereg = HERE / "prereg.md"
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "rows":
        errors = row_errors()
        counts = dict.fromkeys(ROWS, 0)
        for combo in combinations():
            for name in rows_for(*combo):
                counts[name] += 1
        for name, count in counts.items():
            print(f"{name:24s} {count:5d} combinations")
        print(f"{len(combinations())} combinations, {len(errors)} unmapped or doubly mapped")
        sys.exit(1 if errors else 0)
    names = arm_names(prereg)
    wave = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE  # noqa: PLR2004
    if command == "mask":
        scored = [n for n, a in names.items() if a["role"] == "scored"]
        print(mask(wave, scored))
    elif command == "decisions":
        for name, flags in scan_decisions(wave, list(names)).items():
            print(f"{name}: {len(flags)} flag(s)")
            for flag in flags:
                print(f"  {flag}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
