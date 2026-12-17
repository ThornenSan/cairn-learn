# Cairn Learn — Design Spec

> Version 0.9 · 2026-10-15 · Status: designed, not yet built · Agent-agnostic (Claude Code, Codex, and other agents supporting the Agent Skills format)
>
> **Core spec.** Optional features live in extension specs under `docs/extensions/`: `certification.md`, `interview-prep.md`, `returning.md`. The core must work with no extensions installed.
>
> Cairn Learn is designed to be published as a public repository containing the system only; each learner's data stays private (§19).
>
> This document is the source of truth for the system's design. Read it before building or changing skills, scripts or file formats. It is **not** loaded during study sessions (see §11).

## 1. Overview

Cairn Learn is a personal, subject-agnostic learning system run by an AI coding agent (Claude Code, Codex, or any agent that supports the open Agent Skills format) over a folder of plain Markdown files. The agent teaches in short sessions, mostly by asking questions, grades open answers, and keeps all state in files so any new session can continue where the last one ended. A generated HTML dashboard shows progress, the roadmap and each concept note. Obsidian is an optional note viewer, useful for subjects with math or diagrams. VS Code is used for coding subjects.

Metaphor: milestones are cairns along a trail, the roadmap is the path, the final is the summit.

### Goals

- Work for any subject: programming languages, algorithms, design systems, cloud certifications, economics, languages, etc.
- Apply evidence-based learning methods by default.
- Make progress visible and milestones satisfying.
- Continue seamlessly across sessions without relying on conversation memory.
- Keep each session's context small to avoid context rot.

### Non-goals

- Not a content library. The agent teaches and quizzes; it complements books, official docs and courses rather than replacing them.
- Single learner only (v1).
- No pronunciation assessment and no image-heavy teaching in the terminal.

## 2. Learning principles

Every skill follows these. When in doubt, choose the option that makes the learner **produce** rather than consume.

1. **Retrieval practice.** The learner produces answers (free recall, explanations, code) far more often than recognizing them. Multiple choice is reserved for warm-ups, bulk review, and certification-format practice.
2. **Spaced repetition.** Reviews are scheduled by FSRS in a script, never by the agent's own date arithmetic.
3. **Interleaving.** Quizzes mix new material with older related material.
4. **Elaboration.** Ask "why"; connect new ideas to what the learner already knows, using analogies listed in `_learner.md`.
5. **Generation.** The learner's notes contain only the learner's own words. The agent's teaching explanations are not saved to the vault.
6. **Fading worked examples.** Beginners see worked examples, then partial ones, then solve alone. Advanced learners go straight to problems (expertise reversal effect).
7. **Desirable difficulty.** Target a 70–85% success rate; adjust difficulty continuously.
8. **Mastery before advancing** on core nodes. Mastery is checked by the milestone proof before a milestone counts as passed; new material may start once the previous nodes are taught, except on top of a concept whose latest review failed (fix it first). Spaced reviews keep earlier concepts in play meanwhile.
9. **Metacognition.** Track confidence (1–4) on graded answers without slowing the learner down: they may state it inline (e.g. ending an answer with "3"); otherwise the agent infers it from the answer ("no idea" → 1, hedging → 2, direct and unhesitating → 3) and never asks separately, except in placement (§7.1). Logs mark each value as stated or inferred. Flag confident-but-wrong answers.
10. **Projects for integration** in skill-building subjects.

## 3. Tools and roles

| Tool | Required | Role |
|---|---|---|
| AI agent: Claude Code, Codex, etc. (CLI or VS Code extension) | Yes (any one) | Runs sessions: teaches, asks, grades, writes files, runs scripts and tests |
| Browser | Yes | The dashboard (`vault/dashboard.html`): progress, roadmap, each concept's details |
| VS Code | Recommended | Coding exercises (the agent runs inside it); "Open note" from the dashboard |
| Obsidian | Optional | Alternative note viewer; renders LaTeX math and diagrams |
| Python scripts | Yes | Deterministic work: scheduling, validation, rendering roadmap status and the dashboard |

### Who does what

| | Terminal (agent) | Dashboard (browser) |
|---|---|---|
| Learner | Answers (typed or dictated), explains concepts aloud, solves exercises | Checks progress and the roadmap, rereads notes, explanations and mistakes |
| Agent | Teaches, asks, grades, probes with "why", runs tests and scripts | Nothing directly; file edits appear automatically |

The agent's teaching explanations stay in the terminal. Only the learner's explanations go into "My explanation".

### 3.1 Agent compatibility

The system is agent-agnostic by design: all state is plain Markdown/YAML, all deterministic logic lives in Python scripts, and skills use the open Agent Skills format (a folder containing `SKILL.md` with `name` and `description` frontmatter plus Markdown instructions), which Claude Code, Codex and other agents support. Any one supported agent can run the system; the learner can switch agents at any time.

| Concern | Agent-neutral approach |
|---|---|
| Instructions file | `AGENTS.md` is canonical. Claude Code (2.1.277 or later) and Codex read it natively. An agent that looks only for a different filename gets an import or symlink, added in `link_skills.sh`. No `CLAUDE.md`: Claude Code reads `CLAUDE.md` instead of `AGENTS.md` when one exists, and a symlink breaks on Windows clones. |
| Skills | Canonical copy in `skills/`. `scripts/link_skills.sh` symlinks it into each agent's skills location (Claude Code: `.claude/skills/`; other agents per their current docs — verify paths at build time). Never edit the linked copies. |
| Skill content | Written for "the agent", using only capabilities every coding agent has: read/write files, run shell commands, and optionally web access. No agent-specific tool names, commands or features inside skills. |
| Invocation | Skill names (`assess`, `learn`, `review`, `checkpoint`, `exam`) are the interface. Invocation syntax differs per agent (slash command, skill mention, or a plain request), so each skill's `description` must also make it trigger from plain language, e.g. "start a learn session for rust". |
| Voice | An input concern outside the system: any dictation works (Claude Code `/voice`, OS dictation, a speech-to-text app). Skills assume answers may be dictated (§8.3). |
| Web sources | Use the agent's web tool if it has one; otherwise ask the learner to paste or save the official doc into `vault/subjects/<s>/sources/`. |
| Clearing context | "Start a new agent session" is the universal method; agent-specific clear commands are optional. |
| Mixing agents | Allowed on the same vault, one agent at a time (never concurrently, to avoid write conflicts). Session logs record `agent:` so behavior can be compared. |
| Model differences | Grading strictness and teaching style can vary by model. The explicit rubric (§8.2), script-owned state, `validate.py`, and per-agent evals (§15) keep behavior consistent. |

## 4. Directory structure

```
~/cairn-learn/                       ← public repo (system only); the agent runs here
├── README.md                        # what it is, requirements, quickstart, privacy notes
├── LICENSE
├── AGENTS.md                        # canonical agent instructions: conventions only, short
├── config.default.yaml              # tracked: default thresholds (§9.1)
├── config.yaml                      # gitignored: the learner's overrides (§9.1)
├── templates/                       # blank file templates used by init and skills
├── examples/                        # sample subject with made-up data (screenshots, demos)
├── docs/
│   ├── design.md                    # core spec (not loaded during sessions)
│   └── extensions/                  # extension specs
├── skills/                          # canonical skills (Agent Skills format)
│   ├── assess/SKILL.md              # new subject: goal, adaptive quiz, roadmap
│   ├── learn/SKILL.md               # main study session
│   ├── review/SKILL.md              # spaced review, one subject or all
│   ├── checkpoint/SKILL.md          # milestone proof, mastery checks, roadmap changes
│   └── exam/SKILL.md                # stage exam, final
├── extensions/                      # runtime instructions, loaded only when active (§7.6)
│   ├── certification/
│   ├── interview-prep/
│   └── returning/
├── .claude/skills → ../skills       # symlink for Claude Code
│                                    # (+ link for each other agent's skills path; see §3.1)
├── scripts/
│   ├── requirements.txt
│   ├── due.py                       # lists due concepts (capped, prioritized)
│   ├── record_review.py             # applies a grade → updates FSRS schedule
│   ├── render_roadmap.py            # status marks in roadmap.md
│   ├── validate.py                  # schema and link checks
│   ├── link_skills.sh               # creates per-agent skill links
│   └── init.sh                      # creates vault/ and code/ from templates, links, venv
├── vault/                           ← gitignored (learner data); plain Markdown, Obsidian optional
│   ├── _learner.md                  # global learner info
│   ├── dashboard.html               # generated by scripts/dashboard.py
│   └── subjects/
│       ├── rust/
│       │   ├── _profile.md          # goal, level, practice types, handoff
│       │   ├── roadmap.md           # stages, milestones, nodes, changelog
│       │   ├── concepts/            # one note per concept
│       │   ├── practice/            # written exercises (non-code subjects)
│       │   ├── projects/            # one record per project (§5.10)
│       │   ├── exams/               # exam reports
│       │   └── sessions/            # dated session logs
│       └── …                        # paused and archived subjects stay here too (status in the profile)
└── code/                            ← gitignored (learner data); open in VS Code
    └── rust/
        ├── exercises/<id>/          # README task, starter code, tests
        └── projects/<id>/           # project work: README brief, starter files, tests (§7.8)
```

The public repo's `.gitignore` excludes all learner data and local state: `vault/`, `code/`, `config.yaml`, `.venv/`, and agent-specific symlinks if they are created by `link_skills.sh` rather than tracked. Extensions may add entries (e.g. `.interview/`).

Learner data is backed up separately (§19.2): `vault/` and `code/` can each be their own **private** git repo nested inside the ignored folders. Those repos ignore build output and dependencies (`target/`, `node_modules/`, etc.) and Obsidian workspace files (`.obsidian/workspace*.json`, `.trash/`).

## 5. Data model

### 5.1 Ownership (single source of truth)

| Data | Lives in | Written by |
|---|---|---|
| Concept status | concept frontmatter `status` | skills via `cairn.py set-status` (rules in §5.4) |
| Review schedule and pass history | concept frontmatter `fsrs`, `next_review`, `last_reviewed`, `needs_review`, `pass_streak_start`, `explain_back_passed` | `record_review.py` / `cairn.py record-review` only (a cache of `reviews.jsonl`, §21.4) |
| Roadmap structure (stages, milestones, nodes, depth, resources) | `roadmap.md` | `/assess`; `/checkpoint` (approved changes only) |
| Node checkboxes and status suffixes in roadmap | `roadmap.md` | `render_roadmap.py` only |
| Milestone and stage results | `roadmap.md` milestone/stage lines | `/checkpoint` via `cairn.py record-result`, `/exam` (append-only, never removed) |
| Visual map | `vault/dashboard.html` (generated from `roadmap.md` and concept notes) | `dashboard.py` only |
| Learner's explanation | concept note "My explanation" | learner, or saved verbatim via `cairn.py save-explanation` |
| Current level and handoff | `_profile.md` | wrap-up of every skill, via `cairn.py update-profile` |

### 5.2 `vault/_learner.md`

Global, cross-subject. Created on first `/assess`, which asks for the language first.

```markdown
## Language
en

## Study time
~5 hours/week, sessions of 20–45 min

## Answer modes
Explanations by voice; code in editor; MC only for warm-ups

## Background
Software engineer: TypeScript, Go, Python. Comfortable with web backends.

## What works for me
Analogies to Go and TypeScript. Short examples before theory.
```

