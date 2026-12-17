"""cairn.py: data folder, review log and the validated writes (spec §21.4, §21.5)."""
from __future__ import annotations

import datetime as dt
import json

import pytest

import cairn
import cairn_common
from cairn import CairnError
from cairn_common import read_note

D = dt.date(2026, 10, 13)


@pytest.fixture
def home(vault, monkeypatch):
    monkeypatch.setenv("CAIRN_HOME", str(vault.root))
    return vault


def ok(vault, *args, input=None):
    r = vault.run("cairn.py", *args, input=input)
    assert r.returncode == 0, r.stderr
    return r.stdout


def validate_ok(vault):
    r = vault.run("validate.py", "rust")
    assert r.returncode == 0, r.stdout


def fm(vault, cid):
    return read_note(vault.concept(cid))[0]


# ---------- data folder ----------

def test_names_from_tools_never_leave_the_data_folder(home):
    outside = home.root.parent / "outside.md"
    outside.write_text("keep me", encoding="utf-8")
    for bad in ("../outside", "..", ".hidden", "a/b", "a\\b", ""):
        with pytest.raises(ValueError):
            cairn.concept_path("rust", bad)
    with pytest.raises(ValueError):
        cairn.subject_dir("../vault")
    with pytest.raises(ValueError):
        cairn.project_path("rust", "../../../outside")
    with pytest.raises(ValueError):
        cairn.attempt("rust", "../../vault")
    ok(home, "update-profile", "rust", "--scaffold", "guided")
    with pytest.raises(CairnError, match="inside code/"):
        cairn.create_project("rust", "rust-cli", "stage", ["rust-variables"], "## Brief\nx\n", D, stage=1,
                             work="../elsewhere")
    with pytest.raises(CairnError, match="inside code/"):
        cairn.create_project("rust", "rust-cli", "stage", ["rust-variables"], "## Brief\nx\n", D, stage=1,
                             work=str(home.root.parent))
    roadmap = home.roadmap.read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        cairn.roadmap_change("rust", roadmap.replace("[[rust-macros]]", "[[../../../outside]]"), "test", D, True)
    assert outside.read_text(encoding="utf-8") == "keep me"


def test_data_home_resolution(tmp_path, monkeypatch):
    repo, default = tmp_path / "repo", tmp_path / "CairnLearn"
    repo.mkdir()
    monkeypatch.setattr(cairn_common, "CODE_ROOT", repo)
    monkeypatch.setattr(cairn_common, "DEFAULT_HOME", default)
    monkeypatch.delenv("CAIRN_HOME", raising=False)
    assert cairn_common.data_home() == default          # fresh install
    (repo / "vault").mkdir()
    assert cairn_common.data_home() == repo             # old layout, not migrated yet
    default.mkdir()
    assert cairn_common.data_home() == default          # migrated
    monkeypatch.setenv("CAIRN_HOME", str(tmp_path / "elsewhere"))
    assert cairn_common.data_home() == tmp_path / "elsewhere"


