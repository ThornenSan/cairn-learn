# Changelog

Versions are the Claude Code plugin's (`.claude-plugin/plugin.json`). Dates are when the version was
released. Cairn is early: file formats may still change, and `scripts/cairn.py rebuild` and
`validate.py` repair or report what an update affects.

## 0.10.5 (2026-12-18)

- Starting a programming subject now checks that the language and its test runner are installed,
  and says up front which parts can't be tested automatically (mobile apps, games, desktop GUIs).
- The coach runs each new exercise's tests on the starter code before handing it over, and fixes a
  test (not your code) when a test turns out to be wrong.

## 0.10.4 (2026-12-17)

- Package updates: fsrs 6.3.4, PyYAML 6.0.4, pytest 9.2.0. Review dates are unchanged: replaying
  existing review histories gives the same schedule.

## 0.10.3 (2026-12-17)

Security fixes before the public release:
- Cairn's tools refuse names that would reach outside your learning folder (like `../x`), and a
  project's work folder must be inside `code/`.
- The dashboard shows only web links (`http`, `https`) as sources.
- The MCP server's `mcp` package is pinned to the tested version.

## 0.10.2 (2026-12-17)

- Fewer "Allow?" prompts: the coach reads and writes your files with its file tools instead of
  shell commands or helper scripts.
- Tested on Codex: assess, today and learn work.
- A new README, plus an install guide (Claude Code, Codex, other agents) and a user guide, all in
  English and Japanese.
- An `examples/` folder (a made-up JavaScript learner, with an exercise and a project) and
  dashboard screenshots in the README. `make_demo.py` builds a JavaScript demo by default;
  `--subject econ` gives the economics one.

## 0.10.1 (2026-12-17)

- The dashboard never opens by itself. The line at the end of a session points at one change you
  can see on it; ask "open my dashboard" to open it, or bookmark it once.
- Code is written in your own editor (any; VS Code suggested). Short code, or code typed from a
  phone, can go in the chat.
- In the data folder, VS Code's AI code completions (inline suggestions, Copilot) are off, so they
  can't write the exercises for you.
- Each dashboard link shows its file path; one click selects it, for VS Code's built-in browser.

## 0.10.0 (2026-12-17)

- "How am I doing?" answers in the chat, so you can check your progress from a phone.

## 0.9.3 (2026-12-17)

- The data folder pre-approves what a lesson does all the time (Cairn's tools, edits in `vault/`
  and `code/`, running exercise tests), so you aren't asked "Allow?" at every step.

## 0.9.2 (2026-12-17)

- Exercise links in the dashboard work when a note follows the link.

## 0.9.1 (2026-12-17)

- Reviews of one concept on one day count as one scheduling step, so a long session no longer
  pushes the next review weeks out. Concepts you haven't been taught are never due.
- The coach's wording, from an end-to-end test: fixed words in your language, a verdict on every
  answer, one question per message, fair questions, no internal file names in the chat.

## 0.9.0 (2026-12-17)

- Subject fit check: when you start a subject, Cairn says what it can check itself, what you prove
  elsewhere (playing, speaking), and what needs a real teacher.
- A `practice` milestone proof for skills you show outside Cairn.

## 0.8.0 (2026-12-17)

- A coach with a personality: warmer, more natural feedback, and the `Cairn coach` output style.

## 0.7.2 (2026-12-17)

- One scroll bar while the dashboard's side panel is open.

## 0.7.1 (2026-12-17)

- Dashboard polish: type, colour, spacing and small interactions.

## 0.7.0 (2026-12-17)

- Learn in your language: English and Japanese are official, other languages work too.
- English and Japanese dashboard, and a Japanese README.

## 0.6.0 (2026-12-17)

- Extensions, starting with `returning`: a welcome-back flow after a long or planned break.

## 0.5.0 (2026-12-16)

- Deadlines: the last stretch before one is review-only.
- Pause or archive a subject.
- Each "done" on a code exercise is saved, so you can see what changed between attempts.

## 0.4.0 (2026-12-16)

- Stage and final exams with a written report.
- Dashboard: a weekly summary, how sure you were vs how right, and exam results.

## 0.3.0 (2026-12-16)

- Milestone proofs by teach-back; roadmap changes and goal changes, with your approval.
- `scripts/make_demo.py` builds a demo data folder with made-up history.

## 0.2.0 (2026-12-16)

First plugin release.

- Claude Code plugin with the `cairn` MCP server, which saves every change of learning state.
- Your data lives in its own folder (`~/CairnLearn`), never in this repo; optional git backup at
  the end of every session.
- "What should I do today?" picks the next session.
- Prompt suggestions are off in the data folder, so they can't give quiz answers away.

## Before the plugin (2026-10-13 to 2026-12-02)

- `assess` (goal interview, placement quiz, roadmap), `learn` (study session with spaced reviews
  by FSRS), `review` (what's due, or a quiz on any topic), `checkpoint` (milestone quiz, test-out)
  and `project` (build something real, with support that fades).
- Mistakes remembered per concept; explain-backs graded against the key ideas.
- The progress dashboard: trail, study calendar, reviews, mistakes, a Roadmap page and Projects.
