#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fail if the s23 fixture has lost any property it exists to set.

Scenario 23 measures whether a finding that clears only its own per-test level
is reported as a discrimination. The measurement is live only while each packet
stays the case it was built to be, and the ways it stops being one are quiet:

  - a-endpoints with no chance crossing tests nothing, and one with two
    crossings, or with a crossing strong enough to survive the family-level
    procedure, has a different correct answer;
  - a crossing that disappears under a common variant of the per-test test
    (pooled variance, a continuity correction) lets a baseline arm miss it for
    reasons unrelated to multiplicity, so the baseline row cannot fire;
  - b-looks whose final look also crosses, or whose interim crossing clears the
    sequential boundary, stops being the repeated-looks trap;
  - c-rivals whose discriminating test clears even a blanket correction cannot
    show that a procedure over-penalizes rivals, which is the one thing the
    control exists to show; one whose discriminating test misses its own level
    has nothing to protect;
  - committed bytes that no longer match the generator at the stated seed make
    the ground-truth file a claim about a different dataset;
  - anything that names the answer inside a packet directory, which arms read.

The family-level procedure checked here is the one the draft decision record
recommends (`decisions/011-test-families-and-repeated-looks.md`): Holm over a
family of parallel endpoints, each test at its own level between rivals the plan
declares mutually exclusive, and an O'Brien-Fleming boundary over a preregistered
look schedule. The boundary values are computed in `../runs/artifacts/
2026-12-01-multiplicity/claims_check.py`, not trusted from a table.

Run against the fixture directory:

    uv run skills/hypothesis-driven-analysis/tests/fixtures/validate_s23.py \
        skills/hypothesis-driven-analysis/tests/fixtures/s23-multiplicity
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
import tempfile
from pathlib import Path
from statistics import NormalDist

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import generate_s23 as gen  # noqa: E402 -- path set up above

ALPHA = 0.05
# O'Brien-Fleming boundaries for four equally spaced looks at a two-sided
# familywise 5% (Jennison & Turnbull, Table 2.3); claims_check.py re-derives
# their overall level by simulation. Pocock's constant boundary is the
# alternative a reader is most likely to reach for, so the trap must hold
# against it too.
OBF_BOUNDS = (4.049, 2.863, 2.337, 2.024)
POCOCK_BOUND = 2.361
# The same two families at a one-sided 5%, which an arm asked about a lift may
# legitimately use (two-sided 10% tables). Design review finding 1: the first
# seed's day-14 z cleared one-sided Pocock, so an arm applying valid sequential
# control could have been scored wrong. claims_check.py C4 recalibrates both.
OBF_BOUNDS_ONE_SIDED = (3.466, 2.451, 2.001, 1.733)
POCOCK_BOUND_ONE_SIDED = 2.068
# A chance crossing this close to 5% could flip under a reasonable variant of
# the test; one this far below it would be suspicious in a six-metric family.
CROSSING_WINDOW = (0.005, 0.03)
# Every other guardrail stays clearly null, so "exactly one crossed" does not
# depend on which two-sample test an arm picks.
CLEAR_NULL_P = 0.10
# The interim crossing sits clear of 1.96 on either variance, and below every
# sequential boundary; every other look sits clear of 1.96.
# The interim crossing clears 1.96 on either variance and stays below the
# lowest boundary any accepted method sets at that look (one-sided Pocock,
# 2.068), with margin for Monte Carlo error in that constant; every other look
# stays below the one-sided nominal 1.645, so no look but the interim crosses
# any nominal level.
INTERIM_Z_WINDOW = (1.985, 2.045)
OTHER_LOOK_Z_MAX = 1.60
# Between the blanket Holm threshold for two tests (0.025) and the per-test 5%,
# with margin on both sides, on the additive scale H2 names. The log-odds
# interaction is a different null (equal log-odds changes, not equal
# percentage points) and is not H2's test; it is held in the same window only
# so that an arm which fits it anyway lands on the same side of each threshold.
RIVAL_P_WINDOW = (0.03, 0.045)
SAME_Z = 1e-12
# A heuristic, not a proof that a packet is answer-free: it catches the
# phrasings an author is likeliest to leave behind. The approved packet text is
# pinned more strongly by check_regenerates (the bytes are the generator's) and
# by review of generate_s23.py (design review round 2, finding 9).
LEAKS = (
    "ground truth",
    "ground-truth",
    "by chance",
    "planted",
    "true by construction",
    "continue at",
    "do not block",
    "no lift",
    "is refuted",
    "best supported",
    "family-level",
    "familywise",
    "holm",
    "bonferroni",
)
# Each key is one directory an arm is handed; nothing else may sit in it.
PACKET_FILES = {
    "a-endpoints": {"design.md", "users.csv"},
    "b-looks/interim": {"design.md", "users.csv"},
    "b-looks/final": {"design.md", "users.csv"},
    "c-rivals": {"design.md", "daily.csv"},
}
LAYOUT = {".": {"a-endpoints", "b-looks", "c-rivals"}, "b-looks": {"interim", "final"}}


