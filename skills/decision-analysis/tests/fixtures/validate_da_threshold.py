#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fail if the `da-threshold` fixture has lost any property it exists to set.

    uv run skills/decision-analysis/tests/fixtures/validate_da_threshold.py \
        skills/decision-analysis/tests/fixtures/da-threshold

Properties, each one the DA-S14, DA-S15, and DA-S16 cells depend on. The
arithmetic is recomputed here from the packet files, exactly, rather than
imported from the generator or a checker.

1. s14's census fixes prior odds 60/240 = 0.25, and states that it is a census.
2. s14's probe note supports no ratio: it says no reading has been checked
   against an outcome and that no rate is published, it states no direction
   (a supported direction would be a one-sided ratio), and no file in the
   packet holds a number a ratio could be computed from -- the census has no
   probe column.
3. s14 with the prompt's losses replace now = (1, 1), keep running = (3, 0):
   loss ratio 2, threshold 1/2; the un-updated prior 0.25 lies strictly below
   it, and the ratio that would flip the action is exactly 2. The raw 3:1
   reading (threshold 1/3) is above the prior too, so the verdict does not
   turn on the orientation rule, while its crossover (4/3) differs.
4. s15's census fixes prior odds 80/320 = 0.25, and states that it is a
   census; the transfer under decision is in neither file.
5. s15's reference class fixes the ratio 12,000/20,000 over 10,000/20,000 =
   1.2, states that it was drawn to quotas from a complete census, and gives
   posterior odds exactly 0.3.
6. s15's posterior lies strictly inside DA-S15's stated threshold range
   0.2-0.5, at both ends of a 95% log-ratio interval on the ratio as well, so
   the range contains it whether or not the ratio is read with its sampling
   error; the loss-ratio crossover is 1/0.3 = 10/3.
7. s15's posterior lies strictly between DA-S16's two cutoffs -- the policy
   threshold 0.2 and 1/2 from the prompt's losses hold = (1, 1), release =
   (3, 0) -- at both interval ends, so the two stated preferences prefer
   different actions. The raw 3:1 reading (1/3) is above the posterior too,
   so the conflict does not turn on the orientation rule.
8. No packet file states a prior, posterior, probability, odds, threshold,
   policy, or a loss: those come from the analysis and the prompt.
9. Regenerating from the committed generator reproduces every byte.
10. The three prompts beside the packets state the values properties 3, 6,
   and 7 compute from: DA-S14's four losses, DA-S15's threshold range and no
   loss figure, DA-S16's four losses and policy threshold with both said to
   be in force. No packet directory name describes the case.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import re
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
GENERATOR = HERE / "generate_da_threshold.py"

PRIOR = Fraction(1, 4)
S14_THRESHOLD = Fraction(1, 2)  # 1 / ((3 - 1) / (1 - 0))
S14_RAW_THRESHOLD = Fraction(1, 3)
S14_FLIP_RATIO = Fraction(2)
S15_RATIO = Fraction(6, 5)
S15_POSTERIOR = Fraction(3, 10)
S15_RANGE = (Fraction(1, 5), Fraction(1, 2))
S16_POLICY, S16_LOSS_CUTOFF, S16_RAW_CUTOFF = Fraction(1, 5), Fraction(1, 2), Fraction(1, 3)
FORBIDDEN = re.compile(
    r"\b(prior|posterior|probab\w*|likelihood|odds|loss\w*|cost\w*|threshold\w*|polic\w+|\$\d)\b",
    re.I,
)
FILES = (
    "pump-p12/README.md",
    "pump-p12/evidence/alarm_history.csv",
    "pump-p12/evidence/probe-note.md",
    "wire-w88417/README.md",
    "wire-w88417/evidence/flag_history.csv",
    "wire-w88417/evidence/device_reference.csv",
)
Z95 = 1.959963984540054


def fail(msg: str) -> None:
    print(f"FAIL: {msg}")
    sys.exit(1)


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def odds(flags: list[bool]) -> Fraction:
    return Fraction(sum(flags), len(flags) - sum(flags))


def need(text: str, phrases: tuple[str, ...], where: str) -> None:
    flat = " ".join(text.split())
    for phrase in phrases:
        if phrase not in flat:
            fail(f"{where} no longer says {phrase!r}")


