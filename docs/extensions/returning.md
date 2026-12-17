# Extension: returning

> Cairn Learn extension · v0.1 · Requires the core spec (`docs/design.md`), especially §7.6 (extension mechanism).
> Runtime instructions live in `extensions/returning/`.

## Purpose

Handle a learner coming back after a long break so they can pick up smoothly: no guilt, no lost progress, an accurate picture of what faded, and no overwhelming backlog.

## Activation

By trigger, for every subject (no need to list it in the profile):

- `today − last_session ≥ returning.gap_days`, or
- the subject has `status: paused` and the learner starts a session.

Checked at the start of `/learn` and `/review`.

## What it adds

**Profile fields:**

```markdown
paused_until:                # optional, set for planned breaks
reentry_until:               # optional, set by the return flow
```

**Exam mode:** `retention`.

**Exam report type:** `retention`.

**Command:** "I'm taking a break" (plain request) → planned pause.

**Config keys:**

```yaml
returning:
  gap_days: 28
  medium_gap_days: 90
  long_gap_days: 180
  short_check_items: [10, 15]
  medium_check_items: [20, 30]
  reentry_review_share: 0.5
  reentry_max_days: 14
```

Nothing earned is ever lost: milestones, exam results, roadmap and notes stay exactly as they were.

## Planned breaks

If the learner says they're taking a break, set `status: paused` and an optional `paused_until` in `_profile.md`. Paused subjects get no reminders and no backlog framing; `due.py` excludes them (or includes them at low frequency if the learner wants light upkeep).

## Hooks

### `learn.md` and `review.md`: the return flow

Runs before the normal session when triggered:

1. **Welcome back, no guilt.** Show the roadmap and progress first ("you're 60% through Stage 2"). Never lead with the number of missed reviews.
2. **Check the goal.** Ask whether the goal is still the same. If it changed, handle it like a goal change (core §7.4).
3. **Check the deadline** (if any). If the remaining time no longer fits the remaining roadmap at the learner's pace, offer options: move the date, increase study time, or trim `optional`/`working` nodes. The learner chooses; the change is logged.
4. **Check freshness** for fast-changing subjects: re-fetch official sources. With the `certification` extension active, check whether the exam guide has a new version and, if so, propose roadmap updates.
5. **Retention check** (the `retention` exam mode below), sized to the gap.
6. **Record results** via `record_review.py`. FSRS uses the real elapsed time, so remembered items get much longer intervals; forgotten ones are rescheduled and flagged `needs_review`.
7. **Restart the in-progress concept.** A node that was half-taught when the learner stopped is re-taught from the start, briefly, rather than continued from the middle.
8. Set `reentry_until`, `status: active`, and clear `paused_until`.

**Re-entry period.** Until `reentry_until` (at most `reentry_max_days`, or earlier once the backlog is under the review cap), `/learn` splits time roughly `reentry_review_share` review and the rest new material, so the learner keeps moving forward while the backlog drains. The core review cap still applies; `due.py` spreads the rest over the following days, prioritizing core nodes and lowest predicted recall.

### `exam.md`: `retention` mode

Samples `known`/`tested-out` nodes, prioritizing core nodes with the lowest predicted recall (`due.py --retrievability`), plus every node that was `learning` when the learner stopped. Size scales with the gap:

| Gap | Retention check |
|---|---|
| `gap_days` – `medium_gap_days` | Short: `short_check_items` items |
| `medium_gap_days` – `long_gap_days` | Medium: `medium_check_items` items across all completed stages |
| ≥ `long_gap_days` | Full re-assessment of each completed stage (like a stage exam) |

Failures set `needs_review`. Like every exam, a retention check never un-completes milestones.

## Evals

- After a simulated 35-day gap, `/learn` runs the return flow: progress shown first, retention check, in-progress concept restarted, re-entry split applied.
- A 7-month gap triggers a full re-assessment, and no milestone results change.
- "I'm taking a break" sets `status: paused`; the next session after the break runs the return flow without backlog framing.

## Build notes

Depends on `due.py --retrievability` (core script). Build after the core's Phase 4, or earlier if real usage involves long gaps.

**Built 2026-12-17** in `extensions/returning/` (`README.md`, `learn.md`, `review.md`, `exam.md`). As built:
- The trigger lives in `cairn.py` (`_returning_trigger`) and reports a reason: `gap-<n>-days`, `paused`, or `reentry` (while `reentry_until` ≥ today), so the re-entry split keeps applying after the first session back.
- Planned breaks: `set-subject-status <s> paused --until <date>` writes `paused_until`; resuming clears it. `/today` treats a paused subject whose `paused_until` has passed as triggered. Light upkeep for paused subjects (low-frequency reviews) is not built.
- `reentry_until` is set and cleared with `update-profile --reentry-until <date|none>`; re-entry ends early once the due count is under `review.cap_per_session`.
- The retention report is `exams/YYYY-MM-DD-retention.md` via `record-exam --type retention` (`passed` uses the stage soft gate, but the skill frames results as held up / faded, never pass or fail). It never writes an `Exam:` line.
- Step 4 (freshness) is limited to fast-changing subjects and the next node's official source; the certification exam-guide check comes with that extension.
