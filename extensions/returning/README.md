# returning

Helps a learner come back after a long break: no guilt, nothing earned is lost, an honest
picture of what faded, and no overwhelming backlog. Full design: `docs/extensions/returning.md`.

**Activation:** by trigger, for every subject (never listed in the profile). `cairn.py extensions`
reports it with a reason:
- `gap-<n>-days`: `last_session` is at least `returning.gap_days` (28) days ago
- `paused`: the subject is paused and the learner starts a session
- `reentry`: the profile's `reentry_until` is today or later

**Hooks:** `learn.md`, `review.md` (the return flow and re-entry), `exam.md` (the `retention` mode).

**Adds:** profile fields `paused_until` (planned breaks, set by `set-subject-status <s> paused --until`)
and `reentry_until` (`update-profile --reentry-until`); exam report type `retention`;
config keys under `returning:`.
