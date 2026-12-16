#!/usr/bin/env python3
"""List due concepts, most urgent first (§9).

Usage: due.py (--subject S | --all) [--limit N] [--summary] [--date YYYY-MM-DD]

A concept is due when next_review <= today. Priority = (days overdue + 1) x depth weight
(core 3, working 2, optional 1); ties go to the older next_review, then the id.
Archived subjects are reviewed less often: a concept is due once its last interval has passed
twice (next_review + (next_review - last_reviewed)). Paused subjects are never due with --all.
Default output, one line per item, capped at --limit (default review.cap_per_session):
  id=<id> path=<path from repo root> next_review=<date> overdue=<days>
--summary prints one line per subject instead: subject=<s> due=<n> overdue_core=<n>
--all covers active and archived subjects; --subject lists the named subject whatever its status.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

from cairn_common import (FrontmatterError, fail, load_config, parse_date, read_note, data_home,
                          subjects_dir, today)

DEPTH_WEIGHT = {"core": 3, "working": 2, "optional": 1}


def due_items(subject_dir: Path, day: dt.date) -> list[dict]:
    archived = subject_status(subject_dir) == "archived"
    items = []
    for path in sorted((subject_dir / "concepts").glob("*.md")):
        try:
            fm, _ = read_note(path)
        except FrontmatterError as e:
            print(f"WARN {path}: {e} (skipped; run validate.py)", file=sys.stderr)
            continue
        nr, last = fm.get("next_review"), fm.get("last_reviewed")
        # Empty or null next_review means never reviewed: not due.
        if not isinstance(nr, dt.date):
            continue
        at = nr + (nr - last) if archived and isinstance(last, dt.date) else nr
        if at > day:
            continue
        overdue = (day - at).days
        items.append({"id": fm.get("id", path.stem), "path": path, "next_review": nr,
                      "overdue": overdue, "depth": fm.get("depth"),
                      "priority": (overdue + 1) * DEPTH_WEIGHT.get(fm.get("depth"), 1)})
    return items


def subject_status(subject_dir: Path) -> str | None:
    try:
        return read_note(subject_dir / "_profile.md")[0].get("status")
    except (OSError, FrontmatterError):
        return None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    which = ap.add_mutually_exclusive_group(required=True)
    which.add_argument("--subject", help="one subject, whatever its status")
    which.add_argument("--all", action="store_true", help="all active subjects")
    ap.add_argument("--limit", type=int, help="max items (default: review.cap_per_session)")
    ap.add_argument("--summary", action="store_true", help="counts per subject only")
    ap.add_argument("--date", type=parse_date, help="treat this as today (default: today)")
    args = ap.parse_args()

    day = args.date or today()
    root = data_home()
    if args.subject:
        subject_dir = subjects_dir() / args.subject
        if not subject_dir.is_dir():
            fail(f"no such subject: {args.subject}")
        subjects = [subject_dir]
    else:
        # shortcut: paused subjects are skipped entirely; the spec's opt-in reduced frequency
        # for them waits for a learner who asks.
        subjects = [d for d in sorted(subjects_dir().iterdir())
                    if d.is_dir() and d.name[0] not in "_." and subject_status(d) in ("active", "archived")]

    per_subject = {d.name: due_items(d, day) for d in subjects}

    if args.summary:
        for name, items in per_subject.items():
            overdue_core = sum(1 for i in items if i["depth"] == "core" and i["overdue"] > 0)
            print(f"subject={name} due={len(items)} overdue_core={overdue_core}")
        return

    limit = args.limit if args.limit is not None else load_config()["review"]["cap_per_session"]
    items = [i for items in per_subject.values() for i in items]
    items.sort(key=lambda i: (-i["priority"], i["next_review"], i["id"]))
    for i in items[:limit]:
        print(f"id={i['id']} path={i['path'].relative_to(root)} "
              f"next_review={i['next_review'].isoformat()} overdue={i['overdue']}")


if __name__ == "__main__":
    main()
