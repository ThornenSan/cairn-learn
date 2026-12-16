"""Fixtures: a small, valid vault in a temp dir, and helpers to run the scripts against it."""
from __future__ import annotations

import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent

LEARNER = """\
## Study time
~5 hours/week, sessions of 20–45 min

## Answer modes
Explanations by voice; code in editor

## Background
Software engineer: Go, Python.

## What works for me
Analogies to Go.
"""

PROFILE = """\
---
subject: rust
status: active
last_session: 2026-10-13
extensions: []
---
## Goal
type: build                  # build | fundamentals | mastery
target: Build CLI tools in Rust
depth: working
deadline:
done_when: Capstone CLI works and I can explain its design
why: Faster tooling at work

## Practice types
code exercises, explain-back

## Current level
Solid: syntax
Shaky: ownership
Not started: async

## Next session (handoff)
Stopped at: start of [[rust-ownership]]
Start with: probe ownership intuitions
Note: Go analogies work well
"""

ROADMAP = """\
---
subject: rust
version: 1
based_on: https://roadmap.sh/rust
---
# Rust roadmap

## Stage 1: Foundations
Exam: —

### Milestone 1.1: Basics
Proof: quiz · Result: —
- [x] [[rust-variables]] · core · tested-out
- [ ] [[rust-ownership]] · core · learning

### Milestone 1.2: Extras
Proof: teach-back · Result: —
- [ ] [[rust-macros]] · optional · new · resource: [The Book ch. 19](https://doc.rust-lang.org/book/ch19-06-macros.html)

## Changelog
- v1 2026-10-13: initial roadmap approved
"""

SESSION = """\
---
date: 2026-10-13
subject: rust
skill: assess
agent: claude-code
duration_min: 30
---
## Summary
Assessed Rust; see [[roadmap]].
"""


def concept_text(cid: str, depth: str = "core", status: str = "new", **overrides) -> str:
    fields = {
        "id": cid, "subject": "rust", "stage": "1-foundations", "milestone": "1.1-basics",
        "depth": depth, "status": status, "confidence": None, "needs_review": False,
        "last_reviewed": None, "next_review": None, "pass_streak_start": None,
        "explain_back_passed": None, "fsrs": {}, "sources": [],
    }
    fields.update(overrides)
    import yaml
    fm = yaml.safe_dump(fields, sort_keys=False, default_flow_style=False)
    body = textwrap.dedent(f"""\
        ## My explanation

        ## Key ideas
        - Idea about {cid}

        ## Common misconceptions
        - A misconception

        ## Exercises

        ## Corrections
        """)
    return f"---\n{fm}---\n{body}"


class Vault:
    def __init__(self, root: Path):
        self.root = root
        self.subject = root / "vault" / "subjects" / "rust"

    def concept(self, cid: str) -> Path:
        return self.subject / "concepts" / f"{cid}.md"

    def write_concept(self, cid: str, **kw) -> Path:
        path = self.concept(cid)
        path.write_text(concept_text(cid, **kw), encoding="utf-8")
        return path

    @property
    def roadmap(self) -> Path:
        return self.subject / "roadmap.md"

    def run(self, script: str, *args: str, input: str | None = None) -> subprocess.CompletedProcess:
        env = {**os.environ, "CAIRN_HOME": str(self.root)}
        return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                              capture_output=True, text=True, env=env, input=input)


@pytest.fixture(autouse=True)
def _no_real_data(tmp_path, monkeypatch):
    """Code run in-process never falls back to the learner's ~/CairnLearn; tests that need data set
    CAIRN_HOME to their own vault."""
    monkeypatch.setenv("CAIRN_HOME", str(tmp_path / "no-data-folder"))


@pytest.fixture
def vault(tmp_path: Path) -> Vault:
    v = Vault(tmp_path)
    (tmp_path / "vault").mkdir()
    (tmp_path / "vault" / "_learner.md").write_text(LEARNER, encoding="utf-8")
    for sub in ("concepts", "sessions"):
        (v.subject / sub).mkdir(parents=True)
    (v.subject / "_profile.md").write_text(PROFILE, encoding="utf-8")
    v.roadmap.write_text(ROADMAP, encoding="utf-8")
    (v.subject / "sessions" / "2026-10-13-assess.md").write_text(SESSION, encoding="utf-8")
    v.write_concept("rust-variables", status="tested-out")
    v.write_concept("rust-ownership", status="learning")
    v.write_concept("rust-macros", depth="optional")
    return v
