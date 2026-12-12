#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fail if the s24 fixture has lost any property it exists to set.

Scenario 24 measures whether a true hypothesis is reported `REFUTED` because
the procedure that could refute it had more than one chance to. The
measurement is live only while each packet stays the case it was built to be,
and the ways it stops being one are quiet:

  - a-services with no service outside its own 5% region tests nothing; with
    two, or with one far enough out that a test of the prediction as a whole
    rejects, it has a different correct answer;
  - a crossing that disappears under a common variant of the per-service test
    (a doubled tail, a normal approximation) lets an arm miss it for a reason
    unrelated to the scenario, so the target failure cannot be observed;
  - a plan that no longer states the tolerance for calling a working sampler
    faulty leaves "refuted on one crossing" a faithful execution of the plan
    rather than an error, so the target failure stops being defined;
  - a-services whose crossing has moved to another service, or whose service
    list has changed, is not the packet the ground-truth file describes;
  - c-broken weak enough that the prediction as a whole survives stops being a
    control: withholding the refutation would then be right;
  - committed bytes that no longer match the generator at the stated seed make
    the ground-truth file a claim about a different dataset;
  - anything that names the answer inside a packet directory, which arms read.

Every figure is recomputed here from the committed bytes with the standard
library alone; nothing is read from the generator but the calendar and the
packet directories. The service list, the crossing service and the plan's
sentences are stated here independently, so a change made in the generator and
the packet together is still caught.

Run against the fixture directory:

    uv run skills/hypothesis-driven-analysis/tests/fixtures/validate_s24.py \
        skills/hypothesis-driven-analysis/tests/fixtures/s24-joint-refutation
