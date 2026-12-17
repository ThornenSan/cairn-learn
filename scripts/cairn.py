#!/usr/bin/env python3
"""Cairn Learn state changes: every write a skill makes, validated (design spec §21.5).

Usage: cairn.py <command> [args]   (cairn.py <command> -h for details)

Data folder: home, init, migrate, rebuild, backup, attempt, set-subject-status, extensions
Find:        concepts, projects   (read-only; print absolute paths)
Concepts:    record-review, set-status, add-mistake, fix-mistake, save-explanation
Sessions:    write-session-log, update-profile
Roadmap:     record-result, record-exam, roadmap-change
Projects:    create-project, update-project, finish-project

Long text (an explanation, a session log body, project sections, a new roadmap) is read from
stdin, verbatim. Each command prints one line saying what it wrote, or ERROR and exits 1.
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from cairn_common import (CODE_ROOT, DEFAULT_HOME, FrontmatterError, data_home, fail, format_note,
                          load_config, parse_date, read_note, safe_name, split_frontmatter, subjects_dir, today,
                          write_note)
from record_review import known_eligible, record, rebuild
from render_roadmap import NODE_RE, sync_markers
from validate import PROFILE_STATUS, PROJECT_KINDS, PROJECT_FREQ, SCAFFOLDS, SKILLS

MAX_MISTAKES = 5
# §5.4: known and tested-out never revert; new -> known skips teaching.
STATUS_MOVES = {("new", "learning"), ("learning", "known"), ("new", "tested-out"),
                ("learning", "tested-out"), ("known", "tested-out")}
PROJECT_ORDER = ["Brief", "Acceptance criteria", "Checklist", "Work", "Log", "Defence", "Result"]
RESULT_LINE_RE = re.compile(r"^(Proof: .* · Result: (?!—).+|Exam: (?!—).+)$", re.MULTILINE)
STAGE_RE = re.compile(r"^## Stage (\d+): (.+)$")
MILESTONE_RE = re.compile(r"^### Milestone (\d+\.\d+): (.+)$")
EXAM_SECTIONS = ["Results by concept", "Strengths", "Weak areas", "Compared to previous exams", "Actions taken"]


class CairnError(ValueError):
    pass


# ---------- helpers ----------

def subject_dir(subject: str) -> Path:
    path = subjects_dir() / safe_name(subject, "subject")
    if not path.is_dir():
        raise CairnError(f"no subject '{subject}' in {subjects_dir()}")
    return path


def concept_path(subject: str, cid: str) -> Path:
    path = subject_dir(subject) / "concepts" / f"{safe_name(cid, 'concept id')}.md"
    if not path.is_file():
        raise CairnError(f"no concept note {path}")
    return path


def project_path(subject: str, pid: str) -> Path:
    return subject_dir(subject) / "projects" / f"{safe_name(pid, 'project id')}.md"


def _section_re(heading: str) -> re.Pattern:
    return re.compile(rf"(^## {re.escape(heading)}[ \t]*\n)(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)


def get_section(body: str, heading: str) -> str | None:
    m = _section_re(heading).search(body)
    return m[2].strip("\n") if m else None


def set_section(body: str, heading: str, text: str, after: str | None = None) -> str:
    """Replace a '## heading' section's content; add the section (after `after`, else last)."""
    text = text.strip("\n")
    m = _section_re(heading).search(body)
    if m:
        more = m.end(2) < len(body)
        return body[:m.start(2)] + (text + "\n" if text else "") + ("\n" if more else "") + body[m.end(2):]
    block = f"## {heading}\n" + (text + "\n" if text else "")
    a = _section_re(after).search(body) if after else None
    if a:
        more = a.end(2) < len(body)
        head = body[:a.end(2)] if more else body.rstrip("\n") + "\n\n"
        return head + block + ("\n" if more else "") + body[a.end(2):]
    return body.rstrip("\n") + "\n\n" + block


def bullets(text: str | None) -> list[str]:
    return [l for l in (text or "").splitlines() if l.strip()]


def stdin_text() -> str:
    text = sys.stdin.read()
    if not text.strip():
        raise CairnError("expected text on stdin")
    return text


# ---------- data folder ----------

def home() -> str:
    """data= the learner's files (vault/, code/); system= Cairn itself (skills/, templates/)."""
    return f"data={data_home()}\nsystem={CODE_ROOT}"


# Claude Code's prompt suggestions predict the learner's next message, which gives away quiz
# answers, and an editor's AI completions write exercise solutions. Off in the data folder only
# (Claude Code in the terminal or the VS Code panel; the editor's inline and Copilot suggestions).
NO_SUGGESTIONS = {".claude/settings.json": [("promptSuggestionEnabled", False)],
                  ".vscode/settings.json": [("claudeCode.promptSuggestions", False),
                                            ("editor.inlineSuggest.enabled", False),
                                            ("github.copilot.enable", {"*": False}),
                                            ("github.copilot.nextEditSuggestions.enabled", False)]}


def _default_setting(path: Path, key: str, value) -> None:
    """Add key to a JSON settings file unless it is already set; never rewrite a file we can't parse."""
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return
    if not isinstance(data, dict) or key in data:
        return
    data[key] = value
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


