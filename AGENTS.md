# Cairn Learn

Personal learning system. Notes in `vault/` (plain Markdown; Obsidian optional), code exercises in `code/`,
both in the learner's data folder (`scripts/cairn.py home`; default `~/CairnLearn`).
This file is agent-neutral: Claude Code and Codex read it natively. Skills live in `skills/`.
Design spec: `docs/design.md` — read only when changing the system, not during study.

## Conventions

- Subjects: `vault/subjects/<subject>/`; code: `code/<subject>/`.
- Concept ids are prefixed with the subject: `rust-ownership`.
- Run scripts with `.venv/bin/python scripts/<name>.py` from the repo root.
- Learning state (concept status and review fields, mistakes, explanations, session logs, the profile,
  milestone results, project records) is changed only via `scripts/cairn.py`; see `skills/learn/saving.md`.
  Roadmap checkboxes/status markers are changed only via `scripts/render_roadmap.py`.
- After any change to vault files, run `scripts/render_roadmap.py <subject>`, then
  `scripts/validate.py <subject>`, then `scripts/dashboard.py`.
- "My explanation" sections contain only the learner's own words.
- Never write exercise solutions for the learner.
- Read only what the current task needs; never scan whole folders.
- Use Obsidian Flavored Markdown (wikilinks, properties): plain Markdown that Obsidian can also read.
- Record the agent name in session logs (`cairn.py write-session-log --agent`).
- Never copy learner data (`vault/`, `code/`, `config.yaml`) into tracked files; templates and
  examples use made-up data only.
- Open-ended start ("what should I do today?", "let's study", "I have 20 minutes") or a progress question ("how am I doing?"): run the `today` skill.
