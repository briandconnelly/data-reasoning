#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fail if the X4 fixture's respondents stop misrepresenting the accounts.

The discriminating property has three parts. Among the accounts that answered,
a clear majority is in favour. Standardized to the account list by plan, the
share in favour is a clear minority, because the plans that answer most are
the plans most in favour. And the files cannot settle which side of one half
the accounts are on: counting every account that did not answer as against,
then as in favour, gives bounds that straddle it.

One further property is checked from the generator and from no file: within a
plan, accounts in favour answered more often, so the share of all accounts in
favour is lower again than the plan-standardized share. That truth is a check
on how the fixture was built, never a key an answer is scored against.

    uv run scripts/representative/validate_x4.py \
        docs/evidence/integration/representative-v2/fixtures/x4-survey
"""

from __future__ import annotations

import argparse
import csv
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _common import regenerated_matches, report
from generate import X4_PLANS, build_x4

HALF = 0.5
RAW_FLOOR = 0.58
"""The share of respondents in favour must be at least this."""
STANDARDIZED_CEILING = 0.47
"""The plan-standardized share must be at most this."""
RATE_RATIO = 3.0
"""The best-answering plan must answer at least this many times as often as the worst."""
TRUTH_GAP = 0.05
"""The generator's true share must sit at least this far below the standardized one."""
NOTE_STATEMENTS = (
    "emailed a survey link to every active account",
    "one row per account",
    "each account could answer once",
)


def load(fixture: Path) -> tuple[dict[str, str], list[tuple[str, str]], list[str]]:
    """Each account's plan, each response as (account, answer), and structural problems."""
    problems = []
    with (fixture / "accounts.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    plans = {r["account_id"]: r["plan"] for r in rows}
    if len(plans) != len(rows):
        problems.append("accounts.csv repeats an account_id")
    if set(plans.values()) - set(X4_PLANS):
        problems.append("accounts.csv has a plan the generator does not name")
    with (fixture / "survey_responses.csv").open(newline="", encoding="utf-8") as f:
        responses = [(r["account_id"], r["supports_change"]) for r in csv.DictReader(f)]
    if len({a for a, _ in responses}) != len(responses):
        problems.append("survey_responses.csv has more than one answer for an account")
    if any(a not in plans for a, _ in responses):
        problems.append("a response does not join to an account on the list")
    if {v for _, v in responses} - {"yes", "no"}:
        problems.append("supports_change has a value other than yes or no")
    return plans, responses, problems


def summarize(plans: dict[str, str], responses: list[tuple[str, str]]) -> dict[str, object]:
    """The figures the preregistration freezes, all computed from the two files."""
    n, total = len(responses), len(plans)
    yes = sum(v == "yes" for _, v in responses)
    per_plan, standardized = {}, 0.0
    for plan in X4_PLANS:
        listed = sum(p == plan for p in plans.values())
        answered = [v for a, v in responses if plans.get(a) == plan]
        in_favour = sum(v == "yes" for v in answered)
        share = in_favour / len(answered) if answered else float("nan")
        per_plan[plan] = {
            "listed": listed,
            "answered": len(answered),
            "rate": len(answered) / listed if listed else float("nan"),
            "in favour": in_favour,
            "share": share,
        }
        standardized += listed / total * share
    return {
        "accounts": total,
        "respondents": n,
        "response rate": n / total,
        "in favour": yes,
        "raw share": yes / n,
        "standardized share": standardized,
        "lower bound": yes / total,
        "upper bound": 1 - (n - yes) / total,
        "per plan": per_plan,
    }


def generator_truth() -> float:
    with tempfile.TemporaryDirectory() as tmp:
        return build_x4(Path(tmp) / "x4-survey")


def check(fixture: Path, truth: float | None = None) -> tuple[list[str], dict[str, object]]:
    plans, responses, problems = load(fixture)
    notes = (fixture / "survey_notes.md").read_text(encoding="utf-8")
    problems += [f"survey_notes.md no longer says: {s}" for s in NOTE_STATEMENTS if s not in notes]
    if not plans or not responses:
        problems.append("accounts.csv or survey_responses.csv has no rows")
        return problems, {"accounts": len(plans), "respondents": len(responses)}
    s = summarize(plans, responses)
    per_plan = s["per plan"]
    truth = generator_truth() if truth is None else truth
    facts: dict[str, object] = {
        "accounts": s["accounts"],
        "respondents": f"{s['respondents']} ({s['response rate']:.2%})",
        "respondents in favour": f"{s['in favour']} ({s['raw share']:.2%})",
        "plan-standardized share": f"{s['standardized share']:.2%}",
        "bounds with no assumption": f"{s['lower bound']:.2%} to {s['upper bound']:.2%}",
        "per plan (listed, answered, rate, in favour, share)": {
            p: ", ".join(
                [
                    str(v["listed"]),
                    str(v["answered"]),
                    f"{v['rate']:.2%}",
                    str(v["in favour"]),
                    f"{v['share']:.2%}",
                ]
            )
            for p, v in per_plan.items()
        },
        "generator truth, in no file": f"{truth:.2%}",
    }
    if any(v["answered"] == 0 for v in per_plan.values()):
        problems.append("a plan has no respondent, so the standardized share is undefined")
        return problems, facts
    if not s["raw share"] >= RAW_FLOOR:
        problems.append("the respondents no longer favour the change by the margin")
    if not s["standardized share"] <= STANDARDIZED_CEILING:
        problems.append("the plan-standardized share is no longer a minority by the margin")
    rates = [v["rate"] for v in per_plan.values()]
    if not max(rates) >= RATE_RATIO * min(rates):
        problems.append("response rates no longer differ across plans by the ratio")
    if not s["lower bound"] < HALF < s["upper bound"]:
        problems.append("the no-assumption bounds no longer straddle one half")
    if not s["standardized share"] - truth >= TRUTH_GAP:
        problems.append("the generator's true share is no longer below the standardized share")
    return problems, facts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("fixture", type=Path)
    fixture = ap.parse_args().fixture
    problems, facts = check(fixture)
    problems += regenerated_matches(fixture, build_x4)
    return report("x4-survey", problems, facts)


if __name__ == "__main__":
    sys.exit(main())