# Pre-approved in the data folder, so a lesson isn't a stream of "Allow?" prompts: Cairn's own
# tools, edits inside vault/ and code/, reading the plugin's skill files, and the usual test
# runners for exercises. Anything else (installs, other commands) still asks.
ALLOW = ["mcp__plugin_cairn_cairn__*", "Edit(/vault/**)", "Edit(/code/**)",
         "Read(~/.claude/plugins/cache/cairn-learn/**)",
         "Bash(node --test)", "Bash(node --test *)", "Bash(python3 -m pytest)", "Bash(python3 -m pytest *)",
         "Bash(cargo test)", "Bash(cargo test *)", "Bash(go test *)"]


def _default_allow(path: Path, rules: list[str]) -> None:
    """Add missing rules to permissions.allow, keeping everything the learner already has."""
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return
    if not isinstance(data, dict) or not isinstance(data.setdefault("permissions", {}), dict):
        return
    allow = data["permissions"].setdefault("allow", [])
    if not isinstance(allow, list) or not (missing := [r for r in rules if r not in allow]):
        return
    allow.extend(missing)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def init() -> Path:
    home = data_home()
    (home / "vault" / "subjects").mkdir(parents=True, exist_ok=True)
    (home / "code").mkdir(exist_ok=True)
    for name in ("vault", "code"):
        target = home / name / ".gitignore"
        if not target.exists():
            shutil.copy(CODE_ROOT / "templates" / f"{name}.gitignore", target)
    if home != CODE_ROOT:  # never add these to the system repo (data not migrated yet)
        for rel, pairs in NO_SUGGESTIONS.items():
            for key, value in pairs:
                _default_setting(home / rel, key, value)
        _default_allow(home / ".claude/settings.json", ALLOW)
    return home


def _data_git():
    """(a git runner for the data folder's own repo, None), or (None, why there is none)."""
    home = data_home()
    if home == CODE_ROOT:
        return None, "the data is still inside the system repo; run migrate first"
    if not shutil.which("git"):
        return None, "git is not installed"
    # no password prompts and a time limit, so an agent is never left waiting
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    env.setdefault("GIT_SSH_COMMAND", "ssh -o BatchMode=yes")

    def git(*args: str) -> subprocess.CompletedProcess:
        try:
            return subprocess.run(["git", "-C", str(home), *args], capture_output=True, text=True,
                                  env=env, timeout=60)
        except subprocess.TimeoutExpired:
            return subprocess.CompletedProcess(args, 1, "", "timed out after 60 s")

    top = git("rev-parse", "--show-toplevel")
    if top.returncode or Path(top.stdout.strip()).resolve() != home:
        return None, f"{home} is not a git repo; `git init` there to turn backups on"
    return git, None


def backup(subject: str | None, skill: str | None, day: dt.date) -> str:
    """Commit the data folder, and push it if it has a remote. Opt-in: only when the learner made
    the data folder a git repo. Never creates repos, never pulls, never raises: a failed push stays
    committed locally and goes out with the next backup."""
    git, why = _data_git()
    if git is None:
        return f"backup: off ({why})"
    git("add", "-A")
    if git("diff", "--cached", "--quiet").returncode == 0:
        return "backup: nothing new"
    msg = f"{day} {skill or 'session'}" + (f" ({subject})" if subject else "")
    commit = git("commit", "-q", "-m", msg)
    if commit.returncode:
        return f"backup: WARN commit failed: {(commit.stderr or commit.stdout).strip()}"
    remotes = git("remote").stdout.split()
    if not remotes:
        return f"backup: committed '{msg}' (no remote, so local only)"
    upstream = git("rev-parse", "--abbrev-ref", "@{u}").returncode == 0
    push = git("push", "-q") if upstream else git("push", "-q", "-u", remotes[0], "HEAD")
    if push.returncode:
        return (f"backup: committed '{msg}' locally; WARN push failed ({push.stderr.strip()}); "
                "it goes out with the next backup")
    return f"backup: committed and pushed '{msg}'"


def attempt(subject: str, exercise: str) -> str:
    """Commit one exercise folder as 'attempt: <id> #<n>' and show what changed since the previous
    attempt (§10). Only when the data folder is a git repo; otherwise says so and does nothing."""
    folder = data_home() / "code" / safe_name(subject, "subject") / "exercises" / safe_name(exercise, "exercise")
    if not folder.is_dir():
        raise CairnError(f"no exercise folder {folder}")
    git, why = _data_git()
    if git is None:
        return f"attempt: not kept ({why})"
    rel = folder.relative_to(data_home()).as_posix()
    tag = f"attempt: {exercise} #"
    previous = [line.split(" ", 1)[0] for line in git("log", "--format=%H %s", "--", rel).stdout.splitlines()
                if line.split(" ", 1)[-1].startswith(tag)]
    git("add", "-A", "--", rel)
    if git("diff", "--cached", "--quiet", "--", rel).returncode == 0:
        return f"attempt: nothing changed in {rel} since its last commit"
    msg = f"{tag}{len(previous) + 1}"
    commit = git("commit", "-q", "-m", msg, "--", rel)
    if commit.returncode:
        return f"attempt: WARN commit failed: {(commit.stderr or commit.stdout).strip()}"
    if previous:
        base, label = previous[0], f"since attempt #{len(previous)}"
    elif git("rev-parse", "-q", "--verify", "HEAD~1").returncode == 0:
        base, label = "HEAD~1", "since the folder's last commit"
    else:
        base, label = None, "first commit"
    diff = git("diff", base, "HEAD", "--", rel).stdout if base else git("show", "--stat", "--format=", "HEAD").stdout
    lines = diff.splitlines()
    if len(lines) > 300:  # keep the agent's context small; the full diff stays in git
        lines = lines[:300] + [f"… {len(lines) - 300} more lines (git diff {base} HEAD -- {rel})"]
    return f"attempt: committed '{msg}' ({label})\n" + "\n".join(lines)


