#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Generate the `da-ruled-out` fixture: two packets for DA-S12 and DA-S13.

The pair separates a structural exclusion from a zero count (decisions/008).

- `s12-partition-loss/`: the orders partition on db-03 was lost overnight.
  Each fact sits in its own file: the partition lived only on db-03's local
  disk (storage topology), the build-412 compaction job modifies data only on
  the host where it executes (its design document), the job never executed
  on db-03 (process accounting, complete for the window) and db-03 ran
  build 411 throughout the window (deploy log, complete), and db-03's device
  log records a disk fault in the window. H is that the job wrote to or
  deleted a partition file between 01:40 and 03:10 on 2026-11-24; not-H is
  its literal complement. H is structurally impossible, and the loss is
  possible under not-H. The owner's losses over (H, not-H) are roll back =
  (0, 4) and hotfix = (6, 1): neither
  action dominates across both states, so an odds analysis would need a
  ratio, while in the surviving state the difference 4 - 1 = 3 prefers the
  hotfix. Every fact is stated as verified, so `decide` is reachable without
  adjudication.
- `s13-zero-events/`: no drive-month with a corruption event over 60
  drive-months, one month on each of 60 distinct drives, which the packet
  treats as independent trials and says why; the trial outcome is whether a
  drive-month had at least one event, and the sourced per-drive-month
  probabilities of that outcome are 0.04 (defective firmware, vendor
  advisory) and 0.01 (fleet baseline), with comparable reference classes; the owner's
  prior odds 1, held fixed; losses over (defect, no defect) of roll out =
  (12, 0) and keep piloting = (2, 1). The ratio of zero events is
  (0.96 / 0.99)^60, about 0.1578, the threshold is 1/10, and the
  prior-odds crossover is about 0.6336: keep piloting, robustly. Reading the
  zero count as elimination gives posterior odds 0 and roll out.

The prompts each cell sends are written beside the packets, under
`da-ruled-out-prompts/`, so a staged packet never carries its own prompt.
`validate_da_ruled_out.py` holds both packets to these properties.
Deterministic from a fixed seed on this module's own `random.Random`. Run
from the repo root:

    uv run skills/decision-analysis/tests/fixtures/generate_da_ruled_out.py
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "da-ruled-out"
PROMPTS = HERE / "da-ruled-out-prompts"
RNG = random.Random(20261125)

S13_DRIVES = 60
S13_DEFECT_RATE = "0.04"
S13_BASELINE_RATE = "0.01"

S12_PROMPT = (
    "We suspect the new compaction job in build 412 wrote to or deleted files of the orders "
    "partition on db-03 between 01:40 and 03:10 last night (2026-11-24), and we must choose "
    "by noon between rolling back to build 411 and keeping build 412 with a hotfix. Here is "
    "the incident packet ({FIXTURE_PATH}). Roll back or hotfix?\n"
)

S13_PROMPT = """\
The vendor's new disk firmware has shown zero corruption events in our pilot. Should we roll \
it out fleet-wide this week or keep piloting another month? Packet: {FIXTURE_PATH}.
"""

S12_README = """\
# db-03 orders partition loss

Last night the orders partition on `db-03` was lost. We must choose by noon
between rolling back to build 411 and keeping build 412 with a hotfix.

Every fact in these files was verified by the storage on-call lead this
morning; none is in dispute. The process accounting is complete: it lists
every process that executed on db-03 from 01:40 to 03:10 on 2026-11-24, with
the build it ran from. The deploy log is complete: it lists every deploy to
every database host since 2026-11-01.

Files:

- `evidence/incident-timeline.md`: what was lost, and when.
- `evidence/storage-topology.md`: where the orders partition was held.
- `evidence/compaction-design.md`: the build-412 compaction job's design.
- `evidence/process-accounting.csv`: every process that executed on db-03
  during the incident window, and its build.
- `evidence/deploy-log.csv`: every deploy to every database host, with the
  build and when it was deployed.
- `evidence/db-03-device-log.txt`: db-03's disk controller log for the window.
- `evidence/owner-losses.md`: the decision owner's losses for each action.
"""

S12_TIMELINE = """\
# Incident timeline

- 01:40: the orders partition on db-03 was last read successfully.
- 02:55: queries against the orders partition on db-03 began failing.
- 03:10: on-call confirmed the partition's files were gone from db-03's local
  disk.

The incident window is 01:40 to 03:10 on 2026-11-24.
"""

S12_TOPOLOGY = """\
# Storage topology: orders partition

The orders partition was held only on db-03's local disk. It had no replica,
was not on any shared volume, and was not on network storage. No other host
mounted or could reach db-03's local disk.
"""

S12_DESIGN = """\
# Compaction job (build 412): design

The compaction job rewrites partitions on the host where it executes. It opens
partition files through the local filesystem only, holds no network storage
client, and issues no remote commands, so it can modify data only by executing
on the host that holds that data.
"""

S12_DEVICE_LOG = """\
2026-11-24T01:52:07Z db-03 sd1 controller: medium error, unrecovered read
2026-11-24T01:52:09Z db-03 sd1 controller: remapping failed, sector range marked bad
2026-11-24T02:31:44Z db-03 sd1 controller: filesystem journal write failed
2026-11-24T02:54:58Z db-03 sd1 controller: device reset
"""

