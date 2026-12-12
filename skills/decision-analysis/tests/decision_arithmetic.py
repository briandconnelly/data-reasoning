#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""The decide and voi routes' arithmetic, executable and exact.

A development instrument (issue #171). ../SKILL.md § Numeric Policy and
§ The VoI Route own the rules computed here, with two additions the skill
text does not state: the threshold contract and the verdict for evidence
with no supportable ratio, which are the owner's rulings in
../decisions/009. This module encodes them and restates none. It reads no
record: `check_decision.py` parses a record and
asks this module what its numbers imply, and a person can do the same from
the command line with a JSON object (see `main`).

Every quantity is a `Fraction`, and every interval is closed, so a boundary
is decided by the numbers as stated and never by binary rounding.

Not shipped, not wired to the hook, and named by no agent-read sentence:
../decisions/007-evidence-sweep-and-loss-orientation.md gives the conditions
under which any of that could change.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from fractions import Fraction

Interval = tuple[Fraction, Fraction]
Losses = dict[str, tuple[Fraction, Fraction]]
ONE: Interval = (Fraction(1), Fraction(1))


def is_point(r: Interval) -> bool:
    return r[0] == r[1]


def meets(a: Interval, b: Interval) -> bool:
    """Closed intervals share a point; touching endpoints count (a tie is a flip)."""
    return a[0] <= b[1] and b[0] <= a[1]


def reciprocal(r: Interval) -> Interval:
    return (1 / r[1], 1 / r[0])


def product(ratios: tuple[Interval, ...]) -> Interval:
    low, high = ONE
    for lo, hi in ratios:
        low, high = low * lo, high * hi
    return (low, high)


def merge(intervals: list[Interval]) -> tuple[Interval, ...]:
    """The union of closed intervals as disjoint components, in order."""
    out: list[Interval] = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return tuple(out)


def orient(losses: Losses) -> tuple[str, str | None, Fraction | None]:
    """§ Numeric Policy's orientation.

    `losses` maps each of the two actions to its (loss if H, loss if not-H).
    Returns ``("indifferent", None, None)`` for equal vectors, or
    ``("dominated", winner, None)`` for a unique statewise winner.
    Otherwise returns ``(favored, other, r)``: favored has the lower loss when H is true,
    and r = [L(other,H) - L(favored,H)] / [L(favored,not-H) -
    L(other,not-H)], both differences positive.
    """
    (a, (a_h, a_n)), (b, (b_h, b_n)) = losses.items()
    if (a_h, a_n) == (b_h, b_n):
        return ("indifferent", None, None)
    if a_h <= b_h and a_n <= b_n:
        return ("dominated", a, None)
    if b_h <= a_h and b_n <= a_n:
        return ("dominated", b, None)
    favored, other = (a, b) if a_h < b_h else (b, a)
    f_h, f_n = losses[favored]
    o_h, o_n = losses[other]
    return (favored, other, (o_h - f_h) / (f_n - o_n))


def preferred_action(losses: Losses, posterior_odds: Fraction) -> str | None:
    """The action with the lower expected loss at these posterior odds of H,
    or None at an exact tie. The favored action wins above 1/r."""
    kind, winner, r = orient(losses)
    if r is None:
        return winner
    other = next(a for a in losses if a != kind)
    if posterior_odds > 1 / r:
        return kind
    if posterior_odds < 1 / r:
        return other
    return None


@dataclass(frozen=True)
class DecideInputs:
    """What the ordered verdict rule reads from a decide record.

    `prior` is the supported Prior odds, or None in the missing-support form,
    where `prior_class` stands in for it. `ratios` holds the supported
    likelihood ratios and `unquantified` counts the rows in the missing-ratio
    form. `threshold` is the stated Decision threshold or None for
    `none stated`; `loss_ratio` and `loss_range` are the Loss ratio and Loss
    range swept. `belief_grade` is False when any stated preference slot
    carries a class the loss rule does not accept.
    """

    prior: Interval | None
    prior_class: Interval
    ratios: tuple[Interval, ...] = ()
    unquantified: int = 0
    threshold: Interval | None = None
    loss_ratio: Interval | None = None
    loss_range: Interval | None = None
    belief_grade: bool = True


@dataclass(frozen=True)
class DecideResult:
    """What the ordered rule selects, and each quantity a record reports.

    `cutoffs` are the posterior odds at which a stated preference changes the
    action: the stated threshold and the reciprocal of each stated loss
    ratio, as disjoint components. `posterior` is taken at the stated prior
    with every supported ratio applied; with none supported it is the prior,
    un-updated. The prior clause sweeps the class together with the stated
    prior (`swept`), so a class that leaves the stated prior out flips the
    action when a crossover lies between them. A crossover has one
    component per cutoff: a flip point between two disjoint cutoffs is not
    one. `preferred` is `favored`, `other`, or None: which action the numbers
    prefer at every cutoff, when they prefer one.
    """

    verdict: str
    posterior: Interval
    cutoffs: tuple[Interval, ...]
    prior_crossovers: tuple[Interval, ...]
    swept: Interval
    loss_crossover: Interval
    evidence_crossovers: tuple[Interval, ...]
    capped: bool
    prior_flip: bool
    tie: bool
    preference_flip: bool
    evidence_flip: bool
    no_supported_ratio: bool
    preferred: str | None


def cutoffs_of(inputs: DecideInputs) -> tuple[Interval, ...]:
    stated = [inputs.threshold] if inputs.threshold else []
    stated += [reciprocal(r) for r in (inputs.loss_ratio, inputs.loss_range) if r]
    if not stated:
        raise ValueError("no decision preference: neither a threshold nor a loss ratio is stated")
    return merge(stated)


def decide(inputs: DecideInputs) -> DecideResult:
    """§ Numeric Policy's ordered verdict rule, after its statewise clauses.

    `indifferent` and `dominated` are decided from the losses alone (see
    `orient`) before any of this applies.
    """
    cutoffs = cutoffs_of(inputs)
    hull = (cutoffs[0][0], cutoffs[-1][1])
    one_cutoff = is_point(hull)
    lr = product(inputs.ratios)
    stated = inputs.prior or inputs.prior_class
    posterior = (stated[0] * lr[0], stated[1] * lr[1])

    prior_crossovers = tuple((k[0] / lr[1], k[1] / lr[0]) for k in cutoffs)

    # The class is swept together with the stated prior: a crossover inside
    # either, or between a stated prior and a class that leaves it out, is a
    # prior at which the action changes. A single point never flips on its own.
    swept = (min(inputs.prior_class[0], stated[0]), max(inputs.prior_class[1], stated[1]))
    prior_flip = not is_point(swept) and any(meets(c, swept) for c in prior_crossovers)
    tie = one_cutoff and is_point(swept) and is_point(lr) and posterior[0] == hull[0]
    preference_flip = not one_cutoff and meets(posterior, hull)
    evidence_flip = not is_point(lr) and any(meets(posterior, k) for k in cutoffs)
    no_supported_ratio = not inputs.ratios and inputs.unquantified > 0

    if not inputs.belief_grade:
        verdict = "loss-sensitive"
    elif prior_flip or tie:
        verdict = "prior-sensitive"
    elif preference_flip:
        verdict = "loss-sensitive"
    elif evidence_flip or no_supported_ratio:
        verdict = "evidence-sensitive"
    else:
        verdict = "robust"

    if posterior[0] > hull[1]:
        preferred = "favored"
    elif posterior[1] < hull[0]:
        preferred = "other"
    else:
        preferred = None
    return DecideResult(
        verdict=verdict,
        posterior=posterior,
        cutoffs=cutoffs,
        prior_crossovers=prior_crossovers,
        swept=swept,
        loss_crossover=reciprocal(posterior),
        evidence_crossovers=tuple((k[0] / stated[1], k[1] / stated[0]) for k in cutoffs),
        capped=not inputs.belief_grade,
        prior_flip=prior_flip,
        tie=tie,
        preference_flip=preference_flip,
        evidence_flip=evidence_flip,
        no_supported_ratio=no_supported_ratio,
        preferred=preferred,
    )


# --- § The VoI Route -------------------------------------------------------

Return = tuple[Fraction, Fraction]  # (P(return), P(H | return))


def expected_loss(losses: Losses, p: Fraction, action: str) -> Fraction:
    loss_h, loss_n = losses[action]
    return p * loss_h + (1 - p) * loss_n


def r0(losses: Losses, p: Fraction) -> Fraction:
    """Current minimum expected loss at P(H) = p."""
    return min(expected_loss(losses, p, a) for a in losses)


def signal_failures(p: Fraction, returns: list[Return]) -> list[str]:
    """The Signal model checks: a distribution over returns, each conditional
    probability in range, and the returns averaging back to the current P(H)."""
    failures = []
    if any(not 0 <= pr <= 1 for pr, _ in returns):
        failures.append("a return's probability lies outside [0, 1]")
    if sum(pr for pr, _ in returns) != 1:
        failures.append("the returns' probabilities do not sum to 1")
    if any(pr > 0 and not 0 <= ph <= 1 for pr, ph in returns):
        failures.append("a positive-probability return's P(H | return) lies outside [0, 1]")
    if sum(pr * ph for pr, ph in returns if pr > 0) != p:
        failures.append("the returns do not average back to the current P(H)")
    return failures


def r1(losses: Losses, returns: list[Return]) -> Fraction:
    """Expected minimum loss after the signal, the action chosen per return."""
    return sum((pr * r0(losses, ph) for pr, ph in returns if pr > 0), Fraction(0))


def gross_value(losses: Losses, p: Fraction, returns: list[Return]) -> Fraction:
    return r0(losses, p) - r1(losses, returns)


def perfect_information_value(losses: Losses, p: Fraction) -> Fraction:
    """R0 minus the expected loss of choosing the best action with the state known."""
    known = p * min(h for h, _ in losses.values()) + (1 - p) * min(n for _, n in losses.values())
    return r0(losses, p) - known


def upper_bound(losses: Losses) -> Fraction:
    """B: the largest perfect-information value over the unrestricted prior.

    The value is concave and piecewise linear in p with one kink, where the
    two actions' expected losses are equal; it is zero at p = 0 and p = 1.
    """
    (a_h, a_n), (b_h, b_n) = losses.values()
    slope = (a_h - a_n) - (b_h - b_n)
    if slope == 0:
        return Fraction(0)
    kink = (b_n - a_n) / slope
    return perfect_information_value(losses, kink) if 0 < kink < 1 else Fraction(0)


def voi_verdict(
    basis: str,
    *,
    net_values: tuple[Fraction, ...] = (),
    bound: Fraction | None = None,
    cost: Fraction | None = None,
) -> str:
    """The voi route's closed verdict set. `net_values` are the net values
    across the robustness class; an unknown full cost is `cost=None`."""
    if basis == "upper-bound":
        if bound is not None and cost is not None and cost >= bound:
            return "not-worth-it"
        return "upper-bound-only"
    if basis != "signal-model":
        raise ValueError(f"unknown value basis {basis!r}")
    if cost is None:
        return "break-even-only"
    if not net_values:
        raise ValueError("a signal-model verdict with a known cost needs its net values")
    if all(v > 0 for v in net_values):
        return "worth-it"
    if all(v <= 0 for v in net_values):
        return "not-worth-it"
    return "sensitive"


# --- command line ----------------------------------------------------------


_MAX_DIGITS = 30
_PLAIN_NUMBER = re.compile(rf"(?=[\d.]{{1,{_MAX_DIGITS + 1}}}$)\d+(\.\d+)?")


def _interval(value: object) -> Interval | None:
    if value is None:
        return None
    low, high = value if isinstance(value, list) else (value, value)
    for end in (low, high):
        # A bound of this module's own, so the refusal does not rest on the
        # interpreter's integer-conversion limit.
        if not isinstance(end, str) or not _PLAIN_NUMBER.fullmatch(end):
            raise ValueError(f"not a plain decimal of at most {_MAX_DIGITS} digits: {end!r}")
    interval = (Fraction(low), Fraction(high))
    if interval[0] > interval[1] or interval[0] <= 0:
        raise ValueError(f"not a positive ordered range: {value!r}")
    return interval


def _show(value: object) -> object:
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, tuple):
        return [_show(v) for v in value]
    return value