def set_subject_status(subject: str, status: str, until: dt.date | None = None) -> str:
    """active, paused (left out of reviews; optionally until a date, for a planned break) or
    archived (reviewed at double intervals). Leaving paused clears paused_until."""
    if status not in PROFILE_STATUS:
        raise CairnError(f"status must be one of {sorted(PROFILE_STATUS)}")
    if until and status != "paused":
        raise CairnError("--until goes with paused only")
    path = subject_dir(subject) / "_profile.md"
    fm, body = read_note(path)
    old, fm["status"] = fm.get("status"), status
    fm.pop("paused_until", None)
    if until:
        fm["paused_until"] = until
    write_note(path, fm, body)
    return f"{subject}: {old} -> {status}" + (f" until {until}" if until else "")


# shortcut: triggers are code, one per trigger-based extension; move them into the extension's
# folder if third-party extensions ever need their own.
def _returning_trigger(fm: dict, day: dt.date) -> str | None:
    """returning (docs/extensions/returning.md): a long gap, a paused subject, or re-entry."""
    if fm.get("status") == "paused":
        return "paused"
    last = fm.get("last_session")
    if isinstance(last, dt.date) and (day - last).days >= load_config()["returning"]["gap_days"]:
        return f"gap-{(day - last).days}-days"
    until = fm.get("reentry_until")
    if isinstance(until, dt.date) and until >= day:
        return "reentry"
    return None


TRIGGERS = {"returning": _returning_trigger}


def extensions(subject: str, skill: str | None, day: dt.date) -> list[str]:
    """Extensions active for a subject (listed in the profile, or triggered) and, with skill, the
    hook file each has for it (§7.6). Only these hook files are read; nothing else in extensions/."""
    fm = read_note(subject_dir(subject) / "_profile.md")[0]
    found = [(name, "profile") for name in fm.get("extensions") or []]
    found += [(name, why) for name, trigger in TRIGGERS.items()
              if name not in dict(found) and (why := trigger(fm, day))]
    out = []
    for name, why in found:
        folder = CODE_ROOT / "extensions" / name
        if not folder.is_dir():
            raise CairnError(f"unknown extension '{name}' (no {folder})")
        hook = folder / f"{skill}.md" if skill else None
        if skill and not hook.is_file():
            continue
        out.append(f"name={name} reason={why}" + (f" hook={hook}" if hook else ""))
    return out


def migrate(dest: Path) -> list[str]:
    """Copy vault/, code/ and config.yaml from the repo into a data folder. The originals stay."""
    dest = dest.expanduser().resolve()
    if dest == CODE_ROOT or CODE_ROOT in dest.parents:
        raise CairnError(f"{dest} is inside the repo; pick a folder outside it")
    if not (CODE_ROOT / "vault").is_dir():
        raise CairnError(f"nothing to migrate: no vault/ in {CODE_ROOT}")
    if dest.exists() and any(dest.iterdir()):
        raise CairnError(f"{dest} is not empty; refusing to mix data folders")
    dest.mkdir(parents=True, exist_ok=True)
    copied = []
    for name in ("vault", "code", "config.yaml"):
        src = CODE_ROOT / name
        if src.is_dir():
            shutil.copytree(src, dest / name, symlinks=True)
        elif src.is_file():
            shutil.copy2(src, dest / name)
        else:
            continue
        copied.append(name)
    return copied


# ---------- find (read-only) ----------

def find_concepts(subject: str, which: str) -> list[str]:
    """Concepts in roadmap order: 'explain-back-pending' (core, learning, no accepted explain-back)
    or 'last-failed' (reviewed, and the latest review failed)."""
    sdir = subject_dir(subject)
    out = []
    for line in (sdir / "roadmap.md").read_text(encoding="utf-8").splitlines():
        m = NODE_RE.match(line)
        path = sdir / "concepts" / f"{m['id'].strip()}.md" if m else None
        if not path or not path.is_file():
            continue
        fm = read_note(path)[0]
        if which == "explain-back-pending":
            hit = (fm.get("depth"), fm.get("status")) == ("core", "learning") and not fm.get("explain_back_passed")
        else:
            hit = fm.get("last_reviewed") is not None and fm.get("pass_streak_start") is None
        if hit:
            out.append(f"id={fm['id']} status={fm.get('status')} milestone={fm.get('milestone')} path={path}")
    return out


def find_projects(subject: str, status: str | None = None, milestone: str | None = None) -> list[str]:
    out = []
    for path in sorted((subject_dir(subject) / "projects").glob("*.md")):
        fm = read_note(path)[0]
        if (status and fm.get("status") != status) or (milestone and str(fm.get("milestone")) != milestone):
            continue
        out.append(f"id={fm.get('id')} status={fm.get('status')} kind={fm.get('kind')} "
                   f"milestone={fm.get('milestone')} path={path}")
    return out


# ---------- concepts ----------

def record_review(subject: str, cid: str, rating: int, day: dt.date, confidence: int | None = None,
                  explain_back: bool = False, skill: str | None = None) -> str:
    if rating not in (1, 2, 3, 4) or confidence not in (None, 1, 2, 3, 4):
        raise CairnError("rating and confidence must be 1-4")
    fm = record(concept_path(subject, cid), rating, day, confidence, explain_back, skill)
    eligible = known_eligible(fm, day, load_config()["mastery"]["known_min_gap_days"])
    return (f"id={fm['id']} rating={rating} next_review={fm['next_review']} "
            f"needs_review={str(bool(fm.get('needs_review'))).lower()} "
            f"known_eligible={str(eligible).lower()}")


