from __future__ import annotations

import datetime as dt
from pathlib import Path

import pytest

from dashboard import (concept_details, exercise_links, note_link, project_data, parse_mistakes, parse_roadmap, profile_fields, render,
                       session_days, streaks, subject_data, summary, vault_data)

D = dt.date(2026, 10, 20)


def test_parse_roadmap_stages_milestones_nodes(vault):
    stages = parse_roadmap(vault.roadmap.read_text())
    assert [s["n"] for s in stages] == [1]
    m1, m2 = stages[0]["milestones"]
    assert (m1["id"], m1["title"], m1["proof"], m1["result"]) == ("1.1", "Basics", "quiz", "—")
    assert stages[0]["exam"] == "—"
    assert m1["nodes"] == [{"id": "rust-variables", "depth": "core", "resource": None},
                           {"id": "rust-ownership", "depth": "core", "resource": None}]
    assert m2["nodes"] == [{"id": "rust-macros", "depth": "optional", "resource": {
        "label": "The Book ch. 19", "url": "https://doc.rust-lang.org/book/ch19-06-macros.html"}}]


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


def test_subject_data_statuses_ready_here_and_counts(vault):
    vault.write_concept("rust-ownership", status="known")
    s = subject_data(vault.subject, D, "obsidian")
    m11 = s["stages"][0]["milestones"][0]
    assert [n["status"] for n in m11["nodes"]] == ["tested-out", "known"]
    assert m11["ready"] is True
    assert s["stages"][0]["milestones"][1]["ready"] is False  # only optional nodes
    assert s["here"] is None  # no core node is new
    assert (s["started"], s["total"]) == (2, 3)
    assert s["goal"] == "Build CLI tools in Rust"


def test_ready_is_false_once_passed(vault):
    vault.write_concept("rust-ownership", status="known")
    vault.roadmap.write_text(vault.roadmap.read_text().replace(
        "Proof: quiz · Result: —", "Proof: quiz · Result: passed 2026-10-19 (90%)", 1))
    assert subject_data(vault.subject, D, "obsidian")["stages"][0]["milestones"][0]["ready"] is False


def test_forecast_and_due_today(vault):
    vault.write_concept("rust-ownership", status="learning", next_review=D)
    vault.write_concept("rust-variables", status="tested-out", next_review=D + dt.timedelta(days=2))
    s = subject_data(vault.subject, D, "obsidian")
    assert s["due_today"] == 1
    assert [f["count"] for f in s["forecast"]] == [0, 1, 0, 0, 0, 0, 0]
    assert s["forecast"][0]["date"] == "2026-10-21"


def test_mistakes_open_across_concepts_capped(vault):
    lines = "".join(f"- 2026-10-{i:02d}: m{i}\n" for i in range(1, 9))
    p = vault.concept("rust-ownership")
    p.write_text(p.read_text().replace("## Exercises", "## My mistakes\n" + lines + "\n## Exercises"))
    s = subject_data(vault.subject, D, "obsidian")
    assert len(s["mistakes_open"]) == 6
    assert s["mistakes_open"][0] == {"concept": "rust-ownership", "text": "2026-10-08: m8"}


def test_subject_with_no_mistakes_and_all_new(vault):
    for cid in ("rust-variables", "rust-ownership"):
        vault.write_concept(cid)
    s = subject_data(vault.subject, D, "obsidian")
    assert (s["mistakes_open"], s["mistakes_fixed"], s["started"], s["here"]) == ([], 0, 0, 1)


def test_missing_concept_note_warns_and_counts_as_new(vault, capsys):
    vault.concept("rust-ownership").unlink()
    s = subject_data(vault.subject, D, "obsidian")
    assert s["stages"][0]["milestones"][0]["nodes"][1]["status"] == "new"
    assert "WARN" in capsys.readouterr().err


def test_note_link_encodes_path():
    p = Path("/Users/a b/vault/ü.md")
    assert note_link(p, "obsidian") == "obsidian://open?path=%2FUsers%2Fa%20b%2Fvault%2F%C3%BC.md"
    assert note_link(p, "vscode") == "vscode://file/Users/a%20b/vault/%C3%BC.md"
    with pytest.raises(ValueError):
        note_link(p, "emacs")


def test_render_escapes_script_close():
    out = render({"x": "</script><b>"}, "<script>/*CAIRN_DATA*/</script>")
    assert "</script><b>" not in out and out.count("</script>") == 1
    assert "\\u003c/script>" in out


def test_cli_writes_page_and_prints_uri(vault):
    r = vault.run("dashboard.py", "--date", D.isoformat())
    assert r.returncode == 0, r.stderr
    page = vault.root / "vault" / "dashboard.html"
    assert r.stdout.strip() == page.as_uri()
    html = page.read_text()
    assert "const DATA = " in html and "/*CAIRN_DATA*/" not in html


