---
name: today
description: Suggest what to study now in Cairn Learn - one session with a one-line reason, picked from what's due, ready milestones, projects and the next node. Use when the learner says things like "what should I do today?", "let's study", "I have 20 minutes", "what's next?", the same in another language ("今日は何をすればいい？", "勉強しよう"), or starts without naming a skill.
---

# Today: pick the next session

Find the folders and run tools per `skills/learn/saving.md`. Write nothing. Answer in the learner's language (`skills/learn/style.md` "Language").

1. Run `due` with `summary` (all subjects). For each active subject, read `_profile.md` frontmatter and handoff, and the milestone lines in its `roadmap.md`, and run `extensions <s>`. Also read the frontmatter of paused subjects: one whose `paused_until` has passed counts as triggered.
2. Suggest one session with a one-line reason, plus at most two alternatives. First match wins:
   - an extension is triggered (`extensions <s>` lists one, e.g. `returning` after a long gap or a paused subject whose `paused_until` has passed) → `learn`, or `review` if time is short; say it starts with a short welcome-back check
   - little time (≤ 15 min) → `review`
   - a subject in its review period (`days_left` ≤ `deadline.review_days`, from `due` summary) → `review`
   - a stage whose milestones all say `Result: passed` still says `Exam: —` → `exam`
   - a milestone whose non-optional nodes are all known/tested-out has `Result: —` → `checkpoint`
   - due count over `review.cap_per_session` (`config.default.yaml`) → `review`
   - a project is active, or one is due per the profile's `projects:` (a milestone or stage fully taught without a done project) → `project`
   - otherwise → `learn` the next node
3. With several subjects: the learner's preference, else the nearest deadline, then the most overdue core items, then the most recently studied.
4. Run `dashboard` and end with the 📊 dashboard line (`skills/learn/style.md`, in the learner's language) and the `file://` URL it printed. Run the skill the learner picks.
