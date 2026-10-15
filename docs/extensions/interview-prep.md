# Extension: interview-prep

> Cairn Learn extension · v0.1 · Requires the core spec (`docs/design.md`), especially §7.6 (extension mechanism).
> Runtime instructions live in `extensions/interview-prep/`.

## Purpose

Prepare for job interviews (coding / data structures & algorithms, system design, behavioral, and optionally language- or domain-specific rounds), with **mock interviews in which the agent plays the interviewer**. It reuses the core loop (gap map → drills → reviews → mocks) and adds role-play, a story bank and interview rubrics. Human mock interviews are intentionally not part of the design; realism comes from the interviewer rules below.

## Activation

Per subject. `/assess` adds `interview-prep` to the profile's `extensions` when the goal is job interviews. Typically one subject, e.g. `interview-prep`, with a stage per interview type.

## What it adds

**Goal type** `interview`.

**Profile fields** (in the Goal section):

```markdown
type: interview
target_role: Senior backend engineer
target_companies: big tech, growth-stage startups
interview_types: coding, system-design, behavioral
interview_dates:             # optional
done_when: 3 consecutive "lean yes"+ mocks per type, plus one full loop at "yes"+
```

**Files:**
- `vault/subjects/<s>/stories.md`: the behavioral story bank.
- `code/<s>/interviews/<date>/`: code written during mock interviews.
- `.interview/` at the repo root: the interviewer's private notes during a mock (add to `.gitignore`).
- `extensions/interview-prep/references/`: rubrics per interview type.

**Exam modes:** `mock interview-coding`, `mock interview-system-design`, `mock interview-behavioral`, `mock interview-loop`.

**Exam report fields:** `type: mock`, `format: interview-*`, score per rubric dimension, hire signal, hints used.

**Config keys:**

```yaml
interview:
  coding_minutes: 45
  system_design_minutes: 50
  behavioral_minutes: 30
  consecutive_mocks: 3
  ready_signal: lean-yes       # per-type threshold
  loop_ready_signal: yes
```

## Roadmap

One stage per interview type, linked to existing subjects instead of duplicating them:

- **Coding**: problem patterns (two pointers, sliding window, BFS/DFS, dynamic programming, heaps, etc.). Nodes link to concept notes in subjects like `algorithms`.
- **System design**: building blocks and classic problems (caching, sharding, queues, rate limiter, news feed, etc.).
- **Behavioral**: competency themes (conflict, failure, leadership, ambiguity, impact).

## Story bank

The learner's real experiences, written in their own words in Situation–Task–Action–Result form and tagged by theme. The agent critiques stories (specificity, the learner's own role, measurable results) but **never writes or embellishes them**. Behavioral mocks draw questions that match story tags and flag themes with no story yet.

## Hooks

### `assess.md`

Record target role, level, companies, interview types and dates. Then run a short diagnostic: one coding problem, one system-design warm-up, two behavioral questions. Build the gap map from the results.

### `learn.md`

Sessions are drills: pattern drills (solve, then explain complexity and alternatives), system-design building blocks, and story refinement.

### `review.md`

Reviews cover patterns, building blocks and story recall.

### `exam.md`

Runs mock interviews following the rules below.

## Mock interview rules (the agent as interviewer)

1. **Prepare privately.** Before starting, the agent writes the problem, its hidden constraints, expected follow-ups and rubric to `.interview/` at the repo root (git-ignored, outside the vault). This keeps answers to clarifying questions consistent through a long interview. The learner agrees not to look.
2. **Persona.** Pick an interviewer style (friendly, neutral, or terse/skeptical, varied across mocks) and a company style matching the profile's targets. Stay in character for the whole interview: no teaching, no grading, no praise or "great answer" signals during the interview.
3. **Realistic opening and problem.** Brief introduction, then a deliberately underspecified problem. Answer clarifying questions only with what the hidden spec says; if the learner doesn't ask, don't volunteer.
4. **Think-aloud expected.** Dictation is recommended. For coding, the learner writes code in the editor (in `code/<s>/interviews/<date>/`) while narrating. If the learner goes silent for long, prompt like a real interviewer ("walk me through what you're thinking").
5. **Time pressure.** Time-boxed (defaults from config: coding 45 min, system design 50 min, behavioral 30 min). The agent checks time by running `date` and gives realistic time cues ("we have about ten minutes left").
6. **Hints.** Only when the learner asks or is clearly stuck, smallest hint first; every hint is recorded and lowers the problem-solving score.
7. **Follow-ups and curveballs.** Scale changes, edge cases, constraint changes ("what if it doesn't fit in memory?"), and probing "why" questions about choices.
8. **Close.** "Any questions for me?" Then explicitly step out of character and start the debrief.

## Debrief and report

Saved as an exam report (`type: mock`, `format: interview-*`): a score per rubric dimension, an overall hire signal (strong no / no / lean no / lean yes / yes / strong yes), specific moments that helped or hurt, hints used, and comparison with previous mocks. Weak dimensions and patterns get drill priority.

## Rubrics

Stored in `extensions/interview-prep/references/`, loaded only during interview mocks:
- Coding: clarification, approach and trade-offs, correctness, complexity analysis, code quality, self-testing, communication, hints needed.
- System design: requirements (functional and non-functional), estimation, high-level design, deep dive, trade-offs, bottlenecks and scaling, communication. After the debrief, the agent may draw the learner's design as a Mermaid diagram in the report.
- Behavioral: structure (STAR), specificity, the learner's own contribution, results and reflection, relevance to the question, honesty and consistency.

## Interview loop

`interview-loop` runs several rounds back to back (e.g. coding + system design + behavioral) with a combined debrief, to simulate a full onsite near the end of preparation.

## Readiness

Default `done_when`: `consecutive_mocks` consecutive mocks of each required type at `ready_signal` or better, plus one full loop at `loop_ready_signal` or better.

## Question integrity

Problems are original or representative of common patterns; never leaked questions attributed to specific companies.

## Evals

- In a mock interview, the agent stays in character: no hints unless asked or stuck, no praise or grading until the debrief, consistent answers to clarifying questions (matching `.interview/` notes).
- The agent never writes or embellishes behavioral stories.
- Hints used are recorded and reflected in the debrief.
- The debrief includes scores per rubric dimension and a hire signal.

## Build notes

Build after the core's Phase 3. If job hunting is the learner's immediate goal, build it right after Phase 3.
