#!/usr/bin/env python3
"""Build the learner's progress dashboard: one self-contained vault/dashboard.html.

Usage: dashboard.py [--open] [--date YYYY-MM-DD]

Reads every active subject (profile, roadmap, concept frontmatter, "My mistakes", session log
filenames), puts the result as JSON into templates/dashboard.html, writes vault/dashboard.html
and prints its file:// URL. --open also opens it in the default browser.
Spec: docs/superpowers/specs/2026-12-01-dashboard-design.md
"""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

from render_roadmap import NODE_RE

STAGE_RE = re.compile(r"^## Stage (\d+): (.+)$")
MILESTONE_RE = re.compile(r"^### Milestone ([\d.]+): (.+)$")
PROOF_RE = re.compile(r"^Proof: (.+?) · Result: (.+)$")
SESSION_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-.+\.md$")


def parse_roadmap(text: str) -> list[dict]:
    """Stages → milestones → nodes, in file order. Text outside a stage is ignored."""
    stages: list[dict] = []
    stage = milestone = None
    for line in text.splitlines():
        if m := STAGE_RE.match(line):
            stage = {"n": int(m[1]), "title": m[2].strip(), "milestones": []}
            stages.append(stage)
            milestone = None
        elif line.startswith("## "):  # any other level-2 heading (e.g. "## Changelog") ends a stage
            stage = milestone = None
        elif stage and (m := MILESTONE_RE.match(line)):
            milestone = {"id": m[1], "title": m[2].strip(), "proof": "", "result": "", "nodes": []}
            stage["milestones"].append(milestone)
        elif milestone and (m := PROOF_RE.match(line)):
            milestone["proof"], milestone["result"] = m[1].strip(), m[2].strip()
        elif milestone and (m := NODE_RE.match(line)):
            milestone["nodes"].append({"id": m["id"].strip(), "depth": m["depth"].strip()})
    return stages


def section(body: str, heading: str) -> list[str]:
    """Lines of a '## heading' section, up to the next '## ' heading."""
    lines, inside = [], False
    for line in body.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip() == heading
            continue
        if inside:
            lines.append(line)
    return lines


def parse_mistakes(body: str) -> tuple[list[str], int]:
    """(open "My mistakes" lines, newest first; number of lines marked fixed)."""
    items = [l[2:].strip() for l in section(body, "My mistakes") if l.startswith("- ")]
    open_items = [i for i in items if "· fixed" not in i]
    open_items.sort(key=lambda i: i[:10], reverse=True)  # stable: same-day lines keep file order
    return open_items, len(items) - len(open_items)


def _field(lines: list[str], name: str) -> str:
    for line in lines:
        if line.startswith(f"{name}:"):
            return line.split(":", 1)[1].split(" #", 1)[0].strip()
    return ""


def profile_fields(body: str) -> dict:
    return {"goal": _field(section(body, "Goal"), "target"),
            "start_with": _field(section(body, "Next session (handoff)"), "Start with")}


def session_days(subject_dirs: list[Path]) -> dict[dt.date, int]:
    days: dict[dt.date, int] = {}
    for subject_dir in subject_dirs:
        sessions = subject_dir / "sessions"
        if not sessions.is_dir():
            continue
        for path in sessions.iterdir():
            if m := SESSION_RE.match(path.name):
                day = dt.date.fromisoformat(m[1])
                days[day] = days.get(day, 0) + 1
    return days


def streaks(days: dict[dt.date, int], day: dt.date) -> tuple[int, int]:
    """(current streak ending today or yesterday, longest streak), in days."""
    one = dt.timedelta(days=1)
    end = day if day in days else day - one
    current = 0
    while end in days:
        current, end = current + 1, end - one
    longest = run = 0
    prev = None
    for d in sorted(days):
        run = run + 1 if prev is not None and d - prev == one else 1
        longest, prev = max(longest, run), d
    return current, longest
