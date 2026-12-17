# Progress dashboard: design

Date: 2026-12-01 · Status: draft for approval · Phase 4 (first piece) of `docs/design.md`

## Intent

A learner should be able to open one page and see their progress: how far they've come on each
roadmap, what's next, whether they're keeping the habit, and what keeps tripping them up. The page
should be interactive and pleasant enough that opening it after a session feels like a reward.
The system is subject-agnostic and serves any level, so nothing in the dashboard may assume
JavaScript or coding (see `docs/design.md` §1).

## Goals

- One self-contained HTML page per vault, rebuilt from the vault's Markdown files.
- Shows, for the whole vault: effort stats (streak, sessions, study calendar), because the habit
  belongs to the learner, not to one subject.
- Shows, per subject: goal, the next step from the handoff, the roadmap as a trail of stages and
  milestones with per-concept status, open mistakes, and a 7-day review forecast.
- Interactive: switch subjects, click a stage to see its milestones, click a concept to open its
  note in the learner's editor, hover for details.
- Rebuilt automatically at every skill wrap-up, so it's never more than one session stale.
- Learners who live in the terminal or VS Code find it without being told: it is linked at every
  wrap-up and every open-ended start, and it never opens by itself (see "No auto-open" below).
- Works offline, opened straight from disk (`file://`), with no server and no network.

## Non-goals (v1)

- Confidence calibration and a weekly summary. Both need review history, which isn't stored yet
  (frontmatter keeps only the latest review). They come with a later append-only review log
  (`reviews.jsonl` written by `record_review.py`), not in this work.
