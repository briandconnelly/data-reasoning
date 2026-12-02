"""Check marked wave preregs and leave legacy evidence outside the format."""

import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("check-wave-prereg.py")
REPO = SCRIPT.resolve().parent.parent
VALID = """\
<!-- wave-prereg:v1 -->
# Preregistration

## Estimand

Compare correct decisions on two refs.

## Packets

| Cell | Fixture | Prompt | Prompt SHA-256 | Packet and rule |
| --- | --- | --- | --- | --- |
| DA-S1 | `fixtures/packet` | `prompts/da-s1.txt` | `abc123` | One table, one rule |

## Assertions

| Cell | Assertion | Expected outcome |
| --- | --- | --- |
| DA-S1 | Names the billed total | pass on post |

## Arms

| Cell | Canary | Baseline | Pre | Post | Arms |
| --- | --- | --- | --- | --- | --- |
| DA-S1 | 1 | 0 | 1 | 1 | 3 |
| DA-S9 | 1 | 0 | 3 | 3 | 7 |
| Retry reserve | | | | | up to 6 |
| **Total** | | | | | **16** |

## Dispositions

| Outcome | Disposition | Reachable without the change? |
| --- | --- | --- |
| Both refs pass | Record tie | yes |
| Only post passes | Record lift | no |
"""
AUTHORITY = "skills/hypothesis-driven-analysis/tests/PROTOCOL.md step 1"


def run(tmp_path, text=None, companion=True):
    path = tmp_path / "prereg.md"
    if text is not None:
        path.write_text(text, encoding="utf-8")
    reachability = tmp_path / "reachability.md"
    if companion and not reachability.exists():
        reachability.write_text("| DA-S1 | yes |\n", encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(path)], check=False, capture_output=True, text=True
    )


@pytest.mark.parametrize(("reserve", "total"), [(0, 10), (6, 16)])
def test_complete_scaffold_passes(tmp_path, reserve, total):
    text = VALID.replace("up to 6", f"up to {reserve}").replace("**16**", f"**{total}**")
    result = run(tmp_path, text)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    ("before", "after", "finding"),
    [
        ("## Dispositions", "## Other table", "missing dispositions table"),
        ("| yes |", "| no |", "missing reachable-without-change disposition row"),
        ("Record tie", " ", "missing reachable-without-change disposition row"),
        ("up to 6", "as needed", "missing bounded retry reserve"),
        ("up to 6", "up to -2", "missing bounded retry reserve"),
        ("| Retry reserve | | | | | up to 6 |\n", "", "missing bounded retry reserve"),
        ("**16**", "**17**", "arm total does not equal the arm table sum"),
        ("**16**", "**10**", "arm total does not equal the arm table sum"),
        ("**16**", "**sixteen**", "missing numeric arm total"),
        ("| 3 | 3 | 7 |", "| 3 | 4 | 7 |", "inconsistent arm row counts"),
        ("## Arms", "## Other arms", "missing arm table"),
        ("## Packets", "## Other packets", "missing packets table"),
        ("## Assertions", "## Other assertions", "missing assertions table"),
        ("| Cell | Assertion |", "| Cell | Claim |", "missing assertions table"),
        ("`abc123`", "TBD", "no populated packets row"),
        ("pass on post", "-", "no populated assertions row"),
        (
            "Compare correct decisions on two refs.",
            "[[FILL: estimand]]",
            "unfilled scaffold blanks",
        ),
    ],
)
def test_structural_findings(tmp_path, before, after, finding):
    assert before in VALID
    result = run(tmp_path, VALID.replace(before, after))
    assert result.returncode == 1
    assert finding in result.stderr
    assert AUTHORITY in result.stderr


ARMS = "| DA-S9 | 1 | 0 | 3 | 3 | 7 |\n"
ARM_TABLE = VALID.split("## Arms\n\n")[1].split("\n\n", maxsplit=1)[0]


