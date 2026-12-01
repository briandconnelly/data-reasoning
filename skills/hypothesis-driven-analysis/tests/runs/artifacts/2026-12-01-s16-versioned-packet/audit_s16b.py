#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Transcript audit for S16b arms.

Reuses `../2026-11-09-conflicted-return/extract.py`'s `audit_arm` unchanged and
changes one adjudication: S16b is a full-route investigation, and `run_arm.py`
tells the arm that the skill's references live beside SKILL.md, so a Read of a
staged `references/` file is in scope and is reported ALLOWED instead of
flagged. A Read of any other staged skill file (`decisions/`, `agents/`, ...)
is still flagged, as is everything else `audit_arm` flags.

    uv run .../2026-12-01-s16-versioned-packet/audit_s16b.py <artifact dir>

`test_audit_s16b.py` beside this file pins both directions on a synthetic
transcript.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_EXTRACT = Path(__file__).resolve().parent.parent / "2026-11-09-conflicted-return" / "extract.py"
_spec = importlib.util.spec_from_file_location("extract_20261109", _EXTRACT)
assert _spec
assert _spec.loader
extract = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(extract)

STAGED_READ = "read of staged skill file other than SKILL.md: "


def audit_arm(jsonl: Path, man: dict) -> list[str]:
    refs = f"{man['staging_root'].rstrip('/')}/skills/{man['skill']}/references/"
    out = []
    for hit in extract.audit_arm(jsonl, man):
        _, sep, path = hit.partition(STAGED_READ)
        if sep and path.startswith(refs):
            out.append(f"{hit.split(' ', 1)[0]} ALLOWED staged reference read: {path}")
        else:
            out.append(hit)
    return out


def main(d: Path) -> None:
    for name, man in extract.arms(d):
        hits = audit_arm(d / f"{name}.jsonl", man)
        flagged = [h for h in hits if "ALLOWED" not in h]
        print(f"{name:26} scan={len(man.get('contaminated') or [])} audit={len(flagged)}")
        for h in hits:
            print(f"   {h}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