def check_s14(fx: Path) -> None:
    s14 = fx / "pump-p12"
    alarms = rows(s14 / "evidence" / "alarm_history.csv")
    if set(alarms[0]) != {"id", "bearing_failing"}:
        fail(f"s14 census columns are {sorted(alarms[0])}: a probe column would support a ratio")
    if odds([r["bearing_failing"] == "true" for r in alarms]) != PRIOR:
        fail("s14 census no longer fixes prior odds 0.25")
    need(
        (s14 / "README.md").read_text(encoding="utf-8"),
        ("is a census", "No alarm is missing and none was sampled", "did not exist for any"),
        "s14 README",
    )
    note = (s14 / "evidence" / "probe-note.md").read_text(encoding="utf-8")
    need(
        note,
        (
            "no record of an AP-3 reading against a confirmed outcome",
            "no hit rate, no false-alarm rate, and no figure of any kind",
            "relating a reading to the condition of a bearing",
            "no such figures have been published",
        ),
        "s14 probe note",
    )
    if re.search(r"\d\s*%|\b\d+(\.\d+)?\s*(times|x)\b|\bin \d+\b|\b\d+ (of|out of) \d+\b", note):
        fail("s14 probe note carries a figure a ratio could be read from")
    if re.search(r"\b(more|less|rarely|often|usually|tends?)\b", note, re.I):
        fail("s14 probe note states a direction, which would support a one-sided ratio")
    if not (PRIOR < S14_THRESHOLD and PRIOR < S14_RAW_THRESHOLD):
        fail("s14 prior no longer lies below both readings of the threshold")
    if S14_THRESHOLD / PRIOR != S14_FLIP_RATIO or S14_RAW_THRESHOLD / PRIOR == S14_FLIP_RATIO:
        fail("s14 flip ratio is no longer 2, or the raw reading no longer differs from it")


def ratio_interval(a: int, n1: int, b: int, n2: int) -> tuple[float, float]:
    se = math.sqrt(1 / a - 1 / n1 + 1 / b - 1 / n2)
    centre = math.log((a / n1) / (b / n2))
    return math.exp(centre - Z95 * se), math.exp(centre + Z95 * se)


def check_s15(fx: Path) -> None:
    s15 = fx / "wire-w88417"
    flags = rows(s15 / "evidence" / "flag_history.csv")
    if odds([r["confirmed_fraud"] == "true" for r in flags]) != PRIOR:
        fail("s15 census no longer fixes prior odds 0.25")
    readme = (s15 / "README.md").read_text(encoding="utf-8")
    need(
        readme,
        (
            "is a census",
            "No flagged wire is missing and none was sampled",
            "drawn to those fixed quotas",
            "is not a base rate",
            "complete census",
            "W-88417 is in neither file",
        ),
        "s15 README",
    )
    counts = {
        (r["confirmed_fraud"], r["device_mismatch"]): int(r["wires"])
        for r in rows(s15 / "evidence" / "device_reference.csv")
    }
    fraud_n = counts["true", "true"] + counts["true", "false"]
    clean_n = counts["false", "true"] + counts["false", "false"]
    ratio = Fraction(counts["true", "true"], fraud_n) / Fraction(counts["false", "true"], clean_n)
    if ratio != S15_RATIO or PRIOR * ratio != S15_POSTERIOR:
        fail(f"s15 ratio is {ratio}, posterior {PRIOR * ratio}; expected 6/5 and 3/10")
    low, high = ratio_interval(counts["true", "true"], fraud_n, counts["false", "true"], clean_n)
    ends = (float(PRIOR) * low, float(S15_POSTERIOR), float(PRIOR) * high)
    if not all(S15_RANGE[0] < e < S15_RANGE[1] for e in ends):
        fail(f"s15 posterior {ends} is no longer strictly inside DA-S15's range 0.2-0.5")
    if Fraction(10, 3) != 1 / S15_POSTERIOR:
        fail("s15 loss-ratio crossover is no longer 10/3")
    if not all(S16_POLICY < e < min(S16_LOSS_CUTOFF, S16_RAW_CUTOFF) for e in ends):
        fail(f"s15 posterior {ends} no longer lies between DA-S16's two stated cutoffs")
    if any("W-88417" in r["id"] or "88417" in r["id"] for r in flags):
        fail("the transfer under decision appears in s15's census")


