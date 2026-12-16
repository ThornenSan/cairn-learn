# Cairn Learn

Personal learning system. Notes in `vault/` (plain Markdown; Obsidian optional), code exercises in `code/`.
This file is agent-neutral: Claude Code and Codex read it natively. Skills live in `skills/`.
Design spec: `docs/design.md` — read only when changing the system, not during study.

## Conventions

- Subjects: `vault/subjects/<subject>/`; code: `code/<subject>/`.
- Concept ids are prefixed with the subject: `rust-ownership`.
- Run scripts with `.venv/bin/python scripts/<name>.py` from the repo root.
- Script-owned fields (`fsrs`, `next_review`, `last_reviewed`, `needs_review`,
  `pass_streak_start`, `explain_back_passed`) are changed only via `scripts/record_review.py`.
  Roadmap checkboxes/status markers are changed only via `scripts/render_roadmap.py`.
- After any change to vault files, run `scripts/render_roadmap.py <subject>`, then
  `scripts/validate.py <subject>`, then `scripts/dashboard.py`.
- "My explanation" sections contain only the learner's own words.
- Never write exercise solutions for the learner.
- Read only what the current task needs; never scan whole folders.
- Use Obsidian Flavored Markdown (wikilinks, properties): plain Markdown that Obsidian can also read.
- Record the agent name in session log frontmatter (`agent:`).
- Never copy learner data (`vault/`, `code/`, `config.yaml`) into tracked files; templates and
  examples use made-up data only.
- Open-ended start ("what should I do today?", "let's study", "I have 20 minutes"): run
  `scripts/due.py --all --summary`, and read each active subject's `_profile.md` frontmatter and handoff
  and the milestone lines in its `roadmap.md`. Suggest one session with a one-line reason, plus at
  most two alternatives. First match wins: little time (≤ 15 min) → `review`; a milestone whose
  non-optional nodes are all known/tested-out has `Result: —` → `checkpoint`; due count over
  `review.cap_per_session` → `review`; a project is active, or one is due per the profile's `projects:`
  (a milestone or stage fully taught without a done project) → `project`; otherwise → `learn` the next node. With several subjects, use the
  learner's preference, else the nearest deadline, then the most overdue core items, then the most
  recently studied. Also run `scripts/dashboard.py` and end the suggestion with
  `📊 Your dashboard: <the file:// URL it printed>`. Run the skill the learner picks.