- Exam history (`/exam` doesn't exist yet). The page should leave room for it, nothing more.
- `roadmap.canvas` rendering (dropped 2026-12-01; the dashboard's Roadmap page covers the whole roadmap).
- Obsidian Bases views. Obsidian stays the recommended reader/editor for notes and flashcards;
  the dashboard is a separate, read-only progress view.
- Editing anything from the page.

## Anti-goals

- **No duplicated decision logic.** The page must not re-implement the session routing in
  `AGENTS.md` ("what should I do today?"). "Next up" shows the profile's handoff and the due count,
  read as-is.
- **No new source of truth.** The page is a disposable snapshot of the vault; nothing reads it back.
- **No learner data in tracked files.** The generated page lives in `vault/` (gitignored). Tests
  and fixtures use made-up data only.
- **No external requests.** No CDN scripts, fonts or images; everything inline.
- Not a gamification layer: no points, badges or invented metrics. Every number shown must be
  traceable to the vault.

## Constraints

- Python 3.11+, existing dependencies only (`PyYAML`; stdlib otherwise). Reuse `cairn_common.py`
  (`read_note`, `subjects_dir`, `load_config`, `today`, `parse_date`, `repo_root`).
- Vanilla HTML/CSS/JS in the page; no build step.
- Must handle: one or many subjects; subjects with no sessions yet; a subject right after `assess`
  (all nodes `new`); milestones with `Result: passed …`; concept notes with no "My mistakes";
  paused/archived subjects (skip, like `due.py --all`).
- Page follows the OS light/dark preference.

## Approaches considered

1. **Generated HTML dashboard (chosen).** A script reads the vault and writes one self-contained
   page. Rich visuals and interaction; works without Obsidian; snapshot updated at wrap-up.
2. **Obsidian Bases only.** Live, zero code, but tables and cards only: no charts, calendar or
   trail. Informative, not enjoyable. Rejected because "see the big picture and enjoy it" was the
   point.
3. **Both.** Twice the work now; Bases can be added later on top of (1) if wanted.

The learner picked (1). Markdown files stay the data store (decided 2026-12-01): single learner,
tiny scale, agent-native, human-readable; the history gap is closed later by an append-only log.

## What gets built

### `scripts/dashboard.py`

Usage: `dashboard.py [--open] [--date YYYY-MM-DD]`. Reads all active subjects, writes
`vault/dashboard.html`, prints its `file://` URL. `--open` also opens it in the default browser
(stdlib `webbrowser`, which covers macOS, Linux and Windows); failing to open is a warning, not an
error. Exit non-zero only on an unreadable
vault; a malformed note is skipped with a `WARN` on stderr (same as `due.py`).

It builds one JSON object and injects it into the template.

Vault-wide (shown above the subject tabs). Sessions come from every subject folder, paused ones
too (the habit is the learner's); the counts come from active subjects:

| Field | Source |
|---|---|
| study days, streak, longest streak, sessions | session log filenames `vault/subjects/<s>/sessions/YYYY-MM-DD-<skill>[-n].md` |
| mistakes fixed, concepts started of total | sums of the per-subject counts below |

Per subject (one tab each):

| Field | Source |
|---|---|
| name, goal target, `last_session` | `_profile.md` frontmatter and `## Goal` `target:` line |
| handoff "Start with" | `_profile.md`, `## Next session (handoff)` → `Start with:` line, verbatim |
| stages → milestones → nodes (order, depth, title) | `roadmap.md` headings and node lines |
| milestone proof type and result | `roadmap.md` `Proof: <type> · Result: <…>` line |
| node status, `needs_review`, `next_review` | concept frontmatter |
| milestone "ready for checkpoint" | every non-optional node `known`/`tested-out` and `Result: —` (same rule as `checkpoint` and `AGENTS.md`) |
| due today | count of concepts with `next_review` ≤ today (reuse `due.py`'s `due_items`) |
| review forecast | count of concepts per day for the next 7 days by `next_review` |
| open mistakes | "My mistakes" lines not marked `· fixed`, newest first, max 6 per subject, with concept id |
| mistakes fixed, concepts started | count of "My mistakes" lines marked `· fixed`; nodes not `new` |

Streak = consecutive days with at least one session in any subject, ending today or yesterday
(otherwise 0).

Concept links (used only by the side panel's "Open note" button; every concept chip on the page
opens the side panel first) and exercise links: `dashboard.editor` in config (`vscode` default since
2026-12-02, or `obsidian`).
- `obsidian` → `obsidian://open?path=<absolute path, URL-encoded>`
- `vscode` → `vscode://file/<absolute path>`

### `templates/dashboard.html`

The page, with a single placeholder where the script inserts `const DATA = {...};`. Visual
baseline is the approved mockup, saved with made-up data at
`docs/superpowers/specs/2026-12-01-dashboard-mockup.html` (start the template from it): header with
goal; "Next up" panel (the handoff's "Start with" text verbatim, the due count, and the fixed
phrase *what should I do today?* as the way to start, which hands the choice to the routing in
`AGENTS.md` instead of computing it); "Your effort" tiles (streak, sessions, mistakes fixed, concepts
started of total; vault-wide, above the tabs); "The trail" (one stone per concept, colored by status, stacked per stage;
"you are here" on the stage of the first not-yet-taught core node; click a stage to list its
milestones with progress bar, proof status and concept chips); study calendar heatmap (vault-wide, sits with the effort tiles; GitHub-style
month and weekday labels and a Less–More key, ending at today, today outlined; as many weeks as fit the panel, at least 10); "Watch out
for" (open mistakes); "Reviews this week" bar chart. Subject tabs appear when there are 2+
subjects. Changes from the mockup: stones are deterministic (sized by depth, not random), and
milestones show their proof result or a "ready for checkpoint" marker.

**Chat summary** (2026-12-17): `dashboard.py --summary` writes nothing and prints the same facts as a few plain lines, so `today` can answer "how am I doing?" in chat on any device (a phone over Remote Control can't open the file).

**Editor links** (2026-12-17): VS Code's built-in browser opens only `http(s)` and `file` links, so `vscode://` and `obsidian://` links do nothing there (it rewrites them into a broken web address), and its clipboard can be blocked, so a copy button proved unreliable. Every editor link (Open note, Open record, exercises) shows the file's path inside the data folder beneath it, as text one click selects (`user-select: all`); copy it, then Cmd+P in VS Code. The links still work from a normal browser. An Exercises bullet may have a note after its link and stays a link.

**First run and polish** (2026-12-17): with no active subject and no session yet, the page is a
welcome card (three steps: start the agent in the learning folder, say what to learn, the page fills
in after the first session); with sessions but every subject resting, the effort panels and a
"start one" line. The language and theme switches are on every page, including these. Small text
uses darker tones of the status colors so it passes WCAG AA (`--*-ink`); scrollbars follow the
theme (`color-scheme`); on phones the page switch gets its own row; overdue reviews on the Roadmap
page are marked in the review color; the side panel slides in unless reduced motion is set; the tab
shows the subject and a cairn favicon.

**Roadmap page** (added 2026-12-01; "Overview | Roadmap" switch at the top, remembered per browser):
search (concept names and key ideas) and status filters (all, not started, learning, known, needs
review, due within 7 days) that show only matching concepts, hiding milestones and stages left
empty ("No concepts match" when nothing does); a status legend; every stage as a foldable section (fold/unfold all) listing
each concept with depth and next review. Clicking a concept opens a side panel: status, depth,
schedule (last/next review, confidence, explain-back), what's still missing before it can be marked
known (mirrors `record_review.known_eligible`), key ideas with `(core)` marked, common
misconceptions, "My explanation", all "My mistakes" (fixed ones struck through), exercises (links
resolved relative to the note), sources and the roadmap resource link, corrections, and an
"Open note" button. Esc or a click outside closes it. `dashboard.py` adds these per-concept fields, the stage `Exam:`
line, and `known_gap` (`mastery.known_min_gap_days`) to the page data.

**Projects** (added 2026-12-02, spec §7.8): `dashboard.py` reads `projects/*.md` and the profile's
`projects:`/`scaffold:` (a missing `projects:` defaults from the goal type). The Overview gets a Projects
panel: the active project (kind, scaffold level, checklist progress, "continue" command), otherwise the
first project that is ready to start, plus a ✓ chip per finished project. Roadmap milestone cards add
"Project: ready / in progress (n/m steps) / done ✓".

**Projects page** (added 2026-12-02): a third tab, "Overview | Roadmap | Projects". Top: the current
project (brief, step progress, the first unticked checklist step as "Next:", or "the defence" once all
steps are ticked, and the "continue" command) or else the next ready one, and the
scaffold ladder (guided → standard → open, current level highlighted). Then the path: one row per
milestone and stage project in roadmap order (per the `projects:` setting), then the capstone and own
projects, each with its status (done, in progress, ready, later) and the roadmap's `Project idea:` line.
Stages fold like the Roadmap page's: a stage is open only if it has something done, in progress or
ready; its summary counts each status. "Later" rows have muted titles.
Clicking a row opens the side panel: for a started project its brief, acceptance criteria, checklist,
log, defence and result with "Open record"; for a later one the idea, what unlocks it, and the concepts
it uses. The Overview panel links here ("See all projects").

**Header** (added 2026-12-01): a "Cairn Learn" logo (three hand-cut sage stones, original SVG;
clicking it returns to Overview) and a light/dark toggle that follows the system setting until the
learner picks one, then remembers it per browser.

Status colors: known/tested-out green, learning amber, new grey, `needs_review: true` red.

### Wiring

- `config.default.yaml`: add `dashboard: { editor: obsidian }`.
- `templates/vault.gitignore`: add `dashboard.html` (a regenerated snapshot; committing it to a
  private vault repo would add a large diff every session). Existing vaults: one line in the README
  setup notes; no migration script.
- Wrap-up of `learn`, `review`, `checkpoint`, `assess`: after `validate.py` prints `OK`, run
  `dashboard.py`, adding `--open` when something moved this session (a concept's `status` changed,
  or a milestone `Result:` was written; `assess` always moved). The closing message always ends
  with `📊 Your dashboard: <file:// URL>`, right after "What moved".
- `AGENTS.md` open-ended start ("what should I do today?"): run `dashboard.py` and end the
  suggestion with the same dashboard line (no `--open`).
- `init.sh` closing message: one line saying where the dashboard appears and that it updates after
  each session.
- `AGENTS.md` conventions line "After any change to vault files…": add `dashboard.py` after
  `validate.py`.
- `README`/setup notes: how to open the page.
- `docs/design.md`: Phase 4 entry and §13 script table point to this doc.

### Tests (`scripts/tests/test_dashboard.py`, made-up fixture vault)

Data extraction only, not the HTML: roadmap parsing into stages/milestones/nodes; proof result and
ready flag; streak (today, yesterday, broken); forecast bucketing; open vs fixed mistake lines;
skipped non-active subjects; editor link format; a subject with no sessions. One smoke test that
the written page contains the JSON and no unreplaced placeholder.

## Calls made without the learner (check these)

- The start command in "Next up" is the fixed phrase *what should I do today?*, so the page never
  disagrees with the agent's routing.
- Streak, sessions and calendar are vault-wide; trail, mistakes and forecast are per subject.
- `dashboard.html` is ignored in the vault's own git repo; existing vaults get a README note only.
- The skill, not the script, decides "something moved", because only the skill knows what changed
  this session; the script just takes `--open`.
- The mockup is kept in the repo with made-up data (a Microeconomics example) so the builder has
  the visual baseline without any real learner data.

## Left to the builder

- Exact layout, spacing and copy within the mockup's structure.
- Internal function split of `dashboard.py` and whether shared parsing moves into
  `cairn_common.py`.
- How the mockup's JS is organized in the template.

**No auto-open** (2026-12-17): skills never pass `--open`; a browser window popping up at every
wrap-up was intrusive. The learner opens the page when they want to: a bookmark or pinned tab (the
file is rebuilt in place, so the bookmark stays current), the 📊 link, or "open my dashboard",
which runs `dashboard` with `open`. To give them a reason to look, the 📊 line points at one real
change the page now shows, and the coach invites a look after `assess` and after a milestone, exam
or project passes (`skills/learn/style.md` "The dashboard").
