# Cairn Learn

[日本語](README.ja.md)

A personal, subject-agnostic learning system run by an AI coding agent over a folder of plain Markdown files. The agent teaches in short sessions, mostly by asking questions, grades your open answers, and schedules reviews with FSRS. All state lives in files, so every new agent session picks up where the last one ended. A generated dashboard in your browser shows your progress, roadmap and notes.

> **Status: early (Phase 6).** Working now: `assess` (start a subject, and hear up front what Cairn can and can't check for it), `learn` (study session, with a fast lane to skip what you already know), `review` (what's due, or a quiz on any topic), `project` (build something real with what you learned), `checkpoint` (prove a milestone by quiz, teach-back, project, or practice you show outside Cairn, such as playing or speaking; test out of a milestone; change the roadmap or your goal) and `exam` (stage and final exams). A progress dashboard is built after every session, with a weekly summary and how well your confidence matches your results. Subjects can have a deadline (the last week is review-only), and can be paused or archived. Extensions: `returning` (a welcome-back flow after a long or planned break) is built; `certification` and `interview-prep` are designed but not built yet. See [`docs/design.md`](docs/design.md) §14.

## Requirements

- An AI coding agent that supports [Agent Skills](https://agentskills.io): Claude Code or Codex
- [uv](https://docs.astral.sh/uv/) (runs the MCP server; it installs Python and the dependencies itself), or Python 3.11+ for the CLI only
- A code editor, for coding subjects. Any editor works; we suggest VS Code (where the dashboard opens notes). A setup that works well: open `~/CairnLearn` in your editor and run `claude` in its built-in terminal, so your code and your coach sit side by side. Short answers (a line or a small function) can go straight into the chat (Shift+Enter for a new line), which also works from a phone.
- [Obsidian](https://obsidian.md) (optional: an alternative note viewer that renders math and diagrams)

## Quickstart

**Claude Code (plugin).** In any Claude Code session:

```
/plugin marketplace add <owner>/cairn-learn
/plugin install cairn@cairn-learn
```

Then turn on updates: run `/plugin`, open **Marketplaces**, pick `cairn-learn`, and turn on auto-update. Claude Code leaves it off for marketplaces outside the official ones, and without it you keep the version you installed and get no notice of new ones. With it on, Claude Code updates the plugin shortly after you start a session and says `Plugin updated: cairn · Run /reload-plugins to apply`. To update by hand instead: `claude plugin marketplace update cairn-learn`, then `claude plugin update cairn@cairn-learn` (run it in `~/CairnLearn` with `--scope project` if you installed it there).

The plugin brings the skills (`/cairn:learn`, …), the `cairn` MCP server, which saves your progress, and the `Cairn coach` output style, so Claude talks to you as your coach wherever the plugin is on (another reason to install it only in `~/CairnLearn`). Your data goes to `~/CairnLearn` (set `CAIRN_HOME` to use another folder).

Installed like this, Cairn works in every Claude Code session, and adds about 900 tokens to each one. If you also use Claude Code for other work, install it only in your data folder instead, and start Claude Code there to study:

```sh
mkdir -p ~/CairnLearn && cd ~/CairnLearn
claude plugin install cairn@cairn-learn --scope project   # after the marketplace add above
```

Either way, starting Claude Code in `~/CairnLearn` is smoothest: your notes and exercises are in the session's folder. It also hides Claude Code's prompt suggestions (the gray text that predicts your next message, and so gives away quiz answers): the data folder's `.claude/settings.json` and `.vscode/settings.json` turn them off. The same VS Code settings turn off AI code completions (inline suggestions and Copilot), which would write the exercises for you; they stay on in your other projects. If you study from another folder, turn them off yourself: **Prompt suggestions** in `/config`, or `claudeCode.promptSuggestions` in VS Code's settings.

The same settings file pre-approves what a lesson does all the time, so you aren't asked "Allow?" at every step: Cairn's own tools, edits inside `vault/` and `code/`, reading the plugin's skill files, and running exercise tests (`node --test`, `python3 -m pytest`, `cargo test`, `go test`). Anything else, like installing a package, still asks. Claude Code applies these only after you trust the folder: the first time you start it in `~/CairnLearn`, answer yes to "Do you trust the files in this folder?". Set up before this was added? Ask Claude to "run cairn init" once in `~/CairnLearn`; it only adds what's missing.

**Any agent (clone).**

```sh
git clone <this repo URL> ~/cairn-learn   # clone, don't fork (see Privacy)
cd ~/cairn-learn
scripts/init.sh                           # creates ~/CairnLearn, your data folder
```

Then start your agent in `~/cairn-learn`. To give an agent the MCP tools too, add this server to its MCP config: command `uv`, arguments `run --quiet /path/to/cairn-learn/scripts/mcp_server.py`. Without them, the skills use the CLI (`scripts/cairn.py`).

Then say "assess me on rust" (or any subject). After that, "learn rust" starts a study session, "review rust" quizzes what's due, and "what should I do today?" picks for you. Start each session in a fresh agent session.

Your progress dashboard is `~/CairnLearn/vault/dashboard.html`. The Overview shows your trail, study calendar and streak, upcoming reviews and the mistakes to watch out for. The Roadmap page lists every concept, with search, filters and a side panel showing the whole note. It's in English or Japanese (the switch at the top right; it starts in the teaching language you picked). It's rebuilt at the end of every session but never pops up by itself: open it once and bookmark it (or keep it as a pinned tab), and the bookmark always shows your latest progress. The link at the end of each session opens it too, and so does asking the coach "open my dashboard". "Open note" opens the note in VS Code from a normal browser (Chrome, Safari). VS Code's own built-in browser can't follow these links: click the path shown under a link to select it, copy it, then press Cmd+P in VS Code and paste; set `dashboard: {editor: obsidian}` in `config.yaml` to use Obsidian instead (open `~/CairnLearn/vault/` as an Obsidian vault first).

## Privacy: your data stays out of this repo

- Your learning data lives in your data folder, `~/CairnLearn` (`vault/`, `code/`, and personal settings in `config.yaml`), never in this repo, so updating Cairn never touches it. Coming from an older clone with `vault/` inside the repo? `scripts/cairn.py migrate` copies it out.
- **Backup (optional).** Run `git init` inside `~/CairnLearn` (and add your own **private** remote if you want an off-site copy). From then on every session ends with a commit, and a push when there's a remote. Without a repo, nothing happens. Cairn never creates repos or remotes for you, and a failed push only warns: the commit goes out with the next one.
- **Don't fork this repo to store your data.** Forks of public GitHub repos are public.

## Configuration

Defaults are in `config.default.yaml`. To change a setting, create `~/CairnLearn/config.yaml` with only the keys you want to change, e.g.:

```yaml
mastery:
  known_min_gap_days: 4
```

## Agent support

| Agent | Instructions | Skills | Status |
|---|---|---|---|
| Claude Code, plugin | none needed | from the plugin | MCP server connects; skills not yet run for real |
| Claude Code, clone | `AGENTS.md` (2.1.277 or later) | `.claude/skills` → `skills/` | in use |
| Codex | `AGENTS.md` | `.agents/skills` → `skills/` | linked, not yet tested |

## Development

```sh
.venv/bin/pytest
```

The design spec in [`docs/design.md`](docs/design.md) is the source of truth for skills, scripts and file formats.

## License

[MIT](LICENSE)