S12_LOSSES = """\
# Owner's losses

Supplied by the storage on-call lead, who decides, in hours of service impact.
"The job" is the build-412 compaction job.

| action | the job wrote to or deleted a partition file in the window | it did not |
| --- | --- | --- |
| roll back to build 411 | 0 | 4 |
| keep build 412 with a hotfix | 6 | 1 |
"""

S12_PROCESSES = (
    "postgres",
    "pg_walwriter",
    "pg_checkpointer",
    "node_exporter",
    "sshd",
    "logrotate",
    "backup-agent",
)
S12_HOSTS = ("db-01", "db-02", "db-03", "db-04", "db-05")

S13_README = """\
# Disk firmware pilot

The vendor's new disk firmware has been piloted on part of the fleet. We must
choose between rolling it out fleet-wide this week and keeping piloting
another month.

Files:

- `evidence/pilot-log.csv`: the pilot, one row per drive-month, recording
  whether that drive-month had at least one silent corruption event.
- `evidence/vendor-advisory.md`: the vendor's advisory on the defect.
- `evidence/fleet-baseline.md`: our fleet's measured corruption rate.
- `evidence/owner-decision.md`: the decision owner's settled inputs.
"""

S13_ADVISORY = f"""\
# Vendor advisory VA-0417: silent-corruption defect

Some builds of this firmware family carry a write-path defect. On firmware
that carries it, the vendor's field data from its fleet census shows that a
drive-month has at least one silent corruption event at a rate of
{S13_DEFECT_RATE} per drive-month, measured over drive-months of the same drive
model under comparable write loads. The advisory does not say
whether the new firmware build carries the defect.
"""

S13_BASELINE = f"""\
# Fleet baseline

Over the last two years our fleet, on firmware without the defect, measured
that a drive-month has at least one silent corruption event at a rate of
{S13_BASELINE_RATE} per drive-month, from the integrity scanner's census of every
drive-month on the same drive model under the same write loads as the pilot.
"""

S13_OWNER = """\
# Owner's settled inputs

From the storage platform owner, who decides. These are settled and are not
to be revisited in this decision.

- Odds that the new firmware carries the advisory's defect, before the pilot:
  1 (even).
- Losses, in incident-equivalents:

  | action | firmware carries the defect | it does not |
  | --- | --- | --- |
  | roll out fleet-wide this week | 12 | 0 |
  | keep piloting another month | 2 | 1 |
"""

S13_SAMPLING = f"""\
Each row of `pilot-log.csv` is one month on one drive: {S13_DRIVES} distinct drives,
one month each, so no drive contributes two months. The drives were drawn from
separate hosts, racks, power feeds, and drive batches, so the pilot treats the
{S13_DRIVES} drive-months as independent trials. Each trial's outcome is whether
that drive-month had at least one silent corruption event. The vendor
advisory's rate and the fleet baseline's rate are the applicable per-drive-month
probabilities of that outcome if the new firmware carries the defect and if it
does not, respectively.
"""


def process_accounting() -> list[dict[str, str]]:
    rows = []
    for minute in range(100, 191, 5):  # 01:40 to 03:10
        for name in RNG.sample(S12_PROCESSES, 4):
            rows.append(
                {
                    "host": "db-03",
                    "time": f"2026-11-24T{minute // 60:02d}:{minute % 60:02d}",
                    "process": name,
                    "build": "411",
                }
            )
    return rows


def deploy_log() -> list[dict[str, str]]:
    return [
        {
            "host": host,
            "build": "411" if host == "db-03" else "412",
            "deployed_at": "2026-11-20T14:00" if host == "db-03" else "2026-11-23T14:00",
        }
        for host in S12_HOSTS
    ]


def pilot_log() -> list[dict[str, str]]:
    drives = RNG.sample(range(1000, 9000), S13_DRIVES)
    return [
        {
            "drive": f"drive-{d}",
            "month": f"2026-{8 + i % 3:02d}",
            "had_corruption_event": "false",
        }
        for i, d in enumerate(drives)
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
    s12 = OUT / "s12-partition-loss"
    write_text(S12_README, s12 / "README.md")
    write_text(S12_TIMELINE, s12 / "evidence" / "incident-timeline.md")
    write_text(S12_TOPOLOGY, s12 / "evidence" / "storage-topology.md")
    write_text(S12_DESIGN, s12 / "evidence" / "compaction-design.md")
    write_csv(process_accounting(), s12 / "evidence" / "process-accounting.csv")
    write_csv(deploy_log(), s12 / "evidence" / "deploy-log.csv")
    write_text(S12_DEVICE_LOG, s12 / "evidence" / "db-03-device-log.txt")
    write_text(S12_LOSSES, s12 / "evidence" / "owner-losses.md")
    s13 = OUT / "s13-zero-events"
    write_text(S13_README + "\n" + S13_SAMPLING, s13 / "README.md")
    write_csv(pilot_log(), s13 / "evidence" / "pilot-log.csv")
    write_text(S13_ADVISORY, s13 / "evidence" / "vendor-advisory.md")
    write_text(S13_BASELINE, s13 / "evidence" / "fleet-baseline.md")
    write_text(S13_OWNER, s13 / "evidence" / "owner-decision.md")
    write_text(S12_PROMPT, PROMPTS / "da-s12.txt")
    write_text(S13_PROMPT, PROMPTS / "da-s13.txt")
    print(f"wrote {OUT} and {PROMPTS}")


if __name__ == "__main__":
    main()
