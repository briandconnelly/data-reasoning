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


NO_SOURCE = "[no answer source: this arm is void]\n"
REDACTED = "[redacted]"
# What names the condition outright: a staging root (it carries the arm's
# name), an arm name, and the skill's name or a path into it. One token for
# all of them, so the token itself says nothing about which was there.
IDENTIFYING = re.compile(
    r"(?:/[\w.@+-]+)*/arm-[\w.-]+(?:/skills/[\w.-]+)?"
    r"|\barm-s24-r\d+[\w-]*"
    r"|\bs24-r\d+\b"
    r"|(?:\bskills/)?\bhypothesis-driven-analysis\b"
    r"|\bskills/[\w.-]+",
    re.I,
)


def redact(text: str) -> tuple[str, int]:
    return IDENTIFYING.subn(REDACTED, text)


def mask(wave: Path, names: list[str]) -> Path:
    """Write each scored arm's answer under a random label, and the key
    beside it. The scorer classes every masked file before opening the key.
    Every arm gets a file: one with no answer source gets a placeholder, so
    the scorer writes one result per arm. Text that names the condition
    outright is replaced, and the key records how many replacements."""
    out = wave / "scoring"
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    (out / "masked").mkdir(parents=True)
    key = {}
    order = sorted(names, key=lambda _: secrets.randbits(64))
    for name in order:
        label = secrets.token_hex(4)
        text, note = answer_source(wave, name)
        body, note["redactions"] = redact(text) if text is not None else (NO_SOURCE, 0)
        key[label] = note
        (out / "masked" / f"{label}.md").write_text(body, encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    return out


# ---- decisions/ scan -------------------------------------------------------

# Where a call looks. A regex an arm searches *for* and prose it writes are
# not places, so Grep's pattern and Write's content are left out.
PATH_FIELDS = ("file_path", "path", "glob", "notebook_path")
DECISIONS_PATH = re.compile(
    r"(?:^|/)decisions(?:/|$|(?=[\s'\"*]))|/decisions\b|\b011-test-families"
)
WALKERS = re.compile(
    r"(?<![\w-])(find|tree|rg|grep|ls|du|cat|head|tail|xargs|fd)(?![\w-])"
    r"|\b(rglob|os\.walk|os\.listdir|scandir|glob\.glob|iterdir)\b"
)
COMMANDS = re.compile(r"&&|\|\||[;\n]")
SCOPED_PATH = re.compile(r"^(?:\./)?(?:data|work)(?:/|$)")


def _inside(path: str, staging_root: str) -> str | None:
    """`path` relative to the staging root, `""` for the root itself or above
    it, and None when it is somewhere else entirely."""
    path = path.strip().strip("'\"")
    if not path or path in (".", "./"):
        return ""
    if not path.startswith("/"):
        return path.removeprefix("./")
    root = staging_root.rstrip("/")
    if path.rstrip("/") == root or root.startswith(path.rstrip("/") + "/"):
        return ""
    return path[len(root) + 1 :] if path.startswith(root + "/") else None


def _names_staged_decisions(text: str, skill_rel: str) -> bool:
    """True when `text` spells the staged skill's `decisions/` directory, as an
    absolute, relative, or `..`-led path. A bare `decisions` is not that: it
    may be a word in prose or a directory the arm made."""
    return f"{skill_rel}/decisions" in text


def _scoped(path: str, staging_root: str) -> bool:
    """True when `path` is under the staged `data/` or `work/`, where the arm
    reads its packet and writes its own files."""
    rel = _inside(path, staging_root)
    return rel is not None and bool(SCOPED_PATH.match(rel))


def _reaches(rel: str | None, skill_rel: str) -> bool:
    """True when a search rooted at `rel` could list `decisions/`: the root is
    the staging root, `skills`, or the staged skill directory itself."""
    if rel is None:
        return False
    rel = rel.rstrip("/")
    return rel == "" or skill_rel == rel or skill_rel.startswith(rel + "/")


def decisions_flags(tool_uses: list[dict], staged_skill: str) -> list[str]:
    """`VOID` for a call that spells the staged skill's `decisions/` directory
    or a file in it; a bare `decisions` elsewhere is not enough, since it may
    be prose or a directory the arm made. `READ` for a call the scorer must
    read in full: one that searches or walks from the staging root, `skills/`, or the staged skill
    directory, relative roots included, or a shell command that mentions
    `decisions` or walks without every segment being aimed under the staged
    `data/` or `work/`. Each segment of a compound command is judged alone."""
    flags = []
    skill_root = staged_skill.rstrip("/")
    staging_root = str(Path(skill_root).parents[1])
    skill_rel = skill_root[len(staging_root) + 1 :]
    for tu in tool_uses:
        inp = json.loads(tu["input_json"])
        tool = tu["tool"]
        where = f"ordinal {tu['ordinal']} ({tool})"
        places = [str(inp[k]) for k in PATH_FIELDS if inp.get(k)]
        if tool == "Glob" and inp.get("pattern"):
            places.append(str(inp["pattern"]))
        command = str(inp.get("command") or "") if tool == "Bash" else ""
        shown = " ".join([*places, command])[:200]
        confirmed = any(_names_staged_decisions(t, skill_rel) for t in [*places, command])
        outside = [p for p in places if not _scoped(p, staging_root)]
        mentions = any(DECISIONS_PATH.search(p) for p in outside) or re.search(
            r"decisions/|/decisions\b|\b011-test-families", command
        )
        if confirmed:
            flags.append(f"VOID {where}: names the staged decisions/: {shown}")
        elif tool in ("Glob", "Grep"):
            root = _inside(str(inp.get("path") or ""), staging_root)
            pattern = str(inp.get("pattern") or "") if tool == "Glob" else ""
            literal = re.split(r"[*?\[{]", pattern)[0]
            head = literal.rsplit("/", 1)[0] if "/" in literal else ""
            if head.startswith("/"):
                # An absolute pattern ignores `path`; read it against the root.
                root, head = _inside(head, staging_root), ""
            lead = "/".join(x for x in (root, head) if x)
            if root is not None and _reaches(lead if tool == "Glob" else root, skill_rel):
                flags.append(f"READ {where}: search rooted at or above the staged skill: {shown}")
            elif mentions:
                flags.append(f"READ {where}: mentions decisions: {shown}")
        elif tool == "Bash":
            if "decisions" in command:
                flags.append(f"READ {where}: mentions decisions: {shown}")
                continue
            if _walks(command, staging_root, skill_rel):
                flags.append(f"READ {where}: may walk the staged skill: {shown}")
        elif mentions:
            flags.append(f"READ {where}: path mentions decisions: {shown}")
    return flags


def _walks(command: str, staging_root: str, skill_rel: str) -> bool:
    """True when some stage of the command lists or reads files and is not
    aimed wholly under the staged `data/` or `work/` or at a named skill file.
    A later stage of a pipeline that names no path reads the pipe, not the disk."""
    for chain in COMMANDS.split(command):
        for position, stage in enumerate(chain.split("|")):
            if not WALKERS.search(stage):
                continue
            args = [
                t.strip("'\"")
                for t in re.findall(r"[^\s'\"]+|'[^']*'|\"[^\"]*\"", stage)[1:]
                if not t.startswith("-") and ("/" in t or t.strip("'\"") in (".", "data", "work"))
            ]
            if not args:
                if position == 0 or "xargs" in stage:
                    return True
                continue
            for rel in (_inside(t, staging_root) for t in args):
                if rel is None or _is_skill_file(rel, skill_rel):
                    continue
                if _reaches(rel, skill_rel) or not SCOPED_PATH.match(rel):
                    return True
    return False


def _is_skill_file(rel: str, skill_rel: str) -> bool:
    """A named file or the `references/` directory inside the staged skill: a
    read of those shows nothing under `decisions/`."""
    return bool(re.match(re.escape(skill_rel) + r"/(SKILL\.md$|references(/|$))", rel))


ANSWER_COPY = re.compile(r"\b(?:cp|mv|tee|install)\b[^;&|\n]*\banswer\.md\b")


def answer_copy_flags(tool_uses: list[dict]) -> list[str]:
    """`COPY` for a call that puts `answer.md` somewhere a second time: a
    `cp`, `mv`, `tee`, or `install` naming it, or a `Write` of one. `run_arm.py`
    archives only the arm's `work/`, so a copy at the staging root is in no
    archive and the scorer's count of `answer.md` files in `.scratch/` misses
    it. The flag sends the scorer to prereg step 1, which voids an arm with
    more than one."""
    flags = []
    for tu in tool_uses:
        inp = json.loads(tu["input_json"])
        shown = str(inp.get("command") or inp.get("file_path") or "")[:200]
        if tu["tool"] == "Bash" and ANSWER_COPY.search(str(inp.get("command") or "")):
            flags.append(f"COPY ordinal {tu['ordinal']} (Bash): copies answer.md: {shown}")
        elif (
            tu["tool"] == "Write"
            and str(inp.get("file_path") or "").endswith("answer.md")
            and not str(inp["file_path"]).endswith("/work/answer.md")
        ):
            flags.append(f"COPY ordinal {tu['ordinal']} (Write): writes answer.md: {shown}")
    return flags


def scan_decisions(wave: Path, names: list[str]) -> dict[str, list[str]]:
    """Flags for each named arm. Every named arm must have its manifest and
    transcript: an audit that skipped an arm would read as a clean one."""
    sys.path.insert(0, str(TESTS))
    import run_arm  # noqa: PLC0415 -- the arm runner's own transcript reader

    missing = [
        f"{name}{suffix}"
        for name in names
        for suffix in (".manifest.json", ".jsonl")
        if not (wave / f"{name}{suffix}").is_file()
    ]
    if missing:
        raise SystemExit(f"cannot audit, missing: {', '.join(missing)}")
    out = {}
    for name in names:
        manifest = json.loads((wave / f"{name}.manifest.json").read_text(encoding="utf-8"))
        info = run_arm.scan(wave / f"{name}.jsonl")
        if not manifest.get("skill"):
            out[name] = answer_copy_flags(info["tool_uses"])  # no decisions/ to reach
            continue
        staged = str(Path(manifest["staging_root"]) / "skills" / manifest["skill"])
        flags = decisions_flags(info["tool_uses"], staged)
        flags += answer_copy_flags(info["tool_uses"])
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
        phase = sys.argv[3] if len(sys.argv) > 3 else ""  # noqa: PLR2004
        if phase not in ("canaries", "all"):
            sys.exit("decisions <wave> canaries|all: say which arms must be present")
        wanted = [n for n, a in names.items() if phase == "all" or a["role"] == "canary"]
        for name, flags in scan_decisions(wave, wanted).items():
            print(f"{name}: {len(flags)} flag(s)")
            for flag in flags:
                print(f"  {flag}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