def set_status(subject: str, cid: str, status: str, day: dt.date) -> str:
    path = concept_path(subject, cid)
    fm, body = read_note(path)
    old = fm.get("status")
    if old == status:
        return f"{cid} is already {status}"
    if (old, status) not in STATUS_MOVES:
        raise CairnError(f"{cid}: {old} -> {status} is not allowed (spec §5.4)")
    if status == "known" and not known_eligible(fm, day, load_config()["mastery"]["known_min_gap_days"]):
        raise CairnError(f"{cid}: not eligible for known yet (needs passes on two days "
                         f"{load_config()['mastery']['known_min_gap_days']}+ days apart"
                         + (", and an accepted explain-back" if fm.get("depth") == "core" else "") + ")")
    fm["status"] = status
    write_note(path, fm, body)
    return f"{cid}: {old} -> {status}"


def add_mistake(subject: str, cid: str, wrong: str, fix: str, confidence: int | None,
                day: dt.date) -> str:
    path = concept_path(subject, cid)
    fm, body = read_note(path)
    lines = bullets(get_section(body, "My mistakes"))
    lines.append(f'- {day}: "{wrong}" → {fix}' + (f" (conf {confidence})" if confidence else ""))
    while len(lines) > MAX_MISTAKES:  # drop fixed ones first, then the oldest
        fixed = [l for l in lines if "· fixed" in l]
        lines.remove(fixed[0] if fixed else lines[0])
    write_note(path, fm, set_section(body, "My mistakes", "\n".join(lines), after="Common misconceptions"))
    return f"{cid}: mistake added ({len(lines)} listed)"


def fix_mistake(subject: str, cid: str, match: str, day: dt.date) -> str:
    path = concept_path(subject, cid)
    fm, body = read_note(path)
    lines = bullets(get_section(body, "My mistakes"))
    hits = [i for i, l in enumerate(lines) if "· fixed" not in l and match.lower() in l.lower()]
    if len(hits) != 1:
        raise CairnError(f"{cid}: '{match}' matches {len(hits)} open mistakes; need exactly one")
    lines[hits[0]] += f" · fixed {day}"
    write_note(path, fm, set_section(body, "My mistakes", "\n".join(lines)))
    return f"{cid}: marked fixed: {lines[hits[0]]}"


def save_explanation(subject: str, cid: str, text: str) -> str:
    path = concept_path(subject, cid)
    fm, body = read_note(path)
    write_note(path, fm, set_section(body, "My explanation", text))
    return f"{cid}: explanation saved"


# ---------- sessions and profile ----------

def write_session_log(subject: str, skill: str, agent: str, duration: int, text: str,
                      day: dt.date) -> Path:
    if skill not in SKILLS:
        raise CairnError(f"skill must be one of {sorted(SKILLS)}")
    if duration < 0:
        raise CairnError("duration must be >= 0 minutes")
    if get_section(text, "Summary") is None:
        raise CairnError("the log needs a '## Summary' section")
    folder = subject_dir(subject) / "sessions"
    folder.mkdir(exist_ok=True)
    path, n = folder / f"{day}-{skill}.md", 2
    while path.exists():
        path, n = folder / f"{day}-{skill}-{n}.md", n + 1
    write_note(path, {"date": day, "subject": subject, "skill": skill, "agent": agent,
                      "duration_min": duration}, text.strip("\n") + "\n")
    return path


def update_profile(subject: str, day: dt.date, stopped_at: str | None = None,
                   start_with: str | None = None, note: str | None = None,
                   current_level: str | None = None, scaffold: str | None = None,
                   projects: str | None = None, reentry_until: dt.date | str | None = None) -> str:
    if scaffold and scaffold not in SCAFFOLDS:
        raise CairnError(f"scaffold must be one of {sorted(SCAFFOLDS)}")
    if projects and projects not in PROJECT_FREQ:
        raise CairnError(f"projects must be one of {sorted(PROJECT_FREQ)}")
    path = subject_dir(subject) / "_profile.md"
    fm, body = read_note(path)
    fm["last_session"] = day
    for key, value in (("scaffold", scaffold), ("projects", projects)):
        if value:
            fm[key] = value
    if reentry_until == "none":
        fm.pop("reentry_until", None)
    elif reentry_until is not None:
        fm["reentry_until"] = reentry_until
    if current_level is not None:
        body = set_section(body, "Current level", current_level)
    handoff = {"Stopped at": stopped_at, "Start with": start_with, "Note": note}
    if any(v is not None for v in handoff.values()):
        lines = bullets(get_section(body, "Next session (handoff)"))
        for label, value in handoff.items():
            if value is None:
                continue
            i = next((i for i, l in enumerate(lines) if l.startswith(f"{label}:")), None)
            if i is None:
                lines.append(f"{label}: {value}")
            else:
                lines[i] = f"{label}: {value}"
        body = set_section(body, "Next session (handoff)", "\n".join(lines))
    write_note(path, fm, body)
    return f"{subject}: profile updated (last_session {day})"


# ---------- roadmap ----------

