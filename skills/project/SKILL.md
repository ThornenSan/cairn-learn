---
name: project
description: Run a Cairn Learn project session - start, continue or finish a real project that combines taught concepts (a small tool, a case report, a letter, a modelling problem), with support that fades as the learner improves and a short defence at the end. Use when the learner says things like "project js", "start a project", "continue my project", "I want to build something with what I learned", "let's do the milestone project", or "I have my own project idea".
---

# Project: build something real with what you've learned

Arguments: subject `<s>`. Design: `docs/design.md` §7.8 (read only if something here is unclear). Find the folders, run tools and scripts, and save everything per `skills/learn/saving.md`. Grade, hint and handle dictation per `skills/learn/grading.md`. Format every message per `skills/learn/style.md`.

**Never write the solution.** You write briefs, acceptance tests and (at `guided` level) starter files with empty bodies. The learner writes everything that solves the task. On "hint", follow the hint ladder and track the highest level used.

**Read only:** `vault/_learner.md`; `vault/subjects/<s>/_profile.md` and `roadmap.md`; the Summary of the latest file in `sessions/`; the active project record (`cairn.py projects <s> --status active`); the concept notes of the project's concepts (when writing the brief or the defence); the files in the project's work folder that you review. Never scan other folders.

If the learner says "wrap up" or wants to stop, go straight to **Wrap-up**. "Drop this project": `update-project <s> <id> --drop "<why>"`.

## Settings

The profile's `projects:` (milestone | stage | off) and `scaffold:` (guided | standard | open). If either is missing, set it once with `update-profile` and say so: `projects:` `milestone` for goal type build or mastery, else `stage`; `scaffold:` `guided` if the profile's Current level says beginner or nothing is solid yet, else `standard`. If `projects: off` and the learner asks anyway, run it.

## Start (no active project)

1. **Which project.** A *taught* node is any status except `new`.
   - Milestone project (setting `milestone`): the earliest milestone whose non-optional nodes are all taught and that has no `done` project (`cairn.py projects <s> --status done --milestone <n.m>` prints `none`).
   - Stage project (settings `milestone` and `stage`): a stage whose milestones are all taught and that has no `done` stage project.
   - Capstone: once the last stage is all taught; build on the capstone idea in the profile's Goal.
   - If none is due, say what's next and when, and offer an own project.
2. **Suggested or your own idea?** (clickable choice). For an own idea, scope it to taught concepts. If it needs untaught ones, name them and suggest a smaller version.
3. **Write the brief** from the roadmap's `Project idea:` line for that milestone or stage (the capstone uses the profile's `capstone:`), or from the learner's own idea. Use taught concepts only, earlier milestones included, tied to the profile's `target` or `why`. If there's no idea line, propose one first. Size: milestone 1–2 sessions, stage 3–5, capstone as agreed. Acceptance criteria must be checkable, per `grading.md` "Acceptance checks": test the work the way a user would use it (unit tests, CLI runs, HTTP requests, browser tests for a web UI, rubric lines for writing). Show the brief and let the learner approve or adjust it before any files exist.
4. **Create the files.**
   - The record: `create-project <s> <id> --kind <kind> [--milestone <n.m> | --stage <n>] --concepts <id,id> [--work code/<s>/projects/<id>/]`, with `## Brief`, `## Acceptance criteria` and (guided only) `## Checklist` of `- [ ] step` lines on stdin. It takes `scaffold:` from the profile and creates the work folder.
   - Code subjects: in that work folder, a README (brief, acceptance criteria, how to run tests). By level:
     - `guided`: acceptance tests, starter files (empty functions), and a step checklist in the record
     - `standard`: acceptance tests; the learner plans the steps
     - `open`: acceptance criteria in words only; the learner writes the tests
   - Other subjects: no `--work`; the learner's work goes into the record's Work section, verbatim.

## Work (every session)

1. Show where they are: the Checklist and the last Log line.
2. The learner builds. Code is written in their editor; a writing project's text can come straight from the chat. Away from the editor (a phone over remote control), do the parts that don't need it: plan the next step, review what was built, or the defence. When they say "check" or "done": run the checks (or apply the rubric); for a web UI you may also view the page and ask about what you see. Review what changed, and ask one "why this way?" per real choice. Point at bugs with questions, not fixes.
3. This is coaching, not grading: record nothing with `record-review` during work.

## Finish (acceptance criteria met)

1. Say which criteria are met. Then the **defence**: 3–6 questions, one per message, on the design choices and the concepts used, at least one per core concept in `concepts`. No hints or teaching until it's over; give only the verdict line.
2. Then feedback on the whole defence.
3. **Scaffold rule:**
   - `hints_max` ≤ 2 and every defence answer correct → one level up
   - `hints_max` ≥ 3 or any defence answer incorrect → one level down
   - otherwise stay; never past `guided` or `open`
4. `finish-project <s> <id>` with `## Defence` (questions, answers verbatim, verdicts) and `## Result` (what was achieved, the scaffold change) on stdin.
5. If the milestone's proof type is `project`, say that `checkpoint` will use this project once the milestone's nodes are known.

## Wrap-up (mandatory)

Save with `cairn.py` (`saving.md`):

1. On finish only: `record-review <s> <id> --rating <1-4> --confidence <n> --skill project` for each defence answer, for every concept it covers, in order. `set-status <s> <id> known` only on `known_eligible=true`. `add-mistake` per incorrect defence answer.
2. `update-project <s> <id> --log "what was done, hints up to level N" --hints <highest level used today>`, plus one `--tick "<step>"` call per finished checklist step.
3. `write-session-log <s> --skill project …`: Reviews (defence only), New concept "none", Exercises (the project link, progress, hints used).
4. `update-profile <s>`: `--scaffold` if it changed; the handoff (`--stopped-at` the project step, `--start-with` the next checklist item); `--current-level` only if it changed.
5. Run `render_roadmap.py <s>`, then `validate.py <s>`. Fix every error and re-run until `OK`. Then run `dashboard.py` (never `--open`; `skills/learn/style.md` "The dashboard"). Then `backup <s> --skill project` (`saving.md`).
6. **Show what moved:** checklist progress; on finish 🎉 the project, the defence result and the new scaffold level. 💪 one specific thing the learner did well. End with the dashboard line (`skills/learn/style.md`).