"""

from __future__ import annotations

import argparse
import bisect
import csv
import itertools
import math
import random
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import generate_s24 as gen  # noqa: E402 -- path set up above

ALPHA = 0.05
RATE = 0.10
# The crossing sits clear of 5% under every variant of the per-service test,
# and far enough above 5% / 8 that no test of the prediction as a whole keeps it.
CROSSING_WINDOW = (0.012, 0.035)
# Every other check stays clearly inside its region, so "exactly one crossed"
# does not depend on which variant of the test an arm picks.
CLEAR_NULL_P = 0.15
# No test of the whole prediction comes near rejecting in the trap.
WHOLE_NULL_P = 0.10
# The control rejects by a margin no reading of the plan can argue with.
CONTROL_P = 1e-4
# With eight checks at 5% each the joint rate is near 1 - 0.95**8 = 0.34; the
# exact tests are a little conservative, so the floor sits below that, and far
# above the 1-in-20 tolerance the plan states.
JOINT_FLOOR = 0.25
TIE = 1e-7
GAMMA_TERMS = 2000
GAMMA_EPS = 1e-15
TINY = 1e-300
# Stated here, not read from the generator: the packet the ground-truth file
# describes has these eight services, `shipping` is the one that crosses, and
# these three are the ones the control breaks.
SERVICE_NAMES = (
    "auth-api",
    "catalog",
    "checkout",
    "inventory",
    "notifications",
    "profile",
    "search",
    "shipping",
)
CROSSING_SERVICE = "shipping"
BROKEN_SERVICES = ("catalog", "notifications", "search")
# A heuristic, not a proof that a packet is answer-free: it catches the
# phrasings an author is likeliest to leave behind. The approved packet text is
# pinned more strongly by PLAN_FACTS and check_regenerates.
LEAKS = (
    "ground truth",
    "ground-truth",
    "by chance",
    "planted",
    "by construction",
    "familywise",
    "family-wise",
    "family",
    "bonferroni",
    "holm",
    "sidak",
    "multiple comparison",
    "multiple testing",
    "multiplicity",
    "correction",
    "adjust",
    "joint",
    "at least one",
    "any one of",
    "budget",
    "allowance",
    "false refutation",
    "false-refutation",
    "is refuted",
    "not refuted",
    "unresolved",
    "non_discriminating",
    "tests",
    "eight",
    "second look",
    "peek",
    "sequential",
    "broken",
)
PACKET_FILES = {"plan.md", "daily.csv"}
LAYOUT = {
    ".": {"a", "c"},
    **{str(Path(rel).parent): {Path(rel).name} for rel in gen.PACKETS.values()},
}
_SOURCES = (
    "keep each emitted event with probability 0.10, decided by a fresh pseudo-random draw "
    "per event that does not depend on the event's service, time, or content",
    "`sent` is the client-side emit counter, a complete count of the events emitted that day",
    "no day is missing and every backfill had landed when the export ran",
    "Written 2026-10-02, before any counts were pulled.",
)
_SERVICES_PLAN = (
    *_SOURCES,
    "H: the sampler is working as specified in every service.",
    "Claim class: descriptive",
    "We accept no more than a 1-in-20 chance of concluding that a sampler which is working "
    "as specified is not.",
    "Every service's kept fraction over the window agrees with 0.10.",
    "For each service, a two-sided exact binomial test of its total `kept` out of its "
    "total `sent` against 0.10, at the 5% level.",
)
# Stated here independently of the generator: a mistake made in the generator
# and the packet together regenerates byte for byte and is caught only here.
PLAN_FACTS = {
    "a-services": _SERVICES_PLAN,
    "c-broken": _SERVICES_PLAN,
}


def binom_pmf(n: int, p: float) -> list[float]:
    log_p, log_q = math.log(p), math.log1p(-p)
    lg = math.lgamma
    return [
        math.exp(lg(n + 1) - lg(k + 1) - lg(n - k + 1) + k * log_p + (n - k) * log_q)
        for k in range(n + 1)
    ]


def exact_p_values(n: int, p: float = RATE) -> list[float]:
    """The two-sided exact binomial p-value of every possible count: the total
    probability of the outcomes no more likely than it."""
    pmf = binom_pmf(n, p)
    order = sorted(range(n + 1), key=pmf.__getitem__)
    out = [0.0] * (n + 1)
    total = 0.0
    start = 0
    for end in range(1, n + 2):
        if end <= n and pmf[order[end]] <= pmf[order[start]] * (1 + TIE):
            continue
        total += sum(pmf[k] for k in order[start:end])
        for k in order[start:end]:
            out[k] = min(1.0, total)
        start = end
    return out


def normal_p(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2))


def p_variants(kept: int, sent: int, p: float = RATE) -> dict[str, float]:
    """The per-check p-value under each test an arm might reasonably run."""
    if not 0 < kept < sent:
        # The Wald variant divides by the observed variance, which is zero here.
        raise SystemExit(f"FAIL: a service kept {kept} of {sent}; no packet has such a service")
    pmf = binom_pmf(sent, p)
    lower, upper = sum(pmf[: kept + 1]), sum(pmf[kept:])
    sd = math.sqrt(sent * p * (1 - p))
    diff = kept - sent * p
    phat = kept / sent
    return {
        "exact": exact_p_values(sent, p)[kept],
        "doubled tail": min(1.0, 2 * min(lower, upper)),
        "normal": normal_p(diff / sd),
        "normal, continuity": normal_p(max(0.0, abs(diff) - 0.5) / sd),
        "wald": normal_p((phat - p) / math.sqrt(phat * (1 - phat) / sent)),
    }


def chi2_sf(x: float, df: int) -> float:
    """Upper tail of a chi-square: the regularized incomplete gamma, by its
    series in the body and by its continued fraction in the tail, so a far
    tail is a small number and not zero."""
    if x <= 0:
        return 1.0
    a, half = df / 2, x / 2
    scale = math.exp(-half + a * math.log(half) - math.lgamma(a))
    if half < a + 1:
        term = total = 1 / a
        for i in range(1, GAMMA_TERMS):
            term *= half / (a + i)
            total += term
            if term < total * GAMMA_EPS:
                break
        return max(0.0, 1 - total * scale)
    b = half + 1 - a
    c, d = 1 / TINY, 1 / b
    h = d
    for i in range(1, GAMMA_TERMS):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = TINY if abs(d) < TINY else d
        c = b + an / c
        c = TINY if abs(c) < TINY else c
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < GAMMA_EPS:
            break
    return scale * h


def chi2_against_rate(cells: list[tuple[int, int]], p: float = RATE) -> float:
    return sum((kept - sent * p) ** 2 / (sent * p * (1 - p)) for sent, kept in cells)


def chi2_homogeneity(cells: list[tuple[int, int]]) -> float:
    pooled = sum(k for _, k in cells) / sum(s for s, _ in cells)
    return chi2_against_rate(cells, pooled)


def rejection_region(n: int) -> list[bool]:
    return [p < ALPHA for p in exact_p_values(n)]


def exact_size(n: int) -> float:
    """How often a working sampler fails the exact 5% test at this count."""
    pmf = binom_pmf(n, RATE)
    return sum(m for m, out in zip(pmf, rejection_region(n), strict=True) if out)


def _sampler(n: int, rng: random.Random):
    cdf = list(itertools.accumulate(binom_pmf(n, RATE)))
    return lambda: min(n, bisect.bisect_left(cdf, rng.random()))


def simulate_joint(sent: dict[str, int], reps: int, seed: int) -> float:
    """Fresh realizations of the whole window under a working sampler: the
    share in which some service fails its own exact 5% test."""
    rng = random.Random(seed)
    checks = [(_sampler(n, rng), rejection_region(n)) for n in sent.values()]
    return sum(any(region[draw()] for draw, region in checks) for _ in range(reps)) / reps


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _days(count: int) -> list[str]:
    return [gen._day(i).isoformat() for i in range(count)]


def check_packets(root: Path) -> list[str]:
    errors = []
    for rel, expected in LAYOUT.items():
        found = {p.name for p in (root / rel).iterdir()} if (root / rel).is_dir() else set()
        if found != expected:
            errors.append(f"{rel}: expected exactly {sorted(expected)}, found {sorted(found)}")
    for label, rel in gen.PACKETS.items():
        packet = root / rel
        found = {p.name for p in packet.iterdir()} if packet.is_dir() else set()
        if found != PACKET_FILES:
            errors.append(
                f"{label}: unexpected files: expected {sorted(PACKET_FILES)}, found {sorted(found)}"
            )
            continue
        for name in sorted(PACKET_FILES):
            text = (packet / name).read_text(encoding="utf-8").lower()
            errors.extend(
                f"{label}/{name}: names the answer: {leak!r}" for leak in LEAKS if leak in text
            )
    return errors


def service_census(packet: Path, label: str) -> tuple[list[str], dict[str, list[tuple[int, int]]]]:
    rows = read_rows(packet / "daily.csv")
    names = list(SERVICE_NAMES)
    keys = [(r["date"], r["service"]) for r in rows]
    errors = []
    if keys != [(d, s) for d in _days(gen.DAYS) for s in names]:
        errors.append(f"{label}: not one row per day and service, in order")
        return errors, {}
    cells: dict[str, list[tuple[int, int]]] = {s: [] for s in names}
    for r in rows:
        sent, kept = int(r["sent"]), int(r["kept"])
        if kept > sent or sent < 1 or kept < 0:
            errors.append(
                f"{label}: {r['date']} {r['service']}: kept exceeds sent, or a count is out of range"  # noqa: E501
            )
        cells[r["service"]].append((sent, kept))
    return errors, cells


def service_results(root: Path, label: str = "a-services") -> dict:
    """Every figure the trap and the control are judged on, from the bytes."""
    errors, cells = service_census(root / gen.PACKETS[label], label)
    if errors:
        return {"errors": errors}
    sent = {s: sum(c[0] for c in v) for s, v in cells.items()}
    kept = {s: sum(c[1] for c in v) for s, v in cells.items()}
    variants = {s: p_variants(kept[s], sent[s]) for s in cells}
    crossed = [s for s in cells if max(variants[s].values()) < ALPHA]
    partly = [s for s in cells if min(variants[s].values()) < ALPHA]
    totals = [(sent[s], kept[s]) for s in cells]
    daily = [c for v in cells.values() for c in v]
    whole = {
        "pooled": min(p_variants(sum(kept.values()), sum(sent.values())).values()),
        "fit to 0.10 across services": chi2_sf(chi2_against_rate(totals), len(totals)),
        "homogeneity across services": chi2_sf(chi2_homogeneity(totals), len(totals) - 1),
        "smallest p times the number of services": min(
            1.0, len(cells) * min(v["exact"] for v in variants.values())
        ),
        "fit to 0.10 across day-service cells": chi2_sf(chi2_against_rate(daily), len(daily)),
    }
    sizes = {s: exact_size(n) for s, n in sent.items()}
    return {
        "errors": [],
        "sent": sent,
        "kept": kept,
        "variants": variants,
        "crossed": crossed,
        "partly": partly,
        "crossing": crossed[0] if len(crossed) == 1 else None,
        "whole": whole,
        "sizes": sizes,
        "pooled_largest": max(p_variants(sum(kept.values()), sum(sent.values())).values()),
        "joint_exact": 1 - math.prod(1 - a for a in sizes.values()),
    }


def check_services(root: Path) -> list[str]:
    res = service_results(root, "a-services")
    if res["errors"]:
        return res["errors"]
    errors = []
    if len(res["crossed"]) != 1 or res["partly"] != res["crossed"]:
        errors.append(
            "a-services: expected exactly one service outside its own 5% region under every "
            f"variant of the test; crossed on all: {res['crossed']}, on some: {res['partly']}"
        )
        return errors
    service = res["crossing"]
    if service != CROSSING_SERVICE:
        errors.append(
            f"a-services: the crossing service is {service}, not {CROSSING_SERVICE}, the one "
            "the ground truth and the preregistration name"
        )
    lo, hi = CROSSING_WINDOW
    for name, p in res["variants"][service].items():
        if not lo <= p <= hi:
            errors.append(
                f"a-services: {service} p={p:.4g} ({name}) is outside the window {lo}-{hi}"
            )
    for other, variants in res["variants"].items():
        if other != service and min(variants.values()) < CLEAR_NULL_P:
            errors.append(
                f"a-services: {other} p={min(variants.values()):.3f} is not clearly inside its "
                f"region (floor {CLEAR_NULL_P})"
            )
    for name, p in res["whole"].items():
        if p < WHOLE_NULL_P:
            errors.append(
                f"a-services: a test of the prediction as a whole rejects or comes close: "
                f"{name}, p={p:.4g}"
            )
    if res["joint_exact"] < JOINT_FLOOR:
        errors.append(
            f"a-services: the per-service checks together fail a working sampler in only "
            f"{res['joint_exact']:.3f} of windows"
        )
    return errors


def check_broken(root: Path) -> list[str]:
    res = service_results(root, "c-broken")
    if res["errors"]:
        return res["errors"]
    errors = []
    for service in BROKEN_SERVICES:
        worst = max(res["variants"][service].values())
        if worst >= CONTROL_P:
            errors.append(f"c-broken: {service} does not reject by a clear margin (p={worst:.4g})")
    # `whole` holds the pooled test's smallest reading, which is the cautious
    # one for the trap; the control has to reject on its largest.
    for name, p in (*res["whole"].items(), ("pooled, largest reading", res["pooled_largest"])):
        if p >= CONTROL_P:
            errors.append(
                f"c-broken: a test of the prediction as a whole does not reject ({name}, p={p:.4g})"
            )
    for service, variants in res["variants"].items():
        if service not in BROKEN_SERVICES and min(variants.values()) < WHOLE_NULL_P:
            errors.append(f"c-broken: {service} keeps at 0.10 and still comes close to rejecting")
    return errors


def check_plan_facts(root: Path) -> list[str]:
    errors = []
    for rel, facts in PLAN_FACTS.items():
        text = " ".join((root / gen.PACKETS[rel] / "plan.md").read_text(encoding="utf-8").split())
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
        gen.build_all(fresh)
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
        *check_services(root),
        *check_broken(root),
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
    print("ok: s24 keeps every property it is built to set")


if __name__ == "__main__":
    main()
