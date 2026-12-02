"""Transcript framing in run_trigger.py (#147); no model is called.

run_trigger is import-safe (its work is under main()), so it is loaded by path.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("run_trigger", HERE / "run_trigger.py")
assert _spec is not None
assert _spec.loader is not None
rt = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = rt  # its @dataclass resolves annotations through sys.modules
_spec.loader.exec_module(rt)

LINE_SEPARATOR = chr(0x2028)  # legal unescaped in JSON; str.splitlines() breaks on it


def test_read_events_keeps_a_record_containing_u2028(tmp_path: Path) -> None:
    event = {"type": "assistant", "message": {"content": [{"text": f"a{LINE_SEPARATOR}b"}]}}
    path = tmp_path / "t.jsonl"
    path.write_text(json.dumps(event, ensure_ascii=False) + "\n", encoding="utf-8")
    assert LINE_SEPARATOR in path.read_text(encoding="utf-8")
    assert rt.read_events(path) == ([event], 0)