def test_no_active_subjects_writes_empty_page(vault):
    prof = vault.subject / "_profile.md"
    prof.write_text(prof.read_text().replace("status: active", "status: paused"))
    r = vault.run("dashboard.py", "--date", D.isoformat())
    assert r.returncode == 0, r.stderr
    assert '"subjects": []' in (vault.root / "vault" / "dashboard.html").read_text()


def test_template_has_placeholder_and_no_external_urls():
    tpl = (Path(__file__).resolve().parents[2] / "templates" / "dashboard.html").read_text()
    assert tpl.count("/*CAIRN_DATA*/") == 1
    links = tpl.replace("http://www.w3.org/2000/svg", "")  # the favicon's SVG namespace is a name, not a fetch
    assert "http://" not in links and "https://" not in links
    assert "Microeconomics" not in tpl and "econ-" not in tpl  # no mockup data left


def test_profile_fields_keep_hash_in_text():
    body = ("## Goal\ntarget: Pass exam #2\n\n## Next session (handoff)\n"
            "Start with: try exercise #3 then [[rust-ownership]]\n")
    assert profile_fields(body) == {"goal": "Pass exam #2",
                                    "start_with": "try exercise #3 then [[rust-ownership]]"}


def test_paused_subject_sessions_still_count_for_effort(vault, monkeypatch):
    monkeypatch.setenv("CAIRN_HOME", str(vault.root))
    prof = vault.subject / "_profile.md"
    prof.write_text(prof.read_text().replace("status: active", "status: paused"))
    data = vault_data(D, "obsidian")
    assert data["subjects"] == []
    assert data["effort"]["sessions"] == 1  # the fixture's assess session


def test_summary_lines_for_a_chat_answer(vault, monkeypatch):
    """"How am I doing?" on a phone: the dashboard's facts as plain lines, nothing written."""
    monkeypatch.setenv("CAIRN_HOME", str(vault.root))
    vault.write_concept("rust-variables", status="tested-out")
    p = vault.concept("rust-ownership")
    p.write_text(p.read_text().replace("## Exercises", "## My mistakes\n- 2026-10-19: moved twice\n\n## Exercises"))
    text = summary(vault_data(D, "obsidian"))
    lines = text.splitlines()
    assert lines[0].startswith(f"today={D} streak=") and "language=en" in lines[0]
    assert lines[1].startswith("subject=rust ") and " known=1 " in lines[1]
    assert any(l.strip().startswith("now: stage 1 ") and "milestone 1.1" in l for l in lines)
    assert "  watch: 2026-10-19: moved twice (rust-ownership)" in lines
    assert not (vault.root / "vault" / "dashboard.html").exists()


def test_fixed_mistakes_tile_does_not_claim_a_running_total():
    tpl = (Path(__file__).resolve().parents[2] / "templates" / "dashboard.html").read_text()
    assert "fixed for good" not in tpl  # notes drop fixed lines, so the count can go down


def test_concept_details_for_the_roadmap_page(vault):
    vault.write_concept("rust-ownership", status="learning", confidence=3,
                        last_reviewed=dt.date(2026, 10, 13), next_review=dt.date(2026, 10, 16),
                        pass_streak_start=dt.date(2026, 10, 13),
                        sources=["https://doc.rust-lang.org/book/", "javascript:alert(1)"])
    p = vault.concept("rust-ownership")
    p.write_text(p.read_text()
                 .replace("## My explanation\n", "## My explanation\nEach value has one owner.\n")
                 .replace("- Idea about rust-ownership", "- (core) One owner per value\n- Moves invalidate\n- Borrows end at last use (core)")
                 .replace("## Exercises", "## My mistakes\n- 2026-10-13: a · fixed 2026-10-14\n\n## Exercises"))
    node = subject_data(vault.subject, D, "obsidian")["stages"][0]["milestones"][0]["nodes"][1]
    assert (node["last_reviewed"], node["next_review"], node["pass_streak_start"]) == \
        ("2026-10-13", "2026-10-16", "2026-10-13")
    assert (node["explain_back_passed"], node["confidence"]) == (None, 3)
    assert node["key_ideas"] == [{"text": "One owner per value", "core": True},
                                 {"text": "Moves invalidate", "core": False},
                                 {"text": "Borrows end at last use", "core": True}]
    assert node["explanation"] == "Each value has one owner."
    assert node["mistakes"] == ["2026-10-13: a · fixed 2026-10-14"]
    assert node["sources"] == ["https://doc.rust-lang.org/book/"]  # never a javascript: link