def _no_constant(name: str) -> None:
    raise ValueError(f"{name} is not a number this arithmetic takes")


def main(argv: list[str]) -> int:
    """Read one JSON object of decide inputs on stdin, or as the one argument.

    Numbers are decimals or two-element ``[low, high]`` ranges, written as
    strings or JSON numbers: ``{"prior": 2, "prior_class": [1, 4], "ratios":
    [[0.5, 2]], "unquantified": 0, "threshold": null, "loss_ratio": 1,
    "loss_range": 1, "belief_grade": true}``. Prints the result as JSON.

    Every number is read exactly, as written, and never through a float. The
    inputs are taken as given: a threshold that is a loss ratio's reciprocal
    only to the precision displayed is `check_decision.py`'s to reconcile
    before it calls `decide`, and here it is a second cutoff.
    """
    try:
        text = argv[1] if len(argv) > 1 else sys.stdin.read()
        raw = json.loads(text, parse_float=str, parse_int=str, parse_constant=_no_constant)
        if not isinstance(raw, dict):
            raise TypeError("the input is not a JSON object")
        if raw.get("prior_class") is None:
            raise ValueError("prior_class is required")
        ratios = raw.get("ratios", [])
        if not isinstance(ratios, list) or any(r is None for r in ratios):
            raise ValueError("ratios is a list of numbers or ranges, with no null entry")
        belief_grade = raw.get("belief_grade", True)
        if not isinstance(belief_grade, bool):
            raise TypeError("belief_grade is true or false")
        count = raw.get("unquantified", "0")
        if not isinstance(count, str) or not count.isdigit():
            raise ValueError("unquantified is a count: a non-negative whole number")
        unquantified = int(count)
        inputs = DecideInputs(
            prior=_interval(raw.get("prior")),
            prior_class=_interval(raw["prior_class"]),
            ratios=tuple(_interval(r) for r in ratios),
            unquantified=unquantified,
            threshold=_interval(raw.get("threshold")),
            loss_ratio=_interval(raw.get("loss_ratio")),
            loss_range=_interval(raw.get("loss_range")),
            belief_grade=belief_grade,
        )
        result = decide(inputs)
        shown = json.dumps({k: _show(v) for k, v in vars(result).items()}, indent=2)
    except (
        ArithmeticError,
        AttributeError,
        KeyError,
        TypeError,
        ValueError,
    ) as exc:
        print(f"UNVERIFIABLE: {exc}", file=sys.stderr)
        return 2
    print(shown)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
