---
name: review
description: Run a Cairn Learn review session - no new material, just retrieval practice on what's due, or an on-demand quiz or refresher on a chosen topic. Use when the learner says things like "review js", "what's due?", "review everything", "quiz me on closures", "refresh milestone 1.2", "I only have 10 minutes", or "I'm back after a break".
---

# Review: retrieval practice, no new material

Arguments: subject `<s>` or `all`, an optional topic, an optional duration. Find the folders, run tools and scripts, and save everything per `skills/learn/saving.md`. Grade, hint and handle dictation per `skills/learn/grading.md`. Format every message per `skills/learn/style.md`.

**Never teach a new concept here.** If the learner wants to move on, suggest `learn`.

If the learner says "wrap up" or wants to stop, go straight to **Wrap-up**. Without a duration, stop when the list runs out.

## Due mode (no topic)

**Read only:** `due.py --subject <s>` (or `--all`) output, the concept notes it lists, and each listed subject's `_profile.md`.

1. If nothing is due, say so and offer a topic review or `learn`. Write nothing.
2. Go down the list (it's already capped and prioritized). Items marked `why=deadline` are in the review period before the subject's deadline: they'd otherwise come back after the date, so this is their last review before it. Interleave subjects when reviewing all. For each concept, re-test an open line in "My mistakes" first; otherwise ask about a `(core)` key idea. Vary the format: short answer, predict-the-output, spot-the-bug, worked problem, multiple choice.
3. Give feedback after each answer. On a wrong answer, explain briefly, then check once more with a new example.

## Topic mode (e.g. "closures", "milestone 1.2", "stage 2")

**Read only:** `_profile.md`, `roadmap.md`, and the matched concept notes. Due dates are ignored.

1. **Resolve the topic** via `roadmap.md`: a concept, a milestone, a stage, or words matched against node names. If several fit, let the learner pick.
   - Matched nodes with `status: new`: say they're not taught yet and offer `learn` for them. Record nothing for them.
   - Topic not on the roadmap: a quick quiz is fine, but record nothing. If it seems worth tracking, note it in the session log and suggest adding it to the roadmap with `checkpoint` in a new agent session.
2. **Style** (learner's choice, default quick quiz):
   - *Quick quiz:* a handful of mixed questions across the matched concepts, mostly open answers.
   - *Refresher:* the learner first explains the topic from memory. Then name the missing key ideas and misconceptions, and quiz those weak spots. Recall always comes before any explanation.
   - To simply reread, point them to their own "My explanation" notes.

## Wrap-up (mandatory if anything was graded)

Save with `cairn.py` (`saving.md`), per subject:

1. `record-review <s> <id> --rating <1-4> --confidence <n> --skill review`, **one per concept, rating its first answer only**: re-asks after feedback are practice, not recall. Note each `known_eligible` result.
2. `set-status <s> <id> known` only where the latest output said `known_eligible=true`.
3. `add-mistake` per incorrect answer; `fix-mistake` for a listed mistake answered correctly today.
4. `write-session-log <s> --skill review …`: Reviews, the Answers verbatim; New concept is "none".
5. `update-profile <s>`, adding `--current-level` only if it changed. Leave the handoff alone.
6. Run `render_roadmap.py <s>`, then `validate.py <s>`. Fix every error and re-run until `OK`. Then run `dashboard.py` once (not per subject, after every reviewed subject validates), adding `--open` if this session changed any concept's `status`. Then `backup --skill review` once, after the dashboard (`saving.md`; add `<s>` when one subject was reviewed).
7. **Show what moved:** concepts reviewed, any now `known`, and what's still due (`due.py --all --summary`). If a milestone's nodes are now all known or tested-out, suggest `checkpoint` in a new agent session. End with the dashboard line (`skills/learn/style.md`).
