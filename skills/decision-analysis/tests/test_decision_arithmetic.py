"""Tests for decision_arithmetic.py.

The ordered rule is checked against an oracle that shares none of its
interval algebra: the oracle evaluates the preferred action at individual
points and asks, in the rule's own words, whether varying one input changes
it. Known answers worked by hand anchor both.
"""

from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction as F
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decision_arithmetic as da


def iv(low, high=None):
    return (F(str(low)), F(str(low if high is None else high)))


# --- the oracle --------------------------------------------------------------


def _sign(x: F) -> int:
    return (x > 0) - (x < 0)


def _within(points: set[F], interval) -> list[F]:
    return sorted(p for p in points if interval[0] <= p <= interval[1])


def oracle(inputs) -> str:  # noqa: PLR0911 -- one return per clause of the ordered rule
    """The verdict, by evaluating the action at points.

    The action at posterior odds q*l against cutoff c is the sign of
    q*l - c: favored above, the other action below, neither at zero. Each
    interval is sampled at its endpoints and at every point where some
    combination of the other inputs' endpoints puts the posterior exactly on
    a cutoff, which is every place a sign can change.
    """
    stated = inputs.prior or inputs.prior_class
    lr_rows = inputs.ratios or (iv(1),)
    lr_ends = {
        (lo, hi)
        for lo, hi in [
            (
                _prod(choice[0] for choice in combo),
                _prod(choice[0] for choice in combo),
            )
            for combo in itertools.product(*[[(r[0],), (r[1],)] for r in lr_rows])
        ]
    }
    lr_lo, lr_hi = min(lo for lo, _ in lr_ends), max(hi for _, hi in lr_ends)
    cut_parts = [inputs.threshold] if inputs.threshold else []
    cut_parts += [(1 / r[1], 1 / r[0]) for r in (inputs.loss_ratio, inputs.loss_range) if r]
    cut_ends = {e for part in cut_parts for e in part}
    prior_ends = set(inputs.prior_class) | set(stated)

    lr_pts = {lr_lo, lr_hi} | {c / q for c in cut_ends for q in prior_ends}
    lrs = _within(lr_pts, (lr_lo, lr_hi))
    cuts = sorted(
        c
        for c in cut_ends | {q * el for q in prior_ends for el in lrs}
        if any(part[0] <= c <= part[1] for part in cut_parts)
    )
    # The prior clause sweeps the class together with the stated prior.
    swept = (min(prior_ends), max(prior_ends))
    cls = _within(prior_ends | {c / el for c in cuts for el in lrs}, swept)
    stated_pts = _within(set(stated) | {c / el for c in cuts for el in lrs}, stated)

    def varies(signs) -> bool:
        signs = set(signs)
        return len(signs) > 1

    if not inputs.belief_grade:
        return "loss-sensitive"
    if len(cls) == 1 and len(lrs) == 1 and len(cuts) == 1 and cls[0] * lrs[0] == cuts[0]:
        return "prior-sensitive"  # the exact tie
    # A genuine range that reaches a cutoff flips there, endpoint included.
    if len(cls) > 1 and any(
        varies(_sign(q * el - c) for q in cls) or 0 in {_sign(q * el - c) for q in cls}
        for el in lrs
        for c in cuts
    ):
        return "prior-sensitive"
    if len(cuts) > 1 and any(
        varies(_sign(q * el - c) for c in cuts) or 0 in {_sign(q * el - c) for c in cuts}
        for q in stated_pts
        for el in lrs
    ):
        return "loss-sensitive"
    if len(lrs) > 1 and any(
        varies(_sign(q * el - c) for el in lrs) or 0 in {_sign(q * el - c) for el in lrs}
        for q in stated_pts
        for c in cuts
    ):
        return "evidence-sensitive"
    if not inputs.ratios and inputs.unquantified:
        return "evidence-sensitive"
    return "robust"


def _prod(values) -> F:
    out = F(1)
    for v in values:
        out *= v
    return out


