#!/usr/bin/env python3
"""Check the structure of preregs marked with the measurement-wave scaffold format."""

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROTOCOL = "skills/hypothesis-driven-analysis/tests/PROTOCOL.md"
PREREG_AUTHORITY = f"{PROTOCOL} step 1"
REACHABILITY_AUTHORITY = f"{PROTOCOL} § What owes a rerun"
MARKER = b"<!-- wave-prereg:v1 -->"
# Any spelling or wrapping of a scaffold blank, closed or not.
BLANK = re.compile(r"\[\[\s*fill\s*:(.*?)(?:\]\]|\Z)", re.I | re.S)
CONTENTLESS = {
    "",
    "-",
    "--",
    "\u2013",
    "\u2014",
    "?",
    "...",
    "tbd",
    "tba",
    "todo",
    "n/a",
    "na",
    "none",
}
REACHABLE = "Reachable without the change?"
ARM_HEADER = ["Cell", "Canary", "Baseline", "Pre", "Post", "Arms"]
PACKET_COLUMNS = ("Cell", "Fixture", "Prompt", "Prompt SHA-256")
ASSERTION_COLUMNS = ("Cell", "Assertion", "Expected outcome")
INTEGER = re.compile(r"[0-9]+")


def section_tables(text: str, heading: str) -> list[str]:
    sections = re.findall(rf"^## {heading}[ \t]*\n(.*?)(?=^#{{1,2}} |\Z)", text, re.M | re.S)
    return [
        table[0]
        for section in sections
        for table in re.finditer(r"^(?:\|[^\n]*\|[ \t]*(?:\n|\Z))+", section, re.M)
    ]


def parse_table(table: str) -> list[list[str]]:
    rows = [
        [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip()[1:-1])]
        for line in table.splitlines()
    ]
    if not rows[1:] or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in rows[1]):
        return []
    if any(len(row) != len(rows[0]) for row in rows):
        return []
    return [rows[0], *rows[2:]]


def section_table(text: str, heading: str) -> list[list[str]]:
    tables = section_tables(text, heading)
    return parse_table(tables[0]) if tables else []


def has_content(value: str) -> bool:
    return value.strip("*`_ \t").lower() not in CONTENTLESS


def disposition_errors(text: str) -> list[str]:
    table = section_table(text, "Dispositions")
    required = ("Outcome", "Disposition", REACHABLE)
    if not table or not all(column in table[0] for column in required):
        return ["missing dispositions table"]
    outcome, disposition, reachable = (table[0].index(column) for column in required)
    if not any(
        has_content(row[outcome])
        and has_content(row[disposition])
        and row[reachable].strip("*").lower() == "yes"
        for row in table[1:]
    ):
        return ["missing reachable-without-change disposition row"]
    return []


def populated_table_errors(text: str, heading: str, required: tuple[str, ...]) -> list[str]:
    table = section_table(text, heading)
    if not table or not all(column in table[0] for column in required):
        return [f"missing {heading.lower()} table"]
    columns = [table[0].index(column) for column in required]
    if not any(all(has_content(row[column]) for column in columns) for row in table[1:]):
        return [f"no populated {heading.lower()} row"]
    return []


def arm_errors(text: str) -> list[str]:
    tables = [parse_table(table) for table in section_tables(text, "Arms")]
    tables = [table for table in tables if table and table[0] == ARM_HEADER]
    if not tables:
        return ["missing arm table"]
    if any(table != tables[0] for table in tables[1:]):
        return ["more than one arm table, and they disagree"]
    rows = tables[0][1:]
    reserves = [row for row in rows if row[0].strip("*") == "Retry reserve"]
    reserve = None
    if len(reserves) == 1 and not any(reserves[0][1:-1]):
        reserve = re.fullmatch(r"up to ([0-9]+)", reserves[0][-1])
    totals = [row for row in rows if row[0].strip("*") == "Total"]
    total = totals[0][-1].strip("*") if len(totals) == 1 and not any(totals[0][1:-1]) else ""
    cells = [row for row in rows if row[0].strip("*") not in {"Total", "Retry reserve"}]
    errors = []
    names = [row[0].strip("*").split()[0] for row in cells if row[0].strip("*").split()]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        errors.append("duplicate arm row for " + ", ".join(duplicates))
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
    blanks = sorted({" ".join(blank.split()) or "(empty)" for blank in BLANK.findall(text)})
    return ["unfilled scaffold blanks: " + ", ".join(blanks)] if blanks else []


def check_prereg(path: Path) -> list[tuple[Path, str, str]]:
    data = path.read_bytes()
    if MARKER not in (line.strip() for line in data.splitlines()):
        return []
    text = data.decode("utf-8").replace("\r\n", "\n")
    errors = [
        (path, error, PREREG_AUTHORITY)
        for error in [
            *blank_errors(text),
            *populated_table_errors(text, "Packets", PACKET_COLUMNS),
            *populated_table_errors(text, "Assertions", ASSERTION_COLUMNS),
            *disposition_errors(text),
            *arm_errors(text),
        ]
    ]
    # The companion is checked whenever it exists, however the prereg links it.
    companion = path.with_name("reachability.md")
    if companion.is_file():
        errors.extend(
            (companion, error, REACHABILITY_AUTHORITY)
            for error in blank_errors(companion.read_text(encoding="utf-8"))
        )
    else:
        errors.append((path, "missing reachability.md", PREREG_AUTHORITY))
    return errors


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preregs", nargs="*", type=Path, metavar="prereg.md")
    args = parser.parse_args(argv)
    paths = args.preregs or sorted(REPO.glob("**/tests/runs/artifacts/**/prereg.md"))
    # A changed reachability.md is checked through the prereg beside it, if any.
    paths = dict.fromkeys(
        path.with_name("prereg.md") if path.name == "reachability.md" else path
        for path in paths
        if path.name != "reachability.md" or path.with_name("prereg.md").is_file()
    )
    failed = False
    for path in paths:
        try:
            errors = check_prereg(path)
        except (OSError, UnicodeError) as error:
            errors = [(path, str(error), PREREG_AUTHORITY)]
        for location, message, authority in errors:
            print(f"{location}: {message} ({authority})", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
