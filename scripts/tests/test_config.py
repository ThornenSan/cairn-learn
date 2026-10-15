from __future__ import annotations

import pytest

from cairn_common import load_config


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("CAIRN_ROOT", str(tmp_path))
    (tmp_path / "config.default.yaml").write_text(
        "session:\n  default_minutes: 30\nmastery:\n  known_min_gap_days: 3\n"
        "difficulty:\n  target_success: [0.70, 0.85]\n")
    return tmp_path


def test_defaults_only(root):
    cfg = load_config()
    assert cfg["session"]["default_minutes"] == 30
    assert cfg["mastery"]["known_min_gap_days"] == 3


def test_override_is_deep_merged(root):
    (root / "config.yaml").write_text("mastery:\n  known_min_gap_days: 5\n")
    cfg = load_config()
    assert cfg["mastery"]["known_min_gap_days"] == 5
    assert cfg["session"]["default_minutes"] == 30  # untouched sibling section


def test_override_replaces_lists_whole(root):
    (root / "config.yaml").write_text("difficulty:\n  target_success: [0.6, 0.8]\n")
    assert load_config()["difficulty"]["target_success"] == [0.6, 0.8]


def test_empty_override_is_fine(root):
    (root / "config.yaml").write_text("")
    assert load_config()["session"]["default_minutes"] == 30


def test_non_mapping_override_is_rejected(root):
    (root / "config.yaml").write_text("- just a list\n")
    with pytest.raises(ValueError):
        load_config()


def test_record_review_uses_override(vault):
    (vault.root / "config.yaml").write_text("mastery:\n  known_min_gap_days: 5\n")
    path = vault.concept("rust-macros")
    vault.run("record_review.py", path, "--rating", "3", "--date", "2026-10-13")
    r = vault.run("record_review.py", path, "--rating", "3", "--date", "2026-10-16")
    assert "known_eligible=false" in r.stdout
