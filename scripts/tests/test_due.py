from __future__ import annotations

import datetime as dt

D = dt.date(2026, 10, 20)


def due(vault, *args, day=D):
    r = vault.run("due.py", *args, "--date", day.isoformat())
    assert r.returncode == 0, r.stderr
    return [dict(p.split("=", 1) for p in line.split()) for line in r.stdout.splitlines()]


def set_due(vault, cid, next_review, **kw):
    vault.write_concept(cid, last_reviewed=next_review - dt.timedelta(days=3),
                        next_review=next_review, **kw)


def test_untaught_concepts_are_never_due(vault):
    """A failed test-out grades nodes that were never taught; review starts after teaching."""
    set_due(vault, "rust-macros", dt.date(2026, 10, 10), status="new")
    assert due(vault, "--subject", "rust") == []


def test_lists_only_due_items_and_skips_empty_or_null(vault):
    set_due(vault, "rust-variables", dt.date(2026, 10, 10), status="tested-out")
    set_due(vault, "rust-ownership", dt.date(2026, 10, 21), status="learning")  # tomorrow
    path = vault.concept("rust-macros")  # hand-written empty value: not due
    path.write_text(path.read_text().replace("next_review: null", "next_review:"))
    assert due(vault, "--subject", "rust") == [{
        "id": "rust-variables", "path": "vault/subjects/rust/concepts/rust-variables.md",
        "next_review": "2026-10-10", "overdue": "10"}]


def test_due_today_is_included(vault):
    set_due(vault, "rust-ownership", D, status="learning")
    assert [i["overdue"] for i in due(vault, "--subject", "rust")] == ["0"]


def test_priority_weighs_depth_by_days_overdue(vault):
    # optional 5 days overdue: 6 x 1 = 6; core due today: 1 x 3 = 3; core 2 days: 3 x 3 = 9
    set_due(vault, "rust-macros", D - dt.timedelta(days=5), depth="optional", status="learning")
    set_due(vault, "rust-ownership", D, status="learning")
    set_due(vault, "rust-variables", D - dt.timedelta(days=2), status="tested-out")
    ids = [i["id"] for i in due(vault, "--subject", "rust")]
    assert ids == ["rust-variables", "rust-macros", "rust-ownership"]


def test_limit_defaults_to_review_cap(vault):
    (vault.root / "config.yaml").write_text("review:\n  cap_per_session: 1\n")
    set_due(vault, "rust-ownership", D, status="learning")
    set_due(vault, "rust-variables", D, status="tested-out")
    assert len(due(vault, "--subject", "rust")) == 1
    assert len(due(vault, "--subject", "rust", "--limit", "5")) == 2


def test_summary_counts_due_and_overdue_core(vault):
    set_due(vault, "rust-ownership", D, status="learning")  # core, due today: not overdue
    set_due(vault, "rust-variables", D - dt.timedelta(days=1), status="tested-out")
    set_due(vault, "rust-macros", D - dt.timedelta(days=4), depth="optional", status="learning")
    assert due(vault, "--all", "--summary") == [{"subject": "rust", "due": "3", "overdue_core": "1"}]


def test_all_skips_paused_subjects_but_subject_does_not(vault):
    set_due(vault, "rust-ownership", D, status="learning")
    profile = vault.subject / "_profile.md"
    profile.write_text(profile.read_text().replace("status: active", "status: paused"))
    assert due(vault, "--all") == []
    assert len(due(vault, "--subject", "rust")) == 1


def test_unknown_subject_fails(vault):
    r = vault.run("due.py", "--subject", "nope")
    assert r.returncode != 0
    assert "no such subject" in r.stderr


def set_profile(vault, status=None, deadline=None):
    p = vault.subject / "_profile.md"
    text = p.read_text()
    if status:
        text = text.replace("status: active", f"status: {status}")
    if deadline:
        text = text.replace("deadline:\n", f"deadline: {deadline}\n")
    p.write_text(text)


def test_archived_doubles_the_interval_and_paused_is_skipped(vault):
    # last 2026-10-10, next 2026-10-15: archived it's due on 2026-10-20
    vault.write_concept("rust-ownership", status="learning", last_reviewed=dt.date(2026, 10, 10),
                        next_review=dt.date(2026, 10, 15))
    set_profile(vault, status="archived")
    assert due(vault, "--all", day=dt.date(2026, 10, 19)) == []
    assert [i["overdue"] for i in due(vault, "--all")] == ["0"]
    (vault.subject / "_profile.md").write_text((vault.subject / "_profile.md").read_text()
                                               .replace("status: archived", "status: paused"))
    assert due(vault, "--all", day=dt.date(2026, 12, 1)) == []


def test_deadline_period_lists_what_would_come_after_the_date_once(vault):
    set_profile(vault, deadline="2026-10-25")  # period 2026-10-18 .. 2026-10-25
    vault.write_concept("rust-ownership", status="learning", last_reviewed=dt.date(2026, 10, 1),
                        next_review=dt.date(2026, 11, 30))
    vault.write_concept("rust-variables", status="tested-out", last_reviewed=dt.date(2026, 10, 19),
                        next_review=dt.date(2026, 11, 30))  # already reviewed in the period
    assert due(vault, "--subject", "rust", day=dt.date(2026, 10, 17)) == []
    assert [(i["id"], i.get("why")) for i in due(vault, "--subject", "rust")] == [("rust-ownership", "deadline")]
    r = vault.run("due.py", "--subject", "rust", "--summary", "--date", "2026-10-20")
    assert "deadline=2026-10-25 days_left=5" in r.stdout


def test_retrievability_lists_known_by_recall_lowest_first(vault, monkeypatch):
    import cairn
    monkeypatch.setenv("CAIRN_HOME", str(vault.root))
    for cid, rating in (("rust-variables", 4), ("rust-ownership", 2)):
        cairn.record_review("rust", cid, rating, dt.date(2026, 10, 1), 3)
    p = vault.concept("rust-ownership")
    p.write_text(p.read_text().replace("status: learning", "status: known"))
    rows = due(vault, "--subject", "rust", "--retrievability")
    assert [r["id"] for r in rows] == ["rust-ownership", "rust-variables"]  # the harder one fades faster
    assert 0 < float(rows[0]["recall"]) < float(rows[1]["recall"]) <= 1