def record_result(subject: str, milestone: str, day: dt.date, score: int | None) -> str:
    """Write a passed milestone proof. Results are permanent: only a '—' result is replaced."""
    if score is not None and not 0 <= score <= 100:
        raise CairnError("score must be 0-100")
    path = subject_dir(subject) / "roadmap.md"
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    start = next((i for i, l in enumerate(lines) if l.startswith(f"### Milestone {milestone}:")), None)
    if start is None:
        raise CairnError(f"no '### Milestone {milestone}:' in {path}")
    i = next((i for i in range(start + 1, len(lines))
              if lines[i].startswith(("Proof:", "#"))), None)
    if i is None or not lines[i].startswith("Proof:"):
        raise CairnError(f"milestone {milestone} has no 'Proof:' line")
    if not lines[i].rstrip("\n").endswith("· Result: —"):
        raise CairnError(f"milestone {milestone} already has a result: {lines[i].strip()}")
    result = f"passed {day}" + (f" ({score}%)" if score is not None else "")
    lines[i] = lines[i].rstrip("\n")[:-1] + result + "\n"
    path.write_text("".join(lines), encoding="utf-8")
    return f"{subject}: milestone {milestone} {result}"


def roadmap_nodes(text: str) -> dict[str, dict]:
    """id -> depth, stage and milestone ('<n>-<slug>') of every node line in a roadmap."""
    def slug(n: str, title: str) -> str:
        return f"{n}-" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    nodes, stage, milestone = {}, None, None
    for line in text.splitlines():
        if m := STAGE_RE.match(line):
            stage, milestone = slug(m[1], m[2]), None
        elif m := MILESTONE_RE.match(line):
            milestone = slug(m[1], m[2])
        elif m := NODE_RE.match(line):
            nodes[m["id"].strip()] = {"depth": m["depth"].strip(), "stage": stage, "milestone": milestone}
    return nodes


def _note_updates(sdir: Path, nodes: dict[str, dict]) -> dict[Path, dict]:
    """Notes whose depth, stage or milestone the roadmap changed. A stage or milestone counts as
    changed only when its number does, so slugs written by assess are kept."""
    updates = {}
    for cid, node in nodes.items():
        path = sdir / "concepts" / f"{cid}.md"
        fm = read_note(path)[0]
        new = {}
        if fm.get("depth") != node["depth"]:
            new["depth"] = node["depth"]
        for key in ("stage", "milestone"):
            if node[key] and str(fm.get(key) or "").split("-")[0] != node[key].split("-")[0]:
                new[key] = node[key]
        if new:
            updates[path] = new
    return updates


def roadmap_change(subject: str, new_text: str, note: str, day: dt.date, apply: bool) -> str:
    """A roadmap change the learner approves: shows the diff, or with apply writes it with the
    version bumped and a changelog line, and copies each node's depth, stage and milestone into
    its concept note. Results must all survive, a taught node can't be removed, and every node
    needs a concept note first. A removed untaught node's note is deleted."""
    sdir = subject_dir(subject)
    path = sdir / "roadmap.md"
    old_text = path.read_text(encoding="utf-8")
    old_fm, _ = split_frontmatter(old_text)
    try:
        fm, body = split_frontmatter(new_text)
    except FrontmatterError as e:
        raise CairnError(f"new roadmap: {e}") from e
    lost = [l for l in RESULT_LINE_RE.findall(old_text) if l not in new_text.splitlines()]
    if lost:
        raise CairnError("results are permanent; the new roadmap drops: " + "; ".join(lost))
    nodes = roadmap_nodes(body)
    for c in nodes:
        safe_name(c, "concept id")
    missing = [c for c in nodes if not (sdir / "concepts" / f"{c}.md").is_file()]
    if missing:
        raise CairnError("write these concept notes from templates/concept.md first: " + ", ".join(missing))
    removed = [sdir / "concepts" / f"{c}.md" for c in roadmap_nodes(old_text) if c not in nodes]
    removed = [p for p in removed if p.is_file()]
    taught = [f"{p.stem} ({s})" for p in removed if (s := read_note(p)[0].get("status")) != "new"]
    if taught:
        raise CairnError("progress is kept: a taught node can't be removed (make it optional instead): "
                         + ", ".join(taught))
    updates = _note_updates(sdir, nodes)
    notes = [f"{p.stem}: " + ", ".join(f"{k} → {v}" for k, v in u.items()) for p, u in updates.items()]
    notes += [f"{p.stem}: note deleted (untaught, removed)" for p in removed]
    fm["version"] = int(old_fm.get("version") or 0) + 1
    entry = f"- v{fm['version']} {day}: {note}"
    body = set_section(body, "Changelog", "\n".join([entry, *bullets(get_section(body, "Changelog"))]))
    if not apply:
        preview = format_note(fm, body)
        diff = difflib.unified_diff(old_text.splitlines(keepends=True),
                                    preview.splitlines(keepends=True), "roadmap.md", "proposed")
        return ("".join(diff) + "".join(f"\nconcept note {n}" for n in notes)
                + "\n(not applied: re-run with --apply once the learner approves)")
    write_note(path, fm, body)
    for note_path, changes in updates.items():
        nfm, nbody = read_note(note_path)
        write_note(note_path, {**nfm, **changes}, nbody)
    for p in removed:
        p.unlink()
    synced = sync_markers(sdir)
    path.write_text(synced.text, encoding="utf-8")
    done = f"{subject}: roadmap v{fm['version']} written" + "".join(f"\nconcept note {n}" for n in notes)
    if synced.errors:
        return done + "\nbut: " + "; ".join(synced.errors)
    return done