def test_concept_details_of_an_empty_note():
    d = concept_details({}, "")
    assert d["key_ideas"] == d["mistakes"] == d["sources"] == d["misconceptions"] == d["corrections"] == []
    assert d["explanation"] == ""
    assert d["confidence"] is None and d["next_review"] is None


def test_page_data_carries_the_known_gap(vault):
    assert vault_data(D, "obsidian")["known_gap"] == 3


def test_concept_details_misconceptions_and_corrections():
    body = "## Common misconceptions\n- a wrong idea\n\n## Corrections\n- 2026-10-20: fixed key idea 2\n"
    d = concept_details({}, body)
    assert d["misconceptions"] == ["a wrong idea"]
    assert d["corrections"] == ["2026-10-20: fixed key idea 2"]


def test_exercise_links_resolve_relative_paths(tmp_path):
    note_dir = tmp_path / "vault" / "subjects" / "js" / "concepts"
    body = ("## Exercises\n"
            "- [isMissing](../../../../code/js/exercises/is-missing/README.md)\n"
            "- [MDN page](https://developer.mozilla.org/)\n"
            "- [hasNaN](../../../../code/js/exercises/has-nan/README.md) (2026-12-02, all tests pass)\n"
            "- a plain line\n")
    ex = exercise_links(body, note_dir, "vscode")
    readme = tmp_path / "code" / "js" / "exercises" / "is-missing" / "README.md"
    assert ex == [{"label": "isMissing", "link": note_link(readme, "vscode"), "note": ""},
                  {"label": "MDN page", "link": "https://developer.mozilla.org/", "note": ""},
                  {"label": "hasNaN", "note": "(2026-12-02, all tests pass)",  # a note after the link keeps the link
                   "link": note_link(tmp_path / "code/js/exercises/has-nan/README.md", "vscode")},
                  {"label": "a plain line", "link": None, "note": ""}]


def write_project(vault, pid, **fields):
    import yaml
    base = {"id": pid, "subject": "rust", "kind": "milestone", "milestone": "1.1",
            "concepts": ["rust-ownership"], "scaffold": "guided", "status": "active",
            "started": dt.date(2026, 10, 20), "finished": None, "hints_max": 0, "work": None}
    base.update(fields)
    folder = vault.subject / "projects"
    folder.mkdir(exist_ok=True)
    body = "## Brief\n\n## Checklist\n- [x] parse\n- [ ] print\n- [X] test\n\n## Log\n"
    (folder / f"{pid}.md").write_text(f"---\n{yaml.safe_dump(base, sort_keys=False)}---\n{body}")


def test_project_items_and_checklist_progress(vault):
    write_project(vault, "rust-cli")
    p = subject_data(vault.subject, D, "obsidian")["projects"]
    (item,) = p["items"]
    assert (item["id"], item["status"], item["milestone"], item["steps"], item["steps_done"]) == \
        ("rust-cli", "active", "1.1", 3, 2)
    assert item["link"].startswith("obsidian://")


def test_ready_projects_follow_the_setting(vault):
    # fixture: 1.1 has core nodes tested-out + learning (taught); 1.2 has only an optional node
    stages = subject_data(vault.subject, D, "obsidian")["stages"]
    ms = project_data(vault.subject, stages, {"projects": "milestone"}, "build", "obsidian")
    assert [(r["kind"], r["ref"]) for r in ms["ready"]] == [("milestone", "1.1")]
    st = project_data(vault.subject, stages, {"projects": "stage"}, "build", "obsidian")
    assert st["ready"] == []  # milestone 1.2 has no required nodes, so stage 1 is not all taught
    assert project_data(vault.subject, stages, {"projects": "off"}, "build", "obsidian")["ready"] == []


def test_done_project_is_no_longer_ready_and_default_setting_comes_from_goal_type(vault):
    write_project(vault, "rust-cli", status="done", finished=dt.date(2026, 10, 22))
    stages = subject_data(vault.subject, D, "obsidian")["stages"]
    p = project_data(vault.subject, stages, {}, "build", "obsidian")
    assert p["setting"] == "milestone" and p["ready"] == []
    assert project_data(vault.subject, stages, {}, "fundamentals", "obsidian")["setting"] == "stage"


def test_parse_roadmap_reads_project_ideas():
    text = ("## Stage 1: A\nExam: —\nProject idea: a small CLI\n"
            "### Milestone 1.1: B\nProof: quiz · Result: —\nProject idea: a value printer\n"
            "- [ ] [[x-a]] · core · new\n### Milestone 1.2: C\nProof: quiz · Result: —\n")
    st = parse_roadmap(text)[0]
    assert st["idea"] == "a small CLI"
    assert [m["idea"] for m in st["milestones"]] == ["a value printer", ""]


