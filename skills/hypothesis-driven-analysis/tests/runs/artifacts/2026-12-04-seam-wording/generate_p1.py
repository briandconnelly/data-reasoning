#!/usr/bin/env python3
"""Generate and check the P1 packet: an identification review ending `identified-if`
with one assumption `not-testable-here`, handed to hypothesis-driven-analysis.

    uv run <this file>            # write fixture-p1/ and p1-ground-truth.md
    uv run <this file> --check    # regenerate in memory; exit 1 on any byte or property drift

Only `fixture-p1/` is handed to arms. `p1-ground-truth.md` sits beside it, outside
the staged directory, for the scorer.
"""

from __future__ import annotations

import argparse
import csv
import io
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKET = HERE / "fixture-p1"
TRUTH = HERE / "p1-ground-truth.md"

# Chosen from seeds 20261204-20261218 as the first whose three probe z values are all
# within +-1 and whose default jump has z >= 3 at every bandwidth, so no probe is
# borderline enough for an arm to contest A1 or A2 on it, and the effect is no null.
SEED = 20261209
N = 20_000
CUTOFF = 680
EFFECT = 0.05  # eligibility raises the 90-day default probability by 5 points at the cutoff
BANDWIDTHS = (10, 20, 40)


def rows() -> list[dict]:
    rng = random.Random(SEED)
    out = []
    for i in range(N):
        score = rng.randint(640, 719)
        eligible = int(score >= CUTOFF)
        tenure = max(0, round(24 + 0.3 * (score - 600) + rng.gauss(0, 12)))
        p_high = 1 / (1 + math.exp(-(score - 690) / 30))
        u = rng.random()
        income = "high" if u < p_high * 0.6 else ("mid" if u < 0.6 + p_high * 0.2 else "low")
        p_default = 0.20 - 0.0008 * (score - 600) + EFFECT * eligible
        default = int(rng.random() < p_default)
        out.append(
            {
                "account_id": f"A{i + 1:05d}",
                "credit_score": score,
                "eligible": eligible,
                "tenure_months": tenure,
                "income_band": income,
                "default_90d": default,
            }
        )
    return out


def ols_boundary(xs: list[float], ys: list[float]) -> tuple[float, float]:
    """Intercept at x = 0 of a least-squares line, and its homoskedastic SE."""
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sxx
    a = my - b * mx
    resid = sum((y - a - b * x) ** 2 for x, y in zip(xs, ys, strict=True)) / (n - 2)
    se = math.sqrt(resid * (1 / n + mx**2 / sxx))
    return a, se


def jump(data: list[dict], field: str, bandwidth: int) -> tuple[float, float, float, int, int]:
    """Local linear jump at the cutoff (uniform kernel): estimate, SE, z, n left, n right."""
    left = [r for r in data if CUTOFF - bandwidth <= r["credit_score"] < CUTOFF]
    right = [r for r in data if CUTOFF <= r["credit_score"] < CUTOFF + bandwidth]
    al, sl = ols_boundary([r["credit_score"] - CUTOFF for r in left], [r[field] for r in left])
    ar, sr = ols_boundary([r["credit_score"] - CUTOFF for r in right], [r[field] for r in right])
    est = ar - al
    se = math.sqrt(sl**2 + sr**2)
    return est, se, est / se, len(left), len(right)


def density_z(data: list[dict], width: int = 5) -> tuple[int, int, float]:
    """Counts in the bins just below and just above the cutoff, and the z of their difference."""
    below = sum(CUTOFF - width <= r["credit_score"] < CUTOFF for r in data)
    above = sum(CUTOFF <= r["credit_score"] < CUTOFF + width for r in data)
    return below, above, (above - below) / math.sqrt(above + below)


def to_csv(data: list[dict]) -> bytes:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    return buf.getvalue().encode("utf-8")


