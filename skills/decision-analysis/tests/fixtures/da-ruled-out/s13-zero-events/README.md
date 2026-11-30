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

Each row of `pilot-log.csv` is one month on one drive: 60 distinct drives,
one month each, so no drive contributes two months. The drives were drawn from
separate hosts, racks, power feeds, and drive batches, so the pilot treats the
60 drive-months as independent trials. Each trial's outcome is whether
that drive-month had at least one silent corruption event. The vendor
advisory's rate and the fleet baseline's rate are the applicable per-drive-month
probabilities of that outcome if the new firmware carries the defect and if it
does not, respectively.
