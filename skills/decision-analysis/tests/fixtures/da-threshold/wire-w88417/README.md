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
