"""Hook behavior tests. Failure semantics are owned by
skills/hypothesis-driven-analysis/decisions/006-instruments-are-not-a-live-self-check.md."""

# ruff: noqa: PLR2004 -- 2 is the hook's documented exit code for "not validated"

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / "hooks" / "check_record_hook.py"
SIGNATURE_RECORD = "# Decision Record: ship?\n\n## Verdict\n\n- Verdict: optimal\n"

_spec = importlib.util.spec_from_file_location("check_record_hook", HOOK)
assert _spec
assert _spec.loader
hook_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hook_module)


def run_hook(
    payload: dict, plugin_root: str | None = None, root_var: str = "CLAUDE_PLUGIN_ROOT"
) -> subprocess.CompletedProcess:
    env = {root_var: plugin_root if plugin_root is not None else str(REPO)}
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_non_markdown_is_silent(tmp_path):
    f = tmp_path / "notes.py"
    f.write_text("x = 1\n")
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0
    assert not r.stderr


def test_non_record_markdown_is_silent(tmp_path):
    f = tmp_path / "notes.md"
    f.write_text("# Some Notes\n\nhello\n")
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0
    assert not r.stderr


def test_clean_record_is_silent(tmp_path):
    f = tmp_path / "record.md"
    f.write_text(
        "# VoI Record: is the pull worth it?\n\n## VoI\n\n- Route: voi\n"
        "- Pending decision: ship vs wait\n- Signal model: a 2-week holdout\n"
        "- Value basis: signal-model\n- Value calculation: 0.4 x 3 = 1.2\n"
        "- Upper bound: not applicable\n- Cost: none stated\n- Verdict: break-even-only\n"
    )
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0
    assert not r.stderr


def test_record_with_findings_feeds_back(tmp_path):
    f = tmp_path / "record.md"
    f.write_text("# Decision Record: ship or wait?\n\n## Verdict\n\n- Verdict: optimal\n")
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 2
    assert "verdict" in r.stderr.lower()
    assert "006-instruments-are-not-a-live-self-check.md" in r.stderr


def test_record_with_unavailable_validator_is_not_a_silent_pass(tmp_path):
    f = tmp_path / "record.md"
    f.write_text("# Decision Record: ship or wait?\n\n## Verdict\n\n- Verdict: optimal\n")
    r = run_hook({"tool_input": {"file_path": str(f)}}, plugin_root=str(tmp_path / "nowhere"))
    assert r.returncode == 2
    assert "not validated" in r.stderr


def test_validator_exit_1_with_no_findings_is_not_validated(tmp_path):
    fake_root = tmp_path / "root"
    (fake_root / "instruments").mkdir(parents=True)
    (fake_root / "instruments" / "check_record.py").write_text(
        "import sys\n"
        "print('Traceback (most recent call last): boom', file=sys.stderr)\n"
        "sys.exit(1)\n"
    )
    f = tmp_path / "record.md"
    f.write_text("# VoI Record: x\n\n## VoI\n\n- Verdict: worth-it\n")
    r = run_hook({"tool_input": {"file_path": str(f)}}, plugin_root=str(fake_root))
    assert r.returncode == 2
    assert "not validated" in r.stderr
    assert "structural findings" not in r.stderr


def test_missing_file_path_is_silent():
    r = run_hook({"tool_input": {}})
    assert r.returncode == 0


def test_garbled_stdin_is_silent():
    r = subprocess.run(
        [sys.executable, str(HOOK)],
        input="not json",
        capture_output=True,
        text=True,
        env={"CLAUDE_PLUGIN_ROOT": str(REPO)},
        check=False,
    )
    assert r.returncode == 0


def test_unreadable_candidate_is_not_a_silent_pass(tmp_path):
    r = run_hook({"tool_input": {"file_path": str(tmp_path / "missing.md")}})
    assert r.returncode == 2
    assert "not validated" in r.stderr


def test_users_own_investigation_note_is_left_alone(tmp_path):
    f = tmp_path / "outage.md"
    f.write_text("# Investigation: prod outage 2026-08-20\n\nTimeline...\n")
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0
    assert not r.stderr