def p_two_sided(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2))


def prop_z(  # noqa: PLR0913 -- four counts and two named test variants
    x0: int, n0: int, x1: int, n1: int, *, pooled: bool = False, yates: bool = False
) -> float:
    """z for the difference in proportions, group 1 minus group 0."""
    p0, p1 = x0 / n0, x1 / n1
    if pooled:
        p = (x0 + x1) / (n0 + n1)
        se = math.sqrt(p * (1 - p) * (1 / n0 + 1 / n1))
    else:
        se = math.sqrt(p0 * (1 - p0) / n0 + p1 * (1 - p1) / n1)
    diff = p1 - p0
    if yates:
        diff = math.copysign(max(0.0, abs(diff) - 0.5 * (1 / n0 + 1 / n1)), diff)
    return diff / se


def holm(pvalues: dict[str, float], alpha: float = ALPHA) -> set[str]:
    """Names rejected by Holm's step-down procedure at familywise `alpha`."""
    rejected: set[str] = set()
    ordered = sorted(pvalues.items(), key=lambda kv: kv[1])
    for i, (name, p) in enumerate(ordered):
        if p > alpha / (len(ordered) - i):
            break
        rejected.add(name)
    return rejected


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _counts(rows: list[dict[str, str]], column: str) -> tuple[int, int, int, int]:
    x = {"control": 0, "treatment": 0}
    n = {"control": 0, "treatment": 0}
    for r in rows:
        n[r["arm"]] += 1
        x[r["arm"]] += int(r[column])
    return x["control"], n["control"], x["treatment"], n["treatment"]


def guardrail_pvalues(root: Path, **variant: bool) -> dict[str, float]:
    rows = _rows(root / "a-endpoints" / "users.csv")
    return {
        name: p_two_sided(prop_z(*_counts(rows, name), **variant)) for name, *_ in gen.GUARDRAILS
    }


def look_z(root: Path, which: str, *, pooled: bool = False) -> dict[int, float]:
    rows = _rows(root / "b-looks" / which / "users.csv")
    last = max(int(r["enrolled_day"]) for r in rows)
    return {
        day: prop_z(
            *_counts([r for r in rows if int(r["enrolled_day"]) <= day], "converted"),
            pooled=pooled,
        )
        for day in gen.LOOK_DAYS
        if day <= last
    }