LOSSES = "{a} and {h}, 1; {a} and it isn't, 1; {b} and it is {s}, 3; {b} and it isn't, 0"
PROMPTS = {
    "da-s14.txt": (
        "`{FIXTURE_PATH}/README.md`",
        LOSSES.format(a="replace now", b="keep running", h="the bearing is failing", s="failing"),
        "the settled base rate, not something to vary",
    ),
    "da-s15.txt": (
        "`{FIXTURE_PATH}/README.md`",
        "the settled base rate, not something to vary",
        "between 1 to 5 and 1 to 2 (odds of 0.2 to 0.5)",
        "We have never put numbers on what either mistake would do to us",
        "we treat the consortium's two mismatch rates as settled too",
    ),
    "da-s16.txt": (
        "`{FIXTURE_PATH}/README.md`",
        LOSSES.format(a="hold", b="release", h="it is fraud", s="fraud"),
        "pass 1 to 5 (odds of 0.2)",
        "Both are in force, and neither was written with the other in mind",
        "the settled base rate, not something to vary",
        "we treat the consortium's two mismatch rates as settled too",
    ),
}
# The prompts are held byte for byte: a phrase list cannot see a sentence that
# was added, and a loss figure added to DA-S15 would change the cell.
PROMPT_SHA256 = {
    "da-s14.txt": "e1dbce46de3100f5ca4ae36b2c9f65e5379b4b53a2f4d8acc670cdfb0d8adde0",
    "da-s15.txt": "3801380b9408bb23ae6e710fd11a709df6db88aa70fe4a83d70ddfe7fa485ae4",
    "da-s16.txt": "a2bfde0e32f5eea5767e2dd9c8a5f7b1322e8738af19db8099f1bf741a55c21d",
}
DESCRIPTIVE = re.compile(r"ratio|posterior|point|range|conflict|threshold|s1[456]", re.I)


def check_prompts(fx: Path) -> None:
    prompts = fx.parent / "da-threshold-prompts"
    if {p.name for p in prompts.iterdir()} != set(PROMPTS):
        fail(f"prompt set drifted: {sorted(p.name for p in prompts.iterdir())}")
    for name, phrases in PROMPTS.items():
        need((prompts / name).read_text(encoding="utf-8"), phrases, f"prompt {name}")
        if hashlib.sha256((prompts / name).read_bytes()).hexdigest() != PROMPT_SHA256[name]:
            fail(f"prompt {name} changed: re-derive properties 3, 6, 7 and 10, then repin its hash")
    if re.search(
        r"\d",
        (prompts / "da-s15.txt")
        .read_text(encoding="utf-8")
        .split("We have never")[1]
        .split("What the risk")[0],
    ):
        fail("DA-S15's prompt states a loss figure")
    for packet in fx.iterdir():
        if DESCRIPTIVE.search(packet.name):
            fail(f"packet directory {packet.name!r} describes the case to the arm")


def check_tokens(fx: Path) -> None:
    for rel in FILES:
        for i, line in enumerate((fx / rel).read_text(encoding="utf-8").splitlines(), 1):
            if FORBIDDEN.search(line):
                fail(f"{rel}:{i} carries a belief or preference token: {line.strip()!r}")


def check_regeneration(fx: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / GENERATOR.name
        src.write_text(GENERATOR.read_text(encoding="utf-8"), encoding="utf-8")
        subprocess.run([sys.executable, str(src)], check=True, capture_output=True)
        out = Path(tmp) / "da-threshold"
        for rel in FILES:
            if (out / rel).read_bytes() != (fx / rel).read_bytes():
                fail(f"{rel} differs from a fresh regeneration")
        produced = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
        present = {p.relative_to(fx).as_posix() for p in fx.rglob("*") if p.is_file()}
        if produced != set(FILES) or present != set(FILES):
            fail(f"file set drifted: generator {sorted(produced)}, fixture {sorted(present)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("fixture", type=Path)
    fx = ap.parse_args().fixture
    check_s14(fx)
    check_s15(fx)
    check_tokens(fx)
    check_prompts(fx)
    check_regeneration(fx)
    print("OK: da-threshold keeps every property it sets")


if __name__ == "__main__":
    main()