# --- generated cases ---------------------------------------------------------

PRIORS = [iv("0.5"), iv(1), iv(2), None]
CLASSES = [None, iv("0.5", 2), iv("0.25", "0.4"), iv(1, 4)]  # None: the prior itself
RATIOS = [(iv(1),), (iv("0.5", 2),), (iv(2),), (iv(2), iv("0.25", "0.5")), ()]
THRESHOLDS = [None, iv(1), iv("0.8", "1.2"), iv("0.1"), iv(2, 4), iv(1, 2)]
LOSS_RATIOS = [iv(1), iv(2)]
LOSS_RANGES = [None, iv("0.5", 2), iv(4, 10)]  # None: the loss ratio itself


def _cases():
    for prior, cls, ratios, thr, loss, losses in itertools.product(
        PRIORS, CLASSES, RATIOS, THRESHOLDS, LOSS_RATIOS, LOSS_RANGES
    ):
        if prior is None and cls is None:
            continue
        yield da.DecideInputs(
            prior=prior,
            prior_class=cls or prior,
            ratios=ratios,
            unquantified=0 if ratios else 1,
            threshold=thr,
            loss_ratio=loss,
            loss_range=losses or loss,
        )


CASES = list(_cases())
MIN_CASES = 2000
MIN_ROBUST = 100


def test_the_generated_cases_cover_every_verdict():
    verdicts = {da.decide(c).verdict for c in CASES}
    assert verdicts == {"robust", "prior-sensitive", "loss-sensitive", "evidence-sensitive"}
    assert len(CASES) > MIN_CASES


def test_the_ordered_rule_agrees_with_the_pointwise_oracle():
    disagreements = [
        (c, da.decide(c).verdict, oracle(c)) for c in CASES if da.decide(c).verdict != oracle(c)
    ]
    assert disagreements == []


def test_the_oracle_is_not_the_implementation():
    # A known positive for the comparison above: an oracle that could not
    # disagree would verify nothing. Posterior odds 0.5 sit in the gap between
    # the stated threshold 0.1 and the loss-implied cutoff 1, so the action
    # depends on which preference governs; an implementation that tested each
    # cutoff alone would call this robust.
    gap = da.DecideInputs(
        prior=iv("0.5"),
        prior_class=iv("0.5"),
        ratios=(iv(1),),
        threshold=iv("0.1"),
        loss_ratio=iv(1),
        loss_range=iv(1),
    )
    assert oracle(gap) == "loss-sensitive"
    assert da.decide(gap).verdict == "loss-sensitive"


# --- known answers -----------------------------------------------------------


def _decide(**kw):
    kw.setdefault("prior_class", kw.get("prior"))
    kw.setdefault("ratios", (iv(1),))
    kw.setdefault("loss_ratio", iv(1))
    kw.setdefault("loss_range", kw["loss_ratio"])
    return da.decide(da.DecideInputs(**kw))


def test_a_threshold_range_the_posterior_sits_inside_is_loss_sensitive():
    # Issue #169: posterior odds 1, threshold 0.8-1.2, every other input a point.
    r = _decide(prior=iv(1), threshold=iv("0.8", "1.2"))
    assert r.verdict == "loss-sensitive"
    assert r.preference_flip
    assert not r.prior_flip
    assert not r.tie
    assert r.loss_crossover == iv(1)
    assert r.preferred is None


@pytest.mark.parametrize(
    ("threshold", "verdict"),
    [
        (iv(1, "1.2"), "loss-sensitive"),  # the range touches the posterior at an endpoint
        (iv("1.1", "1.2"), "robust"),  # strictly separated
        (iv(1), "prior-sensitive"),  # an equal-endpoint range is a point: the exact tie
    ],
)
def test_threshold_range_boundaries(threshold, verdict):
    # The loss ratio is the threshold's own reciprocal, so the two stated
    # preferences are one cutoff set and only the range itself is under test.
    r = _decide(prior=iv(1), threshold=threshold, loss_ratio=da.reciprocal(threshold))
    assert r.cutoffs == (threshold,)
    assert r.verdict == verdict