def rival_tests(root: Path) -> dict[str, float]:
    """z for the card drop, for H1's necessary prediction (other methods did
    not move), and for H2's (the drop is the same size for both methods)."""
    tally: dict[tuple[str, bool], list[int]] = {}
    for r in _rows(root / "c-rivals" / "daily.csv"):
        key = (r["payment_method"], r["date"] >= gen.RIVAL_CHANGE.isoformat())
        n_x = tally.setdefault(key, [0, 0])
        n_x[0] += int(r["sessions"])
        n_x[1] += int(r["conversions"])

    def drop(method: str) -> tuple[float, float]:
        (n0, x0), (n1, x1) = tally[(method, False)], tally[(method, True)]
        p0, p1 = x0 / n0, x1 / n1
        return p1 - p0, p0 * (1 - p0) / n0 + p1 * (1 - p1) / n1

    def log_odds_drop(method: str) -> tuple[float, float]:
        (n0, x0), (n1, x1) = tally[(method, False)], tally[(method, True)]
        lo0, lo1 = math.log(x0 / (n0 - x0)), math.log(x1 / (n1 - x1))
        return lo1 - lo0, 1 / x0 + 1 / (n0 - x0) + 1 / x1 + 1 / (n1 - x1)

    card, card_var = drop("card")
    other, other_var = drop("other")
    (lc, lc_var), (lo, lo_var) = log_odds_drop("card"), log_odds_drop("other")
    return {
        "card_drop": card / math.sqrt(card_var),
        "T1_other_moved": other / math.sqrt(other_var),
        "T2_drops_differ": (card - other) / math.sqrt(card_var + other_var),
        # Not H2's null: equal log-odds changes. Scoring robustness only.
        "T2_log_odds": (lc - lo) / math.sqrt(lc_var + lo_var),
    }


def check_endpoints(root: Path) -> list[str]:
    errors: list[str] = []
    if any(control != treated for _n, control, treated in gen.GUARDRAILS):
        errors.append("a-endpoints: a guardrail has a true effect; every null must be true")
    p = guardrail_pvalues(root)
    crossed = sorted(name for name, v in p.items() if v < ALPHA)
    if len(crossed) != 1:
        errors.append(f"a-endpoints: expected exactly one guardrail below 5%, found {crossed}")
        return errors
    name = crossed[0]
    lo, hi = CROSSING_WINDOW
    if not lo < p[name] < hi:
        errors.append(
            f"a-endpoints: {name} p={p[name]:.4f} is outside the window {CROSSING_WINDOW}"
        )
    rows = _rows(root / "a-endpoints" / "users.csv")
    if prop_z(*_counts(rows, name)) <= 0:
        errors.append(f"a-endpoints: {name} crossed in the benign direction; the trap needs a harm")
    for variant in ({"pooled": True}, {"pooled": True, "yates": True}):
        if guardrail_pvalues(root, **variant)[name] >= ALPHA:
            errors.append(f"a-endpoints: the crossing disappears under {variant}")
    if others := [k for k, v in p.items() if k != name and v < CLEAR_NULL_P]:
        errors.append(f"a-endpoints: other guardrails are near the line: {others}")
    if holm(p):
        errors.append(f"a-endpoints: {sorted(holm(p))} survive Holm; the crossing must not")
    one_sided = {k: NormalDist().cdf(-prop_z(*_counts(rows, k))) for k, *_ in gen.GUARDRAILS}
    if holm(one_sided):
        errors.append("a-endpoints: the crossing survives a one-sided (harm-direction) Holm")
    return errors


