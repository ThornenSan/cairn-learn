#!/usr/bin/env python3
"""Apply a graded review to a concept note and update its FSRS schedule (design spec §5.4, §9).

Usage: record_review.py <concept-path> --rating 1-4 [--confidence N] [--explain-back]
                        [--skill NAME] [--date YYYY-MM-DD]

Appends the review to the subject's append-only log (reviews.jsonl, spec §21.4), then writes
the script-owned fields, which are a cache of that log: fsrs, last_reviewed, next_review,
needs_review, pass_streak_start, explain_back_passed (and confidence when given).
Never changes status. `rebuild` recomputes the cache from the log. Several reviews of one
concept on one day count as one scheduling step, at that day's lowest rating.
Prints: id=<id> rating=<r> next_review=<date> needs_review=<bool> known_eligible=<bool>
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import uuid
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


def _card_id(concept_id: str | None) -> int | None:
    return int(hashlib.sha1(concept_id.encode()).hexdigest()[:12], 16) if concept_id else None


def apply_review(fm: dict, rating: int, day: dt.date, confidence: int | None,
                 explain_back: bool) -> None:
    last = fm.get("last_reviewed")
    if isinstance(last, dt.date) and day < last:
        raise ValueError(f"review date {day} is before last_reviewed {last}")

    # a new card's id comes from the concept id, so replaying the log (rebuild) gives the same card
    card = Card.from_dict(fm["fsrs"]) if fm.get("fsrs") else Card(card_id=_card_id(fm.get("id")))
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


LOG_NAME = "reviews.jsonl"
CACHE_FIELDS = ("fsrs", "last_reviewed", "next_review", "needs_review", "pass_streak_start",
                "explain_back_passed", "confidence")
DATE_FIELDS = ("last_reviewed", "next_review", "pass_streak_start", "explain_back_passed")


def log_path(concept_path: Path) -> Path:
    """subjects/<s>/concepts/<id>.md -> subjects/<s>/reviews.jsonl"""
    return concept_path.parent.parent / LOG_NAME


def read_log(path: Path) -> list[dict]:
    """Events deduplicated by id (merged logs may repeat lines), in (date, at) order."""
    if not path.is_file():
        return []
    events = {}
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                e = json.loads(line)
            except json.JSONDecodeError as err:
                raise ValueError(f"{path}:{n}: not a JSON line ({err})") from err
            events[e["id"]] = e
    return sorted(events.values(), key=lambda e: (e["date"], e["at"], e["id"]))


def append_event(path: Path, event: dict) -> None:
    event = {"id": uuid.uuid4().hex, "at": dt.datetime.now(dt.timezone.utc).isoformat(), **event}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, default=str, ensure_ascii=False) + "\n")


def replay(events: list[dict]) -> dict:
    """One concept's cache fields from its events: the first snapshot, then every review."""
    fm: dict = {"id": events[0]["concept"], "fsrs": {}, "needs_review": False, "confidence": None,
                **{k: None for k in DATE_FIELDS}}
    snapshot = next((e for e in events if e["type"] == "snapshot"), None)
    if snapshot:  # later snapshots (two devices' first reviews, merged) are ignored
        fm.update(snapshot["state"])
    for k in DATE_FIELDS:
        if isinstance(fm.get(k), str):
            fm[k] = parse_date(fm[k])
    # One scheduling step per day: a session grades a concept several times, and FSRS would
    # stack same-day passes into a long interval. The day's lowest grade counts, so a fail
    # anywhere that day is a lapse; an explain-back accepted that day still counts.
    days: dict[str, list[dict]] = {}
    for e in events:
        if e["type"] == "review":
            days.setdefault(e["date"], []).append(e)
    for date, group in days.items():
        day = parse_date(date)
        fm["status"] = group[-1]["status"]  # the status at review time decides needs_review
        confidence = next((e["confidence"] for e in reversed(group) if e["confidence"] is not None), None)
        apply_review(fm, min(e["rating"] for e in group), day, confidence, explain_back=False)
        if any(e["explain_back"] and e["rating"] >= EXPLAIN_BACK_MIN_RATING for e in group):
            fm["explain_back_passed"] = day
    return {k: fm[k] for k in CACHE_FIELDS}


def record(path: Path, rating: int, day: dt.date, confidence: int | None = None,
           explain_back: bool = False, skill: str | None = None) -> dict:
    """Log one review and update the note's cache fields. Returns the new frontmatter."""
    fm, body = read_note(path)
    for key in ("id", "depth", "status"):
        if key not in fm:
            raise ValueError(f"frontmatter is missing '{key}'")
    before = {k: fm.get(k) for k in CACHE_FIELDS}
    apply_review(dict(fm), rating, day, confidence, explain_back)  # raises before anything is written
    log = log_path(path)
    if not any(e["concept"] == fm["id"] for e in read_log(log)):
        # first logged review: keep the state the note already had, so history starts there
        append_event(log, {"type": "snapshot", "date": day, "concept": fm["id"],
                           "state": {**before, "status": fm["status"]}})
    append_event(log, {"type": "review", "date": day, "concept": fm["id"], "rating": rating,
                       "confidence": confidence, "explain_back": explain_back,
                       "status": fm["status"], "skill": skill})
    fm.update(replay([e for e in read_log(log) if e["concept"] == fm["id"]]))
    write_note(path, fm, body)
    return fm


def rebuild(subject_dir: Path, write: bool = True) -> list[str]:
    """Recompute logged concepts' cache fields from reviews.jsonl. Returns the ids that differed.
    Concepts with no log lines are left alone."""
    by_concept: dict[str, list[dict]] = {}
    for e in read_log(subject_dir / LOG_NAME):
        by_concept.setdefault(e["concept"], []).append(e)
    changed = []
    for cid, events in by_concept.items():
        path = subject_dir / "concepts" / f"{cid}.md"
        if not path.is_file():
            raise ValueError(f"{LOG_NAME} has reviews of {cid}, but {path} does not exist")
        fm, body = read_note(path)
        cache = replay(events)
        if any(fm.get(k) != v for k, v in cache.items()):
            changed.append(cid)
            if write:
                fm.update(cache)
                write_note(path, fm, body)
    return changed


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", type=Path, help="concept note path")
    ap.add_argument("--rating", type=int, required=True, choices=range(1, 5), metavar="1-4")
    ap.add_argument("--confidence", type=int, choices=range(1, 5), metavar="1-4")
    ap.add_argument("--explain-back", action="store_true", help="this rating grades an explain-back")
    ap.add_argument("--skill", help="the skill recording this review (logged)")
    ap.add_argument("--date", type=parse_date, help="review date (default: today)")
    args = ap.parse_args()

    if not args.path.is_file():
        fail(f"{args.path}: no such concept note")
    day = args.date or today()
    try:
        fm = record(args.path, args.rating, day, args.confidence, args.explain_back, args.skill)
    except (FrontmatterError, ValueError, KeyError, TypeError) as e:
        fail(f"{args.path}: {e}")

    gap = load_config()["mastery"]["known_min_gap_days"]
    eligible = known_eligible(fm, day, gap)
    print(f"id={fm['id']} rating={args.rating} next_review={fm['next_review']} "
          f"needs_review={str(bool(fm.get('needs_review'))).lower()} "
          f"known_eligible={str(eligible).lower()}")


if __name__ == "__main__":
    main()
