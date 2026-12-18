---
name: assess
description: Start a new subject in Cairn Learn (only a subject that doesn't exist yet; for an existing one, use learn or review) - interview the learner about their goal, run an adaptive placement quiz, and build an approved roadmap with concept notes. Use when the learner says things like "assess me on rust", "I want to start learning economics", "set up a new subject", "start a new subject", or the same in another language ("JavaScriptを学びたい", "新しい科目を始めたい").
---

# Assess: start a new subject

Paths: vault `vault/`, subject folder `vault/subjects/<s>/` (`<s>` = short lowercase slug, e.g. `rust`), both inside the data folder. Find the folders, run tools and scripts, and save per `skills/learn/saving.md`. Run `init` first: it sets up the data folder and its settings, and is safe to repeat (it only adds what's missing).

**Read only:** `vault/_learner.md` (if present), the subject folder (if it exists), the templates in `templates/`, `skills/learn/grading.md`, and `skills/learn/style.md` (format every message per it). If the subject folder already has a roadmap, stop and tell the learner the subject exists.

If the learner says "wrap up" or wants to stop, jump to step 7 with whatever is approved so far; otherwise save nothing and say so.

## Steps

1. **Learner file.** If `vault/_learner.md` is missing, settle the teaching language first: if the learner clearly wrote in one, confirm it in a line instead of asking; otherwise ask. Then continue in that language, one question per message: study time, answer modes (for coding: which editor they'll write code in, any they like, suggesting VS Code if they have none; short answers can go in the chat), background, and what works for them. Write it from `templates/_learner.md`, with the language code (`en`, `ja`, …) under `## Language`. From here on, follow `style.md` "Language".
2. **Goal interview.** Ask what and why, then agree on:
   - goal type: `build` (a target project), `fundamentals` (broad overview) or `mastery` (deep, full coverage)
   - depth: `fundamentals | working | deep | exam-defined`
   - an optional deadline
   - practice types, and for code subjects how work is checked (`skills/learn/grading.md` "Acceptance checks"; e.g. browser tests for frontend)
   - for code subjects, check the tools now: run the language's and its test runner's version commands (`node --version`, `python3 -m pytest --version`, …). If one is missing, offer to install it with the learner's OK, or give the official install page; don't wait for the first exercise to fail. Where checks can't be fully automated (a mobile app, a game, a desktop GUI), say which parts get tests and which get a checklist the learner does by hand.
   - an explicit `done_when`
   - projects (`docs/design.md` §7.8): the form a project takes in this subject (a small tool, a case report, a letter, a modelling problem), how often (`projects: milestone` for build or mastery, `stage` otherwise, or `off` if the learner declines), and a loose capstone idea

   **Fit check**, before drafting anything: sort the goal's parts into three groups and tell the learner plainly, in a few lines, what Cairn can and can't do for them:
   - **Checked here:** knowledge, reasoning, writing, code. Taught and checked as usual.
   - **Proven elsewhere:** skills Cairn can't watch or hear: playing an instrument, a sport, speaking and pronunciation, drawing, lab or hands-on work. Cairn explains, coaches and keeps the schedule; the skill itself counts only through a `practice` proof (step 5), which the learner shows outside Cairn (a recording, a performance, a teacher's sign-off) and reports.
   - **Needs a real teacher:** high-stakes or safety-critical practice (medicine, law, tax, electrical or gas work, anything that can hurt someone). Cairn teaches the background from authoritative sources, says a passed quiz is not a qualification, and suggests a qualified teacher or course for the practice.
   If you can't find good sources for a niche or very new topic, say so now. A real-teacher item that's proven by a course gets a `practice` milestone too, and `## Fit` names it. If almost nothing can be checked here, suggest where to learn it instead, and build a smaller roadmap only if the learner still wants one.
3. **Skill map.** If the learner follows an external roadmap (e.g. roadmap.sh), model the structure on it and link it in `based_on`. Otherwise draft one for the goal and depth:
   - for `build`: the nodes the target project needs; everything else `optional`
   - for `fundamentals`: breadth-first and short
   - for `mastery`: the full roadmap, including internals and trade-offs
4. **Placement quiz** (8–15 questions; for a learner with no background at all, 3–5 quick ones to confirm the starting point):
   - Start mid-level and adjust per area, binary-search style.
   - Mix quick questions with 2–4 "explain this" questions.
   - Track confidence per `skills/learn/grading.md` (stated or inferred). Ask for it only when an answer is correct but might be a guess, since it decides `tested-out`. Encourage "I don't know".
   - Grade per `skills/learn/grading.md`.
5. **Propose the roadmap.**
   - Structure: stages → milestones, each with a proof (`quiz | teach-back | project | practice`) → nodes.
   - Nodes are things Cairn can check: knowledge, reasoning, recognition. A skill that's proven elsewhere is never a node: it goes on a `practice` milestone's `Practice check:` line, agreed with the learner (what they show, and to whom: "play the C major scale at 80 bpm, recorded", "a 2-minute self-introduction to my teacher").
   - Unless `projects: off`: a one-line, real-world project idea per milestone (if `projects: milestone`) and per stage, each using only that part's concepts and earlier ones, in the subject's project form. These are previews; the full brief is written when the project starts.
   - Each node has a depth tag (`core | working | optional`) and an optional resource link.
   - Concept ids are `<s>-<slug>`.
   - Nodes passed in placement (correct, confidence ≥ 3, and an acceptable explanation where asked) are `tested-out`. All other nodes are `new`.
6. **Iterate** until the learner explicitly approves.
7. **Write files** from `templates/`, replacing every `{{…}}` placeholder. These new files are the only ones you write by hand; save everything after them with `cairn.py`:
   - `_profile.md`: `last_session` is today, and the handoff points to the first node. Fill `## Fit` from the fit check (`none` for an empty group). Set `projects:` as agreed and `scaffold:` from placement (`guided` for beginners, else `standard`); put the project form under Practice types and the capstone idea in Goal's `capstone:`.
   - `roadmap.md` (v1): node lines `- [ ] [[id]] · depth · status`. Don't fill in checkboxes by hand. Put each project idea on a `Project idea: …` line right after the milestone's `Proof:` line or the stage's `Exam:` line; a `practice` milestone also gets its `Practice check: …` line there.
   - One concept note per node in `concepts/<id>.md`:
     - frontmatter (with `title:`, the concept's name in the learner's language), Key ideas (mark the 2–3 central ones `(core)`), Common misconceptions, and `sources`: pages in the learner's language when they're as good; otherwise the English original, which you'll summarize when you send the learner there
     - leave "My mistakes" and "My explanation" empty; then `add-mistake` once per wrong placement answer on that node
     - leave the script-owned fields as in the template
   - Session log: `write-session-log <s> --skill assess …`, with the placement answers verbatim under Answers.
8. **Finish:**
   - For each `tested-out` node, `record-review <s> <id> --rating <3|4> --confidence <n> --skill assess` with the placement grade, so it enters the review schedule.
   - Run `render_roadmap.py <s>`, then `validate.py <s>`. Fix every error and re-run until it prints `OK`.
   - Run `dashboard.py` (never `--open`; `skills/learn/style.md` "The dashboard"). Then `backup <s> --skill assess` (`saving.md`).
   - Show the learner the roadmap summary and suggest starting with `learn` in a new agent session. End with the dashboard line, as an invitation to see the new roadmap as a trail (`skills/learn/style.md`).
