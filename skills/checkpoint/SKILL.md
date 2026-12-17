---
name: checkpoint
description: Run a Cairn Learn milestone proof (quiz, teach-back, project or practice) that records a finished milestone as passed, let a learner test out of a milestone, change the roadmap or the goal with the learner's approval, or pause, archive or resume a subject. Use when the learner says things like "checkpoint js", "take the milestone quiz", "prove milestone 1.1", "am I ready for the milestone test?", "I already know this, let me test out of milestone 1.2", "change my roadmap", "add a topic to my roadmap", "my goal changed", "pause rust", or "archive econ".
---

# Checkpoint: milestone proofs and roadmap changes

Arguments: subject `<s>` and an optional milestone (default: the earliest milestone whose `Result:` is `—`). Find the folders, run tools and scripts, and save everything per `skills/learn/saving.md`. Grade and handle dictation per `skills/learn/grading.md`. Format every message per `skills/learn/style.md`.

**Modes:** a milestone proof (its `Proof:` line says `quiz`, `teach-back`, `project` or `practice`; steps 1–3), a test-out (step 1), **Roadmap proposals**, **Goal change** and **Subject status** (below). When the learner asks only for a roadmap, goal or status change, skip steps 1–3. To skip a single node, use `learn`'s fast lane, not a roadmap change.

**Read only:** `vault/subjects/<s>/_profile.md`, `roadmap.md`, the latest session log (so questions are fresh, `grading.md` "Fair questions"), the concept notes of the milestone's nodes, for a `project` proof that milestone's project record, and for a roadmap or goal change the notes of the nodes it touches and `templates/concept.md`.

If the learner says "wrap up" or wants to stop mid-quiz, stop and go to **Wrap-up**: record the answers given, but the proof counts as not passed.

## 1. Readiness

Run `render_roadmap.py <s>` first, so the markers are current. The milestone is ready when every non-optional node is `known` or `tested-out`.

If it isn't ready, don't run the normal proof. For each blocking node, say what's missing, based on its frontmatter:
- `status: new`: not taught yet
- `explain_back_passed: null` on a `core` node: needs an accepted explain-back
- otherwise: needs a passing review on or after `pass_streak_start` + `mastery.known_min_gap_days`

Then offer a choice: **learn first** (suggest `learn` and stop, writing nothing), or **test out now** (any proof type; it uses the quiz).

