---
id: js-tip-splitter
subject: js
kind: stage
stage: 1
concepts:
- js-let-const
- js-functions
- js-scope
scaffold: guided
status: done
started: 2026-11-13
finished: 2026-11-29
hints_max: 0
work: code/js/projects/js-tip-splitter/
---
## Brief
Write `splitBill(total, people, tipPercent)`, which returns what each person pays, rounded to cents.

## Acceptance criteria
- `node --test` passes
- 0 people gives a clear error, not Infinity

## Checklist
- [x] write splitBill
- [x] handle bad input
- [x] run the tests

## Work

## Log
- 2026-11-15: write splitBill, no hints
- 2026-11-29: handle bad input, no hints

## Defence
- Q: why is `total` a const? A: "it never changes once it's set" 🟢
- Q: what happens with 0 people? A: "it throws with a message instead of returning Infinity" 🟢

## Result
Done 2026-11-29: criteria met; scaffold stays guided.
