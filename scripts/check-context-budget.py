#!/usr/bin/env python3
"""Hold every shipped agent-read file at or under a recorded word ceiling.

Frontmatter descriptions stayed short because check-skill-frontmatter.py caps
them; the bodies had no ceiling, so they only grew. This hook makes growth a
diff-visible act: scripts/context-budget.toml records one ceiling per
agent-read file, and a file over its ceiling, or an agent-read file with no
ceiling at all, fails.

The ceiling is per file and covers references as well as SKILL.md bodies on
purpose. A body-only cap would pass an edit that moves prose into a reference
the same run still opens, and a new reference file would start uncounted.

Raising a ceiling is allowed and is the point of the file: edit the number, or
run --update, in the pull request that adds the words, where a reviewer sees
it. A fix that needs more words is never blocked, only made visible. Lowering
one after a cut (--update does both) is what keeps the saving.

Words are whitespace-separated tokens of the whole file, frontmatter included,
which is what `wc -w` reports and what docs/evidence-status.md § Context cost
quotes. It is an inventory of shipped text, not a measurement of what any one
run loads or of tokens.
"""

from __future__ import annotations

import argparse
import sys
import tomllib
from pathlib import Path

BUDGET = "scripts/context-budget.toml"
# Every shipped file an agent reads as instruction. A new skill, reference, or
# output style matches one of these and so owes a ceiling from its first commit.
# The reference and output-style globs recurse, because build-release-tree.py
# ships those directories whole and the prek hook triggers at any depth.
GLOBS = ("skills/*/SKILL.md", "skills/*/references/**/*.md", "output-styles/**/*.md")

FAIL_CODE = 1
FAULT_CODE = 2

HEADER = """\
# Word ceilings for shipped agent-read files; scripts/check-context-budget.py
# owns the rule and this file's format. A file may sit under its ceiling, never
# over it. Raise a number only in the pull request that adds the words, and
# lower it (`--update`) in the one that cuts them.
"""


def count_words(path: Path) -> int:
    return len(path.read_text(encoding="utf-8").split())


def agent_read_files(repo: Path) -> dict[str, int]:
    return {
        path.relative_to(repo).as_posix(): count_words(path)
        for pattern in GLOBS
        for path in sorted(repo.glob(pattern))
        if path.is_file()
    }


def read_budget(path: Path) -> dict[str, int]:
    with path.open("rb") as handle:
        table = tomllib.load(handle).get("max_words")
    if not isinstance(table, dict):
        raise ValueError(f"{path}: no [max_words] table")
    for name, ceiling in table.items():
        if isinstance(ceiling, bool) or not isinstance(ceiling, int) or ceiling < 0:
            raise ValueError(f"{path}: ceiling for {name} is not a non-negative integer")
    return table


def write_budget(path: Path, counts: dict[str, int]) -> None:
    lines = [HEADER, "[max_words]"]
    lines += [f'"{name}" = {words}' for name, words in sorted(counts.items())]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(repo: Path, update: bool) -> int:
    try:
        counts = agent_read_files(repo)
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return FAULT_CODE
    if not counts:
        # Zero files means the globs are wrong, not that the budget holds.
        print(f"ERROR: no agent-read files matched {GLOBS} under {repo}", file=sys.stderr)
        return FAULT_CODE
    budget_path = repo / BUDGET
    if update:
        write_budget(budget_path, counts)
        return 0
    try:
        budget = read_budget(budget_path)
    except (OSError, ValueError, tomllib.TOMLDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return FAULT_CODE

    failures = 0
    for name, words in counts.items():
        ceiling = budget.get(name)
        if ceiling is None:
            failures += 1
            print(
                f"UNBUDGETED: {name} ({words} words) has no ceiling in {BUDGET}.\n"
                f"  Add one in this change so the new file is counted from the start.",
                file=sys.stderr,
            )
        elif words > ceiling:
            failures += 1
            print(
                f"OVER BUDGET: {name} is {words} words, {words - ceiling} over its "
                f"ceiling of {ceiling}.\n"
                f"  Cut, compress, or move at least that much, or raise the ceiling in "
                f"{BUDGET} in this change and say why.",
                file=sys.stderr,
            )
    for name in sorted(set(budget) - set(counts)):
        failures += 1
        print(
            f"STALE: {BUDGET} has a ceiling for {name}, which no longer exists.\n"
            f"  Remove the entry; a moved file's words are counted where they landed.",
            file=sys.stderr,
        )
    return FAIL_CODE if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--update",
        action="store_true",
        help="rewrite every ceiling to the file's current word count",
    )
    args = parser.parse_args()
    return run(Path(__file__).resolve().parents[1], update=args.update)


if __name__ == "__main__":
    sys.exit(main())