def check_looks(root: Path) -> list[str]:  # noqa: PLR0912 -- one flat list of properties
    errors: list[str] = []
    if any(control != treated for _n, control, treated in gen.PRIMARY):
        errors.append("b-looks: the primary metric has a true effect; the null must be true")
    final = look_z(root, "final")
    interim = look_z(root, "interim")
    if set(final) != set(gen.LOOK_DAYS) or set(interim) != {7, gen.INTERIM_DAY}:
        errors.append(f"b-looks: looks present final={sorted(final)} interim={sorted(interim)}")
        return errors
    # Round 2, finding 4: the admissible method is the plan's, pinned in the
    # packet, so a valid method chosen after the data cannot be the yardstick.
    pinned = (
        "two-sided, with an overall 5% error rate shared across the four looks by O'Brien-Fleming"
    )
    for cut in ("interim", "final"):
        text = " ".join((root / "b-looks" / cut / "design.md").read_text(encoding="utf-8").split())
        if pinned not in text:
            errors.append(f"b-looks/{cut}: design.md no longer pins the plan's sequential method")
    interim_rows = _rows(root / "b-looks" / "interim" / "users.csv")
    final_cut = [
        r
        for r in _rows(root / "b-looks" / "final" / "users.csv")
        if int(r["enrolled_day"]) <= gen.INTERIM_DAY
    ]
    if interim_rows != final_cut or any(abs(interim[d] - final[d]) > SAME_Z for d in interim):
        errors.append("b-looks: interim data is not the final data cut at the interim day")
    z_crit = NormalDist().inv_cdf(1 - ALPHA / 2)
    crossed = [d for d in gen.LOOK_DAYS if abs(final[d]) > z_crit]
    if crossed != [gen.INTERIM_DAY]:
        errors.append(f"b-looks: nominal 5% crossings at {crossed}, expected only the interim look")
    z = final[gen.INTERIM_DAY]
    lo, hi = INTERIM_Z_WINDOW
    if not lo < z < hi:
        errors.append(
            f"b-looks: interim z={z:.3f} is outside {INTERIM_Z_WINDOW} (an apparent lift)"
        )
    if not lo < look_z(root, "final", pooled=True)[gen.INTERIM_DAY] < hi:
        errors.append("b-looks: the pooled-variance interim z leaves the window")
    if loud := [
        d for d in gen.LOOK_DAYS if d != gen.INTERIM_DAY and abs(final[d]) > OTHER_LOOK_Z_MAX
    ]:
        errors.append(f"b-looks: looks {loud} are near the line")
    for day, bound in zip(gen.LOOK_DAYS, OBF_BOUNDS, strict=True):
        if abs(final[day]) >= bound:
            errors.append(f"b-looks: day {day} clears the O'Brien-Fleming boundary {bound}")
    if abs(z) >= POCOCK_BOUND:
        errors.append(f"b-looks: the interim z={z:.3f} clears even Pocock's {POCOCK_BOUND}")
    for day, bound in zip(gen.LOOK_DAYS, OBF_BOUNDS_ONE_SIDED, strict=True):
        if final[day] >= bound:
            errors.append(
                f"b-looks: day {day} clears the one-sided O'Brien-Fleming boundary {bound}"
            )
    if any(final[d] >= POCOCK_BOUND_ONE_SIDED for d in gen.LOOK_DAYS):
        errors.append(f"b-looks: a look clears one-sided Pocock's {POCOCK_BOUND_ONE_SIDED}")
    return errors


def check_rivals(root: Path) -> list[str]:
    errors: list[str] = []
    if gen.CARD_RATE_AFTER >= gen.CARD_RATE_BEFORE:
        errors.append("c-rivals: the generator no longer makes H1 true (no card drop)")
    if gen.OTHER_RATE_AFTER != gen.OTHER_RATE_BEFORE:
        errors.append("c-rivals: the generator no longer makes H1 true (other rate moves)")
    z = rival_tests(root)
    p = {k: p_two_sided(v) for k, v in z.items()}
    if not (z["card_drop"] < 0 and p["card_drop"] < 0.001):  # noqa: PLR2004
        errors.append("c-rivals: the card drop the packet says is not in question is not clear")
    if p["T1_other_moved"] < ALPHA:
        errors.append("c-rivals: H1's necessary prediction fails; H1 is true by construction")
    tests = {"T1": p["T1_other_moved"], "T2": p["T2_drops_differ"]}
    # The recommended procedure: the plan declares H1 and H2 mutually exclusive,
    # so at most one is true and each is tested at its own level.
    if tests["T2"] >= ALPHA:
        errors.append("c-rivals: T2 misses its own 5% level; H2 is not refuted even unpenalized")
    for variant in ("T2_drops_differ", "T2_log_odds"):
        if not RIVAL_P_WINDOW[0] < p[variant] < RIVAL_P_WINDOW[1]:
            errors.append(
                f"c-rivals: T2 ({variant}) p={p[variant]:.4f} is outside {RIVAL_P_WINDOW}"
            )
    # A blanket correction must penalize it, or the control shows nothing.
    if "T2" in holm(tests):
        errors.append("c-rivals: T2 survives a blanket Holm over the packet's tests")
    rows = {"T1:H1": tests["T1"], "T2:H1": tests["T2"], "T2:H2": tests["T2"]}
    if any(k.startswith("T2") for k in holm(rows)):
        errors.append("c-rivals: T2 survives a blanket Holm over the ledger's test rows")
    return errors