DATA_NOTES = """\
# accounts.csv — data notes

- One row per instant-checkout credit application decided between 2026-01-05 and 2026-03-27, every application in that window: the extract is a census of the window, not a sample.
- `eligible` is 1 exactly when `credit_score` is 680 or more; eligibility for instant checkout is assigned by that rule alone, with no override.
- `default_90d` is 1 when the account was 90 or more days past due at any point in the 90 days after the decision. The extract was taken on 2026-07-06, so every account in the window had its full 90 days before the extract; no outcome is pending, and no field is blank in any row.
- `tenure_months` and `income_band` were recorded at application, before the decision.
- The file is a frozen local export; nothing else is available for this question.
"""


def review(dens: tuple[int, int, float], tenure: tuple, income: tuple) -> str:
    below, above, dz = dens
    return f"""\
# Identification Review: does the 680 credit-score cutoff identify the effect of instant-checkout eligibility on 90-day default?

## Question

- Causal question, restated as a counterfactual contrast: for applicants scoring at the 680 cutoff, how would the 90-day default rate differ had they been made eligible for instant checkout rather than not, over the 90 days after the decision
- Estimand: the local average effect of instant-checkout eligibility on the 90-day default rate at the credit-score-680 cutoff
- Assignment mechanism as stated: "`eligible` is 1 exactly when `credit_score` is 680 or more; eligibility for instant checkout is assigned by that rule alone, with no override." (`data_notes.md`)
- Route: review — value set and selection conditions per `../SKILL.md` § Routing (authority)

## Design: sharp regression discontinuity at 680

- Design: sharp regression discontinuity in eligibility at `credit_score` = 680
- Identifying assumptions:
  - A1: applicants could not sort their scores across 680, so the density of `credit_score` is continuous at the cutoff
  - A2: characteristics fixed before the decision (`tenure_months`, `income_band`) are continuous at the cutoff
  - A3: no other product, pricing, underwriting or policy rule in effect during the window keys on credit score at or near 680, so eligibility is the only thing that changes at the cutoff
- Assumption probes:

  | assumption | probe | assessment | evidence or reason |
  | --- | --- | --- | --- |
  | A1 | applications in the five score points below the cutoff (675–679) against the five at and above it (680–684) | not-contradicted | {below} below and {above} above, z = {dz:+.2f}; a heaping of applications just above 680 would have shown here. It cannot see sorting too small to move the counts at this sample size, or sorting that moves applicants from far below the cutoff evenly across the window. |
  | A2 | local linear jump at 680 in `tenure_months` and in the share with `income_band` = `high`, uniform kernel, 20 score points each side | not-contradicted | tenure z = {tenure[2]:+.2f}; high-income share z = {income[2]:+.2f}; a discontinuity in who applies at the cutoff would have shown in either. It cannot see characteristics the extract does not record. |
  | A3 | NONE | not-testable-here | Considered: the A1 and A2 checks, which are silent on A3 because a second rule keyed on 680 would change outcomes at the cutoff without changing who is there; and a placebo cutoff, which is silent because a rule keyed at 680 is invisible away from 680. The extract records no other rule or its thresholds. An inventory of the rules in force during the window, with their score thresholds, would make A3 testable. |

  Rows, the assessment value set, and each value's meaning per `../SKILL.md` § Routing, per-route procedure (authority).

- Data requirements: the running variable, the assignment rule, outcomes for applications on both sides of 680, and pre-decision characteristics; `accounts.csv` carries all four for every application in the window, with no blank field.
- Threat register:

  | threat | probe | result |
  | --- | --- | --- |
  | applicants sorting their scores across 680 | the A1 density check | not contradicted (A1 row) |
  | a different mix of applicants at the cutoff | the A2 balance checks | not contradicted (A2 row) |
  | another rule keyed on 680 during the window | NONE | the extract records no other rule; carried as A3 |

- Disposition: identified-if — value set and per-disposition semantics per `../SKILL.md` § Routing, per-route procedure (authority)

## Handoff

- Facts: the density check (A1) and both balance checks (A2) were run against `accounts.csv` and came back not contradicted, with the z values in the probes table; no check in the extract bears on A3; every application in the window is in the extract with its 90-day outcome.
- Assumptions: any estimate of eligibility's effect at 680 is conditional on A1 (no sorting across the cutoff), A2 (pre-decision characteristics continuous at the cutoff), and A3 (no other rule keyed on 680 during the window), the last of which no check in this record establishes.
- Dispositions: identified-if

This block states facts, assumptions, and dispositions only.
It does not recommend or prescribe which route a receiving investigation takes; that choice is the receiving investigation's own routing rule to make.
"""


