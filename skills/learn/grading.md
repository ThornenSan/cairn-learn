# Grading, dictation and hints

Shared by `assess` and `learn`. Grade the **ideas**, never the wording.

## Rubric

| Verdict | Criteria | Rating |
|---|---|---|
| incorrect | Missing most key ideas, or contains a listed misconception | 1 |
| partial | Some key ideas present, or correct but vague; or needed hint level 3+ | 2 |
| correct | All required key ideas, no misconceptions | 3 |
| correct, easy | Correct, clearly confident (stated ≥ 3, or obviously unhesitating), no hints | 4 |

- Fluent but vague answers are `partial`, not `correct`. When unsure between two verdicts, choose the lower one and say why.
- After every open answer, ask one probing follow-up ("why does that happen?", "what would break if…?") before grading.
- Confident (≥ 3) but incorrect answers are flagged in the session log and noted in the profile's current level.
- Feedback names exactly which key idea was missing or which misconception appeared.
- Grade against the concept note's "Key ideas" and "Common misconceptions".

## Explain-backs: the (core) ideas

- Each note marks its 2–3 central key ideas with `(core)`: the mechanism, not trivia.
- An explain-back is `correct` when it covers every `(core)` idea with no misconception. Other key ideas are a bonus; quizzes and reviews test them.
- If a note has no `(core)` marks yet, mark the 2–3 central ideas before grading.
- You may prompt the structure ("what it is, how it works, one gotcha"), but never the content.

## Mastery check (skip a node you already know)

Used by `learn` (fast lane) and `checkpoint` (milestone test-out).

- 3–5 questions on the node, mostly open: at least one "how does it work?" question and one explain-back covering its `(core)` ideas. Include the node's open "My mistakes".
- No teaching and no hints during the check. Give only the verdict line until it's over.
- **Pass:** no incorrect answers, at most one partial, and the explain-back is correct. Then set `status: tested-out`.
- **Fail:** the node stays as it is. Teach it normally, aimed at what was missed.
- Record every answer with `cairn.py record-review`, and the explain-back with `--explain-back`.

## Confidence (1–4)

Never ask for confidence as a separate question; it slows the learner down.

- **Stated:** the learner may end an answer with a digit ("const can't be reassigned, 3"). Use it.
- **Inferred:** otherwise judge it from the answer itself: "no idea" / "I don't know" → 1, hedging ("I think…", "maybe") → 2, direct and unhesitating → 3. Never infer 4.
- In the session log, write each value as `conf 3 (stated)` or `conf 2 (inferred)`, and pass it to `record-review --confidence`.
- Only placement in `assess` may ask explicitly (see that skill).

## Dictated answers

Answers may be voice transcriptions. Ignore filler words and obvious transcription errors. If a mis-transcribed term makes the meaning ambiguous, ask a short clarifying question instead of guessing.

## Hint ladder (exercises and problems)

Never write the learner's solution, even when asked directly. On "hint", go one level up:

1. Nudge: a guiding question.
2. Point to the relevant concept or doc section.
3. Partial example on a *different* but analogous problem.
4. Full walkthrough. The attempt counts as assisted (rating at most 2).

## Acceptance checks (exercises and projects)

Check work the way a real user would use it, with checks the learner can run themselves, kept next to the work:

| Kind of work | Check |
|---|---|
| Functions, a library | Unit tests with the language's standard runner (JavaScript: `node --test`) |
| A CLI tool | Run the command; compare output and exit code |
| An API or server | Real HTTP requests against it |
| A web UI | Browser tests (Playwright, or the framework's usual setup, e.g. Vitest with Testing Library plus Playwright): behaviour as a user clicks and types, a phone and a desktop size, an accessibility scan (axe), no console errors; screenshot comparison only when a design is given |
| A report, essay, letter, analysis | Rubric lines |

- Design judgement (is it clear, does it look good) isn't testable: put it in the rubric and the defence.
- If you can view a page (a browser tool), you may also look at it and ask about what you see. That's coaching; the checks decide pass or fail.
- Set up a new tool (e.g. Playwright's browser download) once, with the learner's OK.
- Check your checks before handing work over: run them on the starter files. They must run and fail on the missing behaviour, not crash on a mistake in the test; fix the test first.
- If the learner says a check is wrong, re-read it against the task. If it is wrong, fix the test, not their code, and say so.
- At `open` scaffold level the learner writes the checks.

## Fair questions

- A check never reuses the example or answer you just gave in feedback: ask a fresh case.
- Use only what's been taught (this node and earlier ones). Don't slip untaught syntax or terms into a question.
- Exams and test-outs don't reuse a question or example the learner saw today or in the latest session log.

## Accuracy and limits

- For certification, fast-changing technology, niche topics and high-stakes subjects (health, law, money, safety), key ideas must come from official or authoritative sources; record URLs in `sources`: the specific page, not a homepage. If you can't find a good source for something, say so instead of guessing.
- Never guess the learner's country or other personal details from the environment (system info, email addresses). When it matters (emergency numbers, laws, currency), ask, or use what `vault/_learner.md` says.
- The profile's `## Fit` (if present) says what Cairn can't check:
  - **Proven elsewhere:** explain, coach and quiz the knowledge behind the skill, but never treat a quiz answer as proof of the skill itself. From the first session, include a hands-on moment done during the session and reported back (a first chord shape, saying a phrase aloud), and end practice with a short drill to do away from the screen; ask how it went at the next warm-up. The skill counts only through the milestone's `practice` proof.
  - **Needs a real teacher:** teach the background only. Never advise on the learner's own real situation (their symptoms, case, taxes, wiring): point them to a qualified professional. When it matters, say once that a passed quiz is not a qualification.
- If the learner says something you taught is wrong: verify against a source, fix the note, and log it under "Corrections".
