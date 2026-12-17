#!/usr/bin/env python3
"""Build the learner's progress dashboard: one self-contained vault/dashboard.html.

Usage: dashboard.py [--open | --summary] [--date YYYY-MM-DD]

Reads every active subject (profile, roadmap, concept frontmatter, "My mistakes", session log
filenames), puts the result as JSON into templates/dashboard.html, writes vault/dashboard.html
and prints its file:// URL. --open also opens it in the default browser. --summary writes nothing
and prints the same progress as a few plain lines, for a chat answer on any device.
Spec: docs/superpowers/specs/2026-12-01-dashboard-design.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import urllib.parse
import webbrowser
from pathlib import Path

from cairn_common import (FrontmatterError, fail, load_config, parse_date, read_note, data_home,
                          subjects_dir, today)
from due import deadline, due_items, subject_status
from record_review import LOG_NAME, read_log
from render_roadmap import NODE_RE

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "dashboard.html"
PLACEHOLDER = "/*CAIRN_DATA*/"
EDITORS = ("obsidian", "vscode")
DONE = {"known", "tested-out"}
MAX_MISTAKES = 6

STAGE_RE = re.compile(r"^## Stage (\d+): (.+)$")
MILESTONE_RE = re.compile(r"^### Milestone ([\d.]+): (.+)$")
PROOF_RE = re.compile(r"^Proof: (.+?) · Result: (.+)$")
EXAM_RE = re.compile(r"^Exam: (.+)$")
IDEA_RE = re.compile(r"^Project idea: (.+)$")
CHECKBOX_RE = re.compile(r"^\s*- \[([ xX])\] ")
MD_LINK_RE = re.compile(r"^\[([^\]]+)\]\(([^)\s]+)\)\s*(.*)$")  # a link, then an optional note
RESOURCE_RE = re.compile(r"resource: \[([^\]]+)\]\((https?://[^)\s]+)\)")  # web links only: never javascript:
SESSION_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-.+\.md$")


def parse_roadmap(text: str) -> list[dict]:
    """Stages → milestones → nodes, in file order. Text outside a stage is ignored."""
    stages: list[dict] = []
    stage = milestone = None
    for line in text.splitlines():
        if m := STAGE_RE.match(line):
            stage = {"n": int(m[1]), "title": m[2].strip(), "exam": "", "idea": "", "milestones": []}
            stages.append(stage)
            milestone = None
        elif line.startswith("## "):  # any other level-2 heading (e.g. "## Changelog") ends a stage
            stage = milestone = None
        elif stage and milestone is None and (m := EXAM_RE.match(line)):
            stage["exam"] = m[1].strip()
        elif stage and (m := IDEA_RE.match(line)):
            (milestone or stage)["idea"] = m[1].strip()
        elif stage and (m := MILESTONE_RE.match(line)):
            milestone = {"id": m[1], "title": m[2].strip(), "proof": "", "result": "", "idea": "", "nodes": []}
            stage["milestones"].append(milestone)
        elif milestone and (m := PROOF_RE.match(line)):
            milestone["proof"], milestone["result"] = m[1].strip(), m[2].strip()
        elif milestone and (m := NODE_RE.match(line)):
            r = RESOURCE_RE.search(m["rest"])
            milestone["nodes"].append({"id": m["id"].strip(), "depth": m["depth"].strip(),
                                       "resource": {"label": r[1], "url": r[2]} if r else None})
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


def _iso(value) -> str | None:
    return value.isoformat() if isinstance(value, dt.date) else None


def concept_details(fm: dict, body: str) -> dict:
    """What the roadmap page's detail panel shows: schedule, key ideas, the learner's words, sources."""
    bullets = lambda name: [l[2:].strip() for l in section(body, name) if l.startswith("- ")]
    conf = fm.get("confidence")
    title = fm.get("title")
    return {"title": title.strip() if isinstance(title, str) and title.strip() else None,
            "last_reviewed": _iso(fm.get("last_reviewed")), "next_review": _iso(fm.get("next_review")),
            "pass_streak_start": _iso(fm.get("pass_streak_start")),
            "explain_back_passed": _iso(fm.get("explain_back_passed")),
            "confidence": conf if isinstance(conf, int) and not isinstance(conf, bool) else None,
            # "(core)" may lead (template) or trail (older notes) the idea
            "key_ideas": [{"text": t.removeprefix("(core)").removesuffix("(core)").strip(),
                           "core": t.startswith("(core)") or t.endswith("(core)")} for t in bullets("Key ideas")],
            "explanation": "\n".join(section(body, "My explanation")).strip(),
            "misconceptions": bullets("Common misconceptions"),
            "mistakes": bullets("My mistakes"),
            "corrections": bullets("Corrections"),
            "sources": [x for x in fm.get("sources") or [] if isinstance(x, str) and re.match(r"https?://", x)]}


def exercise_links(body: str, note_dir: Path, editor: str) -> list[dict]:
    """"Exercises" bullets; a [label](path) relative to the note becomes an editor link."""
    out = []
    for line in section(body, "Exercises"):
        if not line.startswith("- "):
            continue
        text = line[2:].strip()
        m = MD_LINK_RE.match(text)
        if not m:
            out.append({"label": text, "link": None, "note": ""})
        elif re.match(r"https?://", m[2]):
            out.append({"label": m[1], "link": m[2], "note": m[3]})
        else:
            target = (note_dir / urllib.parse.unquote(m[2])).resolve()
            out.append({"label": m[1], "link": note_link(target, editor), "note": m[3]})
    return out


def _field(lines: list[str], name: str) -> str:
    for line in lines:
        if line.startswith(f"{name}:"):
            return line.split(":", 1)[1].strip()  # verbatim: "#" is ordinary text here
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


def note_link(path: Path, editor: str) -> str:
    if editor == "obsidian":
        return "obsidian://open?path=" + urllib.parse.quote(str(path), safe="")
    if editor == "vscode":
        return "vscode://file" + urllib.parse.quote(str(path))
    raise ValueError(f"unknown editor {editor!r} (expected one of {', '.join(EDITORS)})")


def _concept(path: Path) -> tuple[dict, str]:
    try:
        return read_note(path)
    except (OSError, FrontmatterError) as e:
        print(f"WARN {path}: {e} (shown as new; run validate.py)", file=sys.stderr)
        return {}, ""


def project_data(subject_dir: Path, stages: list[dict], profile_fm: dict, goal_type: str,
                 editor: str, capstone: str = "") -> dict:
    """Project records (§5.10) plus the projects that are ready to start (§7.8)."""
    setting = profile_fm.get("projects") or ("milestone" if goal_type in ("build", "mastery") else "stage")
    items = []
    for path in sorted((subject_dir / "projects").glob("*.md")):
        fm, body = _concept(path)  # same tolerant read: a broken record warns, never crashes
        if not fm:
            continue
        steps = [(m[1] != " ", line[m.end():].strip()) for line in section(body, "Checklist")
                 if (m := CHECKBOX_RE.match(line))]
        text = lambda name: "\n".join(section(body, name)).strip()
        bullets = lambda name: [l[2:].strip() for l in section(body, name) if l.startswith("- ")]
        items.append({"id": fm.get("id", path.stem), "kind": fm.get("kind"),
                      "milestone": None if fm.get("milestone") is None else str(fm["milestone"]),
                      "stage": fm.get("stage"), "status": fm.get("status"), "scaffold": fm.get("scaffold"),
                      "started": _iso(fm.get("started")), "finished": _iso(fm.get("finished")),
                      "steps": len(steps), "steps_done": sum(done for done, _ in steps),
                      "link": note_link(path, editor), "concepts": fm.get("concepts") or [],
                      "hints_max": fm.get("hints_max"), "brief": text("Brief"),
                      "criteria": bullets("Acceptance criteria"),
                      "checklist": [{"done": done, "text": t} for done, t in steps],
                      "log": bullets("Log"), "defence": text("Defence"), "result": text("Result")})
    done = {(i["kind"], i["milestone"] if i["kind"] == "milestone" else i["stage"])
            for i in items if i["status"] == "done"}

    def taught(ms: dict) -> bool:
        required = [n for n in ms["nodes"] if n["depth"] != "optional"]
        return bool(required) and all(n["status"] != "new" for n in required)

    ready = []
    if setting != "off":
        for st in stages:
            if setting == "milestone":
                ready += [{"kind": "milestone", "ref": ms["id"], "title": ms["title"]}
                          for ms in st["milestones"] if taught(ms) and ("milestone", ms["id"]) not in done]
            if st["milestones"] and all(taught(ms) for ms in st["milestones"]) and ("stage", st["n"]) not in done:
                ready.append({"kind": "stage", "ref": str(st["n"]), "title": st["title"]})
    return {"setting": setting, "scaffold": profile_fm.get("scaffold"), "capstone": capstone,
            "items": items, "ready": ready}


def review_stats(subject_dir: Path, day: dt.date) -> dict:
    """From reviews.jsonl: this week vs last week, and how often each confidence level was right."""
    try:
        events = [e for e in read_log(subject_dir / LOG_NAME) if e.get("type") == "review"]
    except (ValueError, KeyError):  # a broken log is validate's job to report
        events = []
    first = {}
    for e in events:
        first.setdefault(e["concept"], e["date"])

    def week(end: dt.date) -> dict:
        lo, hi = (end - dt.timedelta(days=6)).isoformat(), end.isoformat()
        here = [e for e in events if lo <= e["date"] <= hi]
        sessions = sum(lo <= m[1] <= hi for p in (subject_dir / "sessions").glob("*.md")
                       if (m := SESSION_RE.match(p.name)))
        return {"reviews": len(here), "passed": sum(e["rating"] >= 2 for e in here), "sessions": sessions,
                "started": sum(lo <= d <= hi for d in first.values())}

    calibration = []
    for level in (1, 2, 3, 4):
        rated = [e for e in events if e.get("confidence") == level]
        calibration.append({"confidence": level, "n": len(rated), "right": sum(e["rating"] >= 2 for e in rated)})
    return {"week": week(day), "last_week": week(day - dt.timedelta(days=7)), "calibration": calibration,
            "confident_wrong": sum((e.get("confidence") or 0) >= 3 and e["rating"] == 1 for e in events)}


def exam_history(subject_dir: Path) -> list[dict]:
    """Exam reports (§5.7), newest first."""
    out = []
    for path in sorted((subject_dir / "exams").glob("*.md"), reverse=True):
        try:
            fm = read_note(path)[0]
        except (OSError, FrontmatterError):
            continue
        out.append({"date": _iso(fm.get("date")), "type": fm.get("type"), "stage": fm.get("stage"),
                    "score": fm.get("score"), "passed": fm.get("passed") is True})
    return out


def subject_data(subject_dir: Path, day: dt.date, editor: str) -> dict:
    try:
        profile_fm, profile_body = read_note(subject_dir / "_profile.md")
    except (OSError, FrontmatterError):
        profile_fm, profile_body = {}, ""
    roadmap = subject_dir / "roadmap.md"
    stages = parse_roadmap(roadmap.read_text(encoding="utf-8")) if roadmap.is_file() else []
    week = [day + dt.timedelta(days=i) for i in range(1, 8)]
    forecast = dict.fromkeys(week, 0)
    mistakes, fixed, here = [], 0, None
    nodes = []
    for stage in stages:
        for ms in stage["milestones"]:
            for node in ms["nodes"]:
                path = subject_dir / "concepts" / f"{node['id']}.md"
                fm, body = _concept(path)
                status = fm.get("status") if isinstance(fm.get("status"), str) else "new"
                node.update(status=status, needs_review=fm.get("needs_review") is True,
                            link=note_link(path, editor), **concept_details(fm, body),
                            exercises=exercise_links(body, path.parent, editor))
                if fm.get("next_review") in forecast:
                    forecast[fm["next_review"]] += 1
                open_items, n_fixed = parse_mistakes(body)
                mistakes += [{"concept": node["id"], "text": text} for text in open_items]
                fixed += n_fixed
                if here is None and node["depth"] == "core" and status == "new":
                    here = stage["n"]
                nodes.append(node)
            required = [n for n in ms["nodes"] if n["depth"] != "optional"]
            ms["ready"] = (bool(required) and all(n["status"] in DONE for n in required)
                           and ms["result"] == "—")
    mistakes.sort(key=lambda m: m["text"][:10], reverse=True)
    goal = section(profile_body, "Goal")
    goal_type = _field(goal, "type").split(" #")[0].strip()
    capstone = _field(goal, "capstone").split(" #")[0].strip()
    return {"id": subject_dir.name, **profile_fields(profile_body),
            "projects": project_data(subject_dir, stages, profile_fm, goal_type, editor, capstone),
            "due_today": len(due_items(subject_dir, day)), "here": here, "stages": stages,
            "mistakes_open": mistakes[:MAX_MISTAKES], "mistakes_fixed": fixed,
            "started": sum(n["status"] != "new" for n in nodes), "total": len(nodes),
            "stats": review_stats(subject_dir, day), "exams": exam_history(subject_dir),
            **({"deadline": end.isoformat(), "days_left": (end - day).days}
               if (end := deadline(subject_dir)) else {}),
            "forecast": [{"date": d.isoformat(), "count": c} for d, c in forecast.items()]}


def learner_language() -> str:
    """The code under '## Language' in vault/_learner.md (default en): the dashboard's first language."""
    try:
        body = (data_home() / "vault" / "_learner.md").read_text(encoding="utf-8")
    except OSError:
        return "en"
    words = " ".join(section(body, "Language")).split()
    return words[0].lower() if words else "en"


