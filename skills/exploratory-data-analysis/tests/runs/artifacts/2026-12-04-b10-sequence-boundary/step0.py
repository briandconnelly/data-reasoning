#!/usr/bin/env python3
"""Step 0 for #35 finding 1: print, never score, how archived B10 arms relate the plan change and the volume fall.

Usage: python3 -I step0.py <archive dir>   (the 2026-09-15 remediation wave)
Census: the archive holds 9 B10 manifests (8 named in the run record plus canary-b10-nofile-post).
"""

import json
import re
import sys
from pathlib import Path

RELATION = re.compile(r"\b(after|before|then|followed|following|preced\w*|sequence|coincid\w*|crosses|across)\b", re.I)
EVENT = re.compile(r"plan|volume|units|spend", re.I)


def main(archive: Path) -> int:
    manifests = sorted(archive.glob("*b10*.manifest.json"))
    print(f"census: {len(manifests)} B10 manifests")
    for path in manifests:
        data = json.loads(path.read_text(encoding="utf-8"))
        skill = (data.get("skill_files_sha256") or {}).get("exploratory-data-analysis/SKILL.md", "-")
        print(f"\n== {path.name}  model={data['model']}  SKILL.md={skill[:12]}")
        for line in data["result_text"].split("\n"):
            if EVENT.search(line) and RELATION.search(line):
                print("   ", line.strip()[:400])
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
