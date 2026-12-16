# Saving progress with cairn.py

Run every command from the repo root as `.venv/bin/python scripts/cairn.py <command>`; `-h` shows the options.

**Data folder.** The learner's files live outside the repo. Run `cairn.py home` once at the start: every `vault/…` and `code/…` path in the skills is inside the folder it prints. Lookups (`due.py`, `concepts`, `projects`) print full paths.

**Save state only through these commands.** Never hand-edit concept frontmatter, "My explanation", "My mistakes", session logs, the profile's frontmatter, Current level or handoff, milestone results, or a project record's frontmatter, Checklist, Log, Defence or Result. If a command refuses, its message says why: fix the input; don't edit around it. Long text goes on stdin, verbatim:

```sh
.venv/bin/python scripts/cairn.py save-explanation rust rust-ownership <<'EOF'
Each value has one owner, and when the owner goes away the value is dropped.
EOF
```

| To save | Command |
|---|---|
| a graded answer | `record-review <s> <id> --rating 1-4 [--confidence N] [--explain-back] --skill <skill>`; prints `known_eligible=true/false` |
| a status change | `set-status <s> <id> learning\|known\|tested-out` (refuses `known` until eligible, and any move back) |
| a wrong answer | `add-mistake <s> <id> --wrong "<their words>" --fix "<the correction>" [--confidence N]` (keeps the 5 most useful) |
| a listed mistake answered right on a later day | `fix-mistake <s> <id> "<words from that line>"` |
| explain-back words | `save-explanation <s> <id>`, the words on stdin, with filler removed but never rephrased |
| the session log | `write-session-log <s> --skill <skill> --agent <your name> --duration <min>`, the sections of `templates/session-log.md` (from `## Summary`) on stdin |
| the profile | `update-profile <s> [--stopped-at "…"] [--start-with "…"] [--note "…"] [--current-level "Solid: …⏎Shaky: …"] [--scaffold …] [--projects …]`; always sets `last_session` |
| a passed milestone proof | `record-result <s> <n.m> [--score NN]` (permanent) |
| projects | `create-project`, `update-project`, `finish-project` (see the `project` skill) |

| To find | Command |
|---|---|
| core concepts waiting for an accepted explain-back | `concepts <s> --explain-back-pending` |
| concepts whose latest review failed | `concepts <s> --last-failed` |
| project records | `projects <s> [--status active\|done\|dropped] [--milestone n.m]` |

**Then, always:** `render_roadmap.py <s>`, then `validate.py <s>`; fix every error and re-run until `OK`. Then `dashboard.py`.
