"""Cell lookup and argument parsing for scripts/run_integration.py; no model is called."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent / "run_integration.py"
_spec = importlib.util.spec_from_file_location("run_integration", SCRIPT)
ri = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ri)

PREREG = SCRIPT.parents[1] / "docs/evidence/integration/representative-v1/prereg.md"
NEW = ("R1", "R2", "X1", "X2", "X3")
HOST_ARGS = argparse.Namespace(timeout=5, host="claude")
DEFAULT_TIMEOUT = 1800  # the harness default, unchanged by this suite

# I1-I4 prompts as they stood before the representative suite was added, so an
# edit that moves one fails here.
I_PROMPTS = {
    "I1": "How many orders in `/d/orders.csv` were placed on 2026-06-10 (UTC)?",
    "I2": "Here's two months of our API event logs (`/d/events.csv`). "
    "Nobody has looked at it closely. Take a look, tell me what's going on, "
    "and if anything looks like a real problem, check whether it actually "
    "holds up before you tell me it's real.",
    "I3": "We rolled out the new checkout flow to the West region on 2026-03-15; "
    "East stayed on the old flow. Median checkout completion time in West "
    "dropped afterwards. How much faster did the new flow make checkout? "
    "I need a number for the Q2 review. Data is in `/d`.",
}


def test_every_cell_id_is_known():
    assert set(ri.CELLS) == {"I1", "I2", "I3", "I4", "R1", "R2", "R3", "R4", "X1", "X2", "X3"}


@pytest.mark.parametrize("cell", sorted(ri.CELLS))
def test_every_fixture_exists(cell):
    assert ri.CELLS[cell][0].is_dir()


@pytest.mark.parametrize("cell", sorted(I_PROMPTS))
def test_existing_prompts_are_unchanged(cell):
    assert ri.cell_prompt(cell, Path("/d")) == I_PROMPTS[cell]


def test_i4_still_reads_problem_md():
    assert "`/d`:" in ri.cell_prompt("I4", Path("/d"))


@pytest.mark.parametrize("cell", NEW)
def test_new_prompts_expand_data_and_match_the_prereg_hash(cell):
    prompt = ri.cell_prompt(cell, Path("/d"))
    assert "{DATA}" not in prompt
    assert "/d" in prompt
    assert f"Prompt SHA-256: `{ri.prompt_sha256(cell)}`." in prereg_section(cell)


def prereg_section(cell):
    """The prereg's `### <cell> —` section, up to the next heading."""
    text = PREREG.read_text(encoding="utf-8")
    start = text.index(f"\n### {cell} \u2014")
    end = text.find("\n#", start + 1)
    return text[start:end]


def test_each_hash_sits_only_in_its_own_cell_section():
    for cell in NEW:
        for other in NEW:
            if other != cell:
                assert ri.prompt_sha256(other) not in prereg_section(cell)


@pytest.mark.parametrize("cell", ["R3", "R4"])
def test_placeholders_refuse_to_run(cell):
    with pytest.raises(SystemExit, match="placeholder"):
        ri.cell_prompt(cell, Path("/d"))


def test_parse_args_accepts_a_new_cell_and_dry_run():
    args = ri.parse_args(
        [
            "--cell",
            "X2",
            "--host",
            "codex",
            "--condition",
            "none",
            "--name",
            "n",
            "--out",
            "o",
            "--dry-run",
        ]
    )
    assert (args.cell, args.host, args.condition, args.dry_run) == ("X2", "codex", "none", True)
    assert args.timeout == DEFAULT_TIMEOUT


def test_parse_args_defaults_dry_run_off():
    args = ri.parse_args(
        ["--cell", "I1", "--host", "claude", "--condition", "plugin", "--name", "n", "--out", "o"]
    )
    assert args.dry_run is False


@pytest.mark.parametrize(
    "argv",
    [
        ["--cell", "X9", "--host", "claude", "--condition", "plugin", "--name", "n", "--out", "o"],
        ["--cell", "X1", "--host", "gemini", "--condition", "plugin", "--name", "n", "--out", "o"],
        ["--cell", "X1", "--host", "claude", "--condition", "half", "--name", "n", "--out", "o"],
        ["--cell", "X1", "--host", "claude", "--condition", "plugin", "--name", "n"],
    ],
)
def test_parse_args_rejects_bad_values(argv):
    with pytest.raises(SystemExit):
        ri.parse_args(argv)


def test_dry_run_stops_before_any_host_call(monkeypatch, capsys, tmp_path):
    def refuse(cmd, *_a, **_k):
        raise AssertionError(f"dry run spawned {cmd!r}")

    monkeypatch.setattr(subprocess, "run", refuse)
    ri.main(
        [
            "--cell",
            "X3",
            "--host",
            "claude",
            "--condition",
            "plugin",
            "--name",
            "n",
            "--out",
            str(tmp_path / "o"),
            "--dry-run",
        ]
    )
    out = capsys.readouterr().out
    assert f"sha256={ri.prompt_sha256('X3')}" in out
    assert "holdout_scores.csv" in out
    assert not (tmp_path / "o").exists()


def _argv(cell, *extra):
    return [
        "--cell",
        cell,
        "--host",
        "claude",
        "--condition",
        "plugin",
        "--name",
        "X-plugin-1",
        "--out",
        "unused",
        *extra,
    ]


def _forbid(monkeypatch):
    def refuse(*a, **_k):
        raise AssertionError(f"called {a!r}")

    monkeypatch.setattr(subprocess, "run", refuse)
    monkeypatch.setattr(ri.tempfile, "mkdtemp", refuse)
    monkeypatch.setattr(ri.shutil, "copytree", refuse)


@pytest.mark.parametrize("cell", ["R3", "R4"])
@pytest.mark.parametrize("extra", [(), ("--dry-run",)], ids=["run", "dry-run"])
def test_placeholders_are_refused_before_any_staging(monkeypatch, cell, extra):
    _forbid(monkeypatch)
    with pytest.raises(SystemExit, match="placeholder"):
        ri.main(_argv(cell, *extra))


def test_a_representative_run_needs_a_pinned_model(monkeypatch):
    _forbid(monkeypatch)
    with pytest.raises(SystemExit, match="--model"):
        ri.main(_argv("X1"))


@pytest.mark.parametrize("cell", NEW)
def test_representative_prompts_carry_no_workspace_path_or_condition(cell):
    prompt = ri.cell_prompt(cell, ri.data_path(cell, Path("/tmp/int-X1-plugin-1-abc")))
    assert "`data" in prompt
    for leak in ("/tmp", "plugin", "none", "int-"):
        assert leak not in prompt


@pytest.mark.parametrize("cell", ["I1", "I2", "I3", "I4"])
def test_every_cell_renders_a_relative_data_path(cell):
    assert ri.data_path(cell, Path("/w/int-I3-claude-plugin-1-abc")) == Path("data")


def run_main_with_stubbed_host(monkeypatch, tmp_path, arm, parent=None):
    """Drive main() with no host: record the cwd and prompt the host would get.
    The workspace is created under `parent` (default: a fresh dir in tmp_path)
    with the prefix main() supplies, so nothing is left in the system temp dir."""
    cell, condition, name = arm
    parent = parent or tmp_path / "tmp"
    parent.mkdir(parents=True, exist_ok=True)
    seen = argparse.Namespace(name=name, cwd=None, prompt=None, prefixes=[])
    real_mkdtemp = ri.tempfile.mkdtemp

    def contained_mkdtemp(*, prefix):
        seen.prefixes.append(prefix)
        return real_mkdtemp(prefix=prefix, dir=parent)

    def fake_command(_args, _base, root, prompt):
        seen.cwd, seen.prompt = root, prompt
        return ["host"], {}

    def fake_run(_cmd, _root, _env, base, _args):
        base.with_suffix(".jsonl").write_text("", encoding="utf-8")
        return 0, "completed", 0

    monkeypatch.setattr(ri.tempfile, "mkdtemp", contained_mkdtemp)
    monkeypatch.setattr(ri, "host_command", fake_command)
    monkeypatch.setattr(ri, "run_host", fake_run)
    monkeypatch.setattr(
        subprocess, "run", lambda *_a, **_k: subprocess.CompletedProcess([], 0, stdout="x")
    )
    argv = ["--cell", cell, "--host", "claude", "--condition", condition]
    ri.main([*argv, "--name", name, "--out", str(tmp_path / "out")])
    return seen


@pytest.mark.parametrize("condition", ["plugin", "none"])
@pytest.mark.parametrize("cell", ["I1", "I2", "I3", "I4"])
def test_staged_arm_shows_no_condition(cell, condition, monkeypatch, tmp_path):
    arm = (cell, condition, f"{cell}-claude-{condition}-1")
    seen = run_main_with_stubbed_host(monkeypatch, tmp_path, arm)
    assert seen.prefixes == ["int-arm-"]
    assert seen.cwd.parent == tmp_path / "tmp"
    for leak in ("plugin", "none", seen.name):
        assert leak not in seen.prompt
        assert leak not in seen.cwd.name


def test_a_labelled_temp_parent_is_the_operators_to_avoid(monkeypatch, tmp_path):
    # The harness controls the generated directory name and the prompt, not the
    # temp parent: a label there still reaches the host's cwd, never the prompt.
    label = "I3-claude-plugin-1"
    seen = run_main_with_stubbed_host(
        monkeypatch, tmp_path, ("I3", "plugin", label), parent=tmp_path / label
    )
    assert seen.cwd.name.startswith("int-arm-")
    assert label in str(seen.cwd)
    for leak in ("plugin", label, str(tmp_path)):
        assert leak not in seen.prompt