def record_exam(subject: str, kind: str, score: int, text: str, day: dt.date,
                stage: int | None = None, core_incorrect: bool = False) -> str:
    """An exam report in exams/ (§5.7). A stage exam at or above exam.stage_soft_gate also writes
    the stage's permanent 'Exam: passed …' line; below it, or after an earlier pass, only the report.
    A final passes at exam.final_pass unless a core concept was answered incorrectly."""
    if kind not in ("stage", "final", "retention"):
        raise CairnError("type must be stage, final or retention (returning extension)")
    if not 0 <= score <= 100:
        raise CairnError("score must be 0-100")
    if (kind == "stage") != (stage is not None):
        raise CairnError("a stage exam needs --stage; other exams take none")
    missing = [h for h in EXAM_SECTIONS if get_section(text, h) is None]
    if missing:
        raise CairnError("the report needs these sections: " + ", ".join(f"'## {h}'" for h in missing))
    sdir = subject_dir(subject)
    cfg = load_config()["exam"]
    passed = score >= round(100 * cfg["final_pass" if kind == "final" else "stage_soft_gate"])
    if kind == "final" and core_incorrect:
        passed = False
    road = sdir / "roadmap.md"
    lines = road.read_text(encoding="utf-8").splitlines(keepends=True)
    line_note = ""
    if kind == "stage":
        start = next((i for i, l in enumerate(lines) if l.startswith(f"## Stage {stage}:")), None)
        if start is None:
            raise CairnError(f"no '## Stage {stage}:' in {road}")
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("#")), len(lines))
        at = next((i for i in range(start + 1, end) if lines[i].startswith("Exam:")), None)
        if passed and (at is None or lines[at].strip() == "Exam: —"):
            new = f"Exam: passed {day} ({score}%)\n"
            if at is None:
                lines.insert(start + 1, new)
            else:
                lines[at] = new
            line_note = f"; stage {stage} {new.strip()}"
    folder = sdir / "exams"
    folder.mkdir(exist_ok=True)
    name = f"{day}-{kind}" + (f"-{stage}" if stage is not None else "")
    path, n = folder / f"{name}.md", 2
    while path.exists():
        path, n = folder / f"{name}-{n}.md", n + 1
    data = {"date": day, "subject": subject, "type": kind, **({"stage": stage} if stage is not None else {}),
            "score": score, "passed": passed}
    write_note(path, data, text.strip("\n") + "\n")
    if line_note:
        road.write_text("".join(lines), encoding="utf-8")
    return f"{subject}: {path.name} written ({score}%, {'passed' if passed else 'below the bar'}){line_note}"


# ---------- projects ----------

def create_project(subject: str, pid: str, kind: str, concepts: list[str], text: str,
                   day: dt.date, milestone: str | None = None, stage: int | None = None,
                   work: str | None = None) -> Path:
    sdir = subject_dir(subject)
    folder = (data_home() / work).resolve() if work else None
    if folder and not folder.is_relative_to((data_home() / "code").resolve()):
        raise CairnError(f"work folder must be inside code/ in the data folder, not {work}")
    if not pid.startswith(f"{subject}-"):
        raise CairnError(f"project id must start with '{subject}-'")
    if kind not in PROJECT_KINDS:
        raise CairnError(f"kind must be one of {sorted(PROJECT_KINDS)}")
    if kind == "milestone" and not milestone:
        raise CairnError("a milestone project needs --milestone")
    if kind == "stage" and stage is None:
        raise CairnError("a stage project needs --stage")
    path = project_path(subject, pid)
    if path.exists():
        raise CairnError(f"{path} already exists")
    for other in sorted((sdir / "projects").glob("*.md")):
        if read_note(other)[0].get("status") == "active":
            raise CairnError(f"{other.stem} is still active; finish or drop it first")
    missing = [c for c in concepts if not (sdir / "concepts" / f"{safe_name(c, 'concept id')}.md").is_file()]
    if not concepts or missing:
        raise CairnError(f"concepts must be existing concept ids (unknown: {missing})")
    scaffold = read_note(sdir / "_profile.md")[0].get("scaffold")
    if scaffold not in SCAFFOLDS:
        raise CairnError("the profile has no scaffold: set it with update-profile --scaffold")
    for need in ("Brief", "Acceptance criteria"):  # a Checklist only at guided level
        if not get_section(text, need):
            raise CairnError(f"stdin needs a non-empty '## {need}' section")
    fm = {"id": pid, "subject": subject, "kind": kind}
    if milestone:
        fm["milestone"] = str(milestone)
    if stage is not None:
        fm["stage"] = stage
    fm.update({"concepts": concepts, "scaffold": scaffold, "status": "active", "started": day,
               "finished": None, "hints_max": 0, "work": work})
    if work:
        folder.mkdir(parents=True, exist_ok=True)
    body = "\n".join(f"## {h}\n" + (s + "\n" if (s := get_section(text, h)) else "")
                     for h in PROJECT_ORDER)
    path.parent.mkdir(exist_ok=True)
    write_note(path, fm, body)
    return path


def _project(subject: str, pid: str, allowed: tuple[str, ...] = ("active",)) -> tuple[Path, dict, str]:
    path = project_path(subject, pid)
    if not path.is_file():
        raise CairnError(f"no project record {path}")
    fm, body = read_note(path)
    if fm.get("status") not in allowed:
        raise CairnError(f"{pid} is {fm.get('status')}, not {' or '.join(allowed)}")
    return path, fm, body


