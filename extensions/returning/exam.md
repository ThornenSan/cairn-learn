# returning: hook for `exam`: the `retention` mode

Adds a `retention` exam ("retention check js"), also run by the return flow in `learn.md` and `review.md`. Like every exam it never changes a status or a result; a failed answer only sets `needs_review`.

**Size by the gap** (days since `last_session`, from the `gap-<n>-days` reason; `returning.*` in `config.default.yaml`):

| Gap | Check |
|---|---|
| `gap_days` to `medium_gap_days` | short: `short_check_items` questions (10–15) |
| `medium_gap_days` to `long_gap_days` | medium: `medium_check_items` (20–30), across all completed stages |
| `long_gap_days` or more | full: a stage-exam-sized check of each completed stage (exam skill step 2), one stage per session if needed |

For a `paused` reason, size by the days since `last_session` the same way; under `gap_days`, use the short size.

**Pick the concepts:** `due --subject <s> --retrievability` (known and tested-out concepts, lowest predicted recall first). Take `core` ones first, then the rest, plus every node marked `learning` in `roadmap.md` (they were in progress when the learner stopped).

**Run it** as the exam skill's step 2 flow: one question per message, numbered, mostly open answers, no hints or teaching, verdict line only. Re-test open "My mistakes" lines where they exist.

**Result:** score as the exam skill (correct 1, partial 0.5, incorrect 0). No pass or fail framing: say what held up and what faded, grouped by stage. Record each answer with `record-review` (the calling skill's name) and write the report with `record-exam <s> --type retention --score <NN>`: "Results by concept", "Strengths" (what held up), "Weak areas" (what faded), "Compared to previous exams", and "Actions taken" (the `needs_review` flags and the re-entry period).