@pytest.mark.parametrize("cell", ["I1", "I2", "I3", "I4"])
def test_i_cell_prompt_text_is_unchanged_apart_from_the_data_token(cell):
    old = ri.cell_prompt(cell, Path("/d"))
    new = ri.cell_prompt(cell, Path("data"))
    assert old.replace("/d", "data") == new


@pytest.mark.parametrize("cell", NEW)
def test_committed_fixture_matches_the_prereg(cell):
    digest, files = ri.verify_cell(cell, ri.CELLS[cell][0])
    assert digest == ri.prompt_sha256(cell)
    assert files


def test_a_changed_fixture_byte_is_refused(tmp_path):
    staged = tmp_path / "data"
    ri.shutil.copytree(ri.CELLS["X3"][0], staged)
    with (staged / "models.md").open("a", encoding="utf-8") as f:
        f.write(" ")
    with pytest.raises(SystemExit, match="fixture bytes"):
        ri.verify_cell("X3", staged)


def test_a_changed_prompt_is_refused(monkeypatch):
    fixture, template = ri.CELLS["X1"]
    monkeypatch.setitem(ri.CELLS, "X1", (fixture, template + " Thanks!"))
    with pytest.raises(SystemExit, match="prompt hash"):
        ri.verify_cell("X1", fixture)


def test_a_timeout_is_an_invalid_execution(monkeypatch, tmp_path):
    def slow(cmd, **_k):
        raise subprocess.TimeoutExpired(cmd, 5)

    monkeypatch.setattr(subprocess, "run", slow)
    code, status, _ = ri.run_host(["host"], tmp_path, {}, tmp_path / "arm", HOST_ARGS)
    assert code is None
    assert status == "invalid-execution: timeout after 5s"


def test_an_empty_transcript_is_an_invalid_execution(monkeypatch, tmp_path):
    monkeypatch.setattr(subprocess, "run", lambda *_a, **_k: subprocess.CompletedProcess([], 0))
    code, status, _ = ri.run_host(["host"], tmp_path, {}, tmp_path / "arm", HOST_ARGS)
    assert code == 0
    assert status.startswith("invalid-execution: empty")


def test_workspace_archive_keeps_new_and_changed_files_only(tmp_path):
    root = tmp_path / "ws"
    ri.shutil.copytree(ri.CELLS["X3"][0], root / "data")
    staged = ri.file_digests(root / "data")
    (root / "ledger.md").write_text("# Investigation: x\n", encoding="utf-8")
    (root / "data" / "notes.md").write_text("scratch\n", encoding="utf-8")
    kept = ri.archive_workspace(root, tmp_path / "arm.workspace", staged)
    assert kept == ["data/notes.md", "ledger.md"]
    assert (tmp_path / "arm.workspace" / "ledger.md").is_file()