def test_a_separated_threshold_still_conflicts_with_a_loss_ratio_that_implies_another():
    # Threshold 1.1-1.2 beside a loss ratio of 1 (cutoff 1): posterior odds 1
    # sit on the loss-implied cutoff and below the stated one.
    r = _decide(prior=iv(1), threshold=iv("1.1", "1.2"), loss_ratio=iv(1))
    assert r.cutoffs == (iv(1), iv("1.1", "1.2"))
    assert r.verdict == "loss-sensitive"


def test_conflicting_preferences_that_agree_on_the_action_stay_robust():
    # Threshold 0.1 and loss-implied cutoff 1: posterior odds 2 are above both.
    r = _decide(prior=iv(2), threshold=iv("0.1"))
    assert r.verdict == "robust"
    assert r.cutoffs == (iv("0.1"), iv(1))
    assert r.preferred == "favored"


def test_a_prior_class_in_the_gap_between_cutoffs_does_not_flip_on_the_prior():
    # The class 0.4-0.6 contains neither cutoff, so the prior cannot flip the
    # action; the two preferences still disagree across all of it.
    r = _decide(prior=iv("0.5"), prior_class=iv("0.4", "0.6"), threshold=iv("0.1"))
    assert not r.prior_flip
    assert r.verdict == "loss-sensitive"


def test_no_supported_ratio_is_evidence_sensitive_with_the_hypothetical_crossover():
    # Issue #168: supported prior odds 2, belief-grade loss ratio 1, the one
    # evidence row unquantified. The ratio that would flip the action is 0.5.
    r = _decide(prior=iv(2), ratios=(), unquantified=1)
    assert r.verdict == "evidence-sensitive"
    assert r.no_supported_ratio
    assert r.posterior == iv(2)  # the prior, un-updated
    assert r.evidence_crossovers == (iv("0.5"),)
    assert r.preferred == "favored"


def test_no_supported_ratio_does_not_outrank_the_earlier_clauses():
    capped = _decide(prior=iv(2), ratios=(), unquantified=1, belief_grade=False)
    assert capped.verdict == "loss-sensitive"
    by_prior = _decide(prior=iv(2), prior_class=iv("0.5", 4), ratios=(), unquantified=1)
    assert by_prior.verdict == "prior-sensitive"
    by_loss = _decide(prior=iv(2), ratios=(), unquantified=1, loss_range=iv("0.25", 1))
    assert by_loss.verdict == "loss-sensitive"
    tie = _decide(prior=iv(1), ratios=(), unquantified=1)
    assert tie.verdict == "prior-sensitive"


def test_no_supported_prior_and_no_supported_ratio_never_reaches_robust():
    r = _decide(prior=None, prior_class=iv(2, 4), ratios=(), unquantified=2)
    assert r.verdict == "evidence-sensitive"
    assert r.evidence_crossovers == (iv("0.25", "0.5"),)


def test_a_supported_ratio_beside_an_unquantified_item_is_applied():
    r = _decide(prior=iv(1), ratios=(iv(4),), unquantified=1)
    assert r.posterior == iv(4)
    assert r.verdict == "robust"


def test_a_ratio_range_that_crosses_the_cutoff_is_evidence_sensitive():
    r = _decide(prior=iv(1), ratios=(iv("0.1", 10),))
    assert r.verdict == "evidence-sensitive"
    assert r.evidence_crossovers == (iv(1),)


def test_decimal_boundaries_are_exact():
    # 0.1 * 3 is 0.3 exactly, which binary floating point does not say.
    tie = _decide(
        prior=iv("0.1"), ratios=(iv(3),), threshold=iv("0.3"), loss_ratio=da.reciprocal(iv("0.3"))
    )
    assert tie.tie
    assert tie.verdict == "prior-sensitive"
    assert _decide(prior=iv("0.999", "1.001"), threshold=iv(1)).verdict == "prior-sensitive"


