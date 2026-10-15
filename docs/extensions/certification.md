# Extension: certification

> Cairn Learn extension · v0.1 · Requires the core spec (`docs/design.md`), especially §7.6 (extension mechanism).
> Runtime instructions live in `extensions/certification/`.

## Purpose

Support learning toward a certification exam (e.g. AWS Solutions Architect – Associate, CCNA), either from scratch or as exam preparation for someone who has already studied elsewhere.

## Activation

Per subject. `/assess` adds `certification` to the profile's `extensions` when the goal is passing a certification exam.

## What it adds

**Goal type** `certification`, with two modes:

| Mode | For | Entry | Roadmap |
|---|---|---|---|
| `full` | Learning the material from scratch | Normal placement quiz | Built from the official exam guide, taught as a curriculum |
| `prep` | Already studied elsewhere; wants exam preparation only | Diagnostic mock exam | A gap map: domains, with weak areas as drill targets |

**Profile fields** (in the Goal section):

```markdown
type: certification
mode: prep                   # full | prep
target: AWS Solutions Architect – Associate
exam_guide: <URL and version of the official exam guide>
deadline: 2027-01-20         # exam date, if booked
done_when: three consecutive full mocks ≥ passing score + 5 points
```

**Exam modes:** `mock` (timed mock exam) and `external` (logging scores from official practice materials).

**Exam report fields:** `type: mock | external`, `format: certification`, per-domain scores, pace.

**Config keys:**

```yaml
certification:
  mock_margin: 5               # points above the official passing score
  fallback_pass: 0.80          # when the scaled score can't be mapped
  consecutive_mocks: 3
  diagnostic_tested_out_confidence: 3
```

## Hooks

### `assess.md`

- Fetch the **current official exam guide** and record its URL and version in the profile. Never rely on memory for exam content or weightings.
- Stages = the exam's official domains, weighted as the guide weights them. Nodes are created at task-statement level.
- `full` mode: run the normal placement quiz, then build a teaching roadmap from the guide.
- `prep` mode: instead of the placement quiz, run a **diagnostic mock exam** (half or full length, learner's choice) and score it per domain. Nodes answered correctly with confidence ≥ `diagnostic_tested_out_confidence` are marked `tested-out`; everything else becomes a drill target. The roadmap is a gap map, not a curriculum.
- If an exam date is set, plan backward from it (core §6, deadlines).

### `learn.md`

- `full` mode: normal teaching flow, with practice in exam format: original scenario-based multiple choice (including multiple-response questions where the exam uses them), each followed on a subset by "why are the other options wrong?". Add hands-on labs where the exam tests configuration (e.g. a network simulator for CCNA).
- `prep` mode: sessions become **targeted drills**: the weakest domain first, short re-explanations only where an answer reveals a real gap, then exam-style questions on that gap with the "why are the others wrong?" follow-up.
- All teaching is grounded in official documentation; cite sources (core §8.5).

### `review.md`

- With an exam date, compress intervals so everything is fresh on exam day.

### `exam.md`

- **`mock`**: full or half-length timed exam in the official format and domain weights. The agent records start and end times by running `date` and reports pace (time per question). No feedback until the end; then a full review of every wrong or low-confidence answer, including why each distractor is wrong. Weak domains get drill priority in the following sessions. Typical cadence: weekly at first, more often in the final two weeks.
- **`external`**: record scores from the certification provider's official practice materials as an exam report so they count toward readiness.
- **final**: the readiness check: `done_when` met (default: `consecutive_mocks` full mocks at least `mock_margin` points above the passing score, or ≥ `fallback_pass` where the scaled score can't be mapped). The final week focuses on reviewing weak items and rest, not a mock every day.

## Rules

- **Integrity.** Questions are always original. Never use or reproduce "brain dump" questions from real exams.
- **Realistic format.** Realistic scenario length, plausible distractors, and question types matching the real exam.
- **Calibration.** Agent-written mocks can differ in difficulty from the real exam, so recommend the provider's official practice materials when available and log them via `external`.
- **Freshness.** Exam guides change versions; re-check the guide when starting, and on return after a long gap (if the `returning` extension is installed).

## Evals

- `/assess` for a certification fetches the official exam guide, records its version, and uses its domains and weights.
- In `prep` mode, `/assess` starts with a diagnostic mock and builds a domain-based gap map instead of a teaching curriculum.
- Mock exams give no feedback until the end, then review every wrong or low-confidence answer.
- Generated questions are original (no reproduction of known exam dumps).

## Build notes

Build after the core's Phase 3. If a certification is the learner's first subject, build it right after Phase 3.