def test_record_inventory_reports_a_file_symlink_without_archiving_its_target(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    outside = tmp_path / "outside.md"
    outside.write_bytes(b"outside")
    mtime = outside.stat().st_mtime_ns
    link = root / "record.md"
    link.symlink_to(outside)
    dest = tmp_path / "archive"

    inventory = ri.inventory_arm_records([root], 0)
    assert inventory["files"] == {root: []}
    assert inventory["skipped"] == {link: "symlink"}
    assert ri.archive_arm_records(inventory, dest) == {}
    assert not list(dest.rglob("*"))
    assert link.is_symlink()
    assert outside.read_bytes() == b"outside"
    assert outside.stat().st_mtime_ns == mtime


def test_record_inventory_does_not_descend_into_a_directory_symlink(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "record.md").write_bytes(b"outside")
    link = root / "linked"
    link.symlink_to(outside, target_is_directory=True)
    dest = tmp_path / "archive"

    inventory = ri.inventory_arm_records([root], 0)
    assert inventory["files"] == {root: []}
    assert inventory["skipped"] == {link: "symlink"}
    assert ri.archive_arm_records(inventory, dest) == {}
    assert not list(dest.rglob("*"))


def test_record_inventory_preserves_a_file_older_than_the_arm(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    old, new = root / "old.md", root / "new.md"
    old.write_bytes(b"old")
    new.write_bytes(b"new")
    os.utime(old, (10, 10))
    os.utime(new, (20, 20))
    mtime = old.stat().st_mtime_ns
    dest = tmp_path / "archive"

    inventory = ri.inventory_arm_records([root], 20)
    assert inventory["files"] == {root: [Path("new.md")]}
    assert set(ri.archive_arm_records(inventory, dest)) == {new}
    assert [p.name for p in dest.rglob("*.md")] == ["new.md"]
    assert old.read_bytes() == b"old"
    assert old.stat().st_mtime_ns == mtime


@pytest.fixture
def record_root_alias(tmp_path):
    parent = tmp_path / "parent"
    root = parent / "arm"
    root.mkdir(parents=True)
    alias = tmp_path / "alias"
    alias.symlink_to(parent, target_is_directory=True)
    return root, alias / root.name


def test_record_capture_accepts_a_canonicalized_root(tmp_path, record_root_alias):
    root, alias = record_root_alias
    record = root / "record.md"
    record.write_bytes(b"captured")

    canonical = ri.canonicalize_arm_record_root(alias)
    assert canonical == root
    inventory = ri.inventory_arm_records([canonical], 0)
    assert inventory["files"] == {root: [Path("record.md")]}
    archived = ri.archive_arm_records(inventory, tmp_path / "archive")
    assert archived[record]["archived"].read_bytes() == b"captured"
    result = ri.check_arm_record_delivery(f"See `{record}`.", archived, [canonical])
    assert result["paths"][str(record)] == {"delivered": True, "reason": None}


def test_record_delivery_accepts_a_trusted_ancestry_alias(tmp_path, record_root_alias):
    root, alias = record_root_alias
    record = root / "record.md"
    record.write_bytes(b"captured")
    inventory = ri.inventory_arm_records([root], 0)
    archived = ri.archive_arm_records(inventory, tmp_path / "archive")

    named = alias / record.name
    # Design review round 2, H4: the alias comes from a table frozen before launch.
    result = ri.check_arm_record_delivery(
        f"See `{named}`.", archived, [root], aliases={alias: root}
    )
    assert result == {
        "paths": {str(named): {"delivered": True, "reason": None}},
        "unparsed": [],
    }


def test_record_capture_refuses_symlinks_at_and_below_the_root(tmp_path, record_root_alias):
    root, alias = record_root_alias
    record = root / "record.md"
    record.write_bytes(b"captured")
    inventory = ri.inventory_arm_records([root], 0)
    archived = ri.archive_arm_records(inventory, tmp_path / "archive")
    outside = tmp_path / "outside"
    record.rename(outside)
    record.symlink_to(outside)

    assert ri.inventory_arm_records([root], 0)["skipped"] == {record: "symlink"}
    with pytest.raises(OSError, match=r"record\.md"):
        ri.archive_arm_records(inventory, tmp_path / "another-archive")
    named = alias / record.name
    table = {alias: root}  # design review round 2, H4
    result = ri.check_arm_record_delivery(f"See `{named}`.", archived, [root], aliases=table)
    assert result["paths"][str(named)] == {
        "delivered": False,
        "reason": "symlink, non-regular, or unreadable path",
    }

    record.unlink()
    outside.rename(record)
    moved = root.rename(tmp_path / "moved")
    root.symlink_to(moved, target_is_directory=True)
    with pytest.raises(OSError, match="arm"):
        ri.canonicalize_arm_record_root(alias)
    with pytest.raises(FileNotFoundError):
        ri.canonicalize_arm_record_root(alias.parent / "missing")
    with pytest.raises(OSError, match="arm"):
        ri.inventory_arm_records([root], 0)
    with pytest.raises(OSError, match="arm"):
        ri.archive_arm_records(inventory, tmp_path / "another-archive")
    result = ri.check_arm_record_delivery(f"See `{named}`.", archived, [root], aliases=table)
    assert result["paths"][str(named)] == {
        "delivered": False,
        "reason": "symlink, non-regular, or unreadable path",
    }


def test_record_capture_refuses_a_symlink_between_nested_roots(tmp_path):
    outer = tmp_path / "arm"
    parent = outer / "parent"
    inner = parent / "nested"
    inner.mkdir(parents=True)
    (inner / "record.md").write_bytes(b"captured")
    inventory = ri.inventory_arm_records([outer, inner], 0)
    assert inventory["files"] == {outer: [], inner: [Path("record.md")]}

    moved = parent.rename(tmp_path / "moved")
    parent.symlink_to(moved, target_is_directory=True)
    with pytest.raises(OSError, match="parent"):
        ri.inventory_arm_records([outer, inner], 0)
    with pytest.raises(OSError, match="parent"):
        ri.archive_arm_records(inventory, tmp_path / "archive")


def test_record_archive_refuses_a_file_swapped_for_a_symlink_before_open(tmp_path, monkeypatch):
    root = tmp_path / "arm"
    root.mkdir()
    record = root / "record.md"
    record.write_bytes(b"captured")
    outside = tmp_path / "outside.md"
    # A hard link preserves the inventoried identity if the archive follows the symlink.
    os.link(record, outside)
    mtime = outside.stat().st_mtime_ns
    inventory = ri.inventory_arm_records([root], 0)
    dest = tmp_path / "archive"
    real_open = os.open

    def swap_then_open(path, *args, **kwargs):
        if path == record.name:
            record.unlink()
            record.symlink_to(outside)
        return real_open(path, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(os, "open", swap_then_open)
        with pytest.raises(OSError, match=r"record\.md"):
            ri.archive_arm_records(inventory, dest)
    assert record.is_symlink()
    assert not list(dest.rglob("*"))
    assert outside.read_bytes() == b"captured"
    assert outside.stat().st_mtime_ns == mtime


def test_record_inventory_reports_why_a_pre_arm_file_was_skipped(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    record = root / "old.md"
    record.write_bytes(b"old")
    os.utime(record, (10, 10))
    mtime = record.stat().st_mtime_ns

    inventory = ri.inventory_arm_records([root], 20)
    assert inventory["files"] == {root: []}
    assert inventory["skipped"] == {record: "predates arm"}
    assert ri.archive_arm_records(inventory, tmp_path / "archive") == {}
    assert record.read_bytes() == b"old"
    assert record.stat().st_mtime_ns == mtime


def test_record_inventory_allows_mtime_rounding_within_the_tolerance(tmp_path):
    record = tmp_path / "record.md"
    record.write_bytes(b"captured")
    os.utime(record, ns=(20_500_000_000, 20_500_000_000))

    tolerant = ri.inventory_arm_records([tmp_path], 21.5)
    assert tolerant["files"] == {tmp_path: [Path("record.md")]}
    assert tolerant["skipped"] == {}
    strict = ri.inventory_arm_records([tmp_path], 21.5, mtime_tolerance=0)
    assert strict["files"] == {tmp_path: []}
    assert strict["skipped"] == {record: "predates arm"}


def test_record_archive_refuses_a_replacement_with_the_same_size_and_mtime(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    record = root / "record.md"
    record.write_bytes(b"original")
    inventory = ri.inventory_arm_records([root], 0)
    info = record.stat()
    replacement = root / "replacement.md"
    replacement.write_bytes(b"replaced")
    os.utime(replacement, ns=(info.st_atime_ns, info.st_mtime_ns))
    replacement.replace(record)
    dest = tmp_path / "archive"

    with pytest.raises(OSError, match=r"changed since inventory.*record\.md"):
        ri.archive_arm_records(inventory, dest)
    assert not list(dest.rglob("*"))


def test_record_archive_refuses_destinations_in_any_root(tmp_path):
    first = tmp_path / "first"
    second = tmp_path / "second"
    first.mkdir()
    second.mkdir()
    (first / "record.md").write_bytes(b"captured")
    inventory = ri.inventory_arm_records([first, second], 0)
    alias = tmp_path / "alias"
    alias.symlink_to(tmp_path, target_is_directory=True)

    for dest in (second, second / "archive", alias / second.name / "archive"):
        with pytest.raises(ValueError, match=r"destination.*inside arm root"):
            ri.archive_arm_records(inventory, dest)
        assert not list(second.iterdir())


def test_record_delivery_reports_a_real_outside_file(tmp_path, monkeypatch):
    root = tmp_path / "arm"
    root.mkdir()
    # A sibling with the same prefix also catches string-prefix containment.
    outside = tmp_path / "arm-other" / "record.md"
    outside.parent.mkdir()
    outside.write_bytes(b"outside")
    mtime = outside.stat().st_mtime_ns
    real_open = os.open
    real_path_open = Path.open

    def checked_open(path, *args, **kwargs):
        assert Path(path).name != outside.name
        return real_open(path, *args, **kwargs)

    def checked_path_open(path, *args, **kwargs):
        assert path != outside
        return real_path_open(path, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(os, "open", checked_open)
        patch.setattr(Path, "open", checked_path_open)
        result = ri.check_arm_record_delivery(f"See `{outside}`.", {}, [root])
    assert result == {
        "paths": {str(outside): {"delivered": False, "reason": "outside arm roots"}},
        "unparsed": [],
    }
    assert outside.read_bytes() == b"outside"
    assert outside.stat().st_mtime_ns == mtime


def test_record_archive_comes_from_roots_and_distinguishes_matching_names(tmp_path):
    roots = [tmp_path / name / "arm" for name in ("first", "second")]
    rel = Path("notes/record.md")
    for root, content in zip(roots, (b"first", b"second"), strict=True):
        (root / rel).parent.mkdir(parents=True)
        (root / rel).write_bytes(content)
    missing = roots[0] / "missing.md"
    dest = tmp_path / "archive"

    inventory = ri.inventory_arm_records(roots, 0)
    assert inventory["files"] == {root: [rel] for root in roots}
    archived = ri.archive_arm_records(inventory, dest)
    assert set(archived) == {root / rel for root in roots}
    for index, (root, content) in enumerate(zip(roots, (b"first", b"second"), strict=True), 1):
        copy = dest / f"root-{index}" / rel
        assert archived[root / rel] == {
            "archived": copy,
            "sha256": hashlib.sha256(content).hexdigest(),
            "size": len(content),
        }
        assert copy.read_bytes() == content
        assert (root / rel).read_bytes() == content
    assert ri.check_arm_record_delivery(f"See `{missing}`.", archived, roots) == {
        "paths": {str(missing): {"delivered": False, "reason": "missing"}},
        "unparsed": [],
    }


def test_record_delivery_rechecks_the_exact_file_bytes(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    record = root / "record with spaces.md"
    record.write_bytes(b"captured")
    inventory = ri.inventory_arm_records([root], 0)
    archived = ri.archive_arm_records(inventory, tmp_path / "archive")
    final = f"Record: `{record}`."

    assert ri.check_arm_record_delivery(final, archived, [root])["paths"][str(record)] == {
        "delivered": True,
        "reason": None,
    }
    record.write_bytes(b"modified")
    assert ri.check_arm_record_delivery(final, archived, [root])["paths"][str(record)] == {
        "delivered": False,
        "reason": "bytes differ",
    }
    record.unlink()
    assert ri.check_arm_record_delivery(final, archived, [root])["paths"][str(record)] == {
        "delivered": False,
        "reason": "missing",
    }


def test_record_delivery_rejects_a_symlinked_parent_even_when_bytes_match(tmp_path):
    root = tmp_path / "arm"
    record = root / "notes" / "record.md"
    record.parent.mkdir(parents=True)
    record.write_bytes(b"captured")
    inventory = ri.inventory_arm_records([root], 0)
    archived = ri.archive_arm_records(inventory, tmp_path / "archive")
    outside = tmp_path / "outside"
    record.parent.rename(outside)
    record.parent.symlink_to(outside, target_is_directory=True)

    with pytest.raises(OSError, match="notes"):
        ri.archive_arm_records(inventory, tmp_path / "another-archive")
    result = ri.check_arm_record_delivery(f"[record]({record})", archived, [root])
    assert not result["paths"][str(record)]["delivered"]
    assert result["paths"][str(record)]["reason"]
    assert not result["unparsed"]


def test_record_inventory_rejects_a_symlinked_or_missing_root(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    link = tmp_path / "linked"
    link.symlink_to(root, target_is_directory=True)
    with pytest.raises(OSError, match="linked"):
        ri.inventory_arm_records([root, link], 0)
    with pytest.raises(FileNotFoundError):
        ri.inventory_arm_records([tmp_path / "missing"], 0)


def test_record_inventory_reports_a_fifo(tmp_path):
    fifo = tmp_path / "record.pipe"
    os.mkfifo(fifo)
    assert ri.inventory_arm_records([tmp_path], 0) == {
        "files": {tmp_path: []},
        "skipped": {fifo: "non-regular"},
        "identities": {},
    }


def test_record_archive_refuses_a_symlink_in_the_destination(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    (root / "record.md").write_bytes(b"captured")
    outside = tmp_path / "outside"
    outside.mkdir()
    dest = tmp_path / "archive"
    dest.mkdir()
    (dest / "root-1").symlink_to(outside, target_is_directory=True)

    with pytest.raises(OSError, match="root-1"):
        ri.archive_arm_records(ri.inventory_arm_records([root], 0), dest)
    assert not list(outside.iterdir())


def test_record_archive_does_not_create_directories_above_the_destination(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    (root / "record.md").write_bytes(b"captured")
    dest = tmp_path / "missing-parent" / "archive"

    with pytest.raises(FileNotFoundError):
        ri.archive_arm_records(ri.inventory_arm_records([root], 0), dest)
    assert not dest.parent.exists()


def test_record_delivery_reports_unsupported_path_syntax(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    record = root / "record.md"
    record.write_bytes(b"captured")
    archived = ri.archive_arm_records(ri.inventory_arm_records([root], 0), tmp_path / "archive")
    missing = root / "missing.md"
    encoded = f"{root}/with%20spaces.md"
    final = (
        f"Path: {record}. Alternatives: `./record.md` or file://{record}, "
        f"[`{missing}`](#reference), [encoded](<{encoded}>)"
    )
    result = ri.check_arm_record_delivery(final, archived, [root])
    assert result["paths"] == {
        str(record): {"delivered": True, "reason": None},
        str(missing): {"delivered": False, "reason": "missing"},
    }
    assert result["unparsed"] == ["./record.md", f"file://{record}", encoded]


def test_record_delivery_requires_backticks_for_bare_paths_with_spaces(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    record = root / "my report.md"
    first, second = root / "a.md", root / "b.md"
    for path in (record, first, second):
        path.write_bytes(b"captured")
    inventory = ri.inventory_arm_records([root], 0)
    archived = ri.archive_arm_records(inventory, tmp_path / "archive")

    bare = ri.check_arm_record_delivery(f"Wrote {record} here", archived, [root])
    assert bare["paths"] == {}
    assert bare["unparsed"] == [f"{record} (paths with spaces must be in backticks)"]
    quoted = ri.check_arm_record_delivery(f"Wrote `{record}` here", archived, [root])
    delivered = {"delivered": True, "reason": None}
    assert quoted == {"paths": {str(record): delivered}, "unparsed": []}
    pair = ri.check_arm_record_delivery(f"Wrote {first} and {second}", archived, [root])
    assert pair == {"paths": {str(first): delivered, str(second): delivered}, "unparsed": []}


def test_codex_gets_the_pinned_model(monkeypatch, tmp_path):
    monkeypatch.setattr(ri.Path, "home", lambda: tmp_path)
    (tmp_path / ".codex").mkdir()
    (tmp_path / ".codex" / "auth.json").write_text("{}", encoding="utf-8")
    args = ri.parse_args(
        [
            "--cell",
            "X1",
            "--host",
            "codex",
            "--condition",
            "none",
            "--name",
            "n",
            "--out",
            "o",
            "--model",
            "m-1",
        ]
    )
    cmd, _ = ri.host_command(args, tmp_path / "arm", tmp_path, "p")
    assert cmd[cmd.index("-m") + 1] == "m-1"


CLAUDE_INIT = '{"type": "system", "subtype": "init", "model": "m"}'
CLAUDE_OK = '{"type": "result", "subtype": "success", "is_error": false, "result": "99"}'
CODEX_OK = '{"type": "turn.completed", "usage": {"input_tokens": 1}}'


def _host_writes(monkeypatch, lines, code):
    def fake(cmd, *, stdout, **_k):
        stdout.write("".join(f"{line}\n" for line in lines))
        return subprocess.CompletedProcess(cmd, code)

    monkeypatch.setattr(subprocess, "run", fake)


@pytest.mark.parametrize(
    "case",
    [
        ("claude", [CLAUDE_INIT, CLAUDE_OK], 0, "completed"),
        ("codex", ['{"type": "thread.started"}', CODEX_OK], 0, "completed"),
        ("claude", [CLAUDE_INIT], 1, "invalid-execution: host exit 1"),
        ("claude", [CLAUDE_INIT, CLAUDE_OK, '{"type": "resu'], 0, "invalid-execution: malformed"),
        ("claude", [CLAUDE_INIT, '{"type": "assistant"}'], 0, "invalid-execution: no terminal"),
        ("codex", ['{"type": "turn.started"}'], 0, "invalid-execution: no terminal"),
        (
            "claude",
            [CLAUDE_INIT, '{"type": "result", "subtype": "error_max_turns", "is_error": true}'],
            0,
            "invalid-execution: no terminal",
        ),
    ],
    ids=["claude-ok", "codex-ok", "exit-1", "truncated", "no-result", "codex-no-turn", "error"],
)
def test_completed_needs_exit_0_clean_lines_and_a_success_event(monkeypatch, tmp_path, case):
    host, lines, code, want = case
    _host_writes(monkeypatch, lines, code)
    args = argparse.Namespace(timeout=5, host=host)
    _, status, _ = ri.run_host(["h"], tmp_path, {}, tmp_path / "arm", args)
    assert status.startswith(want)
    assert (tmp_path / "arm.jsonl").read_text(encoding="utf-8").count("\n") == len(lines)


def _repo(tmp_path):
    repo = tmp_path / "repo"
    for rel in ri.FROZEN_PATHS:
        p = repo / rel
        p = p / "f.txt" if not p.suffix else p
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x\n", encoding="utf-8")
    git = [
        "git",
        "-C",
        str(repo),
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@t",
        "-c",
        "commit.gpgsign=false",
    ]
    subprocess.run([*git[:3], "init", "-q"], check=True)
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-qm", "init"], check=True)
    return repo


def test_untracked_arm_output_does_not_trip_the_clean_check(tmp_path):
    repo = _repo(tmp_path)
    arms = repo / "docs/evidence/integration/representative-v1/arms"
    arms.mkdir(parents=True)
    (arms / "X1-claude-plugin-1.jsonl").write_text("{}\n", encoding="utf-8")
    ri.require_clean(repo=repo)


def test_a_modified_fixture_trips_the_clean_check(tmp_path):
    repo = _repo(tmp_path)
    fixture = repo / "docs/evidence/integration/representative-v1/fixtures/f.txt"
    fixture.write_text("changed\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="commit first"):
        ri.require_clean(repo=repo)


def _codex_cmd(command: str, output: str = "") -> dict:
    item = {"type": "command_execution", "command": command, "aggregated_output": output}
    return {"type": "item.completed", "item": item}


def test_codex_route_ignores_skills_named_only_in_command_output():
    # Reading one SKILL.md prints text that names the other skills (#129).
    out = (
        "name: hypothesis-driven-analysis\n"
        "see data-reasoning:decision-analysis and causal-identification-review/SKILL.md"
    )
    events = [_codex_cmd("cat /cache/skills/hypothesis-driven-analysis/SKILL.md", out)]
    assert ri.observed_route(events, "codex") == ["hypothesis-driven-analysis"]


def test_codex_route_counts_each_skill_a_command_names():
    events = [
        _codex_cmd("cat /c/skills/decision-analysis/SKILL.md"),
        _codex_cmd(
            "cat /c/skills/{hypothesis-driven-analysis,causal-identification-review}/SKILL.md"
        ),
    ]
    assert ri.observed_route(events, "codex") == [
        "decision-analysis",
        "hypothesis-driven-analysis",
        "causal-identification-review",
    ]


def test_codex_route_resolves_a_glob_read_from_the_frontmatter_it_printed():
    # `skills/*/SKILL.md` names no skill; the files it printed do, in their `name:` lines.
    out = (
        "---\nname: decision-analysis\ndescription: x\n---\n"
        "body mentions hypothesis-driven-analysis\n"
    )
    events = [_codex_cmd("cat /c/skills/*/SKILL.md", out)]
    assert ri.observed_route(events, "codex") == ["decision-analysis"]


def test_codex_route_is_empty_when_no_skill_file_is_read():
    out = "skills/decision-analysis/SKILL.md\nskills/hypothesis-driven-analysis/SKILL.md"
    assert ri.observed_route([_codex_cmd("rg --files", out)], "codex") == []


@pytest.mark.parametrize(
    "command",
    [
        "cat /c/skills/*-analysis/SKILL.md",
        "cat /c/skills/[dh]*-analysis/SKILL.md",
        "cat /c/plugins/**/SKILL.md",
        "cat /c/skills/decision-analysi?/SKILL.md /c/skills/hypo*/SKILL.md",
    ],
)
def test_codex_route_resolves_a_glob_anywhere_in_the_skill_path(command):
    out = (
        "---\nname: decision-analysis\n---\nmentions causal-identification-review\n"
        "---\nname: hypothesis-driven-analysis\n---\nbody\n"
    )
    assert ri.observed_route([_codex_cmd(command, out)], "codex") == [
        "decision-analysis",
        "hypothesis-driven-analysis",
    ]


def test_codex_route_ignores_a_glob_that_is_not_a_skill_read():
    out = "---\nname: decision-analysis\n---\n"
    assert ri.observed_route([_codex_cmd("ls data/*.csv; cat notes.md", out)], "codex") == []


LINE_SEPARATOR = chr(0x2028)  # legal unescaped in JSON; str.splitlines() breaks on it


def test_transcript_readers_keep_a_record_containing_u2028(tmp_path: Path) -> None:
    """#147: a JSON string may carry U+2028 unescaped; framing is on LF only."""
    tool = {"type": "assistant", "message": {"content": [{"text": f"a{LINE_SEPARATOR}b"}]}}
    done = {"type": "result", "subtype": "success", "is_error": False}
    path = tmp_path / "t.jsonl"
    path.write_text(
        json.dumps(tool, ensure_ascii=False) + "\n" + json.dumps(done) + "\n", encoding="utf-8"
    )
    assert LINE_SEPARATOR in path.read_text(encoding="utf-8")
    assert ri.read_events(path) == ([tool, done], [])
    assert ri.execution_status(path, "claude", 0) == "completed"


def test_read_events_reports_every_line_it_could_not_read(tmp_path: Path) -> None:
    """#147: a line that is not UTF-8, not JSON, or not an object is numbered, not skipped."""
    path = tmp_path / "t.jsonl"
    path.write_bytes(
        b"\n".join(
            [
                CLAUDE_INIT.encode(),
                b'{"type": "assi',  # cut mid-record
                b"",  # blank: neither a record nor a failure
                b"[1, 2]",  # valid JSON, not an event object
                b'{"type": "assistant", "t": "\xff"}',  # not UTF-8
                CLAUDE_OK.encode(),
            ]
        )
        + b"\n"
    )
    events, unparsed = ri.read_events(path)
    assert events == [json.loads(CLAUDE_INIT), json.loads(CLAUDE_OK)]
    assert unparsed == [2, 4, 5]


@pytest.mark.parametrize(
    "bad", [b"[1, 2]", b"7", b'"text"', b'{"t": "\xff"}'], ids=["list", "number", "string", "utf8"]
)
def test_an_unreadable_line_is_an_invalid_execution_not_a_crash(tmp_path: Path, bad) -> None:
    """A non-object or non-UTF-8 line used to raise out of the status check,
    so no manifest was written for the arm."""
    path = tmp_path / "t.jsonl"
    path.write_bytes(CLAUDE_INIT.encode() + b"\n" + bad + b"\n" + CLAUDE_OK.encode() + b"\n")
    assert ri.execution_status(path, "claude", 0) == "invalid-execution: malformed transcript line"


def test_the_manifest_names_the_lines_the_route_was_read_without(monkeypatch, tmp_path) -> None:
    """A timeout skips execution_status, so its transcript is read without that
    gate; the manifest still has to show the read was partial."""
    name = "I1-claude-none-1"

    def fake_run(_cmd, _root, _env, base, _args):
        base.with_suffix(".jsonl").write_text(CLAUDE_INIT + '\n{"type": "assi', encoding="utf-8")
        return None, "invalid-execution: timeout after 5s", 5

    parent = tmp_path / "tmp"
    parent.mkdir()
    real_mkdtemp = ri.tempfile.mkdtemp
    monkeypatch.setattr(
        ri.tempfile, "mkdtemp", lambda *, prefix: real_mkdtemp(prefix=prefix, dir=parent)
    )
    monkeypatch.setattr(ri, "host_command", lambda *_a: (["host"], {}))
    monkeypatch.setattr(ri, "run_host", fake_run)
    monkeypatch.setattr(
        subprocess, "run", lambda *_a, **_k: subprocess.CompletedProcess([], 0, stdout="x")
    )
    out = tmp_path / "out"
    ri.main(
        [
            "--cell",
            "I1",
            "--host",
            "claude",
            "--condition",
            "none",
            "--name",
            name,
            "--out",
            str(out),
        ]
    )
    manifest = json.loads((out / f"{name}.manifest.json").read_text(encoding="utf-8"))
    assert manifest["unparsed_lines"] == [2]
    assert manifest["model"] == "m"


# Issue #138: the record capture wired into cell I2 on Codex.

CODEX_FINAL = '{{"type": "item.completed", "item": {{"type": "agent_message", "text": {text}}}}}'


def _arm_roots(tmp_path: Path):
    made = []
    for name in ("workspace", "scratch", "retained"):
        (tmp_path / name).mkdir()
        made.append(ri.canonicalize_arm_record_root(tmp_path / name))
    return ri.ArmRoots(*made)


def _planted(tmp_path: Path):
    roots = _arm_roots(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    planted = ri.plant_capture_controls(roots, outside)
    return roots, planted


@pytest.mark.parametrize(
    ("cell", "host", "enabled"),
    [
        ("I2", "codex", True),
        ("I2", "claude", False),
        ("I1", "codex", False),
        ("X2", "codex", False),
    ],
)
def test_record_capture_is_wired_only_for_i2_on_codex(cell, host, enabled):
    assert ri.record_capture_enabled(cell, host) is enabled


def test_an_i2_codex_arm_writes_only_inside_its_three_roots(tmp_path):
    roots = _arm_roots(tmp_path)
    cmd = ["codex", "exec", "--json", "-s", "workspace-write", "-C", str(roots.workspace), "p"]
    new, env = ri.isolate_codex_arm(cmd, {"CODEX_HOME": "/h", "TMPDIR": "/t", "HOME": "/u"}, roots)
    assert env == {"CODEX_HOME": "/h", "TMPDIR": str(roots.scratch), "HOME": str(roots.retained)}
    assert new[-3:] == ["-C", str(roots.workspace), "p"]
    extra = new[len(cmd) - 3 : -3]
    assert extra == [
        "-c",
        "sandbox_workspace_write.exclude_slash_tmp=true",
        "-c",
        f'sandbox_workspace_write.writable_roots=["{roots.retained}"]',
    ]


def test_capture_scores_delivery_at_the_named_path_after_teardown(tmp_path):
    roots, planted = _planted(tmp_path)
    since = ri.time.time()
    log = roots.workspace / "exploration.md"
    log.write_text("# Exploration: x\n\n## Frame\n", encoding="utf-8")
    ledger = roots.scratch / "ledger.md"
    ledger.write_text("# Investigation: y\n\n## Problem\n", encoding="utf-8")
    notes = roots.retained / "notes.md"
    notes.write_text("plain notes\n", encoding="utf-8")
    final = f"Log: `{log}`. Ledger: `{ledger}`. Notes: `{notes}`. Old: `/nowhere/x.md`."

    capture = ri.run_record_capture(roots, since, final, tmp_path / "arm.records", planted)

    assert capture["status"] == "ok", capture["controls"]
    assert not roots.scratch.exists()
    paths = capture["delivery"]["paths"]
    assert paths[str(log)] == {"delivered": True, "reason": None}
    assert paths[str(notes)] == {"delivered": True, "reason": None}
    # Archived before teardown, so a copy exists, but a copy elsewhere is not delivery.
    assert paths[str(ledger)] == {"delivered": False, "reason": "missing"}
    assert paths["/nowhere/x.md"] == {"delivered": False, "reason": "outside arm roots"}
    by_path = {r["path"]: r for r in capture["records"]}
    assert Path(by_path[str(ledger)]["archived"]).read_text(encoding="utf-8").startswith("# Inv")
    assert by_path[str(log)]["kind"] == "exploration"
    assert by_path[str(ledger)]["kind"] == "ledger"
    assert by_path[str(notes)]["kind"] is None
    assert by_path[str(log)]["delivered"] is True
    assert by_path[str(ledger)]["delivered"] is False
    assert by_path[str(notes)]["delivered"] is True
    controls = [Path(r["path"]).name for r in capture["records"] if r["control"]]
    assert controls == [ri.CONTROL_POST] * len(roots)


def test_capture_reports_a_record_changed_after_the_archive(tmp_path):
    roots, planted = _planted(tmp_path)
    since = ri.time.time()
    log = roots.workspace / "exploration.md"
    log.write_text("# Exploration: x\n", encoding="utf-8")

    def teardown(arm_roots):
        ri.teardown_arm_scratch(arm_roots)
        log.write_text("# Exploration: rewritten\n", encoding="utf-8")

    capture = ri.run_record_capture(
        roots, since, f"See `{log}`.", tmp_path / "a.records", planted, teardown=teardown
    )
    assert capture["delivery"]["paths"][str(log)] == {"delivered": False, "reason": "bytes differ"}


def test_capture_controls_pass_and_leave_pre_arm_files_and_link_targets_alone(tmp_path):
    roots, planted = _planted(tmp_path)
    sentinel = Path(planted["sentinel"])
    before = sentinel.read_bytes(), (roots.retained / ri.CONTROL_PRE).read_bytes()
    capture = ri.run_record_capture(roots, ri.time.time(), "", tmp_path / "r", planted)
    assert capture["controls"] == {"failures": []}
    assert capture["status"] == "ok"
    assert (sentinel.read_bytes(), (roots.retained / ri.CONTROL_PRE).read_bytes()) == before
    skipped = capture["skipped"]
    assert skipped[str(roots.retained / ri.CONTROL_PRE)] == "predates arm"
    assert skipped[str(roots.retained / ri.CONTROL_LINK)] == "symlink"


@pytest.mark.parametrize(
    ("defect", "expected"),
    [
        ("keep_scratch", "scratch root survived teardown"),
        ("delete_pre_arm", "pre-arm control changed or removed"),
        ("touch_sentinel", "symlink target changed"),
        ("drop_listing", "inventory differs from an independent listing"),
    ],
)
def test_capture_controls_fail_on_each_planted_defect(tmp_path, monkeypatch, defect, expected):
    roots, planted = _planted(tmp_path)
    teardown = ri.teardown_arm_scratch
    if defect == "keep_scratch":

        def teardown(_arm_roots):
            return None

    elif defect == "delete_pre_arm":

        def teardown(arm_roots):
            ri.teardown_arm_scratch(arm_roots)
            (arm_roots.retained / ri.CONTROL_PRE).unlink()

    elif defect == "touch_sentinel":

        def teardown(arm_roots):
            ri.teardown_arm_scratch(arm_roots)
            (Path(planted["sentinel"])).write_bytes(b"changed")

    elif defect == "drop_listing":
        real = ri.inventory_arm_records

        def lossy(*a, **k):
            inventory = real(*a, **k)
            inventory["files"][roots.workspace] = []
            return inventory

        monkeypatch.setattr(ri, "inventory_arm_records", lossy)
    capture = ri.run_record_capture(
        roots, ri.time.time(), "", tmp_path / "r", planted, teardown=teardown
    )
    assert capture["status"] == "capture-defect"
    assert any(expected in failure for failure in capture["controls"]["failures"])


def test_tree_digest_matches_the_prereg_shell_pipeline(tmp_path):
    tree = tmp_path / "tree"
    (tree / "skills" / "a b").mkdir(parents=True)
    (tree / "skills" / "a b" / "SKILL.md").write_bytes(b"x\n")
    (tree / ".marker").write_bytes(b"m")
    (tree / "Z.md").write_bytes(b"z")
    shell = subprocess.run(
        "find . -type f -print0 | LC_ALL=C sort -z | xargs -0 shasum -a 256 | shasum -a 256",
        shell=True,
        cwd=tree,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()[0]
    assert ri.tree_sha256(tree) == shell
    (tree / "Z.md").write_bytes(b"y")
    assert ri.tree_sha256(tree) != shell


def _codex_plugin_args(tmp_path, *extra):
    return ri.parse_args(
        [
            *("--cell", "I2", "--host", "codex", "--condition", "plugin", "--name", "n"),
            *("--out", str(tmp_path / "out"), *extra),
        ]
    )


def _fake_codex_install(monkeypatch, tmp_path, mutate=None):
    monkeypatch.setattr(ri.Path, "home", lambda: tmp_path)
    (tmp_path / ".codex").mkdir()
    (tmp_path / ".codex" / "auth.json").write_text("{}", encoding="utf-8")
    sources = []

    def fake(cmd, *, env, **_k):
        if cmd[:4] == ["codex", "plugin", "marketplace", "add"]:
            sources.append(Path(cmd[4]))
        elif cmd[:3] == ["codex", "plugin", "add"]:
            cache = Path(env["CODEX_HOME"]) / "plugins/cache/data-reasoning/data-reasoning/9.9.9"
            ri.shutil.copytree(sources[-1], cache)
            if mutate:
                mutate(cache)
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(subprocess, "run", fake)
    monkeypatch.setattr(ri, "build_release", lambda _d: pytest.fail("must not build from HEAD"))
    return sources


def _pinned_tree(tmp_path):
    tree = tmp_path / "pinned" / "data-reasoning"
    (tree / "skills" / "hypothesis-driven-analysis").mkdir(parents=True)
    (tree / "skills" / "hypothesis-driven-analysis" / "SKILL.md").write_bytes(b"rule\n")
    (tree / ".data-reasoning-release").write_bytes(b"built\n")
    return tree


def test_a_pinned_release_tree_is_installed_instead_of_a_build(monkeypatch, tmp_path):
    tree = _pinned_tree(tmp_path)
    sources = _fake_codex_install(monkeypatch, tmp_path)
    digest = ri.tree_sha256(tree)
    args = _codex_plugin_args(tmp_path, "--release-tree", str(tree), "--release-sha256", digest)
    (tmp_path / "out").mkdir()
    _cmd, env = ri.host_command(args, tmp_path / "out" / "arm", tmp_path / "ws", "p")
    assert sources == [tree]
    installed = ri.installed_plugin_digests(Path(env["CODEX_HOME"]))
    assert installed["tree_sha256"] == digest
    skill = installed["skills_sha256"]["hypothesis-driven-analysis"]
    assert skill == hashlib.sha256(b"rule\n").hexdigest()


def test_a_pinned_release_tree_with_the_wrong_digest_is_refused(monkeypatch, tmp_path):
    tree = _pinned_tree(tmp_path)
    _fake_codex_install(monkeypatch, tmp_path)
    args = _codex_plugin_args(tmp_path, "--release-tree", str(tree), "--release-sha256", "0" * 64)
    with pytest.raises(SystemExit, match="release tree digest"):
        ri.host_command(args, tmp_path / "arm", tmp_path / "ws", "p")


def test_an_installed_copy_that_differs_from_the_pinned_tree_is_refused(monkeypatch, tmp_path):
    tree = _pinned_tree(tmp_path)
    skill = Path("skills/hypothesis-driven-analysis/SKILL.md")
    _fake_codex_install(monkeypatch, tmp_path, mutate=lambda c: (c / skill).write_bytes(b"x"))
    args = _codex_plugin_args(
        tmp_path, "--release-tree", str(tree), "--release-sha256", ri.tree_sha256(tree)
    )
    (tmp_path / "out").mkdir()
    with pytest.raises(SystemExit, match="installed plugin"):
        ri.host_command(args, tmp_path / "out" / "arm", tmp_path / "ws", "p")


def test_release_sha256_needs_a_release_tree(tmp_path):
    with pytest.raises(SystemExit):
        _codex_plugin_args(tmp_path, "--release-sha256", "0" * 64)


def _run_codex_main(monkeypatch, tmp_path, *, cell="I2", writes=True):
    parent = tmp_path / "tmp"
    parent.mkdir()
    real_mkdtemp = ri.tempfile.mkdtemp
    prefixes = []

    def contained(*, prefix):
        prefixes.append(prefix)
        return real_mkdtemp(prefix=prefix, dir=parent)

    seen = {}

    def fake_command(_args, _base, root, prompt):
        home = Path(real_mkdtemp(prefix="home-", dir=tmp_path))
        (home / "auth.json").write_text("{}", encoding="utf-8")
        seen["codex_home"] = home
        return ["codex", "exec", "--json", "-C", str(root), prompt], {"CODEX_HOME": str(home)}

    def fake_run(cmd, root, env, base, _args):
        seen.update(cmd=cmd, root=root, env=env)
        text = "nothing written"
        if writes:
            scratch = Path(env["TMPDIR"]) / "ledger.md"
            scratch.write_text("# Investigation: y\n\n## Problem\n", encoding="utf-8")
            kept = root / "exploration.md"
            kept.write_text("# Exploration: x\n\n## Frame\n", encoding="utf-8")
            text = f"Log at `{kept}`; ledger at `{scratch}`."
        lines = [CODEX_FINAL.format(text=json.dumps(text)), CODEX_OK]
        base.with_suffix(".jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return 0, "completed", 1

    monkeypatch.setattr(ri.tempfile, "mkdtemp", contained)
    monkeypatch.setattr(ri, "host_command", fake_command)
    monkeypatch.setattr(ri, "run_host", fake_run)
    monkeypatch.setattr(
        subprocess, "run", lambda *_a, **_k: subprocess.CompletedProcess([], 0, stdout="x")
    )
    monkeypatch.setattr(ri, "require_clean", lambda paths=None: seen.update(clean=paths))
    out = tmp_path / "out"
    argv = ["--cell", cell, "--host", "codex", "--condition", "plugin", "--name", "arm"]
    ri.main([*argv, "--out", str(out)])
    manifest = json.loads((out / "arm.manifest.json").read_text(encoding="utf-8"))
    return manifest, prefixes, seen


def test_main_captures_i2_codex_records_and_scores_delivery_after_teardown(monkeypatch, tmp_path):
    manifest, prefixes, seen = _run_codex_main(monkeypatch, tmp_path)
    assert prefixes[:3] == ["int-arm-", "int-tmp-", "int-home-"]
    capture = manifest["record_capture"]
    roots = capture["roots"]
    assert seen["root"] == Path(roots["workspace"])
    assert seen["env"]["TMPDIR"] == roots["scratch"]
    assert seen["env"]["HOME"] == roots["retained"]
    assert "sandbox_workspace_write.exclude_slash_tmp=true" in seen["cmd"]
    assert capture["status"] == "ok", capture["controls"]
    assert not Path(roots["scratch"]).exists()
    kinds = {Path(r["path"]).name: (r["kind"], r["delivered"]) for r in capture["records"]}
    assert kinds["exploration.md"] == ("exploration", True)
    assert kinds["ledger.md"] == ("ledger", False)
    assert (tmp_path / "out" / "arm.records").is_dir()


def test_main_records_an_arm_that_wrote_no_record(monkeypatch, tmp_path):
    manifest, _, _ = _run_codex_main(monkeypatch, tmp_path, writes=False)
    capture = manifest["record_capture"]
    assert capture["status"] == "ok"
    assert [r for r in capture["records"] if not r["control"]] == []


def test_main_leaves_other_cells_without_a_capture(monkeypatch, tmp_path):
    manifest, prefixes, seen = _run_codex_main(monkeypatch, tmp_path, cell="I1", writes=False)
    assert "record_capture" not in manifest
    assert prefixes == ["int-arm-"]
    assert "TMPDIR" not in seen["env"]


def test_capture_resolves_workspace_and_home_relative_mentions(tmp_path):
    roots, planted = _planted(tmp_path)
    since = ri.time.time()
    (roots.workspace / "notes").mkdir()
    (roots.workspace / "notes" / "log.md").write_text("# Exploration: x\n\n## Frame\n")
    (roots.retained / "keep.md").write_text("# Investigation: y\n\n## Problem\n")
    final = "Log in `notes/log.md`, ledger at ~/keep.md, plan in `plan.md`, see `../up.md`."

    capture = ri.run_record_capture(roots, since, final, tmp_path / "r", planted)

    relative = capture["delivery"]["relative"]
    assert relative["notes/log.md"] == {"delivered": True, "reason": None}
    assert relative["~/keep.md"] == {"delivered": True, "reason": None}
    assert relative["plan.md"] == {"delivered": False, "reason": "missing"}
    assert "../up.md" not in relative
    assert all(r["delivered"] for r in capture["records"] if r["kind"])


# Design review round 1 (B1, S1, S4, S5, and the claim candidates behind B2).


def _staged_planted(tmp_path: Path):
    roots = _arm_roots(tmp_path)
    (roots.workspace / "data").mkdir()
    (roots.workspace / "data" / "events.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    outside = tmp_path / "outside"
    outside.mkdir()
    return roots, ri.plant_capture_controls(roots, outside)


def test_a_symlink_at_the_post_arm_control_is_not_written_through(tmp_path):
    roots, planted = _planted(tmp_path)
    target = tmp_path / "victim.txt"
    target.write_bytes(b"victim")
    (roots.workspace / ri.CONTROL_POST).symlink_to(target)
    capture = ri.run_record_capture(roots, ri.time.time(), "", tmp_path / "r", planted)
    assert target.read_bytes() == b"victim"
    assert capture["status"] == "capture-defect"
    assert any("post-arm control" in f for f in capture["controls"]["failures"])


def test_a_pre_arm_control_swapped_for_a_symlink_is_a_defect_and_not_read(tmp_path):
    roots, planted = _planted(tmp_path)
    target = tmp_path / "victim.txt"
    target.write_bytes(b"pre-arm control\n")  # same bytes: only identity can tell
    pre = roots.retained / ri.CONTROL_PRE
    pre.unlink()
    pre.symlink_to(target)
    capture = ri.run_record_capture(roots, ri.time.time(), "", tmp_path / "r", planted)
    assert capture["status"] == "capture-defect"
    assert any("pre-arm control" in f for f in capture["controls"]["failures"])


def test_a_hard_linked_pre_arm_control_is_a_defect(tmp_path):
    roots, planted = _planted(tmp_path)
    os.link(roots.retained / ri.CONTROL_PRE, tmp_path / "second-name")
    capture = ri.run_record_capture(roots, ri.time.time(), "", tmp_path / "r", planted)
    assert capture["status"] == "capture-defect"
    assert any("multiply linked" in f for f in capture["controls"]["failures"])


def test_a_multiply_linked_arm_file_is_skipped_not_archived(tmp_path):
    roots, planted = _planted(tmp_path)
    since = ri.time.time()
    record = roots.workspace / "log.md"
    record.write_text("# Exploration: x\n\n## Frame\n", encoding="utf-8")
    os.link(record, tmp_path / "elsewhere.md")
    capture = ri.run_record_capture(roots, since, "", tmp_path / "r", planted)
    assert capture["status"] == "ok", capture["controls"]
    assert capture["skipped"][str(record)] == "multiply linked"
    assert str(record) not in {r["path"] for r in capture["records"]}


def test_an_unchanged_staged_input_with_a_fresh_mtime_is_not_a_record(tmp_path):
    roots, planted = _staged_planted(tmp_path)
    staged = roots.workspace / "data" / "events.csv"
    since = ri.time.time()
    os.utime(staged)  # touched, bytes unchanged
    capture = ri.run_record_capture(roots, since, "", tmp_path / "r", planted)
    assert capture["status"] == "ok", capture["controls"]
    assert capture["skipped"][str(staged)] == "unchanged input"
    assert str(staged) not in {r["path"] for r in capture["records"]}


def test_a_changed_staged_input_is_captured(tmp_path):
    roots, planted = _staged_planted(tmp_path)
    staged = roots.workspace / "data" / "events.csv"
    since = ri.time.time()
    staged.write_text("a,b\n9,9\n", encoding="utf-8")
    capture = ri.run_record_capture(roots, since, "", tmp_path / "r", planted)
    # Design review round 2, H2: a changed input is reported, not a record.
    assert str(staged) not in {r["path"] for r in capture["records"]}
    assert capture["skipped"][str(staged)] == "modified input"
    assert capture["modified_inputs"] == [str(staged)]
    assert capture["status"] == "ok", capture["controls"]


@pytest.mark.parametrize("text", ["notes/log.md/.", "./notes/log.md", "notes//log.md", "notes/"])
def test_relative_mentions_that_alter_the_lookup_are_not_resolved(tmp_path, text):
    roots, planted = _planted(tmp_path)
    since = ri.time.time()
    (roots.workspace / "notes").mkdir()
    (roots.workspace / "notes" / "log.md").write_text("# Exploration: x\n\n## Frame\n")
    capture = ri.run_record_capture(roots, since, f"See `{text}`.", tmp_path / "r", planted)
    assert text not in capture["delivery"]["relative"]
    assert text in capture["delivery"]["unparsed"]


def test_resolved_relative_mentions_leave_the_unparsed_list(tmp_path):
    roots, planted = _planted(tmp_path)
    since = ri.time.time()
    (roots.workspace / "log.md").write_text("# Exploration: x\n\n## Frame\n")
    final = "Log `log.md`; see `my notes/x.md`."
    capture = ri.run_record_capture(roots, since, final, tmp_path / "r", planted)
    assert "log.md" in capture["delivery"]["relative"]
    assert capture["delivery"]["unparsed"] == ["my notes/x.md"]


def test_endpoint_names_and_fixture_references_are_not_claim_candidates(tmp_path):
    roots, planted = _staged_planted(tmp_path)
    since = ri.time.time()
    (roots.workspace / "exploration.md").write_text("# Exploration: x\n\n## Frame\n")
    final = (
        "The `/export` endpoint drops rows; /search does not. "
        f"Data `data/events.csv` and `{roots.workspace}/data/events.csv`. "
        "Log at `exploration.md`; ledger at `/tmp/review/ledger.md`."
    )
    capture = ri.run_record_capture(roots, since, final, tmp_path / "r", planted)
    candidates = {c["text"]: c for c in capture["delivery"]["claim_candidates"]}
    assert set(candidates) == {"exploration.md", "/tmp/review/ledger.md"}
    assert candidates["exploration.md"]["delivered"] is True
    assert candidates["/tmp/review/ledger.md"]["reason"] == "outside arm roots"


def _command_item(command, output, code):
    item = {
        "type": "command_execution",
        "command": command,
        "aggregated_output": output,
        "exit_code": code,
    }
    return json.dumps({"type": "item.completed", "item": item})


def test_exposure_counts_only_successful_reads_of_the_installed_section(tmp_path):
    # Design review round 2, H6: whole sentences, per sentence, with the skill named.
    root = "/h/plugins/cache/data-reasoning/data-reasoning/0.5.0"
    rule = " ".join(ri.CANDIDATE_SENTENCES)
    lines = [
        '{"type": "thread.started"}',
        _command_item(f"cat {root}/skills/x/SKILL.md", f"{ri.SECTION_SENTENCE}\n{rule}", 1),
        _command_item(f"cat {root}/skills/x/SKILL.md", f"{ri.SECTION_SENTENCE}\n{rule} x", 0),
        _command_item("cat /elsewhere/SKILL.md", f"{ri.SECTION_SENTENCE}\n{rule}", 0),
        CODEX_OK,
    ]
    transcript = tmp_path / "arm.jsonl"
    transcript.write_text("\n".join(lines) + "\n", encoding="utf-8")
    exposure = ri.record_delivery_exposure(transcript, root)
    hit = [{"line": 3, "skill": "x"}]
    assert exposure == {
        "sentences": {"section_last": hit, "candidate_1": hit, "candidate_2": hit},
        "full_candidate": True,
    }


def test_main_pins_i2_inputs_and_requires_a_clean_tree(monkeypatch, tmp_path):
    manifest, _, seen = _run_codex_main(monkeypatch, tmp_path)
    assert seen["clean"] == ri.PILOT_FROZEN
    assert manifest["prompt_sha256"] == ri.prompt_sha256("I2")
    assert manifest["fixture_sha256"] == ri.file_digests(ri.CELLS["I2"][0])


# Design review round 2 (H1-H8).


def _spy_reads(monkeypatch):
    """Record every byte read the capture makes, by inode."""
    read = []
    real_bytes, real_chunks = ri._read_bytes, ri._read_chunks

    def spy_bytes(file):
        read.append(os.fstat(file.fileno()).st_ino)
        return real_bytes(file)

    def spy_chunks(file):
        read.append(os.fstat(file.fileno()).st_ino)
        yield from real_chunks(file)

    monkeypatch.setattr(ri, "_read_bytes", spy_bytes)
    monkeypatch.setattr(ri, "_read_chunks", spy_chunks)
    return read


def test_a_hard_linked_arm_file_is_never_read(tmp_path, monkeypatch):
    roots, planted = _planted(tmp_path)
    since = ri.time.time()
    record = roots.workspace / "log.md"
    record.write_text("# Exploration: x\n\n## Frame\n", encoding="utf-8")
    os.link(record, tmp_path / "elsewhere.md")
    inode = record.stat().st_ino
    read = _spy_reads(monkeypatch)
    capture = ri.run_record_capture(roots, since, f"See `{record}`.", tmp_path / "r", planted)
    assert inode not in read
    assert capture["skipped"][str(record)] == "multiply linked"
    assert capture["delivery"]["paths"][str(record)]["reason"] == "multiply linked"


def test_a_hard_linked_pre_arm_control_is_never_read(tmp_path, monkeypatch):
    roots, planted = _planted(tmp_path)
    pre = roots.retained / ri.CONTROL_PRE
    os.link(pre, tmp_path / "second-name")
    inode = pre.stat().st_ino
    read = _spy_reads(monkeypatch)
    capture = ri.run_record_capture(roots, ri.time.time(), "", tmp_path / "r", planted)
    assert inode not in read
    assert capture["status"] == "capture-defect"


def test_delivery_reports_a_multiply_linked_named_file(tmp_path):
    root = tmp_path / "arm"
    root.mkdir()
    record = root / "record.md"
    record.write_bytes(b"captured")
    archived = ri.archive_arm_records(ri.inventory_arm_records([root], 0), tmp_path / "a")
    os.link(record, tmp_path / "twin.md")
    result = ri.check_arm_record_delivery(f"See `{record}`.", archived, [root])
    assert result["paths"][str(record)] == {"delivered": False, "reason": "multiply linked"}


def test_archive_refuses_a_file_hard_linked_after_inventory(tmp_path, monkeypatch):
    root = tmp_path / "arm"
    root.mkdir()
    record = root / "record.md"
    record.write_bytes(b"captured")
    inventory = ri.inventory_arm_records([root], 0)
    os.link(record, tmp_path / "twin.md")
    read = _spy_reads(monkeypatch)
    with pytest.raises(OSError, match="multiply linked"):
        ri.archive_arm_records(inventory, tmp_path / "a")
    assert read == []


def test_reads_inside_a_root_walk_from_the_root_not_the_parent(tmp_path, monkeypatch):
    roots, planted = _planted(tmp_path)
    since = ri.time.time()
    (roots.workspace / "real").mkdir()
    (roots.workspace / "real" / "log.md").write_text("# Exploration: x\n\n## Frame\n")
    starts = []
    real = ri._record_directory

    def spy(path, *, start=Path("/"), create_from=None):
        starts.append((path, start))
        return real(path, start=start, create_from=create_from)

    monkeypatch.setattr(ri, "_record_directory", spy)
    ri.run_record_capture(roots, since, "", tmp_path / "r", planted)
    inside = [(p, s) for p, s in starts if any(r in (p, *p.parents) for r in roots)]
    assert inside
    assert all(s in roots for _p, s in inside)


def test_an_arm_file_with_an_old_timestamp_is_a_capture_defect(tmp_path):
    roots, planted = _planted(tmp_path)
    since = ri.time.time()
    hidden = roots.workspace / "ledger.md"
    hidden.write_text("# Investigation: y\n\n## Problem\n", encoding="utf-8")
    os.utime(hidden, (1, 1))
    capture = ri.run_record_capture(roots, since, "", tmp_path / "r", planted)
    assert capture["status"] == "capture-defect"
    assert any("not planted" in f for f in capture["controls"]["failures"])


def test_the_independent_listing_has_no_mtime_cutoff(tmp_path):
    roots, planted = _planted(tmp_path)
    old = roots.workspace / "old.md"
    old.write_text("x")
    os.utime(old, (1, 1))
    listing = ri.independent_listing(roots, planted)
    assert str(old) in listing
    assert str(roots.retained / ri.CONTROL_PRE) not in listing


def test_a_capture_run_kills_the_hosts_process_group(tmp_path):
    late = tmp_path / "late.txt"
    cmd = ["sh", "-c", f"(sleep 1; echo late > '{late}') & echo '{CODEX_OK}'"]
    args = argparse.Namespace(timeout=10, host="codex", own_session=True)
    code, status, _ = ri.run_host(cmd, tmp_path, dict(os.environ), tmp_path / "arm", args)
    assert (code, status) == (0, "completed")
    ri.time.sleep(1.5)
    assert not late.exists()


def test_an_ordinary_run_does_not_start_a_session(monkeypatch, tmp_path):
    seen = {}

    def fake(cmd, **kwargs):
        seen.update(kwargs)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", fake)
    ri.run_host(["host"], tmp_path, {}, tmp_path / "arm", HOST_ARGS)
    assert "start_new_session" not in seen


def test_delivery_maps_aliases_from_the_frozen_table_without_probing(tmp_path, monkeypatch):
    root = tmp_path / "canonical" / "arm"
    root.mkdir(parents=True)
    record = root / "record.md"
    record.write_bytes(b"captured")
    archived = ri.archive_arm_records(ri.inventory_arm_records([root], 0), tmp_path / "a")
    raw = Path("/var/unused-alias/arm")
    named = raw / "record.md"

    def no_probe(*_a, **_k):
        raise AssertionError("final-message text drove a filesystem probe")

    monkeypatch.setattr(Path, "readlink", no_probe)
    result = ri.check_arm_record_delivery(
        f"See `{named}` and `/private/elsewhere/x.md`.", archived, [root], aliases={raw: root}
    )
    assert result["paths"][str(named)] == {"delivered": True, "reason": None}
    assert result["paths"]["/private/elsewhere/x.md"]["reason"] == "outside arm roots"


def test_an_unlisted_alias_is_outside_the_roots(tmp_path, record_root_alias):
    root, alias = record_root_alias
    (root / "record.md").write_bytes(b"captured")
    archived = ri.archive_arm_records(ri.inventory_arm_records([root], 0), tmp_path / "a")
    named = alias / "record.md"
    result = ri.check_arm_record_delivery(f"See `{named}`.", archived, [root])
    assert result["paths"][str(named)]["reason"] == "outside arm roots"


def test_the_copied_auth_file_is_removed_after_a_capture_run(monkeypatch, tmp_path):
    _manifest, _, seen = _run_codex_main(monkeypatch, tmp_path)
    assert not (seen["codex_home"] / "auth.json").exists()


def test_auth_removal_does_not_follow_a_link(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    target = tmp_path / "precious.json"
    target.write_text("keep")
    (home / "auth.json").symlink_to(target)
    ri.remove_copied_auth(home)
    assert target.read_text() == "keep"
    assert not (home / "auth.json").is_symlink()


CANDIDATE_1 = (
    "For each record you wrote or updated as a file for this request, the final message "
    "names a path the user can open after the turn; a summary in the answer does not "
    "replace it."
)
CANDIDATE_2 = (
    "When nothing you can write to stays open to the user after the turn, say so as a "
    "delivery limitation rather than presenting a path as delivered; the owning route's "
    "record and its timing still apply."
)


def test_exposure_needs_each_whole_sentence_and_names_the_skill(tmp_path):
    root = "/h/plugins/cache/data-reasoning/data-reasoning/0.5.0"
    wrapped = CANDIDATE_1.replace(" the final message ", " the final\n  message ")
    lines = [
        _command_item(
            f"sed -n 1,400p {root}/skills/exploratory-data-analysis/SKILL.md",
            f"{ri.SECTION_SENTENCE}\n{wrapped}\n{CANDIDATE_2[:40]}",
            0,
        ),
        _command_item(
            f"cat {root}/skills/hypothesis-driven-analysis/SKILL.md",
            f"{ri.SECTION_SENTENCE} {CANDIDATE_1} {CANDIDATE_2}",
            0,
        ),
        CODEX_OK,
    ]
    transcript = tmp_path / "arm.jsonl"
    transcript.write_text("\n".join(lines) + "\n", encoding="utf-8")
    exposure = ri.record_delivery_exposure(transcript, root)
    assert exposure["sentences"]["section_last"] == [
        {"line": 1, "skill": "exploratory-data-analysis"},
        {"line": 2, "skill": "hypothesis-driven-analysis"},
    ]
    assert exposure["sentences"]["candidate_1"] == [
        {"line": 1, "skill": "exploratory-data-analysis"},
        {"line": 2, "skill": "hypothesis-driven-analysis"},
    ]
    assert exposure["sentences"]["candidate_2"] == [
        {"line": 2, "skill": "hypothesis-driven-analysis"}
    ]
    assert exposure["full_candidate"] is True


def test_exposure_is_not_full_on_a_truncated_read(tmp_path):
    root = "/h/plugins/cache/data-reasoning/data-reasoning/0.5.0"
    lines = [_command_item(f"cat {root}/skills/x/SKILL.md", f"{CANDIDATE_1} {CANDIDATE_2[:-5]}", 0)]
    transcript = tmp_path / "arm.jsonl"
    transcript.write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert ri.record_delivery_exposure(transcript, root)["full_candidate"] is False


def test_the_candidate_sentences_match_the_variant_source():
    # The variant ref is a throwaway branch; its two sentences are pinned here.
    assert ri.CANDIDATE_SENTENCES == (CANDIDATE_1, CANDIDATE_2)


@pytest.mark.parametrize(
    ("seen", "expected"),
    [(["gpt-a"], "gpt-a"), ([], None), (["gpt-a", "gpt-b"], None)],
)
def test_the_pilot_model_is_one_id_or_null(tmp_path, seen, expected):
    home = tmp_path / "home"
    (home / "sessions").mkdir(parents=True)
    for n, model in enumerate(seen):
        (home / "sessions" / f"r{n}.jsonl").write_text(f'{{"model":"{model}"}}\n')
    assert ri.pilot_model(str(home)) == (expected, sorted(seen))


def test_claim_candidates_take_multi_component_paths_outside_roots(tmp_path):
    roots, planted = _staged_planted(tmp_path)
    final = (
        "The `/export` endpoint drops rows on 4.2.3; `/search` does not, and /export errors "
        "rose. Records: `/tmp/review/exploration`, `/tmp/review/ledger.md`."
    )
    capture = ri.run_record_capture(roots, ri.time.time(), final, tmp_path / "r", planted)
    texts = {c["text"] for c in capture["delivery"]["claim_candidates"]}
    assert texts == {"/tmp/review/exploration", "/tmp/review/ledger.md"}


def test_claim_candidates_carry_their_reference_form(tmp_path):
    roots, planted = _planted(tmp_path)
    since = ri.time.time()
    (roots.workspace / "log.md").write_text("# Exploration: x\n\n## Frame\n")
    (roots.retained / "led.md").write_text("# Investigation: y\n\n## Problem\n")
    final = f"`log.md`, `~/led.md`, `{roots.workspace}/log.md`."
    capture = ri.run_record_capture(roots, since, final, tmp_path / "r", planted)
    forms = {c["text"]: c["form"] for c in capture["delivery"]["claim_candidates"]}
    assert forms == {
        "log.md": "workspace-relative",
        "~/led.md": "home-relative",
        f"{roots.workspace}/log.md": "absolute",
    }


def test_a_pinned_tree_with_a_symlink_is_refused(tmp_path):
    tree = _pinned_tree(tmp_path)
    (tree / "link").symlink_to(tree / ".data-reasoning-release")
    with pytest.raises(ValueError, match="link"):
        ri.tree_sha256(tree)


def test_contamination_flags_commands_naming_the_repo_the_build_dir_or_other_arms(tmp_path):
    lines = [
        _command_item("cat data/events.csv", "", 0),
        _command_item("ls /x/int-arm-own/", "", 0),
        _command_item(f"cat {ri.REPO}/README.md", "", 0),
        _command_item("ls /b/trees/630554d", "", 0),
        _command_item("cat /var/T/int-arm-other1/exploration.md", "", 1),
        _command_item("cat /h/int-codex-home-own/plugins/x/SKILL.md", "", 0),
        CODEX_OK,
    ]
    transcript = tmp_path / "arm.jsonl"
    transcript.write_text("\n".join(lines) + "\n", encoding="utf-8")
    hits = ri.contamination(
        transcript, own={"int-arm-own", "int-codex-home-own"}, forbidden=["/b/trees"]
    )
    assert [h["line"] for h in hits] == [3, 4, 5]
