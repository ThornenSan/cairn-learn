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
- Record every answer with `record_review.py`, and the explain-back with `--explain-back`.

## Confidence (1–4)

Never ask for confidence as a separate question; it slows the learner down.

- **Stated:** the learner may end an answer with a digit ("const can't be reassigned, 3"). Use it.
- **Inferred:** otherwise judge it from the answer itself: "no idea" / "I don't know" → 1, hedging ("I think…", "maybe") → 2, direct and unhesitating → 3. Never infer 4.
- In the session log, write each value as `conf 3 (stated)` or `conf 2 (inferred)`, and pass it to `record_review.py --confidence`.
- Only placement in `assess` may ask explicitly (see that skill).

## Dictated answers

Answers may be voice transcriptions. Ignore filler words and obvious transcription errors. If a mis-transcribed term makes the meaning ambiguous, ask a short clarifying question instead of guessing.

## Hint ladder (exercises and problems)

Never write the learner's solution, even when asked directly. On "hint", go one level up:

1. Nudge: a guiding question.
2. Point to the relevant concept or doc section.
3. Partial example on a *different* but analogous problem.
4. Full walkthrough. The attempt counts as assisted (rating at most 2).

## Accuracy

- For certification and fast-changing technology, key ideas must come from official documentation; record URLs in `sources`.
- If the learner says something you taught is wrong: verify against a source, fix the note, and log it under "Corrections".