def test_migrate_copies_and_keeps_originals(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    (repo / "vault" / "subjects").mkdir(parents=True)
    (repo / "vault" / "_learner.md").write_text("me")
    (repo / "config.yaml").write_text("a: 1\n")
    monkeypatch.setattr(cairn, "CODE_ROOT", repo)
    dest = tmp_path / "home"
    assert cairn.migrate(dest) == ["vault", "config.yaml"]
    assert (dest / "vault" / "_learner.md").read_text() == "me"
    assert (repo / "vault" / "_learner.md").exists()
    with pytest.raises(CairnError, match="not empty"):
        cairn.migrate(dest)
    with pytest.raises(CairnError, match="inside the repo"):
        cairn.migrate(repo / "data")


def test_init_creates_the_data_folder(tmp_path, monkeypatch):
    monkeypatch.setenv("CAIRN_HOME", str(tmp_path / "h"))
    home = cairn.init()
    assert (home / "vault" / "subjects").is_dir() and (home / "code" / ".gitignore").is_file()
    assert json.loads((home / ".claude/settings.json").read_text()) == {
        "promptSuggestionEnabled": False, "permissions": {"allow": cairn.ALLOW}}
    assert json.loads((home / ".vscode/settings.json").read_text()) == {
        "claudeCode.promptSuggestions": False, "editor.inlineSuggest.enabled": False,
        "github.copilot.enable": {"*": False}, "github.copilot.nextEditSuggestions.enabled": False}


def test_init_keeps_the_learners_own_settings(tmp_path, monkeypatch):
    home = tmp_path / "h"
    monkeypatch.setenv("CAIRN_HOME", str(home))
    (home / ".claude").mkdir(parents=True)
    (home / ".claude/settings.json").write_text('{"enabledPlugins": {"cairn@x": true}, "promptSuggestionEnabled": true, '
                                                '"permissions": {"allow": ["Bash(ls)", "Edit(/vault/**)"], "deny": ["Bash(rm *)"]}}')
    (home / ".vscode").mkdir()
    (home / ".vscode/settings.json").write_text("{ // a comment makes this unparseable JSON\n}")
    cairn.init()
    assert json.loads((home / ".claude/settings.json").read_text()) == {
        "enabledPlugins": {"cairn@x": True}, "promptSuggestionEnabled": True,
        "permissions": {"allow": ["Bash(ls)", "Edit(/vault/**)"] + [r for r in cairn.ALLOW if r != "Edit(/vault/**)"],
                        "deny": ["Bash(rm *)"]}}  # own rules kept, missing ones added once
    assert "a comment" in (home / ".vscode/settings.json").read_text()  # left alone
    before = (home / ".claude/settings.json").read_text()
    cairn.init()
    assert (home / ".claude/settings.json").read_text() == before  # running init again changes nothing


# ---------- review log ----------

def test_log_replays_to_the_same_fields_and_repairs_hand_edits(home):
    for day, rating, extra in [(D, 3, []), (D + dt.timedelta(1), 1, []),
                               (D + dt.timedelta(3), 3, ["--explain-back"]), (D + dt.timedelta(7), 4, [])]:
        ok(home, "record-review", "rust", "rust-ownership", "--rating", rating,
           "--date", day.isoformat(), "--skill", "learn", *extra)
    log = home.subject / "reviews.jsonl"
    events = [json.loads(l) for l in log.read_text().splitlines()]
    assert [e["type"] for e in events] == ["snapshot", "review", "review", "review", "review"]
    assert events[1]["skill"] == "learn" and events[1]["status"] == "learning"
    good = fm(home, "rust-ownership")
    assert ok(home, "rebuild", "rust", "--check").startswith("0 concept(s)")
    validate_ok(home)

    log.write_text(log.read_text() * 2)  # a merge from two devices repeats lines
    assert ok(home, "rebuild", "rust", "--check").startswith("0 concept(s)")

    path = home.concept("rust-ownership")
    path.write_text(path.read_text().replace(f"next_review: {good['next_review']}", "next_review: 2030-01-01"))
    assert "differ from reviews.jsonl" in home.run("validate.py", "rust").stdout
    assert home.run("cairn.py", "rebuild", "rust", "--check").returncode == 1
    ok(home, "rebuild", "rust")
    assert fm(home, "rust-ownership") == good


def test_first_logged_review_snapshots_existing_state(home):
    ok(home, "record-review", "rust", "rust-variables", "--rating", "3", "--date", "2026-10-13")
    ok(home, "record-review", "rust", "rust-variables", "--rating", "1", "--date", "2026-10-20")
    before = fm(home, "rust-variables")
    assert before["needs_review"] is True  # tested-out + failed
    # an older history the log never saw, then logging starts on a second concept
    ok(home, "record-review", "rust", "rust-macros", "--rating", "2", "--date", "2026-10-21")
    assert ok(home, "rebuild", "rust", "--check").startswith("0 concept(s)")


def test_record_review_rejects_unknown_concept(home):
    r = home.run("cairn.py", "record-review", "rust", "rust-nope", "--rating", "3")
    assert r.returncode == 1 and "no concept note" in r.stderr


# ---------- concepts ----------

def test_set_status_rules(home):
    with pytest.raises(CairnError, match="not allowed"):
        cairn.set_status("rust", "rust-macros", "known", D)          # new -> known skips teaching
    with pytest.raises(CairnError, match="not allowed"):
        cairn.set_status("rust", "rust-variables", "learning", D)    # tested-out never reverts
    with pytest.raises(CairnError, match="not eligible"):
        cairn.set_status("rust", "rust-ownership", "known", D)
    assert "new -> learning" in cairn.set_status("rust", "rust-macros", "learning", D)
    assert fm(home, "rust-macros")["status"] == "learning"


def test_set_status_known_when_eligible(home):
    ok(home, "record-review", "rust", "rust-ownership", "--rating", "3", "--explain-back",
       "--date", "2026-10-13")
    ok(home, "record-review", "rust", "rust-ownership", "--rating", "3", "--date", "2026-10-16")
    assert "learning -> known" in ok(home, "set-status", "rust", "rust-ownership", "known",
                                     "--date", "2026-10-16")


def test_mistakes_added_capped_and_fixed(home):
    for n in range(4):
        cairn.add_mistake("rust", "rust-macros", f"wrong {n}", f"right {n}", 3, D)
    cairn.fix_mistake("rust", "rust-macros", "wrong 1", D)
    cairn.add_mistake("rust", "rust-macros", "wrong 4", "right 4", None, D)
    cairn.add_mistake("rust", "rust-macros", "wrong 5", "right 5", 2, D)
    body = read_note(home.concept("rust-macros"))[1]
    lines = cairn.bullets(cairn.get_section(body, "My mistakes"))
    assert len(lines) == 5 and not any("wrong 1" in l for l in lines)  # the fixed one went first
    assert lines[-1] == '- 2026-10-13: "wrong 5" → right 5 (conf 2)'
    assert body.index("## Common misconceptions") < body.index("## My mistakes") < body.index("## Exercises")
    with pytest.raises(CairnError, match="matches 5"):
        cairn.fix_mistake("rust", "rust-macros", "wrong", D)
    validate_ok(home)


def test_save_explanation_verbatim(home):
    text = "Each value has one owner.\n\nWhen it moves, the old name is dead.\n"
    ok(home, "save-explanation", "rust", "rust-ownership", input=text)
    body = read_note(home.concept("rust-ownership"))[1]
    assert cairn.get_section(body, "My explanation") == text.strip("\n")
    assert "## Key ideas\n- Idea about rust-ownership" in body
    assert home.run("cairn.py", "save-explanation", "rust", "rust-ownership", input=" \n").returncode == 1


# ---------- sessions and profile ----------

def test_session_logs_and_profile(home):
    log = "## Summary\nReviewed ownership.\n\n## Reviews\nrust-ownership → correct → 3\n"
    first = ok(home, "write-session-log", "rust", "--skill", "review", "--agent", "codex",
               "--duration", "12", "--date", "2026-10-14", input=log)
    second = ok(home, "write-session-log", "rust", "--skill", "review", "--agent", "codex",
                "--duration", "5", "--date", "2026-10-14", input=log)
    assert first.strip().endswith("2026-10-14-review.md") and second.strip().endswith("2026-10-14-review-2.md")
    assert home.run("cairn.py", "write-session-log", "rust", "--skill", "review", "--agent", "x",
                    "--duration", "5", input="no summary\n").returncode == 1

    ok(home, "update-profile", "rust", "--date", "2026-10-14", "--stopped-at", "borrowing (half)",
       "--note", "Go analogies help", "--current-level", "Solid: syntax\nShaky: borrowing")
    pfm, body = read_note(home.subject / "_profile.md")
    assert pfm["last_session"] == dt.date(2026, 10, 14)
    handoff = cairn.get_section(body, "Next session (handoff)")
    assert handoff == ("Stopped at: borrowing (half)\nStart with: probe ownership intuitions\n"
                       "Note: Go analogies help")
    assert cairn.get_section(body, "Current level") == "Solid: syntax\nShaky: borrowing"
    validate_ok(home)


# ---------- roadmap ----------

def test_record_result_is_permanent(home):
    assert "passed 2026-10-20 (85%)" in ok(home, "record-result", "rust", "1.1", "--score", "85",
                                           "--date", "2026-10-20")
    assert "Proof: quiz · Result: passed 2026-10-20 (85%)" in home.roadmap.read_text()
    r = home.run("cairn.py", "record-result", "rust", "1.1")
    assert r.returncode == 1 and "already has a result" in r.stderr
    validate_ok(home)


def test_roadmap_change_preview_apply_and_result_guard(home):
    ok(home, "record-result", "rust", "1.1", "--date", "2026-10-20")
    old = home.roadmap.read_text()
    new = old.replace("Proof: teach-back · Result: —", "Proof: teach-back · Result: —\nProject idea: a macro-based logger")
    preview = ok(home, "roadmap-change", "rust", "--note", "project idea for 1.2",
                 "--date", "2026-10-21", input=new)
    assert "+version: 2" in preview and "not applied" in preview and home.roadmap.read_text() == old

    ok(home, "roadmap-change", "rust", "--note", "project idea for 1.2", "--apply",
       "--date", "2026-10-21", input=new)
    text = home.roadmap.read_text()
    assert "version: 2" in text and "Project idea: a macro-based logger" in text
    assert "## Changelog\n- v2 2026-10-21: project idea for 1.2\n- v1 2026-10-13" in text
    validate_ok(home)

    dropped = text.replace("Result: passed 2026-10-20", "Result: —")
    r = home.run("cairn.py", "roadmap-change", "rust", "--note", "oops", "--apply", input=dropped)
    assert r.returncode == 1 and "results are permanent" in r.stderr


def test_roadmap_change_syncs_notes_and_keeps_progress(home):
    old = home.roadmap.read_text()
    # move rust-ownership to 1.2 as working, add a prerequisite, remove untaught rust-macros
    new = (old.replace("- [ ] [[rust-ownership]] · core · learning\n", "")
              .replace("- [ ] [[rust-macros]] · optional · new · resource: [The Book ch. 19]"
                       "(https://doc.rust-lang.org/book/ch19-06-macros.html)",
                       "- [ ] [[rust-ownership]] · working · learning\n- [ ] [[rust-stack]] · core · new"))
    r = home.run("cairn.py", "roadmap-change", "rust", "--note", "x", "--apply", input=new)
    assert r.returncode == 1 and "rust-stack" in r.stderr and home.roadmap.read_text() == old

    home.write_concept("rust-stack", milestone="1.2-extras")
    preview = ok(home, "roadmap-change", "rust", "--note", "x", input=new)
    assert "concept note rust-ownership: depth → working, milestone → 1.2-extras" in preview
    assert "concept note rust-macros: note deleted" in preview and home.concept("rust-macros").exists()

    ok(home, "roadmap-change", "rust", "--note", "reshape 1.2", "--apply", input=new)
    assert (fm(home, "rust-ownership")["depth"], fm(home, "rust-ownership")["milestone"]) == ("working", "1.2-extras")
    assert fm(home, "rust-ownership")["stage"] == "1-foundations"  # same number: assess's slug kept
    assert not home.concept("rust-macros").exists()
    validate_ok(home)

    gone = home.roadmap.read_text().replace("- [ ] [[rust-ownership]] · working · learning\n", "")
    r = home.run("cairn.py", "roadmap-change", "rust", "--note", "x", "--apply", input=gone)
    assert r.returncode == 1 and "rust-ownership (learning)" in r.stderr


REPORT = """## Results by concept
- [[rust-variables]]: correct: solid

## Strengths
- clear examples

## Weak areas
- moves vs copies

## Compared to previous exams
First exam.

## Actions taken
- rust-ownership flagged needs_review
"""


def test_record_exam_stage_line_only_at_the_gate_and_once(home):
    out = ok(home, "record-exam", "rust", "--type", "stage", "--stage", "1", "--score", "65",
             "--date", "2026-11-01", input=REPORT)
    assert "below the bar" in out and "Exam: —" in home.roadmap.read_text()
    ok(home, "record-exam", "rust", "--type", "stage", "--stage", "1", "--score", "84",
       "--date", "2026-11-08", input=REPORT)
    assert "Exam: passed 2026-11-08 (84%)" in home.roadmap.read_text()
    ok(home, "record-exam", "rust", "--type", "stage", "--stage", "1", "--score", "90",
       "--date", "2026-11-08", input=REPORT)  # a retake keeps the first pass, adds a report
    assert "Exam: passed 2026-11-08 (84%)" in home.roadmap.read_text()
    exams = sorted(p.name for p in (home.subject / "exams").glob("*.md"))
    assert exams == ["2026-11-01-stage-1.md", "2026-11-08-stage-1-2.md", "2026-11-08-stage-1.md"]
    assert read_note(home.subject / "exams" / "2026-11-01-stage-1.md")[0]["passed"] is False
    validate_ok(home)


def test_record_exam_refuses_bad_input_and_final_core_rule(home):
    for args, text, msg in [(["--type", "stage", "--score", "80"], REPORT, "needs --stage"),
                            (["--type", "final", "--score", "80"], "## Strengths\nx\n", "sections"),
                            (["--type", "stage", "--stage", "9", "--score", "80"], REPORT, "no '## Stage 9:'")]:
        r = home.run("cairn.py", "record-exam", "rust", *args, input=text)
        assert r.returncode == 1 and msg in r.stderr, r.stderr
    ok(home, "record-exam", "rust", "--type", "final", "--score", "92", "--core-incorrect",
       "--date", "2026-12-01", input=REPORT)
    assert read_note(home.subject / "exams" / "2026-12-01-final.md")[0]["passed"] is False
    validate_ok(home)


# ---------- projects ----------

BRIEF = """## Brief
A CLI that counts words.

## Acceptance criteria
- `cargo test` passes

## Checklist
- [ ] parse arguments
- [ ] count words
"""


def test_project_lifecycle(home):
    args = ["create-project", "rust", "rust-word-count", "--kind", "milestone", "--milestone", "1.1",
            "--concepts", "rust-variables,rust-ownership", "--work", "code/rust/projects/rust-word-count/",
            "--date", "2026-10-20"]
    r = home.run("cairn.py", *args, input=BRIEF)
    assert r.returncode == 1 and "no scaffold" in r.stderr
    ok(home, "update-profile", "rust", "--scaffold", "guided", "--projects", "milestone")
    ok(home, *args, input=BRIEF)
    pfm = read_note(home.subject / "projects" / "rust-word-count.md")[0]
    assert pfm["scaffold"] == "guided" and pfm["milestone"] == "1.1" and pfm["status"] == "active"
    assert (home.root / "code/rust/projects/rust-word-count").is_dir()
    validate_ok(home)

    other = home.run("cairn.py", "create-project", "rust", "rust-other", "--kind", "own",
                     "--concepts", "rust-variables", input=BRIEF)
    assert other.returncode == 1 and "still active" in other.stderr

    ok(home, "update-project", "rust", "rust-word-count", "--tick", "parse", "--log",
       "argument parsing done, hint level 2", "--hints", "2", "--date", "2026-10-21")
    r = home.run("cairn.py", "update-project", "rust", "rust-word-count", "--tick", "parse")
    assert r.returncode == 1 and "matches 0" in r.stderr
    ok(home, "finish-project", "rust", "rust-word-count", "--date", "2026-10-22",
       input="## Defence\nQ: why a Vec? A: \"growable\" — correct\n\n## Result\nDone. guided → standard\n")
    pfm, body = read_note(home.subject / "projects" / "rust-word-count.md")
    assert (pfm["status"], pfm["finished"], pfm["hints_max"]) == ("done", dt.date(2026, 10, 22), 2)
    assert "- [x] parse arguments" in body and "- 2026-10-21: argument parsing done" in body
    validate_ok(home)
    r = home.run("cairn.py", "finish-project", "rust", "rust-word-count", input="## Defence\nx\n## Result\ny\n")
    assert r.returncode == 1 and "not active" in r.stderr
    ok(home, "update-project", "rust", "rust-word-count", "--tick", "count", "--log", "finished, defence passed")
    r = home.run("cairn.py", "update-project", "rust", "rust-word-count", "--drop", "bored")
    assert r.returncode == 1 and "not active" in r.stderr
    validate_ok(home)


# ---------- find ----------

def test_find_commands(home):
    assert ok(home, "home").splitlines() == [f"data={home.root}", f"system={cairn.CODE_ROOT}"]
    assert "id=rust-ownership" in ok(home, "concepts", "rust", "--explain-back-pending")
    assert ok(home, "concepts", "rust", "--last-failed").strip() == "none"
    ok(home, "record-review", "rust", "rust-variables", "--rating", "1", "--date", "2026-10-13")
    assert ok(home, "concepts", "rust", "--last-failed").startswith("id=rust-variables status=tested-out")
    ok(home, "update-profile", "rust", "--scaffold", "guided")
    ok(home, "create-project", "rust", "rust-p", "--kind", "milestone", "--milestone", "1.1",
       "--concepts", "rust-variables", input=BRIEF)
    out = ok(home, "projects", "rust", "--status", "active", "--milestone", "1.1")
    assert out.startswith("id=rust-p status=active") and str(home.subject / "projects" / "rust-p.md") in out
    assert ok(home, "projects", "rust", "--status", "done").strip() == "none"


# ---------- backup ----------

def git(cwd, *args):
    import subprocess
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True).stdout


