# Record validation

Both hosts get a PostToolUse hook (`hooks/hooks.json`, declared in both plugin manifests) that runs `instruments/check_record.py` on a record file the agent writes through the host's file tools and feeds structural findings back to the agent.
What the validator may and may not check is owned by `skills/hypothesis-driven-analysis/decisions/006-instruments-are-not-a-live-self-check.md`.

## Which writes are covered

The write paths covered are exactly these: Claude Code's `Write` and `Edit` tools, which name the file in `tool_input.file_path`, and Codex's `apply_patch`, whose `Write|Edit` matcher alias hands the hook the patch text in `tool_input.command`.
A record created by a shell command — a heredoc, a redirect, a script — is on neither path and is not validated; nothing in this plugin parses shell commands for file writes.
For Codex hook activation and verification, see [Installing](installing.md#verify-a-codex-install).

## Requirements and fallbacks

The hook needs `python3` on the host's `PATH`.
Without it, a record write is reported as not validated and every other write stays silent; the shell fallback classifies a file by its title line alone, exactly as the Python hook does, and needs `sh`, `sed`, `head`, `grep`, `awk`, and `cat`.
A record whose path contains a double quote cannot be sniffed without Python and is skipped.
Without Python, an `apply_patch` payload is handled by sniffing each `.md` file the patch names on disk and by scanning the patch text itself for a record title, so both a new record and a title-free edit to an existing one are reported as not validated, while a file the patch names that is not on disk is skipped.

## Modes

The hook runs the validator's default mode, in which a record still carrying template placeholders or `pending` slots is in progress and owes no completeness findings.
`check_record.py --final <record>` is the completed-record mode, in which every required slot, every required section, and every cell of a required section's table must be filled, except a Tests row left `NOT_TESTED`, whose evidence may stay `pending`.
Once a record is no longer in progress, in either mode, a ledger's Hypotheses, Sources, Tests, and summary tables and an exploration log's orientation table must have at least as many columns as their templates, and the Tests table must have an Evidence column.
In either mode, a filled slot or cell is held to its closed set, and three further checks on filled values run as structure: the pairings between a VoI record's Value basis, Signal model, Upper bound, and Cost sentinels and its verdict, read as whole tokens with no quantity parsed or compared; the closed sets of the Class and Disposition cells of an exploration log's Leads table, where the log has one; and the provenance class a decision record's Evidence and update may not assign, under [`decision-analysis` § Numeric Policy](../skills/decision-analysis/SKILL.md#numeric-policy).
What each value means, and which pairings are legal, are the owning SKILL.md's to state; the validator requires neither a Looks register nor a Leads table, so an exploration log that omits them is not reported.
Those cells are found by header, so a renamed or cut header would otherwise go unchecked: a Class or Disposition column is reported as missing when rows sit in a Leads table as wide as the template's that lacks it, or when no table holding a row in that section has it.
A Leads table with no row under its header is not reported, and neither is a narrower supplemental table beside an intact one.
A table written without outer pipes is not read by any check here, so a Leads section that holds one is not reported for a missing column.
Each skill's § Record Delivery tells the agent to run `--final` on a completed record before delivering it and to report remaining findings as limitations; that section is rendered from `scripts/shared-sections/record-delivery.md` and was measured on 2026-11-08 at n=1 per cell on one model (`skills/hypothesis-driven-analysis/tests/runs/2026-11-08-record-delivery-wave.md`: post arms ran the check on all four completed-record cells where pre arms ran it on none), on the terms in decision record 006.

## Running the validator by hand

For a record written through the shell, or an explicit completed-record check, run the validator directly from the installed plugin directory:

```bash
python3 /absolute/path/to/data-reasoning/instruments/check_record.py /absolute/path/to/record.md
python3 /absolute/path/to/data-reasoning/instruments/check_record.py --final /absolute/path/to/record.md
```

These commands provide structural validation, not a review of the analysis or evidence.
