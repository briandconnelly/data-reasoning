#!/usr/bin/env python3
"""Check the structure of preregs marked with the measurement-wave scaffold format."""

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROTOCOL = "skills/hypothesis-driven-analysis/tests/PROTOCOL.md step 1"
MARKER = b"<!-- wave-prereg:v1 -->"
BLANK = re.compile(r"\[\[FILL:\s*([^\]\n]+)\]\]")
REACHABLE = "Reachable without the change?"
ARM_HEADER = ["Cell", "Canary", "Baseline", "Pre", "Post", "Arms"]
INTEGER = re.compile(r"[0-9]+")


def section_table(text: str, heading: str) -> list[list[str]]:
    section = re.search(rf"^## {heading}\n(.*?)(?=^#{{1,2}} |\Z)", text, re.M | re.S)
    if not section:
        return []
    table = re.search(r"^(?:\|[^\n]*\|[ \t]*(?:\n|\Z))+", section[1], re.M)
    if not table:
        return []
    rows = [
        [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip()[1:-1])]
        for line in table[0].splitlines()
    ]
    if not rows[1:] or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in rows[1]):
        return []
    if any(len(row) != len(rows[0]) for row in rows):
        return []
    return [rows[0], *rows[2:]]


def disposition_errors(text: str) -> list[str]:
    table = section_table(text, "Dispositions")
    required = ("Outcome", "Disposition", REACHABLE)
    if not table or not all(column in table[0] for column in required):
        return ["missing dispositions table"]
    outcome, disposition, reachable = (table[0].index(column) for column in required)
    if not any(
        row[outcome] and row[disposition] and row[reachable].strip("*").lower() == "yes"
        for row in table[1:]
    ):
        return ["missing reachable-without-change disposition row"]
    return []


def arm_errors(text: str) -> list[str]:
    table = section_table(text, "Arms")
    if not table or table[0] != ARM_HEADER:
        return ["missing arm table"]
    rows = table[1:]
    reserves = [row for row in rows if row[0].strip("*") == "Retry reserve"]
    reserve = None
    if len(reserves) == 1 and not any(reserves[0][1:-1]):
        reserve = re.fullmatch(r"up to ([0-9]+)", reserves[0][-1])
    totals = [row for row in rows if row[0].strip("*") == "Total"]
    total = totals[0][-1].strip("*") if len(totals) == 1 and not any(totals[0][1:-1]) else ""
    cells = [row for row in rows if row[0].strip("*") not in {"Total", "Retry reserve"}]
    errors = []
    if not reserve:
        errors.append("missing bounded retry reserve")
    if not cells or any(
        not row[0]
        or not all(INTEGER.fullmatch(count) for count in row[1:])
        or sum(map(int, row[1:-1])) != int(row[-1])
        for row in cells
    ):
        errors.append("missing or inconsistent arm row counts")
    if not INTEGER.fullmatch(total):
        errors.append("missing numeric arm total")
    elif not errors and int(total) != sum(int(row[-1]) for row in cells) + int(reserve[1]):
        errors.append("arm total does not equal the arm table sum")
    return errors


def blank_errors(text: str) -> list[str]:
    blanks = sorted(set(BLANK.findall(text)))
    return ["unfilled scaffold blanks: " + ", ".join(blanks)] if blanks else []


def check_prereg(path: Path) -> list[tuple[Path, str]]:
    data = path.read_bytes()
    if MARKER not in data.splitlines():
        return []
    text = data.decode("utf-8").replace("\r\n", "\n")
    errors = [
        (path, error)
        for error in [*blank_errors(text), *disposition_errors(text), *arm_errors(text)]
    ]
    if "](reachability.md)" in text:
        companion = path.with_name("reachability.md")
        if companion.is_file():
            errors.extend(
                (companion, error) for error in blank_errors(companion.read_text(encoding="utf-8"))
            )
        else:
            errors.append((path, "missing reachability.md"))
    return errors


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preregs", nargs="*", type=Path, metavar="prereg.md")
    args = parser.parse_args(argv)
    paths = args.preregs or sorted(REPO.glob("**/tests/runs/artifacts/**/prereg.md"))
    failed = False
    for path in paths:
        try:
            errors = check_prereg(path)
        except (OSError, UnicodeError) as error:
            errors = [(path, str(error))]
        for location, message in errors:
            print(f"{location}: {message} ({PROTOCOL})", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
