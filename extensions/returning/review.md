# returning: hook for `review`

`extensions` printed `returning` with a reason:
- `gap-<n>-days` or `paused` → run the **Return flow** of `learn.md` in this folder, steps 1–5, instead of due mode's list. Never teach a new concept; the retention check is this session's work. Then, time permitting, continue with the due list. Apply `learn.md`'s wrap-up additions too, with `--skill review`.
- `reentry` → normal review. At wrap-up, if the subject's due count (`due` with `summary`) is under `review.cap_per_session`, end re-entry early: `update-profile <s> --reentry-until none`.
