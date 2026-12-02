---
name: project
description: Run a Cairn Learn project session - start, continue or finish a real project that combines taught concepts (a small tool, a case report, a letter, a modelling problem), with support that fades as the learner improves and a short defence at the end. Use when the learner says things like "project js", "start a project", "continue my project", "I want to build something with what I learned", "let's do the milestone project", or "I have my own project idea".
---

# Project: build something real with what you've learned

Arguments: subject `<s>`. Design: `docs/design.md` §7.8 (read only if something here is unclear). Run scripts as `.venv/bin/python scripts/<name>.py` from the repo root. Grade, hint and handle dictation per `skills/learn/grading.md`. Format every message per `skills/learn/style.md`.

**Never write the solution.** You write briefs, acceptance tests and (at `guided` level) starter files with empty bodies. The learner writes everything that solves the task. On "hint", follow the hint ladder and track the highest level used.

**Read only:** `vault/_learner.md`; `vault/subjects/<s>/_profile.md` and `roadmap.md`; the Summary of the latest file in `sessions/`; the active project record (`grep -l '^status: active' vault/subjects/<s>/projects/*.md`); the concept notes of the project's concepts (when writing the brief or the defence); the files in the project's work folder that you review. Never scan other folders.

If the learner says "wrap up" or wants to stop, go straight to **Wrap-up**. "Drop this project" sets `status: dropped` with a Log line saying why.

## Settings

The profile's `projects:` (milestone | stage | off) and `scaffold:` (guided | standard | open). If either is missing, set it once and say so: `projects:` `milestone` for goal type build or mastery, else `stage`; `scaffold:` `guided` if the profile's Current level says beginner or nothing is solid yet, else `standard`. If `projects: off` and the learner asks anyway, run it.

## Start (no active project)

1. **Which project.** A *taught* node is any status except `new`.
   - Milestone project (setting `milestone`): the earliest milestone whose non-optional nodes are all taught and that has no `done` project (`grep -lE "^milestone: ['\"]?<n.m>['\"]?$" vault/subjects/<s>/projects/*.md | xargs grep -l '^status: done'`).
   - Stage project (settings `milestone` and `stage`): a stage whose milestones are all taught and that has no `done` stage project.
   - Capstone: once the last stage is all taught; build on the capstone idea in the profile's Goal.
   - If none is due, say what's next and when, and offer an own project.
2. **Suggested or your own idea?** (clickable choice). For an own idea, scope it to taught concepts. If it needs untaught ones, name them and suggest a smaller version.
3. **Write the brief** from the roadmap's `Project idea:` line for that milestone or stage (the capstone uses the profile's `capstone:`), or from the learner's own idea. Use taught concepts only, earlier milestones included, tied to the profile's `target` or `why`. If there's no idea line, propose one first. Size: milestone 1–2 sessions, stage 3–5, capstone as agreed. Acceptance criteria must be checkable, per `grading.md` "Acceptance checks": test the work the way a user would use it (unit tests, CLI runs, HTTP requests, browser tests for a web UI, rubric lines for writing). Show the brief and let the learner approve or adjust it before any files exist.
4. **Create the files.**
   - Record `vault/subjects/<s>/projects/<id>.md` from `templates/project.md`, with `scaffold:` from the profile.
   - Code subjects: `code/<s>/projects/<id>/` with a README (brief, acceptance criteria, how to run tests) and `work:` set to that folder. By level:
     - `guided`: acceptance tests, starter files (empty functions), and a step checklist in the record
     - `standard`: acceptance tests; the learner plans the steps
     - `open`: acceptance criteria in words only; the learner writes the tests
   - Other subjects: `work: null`; the learner's work goes into the record's Work section, verbatim.

## Work (every session)

1. Show where they are: the Checklist and the last Log line.
2. The learner builds. When they say "check" or "done": run the checks (or apply the rubric); for a web UI you may also view the page and ask about what you see. Review what changed, and ask one "why this way?" per real choice. Point at bugs with questions, not fixes.
3. This is coaching, not grading: record nothing with `record_review.py` during work.

## Finish (acceptance criteria met)

1. Say which criteria are met. Then the **defence**: 3–6 questions, one per message, on the design choices and the concepts used, at least one per core concept in `concepts`. No hints or teaching until it's over; give only the verdict line.
2. Then feedback on the whole defence.
3. **Scaffold rule:**
   - `hints_max` ≤ 2 and every defence answer correct → one level up
   - `hints_max` ≥ 3 or any defence answer incorrect → one level down
   - otherwise stay; never past `guided` or `open`
4. In the record: `status: done`, `finished:`, the Defence (questions, answers verbatim, verdicts), the Result (what was achieved, the scaffold change).
5. If the milestone's proof type is `project`, say that `checkpoint` will use this project once the milestone's nodes are known.

## Wrap-up (mandatory)

1. On finish only: `record_review.py vault/subjects/<s>/concepts/<id>.md --rating <1-4> --confidence <n>` for each defence answer, for every concept it covers, in order. Update `status` `learning → known` only on `known_eligible=true`; never revert `known`/`tested-out`. Add a dated "My mistakes" line per incorrect defence answer (at most 5 lines, drop fixed ones first).
2. Update the record: tick the Checklist, add one Log line (`- YYYY-MM-DD: what was done, hints up to level N`), raise `hints_max` if a higher hint level was used.
3. Write `sessions/YYYY-MM-DD-project.md` from `templates/session-log.md` (`-2` and so on if taken): Reviews (defence only), New concept "none", Exercises (the project link, progress, hints used).
4. `_profile.md`: `last_session` today; `scaffold:` if it changed; the handoff (Stopped at: the project step; Start with: the next checklist item); Current level only if it changed.
5. Run `render_roadmap.py <s>`, then `validate.py <s>`. Fix every error and re-run until `OK`. Then run `dashboard.py`, adding `--open` on finish.
6. **Show what moved:** checklist progress; on finish 🎉 the project, the defence result and the new scaffold level. 💪 one specific thing the learner did well. End with the dashboard line (`skills/learn/style.md`).
