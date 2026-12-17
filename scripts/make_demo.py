"""Build a demo data folder with made-up learning history, for trying and testing the system.

    .venv/bin/python scripts/make_demo.py <folder> [--subject js|econ] [--today YYYY-MM-DD]

Writes one made-up subject, `js` (JavaScript, goal: build; with code exercises and a code project)
or `econ` (economics, goal: fundamentals), and simulates ~10 weeks of sessions up to
--today through the same cairn.py functions the skills use: placement, teaching, reviews with
fails and mistakes, a 12-day break, milestone results, and a finished stage project. Stage 1 is
fully passed (ready for a stage exam), stage 2 is in progress, stage 3 is untaught, and the
goal has a deadline 45 days after --today. Deterministic.
Never point it at a real data folder: it refuses a folder that already has a vault/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import random
import subprocess
import sys
from pathlib import Path

# (id suffix, milestone, depth, two (core) ideas, a detail, misconception, chance a review fails)
ECON_NODES = [
    ("scarcity", "1.1", "core", ("resources are limited while wants are not", "so every choice gives something up"),
     "applies to time as well as money", "rich societies have no scarcity", 0.05),
    ("opportunity-cost", "1.1", "core", ("the cost of a choice is the best alternative given up", "it includes time and forgone income"),
     "sunk costs are not part of it", "the cost is only the money paid", 0.25),
    ("marginal-thinking", "1.1", "working", ("decide by comparing the extra benefit and the extra cost", "past costs don't matter for the next step"),
     "averages can mislead", "decide by the average cost", 0.2),
    ("demand", "1.2", "core", ("demand is quantity wanted at each price", "price changes move along the curve; other factors shift it"),
     "normal vs inferior goods", "a price change shifts the demand curve", 0.3),
    ("supply", "1.2", "core", ("supply is quantity offered at each price", "input costs and technology shift it"),
     "short vs long run supply", "higher demand shifts the supply curve", 0.2),
    ("equilibrium", "1.2", "core", ("the price where quantity demanded equals quantity supplied", "shortages push price up, surpluses push it down"),
     "equilibrium can move when either curve shifts", "equilibrium means the fair price", 0.15),
    ("elasticity", "2.1", "core", ("how much quantity responds to a price change", "elastic when substitutes are close"),
     "total revenue test", "steep curve always means inelastic", 0.35),
    ("price-controls", "2.1", "working", ("a binding ceiling causes shortages", "a binding floor causes surpluses"),
     "rent control as an example", "a price ceiling lowers prices with no side effects", 0.25),
    ("externalities", "2.2", "core", ("costs or benefits that fall on people outside the deal", "markets overproduce harmful ones"),
     "Pigouvian taxes", "pollution is only a moral issue, not a market one", 0.3),
    ("public-goods", "2.2", "working", ("non-rival and non-excludable", "free riders mean markets underprovide them"),
     "club goods", "anything the government provides is a public good", 0.2),
    ("gdp", "3.1", "core", ("market value of final goods and services in a period", "counts final goods only, to avoid double counting"),
     "real vs nominal", "GDP measures wellbeing", 0.2),
    ("inflation", "3.1", "core", ("a general rise in prices over time", "measured by a price index such as CPI"),
     "deflation", "inflation means one product got pricier", 0.2),
]
ECON_MILESTONES = {"1.1": ("Scarcity & choice", "quiz"), "1.2": ("Markets", "teach-back"),
              "2.1": ("Elasticity", "quiz"), "2.2": ("Market failure", "teach-back"),
              "3.1": ("Measuring the economy", "quiz")}
ECON_STAGES = {1: "Foundations", 2: "Market dynamics", 3: "Macro basics"}
ECON = {
    "title": "Econ", "nodes": ECON_NODES, "milestones": ECON_MILESTONES, "stages": ECON_STAGES,
    "learner": "## Language\nen\n\n## Study time\n3 hours per week, sessions of 25 minutes\n\n## Answer modes\n"
               "Explanations by voice; short written answers\n\n## Background\nNone in economics; reads the news\n\n"
               "## What works for me\nEveryday examples first, then the rule\n",
    "goal": "type: fundamentals\ntarget: Follow economic news and explain it to friends\ndepth: fundamentals\n"
            "deadline: {deadline}\ndone_when: I pass the final explanation exam\n"
            "why: I want to understand what inflation and interest rates mean for me\ncapstone:",
    "practice": "explain-back, worked problems, case questions",
    "project_idea": "a one-page explainer using stage {n}",
    "source": "https://www.core-econ.org/",
    "placement": ("scarcity", 'Q: why is there scarcity? A: "we want more than we can make" 🟢'),
    "project": {
        "id": "news-explainer", "concepts": ("opportunity-cost", "demand", "equilibrium"), "work": None,
        "brief": "## Brief\nExplain a news story about rising coffee prices to a friend, in one page.\n\n"
                 "## Acceptance criteria\n- uses supply and demand correctly\n- names an opportunity cost\n\n",
        "steps": ("pick the story", "draft the explanation", "check it against the criteria"),
        "finish": "## Work\nBad harvests cut coffee supply, so at the old price people want more than "
                  "there is; the price rises until they match. Buying coffee now costs you the snack you skip.\n\n"
                  "## Defence\n- Q: why did the price rise? A: \"supply shifted left\" 🟢\n"
                  "- Q: what is the opportunity cost here? A: \"the snack I skip\" 🟢\n\n",
        "files": {},
    },
    "exercises": {},
}

TEST_HEAD = 'const test = require("node:test");\nconst assert = require("node:assert");\n'
JS = {
    "title": "JavaScript", "nodes": [
        ("let-const", "1.1", "core", ("let can be reassigned, const cannot", "both live only inside their block"),
         "a const object's contents can still change", "const makes an object frozen", 0.2),
        ("primitive-types", "1.1", "core", ("strings, numbers, booleans, undefined and null are primitives",
                                            "primitives are copied by value"),
         'typeof null is "object", an old bug', "arrays are a primitive type", 0.2),
        ("type-coercion", "1.1", "working", ("== converts types before comparing, === does not", "use === by default"),
         'the falsy values: 0, "", null, undefined, NaN, false', 'the string "0" is falsy', 0.3),
        ("functions", "1.2", "core", ("a function takes parameters and returns a value",
                                      "without a return it gives undefined"),
         "default parameters", "console.log returns the value it prints", 0.25),
        ("scope", "1.2", "core", ("a variable is visible in its block and the blocks inside it",
                                  "inner functions can read outer variables"),
         "an inner variable can shadow an outer one", "a variable declared in a function is visible outside it", 0.2),
        ("arrow-functions", "1.2", "working", ("a shorter way to write a function",
                                               "a one-expression body returns without the return keyword"),
         "arrows have no this of their own", "arrow and regular functions behave the same in every way", 0.2),
        ("arrays", "2.1", "core", ("an ordered list indexed from 0", "length is one more than the last index"),
         "push and pop work at the end", "the first element is at index 1", 0.15),
        ("array-methods", "2.1", "working", ("map makes a new array of the same length",
                                             "filter keeps the elements that pass a test"),
         "reduce folds an array into one value", "map changes the original array", 0.35),
        ("objects", "2.2", "core", ("an object groups values under named keys", "read a key with dot or bracket notation"),
         "brackets for a key held in a variable", "obj.key and obj[key] always mean the same", 0.3),
        ("references", "2.2", "working", ("objects and arrays are shared by reference",
                                          "assigning one to a new variable doesn't copy it"),
         "spread makes a shallow copy", "const b = a copies the object", 0.3),
        ("promises", "3.1", "core", ("a promise stands for a value that arrives later",
                                     "then runs when it resolves, catch when it fails"),
         "Promise.all waits for several", "a promise runs its then callbacks right away", 0.2),
        ("async-await", "3.1", "core", ("await pauses an async function until a promise settles",
                                        "an async function always returns a promise"),
         "try/catch handles a rejected await", "await blocks the whole program", 0.2),
    ],
    "milestones": {"1.1": ("Values & variables", "quiz"), "1.2": ("Functions", "teach-back"),
                   "2.1": ("Arrays", "quiz"), "2.2": ("Objects", "teach-back"), "3.1": ("Promises", "quiz")},
    "stages": {1: "Basics", 2: "Working with data", 3: "Async"},
    "learner": "## Language\nen\n\n## Study time\n4 hours per week, sessions of 30 minutes\n\n## Answer modes\n"
               "Code in VS Code; short answers in the chat\n\n## Background\nSpreadsheet formulas at work; "
               "half of a free online JavaScript course\n\n## What works for me\nA tiny example first, then the rule\n",
    "goal": "type: build\ntarget: Build small web tools in JavaScript\ndepth: working\n"
            "deadline: {deadline}\ndone_when: I build and explain a small to-do app on my own\n"
            "why: I want to automate the boring parts of my job, and maybe move into a developer role\ncapstone: a to-do app",
    "practice": "code exercises with tests, predict the output, explain-back",
    "project_idea": "a small script using stage {n}",
    "source": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
    "placement": ("let-const", 'Q: what is the difference between let and const? A: "you can\'t reassign a const" 🟢'),
    "project": {
        "id": "tip-splitter", "concepts": ("let-const", "functions", "scope"), "work": "code/js/projects/js-tip-splitter/",
        "brief": "## Brief\nWrite `splitBill(total, people, tipPercent)`, which returns what each person pays, "
                 "rounded to cents.\n\n## Acceptance criteria\n- `node --test` passes\n"
                 "- 0 people gives a clear error, not Infinity\n\n",
        "steps": ("write splitBill", "handle bad input", "run the tests"),
        "finish": "## Defence\n- Q: why is `total` a const? A: \"it never changes once it's set\" 🟢\n"
                  "- Q: what happens with 0 people? A: \"it throws with a message instead of returning Infinity\" 🟢\n\n",
        "files": {
            "tip-splitter.js": "function splitBill(total, people, tipPercent = 10) {\n"
                               "  if (people < 1) throw new Error(\"need at least one person\");\n"
                               "  const withTip = total * (1 + tipPercent / 100);\n"
                               "  return Math.round((withTip / people) * 100) / 100;\n}\n\nmodule.exports = { splitBill };\n",
            "tip-splitter.test.js": TEST_HEAD + 'const { splitBill } = require("./tip-splitter.js");\n\n'
                                    'test("splits with the tip", () => assert.strictEqual(splitBill(90, 3, 10), 33));\n'
                                    'test("rounds to cents", () => assert.strictEqual(splitBill(10, 3, 0), 3.33));\n'
                                    'test("0 people is an error", () => assert.throws(() => splitBill(10, 0)));\n',
        },
    },
    # concept suffix -> (exercise id, short name, how it went, files); the learner's code as they left it
    "exercises": {
        "functions": ("functions-full-name", "full name", "passed on the 2nd try", {
            "README.md": "# Full name\n\nConcept: js-functions\n\nWrite `fullName(first, last)` in `full-name.js`: "
                         "it returns the two names joined by a space, or just `first` when `last` is missing.\n\n"
                         "Run the checks: `node --test`\n",
            "full-name.js": "function fullName(first, last) {\n  if (last === undefined) return first;\n"
                            "  return first + \" \" + last;\n}\n\nmodule.exports = { fullName };\n",
            "full-name.test.js": TEST_HEAD + 'const { fullName } = require("./full-name.js");\n\n'
                                 'test("first and last", () => assert.strictEqual(fullName("Ada", "Lovelace"), "Ada Lovelace"));\n'
                                 'test("first only", () => assert.strictEqual(fullName("Ada"), "Ada"));\n',
        }),
        "array-methods": ("array-methods-prices", "prices", "passed first try", {
            "README.md": "# Prices\n\nConcept: js-array-methods\n\nIn `prices.js`, write `withTax(prices, rate)`, which "
                         "returns a new array with tax added, and `under(prices, limit)`, which keeps the prices below "
                         "`limit`. Don't change the array you're given.\n\nRun the checks: `node --test`\n",
            "prices.js": "const withTax = (prices, rate) => prices.map((p) => p * (1 + rate));\n"
                         "const under = (prices, limit) => prices.filter((p) => p < limit);\n\n"
                         "module.exports = { withTax, under };\n",
            "prices.test.js": TEST_HEAD + 'const { withTax, under } = require("./prices.js");\n\n'
                              'test("adds tax", () => assert.deepStrictEqual(withTax([100, 200], 0.5), [150, 300]));\n'
                              'test("keeps the cheap ones", () => assert.deepStrictEqual(under([5, 50, 15], 20), [5, 15]));\n'
                              'test("leaves the input alone", () => {\n  const p = [100];\n  withTax(p, 0.5);\n'
                              '  assert.deepStrictEqual(p, [100]);\n});\n',
        }),
    },
}
SPECS = {"js": JS, "econ": ECON}
SUBJECT, NODES, MILESTONES, STAGES, SPEC = "js", JS["nodes"], JS["milestones"], JS["stages"], JS


def use(subject: str) -> None:
    global SUBJECT, NODES, MILESTONES, STAGES, SPEC
    SUBJECT, SPEC = subject, SPECS[subject]
    NODES, MILESTONES, STAGES = SPEC["nodes"], SPEC["milestones"], SPEC["stages"]


def cid(suffix: str) -> str:
    return f"{SUBJECT}-{suffix}"


def write_subject(home: Path, start: dt.date, deadline: dt.date) -> None:
    from cairn_common import format_note
    (home / "vault" / "_learner.md").write_text(SPEC["learner"], encoding="utf-8")
    sdir = home / "vault" / "subjects" / SUBJECT
    for sub in ("concepts", "sessions", "projects"):
        (sdir / sub).mkdir(parents=True, exist_ok=True)
    (sdir / "_profile.md").write_text(format_note(
        {"subject": SUBJECT, "status": "active", "last_session": start, "extensions": [],
         "projects": "stage", "scaffold": "guided"},
        "## Goal\n" + SPEC["goal"].format(deadline=deadline) + "\n\n"
        f"## Practice types\n{SPEC['practice']}\n\n"
        "## Current level\nSolid: —\nShaky: —\nNot started: everything\n\n"
        f"## Next session (handoff)\nStopped at: assessment done\nStart with: [[{cid(NODES[0][0])}]]\n"), encoding="utf-8")
    lines = [f"# {SPEC['title']} roadmap", ""]
    for n, name in STAGES.items():
        lines += [f"## Stage {n}: {name}", "Exam: —", "Project idea: " + SPEC["project_idea"].format(n=n), ""]
        for m, (mname, proof) in MILESTONES.items():
            if m.startswith(f"{n}."):
                lines += [f"### Milestone {m}: {mname}", f"Proof: {proof} · Result: —"]
                lines += [f"- [ ] [[{cid(s)}]] · {d} · new" for s, mm, d, *_ in NODES if mm == m] + [""]
    lines += ["## Changelog", f"- v1 {start}: initial roadmap approved"]
    (sdir / "roadmap.md").write_text(format_note(
        {"subject": SUBJECT, "version": 1, "based_on": None}, "\n".join(lines) + "\n"), encoding="utf-8")
    for s, m, depth, core, detail, wrong, _ in NODES:
        n = m.split(".")[0]
        fm = {"id": cid(s), "subject": SUBJECT, "stage": f"{n}-{STAGES[int(n)].lower().replace(' ', '-')}",
              "milestone": f"{m}-{MILESTONES[m][0].lower().replace(' & ', '-').replace(' ', '-')}",
              "depth": depth, "status": "new", "confidence": None, "needs_review": False,
              "last_reviewed": None, "next_review": None, "pass_streak_start": None,
              "explain_back_passed": None, "fsrs": {}, "sources": [SPEC["source"]]}
        body = (f"## My explanation\n\n## Key ideas\n- (core) {core[0]}\n- (core) {core[1]}\n- {detail}\n\n"
                f"## Common misconceptions\n- {wrong}\n\n## My mistakes\n\n## Exercises\n\n## Corrections\n")
        (sdir / "concepts" / f"{cid(s)}.md").write_text(format_note(fm, body), encoding="utf-8")


def simulate(today: dt.date) -> None:
    import cairn
    from cairn_common import read_note
    rnd = random.Random(7)
    start = today - dt.timedelta(days=70)
    gap = (start + dt.timedelta(days=40), start + dt.timedelta(days=52))
    info = {cid(n[0]): n for n in NODES}
    order = [cid(n[0]) for n in NODES]
    sdir = cairn.subject_dir(SUBJECT)

    def fm(c):
        return read_note(sdir / "concepts" / f"{c}.md")[0]

    def open_mistake(c):
        body = read_note(sdir / "concepts" / f"{c}.md")[1]
        return any(info[c][5] in l and "fixed" not in l for l in cairn.bullets(cairn.get_section(body, "My mistakes")))

    def result_pending(m):
        lines = (sdir / "roadmap.md").read_text(encoding="utf-8").splitlines()
        i = next(i for i, l in enumerate(lines) if l.startswith(f"### Milestone {m}:"))
        return lines[i + 1].endswith("Result: —")

    def log(day, skill, summary, reviews, new, answers, changes, minutes=25, exercises=()):
        text = (f"## Summary\n{summary}\n\n## Reviews\n" + ("\n".join(reviews) or "none") +
                f"\n\n## New concept\n{new}\n\n## Answers\n" + ("\n".join(answers) or "none") +
                "\n\n## Exercises\n" + ("\n".join(exercises) or "none") + "\n\n## Changes\n" + ("\n".join(changes) or "none") + "\n")
        cairn.write_session_log(SUBJECT, skill, "demo", minutes, text, day)

    # assess: placement tests out the first node
    first, answer = SPEC["placement"]
    cairn.record_review(SUBJECT, cid(first), 4, start, 4, True, "assess")
    cairn.set_status(SUBJECT, cid(first), "tested-out", start)
    log(start, "assess", f"Placement done; {first.replace('-', ' ')} tested out.", [], "none",
        [answer], [f"{cid(first)} → tested-out"], 30)
    cairn.update_profile(SUBJECT, start, "assessment done", f"[[{cid(NODES[1][0])}]]")
    proj = SPEC["project"]

    project, project_sessions = None, 0
    day = start + dt.timedelta(days=2)
    while day < today:
        if gap[0] <= day < gap[1]:
            day += dt.timedelta(days=1)
            continue
        reviews, answers, changes = [], [], []
        due = [c for c in order if fm(c)["status"] != "new" and fm(c)["next_review"]
               and fm(c)["next_review"] <= day][:6]
        for c in due:
            p_fail = info[c][6]
            roll = rnd.random()
            rating = 1 if roll < p_fail else 2 if roll < p_fail + 0.15 else 3 if roll < 0.9 else 4
            conf = rnd.choice([3, 4]) if rating == 1 and rnd.random() < 0.4 else rnd.choice([2, 3, 4])
            out = cairn.record_review(SUBJECT, c, rating, day, conf, False, "learn")
            reviews.append(f"[[{c}]] → {'🔴' if rating == 1 else '🟢'} → {rating}")
            if rating == 1:
                if not open_mistake(c):
                    cairn.add_mistake(SUBJECT, c, info[c][5], info[c][3][0], conf, day)
                answers.append(f'"{info[c][5]}" 🔴 (conf {conf})')
            elif open_mistake(c):
                cairn.fix_mistake(SUBJECT, c, info[c][5], day)
            if "known_eligible=true" in out and fm(c)["status"] == "learning":
                cairn.set_status(SUBJECT, c, "known", day)
                changes.append(f"{c} → known")
        new = next((c for c in order if fm(c)["status"] == "new" and not info[c][1].startswith("3.")), None)
        teach = new and (day - start).days % 4 == 2
        if teach:
            cairn.set_status(SUBJECT, new, "learning", day)
            cairn.record_review(SUBJECT, new, 3, day, 3, True, "learn")
            cairn.save_explanation(SUBJECT, new, f"In my words: {info[new][3][0]}, {info[new][3][1]}.")
            changes.append(f"{new} → learning")
            ex = SPEC["exercises"].get(info[new][0])
            if ex:
                ex_id, name, how, files = ex
                folder = cairn.data_home() / "code" / SUBJECT / "exercises" / ex_id
                folder.mkdir(parents=True)
                for fname, text in files.items():
                    (folder / fname).write_text(text, encoding="utf-8")
                note = sdir / "concepts" / f"{new}.md"
                link = f"- [{name}](../../../../code/{SUBJECT}/exercises/{ex_id}/README.md) ({day}, {how})"
                note.write_text(note.read_text(encoding="utf-8").replace("## Exercises\n", f"## Exercises\n{link}\n", 1),
                                encoding="utf-8")
                exercises = [f"{ex_id}: {how}, no hints"]
            else:
                exercises = []
        for m, (mname, proof) in MILESTONES.items():
            nodes = [cid(n[0]) for n in NODES if n[1] == m and n[2] != "optional"]
            if result_pending(m) and all(fm(c)["status"] in ("known", "tested-out") for c in nodes):
                score = None if proof == "teach-back" else rnd.randint(80, 95)
                cairn.record_result(SUBJECT, m, day, score)
                log(day, "checkpoint", f"Milestone {m} passed by {proof}.", [], "none", [], [f"Milestone {m} passed"], 20)
        stage1 = [c for c in order if info[c][1].startswith("1.")]
        if project is None and all(fm(c)["status"] in ("known", "tested-out") for c in stage1):
            project = cid(proj["id"])
            cairn.create_project(SUBJECT, project, "stage", [cid(c) for c in proj["concepts"]],
                                 proj["brief"] + "## Checklist\n" + "".join(f"- [ ] {s}\n" for s in proj["steps"]),
                                 day, stage=1, work=proj["work"])
            if proj["work"]:
                (cairn.data_home() / proj["work"]).mkdir(parents=True, exist_ok=True)
                for fname, text in proj["files"].items():
                    (cairn.data_home() / proj["work"] / fname).write_text(text, encoding="utf-8")
        elif project and project_sessions < 2:
            project_sessions += 1
            step = proj["steps"][project_sessions - 1]
            cairn.update_project(SUBJECT, project, day, tick=step, log=f"{step}, no hints")
            if project_sessions == 2:
                cairn.update_project(SUBJECT, project, day, tick=proj["steps"][2])
                cairn.finish_project(SUBJECT, project, proj["finish"] +
                                     f"## Result\nDone {day}: criteria met; scaffold stays guided.\n", day)
        if reviews or teach:
            log(day, "learn" if teach else "review", f"{len(reviews)} review" + "s" * (len(reviews) != 1) + (f"; taught [[{new}]]" if teach else ""),
                reviews, f"[[{new}]]" if teach else "none", answers, changes, exercises=exercises if teach else ())
            nxt = next((c for c in order if fm(c)["status"] == "new"), None)
            cairn.update_profile(SUBJECT, day, f"after {'[[' + new + ']]' if teach else 'reviews'}",
                                 f"[[{nxt}]]" if nxt else "reviews")
        day += dt.timedelta(days=2)

    solid = [c for c in order if fm(c)["status"] in ("known", "tested-out")]
    cairn.update_profile(SUBJECT, day - dt.timedelta(days=2), current_level=(
        f"Solid: {', '.join(solid) or '—'}\nShaky: {', '.join(c for c in order if fm(c)['status'] == 'learning') or '—'}\n"
        f"Not started: {', '.join(c for c in order if fm(c)['status'] == 'new') or '—'}"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--subject", choices=sorted(SPECS), default="js")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    a = ap.parse_args()
    use(a.subject)
    home = a.folder.expanduser().resolve()
    if (home / "vault").exists():
        print(f"ERROR: {home} already has a vault/; pick an empty folder", file=sys.stderr)
        return 1
    os.environ["CAIRN_HOME"] = str(home)
    sys.path.insert(0, str(Path(__file__).parent))
    import cairn
    cairn.init()
    write_subject(home, a.today - dt.timedelta(days=70), a.today + dt.timedelta(days=45))
    simulate(a.today)
    for script in ("render_roadmap.py", "dashboard.py"):  # the end of every wrap-up
        args = [SUBJECT] if script == "render_roadmap.py" else []
        subprocess.run([sys.executable, str(Path(__file__).parent / script), *args], check=True,
                       stdout=subprocess.DEVNULL)
    print(f"demo data in {home}; use it with CAIRN_HOME={home}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
