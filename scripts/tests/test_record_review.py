from __future__ import annotations

import datetime as dt

import pytest

from cairn_common import read_note

D = dt.date(2026, 10, 13)


def review(vault, cid, rating, day=D, *extra):
    return vault.run("record_review.py", vault.concept(cid), "--rating", rating,
                     "--date", day.isoformat(), *extra)


def fm(vault, cid):
    return read_note(vault.concept(cid))[0]


def parse_output(stdout: str) -> dict:
    return dict(pair.split("=", 1) for pair in stdout.split())


def test_first_review_fills_script_fields(vault):
    r = review(vault, "rust-ownership", 3, D, "--confidence", 3)
    assert r.returncode == 0, r.stderr
    out = parse_output(r.stdout)
    note = fm(vault, "rust-ownership")
    assert out["id"] == "rust-ownership"
    assert note["last_reviewed"] == D
    assert note["next_review"] > D
    assert out["next_review"] == note["next_review"].isoformat()
    assert note["confidence"] == 3
    assert note["pass_streak_start"] == D
    assert note["fsrs"]["stability"] > 0
    assert out["known_eligible"] == "false"


def test_body_and_key_order_unchanged(vault):
    path = vault.concept("rust-ownership")
    keys_before = list(read_note(path)[0])
    body_before = read_note(path)[1]
    assert review(vault, "rust-ownership", 2).returncode == 0
    fm_after, body_after = read_note(path)
    assert list(fm_after) == keys_before
    assert body_after == body_before


@pytest.mark.parametrize("rating", [1, 2, 3, 4])
def test_status_never_changes(vault, rating):
    review(vault, "rust-variables", rating)
    assert fm(vault, "rust-variables")["status"] == "tested-out"


def test_failed_review_on_known_sets_needs_review_and_pass_clears(vault):
    vault.write_concept("rust-ownership", status="known")
    review(vault, "rust-ownership", 1)
    assert fm(vault, "rust-ownership")["needs_review"] is True
    review(vault, "rust-ownership", 2, D + dt.timedelta(days=1))
    assert fm(vault, "rust-ownership")["needs_review"] is False


def test_failed_review_on_learning_does_not_set_needs_review(vault):
    review(vault, "rust-ownership", 1)
    assert fm(vault, "rust-ownership")["needs_review"] is False


def test_failure_resets_pass_streak(vault):
    review(vault, "rust-macros", 3, D)
    review(vault, "rust-macros", 1, D + dt.timedelta(days=2))
    assert fm(vault, "rust-macros")["pass_streak_start"] is None
    r = review(vault, "rust-macros", 3, D + dt.timedelta(days=5))
    assert fm(vault, "rust-macros")["pass_streak_start"] == D + dt.timedelta(days=5)
    assert parse_output(r.stdout)["known_eligible"] == "false"


@pytest.mark.parametrize("gap,expected", [(2, "false"), (3, "true")])
def test_gap_rule(vault, gap, expected):
    review(vault, "rust-macros", 3, D)  # optional node: no explain-back needed
    r = review(vault, "rust-macros", 3, D + dt.timedelta(days=gap))
    assert parse_output(r.stdout)["known_eligible"] == expected


def test_core_node_needs_explain_back(vault):
    review(vault, "rust-ownership", 3, D)
    r = review(vault, "rust-ownership", 3, D + dt.timedelta(days=3))
    assert parse_output(r.stdout)["known_eligible"] == "false"
    r = review(vault, "rust-ownership", 3, D + dt.timedelta(days=3), "--explain-back")
    assert fm(vault, "rust-ownership")["explain_back_passed"] == D + dt.timedelta(days=3)
    assert parse_output(r.stdout)["known_eligible"] == "true"


def test_working_node_needs_no_explain_back(vault):
    vault.write_concept("rust-ownership", depth="working", status="learning")
    review(vault, "rust-ownership", 2, D)
    r = review(vault, "rust-ownership", 2, D + dt.timedelta(days=3))
    assert parse_output(r.stdout)["known_eligible"] == "true"


def test_explain_back_rated_partial_is_not_accepted(vault):
    review(vault, "rust-ownership", 2, D, "--explain-back")
    assert fm(vault, "rust-ownership")["explain_back_passed"] is None


@pytest.mark.parametrize("args", [
    ["--rating", "5"],
    ["--rating", "0"],
    ["--rating", "3", "--confidence", "7"],
])
def test_invalid_arguments_exit_nonzero(vault, args):
    path = vault.concept("rust-ownership")
    before = path.read_text()
    r = vault.run("record_review.py", path, *args)
    assert r.returncode != 0
    assert path.read_text() == before


def test_missing_file_exits_nonzero(vault):
    r = vault.run("record_review.py", vault.concept("rust-nope"), "--rating", "3")
    assert r.returncode != 0
    assert "no such concept note" in r.stderr


def test_review_before_last_reviewed_is_rejected(vault):
    review(vault, "rust-ownership", 3, D)
    r = review(vault, "rust-ownership", 3, D - dt.timedelta(days=1))
    assert r.returncode != 0


def test_same_date_fields_are_written_without_yaml_aliases(vault):
    # last_reviewed, pass_streak_start and explain_back_passed all get the same date object.
    review(vault, "rust-ownership", 3, D, "--explain-back")
    text = vault.concept("rust-ownership").read_text()
    assert "&id" not in text and "*id" not in text
    for key in ("last_reviewed", "pass_streak_start", "explain_back_passed"):
        assert f"\n{key}: 2026-10-13\n" in text


# --- one scheduling step per day (several grades of one concept in one session) ---

def test_same_day_passes_do_not_stack(vault):
    """Seven passes in one session schedule like one pass, not like seven days of reviews."""
    for _ in range(7):
        review(vault, "rust-ownership", 4)
    review(vault, "rust-macros", 4)
    assert fm(vault, "rust-ownership")["next_review"] == fm(vault, "rust-macros")["next_review"]


def test_same_day_fail_after_pass_counts_as_a_fail(vault):
    review(vault, "rust-ownership", 3)
    review(vault, "rust-ownership", 1)
    review(vault, "rust-macros", 1)
    note = fm(vault, "rust-ownership")
    assert note["next_review"] == fm(vault, "rust-macros")["next_review"]
    assert note["pass_streak_start"] is None


def test_explain_back_accepted_on_a_day_with_a_partial(vault):
    review(vault, "rust-ownership", 2)
    review(vault, "rust-ownership", 3, D, "--explain-back")
    assert fm(vault, "rust-ownership")["explain_back_passed"] == D


def test_same_day_rule_matches_rebuild(vault):
    """The note written by record and the cache rebuilt from the log agree."""
    for r in (4, 2, 3):
        review(vault, "rust-ownership", r)
    review(vault, "rust-ownership", 3, D + dt.timedelta(days=2))
    before = fm(vault, "rust-ownership")
    assert vault.run("cairn.py", "rebuild", "rust").returncode == 0
    assert fm(vault, "rust-ownership") == before
