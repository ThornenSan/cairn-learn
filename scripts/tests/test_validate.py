from __future__ import annotations

import datetime as dt

import pytest

from conftest import concept_text


def validate(vault, *args):
    return vault.run("validate.py", *args)


def assert_error(vault, fragment: str):
    r = validate(vault)
    assert r.returncode == 1, r.stdout
    assert fragment in r.stdout, r.stdout


def test_clean_vault_is_ok(vault):
    r = validate(vault)
    assert r.returncode == 0, r.stdout
    assert r.stdout.strip() == "OK"
    assert validate(vault, "rust").returncode == 0


def test_unknown_subject(vault):
    r = validate(vault, "go")
    assert r.returncode == 1


def test_missing_concept_note(vault):
    vault.concept("rust-macros").unlink()
    assert_error(vault, "node rust-macros has no concept note")


def test_orphan_concept_note(vault):
    vault.write_concept("rust-traits")
    assert_error(vault, "rust-traits.md: concept is not on the roadmap")


def test_marker_mismatch(vault):
    vault.write_concept("rust-ownership", status="known")
    assert_error(vault, "stale marker for rust-ownership")


def test_depth_mismatch(vault):
    vault.write_concept("rust-ownership", depth="working", status="learning")
    assert_error(vault, "depth 'core' differs from concept note 'working'")


@pytest.mark.parametrize("override,fragment", [
    ({"status": "mastered"}, "status must be one of"),
    ({"depth": "deep"}, "depth must be one of"),
    ({"confidence": 5}, "confidence must be 1-4"),
    ({"needs_review": "no"}, "needs_review must be true or false"),
    ({"next_review": "soon"}, "next_review must be a YYYY-MM-DD date"),
    ({"pass_streak_start": "x"}, "pass_streak_start must be a YYYY-MM-DD date"),
    ({"subject": "go"}, "does not match folder"),
])
def test_bad_concept_values(vault, override, fragment):
    status = override.pop("status", "learning")
    vault.write_concept("rust-ownership", status=status, **override)
    assert_error(vault, fragment)


def test_missing_concept_key(vault):
    path = vault.concept("rust-ownership")
    path.write_text(path.read_text().replace("explain_back_passed: null\n", ""))
    assert_error(vault, "missing key 'explain_back_passed'")


def test_duplicate_id_across_subjects(vault):
    other = vault.root / "vault" / "subjects" / "algo" / "concepts"
    other.mkdir(parents=True)
    (other / "rust-ownership.md").write_text(concept_text("rust-ownership"))
    assert_error(vault, "duplicate concept id 'rust-ownership'")


def test_broken_wikilink(vault):
    profile = vault.subject / "_profile.md"
    profile.write_text(profile.read_text().replace("[[rust-ownership]]", "[[rust-ownrship]]"))
    assert_error(vault, "broken wikilink [[rust-ownrship]]")


def test_wikilink_alias_heading_and_code_are_handled(vault):
    profile = vault.subject / "_profile.md"
    profile.write_text(profile.read_text() +
                       "See [[rust-ownership|ownership]] and [[roadmap#Changelog]].\n"
                       "```\nlet x = [[1, 2]];\n```\n")
    assert validate(vault).returncode == 0


@pytest.mark.parametrize("name", ["2026-10-13.md", "13-10-2026-learn.md", "2026-10-13-chat.md"])
def test_bad_session_log_name(vault, name):
    (vault.subject / "sessions" / "2026-10-13-assess.md").rename(vault.subject / "sessions" / name)
    assert_error(vault, "session log name must be")


def test_session_log_missing_agent(vault):
    log = vault.subject / "sessions" / "2026-10-13-assess.md"
    log.write_text(log.read_text().replace("agent: claude-code\n", ""))
    assert_error(vault, "agent must be set")


def test_numbered_session_log_is_ok(vault):
    log = vault.subject / "sessions" / "2026-10-13-assess.md"
    text = log.read_text().replace("skill: assess", "skill: learn")
    (vault.subject / "sessions" / "2026-10-13-learn-2.md").write_text(text)
    assert validate(vault).returncode == 0


