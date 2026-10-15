# Cairn Learn

Personal learning system. Vault in `vault/` (Obsidian), code exercises in `code/`.
This file is agent-neutral; `CLAUDE.md` is a symlink to it. Skills live in `skills/`.
Design spec: `docs/design.md` — read only when changing the system, not during study.

## Conventions

- Subjects: `vault/subjects/<subject>/`; code: `code/<subject>/`.
- Concept ids are prefixed with the subject: `rust-ownership`.
- Run scripts with `.venv/bin/python scripts/<name>.py` from the repo root.
- Script-owned fields (`fsrs`, `next_review`, `last_reviewed`, `needs_review`,
  `pass_streak_start`, `explain_back_passed`) are changed only via `scripts/record_review.py`.
  Roadmap checkboxes/status markers are changed only via `scripts/render_roadmap.py`.
- After any change to vault files, run `scripts/render_roadmap.py <subject>`, then
  `scripts/validate.py <subject>`.
- "My explanation" sections contain only the learner's own words.
- Never write exercise solutions for the learner.
- Read only what the current task needs; never scan whole folders.
- Use Obsidian Flavored Markdown (wikilinks, properties).
- Record the agent name in session log frontmatter (`agent:`).
- Never copy learner data (`vault/`, `code/`, `config.yaml`) into tracked files; templates and
  examples use made-up data only.