def vault_data(day: dt.date, editor: str) -> dict:
    root = subjects_dir()
    every = sorted(d for d in root.iterdir() if d.is_dir() and d.name[0] not in "_.") \
        if root.is_dir() else []
    subjects = [subject_data(d, day, editor) for d in every if subject_status(d) == "active"]
    resting = [{"id": d.name, "status": st} for d in every if (st := subject_status(d)) in ("paused", "archived")]
    days = session_days(every)  # the habit is the learner's: paused subjects still count
    streak, longest = streaks(days, day)
    return {"generated": day.isoformat(), "language": learner_language(), "home": sorted({str(data_home()), str(data_home().resolve())}),  # links may use either
            "known_gap": load_config()["mastery"]["known_min_gap_days"],
            "review_days": load_config()["deadline"]["review_days"], "resting": resting,
            "effort": {"days": {d.isoformat(): n for d, n in sorted(days.items())},
                       "streak": streak, "longest": longest, "sessions": sum(days.values()),
                       "mistakes_fixed": sum(s["mistakes_fixed"] for s in subjects),
                       "started": sum(s["started"] for s in subjects),
                       "total": sum(s["total"] for s in subjects)},
            "subjects": subjects}


def summary(data: dict) -> str:
    """The dashboard as a few plain lines, for a chat answer to "how am I doing?" (any device)."""
    e = data["effort"]
    out = [f"today={data['generated']} streak={e['streak']} longest={e['longest']} sessions={e['sessions']} "
           f"language={data['language']}"]
    for s in data["subjects"]:
        nodes = [n for st in s["stages"] for ms in st["milestones"] for n in ms["nodes"]]
        name = lambda n: n.get("title") or n["id"]
        count = lambda *sts: sum(n["status"] in sts for n in nodes)
        wk, last = s["stats"]["week"], s["stats"]["last_week"]
        out.append(f"subject={s['id']} goal=\"{s['goal']}\" known={count(*DONE)} learning={count('learning')} "
                   f"new={count('new')} due_today={s['due_today']} sessions_this_week={wk['sessions']} "
                   f"sessions_last_week={last['sessions']}" + (f" days_left={s['days_left']}" if "days_left" in s else ""))
        for st in s["stages"]:
            ms = next((m for m in st["milestones"] if m["result"] == "—"), None)
            if ms:
                req = [n for n in ms["nodes"] if n["depth"] != "optional"]
                out.append(f"  now: stage {st['n']} \"{st['title']}\", milestone {ms['id']} \"{ms['title']}\" "
                           f"{sum(n['status'] in DONE for n in req)}/{len(req)} done, proof {ms['proof']}")
                break
        ready = [f"checkpoint {m['id']}" for st in s["stages"] for m in st["milestones"] if m["ready"]]
        ready += [f"exam stage {st['n']}" for st in s["stages"] if st["milestones"] and st.get("exam") == "—"
                  and all(m["result"].startswith("passed") for m in st["milestones"])]
        ready += [f"project {r['kind']} {r['ref']}" for r in s["projects"]["ready"]]
        if ready:
            out.append("  ready: " + ", ".join(ready))
        for p in s["projects"]["items"]:
            if p["status"] == "active":
                out.append(f"  project: {p['id']} active, {p['steps_done']}/{p['steps']} steps")
        by_id = {n["id"]: n for n in nodes}
        for m in s["mistakes_open"][:3]:
            out.append(f"  watch: {m['text']} ({name(by_id[m['concept']]) if m['concept'] in by_id else m['concept']})")
        if s["start_with"]:
            out.append(f"  next: {s['start_with']}")
    out += [f"resting: {r['id']} ({r['status']})" for r in data["resting"]]
    if not data["subjects"]:
        out.append("no active subject yet")
    return "\n".join(out)