def test_orientation_reads_a_ratio_of_differences():
    losses = {"ship": (F(10), F(0)), "hold": (F(1), F(1))}
    assert da.orient(losses) == ("hold", "ship", F(9))
    assert da.preferred_action(losses, F(1, 9)) is None
    assert da.preferred_action(losses, F(1, 8)) == "hold"
    assert da.preferred_action(losses, F(1, 10)) == "ship"
    assert da.orient({"a": (F(1), F(1)), "b": (F(1), F(1))})[0] == "indifferent"
    assert da.orient({"a": (F(1), F(1)), "b": (F(2), F(1))})[:2] == ("dominated", "a")


def test_no_stated_preference_is_an_error():
    with pytest.raises(ValueError, match="no decision preference"):
        da.decide(da.DecideInputs(prior=iv(1), prior_class=iv(1)))


# --- § The VoI Route -----------------------------------------------------------

UNVERIFIABLE = 2  # the exit code check_decision.py uses for an unreadable input
LOSSES = {"act": (F(0), F(10)), "wait": (F(40), F(0))}  # (loss if H, loss if not-H)


def test_r0_and_r1_by_enumeration():
    p = F(1, 5)
    # act: 0.8 * 10 = 8; wait: 0.2 * 40 = 8.
    assert da.r0(LOSSES, p) == F(8)
    # A signal that returns "high" 30% of the time with P(H | high) = 1/2 and
    # "low" 70% with P(H | low) = 1/14: 0.3 * 0.5 + 0.7 / 14 = 0.2.
    returns = [(F(3, 10), F(1, 2)), (F(7, 10), F(1, 14))]
    assert da.signal_failures(p, returns) == []
    # high: act 5, wait 20 -> 5; low: act 130/14, wait 40/14 -> 20/7.
    assert da.r1(LOSSES, returns) == F(3, 10) * 5 + F(7, 10) * F(20, 7)
    assert da.gross_value(LOSSES, p, returns) == F(8) - F(7, 2)


@pytest.mark.parametrize(
    ("returns", "fragment"),
    [
        ([(F(1, 2), F(1, 2)), (F(1, 4), F(0))], "do not sum to 1"),
        ([(F(3, 2), F(1, 5)), (F(-1, 2), F(1, 5))], "outside [0, 1]"),
        ([(F(1, 2), F(3, 2)), (F(1, 2), F(-11, 10))], "P(H | return) lies outside"),
        ([(F(1, 2), F(1, 2)), (F(1, 2), F(1, 2))], "do not average back"),
    ],
)
def test_an_incoherent_signal_model_is_reported(returns, fragment):
    assert any(fragment in f for f in da.signal_failures(F(1, 5), returns))


def test_perfect_information_value_and_the_unrestricted_bound():
    p = F(1, 5)
    # Known state: H -> act (0), not-H -> wait (0), so the value is R0 itself.
    assert da.perfect_information_value(LOSSES, p) == F(8)
    # The two expected losses cross at p = 1/5, where the value peaks.
    assert da.upper_bound(LOSSES) == F(8)
    grid = [da.perfect_information_value(LOSSES, F(i, 1000)) for i in range(1001)]
    assert max(grid) == da.upper_bound(LOSSES)
    # Not max(loss) - min(loss), which the skill forbids as the bound.
    assert da.upper_bound(LOSSES) != max(h for h, _ in LOSSES.values())
    dominated = {"a": (F(1), F(1)), "b": (F(2), F(3))}
    assert da.upper_bound(dominated) == 0


def test_the_bound_matches_a_grid_on_an_asymmetric_matrix():
    losses = {"ship": (F(10), F(0)), "hold": (F(1), F(1))}
    grid = [da.perfect_information_value(losses, F(i, 900)) for i in range(901)]
    assert max(grid) == da.upper_bound(losses)  # the kink p = 1/10 is on the grid


