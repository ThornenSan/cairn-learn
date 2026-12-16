"""cairn.py: data folder, review log and the validated writes (spec §21.4, §21.5)."""
from __future__ import annotations

import datetime as dt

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


def ok(vault, *args):
    r = vault.run("cairn.py", *args)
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
