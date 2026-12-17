---
name: exam
description: Run a Cairn Learn exam - a stage exam that checks a whole finished stage (with some questions from earlier stages), or the subject's final exam, then write an exam report. Use when the learner says things like "exam js", "take the stage exam", "stage 1 exam", "am I ready for the final?", or "final exam for economics".
---

# Exam: stage and final

Arguments: subject `<s>` and optionally `stage <n>` or `final` (default: the earliest stage whose milestones are all passed and whose line says `Exam: —`). Find the folders, run tools and scripts, and save everything per `skills/learn/saving.md`. Grade and handle dictation per `skills/learn/grading.md`. Format every message per `skills/learn/style.md`.

**No preparation material before an exam:** normal reviews are the preparation. Exams never change a concept's status or remove a milestone result; a failed answer only sets `needs_review` through `record-review`.

**Read only:** `vault/subjects/<s>/_profile.md`, `roadmap.md`, the concept notes of the nodes you ask about, the newest report in `exams/` (its frontmatter and "Weak areas" only), the latest session log (so questions are fresh, `grading.md` "Fair questions"), the `exam` keys in `config.default.yaml` (overridden by `config.yaml`), and for a capstone final its project record.

If the learner says "wrap up" or wants to stop mid-exam, stop and go to **Wrap-up**: record the answers given and write no report; the exam can be taken again.

## 1. Readiness

- **Stage exam:** every milestone of the stage has `Result: passed`. Otherwise list the milestones still waiting for their proof, suggest `checkpoint` in a new agent session, and stop, writing nothing. If the stage line already says `Exam: passed`, say so; a retake is fine for practice (it adds a report; the line keeps the first pass).
- **Final exam**, by the profile's goal `type`:
  - `fundamentals`: every stage line says `Exam: passed`.
  - `build` or `mastery`: the same, plus a finished capstone (`projects <s> --status done`, kind `capstone`). Without one, suggest `project` for the capstone and stop.
  - Not ready: say what's missing and stop, writing nothing.

## 2. Questions

- **Stage exam:** 10–15 questions. Every `core` node of the stage gets at least one; `working` nodes are sampled; `optional` nodes are left out. About `exam.earlier_stage_sample` of the questions (20%) come from earlier stages' `core` nodes, preferring ones with `needs_review` or open "My mistakes". 1–2 integration questions combine several concepts. Coding subjects add one small integration task the learner writes in their editor; read and grade it, never write it.
- **Final, fundamentals:** 15–20 questions across all stages, weighted to `core`, mostly explanations. Long explanations can be dictated.
- **Final, build or mastery:** an oral defence of the capstone (4–6 questions on design choices, trade-offs and what they'd change, grounded in its record and work), then 8–12 `core` questions across all stages.
- **Kind:** mostly open answers: explain, predict, spot the error, solve a short applied problem. At most 2 multiple-choice questions.
- **Flow:** one question per message, numbered ("Question 3 of 12"). At most one probing follow-up after an open answer. No hints and no teaching; "I don't know" is a fine answer. Per answer, the verdict marker (🟢 / 🟡 / 🔴), with at most a few warm words that give nothing away.

## 3. Result

- **Score:** correct or easy = 1, partial = 0.5, incorrect = 0. Score = points ÷ questions. Show the tally.
- **Stage exam:** at or above `exam.stage_soft_gate` (70%) it passes. Below, say so plainly and recommend remediation before going on: name the weak clusters (two or more related answers partial or incorrect) and propose remedial nodes for them through **Roadmap proposals** in `skills/checkpoint/SKILL.md`. The gate is soft: the learner decides whether to remediate first or continue.
- **Final:** passes at `exam.final_pass` (80%) with no `core` concept answered incorrectly.
- **Then:** the full feedback, grouped by concept: what was solid, each gap with its key idea, and how this compares with the newest earlier report.

## Wrap-up (mandatory)

Save with `cairn.py` (`saving.md`):

1. `record-review <s> <id> --rating <1-4> [--confidence <n>] --skill exam` for each graded answer, once for each node it covers.
2. `add-mistake` / `fix-mistake` in the affected notes, as in `learn`'s wrap-up.
3. `record-exam <s> --type stage --stage <n> --score <NN>` (or `--type final`, adding `--core-incorrect` if a `core` concept was answered incorrectly), with the report on stdin: the sections of `templates/exam-report.md` from `## Results by concept`. "Actions taken" lists the `needs_review` flags, the mistakes added, and each remedial proposal with the learner's decision. The command writes a passed stage's `Exam:` line itself.
4. `write-session-log <s> --skill exam …`: the questions, the answers verbatim, the verdicts and the tally under Answers; roadmap changes under Changes.
5. `update-profile <s>` with `--current-level` and the handoff: after a pass, the next stage (or, after the final, what's next for the learner); below the gate, the reviews and remedial nodes agreed.
6. Run `render_roadmap.py <s>`, then `validate.py <s>`. Fix every error and re-run until `OK`. Then run `dashboard.py` (never `--open`; `skills/learn/style.md` "The dashboard"). Then `backup <s> --skill exam` (`saving.md`).
7. **Show the result:** on a pass, 🎉 the stage (or the subject), the score, and 💪 the best answer. After a passed final, offer to archive the subject (`checkpoint` **Subject status**): it keeps coming back in `review all` at double intervals. Below the bar, the score, the weak areas, and the plan agreed. End with the dashboard line (`skills/learn/style.md`).
