#!/usr/bin/env python3
"""Check vault files against the design spec schemas (§5) and cross-file rules (§9).

Usage: validate.py [subject]

Prints one 'ERROR <path>: <message>' line per problem and exits 1, or prints 'OK'.
Folders whose names start with '_' or '.' are skipped.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

from fsrs import Card

from cairn_common import CODE_ROOT, FrontmatterError, read_note, data_home, subjects_dir
from record_review import LOG_NAME, rebuild
from render_roadmap import NODE_RE, sync_markers

PROFILE_STATUS = {"active", "paused", "archived"}
GOAL_TYPES = {"build", "fundamentals", "mastery"}
GOAL_DEPTHS = {"fundamentals", "working", "deep", "exam-defined"}
PROFILE_SECTIONS = ["## Goal", "## Practice types", "## Current level", "## Next session (handoff)"]
NODE_DEPTHS = {"core", "working", "optional"}
NODE_STATUS = {"new", "learning", "known", "tested-out"}
SKILLS = {"assess", "learn", "review", "checkpoint", "exam", "project"}
PROJECT_FREQ = {"milestone", "stage", "off"}
SCAFFOLDS = {"guided", "standard", "open"}
PROJECT_KINDS = {"milestone", "stage", "capstone", "own"}
PROJECT_STATUS = {"active", "done", "dropped"}
PROJECT_KEYS = ["id", "subject", "kind", "concepts", "scaffold", "status", "started", "finished",
                "hints_max", "work"]
PROJECT_SECTIONS = ["## Brief", "## Acceptance criteria", "## Checklist", "## Log", "## Defence", "## Result"]
CONCEPT_KEYS = ["id", "subject", "stage", "milestone", "depth", "status", "confidence",
                "needs_review", "last_reviewed", "next_review", "pass_streak_start",
                "explain_back_passed", "fsrs", "sources"]
DATE_OR_NULL_KEYS = ["last_reviewed", "next_review", "pass_streak_start", "explain_back_passed"]
SESSION_NAME_RE = re.compile(r"^(?P<date>\d{4}-\d{2}-\d{2})-(?P<skill>[a-z]+)(?:-\d+)?\.md$")
CHECKBOX_LINE_RE = re.compile(r"^\s*- \[[ xX]\] ")
PROOF_LINE_RE = re.compile(r"^Proof: (quiz|teach-back|project|practice) · Result: "
                           r"(—|passed \d{4}-\d{2}-\d{2}(?: \(\d{1,3}%\))?)$")
EXAM_LINE_RE = re.compile(r"^Exam: (—|passed \d{4}-\d{2}-\d{2} \(\d{1,3}%\))$")
EXAM_NAME_RE = re.compile(r"^(?P<date>\d{4}-\d{2}-\d{2})-(?P<type>stage|final|retention)(?:-(?P<stage>\d+))?(?:-\d+)?\.md$")
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
FENCE_RE = re.compile(r"^(```|~~~).*?^\1", re.MULTILINE | re.DOTALL)
PLACEHOLDER_RE = re.compile(r"\{\{[^}]*\}\}")
YAML_ALIAS_RE = re.compile(r"^[^#\n]*:\s+[&*]\w+", re.MULTILINE)
EMPTY_NULL_RE = re.compile(r"^(confidence|needs_review|last_reviewed|next_review|pass_streak_start|"
                           r"explain_back_passed):[ \t]*$", re.MULTILINE)


class Report:
    def __init__(self, root: Path):
        self.root = root
        self.errors: list[str] = []

    def err(self, path: Path, msg: str) -> None:
        try:
            shown = path.relative_to(self.root)
        except ValueError:
            shown = path
        self.errors.append(f"ERROR {shown}: {msg}")


def is_date(value) -> bool:
    return isinstance(value, dt.date) and not isinstance(value, dt.datetime)


def load(path: Path, rep: Report) -> tuple[dict, str] | None:
    try:
        return read_note(path)
    except FrontmatterError as e:
        rep.err(path, str(e))
        return None


def section(body: str, heading: str) -> str:
    """Text under a '## heading' up to the next '## ' heading."""
    m = re.search(rf"^{re.escape(heading)}[ \t]*$(.*?)(?=^## |\Z)", body, re.MULTILINE | re.DOTALL)
    return m.group(1) if m else ""


def check_profile(subject: Path, rep: Report) -> None:
    path = subject / "_profile.md"
    if not path.is_file():
        rep.err(path, "missing profile")
        return
    note = load(path, rep)
    if not note:
        return
    fm, body = note
    if fm.get("subject") != subject.name:
        rep.err(path, f"subject '{fm.get('subject')}' does not match folder '{subject.name}'")
    if fm.get("status") not in PROFILE_STATUS:
        rep.err(path, f"status must be one of {sorted(PROFILE_STATUS)}")
    if not is_date(fm.get("last_session")):
        rep.err(path, "last_session must be a YYYY-MM-DD date")
    if not isinstance(fm.get("extensions"), list):
        rep.err(path, "extensions must be a list")
    else:
        for name in fm["extensions"]:
            if not (CODE_ROOT / "extensions" / str(name)).is_dir():
                rep.err(path, f"unknown extension '{name}' (no extensions/{name}/)")
    for key in ("paused_until", "reentry_until"):  # returning extension
        if key in fm and not is_date(fm[key]):
            rep.err(path, f"{key} must be a YYYY-MM-DD date")
    # project settings (§7.8) are optional until a profile opts in
    if "projects" in fm and fm["projects"] not in PROJECT_FREQ:
        rep.err(path, f"projects must be one of {sorted(PROJECT_FREQ)}")
    if "scaffold" in fm and fm["scaffold"] not in SCAFFOLDS:
        rep.err(path, f"scaffold must be one of {sorted(SCAFFOLDS)}")
    for heading in PROFILE_SECTIONS:
        if not re.search(rf"^{re.escape(heading)}[ \t]*$", body, re.MULTILINE):
            rep.err(path, f"missing section '{heading}'")
    goal = {}
    for line in section(body, "## Goal").splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            goal[key.strip()] = value.split(" #", 1)[0].strip()
    if not fm.get("extensions") and goal.get("type") not in GOAL_TYPES:
        rep.err(path, f"Goal type must be one of {sorted(GOAL_TYPES)}")
    if goal.get("depth") not in GOAL_DEPTHS:
        rep.err(path, f"Goal depth must be one of {sorted(GOAL_DEPTHS)}")
    for key in ("target", "done_when"):
        if not goal.get(key):
            rep.err(path, f"Goal {key} is empty")
    deadline = goal.get("deadline", "")
    if deadline:
        try:
            dt.date.fromisoformat(deadline)
        except ValueError:
            rep.err(path, "Goal deadline must be empty or YYYY-MM-DD")


def check_concept(path: Path, subject: Path, rep: Report) -> dict | None:
    note = load(path, rep)
    if not note:
        return None
    fm, body = note
    for key in CONCEPT_KEYS:
        if key not in fm:
            rep.err(path, f"missing key '{key}'")
    if "title" in fm and (not isinstance(fm["title"], str) or not fm["title"].strip()):
        rep.err(path, "title must be a non-empty name (or leave the key out)")
    if fm.get("id") != path.stem:
        rep.err(path, f"id '{fm.get('id')}' does not match filename")
    if not str(fm.get("id", "")).startswith(f"{subject.name}-"):
        rep.err(path, f"id must be prefixed with '{subject.name}-'")
    if fm.get("subject") != subject.name:
        rep.err(path, f"subject '{fm.get('subject')}' does not match folder '{subject.name}'")
    if fm.get("depth") not in NODE_DEPTHS:
        rep.err(path, f"depth must be one of {sorted(NODE_DEPTHS)}")
    if fm.get("status") not in NODE_STATUS:
        rep.err(path, f"status must be one of {sorted(NODE_STATUS)}")
    conf = fm.get("confidence")
    if conf is not None and (isinstance(conf, bool) or conf not in (1, 2, 3, 4)):
        rep.err(path, "confidence must be 1-4 or empty")
    if "needs_review" in fm and not isinstance(fm["needs_review"], bool):
        rep.err(path, "needs_review must be true or false")
    for key in DATE_OR_NULL_KEYS:
        if fm.get(key) is not None and not is_date(fm[key]):
            rep.err(path, f"{key} must be a YYYY-MM-DD date or empty")
    fsrs = fm.get("fsrs")
    if not isinstance(fsrs, dict):
        rep.err(path, "fsrs must be a mapping ({} before the first review)")
    elif fsrs:
        try:
            Card.from_dict(fsrs)
        except Exception as e:  # library raises various types on bad state
            rep.err(path, f"fsrs is not valid FSRS card state: {e!r}")
        if fm.get("last_reviewed") is None or fm.get("next_review") is None:
            rep.err(path, "fsrs is set but last_reviewed/next_review are empty")
    if not isinstance(fm.get("sources"), list):
        rep.err(path, "sources must be a list")
    raw_fm = path.read_text(encoding="utf-8").split("\n---\n", 1)[0]
    for key in EMPTY_NULL_RE.findall(raw_fm):
        rep.err(path, f"{key} is empty; write null explicitly (skills' lookup commands rely on it)")
    if not re.search(r"^## My explanation[ \t]*$", body, re.MULTILINE):
        rep.err(path, "missing section '## My explanation'")
    return fm


def check_roadmap(subject: Path, concepts: dict[str, dict], rep: Report) -> None:
    path = subject / "roadmap.md"
    if not path.is_file():
        rep.err(path, "missing roadmap")
        return
    note = load(path, rep)
    if not note:
        return
    fm, body = note
    if fm.get("subject") != subject.name:
        rep.err(path, f"subject '{fm.get('subject')}' does not match folder '{subject.name}'")
    version = fm.get("version")
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        rep.err(path, "version must be an integer >= 1")
    if not re.search(r"^## Changelog[ \t]*$", body, re.MULTILINE):
        rep.err(path, "missing section '## Changelog'")

    lines = body.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("Project idea:") and not line[len("Project idea:"):].strip():
            rep.err(path, "empty 'Project idea:' line (write the idea or remove the line)")
        if line.startswith("Practice check:") and not line[len("Practice check:"):].strip():
            rep.err(path, "empty 'Practice check:' line (say what the learner shows, and to whom)")
        if line.startswith("Exam:") and not EXAM_LINE_RE.match(line):
            rep.err(path, f"stage exam line must be 'Exam: —' or 'Exam: passed YYYY-MM-DD (NN%)': {line.strip()}")
        if line.startswith("### Milestone"):
            proof = lines[i + 1] if i + 1 < len(lines) else ""
            if not PROOF_LINE_RE.match(proof):
                rep.err(path, f"'{line.strip()}' needs a next line like "
                              f"'Proof: quiz · Result: —' or '… · Result: passed YYYY-MM-DD (NN%)'")
            elif proof.startswith("Proof: practice"):
                block = []
                for nxt in lines[i + 2:]:
                    if nxt.startswith("#"):
                        break
                    block.append(nxt)
                if not any(b.startswith("Practice check:") for b in block):
                    rep.err(path, f"'{line.strip()}' has a practice proof but no 'Practice check: …' line")

    seen: set[str] = set()
    for line in body.splitlines():
        if not CHECKBOX_LINE_RE.match(line):
            continue
        m = NODE_RE.match(line)
        if not m:
            rep.err(path, f"malformed node line (want '- [ ] [[id]] · depth · status'): {line.strip()}")
            continue
        node_id, depth = m["id"].strip(), m["depth"].strip()
        if node_id in seen:
            rep.err(path, f"node {node_id} appears more than once")
        seen.add(node_id)
        if depth not in NODE_DEPTHS:
            rep.err(path, f"node {node_id}: depth must be one of {sorted(NODE_DEPTHS)}")
        if m["status"] not in NODE_STATUS:
            rep.err(path, f"node {node_id}: status must be one of {sorted(NODE_STATUS)}")
        if node_id not in concepts:
            rep.err(path, f"node {node_id} has no concept note")
        elif concepts[node_id].get("depth") != depth:
            rep.err(path, f"node {node_id}: depth '{depth}' differs from concept note "
                          f"'{concepts[node_id].get('depth')}'")
    for concept_id in sorted(set(concepts) - seen):
        rep.err(subject / "concepts" / f"{concept_id}.md", "concept is not on the roadmap")

    for node_id, old, new in sync_markers(subject).changes:
        rep.err(path, f"stale marker for {node_id}: {old} → {new} (run render_roadmap.py)")


def check_project(path: Path, subject: Path, concepts: dict, rep: Report) -> dict | None:
    """Project record (§5.10). Returns the frontmatter so the caller can count active projects."""
    note = load(path, rep)
    if not note:
        return None
    fm, body = note
    for key in PROJECT_KEYS:
        if key not in fm:
            rep.err(path, f"missing key '{key}'")
    if fm.get("id") != path.stem:
        rep.err(path, f"id '{fm.get('id')}' does not match filename")
    if fm.get("subject") != subject.name:
        rep.err(path, f"subject '{fm.get('subject')}' does not match folder '{subject.name}'")
    for key, allowed in (("kind", PROJECT_KINDS), ("status", PROJECT_STATUS), ("scaffold", SCAFFOLDS)):
        if fm.get(key) not in allowed:
            rep.err(path, f"{key} must be one of {sorted(allowed)}")
    if fm.get("kind") == "milestone" and not fm.get("milestone"):
        rep.err(path, "milestone project needs 'milestone' (e.g. \"1.2\")")
    elif fm.get("milestone") is not None and not isinstance(fm["milestone"], str):
        rep.err(path, "milestone must be quoted, e.g. \"1.10\" (unquoted it reads as the number 1.1)")
    if fm.get("kind") == "stage" and not isinstance(fm.get("stage"), int):
        rep.err(path, "stage project needs 'stage' (a number)")
    ids = fm.get("concepts")
    if not isinstance(ids, list) or not ids:
        rep.err(path, "concepts must be a non-empty list of concept ids")
    else:
        for cid in ids:
            if cid not in concepts:
                rep.err(path, f"unknown concept '{cid}'")
    if not is_date(fm.get("started")):
        rep.err(path, "started must be a YYYY-MM-DD date")
    finished = fm.get("finished")
    if finished is not None and not is_date(finished):
        rep.err(path, "finished must be a YYYY-MM-DD date or null")
    if fm.get("status") == "done" and finished is None:
        rep.err(path, "done project needs a finished date")
    if is_date(finished) and is_date(fm.get("started")) and finished < fm["started"]:
        rep.err(path, "finished is before started")
    hints = fm.get("hints_max")
    if not isinstance(hints, int) or isinstance(hints, bool) or not 0 <= hints <= 4:
        rep.err(path, "hints_max must be 0-4 (highest hint level used)")
    work = fm.get("work")
    if work is not None and not (rep.root / str(work)).is_dir():
        rep.err(path, f"work folder does not exist: {work}")
    for heading in PROJECT_SECTIONS:
        if not re.search(rf"^{re.escape(heading)}[ \t]*$", body, re.MULTILINE):
            rep.err(path, f"missing section '{heading}'")
    return fm


def check_session_log(path: Path, subject: Path, rep: Report) -> None:
    m = SESSION_NAME_RE.match(path.name)
    if not m or m["skill"] not in SKILLS:
        rep.err(path, "session log name must be YYYY-MM-DD-<skill>[-N].md")
        return
    note = load(path, rep)
    if not note:
        return
    fm, _ = note
    if not is_date(fm.get("date")) or str(fm["date"]) != m["date"]:
        rep.err(path, "date must be a YYYY-MM-DD date matching the filename")
    if fm.get("subject") != subject.name:
        rep.err(path, f"subject '{fm.get('subject')}' does not match folder '{subject.name}'")
    if fm.get("skill") != m["skill"]:
        rep.err(path, "skill must match the filename")
    if not isinstance(fm.get("agent"), str) or not fm["agent"].strip():
        rep.err(path, "agent must be set (e.g. claude-code, codex)")
    dur = fm.get("duration_min")
    if isinstance(dur, bool) or not isinstance(dur, int) or dur < 0:
        rep.err(path, "duration_min must be a non-negative integer")


def check_exam(path: Path, subject: Path, rep: Report) -> None:
    """Exam report (§5.7), written by cairn.py record-exam."""
    m = EXAM_NAME_RE.match(path.name)
    if not m:
        rep.err(path, "exam report name must be YYYY-MM-DD-stage-<n>[-N].md, YYYY-MM-DD-final[-N].md "
                      "or YYYY-MM-DD-retention[-N].md")
        return
    note = load(path, rep)
    if not note:
        return
    fm, _ = note
    if not is_date(fm.get("date")) or str(fm["date"]) != m["date"]:
        rep.err(path, "date must be a YYYY-MM-DD date matching the filename")
    if fm.get("subject") != subject.name:
        rep.err(path, f"subject '{fm.get('subject')}' does not match folder '{subject.name}'")
    if fm.get("type") != m["type"]:
        rep.err(path, "type must match the filename")
    if m["type"] == "stage" and (not isinstance(fm.get("stage"), int) or str(fm["stage"]) != m["stage"]):
        rep.err(path, "a stage exam needs an integer stage matching the filename")
    score = fm.get("score")
    if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 100:
        rep.err(path, "score must be an integer 0-100")
    if not isinstance(fm.get("passed"), bool):
        rep.err(path, "passed must be true or false")


def check_text(path: Path, link_targets: set[str], rep: Report) -> None:
    """Wikilinks resolve; no unfilled template placeholders."""
    text = FENCE_RE.sub("", path.read_text(encoding="utf-8"))
    for placeholder in sorted(set(PLACEHOLDER_RE.findall(text))):
        rep.err(path, f"unfilled template placeholder {placeholder}")
    if text.startswith("---\n") and YAML_ALIAS_RE.search(text.split("\n---\n", 1)[0]):
        rep.err(path, "frontmatter uses YAML anchors/aliases (&id/*id), which Obsidian can't read")
    for raw in WIKILINK_RE.findall(text):
        target = re.split(r"[|#]", raw, maxsplit=1)[0].strip()
        if not target:
            continue  # same-note heading link
        name = target.rsplit("/", 1)[-1]
        if name not in link_targets and f"{name}.md" not in link_targets:
            rep.err(path, f"broken wikilink [[{raw}]]")


def visible_files(folder: Path):
    """Files under folder, skipping dot-files and folders starting with '.' or '_'."""
    for p in sorted(folder.rglob("*")):
        rel = p.relative_to(folder).parts
        if any(part.startswith((".", "_")) for part in rel[:-1]) or rel[-1].startswith("."):
            continue
        if p.is_file():
            yield p


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("subject", nargs="?")
    args = ap.parse_args()

    root = data_home()
    rep = Report(root)
    vault = root / "vault"
    all_subjects = sorted(p for p in subjects_dir().iterdir()
                          if p.is_dir() and not p.name.startswith((".", "_"))) \
        if subjects_dir().is_dir() else []
    if args.subject:
        if args.subject not in {p.name for p in all_subjects}:
            print(f"ERROR no subject '{args.subject}' in {subjects_dir()}")
            return 1
        subjects = [subjects_dir() / args.subject]
    else:
        subjects = all_subjects

    learner = vault / "_learner.md"
    if all_subjects and not learner.is_file():
        rep.err(learner, "missing learner file")

    # Obsidian resolves links to any file outside dot-folders (e.g. .obsidian), _archive included.
    vault_files = [p for p in vault.rglob("*") if p.is_file()
                   and not any(part.startswith(".") for part in p.relative_to(vault).parts)] \
        if vault.is_dir() else []
    link_targets = {p.name for p in vault_files} | {p.stem for p in vault_files if p.suffix == ".md"}

    # Concept ids must be unique across the whole vault, not just the checked subject.
    id_owner: dict[str, Path] = {}
    for subject in all_subjects:
        for path in sorted((subject / "concepts").glob("*.md")):
            if path.stem in id_owner:
                rep.err(path, f"duplicate concept id '{path.stem}' (also {id_owner[path.stem]})")
            else:
                id_owner[path.stem] = path.relative_to(root)

    for subject in subjects:
        check_profile(subject, rep)
        concepts = {}
        for path in sorted((subject / "concepts").glob("*.md")):
            fm = check_concept(path, subject, rep)
            if fm is not None:
                concepts[path.stem] = fm
        check_roadmap(subject, concepts, rep)
        active = [p for p in sorted((subject / "projects").glob("*.md"))
                  if (fm := check_project(p, subject, concepts, rep)) and fm.get("status") == "active"]
        if len(active) > 1:
            rep.err(active[1], f"more than one active project in '{subject.name}' (also {active[0].name})")
        for path in sorted((subject / "sessions").glob("*.md")):
            check_session_log(path, subject, rep)
        for path in sorted((subject / "exams").glob("*.md")):
            check_exam(path, subject, rep)
        if (subject / LOG_NAME).is_file():
            try:
                for cid in rebuild(subject, write=False):
                    rep.err(subject / "concepts" / f"{cid}.md",
                            f"review fields differ from {LOG_NAME}; run cairn.py rebuild {subject.name}")
            except (ValueError, KeyError, FrontmatterError) as e:
                rep.err(subject / LOG_NAME, str(e))
        for path in visible_files(subject):
            if path.suffix == ".md":
                check_text(path, link_targets, rep)
    if learner.is_file() and not args.subject:
        check_text(learner, link_targets, rep)

    for line in rep.errors:
        print(line)
    if not rep.errors:
        print("OK")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