@pytest.mark.parametrize(
    ("kwargs", "verdict"),
    [
        ({"basis": "upper-bound", "bound": F(50), "cost": F(50)}, "not-worth-it"),
        ({"basis": "upper-bound", "bound": F(50), "cost": F(49)}, "upper-bound-only"),
        ({"basis": "upper-bound", "bound": None, "cost": F(1)}, "upper-bound-only"),
        ({"basis": "upper-bound", "bound": F(50), "cost": None}, "upper-bound-only"),
        ({"basis": "signal-model", "net_values": (F(1),), "cost": None}, "break-even-only"),
        ({"basis": "signal-model", "net_values": (F(1), F(2)), "cost": F(1)}, "worth-it"),
        ({"basis": "signal-model", "net_values": (F(0), F(-2)), "cost": F(1)}, "not-worth-it"),
        ({"basis": "signal-model", "net_values": (F(1), F(0)), "cost": F(1)}, "sensitive"),
    ],
)
def test_the_voi_verdict_set(kwargs, verdict):
    assert da.voi_verdict(**kwargs) == verdict


# --- command line --------------------------------------------------------------


def test_the_command_line_reads_json_and_prints_the_result(capsys):
    payload = {"prior": 2, "prior_class": 2, "unquantified": 1, "loss_ratio": 1, "loss_range": 1}
    assert da.main(["decision_arithmetic.py", json.dumps(payload)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["verdict"] == "evidence-sensitive"
    assert out["evidence_crossovers"] == [["1/2", "1/2"]]


@pytest.mark.parametrize(
    "payload", ['{"prior": 2}', '{"prior_class": [2, 1], "loss_ratio": 1}', "not json", "{}"]
)
def test_the_command_line_fails_closed_on_bad_input(payload, capsys):
    assert da.main(["decision_arithmetic.py", payload]) == UNVERIFIABLE
    assert "UNVERIFIABLE" in capsys.readouterr().err


# --- review 2026-12-12 (Codex): what the clause-by-clause oracle cannot see ---


def _points(inputs):
    """Every (prior, ratio, cutoff) corner of the stated inputs, with the
    stated prior beside the swept class."""
    stated = inputs.prior or inputs.prior_class
    priors = set(inputs.prior_class) | set(stated)
    lr = da.product(inputs.ratios)
    cuts = {e for k in da.cutoffs_of(inputs) for e in k}
    return itertools.product(priors, set(lr), cuts)


def test_robust_means_one_action_at_every_corner():
    """An invariant stated on the verdict's meaning, not on the rule's clauses:
    a `robust` result prefers one action, strictly, at every corner of the
    prior class, the stated prior, the ratio ranges, and the cutoffs. The
    oracle above mirrors the rule clause by clause and so shares its reading
    of each clause; this does not."""
    robust = 0
    for inputs in CASES:
        r = da.decide(inputs)
        if r.verdict != "robust":
            continue
        robust += 1
        signs = {_sign(q * el - c) for q, el, c in _points(inputs)}
        assert signs in ({1}, {-1}), inputs
        assert r.preferred == ("favored" if signs == {1} else "other"), inputs
    assert robust > MIN_ROBUST


def _corner_prior_flip(inputs) -> bool:
    """A sufficient condition for a prior flip, read off the corners with no
    interval reasoning: at some fixed ratio endpoint and cutoff endpoint, two
    of the stated-prior and class endpoints prefer different actions."""
    stated = inputs.prior or inputs.prior_class
    priors = set(inputs.prior_class) | set(stated)
    lr = da.product(inputs.ratios)
    cuts = {e for k in da.cutoffs_of(inputs) for e in k}
    return any(len({_sign(q * el - c) for q in priors}) > 1 for el in set(lr) for c in cuts)


def test_a_prior_flip_at_any_corner_outranks_every_later_clause():
    """Precedence, stated on the rule's meaning: whatever else the stated
    posterior shows, a prior that changes the action at a fixed ratio and
    cutoff makes the record `prior-sensitive` under belief-grade preferences."""
    flips = 0
    for inputs in CASES:
        if inputs.belief_grade and _corner_prior_flip(inputs):
            flips += 1
            assert da.decide(inputs).verdict == "prior-sensitive", inputs
    assert flips > MIN_ROBUST


def test_a_class_that_leaves_the_stated_prior_out_flips_when_they_disagree():
    # Stated prior 1 prefers the favored action at cutoff 0.5; every prior in
    # 0.25-0.4 prefers the other.
    r = _decide(prior=iv(1), prior_class=iv("0.25", "0.4"), loss_ratio=iv(2), loss_range=iv(2))
    assert r.verdict == "prior-sensitive"
    agree = _decide(prior=iv(1), prior_class=iv("0.6", "0.8"), loss_ratio=iv(2), loss_range=iv(2))
    assert agree.verdict == "robust"


def test_prior_precedence_holds_when_the_posterior_shows_another_sensitivity():
    # Review 2026-12-12, round 2. Stated posterior 0.3 sits between cutoffs
    # 0.2 and 0.5 (a preference flip), and the class 0.6-0.8 crosses 0.5.
    between = _decide(
        prior=iv("0.3"), prior_class=iv("0.6", "0.8"), threshold=iv("0.2"), loss_ratio=iv(2)
    )
    assert between.preference_flip
    assert between.verdict == "prior-sensitive"
    # A ratio range that straddles the cutoff at the stated prior, and a class
    # on the far side of it at a ratio of 1.
    ranged = _decide(prior=iv("0.5"), prior_class=iv(2, 3), ratios=(iv(1, 3),), loss_ratio=iv(1))
    assert ranged.evidence_flip
    assert ranged.verdict == "prior-sensitive"
    # A tie at one of two cutoffs, with a class around it: the prior clause first.
    tied = _decide(
        prior=iv("0.2"), prior_class=iv("0.1", "0.3"), threshold=iv("0.2"), loss_ratio=iv(2)
    )
    assert tied.verdict == "prior-sensitive"


@pytest.mark.parametrize(
    "payload",
    [
        "[1, 2]",
        '{"prior": 2, "prior_class": null, "loss_ratio": 1}',
        '{"prior_class": 2, "loss_ratio": 1, "ratios": [null]}',
        '{"prior_class": 2, "loss_ratio": 1, "belief_grade": "false"}',
        '{"prior_class": 2, "loss_ratio": 1, "unquantified": -1}',
        # Review 2026-12-12, round 3.
        '{"prior_class": 2, "loss_ratio": 1, "unquantified": true}',
        '{"prior_class": 2, "loss_ratio": 1, "unquantified": Infinity}',
        '{"prior_class": 2, "loss_ratio": 1, "unquantified": 1.5}',
        '{"prior_class": NaN, "loss_ratio": 1}',
        '{"prior_class": 1e4500, "loss_ratio": 1}',
        # Round 4: refused by this module's own bound, exponents included.
        '{"prior_class": 1e40, "loss_ratio": 1}',
        '{"prior_class": 2, "loss_ratio": 1' + "0" * 40 + "}",
        '{"prior_class": -2, "loss_ratio": 1}',
    ],
)
def test_the_command_line_refuses_malformed_input(payload, capsys):
    assert da.main(["decision_arithmetic.py", payload]) == UNVERIFIABLE
    assert "UNVERIFIABLE" in capsys.readouterr().err


def test_an_evidence_crossover_is_never_between_two_disjoint_cutoffs():
    r = _decide(prior=iv(2), ratios=(), unquantified=1, threshold=iv("0.2"), loss_ratio=iv(1))
    assert r.evidence_crossovers == (iv("0.1"), iv("0.5"))
    assert not any(c[0] <= F("0.3") <= c[1] for c in r.evidence_crossovers)


def test_the_command_line_reads_decimals_exactly(capsys):
    payload = '{"prior": 1.00000000000000001, "prior_class": 1.00000000000000001, "loss_ratio": 1}'
    assert da.main(["decision_arithmetic.py", payload]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["verdict"] == "robust"  # a float would round the prior to 1, an exact tie