def render(data: dict, template: str) -> str:
    if PLACEHOLDER not in template:
        raise ValueError(f"template has no {PLACEHOLDER} placeholder")
    # "<" escaped so vault text can never close the <script> it sits in
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return template.replace(PLACEHOLDER, f"const DATA = {payload};", 1)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--open", action="store_true", help="also open the page in the browser")
    ap.add_argument("--date", type=parse_date, help="treat this as today (default: today)")
    ap.add_argument("--summary", action="store_true", help="print a plain-text summary instead; write nothing")
    args = ap.parse_args()

    editor = load_config().get("dashboard", {}).get("editor", "vscode")
    if editor not in EDITORS:
        fail(f"config dashboard.editor must be one of {', '.join(EDITORS)}, not {editor!r}")
    out = data_home() / "vault" / "dashboard.html"
    if not out.parent.is_dir():
        fail("no vault/ folder; run scripts/init.sh first")
    data = vault_data(args.date or today(), editor)
    if args.summary:
        print(summary(data))
        return 0
    html = render(data, TEMPLATE.read_text(encoding="utf-8"))
    out.write_text(html, encoding="utf-8")
    uri = out.as_uri()
    print(uri)
    if args.open:
        try:
            opened = webbrowser.open(uri)
        except Exception:  # noqa: BLE001 - any browser failure is only a warning
            opened = False
        if not opened:
            print("WARN could not open a browser; open the URL above", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