**Project proof** (the milestone's line says `Proof: project`), once ready:
- Find its finished project: `cairn.py projects <s> --status done --milestone <n.m>`. If there is none, say the proof is the milestone's project, suggest `project` in a new agent session, and stop, writing nothing.
- Read its Defence. **Pass** when no answer about a `core` concept was graded incorrect (`status: done` already means the acceptance criteria were met). No new quiz: the defence answers were recorded when the project finished, so record nothing again.
- Then go to **Wrap-up**, skipping step 1.

**Practice proof** (`Proof: practice`: a skill Cairn can't watch, such as playing, speaking or lab work), once ready:
- Read the milestone's `Practice check:` line. Ask, one question per message: did they do it as written, when, and how was it seen (a recording, a performance, a teacher)? You don't judge a recording; the learner's honest report is the evidence.
- Then a short debrief, 2–3 questions: what went well, what still breaks down, what they'll practise next. Coach; give no verdicts.
- **Pass** when the learner reports the check done as written. Part of it is not a pass yet: agree what's left and when to try again. No quiz, and no `record-review`: the knowledge nodes were checked by readiness.
- A **test-out** of a practice milestone runs the quiz for its nodes first, then this report; it passes only when both do.
- Then go to **Wrap-up**: the report and debrief go verbatim under Answers.

**Test out now** (for learners who already know the material):
- Run the quiz (2a), but give every non-optional node at least one question. Each `core` node gets an explain-back covering its `(core)` ideas.
- **Pass:** the score meets the bar **and** every non-optional node has only correct answers. Then mark every node that isn't already `known`/`tested-out` as `tested-out`, and write the passed result as usual.
- **Fail:** no result is written. Each node that was answered fully correctly (including its explain-back, for a `core` node) still becomes `tested-out`, as if it passed a mastery check. The rest continue in `learn`.

## 2a. Quiz (`Proof: quiz`, and every test-out)

- **Size:** 6–10 questions. About 2 per `core` node, 1 per `working` node, plus 1 integration question that combines two or more nodes.
- **Kind:** mostly open answers: explain, predict, spot the error, or solve a short applied problem (short code for coding subjects). At most 2 multiple-choice questions.
- **Targets:** include each node's open "My mistakes".
- **Flow:** one question per message, numbered. One probing follow-up after each open answer. No hints and no teaching during the quiz; "I don't know" is a fine answer.
- **Per-answer feedback:** the verdict marker (🟢 / 🟡 / 🔴), with at most a few warm words that give nothing away ("🟢 Nice.", "🔴 Not this one, on we go."). Save the explanations for the end.

## 2b. Teach-back (`Proof: teach-back`)

- **Ask once:** the learner explains the whole milestone in their own words: what each idea is, how it works, and how the ideas connect. Dictation is fine (`grading.md`). No hints, no teaching, no interruptions.
- **Check coverage:** for each `core` node, which of its `(core)` key ideas the explanation got right, missed, or got wrong (`grading.md`).
- **Probe:** 3–5 questions, one per message: first each missed `(core)` idea (asked open, without naming the answer), then wrong or vague parts, then open "My mistakes". Verdict line only.
- **Per node:** `correct` when every `(core)` idea is covered, in the explanation or a probe answer, with no misconception; `partial` when one is still missing or vague; `incorrect` when one is wrong or still missing after its probe. `working` nodes are graded only on what was said about them.

## 3. Result

**Teach-back:** pass when no `core` node is `incorrect`. No score. Then give the full feedback, grouped by node. Skip the quiz score below.

**Quiz:**

- **Score:** correct or easy = 1, partial = 0.5, incorrect = 0. Score = points ÷ questions. Show the tally.
- **Pass:** score ≥ `checkpoint.quiz_pass` (`config.default.yaml`, overridden by `config.yaml`) **and** no `core` node answered incorrectly.
- **Then:** give the full feedback, grouped by node: what was solid, and each gap with its key idea.

After the result, make any **Roadmap proposals** the evidence supports, then go to **Wrap-up**.

## Wrap-up (mandatory)

Save with `cairn.py` (`saving.md`). After only a roadmap or goal change, do steps 4–7.

1. `record-review <s> <id> --rating <1-4> [--confidence <n>] [--explain-back] --skill checkpoint` for each graded answer, once for each node it covers (so the integration question counts for every node it combines). For a teach-back, record one review per node from its grade (correct 3, partial 2, incorrect 1), with `--explain-back` for each `core` node.
   For a test-out, `set-status <s> <id> tested-out` on each node it earned. Record reviews only for nodes that are taught or tested-out: an answer about a node still `new` is in the session log, not the schedule.
2. **If passed:** `record-result <s> <n.m> --score <NN>` (a teach-back, project or practice proof: no `--score`). Results are permanent.
   **If not passed:** write no result, and suggest retrying after the weak nodes pass their next reviews.
3. `add-mistake` / `fix-mistake` in the affected notes, as in `learn`'s wrap-up.
4. `write-session-log <s> --skill checkpoint …`: the questions, the answers verbatim (a teach-back's explanation in full), the verdicts and the tally under Answers; each roadmap or goal change, accepted or rejected, under Changes.
5. `update-profile <s>` with `--current-level` and the handoff. On a pass, the handoff points to the next milestone, or, when this pass completes a stage (all its milestones passed), to that stage's exam (`exam` in a new agent session).
6. Run `render_roadmap.py <s>`, then `validate.py <s>`. Fix every error and re-run until `OK`. Then run `dashboard.py`, adding `--open` if this session changed any concept's `status`, wrote a milestone `Result:` line, or changed the roadmap. Then `backup <s> --skill checkpoint` (`saving.md`).
7. **Show the result:** on a pass, 🎉 the milestone, the score (quiz only), and 💪 the best answer. On a fail, the score (quiz only), the nodes to review (for a practice proof, what's left to practise), and when to retry. End with the dashboard line (`skills/learn/style.md`).

## Roadmap proposals

**When:** after a proof (passed or not), if the evidence supports a change; or when the learner asks. No proposal is fine; never invent one.

**What may change:** add a missing prerequisite (as a branch in the current or next milestone, before the node that needs it, not a setback), change a node's depth, move or reorder nodes, remove a node not yet taught, change an unpassed milestone's `Proof:` type, or change a `Project idea:` line. Never results, and never remove a taught node (make it `optional` instead).

**Evidence:** cite it for each proposal: review results with dates and ratings, open "My mistakes", the proof's answers, or `concepts <s> --last-failed`. A learner's request is evidence for its own change.

**Flow:**
1. Propose one change per message: what changes, then the evidence, in one line each. The learner accepts or rejects each.
2. For each added node, write `concepts/<id>.md` from `templates/concept.md` first, as `assess` does: status `new`, script-owned fields as in the template, 2–3 `(core)` key ideas, misconceptions and sources.
3. Write the whole new `roadmap.md` with every accepted change and pass it to `roadmap-change <s> --note "<one line naming the changes>"` (`saving.md`). Show the learner the diff in plain words, then re-run with `--apply` once they approve. It bumps the version, adds the changelog line, and copies depths and milestones into the notes. If it refuses, fix the input, never the files.

## Goal change

When the learner says their goal changed (new target, depth, deadline, or goal type):
1. Ask what changed and why, one question at a time, as `assess` step 2 does. Rewrite the profile's `## Goal` section by hand with the new values (the only profile part written by hand). If the type changed, offer the matching `projects:` default (`build`/`mastery` → `milestone`, `fundamentals` → `stage`) and save it with `update-profile <s> --projects …`.
2. Propose the new roadmap as a whole: keep every taught node and every result; drop or make `optional` untaught nodes the new goal doesn't need; add stages, milestones and nodes it does. Summarize it in a short table (kept, changed, added, dropped), then follow **Roadmap proposals** steps 2–3 with the note `goal change: <old> → <new>`.

## Subject status

When the learner wants to pause, archive or resume a subject ("pause rust", "I'm done with econ", "back to rust"):
- **Paused:** left out of reviews and of `today` until resumed. For a planned break ("I'm taking a break until March"), add `--until <date>`; when the learner comes back, the next session starts with a welcome-back check (the `returning` extension) instead of a backlog.
- **Archived:** for a finished subject. It stays in `review all` at double intervals, so it stays fresh cheaply; no new material.
- **Active:** back to normal; suggest `review` first if it was paused for a while.

Confirm, then `set-subject-status <s> <status>` (`saving.md`), and do steps 4–7 of the wrap-up.