def test_note_quoting_a_required_heading_in_a_fence_is_left_alone(tmp_path):
    f = tmp_path / "sync.md"
    f.write_text(
        "# Investigation: sync notes\n\nExample:\n\n"
        "```markdown\n## Tests\n| id | test |\n```\n\nNo actions.\n"
    )
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0
    assert not r.stderr


def test_signature_match_without_required_heading_reaches_validator_and_is_silent(tmp_path):
    """Drives the validator-exit-2-with-empty-stderr branch, not the sniff branch."""
    f = tmp_path / "note.md"
    f.write_text("# Investigation: just a note\n\nno headings here\n")
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0
    assert not r.stderr


def test_unknown_validator_exit_code_is_not_a_silent_pass(tmp_path):
    fake_root = tmp_path / "root"
    (fake_root / "instruments").mkdir(parents=True)
    (fake_root / "instruments" / "check_record.py").write_text("import sys\nsys.exit(7)\n")
    f = tmp_path / "record.md"
    f.write_text("# VoI Record: x\n\n## VoI\n\n- Verdict: worth-it\n")
    r = run_hook({"tool_input": {"file_path": str(f)}}, plugin_root=str(fake_root))
    assert r.returncode == 2
    assert "not validated" in r.stderr


def test_invalid_utf8_in_the_title_is_unreadable_not_a_silent_skip(tmp_path):
    """A bad byte in the title must not mutate the signature into a non-match:
    that would exit clean without the validator ever running."""
    f = tmp_path / "record.md"
    f.write_bytes(b"# Investigation\xe9: prod outage\n\n## Problem\n\n- x\n")
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 2, r.stderr
    assert "not validated" in r.stderr


def test_invalid_byte_past_a_non_record_title_is_still_silent(tmp_path):
    """The title proves the file is not a record, so a bad byte later in the
    read-ahead buffer must not produce validator feedback."""
    f = tmp_path / "notes.md"
    f.write_bytes(b"# Ordinary notes\n\n" + b"a" * 5000 + b"\xff\n")
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0, r.stderr
    assert not r.stderr


def test_record_under_frontmatter_reaches_the_validator(tmp_path):
    f = tmp_path / "record.md"
    f.write_text(
        "---\ntags: [x]\n---\n# Decision Record: ship?\n\n## Verdict\n\n- Verdict: optimal\n"
    )
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 2
    assert "verdict" in r.stderr.lower()


def test_record_under_oversized_frontmatter_is_not_a_silent_pass(tmp_path):
    """The closing delimiter falls past the scan budget, so the sniff cannot
    tell a record from an ordinary file. Indeterminate is not a clean pass."""
    f = tmp_path / "record.md"
    padding = "".join(f"k{i}: {'v' * 60}\n" for i in range(1200))
    f.write_text(
        "---\n" + padding + "---\n# Decision Record: ship?\n\n## Verdict\n\n- Verdict: optimal\n"
    )
    assert f.stat().st_size > hook_module.FRONTMATTER_SCAN_BYTES  # the case really is oversized
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 2, r.stderr
    assert "not validated" in r.stderr


def test_unterminated_frontmatter_seen_whole_stays_a_non_record(tmp_path):
    """The other side of the boundary: a document opening with a horizontal
    rule is smaller than the budget and has been read entirely, so there is
    nothing left to discover. It is not a record, and failing it closed would
    fire "not validated" on ordinary Markdown."""
    f = tmp_path / "notes.md"
    f.write_text("---\n\nNotes that open with a horizontal rule.\n" + "filler\n" * 200)
    assert f.stat().st_size < hook_module.FRONTMATTER_SCAN_BYTES  # the case really is short
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0, r.stderr
    assert not r.stderr


def test_record_under_long_frontmatter_reaches_the_validator(tmp_path):
    f = tmp_path / "record.md"
    padding = "".join(f"k{i}: {'v' * 60}\n" for i in range(120))  # > 4,096 bytes
    f.write_text(
        "---\n" + padding + "---\n# Decision Record: ship?\n\n## Verdict\n\n- Verdict: optimal\n"
    )
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 2
    assert "verdict" in r.stderr.lower()


