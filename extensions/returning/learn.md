# returning: hook for `learn`

`extensions` printed `returning` with a reason:
- `gap-<n>-days` or `paused` → run the **Return flow** first. It replaces step 2 (warm-up) and decides step 3's node.
- `reentry` → run the normal session with the **Re-entry split**.

## Return flow

1. **Welcome back, no guilt.** Lead with progress from `roadmap.md`: the stage, how far through it, the milestones passed. Never lead with missed reviews or the backlog size.
2. **Goal.** Ask once whether the goal is still the same. If it changed, offer `checkpoint` (goal change) in a new agent session, or carry on with the old goal for today; the learner decides.
3. **Deadline** (if the Goal has one). If `days_left` (from `due` with `summary`) no longer fits the non-optional `new` nodes at the learner's study time, offer: move the date, study more, or make `working`/`optional` nodes lighter (a roadmap change through `checkpoint`). The learner decides; note it under Changes in the session log.
4. **Freshness** (fast-changing subjects only, e.g. a framework or a certification): check the official source of the next node for changes before teaching it.
5. **Retention check** per `exam.md` in this folder, sized to the gap, instead of the warm-up. Record every answer with `record-review … --skill learn` (FSRS uses the real elapsed time).
6. **Restart the in-progress concept.** If the handoff names a half-taught node, re-teach it from the start, briefly, as step 3's node.
7. Then continue the session from step 3 as usual, time permitting.

**Wrap-up additions** (before the profile update):
- `record-exam <s> --type retention --score <NN>` with the report (per `exam.md`).
- If the subject was paused: `set-subject-status <s> active` (clears `paused_until`).
- `update-profile <s> --reentry-until <today + returning.reentry_max_days>` together with the usual handoff.

## Re-entry split

While `reentry_until` is today or later: about `returning.reentry_review_share` (half) of the session goes to due reviews (step 2 runs longer, still capped by `review.cap_per_session`), the rest to new material as usual. At wrap-up, if `due` with `summary` shows the subject's due count under `review.cap_per_session`, end re-entry early: `update-profile <s> --reentry-until none`.