def test_project_details_and_capstone(vault):
    write_project(vault, "rust-cli")
    p = vault.subject / "projects" / "rust-cli.md"
    p.write_text(p.read_text().replace("## Brief\n", "## Brief\nBuild a todo CLI.\n\n## Acceptance criteria\n- tests pass\n")
                 .replace("## Log\n", "## Log\n- 2026-10-20: started\n\n## Defence\nQ1 why?\n\n## Result\n"))
    prof = vault.subject / "_profile.md"
    prof.write_text(prof.read_text().replace("why: Faster tooling at work", "why: Faster tooling at work\ncapstone: a dotfiles syncer"))
    P = subject_data(vault.subject, D, "obsidian")["projects"]
    (item,) = P["items"]
    assert item["brief"] == "Build a todo CLI." and item["criteria"] == ["tests pass"]
    assert item["checklist"] == [{"done": True, "text": "parse"}, {"done": False, "text": "print"},
                                 {"done": True, "text": "test"}]
    assert item["log"] == ["2026-10-20: started"] and item["defence"] == "Q1 why?"
    assert P["capstone"] == "a dotfiles syncer"


def test_review_stats_week_and_calibration(vault, monkeypatch):
    import cairn
    monkeypatch.setenv("CAIRN_HOME", str(vault.root))
    day = dt.date(2026, 10, 20)
    cairn.record_review("rust", "rust-ownership", 3, day - dt.timedelta(days=9), 2)   # last week
    cairn.record_review("rust", "rust-ownership", 1, day - dt.timedelta(days=2), 4)   # sure and wrong
    cairn.record_review("rust", "rust-variables", 4, day, 4)
    st = subject_data(vault.subject, day, "obsidian")["stats"]
    assert (st["week"]["reviews"], st["week"]["passed"], st["last_week"]["reviews"]) == (2, 1, 1)
    assert st["week"]["started"] == 1 and st["last_week"]["started"] == 1
    assert st["calibration"][3] == {"confidence": 4, "n": 2, "right": 1} and st["confident_wrong"] == 1


def test_exam_history_newest_first(vault, monkeypatch):
    import cairn
    monkeypatch.setenv("CAIRN_HOME", str(vault.root))
    text = "".join(f"## {h}\nx\n\n" for h in cairn.EXAM_SECTIONS)
    cairn.record_exam("rust", "stage", 65, text, dt.date(2026, 11, 1), stage=1)
    cairn.record_exam("rust", "stage", 84, text, dt.date(2026, 11, 8), stage=1)
    exams = subject_data(vault.subject, dt.date(2026, 11, 9), "obsidian")["exams"]
    assert [(e["date"], e["score"], e["passed"]) for e in exams] == [("2026-11-08", 84, True), ("2026-11-01", 65, False)]


def test_deadline_and_resting_subjects(vault, monkeypatch):
    monkeypatch.setenv("CAIRN_HOME", str(vault.root))
    p = vault.subject / "_profile.md"
    p.write_text(p.read_text().replace("deadline:\n", "deadline: 2026-10-30\n"))
    s = subject_data(vault.subject, D, "obsidian")
    assert (s["deadline"], s["days_left"]) == ("2026-10-30", 10)
    p.write_text(p.read_text().replace("status: active", "status: paused"))
    data = vault_data(D, "obsidian")
    assert data["subjects"] == [] and data["resting"] == [{"id": "rust", "status": "paused"}]


def test_page_language_comes_from_the_learner_file(vault, monkeypatch):
    monkeypatch.setenv("CAIRN_HOME", str(vault.root))
    assert vault_data(D, "obsidian")["language"] == "en"  # no Language section
    learner = vault.root / "vault" / "_learner.md"
    learner.write_text("## Language\nja\n\n" + learner.read_text())
    assert vault_data(D, "obsidian")["language"] == "ja"


def test_concept_title_is_optional():
    assert concept_details({"title": " クロージャ "}, "")["title"] == "クロージャ"
    assert concept_details({}, "")["title"] is None and concept_details({"title": ""}, "")["title"] is None


def test_every_language_has_the_same_labels():
    import re
    tpl = (Path(__file__).resolve().parents[2] / "templates" / "dashboard.html").read_text()

    def keys(lang: str) -> list[str]:
        start = tpl.index(f"\n    {lang}: {{")
        block = tpl[start:tpl.index("\n    },", start)].split("{", 1)[1]
        block = re.sub(r"`[^`]*`", "``", block)  # drop string values, keep quoted keys
        block = re.sub(r'"[^"\n]*"(:?)', lambda m: m[0] if m[1] else '""', block)
        return re.findall(r'(?:^|[{,])\s*"?([\w-]+)"?:', block, re.M)

    en, ja = keys("en"), keys("ja")
    assert len(en) > 150 and len(en) == len(set(en))
    assert sorted(en) == sorted(ja)
