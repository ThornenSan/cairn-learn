#!/usr/bin/env python3
"""Apply a graded review to a concept note and update its FSRS schedule (design spec §5.4, §9).

Usage: record_review.py <concept-path> --rating 1-4 [--confidence N] [--explain-back] [--date YYYY-MM-DD]

Writes only script-owned fields: fsrs, last_reviewed, next_review, needs_review,
pass_streak_start, explain_back_passed (and confidence when given). Never changes status.
Prints: id=<id> rating=<r> next_review=<date> needs_review=<bool> known_eligible=<bool>
"""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

from fsrs import Card, Rating, Scheduler

from cairn_common import FrontmatterError, fail, load_config, parse_date, read_note, today, write_note

PASSED_STATUSES = {"known", "tested-out"}
PASS_MIN_RATING = 2           # Hard or better counts as a pass
EXPLAIN_BACK_MIN_RATING = 3   # an explain-back is accepted at Good or better

# Daily granularity: no minute-level (re)learning steps; deterministic intervals.
SCHEDULER = Scheduler(learning_steps=(), relearning_steps=(), enable_fuzzing=False)


def review_moment(day: dt.date) -> dt.datetime:
    """FSRS works on datetimes; reviews are pinned to noon UTC of the review day."""
    return dt.datetime.combine(day, dt.time(12), tzinfo=dt.timezone.utc)


def known_eligible(fm: dict, day: dt.date, min_gap_days: int) -> bool:
    start = fm.get("pass_streak_start")
    if start is None or (day - start).days < min_gap_days:
        return False
    return fm.get("depth") != "core" or fm.get("explain_back_passed") is not None


def apply_review(fm: dict, rating: int, day: dt.date, confidence: int | None,
                 explain_back: bool) -> None:
    last = fm.get("last_reviewed")
    if isinstance(last, dt.date) and day < last:
        raise ValueError(f"review date {day} is before last_reviewed {last}")

    card = Card.from_dict(fm["fsrs"]) if fm.get("fsrs") else Card()
    card, _ = SCHEDULER.review_card(card, Rating(rating), review_moment(day))

    passed = rating >= PASS_MIN_RATING
    fm["fsrs"] = card.to_dict()
    fm["last_reviewed"] = day
    fm["next_review"] = card.due.date()
    if confidence is not None:
        fm["confidence"] = confidence
    if not passed and fm.get("status") in PASSED_STATUSES:
        fm["needs_review"] = True
    elif passed:
        fm["needs_review"] = False
    if not passed:
        fm["pass_streak_start"] = None
    elif fm.get("pass_streak_start") is None:
        fm["pass_streak_start"] = day
    if explain_back and rating >= EXPLAIN_BACK_MIN_RATING:
        fm["explain_back_passed"] = day


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", type=Path, help="concept note path")
    ap.add_argument("--rating", type=int, required=True, choices=range(1, 5), metavar="1-4")
    ap.add_argument("--confidence", type=int, choices=range(1, 5), metavar="1-4")
    ap.add_argument("--explain-back", action="store_true", help="this rating grades an explain-back")
    ap.add_argument("--date", type=parse_date, help="review date (default: today)")
    args = ap.parse_args()

    if not args.path.is_file():
        fail(f"{args.path}: no such concept note")
    try:
        fm, body = read_note(args.path)
    except FrontmatterError as e:
        fail(f"{args.path}: {e}")
    for key in ("id", "depth", "status"):
        if key not in fm:
            fail(f"{args.path}: frontmatter is missing '{key}'")

    day = args.date or today()
    try:
        apply_review(fm, args.rating, day, args.confidence, args.explain_back)
    except (ValueError, KeyError, TypeError) as e:
        fail(f"{args.path}: {e}")
    write_note(args.path, fm, body)

    gap = load_config()["mastery"]["known_min_gap_days"]
    eligible = known_eligible(fm, day, gap)
    print(f"id={fm['id']} rating={args.rating} next_review={fm['next_review']} "
          f"needs_review={str(bool(fm.get('needs_review'))).lower()} "
          f"known_eligible={str(eligible).lower()}")


if __name__ == "__main__":
    main()
