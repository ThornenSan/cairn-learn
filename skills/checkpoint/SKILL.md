---
name: checkpoint
description: Run a Cairn Learn milestone proof - a quiz that checks a finished milestone and records it as passed, or lets a learner who already knows the material test out of it. Use when the learner says things like "checkpoint js", "take the milestone quiz", "prove milestone 1.1", "am I ready for the milestone test?", or "I already know this, let me test out of milestone 1.2".
---

# Checkpoint: milestone proof

Arguments: subject `<s>` and an optional milestone (default: the earliest milestone whose `Result:` is `—`). Run scripts as `.venv/bin/python scripts/<name>.py` from the repo root. Grade and handle dictation per `skills/learn/grading.md`. Format every message per `skills/learn/style.md`.

**Built so far: the `quiz` and `project` proofs and the test-out.** For `teach-back` proofs, roadmap changes or goal changes, say they're not built yet and stop. To skip a single node, use `learn`'s fast lane.

**Read only:** `vault/subjects/<s>/_profile.md`, `roadmap.md`, the concept notes of the milestone's nodes, and for a `project` proof that milestone's project record.

If the learner says "wrap up" or wants to stop mid-quiz, stop and go to **Wrap-up**: record the answers given, but the proof counts as not passed.

## 1. Readiness

Run `render_roadmap.py <s>` first, so the markers are current. The milestone is ready when every non-optional node is `known` or `tested-out`.

If it isn't ready, don't run the normal proof. For each blocking node, say what's missing, based on its frontmatter:
- `status: new`: not taught yet
- `explain_back_passed: null` on a `core` node: needs an accepted explain-back
- otherwise: needs a passing review on or after `pass_streak_start` + `mastery.known_min_gap_days`

Then offer a choice: **learn first** (suggest `learn` and stop, writing nothing), or **test out now**.

**Project proof** (the milestone's line says `Proof: project`), once ready:
- Find its finished project: `grep -lE "^milestone: ['\"]?<n.m>['\"]?$" vault/subjects/<s>/projects/*.md | xargs grep -l '^status: done'`. If there is none, say the proof is the milestone's project, suggest `project` in a new agent session, and stop, writing nothing.
- Read its Defence. **Pass** when no answer about a `core` concept was graded incorrect (`status: done` already means the acceptance criteria were met). No new quiz: the defence answers were recorded when the project finished, so record nothing again.
- Then go to **Wrap-up**, skipping step 1.

**Test out now** (for learners who already know the material):
- Run the quiz below, but give every non-optional node at least one question. Each `core` node gets an explain-back covering its `(core)` ideas.
- **Pass:** the score meets the bar **and** every non-optional node has only correct answers. Then mark every node that isn't already `known`/`tested-out` as `tested-out`, and write the passed result as usual.
- **Fail:** no result is written. Each node that was answered fully correctly (including its explain-back, for a `core` node) still becomes `tested-out`, as if it passed a mastery check. The rest continue in `learn`.

## 2. Quiz

- **Size:** 6–10 questions. About 2 per `core` node, 1 per `working` node, plus 1 integration question that combines two or more nodes.
- **Kind:** mostly open answers: explain, predict, spot the error, or solve a short applied problem (short code for coding subjects). At most 2 multiple-choice questions.
- **Targets:** include each node's open "My mistakes".
- **Flow:** one question per message, numbered. One probing follow-up after each open answer. No hints and no teaching during the quiz; "I don't know" is a fine answer.
- **Per-answer feedback:** only the verdict line (🟢 / 🟡 / 🔴). Save the explanations for the end.

## 3. Result

- **Score:** correct or easy = 1, partial = 0.5, incorrect = 0. Score = points ÷ questions. Show the tally.
- **Pass:** score ≥ `checkpoint.quiz_pass` (`config.default.yaml`, overridden by `config.yaml`) **and** no `core` node answered incorrectly.
- **Then:** give the full feedback, grouped by node: what was solid, and each gap with its key idea.

## Wrap-up (mandatory)

1. Run `record_review.py vault/subjects/<s>/concepts/<id>.md --rating <1-4> [--confidence <n>] [--explain-back]` for each graded answer, once for each node it covers (so the integration question counts for every node it combines).
   For a test-out, set `status: tested-out` on each node it earned. `status` is the only frontmatter field you edit by hand.
2. **If passed:** in `roadmap.md`, change that milestone's line to `Proof: quiz · Result: passed YYYY-MM-DD (NN%)`, or `Proof: project · Result: passed YYYY-MM-DD` for a project proof. This is the only roadmap text you edit by hand. Results are permanent: never remove or change one.
   **If not passed:** leave `Result: —`, and suggest retrying after the weak nodes pass their next reviews.
3. Update "My mistakes" in the affected notes, as in `learn`'s wrap-up.
4. Write `sessions/YYYY-MM-DD-checkpoint.md` from `templates/session-log.md`. Use `skill: checkpoint` and `agent:`, and put the questions, your answers verbatim, the verdicts and the tally under Answers.
5. Rewrite `_profile.md`: Current level, `last_session`, and the handoff. On a pass, the handoff points to the next milestone.
6. Run `render_roadmap.py <s>`, then `validate.py <s>`. Fix every error and re-run until `OK`. Then run `dashboard.py`, adding `--open` if this session changed any concept's `status` or wrote a milestone `Result:` line.
7. **Show the result:** on a pass, 🎉 the milestone, the score, and 💪 the best answer. On a fail, the score, the nodes to review, and when to retry. End with the dashboard line (`skills/learn/style.md`).
