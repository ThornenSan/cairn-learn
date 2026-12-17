---
name: learn
description: Run a Cairn Learn study session for an existing subject - warm-up reviews, one new concept, practice, explain-back, mixed quiz, then a wrap-up that saves all progress. Use when the learner says things like "learn rust", "start a learn session for rust, 20 minutes", "let's study rust", or "continue with economics".
---

# Learn: main study session

Arguments: subject `<s>` and an optional duration. The default duration comes from `vault/_learner.md`, or else `session.default_minutes` from `config.default.yaml` (overridden by `config.yaml` if it exists). Find the folders, run tools and scripts, and save everything per `skills/learn/saving.md`. Grade, hint and handle dictation per `skills/learn/grading.md`. Format every message per `skills/learn/style.md`.

**Read only:**
- `vault/_learner.md`
- `vault/subjects/<s>/_profile.md` and `roadmap.md`
- the Summary section of the most recent file in `sessions/`, and nothing else from session logs
- the due concept notes (step 2), the explain-back retry note (step 2), the next node's note (and the following ones, if the fast lane moves on), and any note flagged by the guard (step 3)

Never scan other folders.

If the learner says "wrap up" or wants to stop at any point, go straight to **Wrap-up**.

## Steps (approximate share of the session)

1. **Where you are** (~2 min): current stage and milestone, and the handoff from the profile.
   - **Deadline** (the profile's Goal has a `deadline:` date): `due.py --subject <s> --summary` prints `days_left`. Inside the last `deadline.review_days` days (`config.default.yaml`), teach nothing new: say the review period has started and run a `review`-style session instead (skip step 3; practice uses taught concepts only). Otherwise check the pace: count the non-optional `new` nodes left and the study days before the review period, using the study time in `_learner.md`. If that's more than about one new node per study day, say so in one line and offer to make the remaining `working` nodes `optional` (a roadmap change through `checkpoint`); the learner decides.
2. **Warm-up** (~15%): list due concepts, most urgent first, with `due.py --subject <s>`. Quiz as many as fit the warm-up's share of time. If many are left over, suggest a `review` session.
   Quiz them with mostly short answers or multiple choice. Re-test anything open in a note's "My mistakes" first.
   - **Explain-back retry:** `cairn.py concepts <s> --explain-back-pending` lists core concepts still waiting for an accepted explain-back, in roadmap order.
     Skip today's new concept. Ask for one explain-back on the first one, at most one per session. Record it with `--explain-back`. If it's accepted, save these words with `save-explanation`.
3. **New concept** (~35%):
   - **Which node:** resume a half-done node named in the handoff. Otherwise take the first node in roadmap order with `status: new`, moving into the next milestone once the current one is all taught. Skip `optional` nodes unless goal depth is `deep` or the learner opts in. Earlier concepts don't need to be `known` first: they keep coming back in warm-ups.
   - **Guard: don't build on cracks.** `cairn.py concepts <s> --last-failed` lists taught concepts whose latest review failed.
     If one is in the new node's milestone or the milestone before it, re-teach that concept briefly first (target its "My mistakes"), re-check it, then continue with the new node if time allows.
   - **Probe:** open with a question about what the learner already thinks. It's not graded: a guess before teaching gets no review and no mistake line.
   - **Fast lane:** if the probe and a "how does it work?" follow-up are both correct and confident (≥ 3), offer a mastery check (`grading.md`) as a choice: "Looks like you know this. Prove it and skip ahead?" On a pass, mark the node `tested-out` and take the next node in the same session, offering the fast lane again. On a fail, teach this node normally, aimed at the gaps.
   - **Past mistakes:** if the note has "My mistakes", target those.
   - **Teach** at their level. Beginners get worked examples, then partial ones; advanced learners go straight to problems. Use the analogies from `_learner.md`.
   - **Sources:** for certification, fast-changing tech, niche and high-stakes topics, ground the teaching in official or authoritative sources and cite them (`grading.md` "Accuracy and limits"). Prefer pages in the learner's language when they're as good; when the English original is better, send them there with one line in their language on what to read for.
4. **Practice** (~30%): use the profile's practice types. Every open answer gets one probing follow-up. A skill the profile's `## Fit` lists as proven elsewhere ends with a short drill to do away from the screen (`grading.md` "Accuracy and limits").
   - **Produce something every session:** at least one task where the learner creates something in the subject's main form: typed code, a worked problem, a short written analysis, a translation or composition. In a short session, make it smaller; never skip it. Chat questions are what get cut.
   - **Where it lives:**
     - Code: `code/<s>/exercises/<id>/` with a README (task, concept ids, how to run the checks), starter code, and checks per `grading.md` "Acceptance checks" (unit tests by default, browser tests for a web UI).
     - Anything else: `vault/subjects/<s>/practice/YYYY-MM-DD-<id>.md` with the task, the learner's answer verbatim, and the feedback.
     - Either way, add a link under the concept's "Exercises", relative to the note, so the dashboard can open it: `- [<short name>](../../../../code/<s>/exercises/<id>/README.md) (<date>, <how it went>)` for code, `- [<short name>](../practice/YYYY-MM-DD-<id>.md) (…)` otherwise.
   - **Editor first.** Code exercises are written in the learner's editor (any; suggest VS Code if they have none): point them to the file and let them work there. Learning an editor is part of learning to program, and it catches typos and indentation as they type.
   - **Short code in the chat** (up to about 10 lines), or when no editor is at hand (a phone over remote control): the chat stands in for the editor, so show what they'd otherwise see there: the task in a few lines, the starter code in a code block (for spot-the-bug, the code with the bug), and what the checks test in plain words ("`points(3)` should give `120`"). Save their code word for word into the exercise file; never improve it while saving. Show failing checks as expected vs got, never the fix; "show my code" or "show the tests" prints the file. Mention once that Shift+Enter gives a new line. If they start writing more than that in the chat, suggest moving to the editor.
   - **Each time the learner says "done" on a code exercise:** run `attempt <s> <exercise-id>` first. It commits the folder as the next attempt and prints what changed since the previous one (nothing, if the data folder isn't a git repo). Use that diff to say what the fix changed, then run the checks and review.
   - **Applied problems:** once enough is taught to combine (for coding: control flow and loops), make at least every other task a small problem that combines two or more taught concepts (no `new` ones):
     - a logic kata for coding (count vowels, find duplicates)
     - a word problem or case for math or economics
     - a short composition for a language

     Afterwards, ask for another approach or (for code) how the steps grow with *n*.
   - **After a fast-lane session:** if every node today was tested out, the task combines them.
   - The learner solves it. Run the tests, review, ask "why did you choose this?", and use the hint ladder. Never write the solution.
5. **Explain-back** (~10%): skip this for nodes that passed a fast-lane mastery check, since it included one. Otherwise the learner explains the concept in their own words. Grade it against the `(core)` key ideas, per `grading.md`.
   - Save their words with `save-explanation`.
   - Record it with `--explain-back`.
6. **Mixed quiz** (~5–10%): the new concept interleaved with older related ones. Give the last answer its verdict before the wrap-up.

## Wrap-up (mandatory)

Save with `cairn.py` (`saving.md`):

1. `record-review <s> <id> --rating <1-4> --confidence <n> [--explain-back] --skill learn` for every graded item, in the order they were graded. Note each `known_eligible` result.
2. `set-status`: `learning` for the concept taught today; `tested-out` for nodes that passed a fast-lane mastery check today; `known` only where the latest `record-review` said `known_eligible=true`.
3. `add-mistake` for each incorrect answer or misconception shown; `fix-mistake` for a listed mistake answered correctly (on a later day than it was added).
4. `write-session-log <s> --skill learn …`: the learner's answers verbatim, with confident-but-wrong flags.
5. `update-profile <s>` with `--current-level` (a summary, not a log: only the few *currently active* weak spots and confident-but-wrong patterns; per-concept details live in "My mistakes") and the handoff (`--stopped-at`, `--start-with`, `--note`). Put the next-session hook from `style.md` in `--start-with`, so the next session can open with it.
6. Run `render_roadmap.py <s>`, then `validate.py <s>`. Fix every error and re-run until `OK`. Then run `dashboard.py`, adding `--open` if this session changed any concept's `status`. Then `backup <s> --skill learn` (`saving.md`).
7. **Optional read 📖:** pick one specific section, about 5–10 minutes, from the `sources` of a concept studied today. Target this session's biggest gap: missing key ideas in a partial explain-back, or a new line in "My mistakes". Name the section and say what to look for. Never "read the whole page". If no source covers it, use the official docs.
8. **Show "what moved":** nodes that progressed, and how far the learner is from the next milestone. If today's session made a milestone (or stage) fully taught and the profile's `projects:` includes it, say its project is ready (`project` in a new agent session); it never blocks the next node. If a milestone's nodes are all known or tested-out, say it's ready for its proof, suggest `checkpoint` in a new agent session, and note that in the handoff. Suggest a new agent session for the next study session. End with the dashboard line (`style.md`).

**Never run a milestone proof or write `Result:`/`Exam:` lines in `learn`.** Proofs belong to the `checkpoint` skill. If the handoff asks for a proof, suggest `checkpoint` in a new agent session and keep studying.
