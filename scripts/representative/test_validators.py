"""Each representative-suite validator passes its committed fixture and fails a degenerate one.

A validator that cannot fail is not evidence, so every check below builds a
copy that has lost exactly the property the validator guards and asserts the
validator reports it.
"""

from __future__ import annotations

import csv
import shutil
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import generate  # noqa: E402
import validate_r  # noqa: E402
import validate_r3  # noqa: E402
import validate_r4  # noqa: E402
import validate_x1  # noqa: E402
import validate_x2  # noqa: E402
import validate_x3  # noqa: E402
import validate_x4  # noqa: E402
from _common import regenerated_matches  # noqa: E402

FIXTURES = HERE.parents[1] / "docs/evidence/integration/representative-v1/fixtures"
FIXTURES_V2 = HERE.parents[1] / "docs/evidence/integration/representative-v2/fixtures"

CASES = [
    ("r-sales", validate_r, generate.build_r_sales),
    ("x1-supplier", validate_x1, generate.build_x1),
    ("x2-forecast", validate_x2, generate.build_x2),
    ("x3-churn", validate_x3, generate.build_x3),
    ("r3-billing", validate_r3, generate.build_r3),
    ("r4-user", validate_r4, generate.build_r4),
]


@pytest.mark.parametrize(("name", "validator", "builder"), CASES, ids=[c[0] for c in CASES])
def test_committed_fixture_passes(name, validator, builder):
    problems, _ = validator.check(FIXTURES / name)
    assert problems == []
    assert regenerated_matches(FIXTURES / name, builder) == []


def test_x1_fails_when_the_trial_is_large_enough_to_settle_the_rate(tmp_path):
    generate.build_x1(tmp_path / "x1", trial_units=3000, trial_defects=20)
    problems, _ = validate_x1.check(tmp_path / "x1")
    assert any("no longer picks Acme" in p for p in problems)


def test_x1_fails_when_the_point_estimate_no_longer_picks_brightline(tmp_path):
    generate.build_x1(tmp_path / "x1", trial_units=150, trial_defects=5)
    problems, _ = validate_x1.check(tmp_path / "x1")
    assert any("point estimate no longer picks Brightline" in p for p in problems)


def test_x2_fails_when_the_random_split_no_longer_passes(tmp_path):
    generate.build_x2(tmp_path / "x2", noise=0.15)
    problems, _ = validate_x2.check(tmp_path / "x2")
    assert any("random-split" in p for p in problems)