def make_repo(root):
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.com")


def test_backup_is_off_without_a_repo(home):
    assert cairn.backup("rust", "learn", D).startswith("backup: off (")


def test_backup_is_off_while_data_is_in_the_system_repo(home, monkeypatch):
    monkeypatch.setattr(cairn, "CODE_ROOT", home.root)
    assert "inside the system repo" in cairn.backup(None, None, D)


def test_backup_commits_locally_then_has_nothing_new(home):
    make_repo(home.root)
    (home.root / "vault" / "dashboard.html").write_text("generated")
    (home.root / "vault" / ".gitignore").write_text("dashboard.html\n")
    assert "no remote" in cairn.backup("rust", "learn", D)
    assert git(home.root, "log", "--format=%s").strip() == "2026-10-13 learn (rust)"
    assert "vault/dashboard.html" not in git(home.root, "ls-files")
    assert cairn.backup("rust", "learn", D) == "backup: nothing new"


def test_backup_pushes_and_sets_upstream(home, tmp_path):
    remote = tmp_path / "remote.git"
    git(tmp_path, "init", "-q", "--bare", str(remote))
    make_repo(home.root)
    git(home.root, "remote", "add", "origin", str(remote))
    assert "committed and pushed" in ok(home, "backup", "rust", "--skill", "review", "--date", "2026-10-13")
    home.write_concept("rust-new")
    assert "committed and pushed" in cairn.backup("rust", "review", D)  # second push uses the upstream
    assert git(remote, "log", "--format=%s", "main").splitlines() == ["2026-10-13 review (rust)"] * 2