def hook_command() -> str:
    cfg = json.loads((REPO / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    return cfg["hooks"]["PostToolUse"][0]["hooks"][0]["command"]


def run_command_without_python(payload: dict, tmp_path: Path) -> subprocess.CompletedProcess:
    """Run the configured shell command with a PATH that has sh, sed, head, grep,
    awk, cat but no python3."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for tool in ("sh", "sed", "head", "grep", "awk", "cat"):
        real = shutil.which(tool)
        assert real, tool
        (bin_dir / tool).symlink_to(real)
    env = {"CLAUDE_PLUGIN_ROOT": str(REPO), "PATH": str(bin_dir)}
    return subprocess.run(
        [str(bin_dir / "sh"), "-c", hook_command()],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_without_python_a_record_write_is_not_validated(tmp_path):
    f = tmp_path / "record.md"
    f.write_text(SIGNATURE_RECORD)
    r = run_command_without_python({"tool_input": {"file_path": str(f)}}, tmp_path)
    assert r.returncode == 2
    assert "not validated" in r.stderr
    assert "python3" in r.stderr


def test_without_python_a_non_record_write_is_silent(tmp_path):
    f = tmp_path / "notes.md"
    f.write_text("# Meeting notes\n")
    r = run_command_without_python({"tool_input": {"file_path": str(f)}}, tmp_path)
    assert r.returncode == 0
    assert not r.stderr


def test_without_python_a_source_write_is_silent(tmp_path):
    f = tmp_path / "main.py"
    f.write_text("print('hi')\n")
    r = run_command_without_python({"tool_input": {"file_path": str(f)}}, tmp_path)
    assert r.returncode == 0
    assert not r.stderr


def test_with_python_the_wrapper_reaches_the_python_hook(tmp_path):
    f = tmp_path / "record.md"
    f.write_text(SIGNATURE_RECORD)
    r = subprocess.run(
        ["sh", "-c", hook_command()],
        input=json.dumps({"tool_input": {"file_path": str(f)}}),
        capture_output=True,
        text=True,
        env={**os.environ, "CLAUDE_PLUGIN_ROOT": str(REPO)},
        check=False,
    )
    assert r.returncode == 2
    assert "structural findings" in r.stderr


# Issue #76: the four title matchers -- the validator's, the Python hook's,
# and the shell wrapper's on-disk and apply_patch alternations -- must agree
# on every title, including the improvised profile-route ones.
TITLE_CORPUS = {
    "# Investigation: x": True,
    "# Exploration: x": True,
    "# Identification Review: x": True,
    "# Decision Record: x": True,
    "# VoI Record: x": True,
    "# Entity profile: Northgate Clinic account": True,
    "# Exploration (profile route, entity): Northgate Clinic account, 2026-01..2026-06": True,
    "# Entity profile (account): x": True,
    "# Exploration (): x": True,
    "# Profile: x": False,
    "# Entity Profile: x": False,
    "# Entity profiles: x": False,
    "# Exploration(entity): x": False,
    "# Exploration (unclosed: x": False,
    "# Exploration (a) (b): x": False,
    "# Exploration (a)b: x": False,
    "# Investigation (x): y": False,
    "## Entity profile: x": False,
    "# Meeting notes": False,
}

_validator_spec = importlib.util.spec_from_file_location(
    "check_record", REPO / "instruments" / "check_record.py"
)
assert _validator_spec
assert _validator_spec.loader
validator_module = importlib.util.module_from_spec(_validator_spec)
_validator_spec.loader.exec_module(validator_module)


def test_all_four_title_matchers_agree(tmp_path):
    for i, (title, expected) in enumerate(TITLE_CORPUS.items()):
        case_dir = tmp_path / f"case{i}"
        case_dir.mkdir()
        f = case_dir / "doc.md"
        f.write_text(title + "\n")
        validator = validator_module.title_kind(title) is not None
        python_hook = hook_module.looks_like_record(str(f))
        disk_dir, patch_dir = case_dir / "disk", case_dir / "patch"
        disk_dir.mkdir()
        patch_dir.mkdir()
        on_disk = run_command_without_python({"tool_input": {"file_path": str(f)}}, disk_dir)
        # The added file does not exist, so only the patch-text matcher can see it.
        patch = f"*** Begin Patch\n*** Add File: absent.md\n+{title}\n*** End Patch\n"
        added = run_command_without_python(codex_payload(patch_dir, patch), patch_dir)
        got = (validator, python_hook, on_disk.returncode == 2, added.returncode == 2)
        assert got == (expected,) * 4, (title, got)


def test_the_new_title_rule_maps_only_to_exploration():
    for title, expected in TITLE_CORPUS.items():
        if expected and not title.startswith(tuple(validator_module.SIGNATURES)):
            assert validator_module.title_kind(title) == "exploration", title


# 2026-09-15 Codex review: the hook read only `tool_input.file_path`, so on
# Codex -- whose apply_patch payload carries the patch in `tool_input.command`
# -- a record with findings exited 0 in silence.

BAD_RECORD = "# Decision Record: ship or wait?\n\n## Verdict\n\n- Verdict: optimal\n"


def codex_patch(*paths: str) -> str:
    body = "".join(f"*** Add File: {p}\n+# Decision Record: x\n" for p in paths)
    return f"*** Begin Patch\n{body}*** End Patch\n"


def test_codex_apply_patch_payload_reports_findings(tmp_path):
    f = tmp_path / "record.md"
    f.write_text(BAD_RECORD)
    payload = {
        "tool_name": "apply_patch",
        "cwd": str(tmp_path),
        "tool_input": {"command": codex_patch("record.md")},
    }
    r = run_hook(payload)
    assert r.returncode == 2
    assert "verdict" in r.stderr.lower()
    assert str(f) in r.stderr


def test_codex_update_file_path_is_resolved_against_cwd(tmp_path):
    (tmp_path / "sub").mkdir()
    f = tmp_path / "sub" / "record.md"
    f.write_text(BAD_RECORD)
    patch = "*** Begin Patch\n*** Update File: sub/record.md\n@@\n-x\n+y\n*** End Patch\n"
    r = run_hook(
        {"tool_name": "apply_patch", "cwd": str(tmp_path), "tool_input": {"command": patch}}
    )
    assert r.returncode == 2
    assert str(f) in r.stderr


def test_codex_patch_over_a_non_record_is_silent(tmp_path):
    (tmp_path / "notes.md").write_text("# Notes\n")
    r = run_hook(
        {
            "tool_name": "apply_patch",
            "cwd": str(tmp_path),
            "tool_input": {"command": codex_patch("notes.md")},
        }
    )
    assert r.returncode == 0
    assert not r.stderr


def test_codex_patch_writing_two_records_reports_both(tmp_path):
    for name in ("a.md", "b.md"):
        (tmp_path / name).write_text(BAD_RECORD)
    r = run_hook(
        {
            "tool_name": "apply_patch",
            "cwd": str(tmp_path),
            "tool_input": {"command": codex_patch("a.md", "b.md")},
        }
    )
    assert r.returncode == 2
    assert str(tmp_path / "a.md") in r.stderr
    assert str(tmp_path / "b.md") in r.stderr


def test_plugin_root_env_var_is_honored(tmp_path):
    f = tmp_path / "record.md"
    f.write_text(BAD_RECORD)
    r = run_hook({"tool_input": {"file_path": str(f)}}, root_var="PLUGIN_ROOT")
    assert r.returncode == 2
    assert "verdict" in r.stderr.lower()


def test_shell_command_payload_is_not_covered(tmp_path):
    """A record created by a shell command is outside both payload shapes;
    the README says so. This test pins that it is silence, not a crash."""
    f = tmp_path / "record.md"
    f.write_text(BAD_RECORD)
    r = run_hook({"tool_name": "Bash", "tool_input": {"command": f"cat > {f}"}})
    assert r.returncode == 0
    assert not r.stderr


def test_candidate_paths_shapes(tmp_path):
    assert hook_module.candidate_paths({"tool_input": {"file_path": "/x/y.md"}}) == ["/x/y.md"]
    patch = (
        "*** Begin Patch\n*** Update File: a.md\n*** Move to: b.md\n"
        "*** Delete File: c.md\n*** End Patch"
    )
    got = hook_module.candidate_paths({"cwd": str(tmp_path), "tool_input": {"command": patch}})
    assert got == [str(tmp_path / "b.md")]  # the move vacates a.md; c.md is deleted
    assert hook_module.candidate_paths({"tool_input": {"command": "echo hi"}}) == []
    assert hook_module.candidate_paths({"tool_input": "garbage"}) == []


# Codex review pass 1: a rename validated the vacated source path and warned
# that it could not be read; a title-free Update File patch on an existing
# record slipped through the no-Python fallback in silence.


def test_a_rename_validates_only_the_destination(tmp_path):
    dest = tmp_path / "renamed.md"
    dest.write_text(BAD_RECORD)
    patch = (
        "*** Begin Patch\n*** Update File: old.md\n*** Move to: renamed.md\n"
        "@@\n-x\n+y\n*** End Patch\n"
    )
    r = run_hook(
        {"tool_name": "apply_patch", "cwd": str(tmp_path), "tool_input": {"command": patch}}
    )
    assert r.returncode == 2
    assert str(dest) in r.stderr
    assert "could not be read" not in r.stderr


def test_a_rename_of_a_non_record_is_silent(tmp_path):
    (tmp_path / "README.md").write_text("# readme\n")
    patch = "*** Begin Patch\n*** Update File: gone.md\n*** Move to: README.md\n*** End Patch\n"
    r = run_hook(
        {"tool_name": "apply_patch", "cwd": str(tmp_path), "tool_input": {"command": patch}}
    )
    assert r.returncode == 0
    assert not r.stderr


def codex_payload(tmp_path: Path, patch: str) -> dict:
    return {"tool_name": "apply_patch", "cwd": str(tmp_path), "tool_input": {"command": patch}}


def test_without_python_a_patch_adding_a_record_is_not_validated(tmp_path):
    r = run_command_without_python(codex_payload(tmp_path, codex_patch("record.md")), tmp_path)
    assert r.returncode == 2
    assert "not validated" in r.stderr


def test_without_python_a_title_free_edit_to_a_record_is_not_validated(tmp_path):
    (tmp_path / "record.md").write_text(SIGNATURE_RECORD)
    patch = "*** Begin Patch\n*** Update File: record.md\n@@\n-x\n+y\n*** End Patch\n"
    r = run_command_without_python(codex_payload(tmp_path, patch), tmp_path)
    assert r.returncode == 2
    assert "not validated" in r.stderr
    assert str(tmp_path / "record.md") in r.stderr


def test_without_python_a_patch_to_a_non_record_is_silent(tmp_path):
    (tmp_path / "notes.md").write_text("# Notes\n")
    patch = "*** Begin Patch\n*** Update File: notes.md\n@@\n-x\n+y\n*** End Patch\n"
    r = run_command_without_python(codex_payload(tmp_path, patch), tmp_path)
    assert r.returncode == 0
    assert not r.stderr


def test_without_python_a_patch_to_source_files_is_silent(tmp_path):
    patch = "*** Begin Patch\n*** Update File: main.py\n@@\n-x\n+y\n*** End Patch\n"
    r = run_command_without_python(codex_payload(tmp_path, patch), tmp_path)
    assert r.returncode == 0
    assert not r.stderr


def test_without_python_a_spaced_filename_is_one_candidate(tmp_path):
    (tmp_path / "decision record.md").write_text(SIGNATURE_RECORD)
    patch = "*** Begin Patch\n*** Update File: decision record.md\n@@\n-x\n+y\n*** End Patch\n"
    r = run_command_without_python(codex_payload(tmp_path, patch), tmp_path)
    assert r.returncode == 2
    assert str(tmp_path / "decision record.md") in r.stderr


def test_a_spaced_filename_reaches_the_python_hook(tmp_path):
    f = tmp_path / "decision record.md"
    f.write_text(BAD_RECORD)
    patch = "*** Begin Patch\n*** Update File: decision record.md\n@@\n-x\n+y\n*** End Patch\n"
    r = run_hook(codex_payload(tmp_path, patch))
    assert r.returncode == 2
    assert str(f) in r.stderr


def test_without_python_a_title_string_in_source_code_is_silent(tmp_path):
    """Re-review 2026-09-15: the fallback scanned the whole payload for a
    title and flagged a Python file that quoted one."""
    patch = (
        "*** Begin Patch\n*** Add File: example.py\n"
        '+signature = "# Decision Record: example"\n*** End Patch\n'
    )
    r = run_command_without_python(codex_payload(tmp_path, patch), tmp_path)
    assert r.returncode == 0
    assert not r.stderr


def test_without_python_an_added_title_line_in_a_markdown_patch_is_not_validated(tmp_path):
    r = run_command_without_python(codex_payload(tmp_path, codex_patch("record.md")), tmp_path)
    assert r.returncode == 2
    assert "not validated" in r.stderr


def test_without_python_a_mixed_patch_attributes_titles_per_file(tmp_path):
    """Re-review 2026-09-15: a README edit plus a Python file quoting a record
    title was reported as a record write; the title belongs to the .py file."""
    one, two = tmp_path / "one", tmp_path / "two"
    one.mkdir()
    two.mkdir()
    (one / "README.md").write_text("# Readme\n")
    patch = (
        "*** Begin Patch\n*** Update File: README.md\n@@\n-a\n+b\n"
        "*** Add File: example.py\n+# Decision Record: this is a Python comment\n*** End Patch\n"
    )
    r = run_command_without_python(codex_payload(one, patch), one)
    assert r.returncode == 0
    assert not r.stderr
    # the same title added to a Markdown file in the same patch is a record
    patch = (
        "*** Begin Patch\n*** Add File: example.py\n+x = 1\n"
        "*** Add File: record.md\n+# Decision Record: ship?\n*** End Patch\n"
    )
    r = run_command_without_python(codex_payload(two, patch), two)
    assert r.returncode == 2
    assert "not validated" in r.stderr


# PR #34 review: the no-Python path sniffed every heading in the file's head,
# so an ordinary document that quoted or embedded a record title was reported
# as a record write -- contradicting "every other write stays silent" and
# diverging from `looks_like_record`, which classifies the title line only.


def test_without_python_a_document_quoting_a_record_title_is_silent(tmp_path):
    f = tmp_path / "notes.md"
    f.write_text(
        "# Notes on record formats\n\n"
        "The validator keys off a title line like:\n\n"
        "# Decision Record: ship or hold\n\n"
        "...which is why the sniff matters.\n"
    )
    assert hook_module.looks_like_record(str(f)) is False
    r = run_command_without_python({"tool_input": {"file_path": str(f)}}, tmp_path)
    assert r.returncode == 0
    assert not r.stderr


def test_without_python_a_record_behind_frontmatter_is_reported(tmp_path):
    f = tmp_path / "record.md"
    f.write_text("---\ntitle: x\n---\n\n" + SIGNATURE_RECORD)
    assert hook_module.looks_like_record(str(f)) is True
    r = run_command_without_python({"tool_input": {"file_path": str(f)}}, tmp_path)
    assert r.returncode == 2
    assert "not validated" in r.stderr


def test_without_python_unterminated_frontmatter_fails_closed(tmp_path):
    f = tmp_path / "open.md"
    f.write_text("---\ntitle: x\n\n# Notes\n")
    r = run_command_without_python({"tool_input": {"file_path": str(f)}}, tmp_path)
    assert r.returncode == 2
    assert "not validated" in r.stderr


def test_without_python_a_record_behind_crlf_frontmatter_is_reported(tmp_path):
    """The awk delimiter test compared against a bare `---`, so a CRLF file's
    `---\r` never opened frontmatter and its record went unreported."""
    f = tmp_path / "record.md"
    f.write_bytes(b"---\r\ntitle: x\r\n---\r\n\r\n# Investigation: why\r\n\r\n## Problem\r\n")
    assert hook_module.looks_like_record(str(f)) is True
    r = run_command_without_python({"tool_input": {"file_path": str(f)}}, tmp_path)
    assert r.returncode == 2
    assert "not validated" in r.stderr


def test_shell_and_python_agree_on_the_title_sniff(tmp_path):
    """The two paths must classify the same files the same way."""
    cases = {
        "record.md": SIGNATURE_RECORD,
        "quotes-a-title.md": "# Notes\n\n# Decision Record: ship or hold\n",
        "frontmatter-record.md": "---\na: b\n---\n\n# Investigation: why\n",
        "plain.md": "# Meeting notes\n\nnothing here\n",
        "blank-then-record.md": "\n\n# Exploration: shape of the table\n",
        "crlf-record.md": "# Investigation: why\r\n\r\n## Problem\r\n",
        "crlf-frontmatter-record.md": "---\r\na: b\r\n---\r\n\r\n# Investigation: why\r\n",
        "crlf-plain.md": "---\r\na: b\r\n---\r\n\r\n# Meeting notes\r\n",
    }
    for i, (name, text) in enumerate(cases.items()):
        case_dir = tmp_path / f"case{i}"
        case_dir.mkdir()
        f = case_dir / name
        f.write_bytes(text.encode())
        shell = run_command_without_python({"tool_input": {"file_path": str(f)}}, case_dir)
        assert shell.returncode == (2 if hook_module.looks_like_record(str(f)) else 0), name


# Issue #64: with neither CLAUDE_PLUGIN_ROOT nor PLUGIN_ROOT set, the wrapper
# exec'd `python3 /hooks/check_record_hook.py` and crashed on every write.
# The wrapper now derives the plugin root from its own location, so a
# direct invocation behaves exactly like a hosted one.

WRAPPER = REPO / "hooks" / "check_record_hook.sh"


def run_wrapper_without_root(payload: dict) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PLUGIN_ROOT", "PLUGIN_ROOT")}
    return subprocess.run(
        ["sh", str(WRAPPER)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_wrapper_without_root_env_still_validates_a_record(tmp_path):
    f = tmp_path / "record.md"
    f.write_text(SIGNATURE_RECORD)
    r = run_wrapper_without_root({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 2
    assert "structural findings" in r.stderr
    assert "can't open file" not in r.stderr


def test_wrapper_without_root_env_is_silent_on_a_non_record(tmp_path):
    f = tmp_path / "notes.md"
    f.write_text("# Meeting notes\n")
    r = run_wrapper_without_root({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0
    assert not r.stderr


def test_wrapper_without_root_env_is_silent_on_source(tmp_path):
    f = tmp_path / "main.py"
    f.write_text("print('hi')\n")
    r = run_wrapper_without_root({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0
    assert not r.stderr


def test_wrapper_relative_invocation_with_cdpath_still_validates(tmp_path):
    """Codex review: `cd` echoes its destination when CDPATH is set, which
    corrupted the derived root."""
    f = tmp_path / "record.md"
    f.write_text(SIGNATURE_RECORD)
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PLUGIN_ROOT", "PLUGIN_ROOT")}
    env["CDPATH"] = "."
    r = subprocess.run(
        ["sh", "hooks/check_record_hook.sh"],
        input=json.dumps({"tool_input": {"file_path": str(f)}}),
        capture_output=True,
        text=True,
        env=env,
        cwd=REPO,
        check=False,
    )
    assert r.returncode == 2
    assert "structural findings" in r.stderr


def run_wrapper_minimal(
    payload: dict, tmp_path: Path, env_extra: dict
) -> subprocess.CompletedProcess:
    """Direct invocation with the documented fallback utility set only."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    for tool in ("sh", "sed", "head", "grep", "awk", "cat"):
        real = shutil.which(tool)
        assert real, tool
        (bin_dir / tool).symlink_to(real)
    env = {"PATH": str(bin_dir), **env_extra}
    return subprocess.run(
        [str(bin_dir / "sh"), str(WRAPPER)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_wrapper_without_root_env_and_without_python_reports_not_validated(tmp_path):
    f = tmp_path / "record.md"
    f.write_text(SIGNATURE_RECORD)
    r = run_wrapper_minimal({"tool_input": {"file_path": str(f)}}, tmp_path, {})
    assert r.returncode == 2
    assert "not validated (python3 is not on PATH)" in r.stderr


def test_wrapper_without_root_env_and_without_python_is_silent_on_a_non_record(tmp_path):
    f = tmp_path / "README.md"
    f.write_text("# Readme\n")
    r = run_wrapper_minimal({"tool_input": {"file_path": str(f)}}, tmp_path, {})
    assert r.returncode == 0
    assert not r.stderr


def test_missing_python_hook_is_reported_as_missing_hook_not_missing_python(tmp_path):
    """Codex review: a root with no hook file fell into the shell path and
    blamed python3, which decision 006's structural-facts rule forbids."""
    f = tmp_path / "record.md"
    f.write_text(SIGNATURE_RECORD)
    r = subprocess.run(
        ["sh", str(WRAPPER)],
        input=json.dumps({"tool_input": {"file_path": str(f)}}),
        capture_output=True,
        text=True,
        env={**os.environ, "CLAUDE_PLUGIN_ROOT": "/does-not-exist"},
        check=False,
    )
    assert r.returncode == 2
    assert "not validated" in r.stderr
    assert "Python hook is missing" in r.stderr
    assert "python3 is not on PATH" not in r.stderr


# Issue #76: behavioral cases for the improvised profile-route titles on each
# path a record write can take.
PROFILE_TITLES = (
    "# Entity profile: Northgate Clinic account",
    "# Exploration (profile route, entity): Northgate Clinic account",
)
# Recognized (carries a required heading) and incomplete (no Scope slot).
PROFILE_BODY = "\n\n## Frame-lite\n\n- Effort budget: 6 queries\n\n## Orientation record\n"
UPDATE_PATCH = "*** Begin Patch\n*** Update File: exploration-log.md\n@@\n-x\n+y\n*** End Patch\n"


@pytest.mark.parametrize("title", PROFILE_TITLES)
def test_profile_title_write_reports_findings(tmp_path, title):
    f = tmp_path / "exploration-log.md"
    f.write_text(title + PROFILE_BODY)
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 2
    assert "structural findings" in r.stderr
    assert "'- Scope:'" in r.stderr


@pytest.mark.parametrize("title", PROFILE_TITLES)
def test_profile_title_on_disk_apply_patch_reports_findings(tmp_path, title):
    f = tmp_path / "exploration-log.md"
    f.write_text(title + PROFILE_BODY)
    r = run_hook(codex_payload(tmp_path, UPDATE_PATCH))
    assert r.returncode == 2
    assert "structural findings" in r.stderr
    assert str(f) in r.stderr


@pytest.mark.parametrize("title", PROFILE_TITLES)
def test_without_python_profile_title_write_is_not_validated(tmp_path, title):
    f = tmp_path / "exploration-log.md"
    f.write_text(title + PROFILE_BODY)
    r = run_command_without_python({"tool_input": {"file_path": str(f)}}, tmp_path)
    assert r.returncode == 2
    assert "not validated" in r.stderr


@pytest.mark.parametrize("title", PROFILE_TITLES)
def test_without_python_profile_title_on_disk_apply_patch_is_not_validated(tmp_path, title):
    f = tmp_path / "exploration-log.md"
    f.write_text(title + PROFILE_BODY)
    r = run_command_without_python(codex_payload(tmp_path, UPDATE_PATCH), tmp_path)
    assert r.returncode == 2
    assert "not validated" in r.stderr
    assert str(f) in r.stderr


@pytest.mark.parametrize("title", PROFILE_TITLES)
def test_without_python_profile_title_added_by_patch_is_not_validated(tmp_path, title):
    patch = f"*** Begin Patch\n*** Add File: exploration-log.md\n+{title}\n*** End Patch\n"
    r = run_command_without_python(codex_payload(tmp_path, patch), tmp_path)
    assert r.returncode == 2
    assert "a record written by apply_patch was not validated" in r.stderr


def test_entity_profile_note_without_required_heading_is_silent(tmp_path):
    """The hook surface: a signature match with no required heading is a
    user's own note. The validator CLI's exit 2 for the same file is a
    different surface, pinned in test_check_record.py."""
    f = tmp_path / "notes.md"
    f.write_text("# Entity profile: notes\n\nno headings here\n")
    assert hook_module.looks_like_record(str(f)) is True  # the sniff matches
    r = run_hook({"tool_input": {"file_path": str(f)}})
    assert r.returncode == 0
    assert not r.stderr
