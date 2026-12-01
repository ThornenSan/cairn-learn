---
name: learn
description: Run a Cairn Learn study session for a subject - warm-up reviews, one new concept, practice, explain-back, mixed quiz, then a wrap-up that saves all progress. Use when the learner says things like "learn rust", "start a learn session for rust, 20 minutes", "let's study rust", or "continue with economics".
---

# Learn: main study session

Arguments: subject `<s>` and an optional duration. The default duration comes from `vault/_learner.md`, or else `session.default_minutes` from `config.default.yaml` (overridden by `config.yaml` if it exists). Run scripts as `.venv/bin/python scripts/<name>.py` from the repo root. Grade, hint and handle dictation per `skills/learn/grading.md`. Format every message per `skills/learn/style.md`.

**Read only:**
- `vault/_learner.md`
- `vault/subjects/<s>/_profile.md` and `roadmap.md`
- the Summary section of the most recent file in `sessions/`, and nothing else from session logs
- the due concept notes (step 2), the explain-back retry note (step 2), the next node's note (and the following ones, if the fast lane moves on), and any note flagged by the guard (step 3)

Never scan other folders.

If the learner says "wrap up" or wants to stop at any point, go straight to **Wrap-up**.

## Steps (approximate share of the session)

1. **Where you are** (~2 min): current stage and milestone, and the handoff from the profile.
2. **Warm-up** (~15%): list due concepts, most urgent first, with `due.py --subject <s>`. Quiz as many as fit the warm-up's share of time. If many are left over, suggest a `review` session.
   Quiz them with mostly short answers or multiple choice. Re-test anything open in a note's "My mistakes" first.
   - **Explain-back retry:** list core concepts still waiting for an accepted explain-back with
     `grep -lE '^explain_back_passed:( null)?$' vault/subjects/<s>/concepts/*.md | xargs grep -l '^status: learning' | xargs grep -l '^depth: core'`.
     Skip today's new concept. Ask for one explain-back on the earliest one on the roadmap, at most one per session. Record it with `--explain-back`. If it's accepted, replace "My explanation" with these words, verbatim.
3. **New concept** (~35%):
   - **Which node:** resume a half-done node named in the handoff. Otherwise take the first node in roadmap order with `status: new`, moving into the next milestone once the current one is all taught. Skip `optional` nodes unless goal depth is `deep` or the learner opts in. Earlier concepts don't need to be `known` first: they keep coming back in warm-ups.
   - **Guard: don't build on cracks.** Find taught concepts whose latest review failed with
     `grep -lE '^pass_streak_start:( null)?$' vault/subjects/<s>/concepts/*.md | xargs grep -LE '^last_reviewed:( null)?$'`.
     If one is in the new node's milestone or the milestone before it, re-teach that concept briefly first (target its "My mistakes"), re-check it, then continue with the new node if time allows.
   - **Probe:** open with a question about what the learner already thinks.
   - **Fast lane:** if the probe and a "how does it work?" follow-up are both correct and confident (≥ 3), offer a mastery check (`grading.md`) as a choice: "Looks like you know this. Prove it and skip ahead?" On a pass, mark the node `tested-out` and take the next node in the same session, offering the fast lane again. On a fail, teach this node normally, aimed at the gaps.
   - **Past mistakes:** if the note has "My mistakes", target those.
   - **Teach** at their level. Beginners get worked examples, then partial ones; advanced learners go straight to problems. Use the analogies from `_learner.md`.
   - **Sources:** for certification and fast-changing tech, ground the teaching in official docs and cite them.