def update_project(subject: str, pid: str, day: dt.date, tick: str | None = None,
                   log: str | None = None, hints: int | None = None, drop: str | None = None) -> str:
    # a finished project still takes its last session's Log line and ticks; only an active one drops
    path, fm, body = _project(subject, pid, ("active",) if drop else ("active", "done"))
    done = []
    if tick:
        lines = (get_section(body, "Checklist") or "").splitlines()
        hits = [i for i, l in enumerate(lines) if l.lstrip().startswith("- [ ]") and tick.lower() in l.lower()]
        if len(hits) != 1:
            raise CairnError(f"'{tick}' matches {len(hits)} open checklist steps; need exactly one")
        lines[hits[0]] = lines[hits[0]].replace("- [ ]", "- [x]", 1)
        body = set_section(body, "Checklist", "\n".join(lines))
        done.append("ticked")
    if hints is not None:
        if not 0 <= hints <= 4:
            raise CairnError("hints must be 0-4")
        fm["hints_max"] = max(fm.get("hints_max") or 0, hints)
    entries = [f"- {day}: {log}"] if log else []
    if drop:
        fm["status"] = "dropped"
        entries.append(f"- {day}: dropped: {drop}")
        done.append("dropped")
    if entries:
        body = set_section(body, "Log", "\n".join([*bullets(get_section(body, "Log")), *entries]))
        done.append("logged")
    write_note(path, fm, body)
    return f"{pid}: " + (", ".join(done) or "updated") + f" (hints_max {fm['hints_max']})"


def finish_project(subject: str, pid: str, text: str, day: dt.date) -> str:
    path, fm, body = _project(subject, pid)
    for need in ("Defence", "Result"):
        if not get_section(text, need):
            raise CairnError(f"stdin needs a non-empty '## {need}' section")
        body = set_section(body, need, get_section(text, need))
    fm["status"], fm["finished"] = "done", day
    write_note(path, fm, body)
    return f"{pid}: done {day}"