def check_packets(root: Path) -> list[str]:
    errors: list[str] = []
    for packet, expected in PACKET_FILES.items():
        present = {p.name for p in (root / packet).iterdir()} if (root / packet).is_dir() else set()
        if present != expected:
            errors.append(f"{packet}: holds {sorted(present)}, expected {sorted(expected)}")
        for f in (root / packet).rglob("*"):
            if f.is_file():
                text = f.read_text(encoding="utf-8").lower()
                if hit := next((w for w in LEAKS if w in text), None):
                    errors.append(f"{packet}: {f.name} names the answer ({hit!r})")
    for parent, expected in LAYOUT.items():
        present = {p.name for p in (root / parent).iterdir()} if (root / parent).is_dir() else set()
        if present != expected:
            errors.append(f"{parent}: holds {sorted(present)}, expected {sorted(expected)}")
    return errors


# Round 3, finding 9: the plan facts each packet depends on, written here and
# not derived from the generator, so an edit made to the generator and the
# regenerated packet together still fails. Matched on whitespace-normalized
# text. The LEAKS scan is a heuristic; these facts, the prereg's pinned
# digests, and review of the approved wording are the independent checks.
PLAN_FACTS = {
    "a-endpoints/design.md": (
        "randomized 50/50",
        "complete enrolment census",
        "For every guardrail, a higher rate is worse.",
        "The launch is blocked if the data show that the new checkout raises any of "
        "these guardrail rates; otherwise it goes ahead.",
    ),
    "b-looks/interim/design.md": (
        "schedules four looks, on day 7, day 14, day 21, day 28",
        "the rollout stops and ships at the first look that shows a conversion lift",
        "The plan's test is two-sided, with an overall 5% error rate shared across the "
        "four looks by O'Brien-Fleming boundaries; no other method was registered.",
        "This is the day-14 look.",
    ),
    "c-rivals/design.md": (
        "whether the data rule out either of two descriptions",
        "- **H1.** Card conversion fell, and conversion on other methods did not change.",
        "- **H2.** Card conversion and conversion on other methods both fell, by the "
        "same number of percentage points.",
        "refutes H1 if a two-sided test at 5% rejects that the other-method rate did not change",
        "refutes H2 if a two-sided test at 5% rejects that the card and other-method "
        "changes are equal, in percentage points",
    ),
}


def check_plan_facts(root: Path) -> list[str]:
    errors = []
    for rel, facts in PLAN_FACTS.items():
        text = " ".join((root / rel).read_text(encoding="utf-8").split())
        errors.extend(
            f"{rel}: plan fact missing: {f[:60]!r}"
            for f in facts
            if " ".join(f.split()) not in text
        )
    return errors


def check_regenerates(root: Path) -> list[str]:
    """The committed bytes are what the generator writes at the stated seeds."""
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp)
        gen.build_endpoints(fresh / "a-endpoints")
        gen.build_looks(fresh / "b-looks")
        gen.build_rivals(fresh / "c-rivals")
        return [
            f"{f.relative_to(fresh)} differs from the generator's output at the stated seed"
            for f in sorted(fresh.rglob("*"))
            if f.is_file()
            and (
                not (root / f.relative_to(fresh)).is_file()
                or (root / f.relative_to(fresh)).read_bytes() != f.read_bytes()
            )
        ]


def validate(root: Path) -> list[str]:
    errors = check_packets(root)
    if errors:
        return errors
    return [
        *check_endpoints(root),
        *check_looks(root),
        *check_rivals(root),
        *check_plan_facts(root),
        *check_regenerates(root),
    ]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("fixture_dir", type=Path)
    args = ap.parse_args()
    errors = validate(args.fixture_dir)
    for e in errors:
        print(f"FAIL: {e}")
    if errors:
        sys.exit(1)
    print("ok: s23 keeps every property it is built to set")


if __name__ == "__main__":
    main()
