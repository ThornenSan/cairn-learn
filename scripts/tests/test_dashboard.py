from __future__ import annotations

import datetime as dt
from pathlib import Path

import pytest

from dashboard import parse_mistakes, parse_roadmap, profile_fields, session_days, streaks


def test_parse_roadmap_stages_milestones_nodes(vault):
    stages = parse_roadmap(vault.roadmap.read_text())
    assert [s["n"] for s in stages] == [1]
    m1, m2 = stages[0]["milestones"]
    assert (m1["id"], m1["title"], m1["proof"], m1["result"]) == ("1.1", "Basics", "quiz", "—")
    assert m1["nodes"] == [{"id": "rust-variables", "depth": "core"},
                           {"id": "rust-ownership", "depth": "core"}]
    assert m2["nodes"] == [{"id": "rust-macros", "depth": "optional"}]  # "· resource: …" ignored


def test_parse_roadmap_keeps_passed_result():
    text = "## Stage 1: A\n### Milestone 1.1: B\nProof: quiz · Result: passed 2026-11-02 (90%)\n"
    assert parse_roadmap(text)[0]["milestones"][0]["result"] == "passed 2026-11-02 (90%)"


def test_parse_mistakes_open_newest_first_and_fixed_count():
    body = ("## My mistakes\n"
            "- 2026-10-01: old open\n"
            "- 2026-10-05: was wrong · fixed 2026-10-09\n"
            "- 2026-10-07: newer open\n"
            "\n## Exercises\n- 2026-10-08: not a mistake\n")
    assert parse_mistakes(body) == (["2026-10-07: newer open", "2026-10-01: old open"], 1)


def test_parse_mistakes_without_section():
    assert parse_mistakes("## Key ideas\n- x\n") == ([], 0)


def test_profile_fields(vault):
    body = (vault.subject / "_profile.md").read_text()
    assert profile_fields(body) == {"goal": "Build CLI tools in Rust",
                                    "start_with": "probe ownership intuitions"}


def test_session_days_counts_per_day(vault):
    s = vault.subject / "sessions"
    (s / "2026-10-13-learn.md").write_text("x")
    (s / "notes.md").write_text("x")  # not a session log
    assert session_days([vault.subject]) == {dt.date(2026, 10, 13): 2}


def test_session_days_without_sessions_dir(tmp_path):
    assert session_days([tmp_path]) == {}


def test_streaks():
    d = dt.date
    days = {d(2026, 10, 1): 1, d(2026, 10, 2): 1, d(2026, 10, 3): 2,
            d(2026, 10, 9): 1, d(2026, 10, 10): 1}
    assert streaks(days, d(2026, 10, 10)) == (2, 3)  # ends today
    assert streaks(days, d(2026, 10, 11)) == (2, 3)  # ends yesterday
    assert streaks(days, d(2026, 10, 12)) == (0, 3)  # broken
    assert streaks({}, d(2026, 10, 12)) == (0, 0)