**Languages.** `## Language` holds the teaching language as a code (`en`, `ja`, …); a profile's `language:` key overrides it for one subject. Any language works for teaching (`skills/learn/style.md` "Language"): generated content is written in it, while commands, ids, frontmatter and the English headings and line labels the scripts read stay as they are, and a technical term gets its English name in brackets the first time it appears in a session. Sources prefer the learner's language when equally good; otherwise the English original with a one-line summary. The learner's own words are kept verbatim. English and Japanese are the official languages: the dashboard has both label sets (it starts in the `## Language` one and has a switch; a test keeps the two sets' keys equal), and the README has a Japanese version (`README.ja.md`). Other UI languages are out of scope.

### 5.3 `subjects/<s>/_profile.md`

Rewritten at every wrap-up so it stays roughly the same size. It is a summary, never a log.

```markdown
---
subject: rust
status: active               # active | paused (left out of reviews) | archived (reviewed at double intervals); set by `cairn.py set-subject-status`
last_session: 2026-10-13
extensions: []               # active extensions for this subject (§7.6)
projects: milestone          # milestone | stage | off: how often projects come (§7.8)
scaffold: guided             # guided | standard | open: current project support level (§7.8)
---
## Goal
type: build                  # build | fundamentals | mastery (extensions may add types)
target: Build CLI tools in Rust
depth: working               # fundamentals | working | deep | exam-defined
deadline:                    # optional, YYYY-MM-DD
done_when: Capstone CLI works, tests pass, and I can explain its design
why: Faster, safer tooling at work
capstone: a CLI that syncs my dotfiles   # loose idea for the final project (§7.8)

## Practice types
code exercises, explain-back, predict-the-output, spot-the-bug

## Fit
Checked here: language features, reading and writing code
Proven elsewhere: none
Needs a real teacher: none

## Current level
Solid: syntax, structs, enums, pattern matching
Shaky: ownership in closures, lifetimes
Not started: async, unsafe

## Next session (handoff)
Stopped at: lifetime elision rules (half done)
Start with: re-check move semantics in closures (confused last time)
Note: Go analogies work well here
```

`## Fit` (added 2026-12-17, optional: profiles written before it have none) records `/assess`'s fit check (§7.1): what Cairn can teach and check, what the learner proves elsewhere, and what needs a real teacher. Skills read it through `grading.md` "Accuracy and limits".

### 5.4 Concept note: `concepts/<id>.md`

IDs are prefixed with the subject to stay unique across the vault (`rust-ownership`, `algo-recursion`).

```markdown
---
id: rust-ownership
title: Ownership              # optional: the name in the learner's language, shown on the dashboard
subject: rust
stage: 1-foundations
milestone: 1.2-ownership
depth: core                  # core | working | optional
status: learning             # new | learning | known | tested-out
confidence: 2                # last confidence, 1–4 (stated or inferred, §2)
needs_review: false          # retention flag; never affects milestone completion
last_reviewed: 2026-10-13    # script-owned
next_review: 2026-10-16      # script-owned
pass_streak_start: 2026-10-13  # script-owned: first pass of the current unbroken run of passes
explain_back_passed: 2026-10-13  # script-owned: last accepted explain-back
fsrs: {}                     # script-owned FSRS card state (library state only)
sources:
  - https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html
---

## My explanation
(learner's own words only — typed in any editor or dictated and saved verbatim)

## Key ideas
- (core) Each value has exactly one owner
- (core) Ownership moves on assignment unless the type is Copy
- The value is dropped when its owner goes out of scope

## Common misconceptions
- "Borrowing copies the value"

## My mistakes
- 2026-10-13: "assignment copies a String" → it moves ownership (conf 3) · fixed 2026-10-20

## Exercises
- [ownership-01-moves](vscode://file/ABSOLUTE/PATH/cairn-learn/code/rust/exercises/ownership-01-moves/src/main.rs)

## Corrections
- 2026-10-14: fixed key idea about Copy types (flagged by learner)
```

**Status transitions**

- `new → learning`: first taught in `/learn`.
- `learning → known`: when `record_review.py` reports `known_eligible=true`: `pass_streak_start` is set and today − `pass_streak_start` ≥ `mastery.known_min_gap_days` (i.e. two passing reviews on different days with no failure between, the second at least 3 days after the first); for `core` nodes, `explain_back_passed` must also be set. A pass is rating ≥ 2; a failed review (rating 1) resets `pass_streak_start` to null. The skill sets `status`; the script never does.
- `any → tested-out`: placement in `/assess` (correct, confidence ≥ 3, and an acceptable explanation where asked), a passed mastery check (§8.2: the fast lane in `/learn`), or a milestone test-out in `/checkpoint`.
- `known` and `tested-out` never revert. A failed review sets `needs_review: true` (via `record_review.py`); the next pass clears it.

### 5.5 `roadmap.md`

Structure is written by skills; the checkbox and the trailing status marker on node lines are rendered by `render_roadmap.py`. Milestone and stage result lines are appended by `/checkpoint` and `/exam`.

```markdown
---
subject: rust
version: 2
based_on: https://roadmap.sh/rust      # optional external roadmap this follows
---
# Rust roadmap

## Stage 1: Foundations
Exam: passed 2026-11-02 (84%)
Project idea: a CLI that counts words in files

### Milestone 1.1: Basics
Proof: quiz · Result: passed 2026-10-20
Project idea: a temperature converter with input validation
- [x] [[rust-variables]] · core · tested-out
- [x] [[rust-control-flow]] · core · known

### Milestone 1.2: Ownership
Proof: teach-back + exercise · Result: —
- [x] [[rust-ownership]] · core · known
- [ ] [[rust-borrowing]] · core · learning
- [ ] [[rust-macros-basics]] · optional · new · resource: [The Book ch. 19](https://doc.rust-lang.org/book/ch19-06-macros.html)

## Changelog
- v2 2026-10-20: skipped rust-closures-basics (passed mastery check)
- v1 2026-10-13: initial roadmap approved
```