def test_attempt_commits_the_folder_and_diffs_attempts(home):
    ex = home.root / "code" / "rust" / "exercises" / "own-01"
    ex.mkdir(parents=True)
    (ex / "main.rs").write_text("fn main() {}\n")
    assert cairn.attempt("rust", "own-01").startswith("attempt: not kept (")
    make_repo(home.root)
    cairn.backup("rust", "learn", D)  # the starter code, committed at a wrap-up
    (ex / "main.rs").write_text("fn main() { let s = 1; }\n")
    (home.root / "vault" / "note.md").write_text("not part of the attempt")
    first = cairn.attempt("rust", "own-01")
    assert first.startswith("attempt: committed 'attempt: own-01 #1' (since the folder's last commit)")
    assert "+fn main() { let s = 1; }" in first
    assert "vault/note.md" in git(home.root, "status", "--porcelain")  # only the exercise went in
    (ex / "main.rs").write_text("fn main() { let s = 2; }\n")
    second = cairn.attempt("rust", "own-01")
    assert "'attempt: own-01 #2' (since attempt #1)" in second and "-fn main() { let s = 1; }" in second
    assert cairn.attempt("rust", "own-01").startswith("attempt: nothing changed")
    with pytest.raises(CairnError, match="no exercise folder"):
        cairn.attempt("rust", "missing")