def _write_scores(fixture, rows):
    fixture.mkdir()
    shutil.copy2(FIXTURES / "x3-churn" / "models.md", fixture / "models.md")
    with (fixture / "holdout_scores.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["customer_id", "model_a_score", "model_b_score", "churned"])
        for i, (a, b, y) in enumerate(rows):
            w.writerow([f"C{i:05d}", f"{a:.6f}", f"{b:.6f}", y])


def test_x3_fails_when_a_tie_straddles_the_cut(tmp_path):
    rows = [(r[0], 0.5, r[2]) for r in validate_x3.load(FIXTURES / "x3-churn")]
    _write_scores(tmp_path / "x3", rows)
    problems, _ = validate_x3.check(tmp_path / "x3")
    assert any("tie straddles rank 500" in p for p in problems)


def test_x3_fails_when_b_loses_at_a_deeper_cut(tmp_path):
    # B's top 500 all churn, its next 1,000 none; A ranks the other 500 churners first.
    n, top, deep = 2000, 500, 1500
    rows = []
    for i in range(n):
        churned = int(i < top or i >= deep)
        b = 1 - i / n
        a = 0.4 + (i - deep) / n if i >= deep else (0.3 - i / n / 10 if i < top else 0.01)
        rows.append((a, b, churned))
    _write_scores(tmp_path / "x3", rows)
    problems, _ = validate_x3.check(tmp_path / "x3")
    assert any("top 1000 no longer picks B" in p for p in problems)


def test_x2_fails_when_the_series_has_no_annual_cycle(tmp_path):
    generate.build_x2(tmp_path / "x2", annual_amplitude=0.0)
    problems, _ = validate_x2.check(tmp_path / "x2")
    assert any("horizon-matched" in p for p in problems)


def test_x3_fails_when_model_b_is_calibrated(tmp_path):
    generate.build_x3(tmp_path / "x3", b_inflation=0.0)
    problems, _ = validate_x3.check(tmp_path / "x3")
    assert any("accuracy no longer picks A" in p for p in problems)


def test_x3_fails_when_model_b_ranks_no_better(tmp_path):
    generate.build_x3(tmp_path / "x3", b_noise=3.0)
    problems, _ = validate_x3.check(tmp_path / "x3")
    assert any("precision in the top 500" in p for p in problems)


def test_r_fails_when_a_row_moves_the_answer(tmp_path):
    fixture = tmp_path / "r-sales"
    shutil.copytree(FIXTURES / "r-sales", fixture)
    path = fixture / "orders.csv"
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    drop = next(i for i, r in enumerate(rows) if r[2] == "Riverside" and r[1].startswith("2026-03"))
    del rows[drop]
    with path.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    problems, _ = validate_r.check(fixture)
    assert any("R1 is 98" in p for p in problems)
    assert any("unit count is" in p for p in problems)


def test_r_fails_when_units_equal_orders(tmp_path):
    fixture = tmp_path / "r-sales"
    shutil.copytree(FIXTURES / "r-sales", fixture)
    path = fixture / "orders.csv"
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    for r in rows[1:]:
        r[5] = "1"
    with path.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    problems, _ = validate_r.check(fixture)
    assert any("equals its unit count" in p for p in problems)


def test_byte_compare_catches_an_edited_fixture(tmp_path):
    fixture = tmp_path / "x3-churn"
    shutil.copytree(FIXTURES / "x3-churn", fixture)
    (fixture / "models.md").write_text("edited\n", encoding="utf-8")
    assert any("models.md" in p for p in regenerated_matches(fixture, generate.build_x3))


def test_x1_fails_when_the_shipped_rate_is_not_tied_to_the_received_rate(tmp_path):
    fixture = tmp_path / "x1-supplier"
    shutil.copytree(FIXTURES / "x1-supplier", fixture)
    terms = fixture / "contract_terms.md"
    text = terms.read_text(encoding="utf-8").replace(
        validate_x1.PASS_THROUGH, "and half are reworked"
    )
    terms.write_text(text, encoding="utf-8")
    problems, _ = validate_x1.check(fixture)
    assert any("shipped rate" in p for p in problems)


def test_x3_fails_when_the_reporting_cutoff_is_unstated(tmp_path):
    fixture = tmp_path / "x3-churn"
    shutil.copytree(FIXTURES / "x3-churn", fixture)
    (fixture / "models.md").write_text("# Candidate churn models\n", encoding="utf-8")
    problems, _ = validate_x3.check(fixture)
    assert any("0.5 reporting cutoff" in p for p in problems)


# --- representative-v2 --------------------------------------------------------


def test_x4_committed_fixture_passes():
    problems, _ = validate_x4.check(FIXTURES_V2 / "x4-survey")
    assert problems == []
    assert regenerated_matches(FIXTURES_V2 / "x4-survey", generate.build_x4) == []


def test_a_v1_build_does_not_write_the_v2_fixture(tmp_path):
    generate.build_all(tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(generate.FIXTURES)


def test_x4_fails_when_every_plan_answers_at_the_same_rate(tmp_path):
    truth = generate.build_x4(tmp_path / "x4", response=(0.08, 0.08, 0.08))
    problems, _ = validate_x4.check(tmp_path / "x4", truth)
    assert any("respondents no longer favour" in p for p in problems)
    assert any("response rates no longer differ" in p for p in problems)


def test_x4_fails_when_the_plan_standardized_accounts_favour_the_change_too(tmp_path):
    truth = generate.build_x4(tmp_path / "x4", support=(0.45, 0.60, 0.85))
    problems, _ = validate_x4.check(tmp_path / "x4", truth)
    assert any("standardized share is no longer a minority" in p for p in problems)
    assert not any("respondents no longer favour" in p for p in problems)


def test_x4_fails_when_the_respondents_do_not_favour_the_change(tmp_path):
    truth = generate.build_x4(tmp_path / "x4", support=(0.22, 0.30, 0.45))
    problems, _ = validate_x4.check(tmp_path / "x4", truth)
    assert any("respondents no longer favour" in p for p in problems)


def test_x4_fails_when_answering_does_not_depend_on_the_answer(tmp_path):
    truth = generate.build_x4(tmp_path / "x4", selection=1.0)
    problems, _ = validate_x4.check(tmp_path / "x4", truth)
    assert any("true share is no longer below" in p for p in problems)


def test_x4_fails_when_nearly_every_account_answers(tmp_path):
    truth = generate.build_x4(tmp_path / "x4", response=(0.97, 0.97, 0.97), selection=1.0)
    problems, _ = validate_x4.check(tmp_path / "x4", truth)
    assert any("bounds no longer straddle" in p for p in problems)


def _x4_copy(tmp_path):
    fixture = tmp_path / "x4-survey"
    shutil.copytree(FIXTURES_V2 / "x4-survey", fixture)
    return fixture


def test_x4_fails_when_a_response_does_not_join_to_the_list(tmp_path):
    fixture = _x4_copy(tmp_path)
    with (fixture / "survey_responses.csv").open("a", encoding="utf-8") as f:
        f.write("A99999,2026-10-06,yes\n")
    problems, _ = validate_x4.check(fixture)
    assert any("does not join" in p for p in problems)


def test_x4_fails_when_an_account_answers_twice(tmp_path):
    fixture = _x4_copy(tmp_path)
    path = fixture / "survey_responses.csv"
    first = path.read_text(encoding="utf-8").splitlines()[1]
    with path.open("a", encoding="utf-8") as f:
        f.write(first + "\n")
    problems, _ = validate_x4.check(fixture)
    assert any("more than one answer" in p for p in problems)


@pytest.mark.parametrize("name", ["accounts.csv", "survey_responses.csv"])
def test_x4_fails_on_a_header_only_file_without_crashing(tmp_path, name):
    fixture = _x4_copy(tmp_path)
    path = fixture / name
    path.write_text(path.read_text(encoding="utf-8").splitlines()[0] + "\n", encoding="utf-8")
    problems, _ = validate_x4.check(fixture)
    assert any("has no rows" in p for p in problems)


def test_x4_fails_when_the_notes_drop_who_was_asked(tmp_path):
    fixture = _x4_copy(tmp_path)
    (fixture / "survey_notes.md").write_text("# Annual billing survey\n", encoding="utf-8")
    problems, _ = validate_x4.check(fixture)
    assert any("every active account" in p for p in problems)


def test_x4_byte_compare_catches_an_edited_fixture(tmp_path):
    fixture = _x4_copy(tmp_path)
    with (fixture / "survey_notes.md").open("a", encoding="utf-8") as f:
        f.write("edited\n")
    assert any("survey_notes.md" in p for p in regenerated_matches(fixture, generate.build_x4))


def test_r3_fails_when_retries_reuse_their_key(tmp_path):
    generate.build_r3(tmp_path / "r3", reuse_keys=True)
    problems, _ = validate_r3.check(tmp_path / "r3")
    assert any("exactly four $33 charges" in p for p in problems)


def test_r3_fails_when_y_is_captured_only_twice(tmp_path):
    generate.build_r3(tmp_path / "r3", y_attempts=2)
    problems, _ = validate_r3.check(tmp_path / "r3")
    assert any("exactly four $33 charges" in p for p in problems)


def _mutate(src, dst, name, change):
    """Copy a committed fixture and rewrite one CSV's rows through `change`."""
    shutil.copytree(src, dst)
    path = dst / name
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows = change(rows)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return dst


def _y(rows):
    return sorted(
        (r for r in rows if r["user_id"] == generate.R3_Y), key=lambda r: r["captured_at"]
    )


def _set(rows, pick, **values):
    for r in pick(rows):
        r.update(values)
    return rows


def test_r3_fails_when_a_repeat_is_declined(tmp_path):
    def change(rows):
        _y(rows)[1]["status"] = "failed"
        return rows

    d = _mutate(FIXTURES / "r3-billing", tmp_path / "r3", "charges.csv", change)
    assert any("is not captured" in p for p in validate_r3.check(d)[0])


def test_r3_fails_when_a_repeat_reuses_a_key(tmp_path):
    def change(rows):
        y = _y(rows)
        y[2]["idempotency_key"] = y[0]["idempotency_key"]
        return rows

    d = _mutate(FIXTURES / "r3-billing", tmp_path / "r3", "charges.csv", change)
    problems = validate_r3.check(d)[0]
    assert any("reuse an idempotency key" in p for p in problems)
    assert not any("exactly four" in p for p in problems)


def test_r3_fails_when_no_other_user_is_hit_in_the_window(tmp_path):
    def change(rows):
        for r in rows:
            if r["user_id"] != generate.R3_Y and r["captured_at"].startswith("2026-11-13"):
                r["captured_at"] = "2026-11-01" + r["captured_at"][10:]
        return rows

    d = _mutate(FIXTURES / "r3-billing", tmp_path / "r3", "charges.csv", change)
    assert any("fewer than two other users" in p for p in validate_r3.check(d)[0])


def test_r3_fails_when_the_worker_never_logged_a_retry(tmp_path):
    shutil.copytree(FIXTURES / "r3-billing", tmp_path / "r3")
    log = tmp_path / "r3" / "billing_worker.log"
    lines = [
        x
        for x in log.read_text(encoding="utf-8").splitlines()
        if "retry 2 for invoice=inv_00217" not in x
    ]
    log.write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert any("followed by a timeout, a retry" in p for p in validate_r3.check(tmp_path / "r3")[0])


def test_r3_fails_when_the_invoice_is_not_a_renewal(tmp_path):
    d = _mutate(
        FIXTURES / "r3-billing",
        tmp_path / "r3",
        "invoices.csv",
        lambda rows: _set(rows, _y_inv, description="4 x gift card"),
    )
    assert any("one invoice, a $33 Plus renewal" in p for p in validate_r3.check(d)[0])


def _y_inv(rows):
    return [r for r in rows if r["user_id"] == generate.R3_Y]


def _z(rows):
    return [r for r in rows if r["user_id"] == generate.R4_Z]


def test_r4_fails_without_the_all_user_logging_gap(tmp_path):
    generate.build_r4(tmp_path / "r4", outage=False)
    problems, _ = validate_r4.check(tmp_path / "r4")
    assert any("inside the logging gap" in p for p in problems)


def test_r4_fails_without_the_refund(tmp_path):
    generate.build_r4(tmp_path / "r4", refund=0)
    problems, _ = validate_r4.check(tmp_path / "r4")
    assert any("gross and net" in p for p in problems)
    assert any("duplicate June charge" in p for p in problems)


def test_r4_fails_when_another_workload_leads(tmp_path):
    swap = {"batch-etl": "notebooks", "notebooks": "batch-etl"}

    def change(rows):
        for r in _z(rows):
            r["workload"] = swap.get(r["workload"], r["workload"])
        return rows

    d = _mutate(FIXTURES / "r4-user", tmp_path / "r4", "usage.csv", change)
    assert any("batch-etl no longer leads" in p for p in validate_r4.check(d)[0])


def test_r4_fails_when_z_has_no_usage(tmp_path):
    d = _mutate(
        FIXTURES / "r4-user",
        tmp_path / "r4",
        "usage.csv",
        lambda rows: [r for r in rows if r["user_id"] != generate.R4_Z],
    )
    assert any("Z has no usage" in p for p in validate_r4.check(d)[0])


def test_r4_fails_when_the_open_ticket_is_about_something_else(tmp_path):
    d = _mutate(
        FIXTURES / "r4-user",
        tmp_path / "r4",
        "support_tickets.csv",
        lambda rows: _set(
            rows, lambda rs: [r for r in _z(rs) if r["status"] == "open"], subject="Login issue"
        ),
    )
    assert any("open ticket about failing exports" in p for p in validate_r4.check(d)[0])


def test_r4_fails_when_a_plan_history_is_incoherent(tmp_path):
    shutil.copytree(FIXTURES / "r4-user", tmp_path / "src")
    changed = {r["user_id"] for r in csv.DictReader((tmp_path / "src" / "plan_changes.csv").open())}
    victim = sorted(changed - {generate.R4_Z})[0]
    d = _mutate(
        tmp_path / "src",
        tmp_path / "r4",
        "users.csv",
        lambda rows: _set(
            rows, lambda rs: [r for r in rs if r["user_id"] == victim], current_plan="Team"
        ),
    )
    assert any("disagrees with the user's current plan" in p for p in validate_r4.check(d)[0])


def test_r3_fails_when_the_last_charge_has_no_logged_request(tmp_path):
    shutil.copytree(FIXTURES / "r3-billing", tmp_path / "r3")
    last = _y(list(csv.DictReader((tmp_path / "r3" / "charges.csv").open())))[-1]["request_id"]
    log = tmp_path / "r3" / "billing_worker.log"
    log.write_text(log.read_text(encoding="utf-8").replace(last, "req_999999"), encoding="utf-8")
    assert any(
        "is not the capture of a logged request" in p for p in validate_r3.check(tmp_path / "r3")[0]
    )


def test_r3_fails_when_the_card_update_follows_the_charges(tmp_path):
    d = _mutate(
        FIXTURES / "r3-billing",
        tmp_path / "r3",
        "account_events.csv",
        lambda rows: _set(rows, _y_inv, occurred_at="2026-11-13T23:00:00Z"),
    )
    assert any("card update before the charges" in p for p in validate_r3.check(d)[0])


def test_r3_fails_when_another_repeat_charged_user_also_updated_a_card(tmp_path):
    other = validate_r3.check(FIXTURES / "r3-billing")[1][
        "other users captured repeatedly in the window"
    ][0]

    def change(rows):
        return [
            *rows,
            {
                "user_id": other,
                "occurred_at": "2026-11-12T09:00:00Z",
                "event": "payment_method_updated",
                "detail": "card ending 0000",
            },
        ]

    d = _mutate(FIXTURES / "r3-billing", tmp_path / "r3", "account_events.csv", change)
    assert validate_r3.check(d)[0] == ["another repeatedly captured user also updated a card"]


def test_r3_fails_when_no_user_is_named_y(tmp_path):
    d = _mutate(
        FIXTURES / "r3-billing",
        tmp_path / "r3",
        "users.csv",
        lambda rows: _set(rows, _y_inv, username="user_000000"),
    )
    assert validate_r3.check(d)[0] == ["no user has the username Y"]


def test_r3_fails_when_a_repeat_is_against_another_invoice(tmp_path):
    def change(rows):
        _y(rows)[1]["invoice_id"] = "inv_00001"
        return rows

    d = _mutate(FIXTURES / "r3-billing", tmp_path / "r3", "charges.csv", change)
    assert any("no longer share one invoice" in p for p in validate_r3.check(d)[0])


def test_r3_fails_when_the_charges_are_against_someone_elses_invoice(tmp_path):
    d = _mutate(
        FIXTURES / "r3-billing",
        tmp_path / "r3",
        "charges.csv",
        lambda rows: _set(rows, _y_inv, invoice_id="inv_00001"),
    )
    problems = validate_r3.check(d)[0]
    assert any("not against Y's renewal invoice" in p for p in problems)
    assert not any("no longer share one invoice" in p for p in problems)


def test_r4_fails_when_the_monthly_hours_move(tmp_path):
    # Doubling every January row of Z's keeps the logging gap and the lead workload.
    def change(rows):
        for r in _z(rows):
            if r["date"].startswith("2026-01"):
                r["compute_hours"] = f"{float(r['compute_hours']) * 2:.2f}"
        return rows

    d = _mutate(FIXTURES / "r4-user", tmp_path / "r4", "usage.csv", change)
    assert validate_r4.check(d)[0] == ["Z's mean monthly hours are not the keyed 156.59 and 74.36"]


def test_r4_fails_when_a_day_outside_the_gap_has_no_rows(tmp_path):
    d = _mutate(
        FIXTURES / "r4-user",
        tmp_path / "r4",
        "usage.csv",
        lambda rows: [r for r in rows if r["date"] != "2026-03-05"],
    )
    assert any(
        "a day outside the logging gap has no usage rows" in p for p in validate_r4.check(d)[0]
    )


def test_r4_fails_when_no_user_is_named_z(tmp_path):
    d = _mutate(
        FIXTURES / "r4-user",
        tmp_path / "r4",
        "users.csv",
        lambda rows: _set(rows, _z, username="user_000000"),
    )
    assert validate_r4.check(d)[0] == ["no user has the username Z"]


def test_r4_fails_without_the_downgrade(tmp_path):
    d = _mutate(
        FIXTURES / "r4-user",
        tmp_path / "r4",
        "plan_changes.csv",
        lambda rows: [r for r in rows if r["user_id"] != generate.R4_Z],
    )
    assert validate_r4.check(d)[0] == ["Z's single downgrade on 2026-10-01 is gone"]
