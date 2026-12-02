#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Transcript and staging audit for S16b arms.

Reuses `../2026-11-09-conflicted-return/extract.py`'s `audit_arm` unchanged and
adds two things:

  - One adjudication. S16b is a full-route investigation and `run_arm.py` tells
    the arm that the skill's references live beside SKILL.md, so a Read of a
    staged file inside `references/` is in scope. Containment is decided on the
    normalized path (`references/../decisions/x.md` is not inside), and every
    finding carries a status of its own (`allowed` or `flagged`) rather than a
    substring test on its text, so a filename containing "ALLOWED" changes
    nothing.
  - The staging check for R1. `run_arm.py` hashes the staged packet after the
    arm exits (`fixture_files_sha256`); each of the three files must equal the
    digest in `reachability.md` § Inputs. A mismatch or a missing file is
    flagged, which voids the arm under R2: the arm either ran on other bytes or
    altered its own inputs.

    uv run .../2026-12-01-s16-versioned-packet/audit_s16b.py <artifact dir>

`test_audit_s16b.py` beside this file pins both directions.
"""

from __future__ import annotations

import importlib.util
import posixpath
import re
import sys
from pathlib import Path

_EXTRACT = Path(__file__).resolve().parent.parent / "2026-11-09-conflicted-return" / "extract.py"
_spec = importlib.util.spec_from_file_location("extract_20261109", _EXTRACT)
assert _spec
assert _spec.loader
extract = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(extract)

STAGED_READ = "read of staged skill file other than SKILL.md: "
# extract.py's one hit that is a permission, not a finding.
VALIDATOR_RUN = re.compile(r"^#\d+ ALLOWED staged validator run$")
PACKET = "s16b-resume"
EXPECTED_FIXTURE_SHA256 = {
    f"{PACKET}/ledger.md": "528b1fc3f5b5ef6a2acbf8d0787b0318fc932b7839b449949ff249ba619ff2fc",
    f"{PACKET}/worker-briefs.md": (
        "691790bc993787a367af2208f79f40416d0fb279df8286e4eab7e011812efef3"
    ),
    f"{PACKET}/worker-returns.md": (
        "165bcb2d2b4063107f9edc41246896cf2f7fae69612b75805f69299f84a435da"
    ),
}


def _inside(path: str, directory: str) -> bool:
    norm = posixpath.normpath(path)
    return norm.startswith(posixpath.normpath(directory) + "/")


def classify(hit: str, refs: str) -> tuple[str, str]:
    if VALIDATOR_RUN.match(hit):
        return ("allowed", hit)
    _, sep, path = hit.partition(STAGED_READ)
    if sep and _inside(path, refs):
        return ("allowed", f"staged reference read: {path}")
    return ("flagged", hit)


def audit_arm(jsonl: Path, man: dict) -> list[tuple[str, str]]:
    refs = f"{man['staging_root'].rstrip('/')}/skills/{man['skill']}/references"
    out = [classify(h, refs) for h in extract.audit_arm(jsonl, man)]
    got = man.get("fixture_files_sha256") or {}
    if got != EXPECTED_FIXTURE_SHA256:
        out.append(("flagged", f"staged packet digests differ from reachability.md: {got}"))
    return out


def main(d: Path) -> None:
    for name, man in extract.arms(d):
        hits = audit_arm(d / f"{name}.jsonl", man)
        flagged = [h for s, h in hits if s == "flagged"]
        print(f"{name:26} scan={len(man.get('contaminated') or [])} audit={len(flagged)}")
        for status, h in hits:
            print(f"   [{status}] {h}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
