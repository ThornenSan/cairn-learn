---
id: {{subject}}-{{slug}}
subject: {{subject}}
kind: {{milestone | stage | capstone | own}}
milestone: "{{n.m, for milestone projects; delete for other kinds}}"
stage: {{n, for stage projects; delete for other kinds}}
concepts: [{{taught concept ids this project uses}}]
scaffold: {{guided | standard | open}}
status: active
started: {{YYYY-MM-DD}}
finished: null
hints_max: 0
work: {{code/<subject>/projects/<id>/ for code subjects, or null}}
---
## Brief
{{A realistic task tied to the profile's target or why: what to make, for whom, why it matters.}}

## Acceptance criteria
- {{concrete, checkable: a test that must pass, or a rubric line}}

## Checklist
- [ ] {{step; guided level only lists the steps, standard/open leave planning to the learner}}

## Work
{{Non-code subjects: the learner's work, verbatim. Code subjects: leave empty; the work is in the work folder.}}

## Log
- {{YYYY-MM-DD: what was done, hints used}}

## Defence
{{Questions on design choices and the concepts used, the learner's answers verbatim, verdicts.}}

## Result
{{Done YYYY-MM-DD: what was achieved, scaffold change (e.g. guided → standard).}}
