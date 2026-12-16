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