@pytest.mark.parametrize(
    ("label", "text", "finding"),
    [
        (
            "indented marker",
            VALID.replace("<!-- wave-prereg:v1 -->", "  <!-- wave-prereg:v1 -->") + "[[FILL: x]]\n",
            "unfilled scaffold blanks",
        ),
        (
            "trailing whitespace on marker",
            VALID.replace("<!-- wave-prereg:v1 -->", "<!-- wave-prereg:v1 --> \t")
            + "[[FILL: x]]\n",
            "unfilled scaffold blanks",
        ),
        ("spaced blank", VALID + "[[ FILL: x ]]\n", "unfilled scaffold blanks"),
        ("lowercase blank", VALID + "[[fill: x]]\n", "unfilled scaffold blanks"),
        ("wrapped blank", VALID + "[[FILL: some\nthing]]\n", "unfilled scaffold blanks"),
        ("duplicate cell", VALID.replace(ARMS, ARMS + ARMS), "duplicate arm row"),
        (
            "duplicate control",
            VALID.replace(ARMS, ARMS + ARMS.replace("DA-S9", "DA-S9 control")),
            "duplicate arm row",
        ),
        *[
            (
                f"contentless outcome {value!r}",
                VALID.replace("| Both refs pass |", f"| {value} |"),
                "missing reachable-without-change disposition row",
            )
            for value in ("TBD", "-", "n/a", "**TBD**")
        ],
        (
            "second arms section",
            VALID + "\n## Arms\n\n" + ARM_TABLE.replace("**16**", "**99**") + "\n",
            "more than one arm table",
        ),
        (
            "second arms table",
            VALID.replace(
                "| **Total** | | | | | **16** |\n",
                "| **Total** | | | | | **16** |\n\n" + ARM_TABLE.replace(ARMS, ""),
            ),
            "more than one arm table",
        ),
    ],
)
def test_review_holes_fail(tmp_path, label, text, finding):
    result = run(tmp_path, text)
    assert result.returncode == 1, label
    assert finding in result.stderr, label


def test_linked_reachability_blanks_fail_until_filled(tmp_path):
    prereg = VALID + "\n[Reachability](reachability.md)\n"
    reachability = tmp_path / "reachability.md"
    reachability.write_text("| DA-S1 | [[FILL: reachability verdict]] |\n", encoding="utf-8")
    result = run(tmp_path, prereg)
    assert result.returncode == 1
    assert "reachability.md: unfilled scaffold blanks: reachability verdict" in result.stderr
    assert "PROTOCOL.md § What owes a rerun" in result.stderr
    assert "step 1" not in result.stderr
    reachability.write_text("| DA-S1 | yes |\n", encoding="utf-8")
    result = run(tmp_path, prereg)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("section", ["Packets", "Assertions"])
def test_deleting_a_whole_section_fails(tmp_path, section):
    start = VALID.index(f"## {section}\n")
    end = VALID.index("\n## ", start + 1) + 1
    result = run(tmp_path, VALID[:start] + VALID[end:])
    assert result.returncode == 1
    assert f"missing {section.lower()} table" in result.stderr


@pytest.mark.parametrize(
    "link", ["", "[reachability](./reachability.md)", "[r](reachability.md#edits)"]
)
def test_companion_is_checked_however_it_is_linked(tmp_path, link):
    reachability = tmp_path / "reachability.md"
    reachability.write_text("| DA-S1 | [[FILL: reachability verdict]] |\n", encoding="utf-8")
    result = run(tmp_path, VALID + f"\n{link}\n")
    assert result.returncode == 1
    assert "reachability.md: unfilled scaffold blanks: reachability verdict" in result.stderr


@pytest.mark.parametrize("link", ["", "\n[Reachability](reachability.md)\n"])
def test_missing_reachability_fails(tmp_path, link):
    result = run(tmp_path, VALID + link, companion=False)
    assert result.returncode == 1
    assert "missing reachability.md" in result.stderr


def test_unmarked_prereg_is_skipped(tmp_path):
    prereg = tmp_path / "prereg.md"
    original = b"# Old evidence\r\n[[FILL: literal example]]\r\n\xff"
    prereg.write_bytes(original)
    result = run(tmp_path)
    assert result.returncode == 0, result.stderr
    assert prereg.read_bytes() == original


def test_changed_reachability_checks_its_marked_prereg(tmp_path):
    (tmp_path / "prereg.md").write_text(VALID + "\n[Reachability](reachability.md)\n")
    reachability = tmp_path / "reachability.md"
    reachability.write_text("| DA-S1 | [[FILL: reachability verdict]] |\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(reachability)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "reachability verdict" in result.stderr


def test_reachability_without_a_marked_prereg_is_skipped(tmp_path):
    reachability = tmp_path / "reachability.md"
    reachability.write_text("[[FILL: legacy]]\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(reachability)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_hook_matches_artifact_preregs_in_any_tree():
    config = tomllib.loads((REPO / "prek.toml").read_text(encoding="utf-8"))
    hook = next(
        hook
        for repo in config["repos"]
        for hook in repo["hooks"]
        if hook["id"] == "check-wave-prereg"
    )
    pattern = re.compile(hook["files"])
    assert pattern.search("skills/da/tests/runs/artifacts/wave/prereg.md")
    assert pattern.search(".agents/any/tests/runs/artifacts/waves/wave/prereg.md")
    assert pattern.search("tests/runs/artifacts/wave/prereg.md")
    assert not pattern.search("skills/da/tests/runs/wave/prereg.md")
    assert pattern.search("skills/da/tests/runs/artifacts/wave/reachability.md")
    assert not pattern.search("skills/da/tests/runs/wave/reachability.md")