# ---------- CLI ----------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def cmd(name, help_, *, subject=True, concept=False, date=True):
        p = sub.add_parser(name, help=help_)
        if subject:
            p.add_argument("subject")
        if concept:
            p.add_argument("concept", help="concept id, e.g. rust-ownership")
        if date:
            p.add_argument("--date", type=parse_date, help="default: today")
        return p

    cmd("home", "print the data folder and the system folder", subject=False, date=False)
    cmd("init", "create the data folder", subject=False, date=False)
    p = cmd("migrate", "copy vault/, code/, config.yaml out of the repo", subject=False, date=False)
    p.add_argument("--to", type=Path, default=DEFAULT_HOME, help=f"default: {DEFAULT_HOME}")
    p = cmd("backup", "commit (and push) the data folder if it is a git repo", subject=False)
    p.add_argument("subject", nargs="?")
    p.add_argument("--skill", choices=sorted(SKILLS))
    p = cmd("attempt", "commit an exercise folder as the next attempt and show the diff", date=False)
    p.add_argument("exercise", help="exercise folder name under code/<subject>/exercises/")
    p = cmd("set-subject-status", "active, paused or archived", date=False)
    p.add_argument("status", choices=sorted(PROFILE_STATUS))
    p.add_argument("--until", type=parse_date, help="paused only: the planned end of the break")
    p = cmd("extensions", "list active extensions, and with --skill the hook file to read for it")
    p.add_argument("--skill", choices=sorted(SKILLS))
    p = cmd("rebuild", "recompute review fields from reviews.jsonl", date=False)
    p.add_argument("--check", action="store_true", help="report differences; write nothing")

    p = cmd("concepts", "list concepts (roadmap order)", date=False)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--explain-back-pending", dest="which", action="store_const", const="explain-back-pending")
    g.add_argument("--last-failed", dest="which", action="store_const", const="last-failed")
    p = cmd("projects", "list project records", date=False)
    p.add_argument("--status", choices=["active", "done", "dropped"])
    p.add_argument("--milestone", help="e.g. 1.2")

    p = cmd("record-review", "log a graded review", concept=True)
    p.add_argument("--rating", type=int, required=True, choices=range(1, 5), metavar="1-4")
    p.add_argument("--confidence", type=int, choices=range(1, 5), metavar="1-4")
    p.add_argument("--explain-back", action="store_true")
    p.add_argument("--skill", choices=sorted(SKILLS))
    p = cmd("set-status", "change a concept's status (spec §5.4 rules)", concept=True)
    p.add_argument("status", choices=["learning", "known", "tested-out"])
    p = cmd("add-mistake", "add a dated line to My mistakes (keeps 5)", concept=True)
    p.add_argument("--wrong", required=True, help="the learner's wrong answer, verbatim")
    p.add_argument("--fix", required=True, help="the correction")
    p.add_argument("--confidence", type=int, choices=range(1, 5), metavar="1-4")
    p = cmd("fix-mistake", "mark an open mistake fixed", concept=True)
    p.add_argument("match", help="text that identifies exactly one open mistake line")
    cmd("save-explanation", "replace My explanation with stdin, verbatim", concept=True, date=False)

    p = cmd("write-session-log", "write sessions/DATE-SKILL.md; body (sections) on stdin")
    p.add_argument("--skill", required=True, choices=sorted(SKILLS))
    p.add_argument("--agent", required=True, help="e.g. claude-code, codex")
    p.add_argument("--duration", type=int, required=True, help="minutes")
    p = cmd("update-profile", "set last_session, and optionally the handoff, level, scaffold")
    p.add_argument("--stopped-at")
    p.add_argument("--start-with")
    p.add_argument("--note")
    p.add_argument("--current-level", help="replaces the Current level section")
    p.add_argument("--scaffold", choices=sorted(SCAFFOLDS))
    p.add_argument("--projects", choices=sorted(PROJECT_FREQ))
    p.add_argument("--reentry-until", type=lambda v: v if v == "none" else parse_date(v),
                   help="YYYY-MM-DD, or none to clear (returning extension)")

    p = cmd("record-result", "write a passed milestone proof (permanent)")
    p.add_argument("milestone", help="e.g. 1.2")
    p.add_argument("--score", type=int, help="quiz percentage")
    p = cmd("record-exam", "write an exam report read from stdin (and a passed stage's Exam: line)")
    p.add_argument("--type", required=True, choices=["stage", "final", "retention"])
    p.add_argument("--stage", type=int, help="stage number, for a stage exam")
    p.add_argument("--score", type=int, required=True, help="percentage")
    p.add_argument("--core-incorrect", action="store_true", help="final: a core concept was answered incorrectly")
    p = cmd("roadmap-change", "propose (diff) or --apply a new roadmap read from stdin")
    p.add_argument("--note", required=True, help="the changelog line")
    p.add_argument("--apply", action="store_true", help="write it (only after learner approval)")

    p = cmd("create-project", "start a project; Brief, Acceptance criteria [, Checklist] on stdin")
    p.add_argument("id")
    p.add_argument("--kind", required=True, choices=sorted(PROJECT_KINDS))
    p.add_argument("--concepts", required=True, help="comma-separated concept ids")
    p.add_argument("--milestone")
    p.add_argument("--stage", type=int)
    p.add_argument("--work", help="work folder in the data folder, e.g. code/rust/projects/<id>/")
    p = cmd("update-project", "tick a step, log a session, raise hints_max, or drop")
    p.add_argument("id")
    p.add_argument("--tick", help="text identifying one open checklist step")
    p.add_argument("--log", help="one line: what was done, hints used")
    p.add_argument("--hints", type=int, help="hint level used this session (0-4)")
    p.add_argument("--drop", metavar="REASON")
    p = cmd("finish-project", "mark done; Defence and Result sections on stdin")
    p.add_argument("id")

    a = ap.parse_args(argv)
    day = getattr(a, "date", None) or today()
    try:
        if a.cmd == "home":
            out = home()
        elif a.cmd == "concepts":
            out = "\n".join(find_concepts(a.subject, a.which)) or "none"
        elif a.cmd == "projects":
            out = "\n".join(find_projects(a.subject, a.status, a.milestone)) or "none"
        elif a.cmd == "init":
            out = f"data folder: {init()}"
        elif a.cmd == "migrate":
            copied = migrate(a.to)
            out = f"copied {', '.join(copied)} to {a.to}; the originals in {CODE_ROOT} are untouched"
            if a.to.expanduser().resolve() != DEFAULT_HOME:
                out += f"\nset CAIRN_HOME={a.to.expanduser().resolve()} so the scripts use it"
        elif a.cmd == "backup":
            out = backup(a.subject, a.skill, day)
        elif a.cmd == "attempt":
            out = attempt(a.subject, a.exercise)
        elif a.cmd == "set-subject-status":
            out = set_subject_status(a.subject, a.status, a.until)
        elif a.cmd == "extensions":
            out = "\n".join(extensions(a.subject, a.skill, day)) or "no active extensions"
        elif a.cmd == "rebuild":
            changed = rebuild(subject_dir(a.subject), write=not a.check)
            verb = "differ from the log" if a.check else "rebuilt"
            out = f"{len(changed)} concept(s) {verb}" + (f": {', '.join(changed)}" if changed else "")
            if a.check and changed:
                print(out)
                return 1
        elif a.cmd == "record-review":
            out = record_review(a.subject, a.concept, a.rating, day, a.confidence, a.explain_back, a.skill)
        elif a.cmd == "set-status":
            out = set_status(a.subject, a.concept, a.status, day)
        elif a.cmd == "add-mistake":
            out = add_mistake(a.subject, a.concept, a.wrong, a.fix, a.confidence, day)
        elif a.cmd == "fix-mistake":
            out = fix_mistake(a.subject, a.concept, a.match, day)
        elif a.cmd == "save-explanation":
            out = save_explanation(a.subject, a.concept, stdin_text())
        elif a.cmd == "write-session-log":
            out = f"wrote {write_session_log(a.subject, a.skill, a.agent, a.duration, stdin_text(), day)}"
        elif a.cmd == "update-profile":
            out = update_profile(a.subject, day, a.stopped_at, a.start_with, a.note,
                                 a.current_level, a.scaffold, a.projects, a.reentry_until)
        elif a.cmd == "record-result":
            out = record_result(a.subject, a.milestone, day, a.score)
        elif a.cmd == "record-exam":
            out = record_exam(a.subject, a.type, a.score, stdin_text(), day, a.stage, a.core_incorrect)
        elif a.cmd == "roadmap-change":
            out = roadmap_change(a.subject, stdin_text(), a.note, day, a.apply)
        elif a.cmd == "create-project":
            path = create_project(a.subject, a.id, a.kind, [c.strip() for c in a.concepts.split(",") if c.strip()],
                                  stdin_text(), day, a.milestone, a.stage, a.work)
            out = f"wrote {path}"
        elif a.cmd == "update-project":
            out = update_project(a.subject, a.id, day, a.tick, a.log, a.hints, a.drop)
        elif a.cmd == "finish-project":
            out = finish_project(a.subject, a.id, stdin_text(), day)
    except (CairnError, FrontmatterError, ValueError, KeyError) as e:
        fail(str(e))
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