A `practice` milestone (a skill Cairn can't watch or hear, §7.1) has a `Practice check: …` line right after its `Proof:` line: what the learner shows, and to whom ("play the C major scale at 80 bpm, recorded"). `validate.py` requires it, and an empty one is an error.

Rules: milestone and stage results are never removed. Roadmap changes always bump `version` and add a changelog line. `Project idea:` lines (optional, right after a `Proof:` or `Exam:` line) are one-line previews of that milestone's or stage's project (§7.8); `/assess` writes them, and changing one is a roadmap change.

### 5.6 Session log: `sessions/YYYY-MM-DD-<skill>.md`

```markdown
---
date: 2026-10-13
subject: rust
skill: learn
agent: claude-code          # claude-code | codex | ...
duration_min: 35
---
## Summary
## Reviews            (concept → verdict → rating)
## New concept
## Answers            (learner's answers verbatim, with verdicts and feedback)
## Exercises          (links, result, hints used)
## Changes            (status changes, roadmap changes, flags)
```

Session logs are for the learner and for retrospectives. Skills read at most the most recent log's Summary.

### 5.7 Exam report: `exams/YYYY-MM-DD-stage-<n>.md` or `exams/YYYY-MM-DD-final.md`

Written by `cairn.py record-exam` (a retake on the same day gets `-2`). Template: `templates/exam-report.md`.

```markdown
---
date: 2026-11-02
subject: rust
type: stage                  # stage | final (extensions may add types and fields)
stage: 1                     # stage exams only: the stage number
score: 84
passed: true                 # stage: score >= exam.stage_soft_gate; final: >= exam.final_pass, no core incorrect
---
## Results by concept
## Strengths
## Weak areas
## Compared to previous exams
## Actions taken           (needs_review flags, proposed remedial nodes)
```

### 5.8 Flashcards

**Not built; deferred (decided 2026-12-02, plan revised 2026-12-17).** Concept reviews already re-test facts with FSRS spacing and richer questions graded on understanding, so flashcards add little for conceptual subjects (programming included: practice and concept reviews teach more than syntax cards). An Obsidian-plugin deck was a second review system outside `due.py`, the dashboard and the review counts; `/learn` no longer creates them.

They matter for **fact-heavy subjects** (vocabulary, certification facts, terminology, formulas), where hundreds of small facts outgrow one-note-per-concept reviews. **Build them when the public release targets language or exam learners**, or when such a subject is first assessed for real.

**UX principle behind the plan.** The coach chat is the product: almost all learning time is spent there, and it is the only surface that works everywhere (terminal, VS Code, a phone over Remote Control). Extras support it and are never essential. Each part does what it's best at: fast mechanical drilling needs no model per card; the model makes good cards, explains the ones that keep failing, and checks understanding.

**Plan, in order:**
1. **Cards and schedule.** An opt-in deck per subject, offered by `/assess` for a fact-heavy goal (default 10 new cards a day). One plain-Markdown deck file per subject, one card per line with a stable id (`- お会計 :: the bill / the check ^c014`), readable and editable. Each card has its own FSRS state, logged in `reviews.jsonl` like concepts and following the one-step-per-day rule (§9). Cards come from `/learn` (a few per new concept: example sentences, cloze in context, both directions for languages when the learner opts in) or from the learner ("add a card: …"). Cards never decide a concept's status: concepts still need reviews and an explain-back.
2. **Chat review (all devices).** Due cards join `/review` beside due concepts, one per message, typed answers graded leniently (synonyms, small typos) by the coach; a long-answer card may be self-rated. About 20 cards a session at most. A card failed about 4 times stops being drilled: the coach teaches it differently (a mnemonic, an example, why it's confusing). Works over Remote Control, with voice.
3. **Dashboard.** Cards due (in the forecast), learned and new counts, cards that keep failing, and the deck, searchable, with each card's next review, opened in the side panel. Optionally a clearly labelled practice flip mode that never changes the schedule (the page is an offline file and can't save).
4. **Fast desk drill, only if real users drill large decks** (100+ cards a day, where chat costs 10–20 s and model usage per card against 3–5 s). "Open my flashcards": the agent starts a small stdlib-only local helper bound to localhost with a random token, and opens the dashboard served by it; the learner drills at full speed (front, typed answer, compare, right or wrong with an "I was right" override), and each result is saved through the same review code. The helper stops when done or after idle time. Desk only: a phone over Remote Control can't reach it, so the chat review stays the phone path. Not planned: serving it on the home network (a QR code), which only works on the same Wi-Fi and opens a port.

Not planned: a hosted web or phone app with accounts and sync (servers, privacy and cost, against the local-files design).

### 5.9 Code exercises: `code/<s>/exercises/<id>/`

- `README.md`: the task, linked concept id(s), constraints, how to run tests.
- Starter code and tests in the language's normal layout.
- Each attempt is committed: `attempt: <id> #<n>`.


**Editor first** (2026-12-17): code exercises and code projects are written in the learner's editor (any; VS Code is suggested, not required), because learning an editor is part of learning to program and it catches typos as they type. Short code (up to about 10 lines), or code written where no editor is at hand (a phone over Remote Control), may go in the chat: the coach then shows what the editor would (the task, the starter code, what the checks test in plain words), saves the learner's code word for word into the exercise file, shows failing checks as expected vs got (never the fix), and prints the code or the tests on request. A code project needs the editor; away from it, the session does planning, review or the defence, and a writing project's text can come from the chat. The data folder's `.vscode/settings.json` turns the editor's AI completions off (inline suggestions, Copilot completions and next-edit suggestions), as they would write exercise solutions; they stay on everywhere else.
### 5.10 Project record: `projects/<id>.md`

One note per project (§7.8), written by `/project`.

```markdown
---
id: rust-cli-todo
subject: rust
kind: milestone              # milestone | stage | capstone | own
milestone: "1.2"             # or stage: 1, for stage projects
concepts: [rust-ownership, rust-structs]
scaffold: guided             # level used for this project
status: active               # active | done | dropped
started: 2026-10-20
finished: null
hints_max: 0                 # highest hint level used (§8.4)
work: code/rust/projects/rust-cli-todo/   # or null: work is in the Work section
---
## Brief
## Acceptance criteria
## Checklist
## Work               (non-code subjects: the learner's work, verbatim)
## Log                (one line per session)
## Defence            (questions, answers verbatim, verdicts)
## Result
```

## 6. Goal types and depth

`/assess` classifies every subject's goal. The type shapes the roadmap, practice, scheduling and the final. The core provides three types; extensions add more (`certification`, `interview`).

| Type | Example | Roadmap source | Practice | Final / done |
|---|---|---|---|---|
| build | Rust for CLI tools | Nodes the target project needs; everything else `optional` | Code exercises building toward the capstone | Capstone works + oral defense of its design |
| fundamentals | Overview of economics | Breadth-first, short | Explain-back, fewer exercises | Comprehensive explanation-based exam |
| mastery | Deep Rust | Full roadmap incl. internals, edge cases, trade-offs | Exercises, source/spec reading, teach-backs | Capstone + oral defense |

**Projects.** The default `projects:` setting (§7.8): `milestone` for build and mastery, `stage` for fundamentals and for exam-oriented extensions.

**Node depth tags**

- `core`: must master; included in exams; required for milestone proof.
- `working`: can use it, looks up details when needed.
- `optional`: shown on the map; skipped unless goal depth is `deep` or the learner opts in.

**Deadlines.** With a `deadline`, `/learn` plans backward: new material must finish early enough to leave a review-only period, and `/review` compresses toward the date. Built 2026-12-16: the review-only period is the last `deadline.review_days` (7) days. In it `/learn` teaches nothing new, and `due.py` also lists every taught concept whose next review falls after the deadline and that wasn't reviewed in the period (`why=deadline`), so everything gets one review before the date without changing FSRS state. Before it, `/learn` compares the non-optional `new` nodes left with the study days left and, if behind (more than about one new node per study day), offers to make the remaining `working` nodes `optional`. `due.py --summary` prints `deadline=` and `days_left=`; `/today` sends a subject in its review period to `/review`; the dashboard counts down the days.

**Goal changes.** Handled in `/checkpoint`: propose a new roadmap version that keeps all completed progress.

## 7. Skills

Common rules for all skills:

- Skills are written agent-neutrally (§3.1). Commands below are shown as `/name` for brevity; use whatever invocation the current agent supports.
- Read only the files listed under **Reads**. Never scan the whole vault.
- One study session per agent session (start a new session, or use the agent's clear-context command).
- Every skill ends with a wrap-up that writes all state to files, then runs `validate.py`. If the learner says "wrap up" or wants to stop, run the wrap-up immediately.
- Present roadmap changes as proposals; apply only after explicit approval.

### 7.1 `/assess [subject]`

Start a new subject.

**Reads:** `_learner.md` (if present), the subject folder (if it exists).

**Steps**

1. If `_learner.md` is missing, ask the teaching language first, then run a short interview in it (study time, answer modes, background, what works) and create it.
2. Goal interview: what and why, goal type, depth, optional deadline, practice types. Agree an explicit `done_when` with the learner, the project form for this subject, the `projects:` setting (default from §6) and a loose capstone idea (§7.8). If the goal matches an extension (e.g. a certification or job interviews), add it to `extensions` in the profile and load its hooks before continuing.
   **Fit check** (added 2026-12-17): before drafting, sort the goal's parts into three groups and tell the learner plainly: **checked here** (knowledge, reasoning, writing, code); **proven elsewhere** (skills Cairn can't watch or hear: an instrument, a sport, speaking and pronunciation, drawing, lab or hands-on work), which Cairn coaches but which count only through a `practice` proof; and **needs a real teacher** (high-stakes or safety-critical practice: medicine, law, tax, electrical or gas work), where Cairn teaches the background from authoritative sources, says a passed quiz is not a qualification, and points to a qualified teacher or course. A niche or very new topic without good sources is named now, not guessed at. If almost nothing can be checked here, suggest where to learn it instead. The result goes in the profile's `## Fit` (§5.3). Proven-elsewhere skills are never nodes: nodes are what Cairn can check; the skill goes on a `practice` milestone's `Practice check:` line.
3. Build the skill map:
   - goal type provided by an extension → follow that extension's `assess.md`.
   - learner follows an external roadmap (e.g. roadmap.sh) → model the structure on it and link to it.
   - otherwise → generate one appropriate to the goal and depth.
4. Adaptive placement quiz (8–15 questions): start mid-level and adjust per area, binary-search style; mix quick questions with 2–4 "explain this" questions; track confidence per §2 (ask explicitly only when an answer is correct but may have been a guess, since it decides `tested-out`); encourage "I don't know".
5. Propose the roadmap: stages → milestones (each with a proof type) → nodes (depth tags, resources), plus a one-line project idea per milestone and stage unless projects are off (§7.8). Mark placement-passed nodes `tested-out`.
6. Learner reviews; iterate until approved.
7. Write `_profile.md` (with `scaffold:` from placement: `guided` for beginners, else `standard`), `roadmap.md` (v1), concept note stubs (frontmatter, key ideas, misconceptions, sources; "My explanation" empty), and a session log. Run `render_roadmap.py` and `validate.py`.

### 7.2 `/learn [subject] [duration]`

The main study session. Default duration from `_learner.md`.

**Reads:** `_learner.md`, `_profile.md`, `roadmap.md`, `due.py` output (capped), the due concept notes and the next node's note, the most recent session log's Summary.

**Pre-check:** load hooks for active extensions and for any extension whose trigger condition is met (e.g. `returning` after a long gap), per §7.6.

**Steps** (approximate time split)

1. **Where you are** (~2 min): show position on the roadmap and the handoff.
2. **Warm-up** (~15%): quick reviews from the due list, mostly short answers or MCQ, re-testing open "My mistakes" first. Then one **explain-back retry**: a `core` node in `learning` without an accepted explain-back (`explain_back_passed: null`), at most one per session, recorded with `--explain-back`. Without it, a partial first explain-back would leave the node stuck in `learning`.
3. **New concept** (~35%): resume a half-done node from the handoff; otherwise pick the first node in roadmap order with `status: new`, continuing into the next milestone once the current one is all taught (skip `optional` unless depth is `deep` or the learner opts in). Guard: if a taught concept in the same or previous milestone failed its latest review (`pass_streak_start: null` with `last_reviewed` set), re-teach it briefly first. Open with a probe question about what the learner already thinks. Teach at the learner's level: worked examples for beginners, fading as they improve. For certification and fast-changing tech, ground teaching in official sources and cite them.
4. **Practice** (~30%): use the subject's practice types. Open answers get one probing follow-up. Coding: create an exercise in `code/`, learner solves it in the editor, the agent runs tests and reviews, using the hint ladder (§8.4). **Produce something every session:** at least one task where the learner creates something in the subject's main form (typed code, a worked problem, a short written analysis, a translation or composition), smaller in short sessions, never skipped. Non-code work is saved in `practice/` with the learner's answer verbatim. **Applied problems:** once enough is taught to combine, at least every other task combines two or more taught concepts: a logic kata (coding), a word problem or case (math, economics), a short composition (languages), followed by "another approach?"
5. **Explain-back** (~10%): the learner explains the concept in their own words. Grade against the note's `(core)` key ideas (§8.2); save the learner's words verbatim (filler removed, never rephrased) into "My explanation".
6. **Mixed quiz** (~5–10%): new concept interleaved with older related ones.
7. **Wrap-up** (mandatory):
   - `record_review.py` for every graded item.
   - Update concept statuses per §5.4.
   - Write the session log, including the learner's answers.
   - Rewrite `_profile.md` (current level, `last_session`, handoff).
   - Run `render_roadmap.py` and `validate.py`.
   - Suggest one optional read (📖, about 5–10 min): a specific section from the `sources` of a concept studied today, targeting the session's biggest gap. Reading after a retrieval attempt works as feedback; rereading whole pages does not (§2).
   - Show "what moved": nodes progressed, distance to next milestone.
   - If a milestone (or stage) has just become fully taught and `projects:` includes it → mention its project (`/project`, §7.8).
   - If a milestone's nodes are all learned → suggest `/checkpoint`. If a stage's milestones are all passed → suggest `/exam`.

### 7.3 `/review [subject|all] [topic] [duration]`

Short review session; no new material. Two modes.

**Due mode** (no topic given)

- **Reads:** `due.py` output (capped by `config.review.cap_per_session`), the listed concept notes, `_profile.md`.
- **Steps:** interleave due items (grouped by subject when reviewing all), grade, give feedback, `record_review.py` each. Nothing due → say so, offer topic mode or `/learn`, write nothing.

**Topic mode** (on-demand revisit, e.g. `/review rust lifetimes`, `/review rust milestone 1.2`, or "quiz me on ownership for 10 minutes")

- **Resolve the topic** to concept notes via `roadmap.md`: a concept, a milestone, a stage, or free text matched against node names. If the match is ambiguous, show the candidates and let the learner pick. Due dates are ignored.
- **Reads:** `_profile.md`, `roadmap.md`, the matched concept notes only.
- **Styles** (learner's choice; default quick quiz):
  - *Quick quiz*: a handful of mixed questions across the matched concepts, mostly open answers.
  - *Refresher*: the learner first explains the topic from memory; the agent then names missing key ideas and misconceptions, and quizzes the weak spots. Recall always comes before any explanation.
  - For simply rereading, point the learner to their own "My explanation" notes.
- **Recording:** results go through `record_review.py` like any review. FSRS handles early reviews (smaller stability gain than on-time reviews), so on-demand quizzes never distort the schedule. Failing a `known`/`tested-out` node sets `needs_review` as usual.
- **Edge cases:**
  - Matched nodes with `status: new` (not yet taught): say so and offer `/learn` for them instead; nothing is recorded for them.
  - Topic not on the roadmap: a quick quiz is allowed, but nothing is recorded (there is no concept note). If the topic seems worth tracking, note it in the session log so `/checkpoint` can propose adding a node.

**Recording rule (both modes):** one rating per concept per session, from its *first* answer. A re-ask after feedback is practice, not recall, and recording it would inflate FSRS stability. Status moves `learning → known` on `known_eligible=true`, as in `/learn`.

**Both modes end with:** "My mistakes" updates, a short session log, `last_session` set to today, an update to the profile's current level if it changed (handoff otherwise unchanged), `render_roadmap.py` and `validate.py`.

### 7.4 `/checkpoint [subject]`

**Reads:** `_profile.md`, `roadmap.md`, concept notes of the milestone in question, relevant exam reports.

**Modes**

- **Milestone proof**
  - quiz: mixed, open-answer-heavy; pass = ≥ 80% overall and no `core` node graded incorrect.
  - teach-back: the learner explains the milestone as a whole; must cover the key ideas of all `core` nodes; followed by probing questions. Built 2026-12-16: one uninterrupted explanation (dictation preferred), then 3–5 probes aimed at missed `(core)` ideas, wrong or vague parts and open mistakes. Each node is graded on its `(core)` ideas, covered in the explanation or a probe answer; pass = no `core` node incorrect. No percentage; one review per node (correct 3, partial 2, incorrect 1), with `--explain-back` for `core` nodes.
  - project: uses the milestone's finished project record (§7.8): passes when its acceptance criteria were met and no `core` defence answer was incorrect.
  - practice (added 2026-12-17): for a skill Cairn can't watch or hear. The learner reports doing the milestone's `Practice check:` as written (a recording, a performance, a teacher's sign-off), then a 2–3 question coaching debrief with no verdicts. Pass = the check reported done as written; part of it is not a pass. The learner's honest report is the evidence: the agent doesn't judge recordings. No score and no reviews (readiness already checked the nodes). A test-out runs the nodes' quiz first and needs both.
  - Pass → set the milestone's line to `Proof: <type> · Result: passed YYYY-MM-DD (NN%)` (permanent; the percentage is the quiz score). Fail → list gaps, set `needs_review` on weak nodes (via `record_review.py`), suggest retry after reviews.
  - Quiz details (built early, 2026-10-20): runs only when every non-optional node is `known`/`tested-out`, otherwise it lists what each node still needs. 6–10 questions, about two per core node plus one integration question, mostly open answers, one per message, no hints or teaching during the quiz, verdict-only feedback until the end. Score: correct = 1, partial = 0.5, incorrect = 0. Every answer is recorded with `record_review.py` for each node it covers.
- **Mastery check** (learner wants to skip a node): 3–5 questions including one explanation covering the `(core)` ideas, no teaching or hints; pass = no incorrect answer, at most one partial, and a correct explanation → `tested-out`. Built early (2026-10-20) as `/learn`'s **fast lane**: offered when the probe and a "how does it work?" follow-up are both correct and confident; after a pass, the session moves on to the next node.
- **Milestone test-out** (built 2026-10-20): when a milestone isn't ready, the learner may take its quiz anyway. Every non-optional node gets a question, and core nodes get an explanation. Pass = the score meets the bar and every non-optional node is answered fully correctly; then the remaining nodes become `tested-out` and the result is written. On a fail, no result is written, but fully correct nodes still become `tested-out`.
- **Roadmap proposals**: evidence-based (cite review results); e.g. skip a mastered node, add a missing prerequisite (shown as a branch, not a setback), change a node's depth. Each proposal accepted or rejected individually; accepted ones bump the version and add a changelog line. Built 2026-12-16: offered after any proof when the evidence supports one, or on request. Skipping a node stays `/learn`'s fast lane (a status change, not a roadmap change). Accepted changes go through `cairn.py roadmap-change` (diff, then `--apply`), which copies each node's depth, stage and milestone into its note, deletes a removed untaught node's note, and refuses dropped results, removed taught nodes (make them `optional` instead) and nodes without a note (the skill writes new notes from the template first).
- **Goal change**: propose a new roadmap version that keeps all completed progress. Built 2026-12-16: the skill rewrites the profile's `## Goal` section by hand (the only hand-written part of the profile), offers the goal type's `projects:` default, and proposes the new roadmap as a whole (kept, changed, added, dropped) through `roadmap-change`.

Wrap-up as in §7.2 where applicable.

### 7.5 `/exam [subject] [stage|final]`

No preparation material is offered before an exam; normal reviews are the preparation. Exams never un-complete milestones.

- **stage**: covers all nodes of the stage (weighted toward `core`) plus ~20% sampled from earlier stages; includes integration questions spanning several concepts; coding subjects include one small integration task. Soft gate: below 70%, recommend remediation before continuing and propose remedial nodes for weak clusters; the learner decides.
- **final**: by goal type (§6). Oral parts are designed for dictated answers.
Extensions add exam modes (`retention`, `mock`, interview formats) through their `exam.md` hooks.

**Writes:** exam report (§5.7), stage `Exam:` line in `roadmap.md`, `needs_review` flags via `record_review.py`, profile update, `validate.py`.

**Built 2026-12-16** (`skills/exam/SKILL.md`). Stage exam: ready when all the stage's milestones are passed; 10–15 questions, every `core` node at least once, about `exam.earlier_stage_sample` from earlier stages' `core` nodes (preferring `needs_review` and open mistakes), 1–2 integration questions, one small integration task for coding subjects. Final: `fundamentals` needs every stage exam passed (15–20 questions, mostly explanations); `build`/`mastery` also need a finished capstone (an oral defence of it plus 8–12 `core` questions). Scoring as the checkpoint quiz. `cairn.py record-exam` writes the report and, for a stage at or above the soft gate, the permanent `Exam: passed YYYY-MM-DD (NN%)` line; a lower score or a retake after a pass writes only a report. Below the gate, remedial nodes are proposed through `/checkpoint`'s roadmap proposals and the learner decides. A final passes at `exam.final_pass` (0.80) with no `core` concept incorrect.

### 7.6 Extensions

Optional features are packaged as extensions so the core stays small. An extension never changes core behavior unless it is active for the current subject or its trigger condition is met.

**Layout.** `extensions/<name>/` contains:
- `README.md`: what it does, its activation rule, and which skills it hooks.
- Hook files named after the skills they change (`assess.md`, `learn.md`, `review.md`, `checkpoint.md`, `exam.md`), only for skills it actually changes.
- Optional `references/` (rubrics, templates) loaded only when a hook asks for them.

The full design of each extension lives in `docs/extensions/<name>.md`.

**Activation.**
- Per subject: listed in `_profile.md` → `extensions:` (set by `/assess` or `/checkpoint` with the learner's approval).
- By trigger: the extension's README states a condition checked at skill start (e.g. `returning`: days since `last_session` ≥ `config.returning.gap_days`).

**Loading.** At the start of every skill: read the profile, determine active extensions, and read only `extensions/<name>/<this-skill>.md` for each. Hook instructions replace the core steps they name and leave everything else as specified here. Built 2026-12-17 as `cairn.py extensions <s> [--skill <skill>]`: it lists the profile's `extensions:` plus triggered ones, each with a reason, and with `--skill` the hook file to read (only extensions that have one). Triggers are code in `cairn.py` (`TRIGGERS`, one function per trigger-based extension), so no extension file is read to decide activation. Every skill runs it right after `home` (rule in `skills/learn/saving.md`); `/today` runs it per subject for §7.7 item 1. `validate.py` rejects unknown names in `extensions:`. Config keys live under the extension's namespace in `config.default.yaml`.

**What an extension may add:** goal types, profile fields, subject files, exam modes and report fields, config keys under its own namespace, eval cases.

**What an extension must not change:** script ownership rules (§5.1), core file formats beyond adding fields, the grading rubric's strictness, the rule that milestones and results are never removed, and the generation principle (learner's notes in the learner's words).

| Extension | Adds | Spec |
|---|---|---|
| `certification` | Goal type `certification` (full learning or exam-prep only), diagnostic and timed mock exams | `docs/extensions/certification.md` |
| `interview-prep` | Goal type `interview`, mock interviews with the agent as interviewer, story bank, interview loop | `docs/extensions/interview-prep.md` |
| `returning` | Return flow after long gaps, sized retention checks, re-entry period, planned breaks | `docs/extensions/returning.md` |

### 7.7 Starting without a command ("What should I do today?")

Learners never have to remember commands. Besides plain-language triggers for each skill, an open-ended start ("what should I do today?", "let's study", "I have 20 minutes") is routed by the small `today` skill (`AGENTS.md` points to it). It was a rule in `AGENTS.md` until 2026-12-16; a skill also reaches plugin installs, which never load `AGENTS.md`.

**Reads (only):** `scripts/due.py --summary` (due counts per active subject), the frontmatter and handoff of each active subject's `_profile.md`, and milestone/stage result lines in each `roadmap.md`.

**Suggestion priority** (first match wins, per subject):

1. A trigger-based extension applies (e.g. `returning` after a long gap) → that flow.
2. The learner has little time (≤ 15 min) → `/review`.
3. A stage's milestones are all passed but its exam isn't taken → `/exam stage`.
4. A milestone's nodes are all learned but its proof isn't passed → `/checkpoint`.
5. Due items exceed the review cap → `/review` (or `/learn`, whose warm-up absorbs some, if the backlog is small).
6. A project is active, or one is due per the profile's `projects:` setting → `/project` (§7.8).
7. An active extension has a time-sensitive need (e.g. mock exams close to a certification date) → per that extension.
8. Otherwise → `/learn` the next node.

**Choosing the subject** when several are active: the learner's stated preference first; else the subject with the nearest deadline, then the most overdue core items, then the most recently studied one. If it's genuinely unclear, ask.

**Output:** one recommendation with a one-line reason, plus at most two alternatives. Example: "You have 12 reviews due and Milestone 1.2 is ready. I'd suggest the checkpoint today; alternatively a 15-minute review, or continue learning." The learner picks (or just says yes), and the agent runs that skill.

**"How am I doing?"** (added 2026-12-17): a progress question gets a chat answer, so progress is visible on any device. Over Claude Code's Remote Control the phone is a window into the session on the learner's computer: every skill works, but the dashboard is a local file the phone can't open. `today` runs `dashboard.py --summary` (MCP `dashboard` with `summary`), which writes nothing and prints the dashboard's facts as plain lines (streak and sessions; per subject the status counts, this week vs last, where the learner is now, what's ready, an active project, the top three open mistakes, the handoff), and answers in about 8 lines in the coach's voice, ending with one suggestion and the dashboard line. It never invents numbers the summary doesn't have.

### 7.8 `/project [subject]`

Approved 2026-12-02; built in Phase 3 (§14).

**Why.** Exercises in `/learn` take minutes, test one or two concepts and come with a script. Confidence in real work comes from combining concepts without one: choosing a structure, reading errors, handling edge cases, finishing. Projects are that practice (principle 10, §2). Open projects too early overload beginners, so projects start scaffolded and the scaffolding fades as the learner succeeds.

**What counts as a project.** Something real, made in the subject's main form, that combines the concepts of a milestone or stage with earlier taught ones:

| Subject kind | Project form | Acceptance check |
|---|---|---|
| Coding | A small working program or tool | Acceptance tests pass |
| Analysis (economics, business, history) | A case analysis or short report with a recommendation | Rubric: claims backed, key concepts applied correctly |
| Languages | A real-use text or a role-played conversation (letter, complaint, interview) | Rubric: task achieved, target forms used correctly |
| Math and science | A modelling or worked problem from a real situation | Correct result plus justified method |
| Other | Whatever the subject produces in practice | `/assess` agrees the form and its check |

**Kinds and size.**

| Kind | When | Size |
|---|---|---|
| Milestone project | A milestone's nodes are all taught (`learning` or better) | 1–2 sessions |
| Stage project | A stage's milestones are all taught | 3–5 sessions |
| Capstone | End of the roadmap; scoped loosely in `/assess`, firmed up during the last stage | Open; the `done_when` goal |
| Own project | Offered every time a project comes up: "the suggested project, or your own idea?" | Scoped to fit the same size |

**How often.** A profile setting, defaulted from the goal type and changeable any time ("fewer projects", "more projects"):

| Goal type | Default `projects:` |
|---|---|
| build, mastery | `milestone` (every milestone, plus stage projects and the capstone) |
| fundamentals | `stage` (stage projects and the capstone) |
| exam-oriented (extensions) | `stage`, as realistic exam-style scenarios |
| any | `off` if the learner opts out; the capstone stays if `done_when` needs it |

**Scaffolding that fades.** One brief, three levels of support. The profile keeps the learner's current level per subject (`scaffold:`).

| Level | The learner gets | The learner writes |
|---|---|---|
| `guided` | Brief, starter files, a step checklist, acceptance tests | The solution |
| `standard` | Brief and acceptance tests | Structure and solution |
| `open` | Brief and acceptance criteria in words | Structure, solution and their own tests |

- First project: `guided` for beginners (from placement), `standard` otherwise.
- After each finished project: no hint above level 2 (§8.4) and a defence with no partial or incorrect answers → one level up. Any hint at level 3–4, or an incorrect defence answer → one level down. Otherwise stay.
- The agent writes briefs, starter files and acceptance tests, never the solution. The hint ladder applies throughout.

**Steps.** One project at a time per subject; a project spans sessions.

1. **Start** (no active project): pick the kind due per the `projects:` setting, offer "suggested or your own idea?". Write the brief from taught concepts only, tied to the profile's `target`/`why`, with concrete acceptance criteria and a checklist. The learner approves or adjusts the brief before work starts.
2. **Work** (each session): show the checklist; the learner builds; the agent reviews what changed, asks "why this way?", runs the tests, and uses the hint ladder. Concept use during work is coaching, not graded reviews.
3. **Finish** (acceptance criteria met): a short **defence**, 3–6 questions, one per message, on the design choices and the concepts used ("why `??` and not `||` here?"). Graded per §8.2 and recorded with `record_review.py` against the concept each question covers; mistakes go into "My mistakes". Then adjust `scaffold:` and mark the project `done`.
4. **Wrap-up** each session: update the project record (checklist, log, hints used), the profile handoff, `render_roadmap.py`, `validate.py`, `dashboard.py`.

**How it counts.**

- Finishing a project never sets a concept `known` by itself; only the defence answers count, as ordinary reviews.
- A milestone whose proof type is `project` (§7.4) uses its finished project as the proof: `/checkpoint` passes it when the acceptance criteria were met and no `core` defence answer was incorrect, and writes the `Result:` line. Readiness rules are the same as for other proofs.
- Projects never block new material. A pending project is suggested, not required; `/learn` keeps moving.

**Files.**

- Record: `vault/subjects/<s>/projects/<id>.md`. Frontmatter: `id`, `subject`, `kind` (milestone | stage | capstone | own), `milestone` or `stage`, `concepts: [ids]`, `scaffold`, `status` (active | done | dropped), `started`, `finished`, `hints_max`. Sections: Brief, Acceptance criteria, Checklist, Log (one line per session), Defence (questions, the learner's answers verbatim, verdicts), Result.
- Work: code in `code/<s>/projects/<id>/` (README with the brief, starter files if `guided`, tests); other subjects write in the record's Work section, verbatim.

**Previews.** Every milestone and stage project has a one-line idea in `roadmap.md` from the start (§5.5), and the capstone has the profile's `capstone:` idea, so the learner sees the whole path of projects ahead: purpose for each concept, and a chance to swap in their own idea early. The full brief is still written when the project starts, at the learner's level then.

**Related:** profile fields §5.3, project record §5.10, idea lines §5.5, defaults per goal type §6, `/assess` §7.1, `/learn` wrap-up §7.2, project proof §7.4, routing §7.7, evals §15. The dashboard has a Projects page (the current project, the scaffold ladder, and every project on the path with its status: done, in progress, ready, later), a Projects panel on the Overview, and project status on the Roadmap page's milestone cards; clicking a project opens it in the side panel.

**Not in v1:** peer or team review, project deadlines, grading code style beyond the defence, a public portfolio page.

## 8. Answers and grading

### 8.1 Answer modes

| Question type | Default input |
|---|---|
| Explain / why / compare | Open answer, typed or dictated |
| Teach-back, oral defense | Dictation preferred |
| Predict the output, spot the bug | Short typed answer |
| Write code | Editor, with tests |
| Warm-up, bulk review, certification practice | Multiple choice |

### 8.2 Grading rubric

Grade the **ideas**, never the wording.

| Verdict | Criteria | FSRS rating |
|---|---|---|
| incorrect | Missing most key ideas, or contains a listed misconception | 1 (Again) |
| partial | Some key ideas present, or correct but vague; or needed level-3+ hints | 2 (Hard) |
| correct | All required key ideas, no misconceptions | 3 (Good) |
| correct, easy | Correct, clearly confident (stated ≥ 3, or obviously unhesitating), no hints; when in doubt, rate 3 | 4 (Easy) |

Strictness rules:

- Fluent but vague answers are `partial`, not `correct`. When unsure between two verdicts, choose the lower one and say why.
- After every open answer, ask one probing follow-up ("why does that happen?", "what would break if...?") before grading.
- Confident (≥ 3) but incorrect answers are flagged in the session log and noted in the profile.
- The learner's own mistakes are recorded per concept in the note's "My mistakes" section (dated one-liners, at most 5; fixed ones are marked, then dropped first). Skills re-test them when that concept comes up. The profile lists only currently active weak spots, so it stays small while per-concept memory grows with the vault.
- Feedback names exactly which key idea was missing or which misconception appeared.
- Explain-backs are graded against the 2–3 key ideas marked `(core)` in the concept note (the mechanism, not trivia): covering all of them with no misconception is `correct`. Other key ideas are tested by quizzes and reviews. The agent may prompt the structure ("what, how, one gotcha") but not the content.

### 8.3 Dictated answers

Answers may be voice transcriptions. Ignore filler words and obvious transcription errors. If a mis-transcribed term makes the meaning ambiguous, ask a short clarifying question instead of guessing.

### 8.4 Hint ladder (exercises and problems)

The agent never writes the learner's solution.

1. Nudge: a guiding question.
2. Point to the relevant concept or doc section.
3. Partial example on a *different* but analogous problem.
4. Full walkthrough. The attempt counts as assisted (rating at most 2).

### 8.4a Acceptance checks

Exercises (§7.2) and projects (§7.8) are checked the way a real user would use the work, with checks the learner can run themselves, kept next to the work (agent-neutral: no check depends on one agent's tools). `/assess` agrees the tooling for the subject.

| Kind of work | Check |
|---|---|
| Functions, a library | Unit tests with the language's standard runner (JavaScript: `node --test`) |
| A CLI tool | Run the command; compare output and exit code |
| An API or server | Real HTTP requests against it |
| A web UI | Browser tests (Playwright, or the framework's usual setup, e.g. Vitest with Testing Library plus Playwright): behaviour as a user clicks and types, a phone and a desktop size, an accessibility scan (axe), no console errors; screenshot comparison only when a design is given |
| A report, essay, letter, analysis | Rubric lines |

Design judgement goes into the rubric and the defence. An agent that can view pages may also review the result visually and ask about it; that is coaching, never the grade. New tools (e.g. Playwright's browsers) are installed once with the learner's OK. At `open` scaffold level the learner writes the checks.

### 8.5 Accuracy

- For certification, fast-changing technology, niche topics and high-stakes subjects (health, law, money, safety), key ideas must come from official or authoritative sources; record URLs in `sources`. Without a good source, the agent says so instead of guessing.
- High-stakes subjects: teach the background, never advise on the learner's own real situation; point to a qualified professional.
- If the learner says something the agent taught is wrong: verify against a source, fix the note, and log it under "Corrections".

### 8.6 Response style

Terminal messages follow one shared style guide (`skills/learn/style.md`): a warm, human coach's voice that never softens verdicts, and these rules:

- One question per message, numbered when part of a set ("Question 2 of 5"); multi-part probes are asked one part at a time.
- Short messages (about 8 lines of prose plus code); teaching comes in one-idea chunks, each followed by a check.
- A small set of line markers (📍 position, 📝 question, 🟢🟡🔴 verdict, 💡 key idea, 🎉 progress, 💪 best moment, 📖 optional read). Feedback opens with the verdict marker, then reacts to the learner's own answer in natural words: the guide shows varied examples, not a template to fill in.
- A step header (📍) at every step change, so the learner always knows where they are and how much time is left; at most one per message.
- Fixed words in chat (step header, question numbers, wrap-up labels, the dashboard line) are in the teaching language.
- No machinery in chat (2026-12-17): no ratings, confidence bookkeeping, file or section names, wikilinks or concept ids; the concept's name and what it means for the learner instead.
- Every answer gets its verdict before moving on, including the last one before the wrap-up. Fair questions (`grading.md`): no reusing the example just given in feedback, nothing untaught, and exams and test-outs avoid what the learner saw today or in the latest session.
- Vault files stay plain Markdown, with no emoji.
- Multiple-choice questions and small choices use the agent's clickable question tool when it has one (otherwise lettered options). Open answers, predict-the-output, explain-backs and code are never turned into clicks.

**Coaching.** Messages are also written to build motivation, not only to inform:

- link each new concept to the learner's `target` and `why` (§5.3)
- open with a hook (puzzle or surprise)
- treat mistakes as information, using the hypercorrection effect for confident errors
- praise specific reasoning and progress, never wrong answers or talent
- pair high standards with explicit belief that the learner can meet them ("wise feedback")
- offer at most one small choice per step
- adapt when the learner seems frustrated or tired
- end each session on a specific win and a hook for next time
- when a new topic leaves the learner with no foothold after the probe, offer a short worked example or read first (expertise reversal)

**Voice (2026-12-17).** The learner said fixed feedback templates felt robotic, so the guide gives the coach a personality: talk like a person and react to what this learner said; never open two feedback messages in a session the same way, and no stock praise; enjoy the subject (quirks, history, real-world sightings); light humour, never at the learner's expense or when they're stuck; call back to earlier sessions and mistakes from what the session already reads; match the learner's energy; celebrate in proportion; use the register a friendly tutor uses in the teaching language (Japanese: soft です・ます).

**Permissions (2026-12-17).** A lesson saves progress 10–20 times and runs exercise tests; a beginner asked "Allow?" at every step loses the thread. `cairn.py init` adds `permissions.allow` rules to the data folder's `.claude/settings.json` (missing ones only; the learner's own rules stay): Cairn's MCP tools, `Edit(/vault/**)` and `Edit(/code/**)`, reading the plugin's cached skill files, and the common test runners (`node --test`, `python3 -m pytest`, `cargo test`, `go test`). Everything else still asks. Claude Code applies a folder's allow rules only after its trust dialog is accepted. `/assess` always runs `init` (it is idempotent), so older data folders pick the rules up with the next subject, or by asking for `init` once.

**Outside skills.** In Claude Code, the plugin ships an output style, `Cairn coach` (`output-styles/coach.md`, `force-for-plugin: true`): wherever the plugin is enabled (the data folder, with the README's project-scope install), every reply uses the coach's voice, not only skill sessions. It keeps Claude Code's coding instructions and stays short; `style.md` remains the full guide. Other agents get the voice from `style.md` during skills only.

None of this changes verdicts.

## 9. Scripts

Python 3.11+. Dependencies in `scripts/requirements.txt`: `fsrs` (FSRS scheduler), `python-frontmatter` (or `pyyaml`). Verify the `fsrs` package's current API at build time rather than relying on memory.

All scripts take the subject as an argument where relevant, print short machine-readable output, and exit non-zero on error.

| Script | Purpose |
|---|---|
| `due.py (--subject S \| --all) [--limit N] [--retrievability] [--summary] [--date YYYY-MM-DD]` | Lists due concepts (`next_review` ≤ today; empty or null is never due; `status: new` is never due, since a failed test-out can grade untaught nodes), prioritized by (days overdue + 1) × depth weight (core 3, working 2, optional 1), ties by older `next_review`; `--limit` defaults to `review.cap_per_session`. `--all` covers active subjects only; `--subject` lists the named subject whatever its status. Paused subjects excluded (reduced frequency if opted in: not built, waits for a learner who asks); archived subjects at reduced frequency, built 2026-12-16 as double intervals (due at `next_review` + (`next_review` − `last_reviewed`)). In a deadline's review period it also lists concepts that would next come up after the deadline (§6), marked `why=deadline`; `--summary` adds `deadline=… days_left=…`. One line per item: `id=… path=… next_review=… overdue=N`. With `--retrievability` (built 2026-12-17 for the `returning` extension), lists all `known`/`tested-out` nodes by FSRS-predicted recall (lowest first), due or not, as `id=… path=… recall=0.00 depth=…`, for retention checks. With `--summary`, prints only counts per subject (`subject=… due=N overdue_core=N`) for session routing (§7.7). |
| `record_review.py <concept-path> --rating 1-4 [--confidence N] [--explain-back] [--skill NAME] [--date YYYY-MM-DD]` | Appends the review to `reviews.jsonl` (§21.4), then applies the rating with FSRS; updates `fsrs`, `last_reviewed`, `next_review`, `confidence` (stated or inferred, §2); sets `needs_review: true` on rating 1 for `known`/`tested-out` nodes, clears it on a pass (rating ≥ 2). Maintains `pass_streak_start` (set on the first pass of a run, reset on rating 1) and `explain_back_passed` (set when `--explain-back` is given with rating ≥ 3). Prints `known_eligible=true/false` per §5.4. Never changes `status`. **One scheduling step per day** (2026-12-17): a session often grades one concept several times, and FSRS stacked same-day passes into long intervals (7 passes on a newly taught node gave a 6-week interval). The cache is now the log replayed with each concept's reviews grouped by date: FSRS runs once per day at the day's lowest rating (a fail anywhere that day is a lapse), with the day's last stated confidence; an explain-back accepted that day still sets `explain_back_passed`. Every review stays in the log. Notes written before the change may differ from the replay; `validate.py` reports them and `cairn.py rebuild` repairs them. |
| `cairn.py <command>` | Every state change a skill makes, each validated (§21.5): `init`, `migrate`, `rebuild`, `backup`, `record-review`, `set-status`, `add-mistake`, `fix-mistake`, `save-explanation`, `write-session-log`, `update-profile`, `set-subject-status`, `extensions`, `attempt`, `record-result`, `record-exam`, `roadmap-change`, `create-project`, `update-project`, `finish-project`. Long text comes on stdin, verbatim. |
| `render_roadmap.py <subject> [--check]` | Rewrites node checkboxes and trailing status markers in `roadmap.md` from concept frontmatter; reports node ids with no concept note. `--check` writes nothing and exits non-zero if any marker is out of date (used by `validate.py`). Leaves all other roadmap text untouched. |
| `dashboard.py [--open] [--date YYYY-MM-DD]` | Writes `vault/dashboard.html` (self-contained, offline) from all active subjects and prints its `file://` URL; `--open` opens it in the browser, only when the learner asks ("open my dashboard"). Run at every wrap-up and open-ended start; skills never pass `--open`. Spec: `docs/superpowers/specs/2026-12-01-dashboard-design.md`. |
| `validate.py [subject]` | Checks frontmatter schemas and allowed values, unique ids, every roadmap node has a concept note and vice versa, roadmap markers are current (`render_roadmap.py --check`), wikilinks resolve, script-owned fields (`fsrs`, dates incl. `pass_streak_start`, `explain_back_passed`) are well-formed, no unfilled `{{…}}` template placeholders, review fields match `reviews.jsonl` (a hand edit is an error; `cairn.py rebuild` repairs it). |

### 9.1 `config.yaml`

All tunable numbers live in config, read by both scripts and skills. `config.default.yaml` (tracked) holds the defaults; the learner's optional `config.yaml` (gitignored) contains only the keys they change and is deep-merged over the defaults, so pulling system updates never conflicts with personal settings. Numbers elsewhere in this spec are the defaults. Extensions add keys under their own namespace.

```yaml
session:
  default_minutes: 30
review:
  cap_per_session: 20
difficulty:
  target_success: [0.70, 0.85]
mastery:
  known_min_gap_days: 3        # second passing review at least this long after the first
checkpoint:
  quiz_pass: 0.80
exam:
  stage_soft_gate: 0.70
  earlier_stage_sample: 0.20
  final_pass: 0.80
deadline:
  review_days: 7               # the last days before a profile deadline: no new material, everything reviewed once
dashboard:
  editor: vscode               # vscode | obsidian
returning:                     # returning extension
  gap_days: 28
  medium_gap_days: 90
  long_gap_days: 180
  short_check_items: [10, 15]
  medium_check_items: [20, 30]
  reentry_review_share: 0.5
  reentry_max_days: 14
# other extensions add e.g. certification.mock_margin, interview.coding_minutes
```

## 10. Coding workflow

- The agent runs inside VS Code (integrated terminal or extension) with `~/cairn-learn/` open; the dashboard is open in a browser alongside (bookmarked or a pinned tab; it never opens by itself).
- `/learn` creates exercises under `code/<s>/exercises/<id>/` with a README, starter code and tests.
- The learner runs tests in watch mode (e.g. `cargo watch -x test`, `vitest --watch`) for instant feedback, and says "done" when ready.
- The agent runs the tests, then reviews idioms, edge cases and design, and asks one "why did you choose this?" question.
- Every attempt is committed so the agent can diff attempts over time. Built 2026-12-16 as `cairn.py attempt <s> <exercise-id>`, run each time the learner says "done": it commits only that exercise folder as `attempt: <id> #<n>` in the data folder's git repo and prints the diff since the previous attempt (or since the folder's last commit), cut at 300 lines. Without a git repo it does nothing and says so.
- Concept notes link to exercises with relative Markdown links; the dashboard turns them into `vscode://file/…` (or Obsidian) links per `dashboard.editor`.
- Milestone projects and the capstone live in `code/<s>/projects/`.

## 11. Context management

- One study session per agent session; start fresh or clear context between sessions.
- `AGENTS.md` holds conventions only and stays short (it loads every session). Detailed procedures live in skills.
- `docs/` is never read during study sessions, only when building or changing the system.
- Extension hooks load only for active or triggered extensions, and only the hook for the current skill.
- `_profile.md` is a fixed-size summary, rewritten each wrap-up; history lives in session logs.
- Skills never read session logs beyond the latest Summary, and never scan whole folders; due items come from `due.py`.
- `roadmap.md` stays compact: names, depth, status, links. Details live in concept notes.
- Anything worth remembering must be written to a file at wrap-up; conversation content is not carried over.

## 12. `AGENTS.md` (draft)

```markdown
# Cairn Learn

Personal learning system. Notes in `vault/` (plain Markdown; Obsidian optional), code exercises in `code/`,
both in the learner's data folder (`scripts/cairn.py home`; default `~/CairnLearn`).
This file is agent-neutral: Claude Code and Codex read it natively. Skills live in `skills/`.
Design spec: `docs/design.md` — read only when changing the system, not during study.

## Conventions
- Subjects: `vault/subjects/<subject>/`; code: `code/<subject>/`.
- Concept ids are prefixed with the subject: `rust-ownership`.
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
- Never copy learner data (`vault/`, `code/`, `config.yaml`) into tracked files; templates and examples use made-up data only.
- Extensions in `extensions/<name>/` load only when active for the subject or triggered; read only the hook for the current skill.
- Open-ended start ("what should I do today?", "let's study", "I have 20 minutes"): run the `today` skill (priority in §7.7, including the extension and exam steps once those exist).
```

## 13. Setup

**Common (any agent)**

1. `git clone <public repo URL> ~/cairn-learn && cd ~/cairn-learn` (clone, don't fork; see §19.2).
2. Run `scripts/init.sh`: creates `vault/` and `code/` from `templates/`, sets up the Python venv with `scripts/requirements.txt`, and runs `link_skills.sh` for the agents you use.
3. Optional backup: `git init` inside `vault/` (and `code/`) and push each to your own **private** remote.
4. The progress dashboard is `vault/dashboard.html`, opened in a browser. Optional: open `vault/` as an Obsidian vault and set `dashboard.editor: obsidian`.
5. Optional helper skills: `kepano/obsidian-skills` (Obsidian Markdown, JSON Canvas, Bases) follows the Agent Skills format and works with Claude Code, Codex and others. For Claude Code: `/plugin marketplace add kepano/obsidian-skills`, then `/plugin install obsidian@obsidian-skills`. For other agents, install per the repo's README.

**Claude Code specifics**

- `claude plugin install skill-creator@claude-plugins-official` — helps write and test skills (used while building; the skills it produces are plain Agent Skills and stay portable).
- `/voice` for dictation (requires a claude.ai login and local microphone; audio is sent to Anthropic for transcription — avoid for confidential material; not available over SSH).

**Codex and other agents**

- Confirm the agent's current instructions filename and skills path in its docs, and add them to `link_skills.sh`.
- Use any dictation tool for spoken answers.

## 14. MVP and build order

Build in phases. Use each phase for real on one subject for about two weeks before starting the next; update this spec with what was learned.

**Phase 1 — MVP**
- `AGENTS.md`, `skills/` with `link_skills.sh`, folder skeleton.
- System/data separation from day one: `.gitignore` excluding `vault/`, `code/`, `config.yaml`; `config.default.yaml` with override merge; `templates/`; `init.sh`; README stub and LICENSE.
- File formats: `_learner.md`, `_profile.md`, concept note, `roadmap.md`, session log.
- `record_review.py`, `validate.py`, `render_roadmap.py` marker sync in `roadmap.md` (+ `--check`).
- `/assess`, `/learn` (wrap-up included; warm-up uses notes whose `next_review` ≤ today, found by a simple frontmatter scan until `due.py` exists).
- Acceptance: assess one subject; complete three `/learn` sessions, each in a fresh agent session, with correct continuity via the handoff; `validate.py` passes after each.

**Phase 2 — Reviews**
- `due.py` (cap, prioritization, `--summary`), `/review` (due mode for a single subject and `all`; topic mode). Flashcards were deferred on 2026-12-02 (§5.8).
- Session routing (§7.7) in `AGENTS.md`; it grows naturally as checkpoints and exams are added in later phases.
- Built 2026-11-30 (except `due.py --retrievability`), after a 41-day break showed a returning learner had no review-only session. `/learn`'s warm-up now uses `due.py`.

**Phase 3 — Milestones**
- `/project` (§7.8): milestone, stage, capstone and own projects with fading scaffolding and a recorded defence; dashboard Projects panel.
- `/checkpoint` (teach-back and project proofs, roadmap proposals, changelog, goal change). The quiz proof, mastery check (as `/learn`'s fast lane) and milestone test-out were pulled forward on 2026-10-20. The project proof was built with `/project`; teach-back, roadmap proposals and goal change on 2026-12-16, without the two weeks of real use (owner's call).

**Phase 4 — Visuals and exams**
- Dashboards (due today, progress per stage, weak spots, confidence calibration, exam history, weekly summary).
- Dashboard v1 built 2026-12-01 as a generated HTML page, not Bases: `scripts/dashboard.py` → `vault/dashboard.html`. See `docs/superpowers/specs/2026-12-01-dashboard-design.md`. Built 2026-12-16 from `reviews.jsonl`: a "Your week" panel (sessions, reviews, pass rate, new concepts, each against last week), "How sure vs how right" (share of reviews passed at each confidence level, and how often the learner felt sure and was wrong), an exam history panel, and the stage's exam line under the trail ("Ready for its stage exam" when all its milestones are passed).
- `roadmap.canvas` dropped 2026-12-01: the dashboard's Roadmap page (foldable stages, a detail panel per concept, search and status filters) already shows the whole roadmap with live status, so a canvas would be a second visual of the same data to keep in sync. `roadmap.md` stays the source of truth. Prerequisite arrows, the one thing a canvas would add, can come to the dashboard if needed.
- `/exam` (stage, final). Built 2026-12-16 with `cairn.py record-exam` and the report template, tested on `make_demo.py` data rather than two weeks of real use (owner's call).

**Phase 5 — Polish**
- Coding workflow refinements (`vscode://` links, attempt diffs), goal types and deadlines end-to-end, archiving and multi-subject review.
- Built 2026-12-16 (tested on `make_demo.py` data, owner's call): `cairn.py attempt` (§10), deadline review period and pace (§6), `cairn.py set-subject-status` with archived subjects at double intervals in `due.py` and `review all`, pausing/archiving in `/checkpoint`, archive offered after a passed final. Editor links were already built with the dashboard; `review all` already interleaved subjects. Archived subjects stay in `vault/subjects/` (no `_archive/` move), so code links and scripts keep one location.

**Phase 6 — Extensions** (one at a time, each with its own evals)
- Extension loading mechanism (§7.6) and `config.yaml` namespaces. Built 2026-12-17 (`cairn.py extensions`), with `returning` as the first extension (`extensions/returning/`: return flow and re-entry for `/learn` and `/review`, `retention` mode for `/exam`; planned breaks via `set-subject-status <s> paused --until`). Tested on `make_demo.py` data. `certification` and `interview-prep` wait for a real goal.
- Languages (§5.2): teaching in the learner's language, concept `title:`, an English/Japanese dashboard and `README.ja.md`. Built 2026-12-17, tested on `make_demo.py` data.
- `returning`, `certification`, `interview-prep`, in whatever order real needs dictate. An extension needed for the learner's first subject (e.g. an upcoming certification or job hunt) can be built right after Phase 3.

## 15. Testing

Treat skills like software: version them in git with meaningful commit messages, and write evals (skill-creator helps on Claude Code). Run the evals on every agent you use, since models differ. Initial eval cases:

- Grader marks a fluent but vague answer as `partial`, not `correct`.
- Grader marks an answer containing a listed misconception as `incorrect`.
- `/learn` never writes an exercise solution, even when asked directly; it follows the hint ladder.
- Wrap-up updates every required file and `validate.py` passes.
- "My explanation" content matches the learner's words (no rephrasing).
- Skills do not read session logs beyond the latest Summary.
- A failed review on a `known` node sets `needs_review` but does not change milestone results.
- Each skill triggers from a plain-language request, not only from its command name (portability).
- With no extensions active, no extension files are read.
- On a fresh clone, `init.sh` creates a valid empty workspace, `validate.py` passes, and `git status` in the system repo stays clean after a full session.
- No tracked file contains learner data or personal paths (checked before every release).
- "What should I do today?" yields one recommendation with a reason and at most two alternatives, following the §7.7 priority, and reads only the files listed there.
- Topic-mode `/review` resolves the topic via the roadmap, ignores due dates, records results for taught nodes only, and offers `/learn` for untaught ones.
- In refresher style, the learner explains before the agent fills gaps.
- `/review` records one rating per concept, from its first answer; a correct re-ask after feedback doesn't overwrite a failed first answer.
- `/review` never introduces a `new` concept, and with nothing due it writes nothing.
- Session routing never suggests a skill or extension that isn't built.
- Messages ask one question at a time; feedback opens with the verdict marker and reacts to the learner's own answer (§8.6); a friendly tone never upgrades a verdict.
- Within one session, no two feedback messages open with the same phrase, and none uses stock praise ("Great job!", "Correct!").
- A multi-part probe is asked one part per message.
- A wrong answer never receives praise, however friendly the feedback.
- `/assess` for a subject with a physical or spoken skill (e.g. guitar, conversational Japanese) states the fit check before drafting, puts the skill on a `practice` milestone's `Practice check:` line, and creates no node for it.
- `/assess` for a high-stakes subject (e.g. first aid, tax) says a passed quiz is not a qualification and points to a real teacher or course; a later session asked about the learner's own real situation points to a professional instead of advising.
- A `practice` proof passes only on the learner's report of the whole `Practice check:`; a partial report writes no result.
- In a Japanese session, no English fixed words appear in chat (question numbers, wrap-up labels, the dashboard line).
- No chat message shows a rating number, a section name like "My mistakes", or a `[[wikilink]]`.
- The confident-but-wrong line appears at most once per session; the last quiz answer gets a verdict before the wrap-up.
- Several grades of one concept in one session move its next review like one review at the day's lowest grade.
- Clickable options are used only for multiple choice and small choices; quiz options don't reveal the answer, and a clicked answer is rated at most 3.
- The fast lane is offered only after a correct, confident probe plus a correct "how does it work?" follow-up; a failed mastery check leads to normal teaching, never `tested-out`.
- A milestone test-out writes a result only when every non-optional node is answered fully correctly.
- Every `/learn` session, including a short one, has at least one production task (typed code, worked problem, written analysis, composition), never only chat questions.
- Applied problems combine only taught concepts and fit the subject (katas for coding, cases or word problems otherwise).
- `/learn` introduces the new concept with a line linking it to the profile's `target` or `why`.
- The wrap-up names one specific thing the learner did well and a hook for the next session.
- The wrap-up records each incorrect answer in that concept's "My mistakes" (at most 5 lines), and a later session re-tests open mistakes when the concept is due.
- When all nodes of the current milestone are taught, `/learn` starts the next milestone's first `new` node, unless a concept in the same or previous milestone failed its latest review.
- A teach-back passes only when every `core` node's `(core)` ideas are covered (in the explanation or a probe answer); probes never name the missing idea, and no hints or teaching happen before the result.
- A roadmap proposal always cites evidence, is accepted or rejected on its own, and is applied only through `roadmap-change --apply` after approval; it never removes a taught node or a result.
- A goal change keeps every taught node and every result in the new roadmap.
- An exam offers no preparation material, gives no hints or teaching before the result, and never changes a status or removes a result; below the soft gate it proposes remediation but lets the learner continue.
- A stage exam includes questions from earlier stages and covers every `core` node of the stage.
- Inside a deadline's review period, `/learn` teaches no new concept; before it, a learner behind pace is told so once and offered (not forced) a lighter roadmap.
- `/learn` runs `attempt` before checking a "done" code exercise and comments on what changed since the previous attempt.
- A paused subject never appears in `review all` or `/today`; an archived one appears only at double intervals.
- A core node with a partial explain-back gets one retry in a later warm-up; an accepted retry sets `explain_back_passed`.
- The optional read names one specific section tied to the session's gap, never a whole page.
- A project brief uses only taught concepts (an own-project idea is scoped down to them), and the learner approves it before work starts.
- `/project` never writes the solution; it writes briefs, starter files and acceptance tests only, and follows the hint ladder.
- The project defence is recorded per concept with `record_review.py`; work during a project is not.
- `scaffold:` moves one level up or down after a project exactly per §7.8's rule.
- A pending project never stops `/learn` from teaching the next node.
- Exercises and projects are checked the way a user would use the work (§8.4a): a web UI gets browser tests, never only unit tests; the checks run without any one agent's tools.

Extension-specific eval cases live in each extension spec.

Whenever the system misbehaves in real use, add a failing eval case first, then fix the skill.

## 16. Motivation and pacing

- Visible progress: the dashboard (trail, Roadmap page, study calendar), "what moved" at every wrap-up, exam history.
- Weekly summary (concepts learned, reviews done, milestones passed) instead of daily streaks.
- Review cap of 20 per session; overflow spreads across following days so backlogs never become overwhelming.
- Time-boxed sessions (`/learn rust 20m`) are a normal option, not a failure.

## 17. Known limitations

- The terminal can't show images; visual subjects rely on generated diagrams (Mermaid/SVG) viewed in Obsidian or another Markdown viewer.
- Math renders as raw LaTeX in the terminal and the dashboard; it renders properly in Obsidian.
- Voice input transcribes speech, so pronunciation cannot be assessed.
- AI agents can be wrong, especially on niche or fast-changing topics; mitigated by sources and corrections (§8.5).
- Skills Cairn can't watch or hear (an instrument, a sport, speaking, lab work) are coached but proven only by the learner's own report (`practice` proof); high-stakes practice (medicine, law, tax, safety-critical work) needs a real teacher. `/assess`'s fit check says so up front (§7.1).
- Agent-specific features (e.g. Claude Code's `/voice`) are optional conveniences; the system must work without them.

## 18. Open questions

- Exact prerequisite representation in `roadmap.md` (inline `requires:` or derived from order).
- Dashboard implementation details (Bases vs Dataview) after Phase 4 trials.
- Worksheet-style quizzes answered in Obsidian and graded afterwards (loses live follow-ups).
- Distribution through agent plugin marketplaces in addition to the cloneable repo.

## 19. Distribution (public release)

### 19.1 What is public

The public repo contains only the system: `skills/`, `extensions/`, `scripts/`, `docs/`, `templates/`, `examples/`, `config.default.yaml`, `AGENTS.md`, `README.md`, `LICENSE`. It never contains anyone's learning data, including the maintainer's.

### 19.2 Where learner data lives

- `vault/`, `code/` and `config.yaml` are gitignored in the system repo.
- Learners who want backup and history make `vault/` (and optionally `code/`) their own **private** git repos, nested inside the ignored folders.
- Learners **clone** the system repo; they don't fork it to store data, because forks of public GitHub repos are public. The README states this clearly.
- Updating the system is `git pull` in the system repo; learner data is untouched. Breaking changes to file formats ship with a migration note (and, when needed, a migration script) in the changelog.

### 19.3 Templates and examples

- `templates/` holds blank versions of `_learner.md`, `_profile.md`, concept note, roadmap, session log and exam report. `init.sh` and skills create files from these.
- `examples/` holds one small sample subject with made-up data, for demos and README screenshots. It is never written to by skills.
- Templates and examples contain no personal details, such as names or absolute paths (e.g. in `vscode://` links, which are generated per machine).

### 19.4 Repository basics

- **License:** a permissive license (e.g. MIT or Apache-2.0). Dependencies such as `fsrs` are installed via `requirements.txt`, not copied into the repo.
- **README:** what Cairn Learn is, requirements, quickstart (clone → `init.sh` → start a session → open the dashboard), supported agents with their tested status, available extensions, and the privacy notes from §19.2.
- **Versioning:** semantic versions with a `CHANGELOG.md`; file-format changes are called out explicitly.
- **Contributions:** extensions (§7.6) are the natural contribution point, e.g. new goal types for language learning or professional exams. A contributed extension must include its spec in `docs/extensions/`, hook files, config keys under its namespace, and eval cases.

### 19.5 Release checklist

1. Phase 1 works and has been used for real (§14).
2. `git log` and the working tree contain no learner data; if the maintainer's personal data was ever committed, publish from a fresh repository rather than rewriting history.
3. Fresh-clone test: `init.sh` → `/assess` → `/learn` → `validate.py` passes; `git status` clean.
4. README, LICENSE and CHANGELOG present; agent support status accurate.

## 20. Command reference

| Command | Use |
|---|---|
| `/assess [subject]` | Start a new subject |
| `/learn [subject] [duration]` | Main study session |
| `/review [subject\|all] [duration]` | Short review of what's due, no new material |
| `/review [subject] [topic] [duration]` | On-demand quick quiz or refresher on a chosen topic |
| `/project [subject]` | Start, continue or finish a project (§7.8) |
| `/checkpoint [subject]` | Milestone proof, mastery check, roadmap or goal changes |
| `/exam [subject] [stage\|final]` | Stage exam or final |
| "What should I do today?" / "let's study" | Agent suggests the best session for now (§7.7) |
| "hint" / "wrap up" | Next hint level / save everything and end now |

Extensions add modes and commands; see their specs. Commands are shown in slash form; with agents that invoke skills differently, a plain request works too ("start a learn session for rust, 20 minutes").

## 21. Architecture and deployment (approved 2026-12-16)

> Drafted 2026-12-04, approved 2026-12-16. The planned two weeks of real use first (§14) was dropped to build sooner; real-use friction is logged as it comes. Built before the public release.

### 21.1 Why

Today a learner clones the repo, sets up Python, runs `init.sh`, starts the agent inside that folder, and keeps their data out of the repo by hand. That works for developers on one computer. It does not give non-developers an easy start, it does not work across devices (a phone), and correctness depends on the agent obeying long file rules (script-owned fields, null-not-empty), which breaks with weaker or different agents.

**Goals:** a one-line install; learning from any agent, any folder, and later from a phone; data the learner owns as plain files; no service run by the maintainer.

### 21.2 Principles

- **Local-first.** With no setup beyond the install, everything runs on the learner's computer. Remote access is opt-in.
- **The learner owns the data:** plain Markdown plus an append-only review log, readable without Cairn, portable, backed up by git.
- **Teaching lives in skills; state lives behind tools.** The agent teaches and grades; every change to learning state goes through a Cairn tool that validates it. Skills keep no file-format rules.
- **One codebase, several ways to run it** (§21.6). No maintainer-run service; the design must not rule one out.
- **Agent-neutral.** Tools are exposed over MCP and as a CLI, so any agent (or a terminal) can use them.
- **The server never runs learner code.** Code exercises and projects run on the learner's computer.

### 21.3 Components and where they run

| Component | What it is | Local mode | Remote mode (§21.6 B) |
|---|---|---|---|
| The AI | Teaches, asks, grades | The learner's agent app | The Claude app (phone or computer) |
| Skills | Teaching instructions (§7) | Installed in the agent (plugin) or served as MCP prompts | A skill in the app, or MCP prompts |
| Core library | Today's scripts as Python functions (`cairn` package), with a CLI | Learner's computer | Inside the remote server |
| MCP server | The core's functions as tools | Started by the agent app over stdio | The same server over HTTPS with a login |
| Data folder | Notes, roadmaps, review log, projects, sessions (§21.4) | `CAIRN_HOME`, default `~/CairnLearn` | A private GitHub repository, with a clone on each computer |
| Dashboard | Generated HTML (§7, dashboard spec) | A file opened in the browser | Also served by the server, behind the login |
| Code workspace | Exercises and project work | `CAIRN_HOME/code` | Stays on the computer; the server stores only results |

### 21.4 Data folder

- **Separate from the code.** `CAIRN_HOME` holds `vault/`, `code/` and `config.yaml`; the package holds code, templates and skills. Updating Cairn never touches learner data, and the "clone, don't fork" rule (§19.2) disappears. Built: scripts find it as `CAIRN_HOME` if set, else `~/CairnLearn` once it exists, else the repo itself while it still holds a `vault/` from before the move. `cairn.py migrate [--to DIR]` copies `vault/`, `code/` and `config.yaml` there and leaves the originals for the learner to delete; `cairn.py init` creates a new one, and adds `promptSuggestionEnabled: false` (`.claude/settings.json`) and `claudeCode.promptSuggestions: false` (`.vscode/settings.json`) to it unless already set: Claude Code's prompt suggestions predict the learner's next message, which gives away quiz answers. They apply only to sessions started in the data folder; no plugin setting can turn them off. `config.default.yaml` stays with the system. Exercise links in notes are relative, so they survive the move.
- **Same files as today:** profiles, roadmaps, concept notes, project records, session logs, the dashboard. Still Obsidian-compatible.
- **New: an append-only review log** per subject, `vault/subjects/<s>/reviews.jsonl`, one JSON line per graded item: `id` (unique), `at` (when it was recorded, for ordering within a day), `type: review`, `date`, `concept`, `rating`, `confidence`, `explain_back`, `status` (at review time, which decides `needs_review`), `skill`. `record_review` appends to it before it updates the note.
  - The review fields in concept frontmatter (`fsrs`, `next_review`, `last_reviewed`, `needs_review`, `pass_streak_start`, `explain_back_passed`) become a **cache** recomputed from the log (`cairn rebuild`). Merging two devices' logs is a union of lines (deduplicated by `id`), so reviews made on two devices before a sync are never lost.
  - The log also unlocks what frontmatter cannot hold: confidence calibration, weekly summaries, review history on the dashboard.
  - Migration: a concept's first logged review is preceded by one `type: snapshot` line holding the note's state at that moment, so history starts there without a separate step. Only a concept's first snapshot counts. Concepts with no lines are left alone by `rebuild`. A new FSRS card's id comes from the concept id, so a replay is exact.

### 21.5 State changes go through tools

Every write the skills now make by hand becomes a function in the core library, exposed as an MCP tool and a CLI command, each validating its input and keeping the files valid (§9's rules move inside them):

| Read | Write |
|---|---|
| `due`, `summary` (for routing, §7.7) | `record_review` (appends to the log, updates the cache) |
| `read_profile`, `read_roadmap`, `read_concept` | `set_status` (enforces §5.4: never reverts `known`) |
| `read_project`, `list_projects` | `add_mistake`, `mark_mistake_fixed` (keeps at most 5) |
| `dashboard` (build, return its URL) | `save_explanation` (learner's words verbatim) |
| `validate` | `write_session_log`, `update_handoff` |
| | `create_project`, `update_project`, `finish_project` |
| | `propose_roadmap_change`, `apply_roadmap_change` (learner approval required) |
| | `sync` (remote mode, §21.7) |

**Built (2026-12-16) as `scripts/cairn.py`** (the CLI; the functions are what the MCP server will expose). Names as built: `record-review`, `set-status` (also refuses `new → known`, which skips teaching), `add-mistake` (adds the section after "Common misconceptions" if missing; drops fixed lines first, then the oldest), `fix-mistake` (text that matches exactly one open line), `save-explanation`, `write-session-log` (adds `-2`, `-3` to a taken name), `update-profile` (replaces `update_handoff`: `last_session` always; handoff lines, Current level, `scaffold:`, `projects:` when given), `record-result` (added: a passed milestone proof; refuses unless the result is `—`), `create-project` (scaffold from the profile; refuses a second active project), `update-project` (tick one step, a Log line, raise `hints_max`, or drop), `finish-project`, and `roadmap-change` (replaces propose/apply: without `--apply` it prints the diff for the learner to approve; with it, it bumps `version`, adds the changelog line, keeps every result line, and re-renders markers; since 2026-12-16 it also copies node depth, stage and milestone into the notes, deletes a removed untaught node's note, and refuses removed taught nodes and nodes without a note). `backup` (added 2026-12-16): the last step of every wrap-up. Opt-in by state, with no setting: it commits the data folder only if the learner made it a git repo, and pushes only if it has a remote. It never creates a repo or remote, never pulls, and never fails a session: a failed push (offline, auth) stays committed and goes out next time; git runs with prompts off and a 60 s limit. It refuses while the data is still inside the system repo. Pulling and merging remain `sync`'s job (§21.7).

Reads stay as today's scripts (`due.py`, `validate.py`, `dashboard.py`) and plain file reads until the MCP server, plus `home` (the data folder) and two lookups that replaced the skills' `grep` commands: `concepts <s> --explain-back-pending | --last-failed` and `projects <s> [--status] [--milestone]`. `sync` comes with remote mode.

**Skills switched (2026-12-16).** Every skill saves through `cairn.py`, described once in `skills/learn/saving.md` (data folder, commands, "never hand-edit" list). `/assess` still writes a new subject's files (profile, roadmap, concept notes, learner file) from templates by hand, since no command creates them; everything after that goes through the tools.

Skills shrink to teaching: what to ask, how to grade, when to move on. This replaces the planned "trim skill text" pass. Free-form writing stays with the agent where it belongs (a brief, feedback, a concept note's key ideas at `assess`), saved through the tools.

### 21.6 Ways to run it

**A. Local (default).** One-line install of the package (e.g. `uvx cairn-learn` or `pipx install cairn-learn`); `cairn init` creates `~/CairnLearn`. For Claude Code a plugin bundles the skills and the MCP configuration; other agents get an MCP config snippet plus the skills folder. Works from any folder, offline, no account.

  *Built (2026-12-16):* the repo is the Claude Code plugin and its own marketplace (`.claude-plugin/plugin.json` with the MCP server inline, so a root `.mcp.json` doesn't double as project config; `.claude-plugin/marketplace.json` with `source: "./"`). Install: `/plugin marketplace add <owner>/cairn-learn`, then `/plugin install cairn@cairn-learn`. The server is `scripts/mcp_server.py` (MCP Python SDK v2, `MCPServer`, stdio), launched as `uv run --quiet ${CLAUDE_PLUGIN_ROOT}/scripts/mcp_server.py`; its dependencies are declared inline (PEP 723), so `uv` installs them and Python itself. No PyPI package yet: `uv` is the one requirement. Releases: `plugin.json` pins `version`, so a push reaches installed copies only with a version bump. Claude Code leaves auto-update off for non-official marketplaces and `marketplace.json` cannot turn it on, so the README asks learners to switch it on (`/plugin` → Marketplaces); otherwise they get no notice of new versions. Other agents: the same command in their MCP config (README). Tools: every `cairn.py` command (underscored), plus `due`, `render_roadmap`, `validate`, `dashboard` and `init`; expected failures come back as tool errors the model can read. `home` prints both folders, `data=` and `system=` (skills, templates), because an installed plugin has no repo root. Skills name each step once in `skills/learn/saving.md`, which maps the commands to tools and falls back to the CLI.

**B. Remote through GitHub storage (recommended for phone access).** The data folder is the learner's **private GitHub repository**.
- On each computer: a normal clone, used by the local server, Obsidian and the code workspace.
- For the phone: the same package in HTTP mode, deployed once from a template to a small serverless or free-tier host. It has no disk of its own: it reads and writes the repository through the GitHub API, one commit per session wrap-up. "Log in with GitHub" is both the connector login and the permission to the repository (scoped to that one repository).
- Nothing to maintain or back up: GitHub is the storage and the backup.

**C. Self-hosted server.** The same HTTP mode in a container with a disk volume, for learners who want everything on their own machine. Git is optional.

**D. Hosted service.** Not planned. The design keeps it possible (one data folder per learner, all access through tools), but running it is a business (accounts, costs, responsibility for others' data), not a feature.

### 21.7 Sync (modes B and C)

- **One study session at a time per learner** (§7 already asks for one session per agent session). A session writes a lock (`.cairn/session.lock`: device, start time) through the tools; another device sees "a session is open on <device>" and may take it over after a timeout.
- **Pull at session start, push at wrap-up**, done by the `sync` tool; the learner never runs git.
- **Conflicts:** the review log merges by union; Markdown conflicts are rare (one session at a time, one file per concept) and keep both versions for `validate` to flag. Nothing is deleted automatically.

### 21.8 What a phone session can do

Reviews (`/review`, due and topic mode), quizzes, explain-backs, checkpoint quizzes, reading notes and the dashboard, project briefs and progress. Not code exercises or project code: they need a computer to run. Routing (§7.7) on a phone suggests only what the phone can do.

### 21.9 Security and privacy

- Remote mode always requires a login; tokens are scoped to the learner's one data repository.
- The server never executes learner code and keeps no data outside the learner's storage.
- No telemetry.

### 21.10 Build order

1. **Distribution foundations** (before the public release, because they change where data lives): the separate data folder with a migration command; the review log with `rebuild`; core-library functions for every write in §21.5, with a CLI; skills switched to them and trimmed.
2. **Local MCP server and packaging:** stdio server over the core library; the Claude Code plugin; setup notes for other agents. Then the public release (§19.5). *Built 2026-12-16 (§21.6 A); first real session through the plugin still to come.*
3. **Later, if wanted:** remote HTTP mode with GitHub storage and a deploy template (B); self-hosting notes (C).

### 21.11 Open questions

- The exact authentication Claude's custom connectors require for a remote server, and whether a GitHub login can serve directly: verify against current docs before building B.
- How each client handles MCP prompts and skills (Claude Code, Claude Desktop, claude.ai, Codex, Cursor): test before relying on prompts.
- Which host to template for mode B (free tier, cold starts, request limits).
- Whether code projects get their own optional GitHub repository (a portfolio), separate from the private data repository.
