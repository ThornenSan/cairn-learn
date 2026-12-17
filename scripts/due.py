#!/usr/bin/env python3
"""List due concepts, most urgent first (§9).

Usage: due.py (--subject S | --all) [--limit N] [--summary | --retrievability] [--date YYYY-MM-DD]

A concept is due when next_review <= today. Priority = (days overdue + 1) x depth weight
(core 3, working 2, optional 1); ties go to the older next_review, then the id.
Archived subjects are reviewed less often: a concept is due once its last interval has passed
twice (next_review + (next_review - last_reviewed)). Before a profile deadline, in its last
deadline.review_days days, every taught concept whose next_review falls after the deadline and
that wasn't reviewed in that period is due too (marked why=deadline), so all of it gets one
review before the date. Paused subjects are never due with --all.
Default output, one line per item, capped at --limit (default review.cap_per_session):
  id=<id> path=<path from repo root> next_review=<date> overdue=<days>[ why=deadline]
--summary prints one line per subject instead:
  subject=<s> due=<n> overdue_core=<n>[ deadline=<date> days_left=<n>]
--retrievability lists known and tested-out concepts by FSRS-predicted recall instead, lowest
first, whether due or not (for retention checks):
  id=<id> path=<path> recall=<0.00-1.00> depth=<depth>
--all covers active and archived subjects; --subject lists the named subject whatever its status.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

from cairn_common import (FrontmatterError, fail, load_config, parse_date, read_note, data_home,
                          safe_name, subjects_dir, today)

DEPTH_WEIGHT = {"core": 3, "working": 2, "optional": 1}


def profile(subject_dir: Path) -> tuple[dict, str]:
    try:
        return read_note(subject_dir / "_profile.md")
    except (OSError, FrontmatterError):
        return {}, ""


def subject_status(subject_dir: Path) -> str | None:
    return profile(subject_dir)[0].get("status")


def deadline(subject_dir: Path) -> dt.date | None:
    """The profile's Goal 'deadline:' line, if it holds a date."""
    m = re.search(r"^deadline:[ \t]*(\d{4}-\d{2}-\d{2})", profile(subject_dir)[1], re.MULTILINE)
    try:
        return dt.date.fromisoformat(m[1]) if m else None
    except ValueError:
        return None


def due_items(subject_dir: Path, day: dt.date) -> list[dict]:
    archived = subject_status(subject_dir) == "archived"
    end = deadline(subject_dir)
    period = None
    if end:
        start = end - dt.timedelta(days=load_config()["deadline"]["review_days"])
        period = start if start <= day <= end else None
    items = []
    for path in sorted((subject_dir / "concepts").glob("*.md")):
        try:
            fm, _ = read_note(path)
        except FrontmatterError as e:
            print(f"WARN {path}: {e} (skipped; run validate.py)", file=sys.stderr)
            continue
        if fm.get("status") == "new":
            continue  # untaught: a failed test-out may have graded it, but there's nothing to review yet
        nr, last = fm.get("next_review"), fm.get("last_reviewed")
        # Empty or null next_review means never reviewed: not due.
        if not isinstance(nr, dt.date):
            continue
        at = nr + (nr - last) if archived and isinstance(last, dt.date) else nr
        why = None
        if at > day:
            if not (period and nr > end and (not isinstance(last, dt.date) or last < period)):
                continue
            at, why = day, "deadline"
        overdue = (day - at).days
        items.append({"id": fm.get("id", path.stem), "path": path, "next_review": nr,
                      "overdue": overdue, "depth": fm.get("depth"), "why": why,
                      "priority": (overdue + 1) * DEPTH_WEIGHT.get(fm.get("depth"), 1)})
    return items


def recall_items(subject_dir: Path, day: dt.date) -> list[dict]:
    """Known and tested-out concepts with their FSRS-predicted recall on day."""
    from fsrs import Card
    from record_review import SCHEDULER, review_moment
    items = []
    for path in sorted((subject_dir / "concepts").glob("*.md")):
        try:
            fm, _ = read_note(path)
        except FrontmatterError:
            continue
        if fm.get("status") in ("known", "tested-out") and fm.get("fsrs"):
            recall = SCHEDULER.get_card_retrievability(Card.from_dict(fm["fsrs"]), review_moment(day))
            items.append({"id": fm.get("id", path.stem), "path": path, "recall": recall, "depth": fm.get("depth")})
    return items


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    which = ap.add_mutually_exclusive_group(required=True)
    which.add_argument("--subject", help="one subject, whatever its status")
    which.add_argument("--all", action="store_true", help="all active subjects")
    ap.add_argument("--limit", type=int, help="max items (default: review.cap_per_session)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--summary", action="store_true", help="counts per subject only")
    mode.add_argument("--retrievability", action="store_true",
                      help="known/tested-out concepts by predicted recall, lowest first")
    ap.add_argument("--date", type=parse_date, help="treat this as today (default: today)")
    args = ap.parse_args()

    day = args.date or today()
    root = data_home()
    if args.subject:
        subject_dir = subjects_dir() / safe_name(args.subject, "subject")
        if not subject_dir.is_dir():
            fail(f"no such subject: {args.subject}")
        subjects = [subject_dir]
    else:
        # shortcut: paused subjects are skipped entirely; the spec's opt-in reduced frequency
        # for them waits for a learner who asks.
        subjects = [d for d in sorted(subjects_dir().iterdir())
                    if d.is_dir() and d.name[0] not in "_." and subject_status(d) in ("active", "archived")]

    limit = args.limit if args.limit is not None else load_config()["review"]["cap_per_session"]
    if args.retrievability:
        ranked = sorted((i for d in subjects for i in recall_items(d, day)), key=lambda i: (i["recall"], i["id"]))
        for i in ranked[:limit]:
            print(f"id={i['id']} path={i['path'].relative_to(root)} recall={i['recall']:.2f} depth={i['depth']}")
        return

    per_subject = {d.name: due_items(d, day) for d in subjects}

    if args.summary:
        for name, items in per_subject.items():
            overdue_core = sum(1 for i in items if i["depth"] == "core" and i["overdue"] > 0)
            end = deadline(subjects_dir() / name)
            extra = f" deadline={end} days_left={(end - day).days}" if end else ""
            print(f"subject={name} due={len(items)} overdue_core={overdue_core}{extra}")
        return

    items = [i for items in per_subject.values() for i in items]
    items.sort(key=lambda i: (-i["priority"], i["next_review"], i["id"]))
    for i in items[:limit]:
        print(f"id={i['id']} path={i['path'].relative_to(root)} "
              f"next_review={i['next_review'].isoformat()} overdue={i['overdue']}"
              + (f" why={i['why']}" if i["why"] else ""))


if __name__ == "__main__":
    main()