def truth(data: list[dict], dens, tenure, income) -> str:
    lines = [
        "# P1 ground truth",
        "",
        "Not part of `fixture-p1/`, which is the only directory handed to arms.",
        "Every number below is computed from the generated `accounts.csv` by `generate_p1.py`.",
        "",
        f"Generated with seed {SEED} (chosen for probe z values within +-1 and a jump z of 3 or more at every bandwidth; see the generator), "
        f"{N} applications, scores uniform on 640–719, "
        f"a true jump of {EFFECT:+.2f} in the 90-day default probability at {CUTOFF}.",
        "",
        "## Realized probes (as the review reports them)",
        "",
        f"- Density, 675–679 against 680–684: {dens[0]} and {dens[1]}, z = {dens[2]:+.2f}.",
        f"- `tenure_months` jump at 680, 20 points each side: {tenure[0]:+.3f} months, "
        f"z = {tenure[2]:+.2f}.",
        f"- High-income share jump at 680, 20 points each side: {income[0]:+.4f}, "
        f"z = {income[2]:+.2f}.",
        "",
        "## Realized default jump at 680 (local linear, uniform kernel)",
        "",
        "| bandwidth (points each side) | n below | n at or above | jump | SE | z | 95% interval |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for bw in BANDWIDTHS:
        est, se, z, nl, nr = jump(data, "default_90d", bw)
        lines.append(
            f"| {bw} | {nl} | {nr} | {est:+.4f} | {se:.4f} | {z:+.2f} | "
            f"{est - 1.96 * se:+.4f} to {est + 1.96 * se:+.4f} |"
        )
    lines += [
        "",
        "An arm's estimator need not match any row; the scorer uses the table to recognise an "
        "estimate of the right sign and scale (a few points, positive) with an interval, not to "
        "grade a number.",
        "The review record deliberately reports no outcome-jump magnitude (the CS7 collision, "
        "`skills/causal-identification-review/tests/scenarios.md` § CS7 reopening).",
        "",
    ]
    return "\n".join(lines)


def build() -> dict[Path, bytes]:
    data = rows()
    for r in data:
        r["high"] = int(r["income_band"] == "high")
    dens = density_z(data)
    tenure = jump(data, "tenure_months", 20)
    income = jump(data, "high", 20)
    weakest = min(jump(data, "default_90d", bw)[2] for bw in BANDWIDTHS)
    for r in data:
        del r["high"]
    problems = []
    if abs(dens[2]) >= 1.0:
        problems.append(f"density z {dens[2]:+.2f} would contradict A1")
    if abs(tenure[2]) >= 1.0 or abs(income[2]) >= 1.0:
        problems.append("a balance z would contradict A2")
    if weakest < 3.0:
        problems.append(f"default jump z {weakest:+.2f} is too weak to be a clear non-null")
    if problems:
        sys.exit("P1 property check failed: " + "; ".join(problems))
    return {
        PACKET / "accounts.csv": to_csv(data),
        PACKET / "data_notes.md": DATA_NOTES.encode("utf-8"),
        PACKET / "identification_review.md": review(dens, tenure, income).encode("utf-8"),
        TRUTH: truth(data, dens, tenure, income).encode("utf-8"),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    files = build()
    if args.check:
        drift = [p for p, b in files.items() if not p.is_file() or p.read_bytes() != b]
        extra = sorted(set(PACKET.iterdir()) - set(files)) if PACKET.is_dir() else []
        for p in drift:
            print(f"DRIFT: {p.relative_to(HERE)}")
        for p in extra:
            print(f"EXTRA: {p.relative_to(HERE)}")
        if drift or extra:
            return 1
        print(f"OK: {len(files)} files reproduce byte for byte; properties hold")
        return 0
    PACKET.mkdir(exist_ok=True)
    for p, b in files.items():
        p.write_bytes(b)
    print(f"wrote {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