4. **Practice** (~30%): use the profile's practice types. Every open answer gets one probing follow-up.
   - **Produce something every session:** at least one task where the learner creates something in the subject's main form: typed code, a worked problem, a short written analysis, a translation or composition. In a short session, make it smaller; never skip it. Chat questions are what get cut.
   - **Where it lives:**
     - Code: `code/<s>/exercises/<id>/` with a README (task, concept ids, how to run tests), starter code, and tests runnable with the language's standard runner (JavaScript: `node --test`).
     - Anything else: `vault/subjects/<s>/practice/YYYY-MM-DD-<id>.md` with the task, the learner's answer verbatim, and the feedback.
     - Either way, link it under the concept's "Exercises".
   - **Applied problems:** once enough is taught to combine (for coding: control flow and loops), make at least every other task a small problem that combines two or more taught concepts (no `new` ones):
     - a logic kata for coding (count vowels, find duplicates)
     - a word problem or case for math or economics
     - a short composition for a language

     Afterwards, ask for another approach or (for code) how the steps grow with *n*.
   - **After a fast-lane session:** if every node today was tested out, the task combines them.
   - The learner solves it. Run the tests, review, ask "why did you choose this?", and use the hint ladder. Never write the solution.
5. **Explain-back** (~10%): skip this for nodes that passed a fast-lane mastery check, since it included one. Otherwise the learner explains the concept in their own words. Grade it against the `(core)` key ideas, per `grading.md`.
   - Save their words verbatim into "My explanation", with filler removed but never rephrased.
   - Record it with `--explain-back`.
6. **Mixed quiz** (~5–10%): the new concept interleaved with older related ones.

## Wrap-up (mandatory)

1. `record_review.py vault/subjects/<s>/concepts/<id>.md --rating <1-4> --confidence <n> [--explain-back]` for every graded item, in the order they were graded. Note each `known_eligible` result.
2. Update `status` in concept frontmatter, the only field you edit there by hand:
   - `new → learning` for the concept taught today
   - `→ tested-out` for nodes that passed a fast-lane mastery check today
   - `learning → known` only if its latest `record_review.py` output said `known_eligible=true`
   - never revert `known`/`tested-out`
3. Write `sessions/YYYY-MM-DD-learn.md` from `templates/session-log.md`. If that name exists, add `-2`, `-3`, and so on. Include `agent:`, the learner's answers verbatim, and confident-but-wrong flags.
4. Update **My mistakes** in each graded concept note (add the section after "Common misconceptions" if it's missing):
   - Add one dated line per incorrect answer or misconception shown, e.g. `- 2026-10-15: "toUpperCase() changes the string" → methods return new strings (conf 4)`.
   - When a listed mistake is answered correctly on a later day, append ` · fixed YYYY-MM-DD`.
   - Keep at most 5 lines. Drop fixed lines first, then the oldest.
   - **Flashcards (optional):** for pure facts from today that need no reasoning (a list, a definition, a syntax form), add at most 3 cards to `vault/subjects/<s>/flashcards/<concept-id>.md`. Put the tag `#flashcards/<s>` on the file's first line and one `Question::Answer` card per line (Obsidian Spaced Repetition plugin format). Anything that needs understanding stays in concept reviews.
5. Rewrite `_profile.md` (same size, a summary, not a log): Current level, `last_session` (today), and the handoff (Stopped at, Start with, Note). Put the next-session hook from `style.md` in "Start with", so the next session can open with it. List only the few *currently active* weak spots and confident-but-wrong patterns; per-concept details live in "My mistakes".
6. Run `render_roadmap.py <s>`, then `validate.py <s>`. Fix every error and re-run until `OK`. Then run `dashboard.py`, adding `--open` if this session changed any concept's `status` or wrote a milestone `Result:` line.
7. **Optional read 📖:** pick one specific section, about 5–10 minutes, from the `sources` of a concept studied today. Target this session's biggest gap: missing key ideas in a partial explain-back, or a new line in "My mistakes". Name the section and say what to look for. Never "read the whole page". If no source covers it, use the official docs.
8. **Show "what moved":** nodes that progressed, and how far the learner is from the next milestone. If a milestone's nodes are all known or tested-out, say it's ready for its proof, suggest `checkpoint` in a new agent session, and note that in the handoff. Suggest a new agent session for the next study session. End with the dashboard line (`style.md`).

**Never run a milestone proof or write `Result:`/`Exam:` lines in `learn`.** Proofs belong to the `checkpoint` skill. If the handoff asks for a proof, suggest `checkpoint` in a new agent session and keep studying.
