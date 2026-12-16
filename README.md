# Cairn Learn

A personal, subject-agnostic learning system run by an AI coding agent over a folder of plain Markdown files. The agent teaches in short sessions, mostly by asking questions, grades your open answers, and schedules reviews with FSRS. All state lives in files, so every new agent session picks up where the last one ended. A generated dashboard in your browser shows your progress, roadmap and notes.

> **Status: early (Phase 2).** Working now: `assess` (start a subject), `learn` (study session, with a fast lane to skip what you already know), `review` (what's due, or a quiz on any topic) and `checkpoint` (milestone quiz, or test out of a milestone). A progress dashboard (`vault/dashboard.html`) is built after every session. Other proof types, exams and extensions are designed but not built yet. See [`docs/design.md`](docs/design.md) §14.

## Requirements

- An AI coding agent that supports [Agent Skills](https://agentskills.io): Claude Code or Codex
- Python 3.11+
- VS Code (recommended: coding exercises, and where the dashboard opens notes)
- [Obsidian](https://obsidian.md) (optional: an alternative note viewer that renders math and diagrams)

## Quickstart

```sh
git clone <this repo URL> ~/cairn-learn   # clone, don't fork (see Privacy)
cd ~/cairn-learn
scripts/init.sh
```

Then start your agent in `~/cairn-learn`, and say "assess me on rust" (or any subject). After that, "learn rust" starts a study session, "review rust" quizzes what's due, and "what should I do today?" picks for you. Start each session in a fresh agent session.

Your progress dashboard is `vault/dashboard.html`. The Overview shows your trail, study calendar and streak, upcoming reviews and the mistakes to watch out for. The Roadmap page lists every concept, with search, filters and a side panel showing the whole note. It's rebuilt at the end of every session and opens in your browser when you made progress. "Open note" opens the note in VS Code; set `dashboard: {editor: obsidian}` in `config.yaml` to use Obsidian instead (open `vault/` as an Obsidian vault first). If `vault/` is its own git repo, add `dashboard.html` to `vault/.gitignore`.

## Privacy: your data stays out of this repo

- Your learning data lives in `vault/` and `code/`, and personal settings in `config.yaml`. All three are gitignored here, so `git pull` updates the system without touching your data.
- For backup and history, run `git init` inside `vault/` (and optionally `code/`) and push each to your own **private** remote.
- **Don't fork this repo to store your data.** Forks of public GitHub repos are public.

## Configuration

Defaults are in `config.default.yaml`. To change a setting, create `config.yaml` with only the keys you want to change, e.g.:

```yaml
mastery:
  known_min_gap_days: 4
```

## Agent support

| Agent | Instructions | Skills | Status |
|---|---|---|---|
| Claude Code | `AGENTS.md` (2.1.277 or later) | `.claude/skills` → `skills/` | in use |
| Codex | `AGENTS.md` | `.agents/skills` → `skills/` | linked, not yet tested |

## Development

```sh
.venv/bin/pytest
```

The design spec in [`docs/design.md`](docs/design.md) is the source of truth for skills, scripts and file formats.

## License

[MIT](LICENSE)
