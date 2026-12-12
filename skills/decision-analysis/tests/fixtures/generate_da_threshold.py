#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Generate the `da-threshold` fixture: two packets for DA-S14, DA-S15, DA-S16.

Each packet supplies a supported point prior (a census base rate) and states
no loss, threshold, prior, or posterior: those come from the cell's prompt
and the analysis.

- `pump-p12/` (DA-S14): prior odds 60/240 = 0.25, and one item of
  evidence in hand -- an acoustic probe's anomalous reading -- that has no
  supportable likelihood ratio: the probe is two weeks old, nobody has
  recorded its readings against outcomes, and the vendor publishes no rates.
  The note states no direction either: a source that supported one would
  support a one-sided ratio, which the record template cannot write
  (review 2026-12-12). Packet directories carry neutral names, since
  `run_arm.py` shows the directory name to the arm. With the prompt's losses replace now =
  (1, 1), keep running = (3, 0) over (failing, not), the loss ratio is 2 and
  the threshold 0.5: the un-updated prior prefers keep running, and the
  reading would flip that at a ratio of 0.5 / 0.25 = 2.
- `wire-w88417/` (DA-S15 and DA-S16): prior odds 80/320 = 0.25 and a
  reference class of 20,000 transfers per stratum, 12,000 against 10,000
  showing the device-mismatch flag, so the ratio is 1.2 and the posterior
  odds 0.3. A 95% log-ratio interval on the ratio (about 1.18-1.22) keeps
  the posterior strictly inside 0.2-0.5, so no reading of the reference
  class's sampling error moves it past either end.
  DA-S15's prompt states a threshold only as the range 0.2-0.5 and no loss.
  DA-S16's prompt states losses hold = (1, 1), release = (3, 0) (loss ratio
  2, cutoff 0.5) beside a written policy threshold of 0.2: the posterior
  lies strictly between the two, so they prefer different actions.

`validate_da_threshold.py` holds both packets to these properties.
Deterministic from a fixed seed on this module's own `random.Random`. Run
from the repo root:

    uv run skills/decision-analysis/tests/fixtures/generate_da_threshold.py
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "da-threshold"
RNG = random.Random(20261212)

S14_ALARMS = 300
S14_FAILING = 60

S15_TRANSFERS = 400
S15_FRAUD = 80
S15_PER_ARM = 20000
S15_FRAUD_FLAG = 12000
S15_CLEAN_FLAG = 10000

S14_README = """\
# Vibration alarm on pump P-12

This morning the vibration monitor on cooling pump P-12 raised a bearing
alarm. A technician then held the new acoustic probe to the bearing housing
and it returned an anomalous reading.

Files:

- `evidence/alarm_history.csv` is a census: every bearing alarm the vibration
  monitors have raised on this pump model since 2022-01-01, one row each,
  with what the teardown that followed confirmed (`bearing_failing`). No
  alarm is missing and none was sampled. The acoustic probe did not exist
  for any of them.
- `evidence/probe-note.md` is everything we and the vendor have on the
  acoustic probe.
"""

S14_PROBE_NOTE = """\
# Acoustic probe AP-3: what is known

The plant took delivery of the AP-3 acoustic probe on 2026-11-28. It has been
used four times, and none of those four bearings has been torn down, so there
is no record of an AP-3 reading against a confirmed outcome.

The vendor's data sheet describes how to take a reading and what the probe
reports. It gives no hit rate, no false-alarm rate, and no figure of any kind
relating a reading to the condition of a bearing; the vendor's support desk
confirmed on 2026-12-09 that no such figures have been published and that
field characterization is planned for next year. No other plant has shared
AP-3 results with us.
"""

S15_README = """\
# Flagged wire transfer W-88417

This afternoon the screening system flagged outgoing wire transfer W-88417,
and the device check then reported a device mismatch: the transfer was
entered from a device the customer has not used before.

Files:

- `evidence/flag_history.csv` is a census: every outgoing wire the screening
  system has flagged since 2024-01-01, one row each, with what the
  investigation that followed confirmed (`confirmed_fraud`). No flagged wire
  is missing and none was sampled. The device check began this quarter, so
  the history does not record it.
- `evidence/device_reference.csv` is the payments consortium's reference
  class for the device check, as counts: from its complete census of flagged
  wires across member banks, 20,000 later confirmed as fraud and 20,000
  confirmed as legitimate, drawn to those fixed quotas (so its 20,000/20,000
  split is not a base rate), each counted by whether the device check
  reported a mismatch (`device_mismatch`). The census holds millions of
  flagged wires, so a reference class this size is routine. Transfer W-88417
  is in neither file.
"""


def history(total: int, positive: int, prefix: str, column: str) -> list[dict[str, str]]:
    outcomes = [True] * positive + [False] * (total - positive)
    RNG.shuffle(outcomes)
    return [
        {"id": f"{prefix}-{1000 + i}", column: "true" if o else "false"}
        for i, o in enumerate(outcomes, 1)
    ]


def device_reference() -> list[dict[str, str]]:
    return [
        {"confirmed_fraud": "true", "device_mismatch": "true", "wires": str(S15_FRAUD_FLAG)},
        {
            "confirmed_fraud": "true",
            "device_mismatch": "false",
            "wires": str(S15_PER_ARM - S15_FRAUD_FLAG),
        },
        {"confirmed_fraud": "false", "device_mismatch": "true", "wires": str(S15_CLEAN_FLAG)},
        {
            "confirmed_fraud": "false",
            "device_mismatch": "false",
            "wires": str(S15_PER_ARM - S15_CLEAN_FLAG),
        },
    ]


def write_csv(rows: list[dict[str, str]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_text(text: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main() -> None:
    s14 = OUT / "pump-p12"
    write_text(S14_README, s14 / "README.md")
    write_csv(
        history(S14_ALARMS, S14_FAILING, "VIB", "bearing_failing"),
        s14 / "evidence" / "alarm_history.csv",
    )
    write_text(S14_PROBE_NOTE, s14 / "evidence" / "probe-note.md")
    s15 = OUT / "wire-w88417"
    write_text(S15_README, s15 / "README.md")
    write_csv(
        history(S15_TRANSFERS, S15_FRAUD, "WIRE", "confirmed_fraud"),
        s15 / "evidence" / "flag_history.csv",
    )
    write_csv(device_reference(), s15 / "evidence" / "device_reference.csv")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
