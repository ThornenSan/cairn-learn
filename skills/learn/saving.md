# Saving progress

**Tools or CLI.** If you have the Cairn MCP tools (the `cairn` plugin), use them: each command below is a tool of the same name with `_` for `-` (`record_review`, `set_status`, …), its options are arguments, and stdin text is the `text` argument (`new_roadmap` for `roadmap_change`). The scripts are tools too: `due.py` → `due`, `render_roadmap.py` → `render_roadmap`, `validate.py` → `validate`, `dashboard.py` → `dashboard`. Without the tools, run them from the system folder: `.venv/bin/python scripts/cairn.py <command>` (`-h` shows the options) and `.venv/bin/python scripts/<name>.py`.

**Folders.** Run `home` once at the start. It prints `data=`, the learner's files (every `vault/…` and `code/…` path in the skills), and `system=`, Cairn itself (`skills/…`, `templates/…`, `config.default.yaml`, `docs/…`). Lookups (`due`, `concepts`, `projects`) print full paths.

**Files.** Read, create and edit files with your file tools, one file at a time (many concept notes are many writes), never with shell commands (`cat`, `sed`, `echo >`) or a helper script you write: the data folder pre-approves file edits in `vault/` and `code/` and Cairn's tools, so the learner isn't asked "Allow?" at every step. Run shell commands only for exercise checks and, without the tools, the commands below.

**Extensions.** Right after `home`, run `extensions <s> --skill <this skill>`. For each line it prints, read the `hook=` file and follow it: a hook's instructions replace the core steps it names, and everything else in the skill stays as written. Read nothing else in `extensions/`. No lines means no extension applies. Skip this for a subject that doesn't exist yet (`assess`).

**Save state only through these commands.** Never hand-edit concept frontmatter, "My explanation", "My mistakes", session logs, the profile's frontmatter, Current level or handoff, milestone results, or a project record's frontmatter, Checklist, Log, Defence or Result. If a command refuses, its message says why: fix the input; don't edit around it. Long text is passed verbatim (with the CLI, on stdin):

```sh
.venv/bin/python scripts/cairn.py save-explanation rust rust-ownership <<'EOF'
Each value has one owner, and when the owner goes away the value is dropped.
EOF
```

| To save | Command |
|---|---|
| a graded answer | `record-review <s> <id> --rating 1-4 [--confidence N] [--explain-back] --skill <skill>`; prints `known_eligible=true/false` |
| a status change | `set-status <s> <id> learning\|known\|tested-out` (refuses `known` until eligible, and any move back) |
| a wrong answer | `add-mistake <s> <id> --wrong "<their words only, no confidence>" --fix "<the correction>" [--confidence N]` (keeps the 5 most useful) |
| a listed mistake answered right on a later day | `fix-mistake <s> <id> "<words from that line>"` |
| explain-back words | `save-explanation <s> <id>`, the words on stdin, with filler removed but never rephrased |
| the session log | `write-session-log <s> --skill <skill> --agent <your agent product, e.g. claude-code or codex, not the model> --duration <min>`, the sections of `templates/session-log.md` (from `## Summary`) on stdin |
| the profile | `update-profile <s> [--stopped-at "…"] [--start-with "…"] [--note "…"] [--current-level "Solid: …⏎Shaky: …"] [--scaffold …] [--projects …]`; always sets `last_session` |
| a passed milestone proof | `record-result <s> <n.m> [--score NN]` (permanent) |
| an exam report | `record-exam <s> --type stage --stage <n> --score NN` or `--type final [--core-incorrect]`, the report sections on stdin (`templates/exam-report.md`); writes a passed stage's `Exam:` line (permanent) |
| an approved roadmap change | `roadmap-change <s> --note "<changelog line>"`, the whole new `roadmap.md` on stdin: shows the diff; add `--apply` once the learner approves. Bumps the version, copies node depth/stage/milestone into the notes, deletes a removed untaught node's note; refuses dropped results, removed taught nodes, and nodes without a note (write new notes from `templates/concept.md` first) |
| projects | `create-project`, `update-project`, `finish-project` (see the `project` skill) |
| a code exercise attempt | `attempt <s> <exercise-id>`: commits `code/<s>/exercises/<id>/` as `attempt: <id> #<n>` and prints the diff since the previous attempt; only when the data folder is a git repo |
| a subject's status | `set-subject-status <s> active\|paused\|archived [--until YYYY-MM-DD]` (paused: left out of reviews, `--until` for a planned break; archived: reviewed at double intervals) |

| To find | Command |
|---|---|
| core concepts waiting for an accepted explain-back | `concepts <s> --explain-back-pending` |
| concepts whose latest review failed | `concepts <s> --last-failed` |
| project records | `projects <s> [--status active\|done\|dropped] [--milestone n.m]` |

**Then, always:** `render_roadmap.py <s>`, then `validate.py <s>`; fix every error and re-run until `OK`. Then `dashboard.py`. Last, `backup <s> --skill <skill>`: it commits (and pushes) the data folder if the learner made it a git repo, and otherwise does nothing. It never fails the session; if it prints a WARN, tell the learner in one line.
