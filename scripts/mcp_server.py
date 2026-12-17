#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=2.3,<3", "fsrs==6.3.2", "PyYAML==6.0.3"]
# ///
"""Cairn Learn MCP server over stdio: cairn.py's commands and the scripts as tools (spec §21.5).

Run: uv run scripts/mcp_server.py   (uv installs the dependencies listed above)
The learner's data folder is found as in cairn_common.data_home (CAIRN_HOME, else ~/CairnLearn).
"""
from __future__ import annotations

import functools
import subprocess
import sys
from pathlib import Path
from typing import Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

import cairn
from cairn_common import FrontmatterError, parse_date, today
from record_review import rebuild as rebuild_log

SCRIPTS = Path(__file__).resolve().parent
Rating = Literal[1, 2, 3, 4]

mcp = MCPServer(
    "cairn",
    instructions="Cairn Learn: save every change of learning state through these tools "
                 "(skills/learn/saving.md). `home` prints the learner's data folder and the system folder.",
)


def tool(fn):
    """Register fn; expected failures become tool errors the model can read and fix."""
    @functools.wraps(fn)
    def guarded(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (cairn.CairnError, FrontmatterError, ValueError, KeyError) as e:
            raise ToolError(str(e)) from e
    return mcp.tool()(guarded)


def _day(date: str | None):
    return parse_date(date) if date else today()


def _script(name: str, *args: str) -> str:
    """Run a read/report script with this interpreter; its output (errors included) is the answer."""
    r = subprocess.run([sys.executable, str(SCRIPTS / name), *args], capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


# ---------- reads and reports ----------

@tool
def home() -> str:
    """The learner's data folder (vault/, code/) and the system folder (skills/, templates/)."""
    return cairn.home()


@tool
def init() -> str:
    """Create the data folder if it does not exist yet."""
    return f"data folder: {cairn.init()}"


@tool
def backup(subject: str | None = None, skill: str | None = None, date: str | None = None) -> str:
    """Commit (and push, if it has a remote) the data folder when the learner made it a git repo;
    otherwise does nothing. Never fails the session: read any WARN to the learner."""
    return cairn.backup(subject, skill, _day(date))


@tool
def due(subject: str | None = None, summary: bool = False, limit: int | None = None,
        date: str | None = None) -> str:
    """Due concepts, most urgent first (one subject, or all active ones when subject is omitted).
    summary=True prints only counts per subject."""
    args = ["--subject", subject] if subject else ["--all"]
    args += ["--summary"] if summary else []
    args += ["--limit", str(limit)] if limit is not None else []
    return _script("due.py", *args, *(["--date", date] if date else []))


@tool
def render_roadmap(subject: str) -> str:
    """Sync the roadmap's checkboxes and status markers from the concept notes."""
    return _script("render_roadmap.py", subject)


@tool
def validate(subject: str | None = None) -> str:
    """Check the learner's files. Prints OK, or one ERROR line per problem to fix."""
    return _script("validate.py", *([subject] if subject else []))


@tool
def dashboard(open: bool = False, summary: bool = False) -> str:
    """Rebuild the progress dashboard and return its file:// URL; open=True opens it in a browser.
    summary=True writes nothing and returns plain-text progress lines instead (for a chat answer)."""
    return _script("dashboard.py", *(["--summary"] if summary else ["--open"] if open else []))


@tool
def concepts(subject: str, which: Literal["explain-back-pending", "last-failed"]) -> str:
    """Concepts in roadmap order: core ones waiting for an accepted explain-back, or ones whose
    latest review failed."""
    return "\n".join(cairn.find_concepts(subject, which)) or "none"


@tool
def projects(subject: str, status: Literal["active", "done", "dropped"] | None = None,
             milestone: str | None = None) -> str:
    """Project records, optionally filtered by status and milestone (e.g. "1.2")."""
    return "\n".join(cairn.find_projects(subject, status, milestone)) or "none"


@tool
def rebuild(subject: str, check: bool = False) -> str:
    """Recompute review fields from reviews.jsonl; check=True only reports differences."""
    changed = rebuild_log(cairn.subject_dir(subject), write=not check)
    return f"{len(changed)} concept(s) {'differ from the log' if check else 'rebuilt'}" + \
        (f": {', '.join(changed)}" if changed else "")


# ---------- concepts ----------

@tool
def record_review(subject: str, concept: str, rating: Rating, confidence: Rating | None = None,
                  explain_back: bool = False, skill: str | None = None, date: str | None = None) -> str:
    """Log one graded answer (rating 1-4) and reschedule the concept. Reports known_eligible."""
    return cairn.record_review(subject, concept, rating, _day(date), confidence, explain_back, skill)


@tool
def set_status(subject: str, concept: str, status: Literal["learning", "known", "tested-out"],
               date: str | None = None) -> str:
    """Change a concept's status; refuses moves back and `known` before it is eligible."""
    return cairn.set_status(subject, concept, status, _day(date))


@tool
def add_mistake(subject: str, concept: str, wrong: str, fix: str, confidence: Rating | None = None,
                date: str | None = None) -> str:
    """Add a dated line to "My mistakes": the learner's wrong answer verbatim and the correction."""
    return cairn.add_mistake(subject, concept, wrong, fix, confidence, _day(date))


@tool
def fix_mistake(subject: str, concept: str, match: str, date: str | None = None) -> str:
    """Mark the one open "My mistakes" line containing `match` as fixed."""
    return cairn.fix_mistake(subject, concept, match, _day(date))


@tool
def save_explanation(subject: str, concept: str, text: str) -> str:
    """Replace "My explanation" with the learner's own words, verbatim."""
    if not text.strip():
        raise cairn.CairnError("text is empty")
    return cairn.save_explanation(subject, concept, text)


# ---------- sessions and profile ----------

@tool
def write_session_log(subject: str, skill: str, agent: str, duration_min: int, text: str,
                      date: str | None = None) -> str:
    """Write sessions/DATE-SKILL.md. text holds the sections of templates/session-log.md from
    '## Summary' on."""
    return f"wrote {cairn.write_session_log(subject, skill, agent, duration_min, text, _day(date))}"


@tool
def update_profile(subject: str, stopped_at: str | None = None, start_with: str | None = None,
                   note: str | None = None, current_level: str | None = None,
                   scaffold: Literal["guided", "standard", "open"] | None = None,
                   projects: Literal["milestone", "stage", "off"] | None = None,
                   reentry_until: str | None = None, date: str | None = None) -> str:
    """Set last_session, and any of: the handoff lines, Current level, scaffold, projects,
    reentry_until (YYYY-MM-DD, or "none" to clear; returning extension)."""
    until = reentry_until if reentry_until in (None, "none") else _day(reentry_until)
    return cairn.update_profile(subject, _day(date), stopped_at, start_with, note, current_level,
                                scaffold, projects, until)


# ---------- roadmap ----------

@tool
def record_result(subject: str, milestone: str, score: int | None = None, date: str | None = None) -> str:
    """Write a passed milestone proof (permanent)."""
    return cairn.record_result(subject, milestone, _day(date), score)


@tool
def attempt(subject: str, exercise: str) -> str:
    """Commit code/<subject>/exercises/<exercise>/ as the next attempt and return the diff since the
    previous one. Does nothing (and says so) unless the data folder is a git repo."""
    return cairn.attempt(subject, exercise)


@tool
def set_subject_status(subject: str, status: str, until: str | None = None) -> str:
    """Set a subject active, paused (left out of reviews; until = planned end of a break) or
    archived (reviewed at double intervals)."""
    return cairn.set_subject_status(subject, status, _day(until) if until else None)


@tool
def extensions(subject: str, skill: str | None = None, date: str | None = None) -> str:
    """Extensions active for the subject (profile or trigger) and, with skill, the hook file to
    read and follow at the start of that skill."""
    return "\n".join(cairn.extensions(subject, skill, _day(date))) or "no active extensions"


@tool
def record_exam(subject: str, type: str, score: int, report: str, stage: int | None = None,
                core_incorrect: bool = False, date: str | None = None) -> str:
    """Write an exam report (type stage, final or retention; sections per templates/exam-report.md). A stage
    exam at or above the soft gate also writes the stage's permanent Exam: line; a final with
    core_incorrect never passes."""
    return cairn.record_exam(subject, type, score, report, _day(date), stage, core_incorrect)


@tool
def roadmap_change(subject: str, new_roadmap: str, note: str, apply: bool = False,
                   date: str | None = None) -> str:
    """Show the diff for a new roadmap.md; apply=True (after the learner approves) writes it with
    the version bumped and the changelog line `note`, and copies node depth, stage and milestone
    into the concept notes. Refuses dropped results, removed taught nodes, and nodes without a note."""
    return cairn.roadmap_change(subject, new_roadmap, note, _day(date), apply)


# ---------- projects ----------

@tool
def create_project(subject: str, id: str, kind: Literal["milestone", "stage", "capstone", "own"],
                   concepts: list[str], text: str, milestone: str | None = None,
                   stage: int | None = None, work: str | None = None, date: str | None = None) -> str:
    """Start a project. text holds '## Brief', '## Acceptance criteria' and (guided level) a
    '## Checklist' of '- [ ] step' lines. work: a folder in the data folder for code projects."""
    return f"wrote {cairn.create_project(subject, id, kind, concepts, text, _day(date), milestone, stage, work)}"


@tool
def update_project(subject: str, id: str, tick: str | None = None, log: str | None = None,
                   hints: int | None = None, drop: str | None = None, date: str | None = None) -> str:
    """Tick one checklist step, add a Log line, raise hints_max, or drop the project (with a reason)."""
    return cairn.update_project(subject, id, _day(date), tick, log, hints, drop)


@tool
def finish_project(subject: str, id: str, text: str, date: str | None = None) -> str:
    """Mark the project done. text holds '## Defence' and '## Result'."""
    return cairn.finish_project(subject, id, text, _day(date))


if __name__ == "__main__":
    mcp.run()