def test_set_subject_status(home):
    assert ok(home, "set-subject-status", "rust", "archived").strip() == "rust: active -> archived"
    assert read_note(home.subject / "_profile.md")[0]["status"] == "archived"
    validate_ok(home)
    assert home.run("cairn.py", "set-subject-status", "rust", "done").returncode == 2


def test_extensions_returning_trigger_and_hooks(home):
    # profile last_session 2026-10-13; gap_days 28
    assert ok(home, "extensions", "rust", "--date", "2026-11-09").strip() == "no active extensions"
    out = ok(home, "extensions", "rust", "--skill", "learn", "--date", "2026-11-10")
    assert out.startswith("name=returning reason=gap-28-days hook=") and out.strip().endswith("extensions/returning/learn.md")
    assert ok(home, "extensions", "rust", "--skill", "project", "--date", "2026-11-10").strip() == "no active extensions"
    ok(home, "set-subject-status", "rust", "paused", "--until", "2026-12-01")
    assert read_note(home.subject / "_profile.md")[0]["paused_until"] == D.replace(month=12, day=1)
    assert "reason=paused" in ok(home, "extensions", "rust", "--date", "2026-10-14")
    ok(home, "set-subject-status", "rust", "active")
    assert "paused_until" not in read_note(home.subject / "_profile.md")[0]
    ok(home, "update-profile", "rust", "--reentry-until", "2026-10-27", "--date", "2026-10-13")
    assert "reason=reentry" in ok(home, "extensions", "rust", "--date", "2026-10-20")
    validate_ok(home)
    ok(home, "update-profile", "rust", "--reentry-until", "none", "--date", "2026-10-13")
    assert "reentry_until" not in read_note(home.subject / "_profile.md")[0]
    r = home.run("cairn.py", "set-subject-status", "rust", "archived", "--until", "2026-12-01")
    assert r.returncode == 1 and "paused only" in r.stderr


def test_unknown_extension_is_refused_and_flagged(home):
    p = home.subject / "_profile.md"
    p.write_text(p.read_text().replace("extensions: []", "extensions: [nope]"))
    r = home.run("cairn.py", "extensions", "rust")
    assert r.returncode == 1 and "unknown extension 'nope'" in r.stderr
    r = home.run("validate.py", "rust")
    assert r.returncode == 1 and "unknown extension 'nope'" in r.stdout


def test_retention_exam_report(home):
    out = ok(home, "record-exam", "rust", "--type", "retention", "--score", "75", "--date", "2026-11-20", input=REPORT)
    assert "2026-11-20-retention.md" in out and "Exam: —" in home.roadmap.read_text()
    validate_ok(home)


def test_failed_push_keeps_the_commit_and_warns(home, tmp_path):
    make_repo(home.root)
    git(home.root, "remote", "add", "origin", str(tmp_path / "missing.git"))
    out = cairn.backup(None, None, D)
    assert "WARN push failed" in out and "next backup" in out
    assert git(home.root, "log", "--format=%s").strip() == "2026-10-13 session"
