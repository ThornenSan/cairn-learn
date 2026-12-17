# Example: a made-up JavaScript learner

A few files from a learner's data folder, so you can see what Cairn writes before you start. The
learner and their history are made up: `scripts/make_demo.py` simulated ten weeks of sessions
through the same code the skills use. The folders match a real data folder (`~/CairnLearn`).

| File | What it is |
|---|---|
| [`vault/subjects/js/roadmap.md`](vault/subjects/js/roadmap.md) | The roadmap: stages, milestones with their proof and result, and each concept's status |
| [`vault/subjects/js/_profile.md`](vault/subjects/js/_profile.md) | The goal, the current level, and the handoff to the next session |
| [`vault/subjects/js/concepts/js-array-methods.md`](vault/subjects/js/concepts/js-array-methods.md) | One concept note: the learner's own explanation, key ideas, a mistake they fixed, their exercise, and the review schedule |
| [`code/js/exercises/array-methods-prices/`](code/js/exercises/array-methods-prices/) | That exercise: the task, the learner's code, and the checks (`node --test`) |
| [`vault/subjects/js/sessions/2026-11-03-learn.md`](vault/subjects/js/sessions/2026-11-03-learn.md) | The session log from the day it was taught |
| [`vault/subjects/js/projects/js-tip-splitter.md`](vault/subjects/js/projects/js-tip-splitter.md) | A finished stage project, with its defence |

To get the whole made-up folder, with its dashboard (`--subject econ` gives a non-coding one):

```sh
.venv/bin/python scripts/make_demo.py /tmp/cairn-demo --today 2026-12-17
CAIRN_HOME=/tmp/cairn-demo .venv/bin/python scripts/dashboard.py --open
```

A real learner's notes read less uniformly: the "My explanation" sections are in their own words.