def test_malformed_fsrs(vault):
    vault.write_concept("rust-ownership", status="learning", fsrs={"state": 2},
                        last_reviewed=dt.date(2026, 10, 13), next_review=dt.date(2026, 10, 16))
    assert_error(vault, "fsrs is not valid FSRS card state")


def test_valid_fsrs_after_review_passes(vault):
    r = vault.run("record_review.py", vault.concept("rust-ownership"), "--rating", "3")
    assert r.returncode == 0, r.stderr
    assert validate(vault).returncode == 0, validate(vault).stdout


def test_profile_checks(vault):
    profile = vault.subject / "_profile.md"
    profile.write_text(profile.read_text()
                       .replace("type: build", "type: hobby")
                       .replace("## Current level", "## Level"))
    r = validate(vault)
    assert "Goal type must be one of" in r.stdout
    assert "missing section '## Current level'" in r.stdout


def test_malformed_node_line(vault):
    text = vault.roadmap.read_text().replace(
        "- [ ] [[rust-ownership]] · core · learning", "- [ ] [[rust-ownership]] core learning")
    vault.roadmap.write_text(text)
    assert_error(vault, "malformed node line")


def test_unfilled_placeholder(vault):
    profile = vault.subject / "_profile.md"
    profile.write_text(profile.read_text().replace("Faster tooling at work", "{{why}}"))
    assert_error(vault, "unfilled template placeholder {{why}}")


def test_missing_learner_file(vault):
    (vault.root / "vault" / "_learner.md").unlink()
    assert_error(vault, "missing learner file")


def test_yaml_aliases_in_frontmatter(vault):
    path = vault.concept("rust-ownership")
    path.write_text(path.read_text()
                    .replace("last_reviewed: null", "last_reviewed: &id001 2026-10-13")
                    .replace("pass_streak_start: null", "pass_streak_start: *id001"))
    assert_error(vault, "YAML anchors/aliases")


def test_empty_values_must_be_written_as_null(vault):
    path = vault.concept("rust-ownership")
    path.write_text(path.read_text().replace("next_review: null", "next_review:"))
    assert_error(vault, "next_review is empty; write null explicitly")


def test_warm_up_scan_skips_empty_and_null_dates(vault):
    # Runs the learn skill's own warm-up command, so the test can't drift from the skill.
    import re
    import subprocess
    from conftest import REPO
    skill = (REPO / "skills" / "learn" / "SKILL.md").read_text()
    cmd = next(c for c in re.findall(r"`([^`]+)`", skill) if c.startswith("grep -H '^next_review:'"))
    cmd = (cmd.replace("<s>", "rust").replace('"$(date +%F)"', "2026-10-20")
              .replace("<review.cap_per_session from config>", "20"))
    vault.write_concept("rust-ownership", status="learning", next_review=None)
    path = vault.concept("rust-macros")
    path.write_text(path.read_text().replace("next_review: null", "next_review:"))
    vault.write_concept("rust-variables", status="tested-out",
                        last_reviewed=dt.date(2026, 10, 1), next_review=dt.date(2026, 10, 10))
    out = subprocess.run(cmd, shell=True, cwd=vault.root, capture_output=True, text=True).stdout
    assert out.split() == ["vault/subjects/rust/concepts/rust-variables.md"]


@pytest.mark.parametrize("result", ["passed 2026-10-24 (85%)", "passed 2026-10-24"])
def test_passed_result_lines_are_ok(vault, result):
    text = vault.roadmap.read_text().replace("Proof: quiz · Result: —", f"Proof: quiz · Result: {result}")
    vault.roadmap.write_text(text)
    assert validate(vault).returncode == 0, validate(vault).stdout


@pytest.mark.parametrize("bad", ["Proof: quiz · Result: passed", "Proof: quiz · Result: done 2026-10-24",
                                 "Proof: exam · Result: —", "Result: —"])
def test_malformed_proof_lines(vault, bad):
    vault.roadmap.write_text(vault.roadmap.read_text().replace("Proof: quiz · Result: —", bad))
    assert_error(vault, "needs a next line like")
