# Progress Dashboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A script that turns the vault's Markdown into one self-contained, interactive `vault/dashboard.html`, rebuilt and linked at every skill wrap-up.

**Architecture:** `scripts/dashboard.py` reads every active subject (profile, roadmap, concept frontmatter, "My mistakes", session filenames) into one JSON object, and injects it into `templates/dashboard.html` (vanilla HTML/CSS/JS, started from the approved mockup). Skills run it after `validate.py` and pass `--open` when something moved.

**Tech Stack:** Python 3.11 stdlib + PyYAML (existing), pytest; vanilla HTML/CSS/JS, no CDN.

**Spec:** `docs/superpowers/specs/2026-12-01-dashboard-design.md` (visual baseline: `docs/superpowers/specs/2026-12-01-dashboard-mockup.html`)

## Global Constraints

- No new dependencies. Reuse `cairn_common.py` (`read_note`, `subjects_dir`, `load_config`, `today`, `parse_date`, `repo_root`, `fail`), `due.py` (`due_items`, `subject_status`) and `render_roadmap.py` (`NODE_RE`).
- Output path: `vault/dashboard.html`. Nothing reads it back.
- No external requests from the page: no CDN scripts, fonts or images.
- Tests and fixtures use made-up data only (the existing `rust` fixture vault in `scripts/tests/conftest.py`). Never copy anything from `vault/` or `code/` into tracked files.
- Every number on the page must come from the vault. No points, badges or invented metrics.
- Subject-agnostic: no JavaScript- or coding-specific wording anywhere in the page or script.
- Skip subjects whose `_profile.md` `status` is not `active` (same as `due.py --all`).
- Page follows OS light/dark (`prefers-color-scheme`), and works at phone width.
- Status colors: known/tested-out green, learning amber, new grey, `needs_review: true` red.
- Config key: `dashboard.editor`: `obsidian` (default) or `vscode`.

## Review Focus

1. **Vault text with HTML in it** (a mistake line like ``"`<div>` is inline"`` or containing `</script>`): it must show as literal text and never break the page. → `test_render_escapes_script_close` (Task 2) and the template's escaping rule (Task 3).
2. **A subject straight after `assess`** (all nodes `new`, one session, no "My mistakes" anywhere): page renders, streak counts that one day, no division by zero in progress bars. → `test_subject_with_no_mistakes_and_all_new` (Task 2), bar math guard (Task 3).
3. **A roadmap node whose concept note is missing or has broken frontmatter**: `WARN` on stderr, node shown as `new`, page still written. → `test_missing_concept_note_warns_and_counts_as_new` (Task 2).
4. **A vault path with spaces or non-ASCII characters**: editor links still open the note. → `test_note_link_encodes_path` (Task 2).
5. **No active subjects at all** (fresh `init.sh`, or everything paused): page written with an empty-state message, exit 0. → `test_no_active_subjects_writes_empty_page` (Task 2), empty state (Task 3).

---

### Task 1: Vault parsers

Pure functions over text and dates; no file writing.

**Files:**
- Create: `scripts/dashboard.py`
- Test: `scripts/tests/test_dashboard.py`

**Interfaces:**
- Produces (all in `scripts/dashboard.py`):
  - `parse_roadmap(text: str) -> list[dict]` → `[{"n": int, "title": str, "milestones": [{"id": str, "title": str, "proof": str, "result": str, "nodes": [{"id": str, "depth": str}]}]}]`, in file order. Stage heading `^## Stage (\d+): (.+)$`; milestone heading `^### Milestone ([\d.]+): (.+)$`; proof line `^Proof: (.+?) · Result: (.+)$`; node lines via `render_roadmap.NODE_RE` (`id`, `depth` groups, depth stripped). Lines outside a stage (e.g. `## Changelog`) are ignored.
  - `parse_mistakes(body: str) -> tuple[list[str], int]` → (open lines, newest first by their leading `YYYY-MM-DD`, without the `- ` prefix; count of lines containing `· fixed`). Reads only the `## My mistakes` section, up to the next `## ` heading. No section → `([], 0)`.
  - `profile_fields(body: str) -> dict` → `{"goal": str, "start_with": str}` from the `target:` line under `## Goal` and the `Start with:` line under `## Next session (handoff)`; missing → `""`. Strip a trailing `# comment` from `target:`.
  - `session_days(subject_dirs: list[Path]) -> dict[dt.date, int]` → sessions per day, from filenames matching `^(\d{4}-\d{2}-\d{2})-.+\.md$` in each `<subject>/sessions/`. A missing `sessions/` dir counts as none.
  - `streaks(days: dict[dt.date, int], day: dt.date) -> tuple[int, int]` → (current, longest). Current = run of consecutive days with sessions ending at `day`, or at `day - 1` if `day` has none; else 0.

- [ ] **Step 1: Write the failing tests**

```python
from dashboard import parse_roadmap, parse_mistakes, profile_fields, session_days, streaks

def test_parse_roadmap_stages_milestones_nodes(vault):
    stages = parse_roadmap(vault.roadmap.read_text())
    assert [s["n"] for s in stages] == [1]
    m1, m2 = stages[0]["milestones"]
    assert (m1["id"], m1["title"], m1["proof"], m1["result"]) == ("1.1", "Basics", "quiz", "—")
    assert m1["nodes"] == [{"id": "rust-variables", "depth": "core"},
                           {"id": "rust-ownership", "depth": "core"}]
    assert m2["nodes"] == [{"id": "rust-macros", "depth": "optional"}]   # trailing "· resource: …" ignored

def test_parse_roadmap_keeps_passed_result():
    text = "## Stage 1: A\n### Milestone 1.1: B\nProof: quiz · Result: passed 2026-11-02 (90%)\n"
    assert parse_roadmap(text)[0]["milestones"][0]["result"] == "passed 2026-11-02 (90%)"

def test_parse_mistakes_open_newest_first_and_fixed_count():
    body = ("## My mistakes\n"
            "- 2026-10-01: old open\n"
            "- 2026-10-05: was wrong · fixed 2026-10-09\n"
            "- 2026-10-07: newer open\n"
            "\n## Exercises\n- 2026-10-08: not a mistake\n")
    assert parse_mistakes(body) == (["2026-10-07: newer open", "2026-10-01: old open"], 1)

def test_parse_mistakes_without_section():
    assert parse_mistakes("## Key ideas\n- x\n") == ([], 0)

def test_profile_fields(vault):
    body = (vault.subject / "_profile.md").read_text()
    assert profile_fields(body) == {"goal": "Build CLI tools in Rust",
                                    "start_with": "probe ownership intuitions"}

def test_session_days_counts_per_day(vault):
    s = vault.subject / "sessions"
    (s / "2026-10-13-learn.md").write_text("x")
    (s / "notes.md").write_text("x")                       # not a session log
    assert session_days([vault.subject]) == {dt.date(2026, 10, 13): 2}

def test_streaks():
    d = dt.date
    days = {d(2026, 10, 1): 1, d(2026, 10, 2): 1, d(2026, 10, 3): 2, d(2026, 10, 9): 1, d(2026, 10, 10): 1}
    assert streaks(days, d(2026, 10, 10)) == (2, 3)        # ends today
    assert streaks(days, d(2026, 10, 11)) == (2, 3)        # ends yesterday
    assert streaks(days, d(2026, 10, 12)) == (0, 3)        # broken
    assert streaks({}, d(2026, 10, 12)) == (0, 0)
```

```python
def test_session_days_without_sessions_dir(tmp_path):
    assert session_days([tmp_path]) == {}
```

(`test_dashboard.py` starts with `import datetime as dt`, `from pathlib import Path`, `import pytest`; `pytest.ini` already puts `scripts/` on `pythonpath`, so `from dashboard import …` works.)

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest scripts/tests/test_dashboard.py -v`
Expected: FAIL (`ModuleNotFoundError: dashboard` or import error)

- [ ] **Step 3: Implement the five functions in `scripts/dashboard.py`** with the module docstring (usage line `dashboard.py [--open] [--date YYYY-MM-DD]`), matching the style of `due.py`.

- [ ] **Step 4: Run to verify they pass**

Run: `.venv/bin/pytest scripts/tests/test_dashboard.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/dashboard.py scripts/tests/test_dashboard.py
git commit -m "feat(dashboard): parse roadmap, mistakes, profile and session logs"
```

---

### Task 2: Build the data, write the page, CLI

**Files:**
- Modify: `scripts/dashboard.py`
- Modify: `config.default.yaml` (append `dashboard:\n  editor: obsidian        # obsidian | vscode: where concept links open`)
- Create: `templates/dashboard.html` — **minimal stub for now**: a valid page containing the placeholder line `/*CAIRN_DATA*/` inside a `<script>`. Task 3 replaces the body.
- Test: `scripts/tests/test_dashboard.py`

**Interfaces:**
- Consumes: Task 1 functions; `due.due_items`, `due.subject_status`; `cairn_common` helpers.
- Produces:
  - `note_link(path: Path, editor: str) -> str` — `obsidian` → `"obsidian://open?path=" + urllib.parse.quote(str(path), safe="")`; `vscode` → `"vscode://file" + urllib.parse.quote(str(path))` (path is absolute, so it starts with `/`). Any other value → `ValueError`.
  - `subject_data(subject_dir: Path, day: dt.date, editor: str) -> dict` →
    `{"id", "goal", "start_with", "due_today": int, "here": int | None, "stages": [...], "mistakes_open": [{"concept": str, "text": str}] (max 6, newest first across concepts), "mistakes_fixed": int, "started": int, "total": int, "forecast": [{"date": iso, "count": int}] (7 entries: day+1 … day+7)}`.
    Each stage = `parse_roadmap` output with every node extended by `"status": str, "needs_review": bool, "link": str`, and every milestone by `"ready": bool`.
    - node status from concept frontmatter; missing/unreadable note → `WARN <path>: …` on stderr, `status: "new"`, `needs_review: false`.
    - `ready` = milestone has ≥1 non-optional node, all non-optional nodes `known`/`tested-out`, and `result == "—"`.
    - `here` = stage `n` of the first node in roadmap order with depth `core` and status `new`; none → `None`.
    - `started` = nodes with status ≠ `new`; `total` = all nodes.
    - `due_today` = `len(due_items(subject_dir, day))`.
  - `vault_data(day: dt.date, editor: str) -> dict` → `{"generated": day.isoformat(), "effort": {"days": {iso: count}, "streak": int, "longest": int, "sessions": int, "mistakes_fixed": int, "started": int, "total": int}, "subjects": [subject_data, …]}`. Active subjects only, sorted by id; effort sums over them.
  - `render(data: dict, template: str) -> str` — replaces `/*CAIRN_DATA*/` with `const DATA = <json>;`, where the JSON has every `<` replaced by `\u003c` (so vault text can never close the `<script>`). Template without the placeholder → `ValueError`.
  - CLI `main()`: `--open`, `--date`; editor from `load_config()["dashboard"]["editor"]` (invalid → `fail(...)`); writes `repo_root()/"vault"/"dashboard.html"`; prints the file's `as_uri()`; with `--open` calls `webbrowser.open(uri)` and on `False`/exception prints `WARN could not open a browser` to stderr. Exit 0.

- [ ] **Step 1: Write the failing tests**

```python
D = dt.date(2026, 10, 20)

def test_subject_data_statuses_ready_here_and_counts(vault):
    vault.write_concept("rust-ownership", status="known")
    s = subject_data(vault.subject, D, "obsidian")
    m11 = s["stages"][0]["milestones"][0]
    assert [n["status"] for n in m11["nodes"]] == ["tested-out", "known"]
    assert m11["ready"] is True
    assert s["stages"][0]["milestones"][1]["ready"] is False      # only optional nodes
    assert s["here"] is None                                      # no core node is new
    assert (s["started"], s["total"]) == (2, 3)
    assert s["goal"] == "Build CLI tools in Rust"

def test_ready_is_false_once_passed(vault):
    vault.write_concept("rust-ownership", status="known")
    vault.roadmap.write_text(vault.roadmap.read_text().replace(
        "Proof: quiz · Result: —", "Proof: quiz · Result: passed 2026-10-19 (90%)", 1))
    assert subject_data(vault.subject, D, "obsidian")["stages"][0]["milestones"][0]["ready"] is False

def test_forecast_and_due_today(vault):
    vault.write_concept("rust-ownership", status="learning", next_review=D)
    vault.write_concept("rust-variables", status="tested-out", next_review=D + dt.timedelta(days=2))
    s = subject_data(vault.subject, D, "obsidian")
    assert s["due_today"] == 1
    assert [f["count"] for f in s["forecast"]] == [0, 1, 0, 0, 0, 0, 0]
    assert s["forecast"][0]["date"] == "2026-10-21"

def test_mistakes_open_across_concepts_capped(vault):
    lines = "".join(f"- 2026-10-{i:02d}: m{i}\n" for i in range(1, 9))
    p = vault.concept("rust-ownership")
    p.write_text(p.read_text().replace("## Exercises", "## My mistakes\n" + lines + "\n## Exercises"))
    s = subject_data(vault.subject, D, "obsidian")
    assert len(s["mistakes_open"]) == 6
    assert s["mistakes_open"][0] == {"concept": "rust-ownership", "text": "2026-10-08: m8"}

def test_subject_with_no_mistakes_and_all_new(vault):
    for cid in ("rust-variables", "rust-ownership"):
        vault.write_concept(cid)
    s = subject_data(vault.subject, D, "obsidian")
    assert (s["mistakes_open"], s["mistakes_fixed"], s["started"], s["here"]) == ([], 0, 0, 1)

def test_missing_concept_note_warns_and_counts_as_new(vault, capsys):
    vault.concept("rust-ownership").unlink()
    s = subject_data(vault.subject, D, "obsidian")
    assert s["stages"][0]["milestones"][0]["nodes"][1]["status"] == "new"
    assert "WARN" in capsys.readouterr().err

def test_note_link_encodes_path():
    p = Path("/Users/a b/vault/ü.md")
    assert note_link(p, "obsidian") == "obsidian://open?path=%2FUsers%2Fa%20b%2Fvault%2F%C3%BC.md"
    assert note_link(p, "vscode") == "vscode://file/Users/a%20b/vault/%C3%BC.md"
    with pytest.raises(ValueError):
        note_link(p, "emacs")

def test_render_escapes_script_close():
    out = render({"x": "</script><b>"}, "<script>/*CAIRN_DATA*/</script>")
    assert "</script><b>" not in out and out.count("</script>") == 1
    assert "\\u003c/script>" in out

def test_cli_writes_page_and_prints_uri(vault):
    r = vault.run("dashboard.py", "--date", D.isoformat())
    assert r.returncode == 0, r.stderr
    page = vault.root / "vault" / "dashboard.html"
    assert r.stdout.strip() == page.as_uri()
    html = page.read_text()
    assert "const DATA = " in html and "/*CAIRN_DATA*/" not in html

def test_no_active_subjects_writes_empty_page(vault):
    prof = vault.subject / "_profile.md"
    prof.write_text(prof.read_text().replace("status: active", "status: paused"))
    r = vault.run("dashboard.py", "--date", D.isoformat())
    assert r.returncode == 0, r.stderr
    assert '"subjects": []' in (vault.root / "vault" / "dashboard.html").read_text()
```

`vault.run` copies only `config.default.yaml` into the temp root; the script must find the template via the real repo, not `repo_root()` — read it from `Path(__file__).resolve().parent.parent / "templates" / "dashboard.html"`.

- [ ] **Step 2: Run to verify they fail**

Run: `.venv/bin/pytest scripts/tests/test_dashboard.py -v`
Expected: the new tests FAIL (names not defined)

- [ ] **Step 3: Implement** `note_link`, `subject_data`, `vault_data`, `render`, `main`; add the config key; add the stub template.

- [ ] **Step 4: Run the whole suite**

Run: `.venv/bin/pytest`
Expected: all pass (76 existing + new)

- [ ] **Step 5: Commit**

```bash
git add scripts/dashboard.py scripts/tests/test_dashboard.py config.default.yaml templates/dashboard.html
git commit -m "feat(dashboard): build vault data and write dashboard.html"
```

---

### Task 3: The page

**Files:**
- Modify: `templates/dashboard.html` (replace the stub)
- Test: `scripts/tests/test_dashboard.py` (one smoke test)

**Interfaces:**
- Consumes: the `DATA` shape from Task 2 (`vault_data` output), exactly.

Start from `docs/superpowers/specs/2026-12-01-dashboard-mockup.html`: keep its CSS tokens, panels and interactions, and replace its hard-coded data with `DATA`. Required behavior:

- **Layout, top to bottom:** effort row (vault-wide: tiles 🔥 streak / sessions / mistakes fixed for good / concepts started `started / total`, plus the study calendar heatmap from `effort.days` covering the last 10 weeks ending at `generated`, with "N study days · longest streak N days"); subject tabs (only when `subjects.length >= 2`); then for the selected subject: header (subject id, goal), "Next up" (`start_with` verbatim, "N due for review" or "nothing due for review", and the phrase *what should I do today?* as the way to start), "The trail", "Watch out for" (`mistakes_open`: text plus concept chip), "Reviews this week" (`forecast` bars labelled with weekday).
- **Trail:** one stone per node, stacked per stage; stone width by depth (core 34px, working 28px, optional 22px, deterministic); color by status, red when `needs_review`. "you are here" on stage `here` (none when `null`). Click a stage → its milestones: title, `known · learning · to go` counts, progress bar, proof line (`Proof: <proof> · <result>`, or "ready for checkpoint" when `ready`), and concept chips linking to `node.link`. Default selected stage: `here`, else the last stage with any non-`new` node, else 1.
- **Escaping:** every vault string goes into the DOM via `textContent` or an `esc()` helper that escapes `& < > " '`; never raw `innerHTML` interpolation of vault text. Concept ids are shown with the subject prefix removed and `-` → space.
- **Guards:** progress bar widths use `n ? x / n : 0`; empty `subjects` shows "No active subjects yet. Start one with: assess me on <subject>"; empty mistakes shows "Nothing open. Nice."
- **Footer:** "Updated <generated> · rebuilt after each session".
- Subject tab choice is remembered in `localStorage` inside `try/catch` (page works without it).

- [ ] **Step 1: Write the failing smoke test**

```python
def test_template_has_placeholder_and_no_external_urls():
    tpl = (Path(__file__).resolve().parents[2] / "templates" / "dashboard.html").read_text()
    assert tpl.count("/*CAIRN_DATA*/") == 1
    assert "http://" not in tpl and "https://" not in tpl
    assert "Microeconomics" not in tpl and "econ-" not in tpl     # no mockup data left
```

- [ ] **Step 2: Run to verify it fails or passes for the wrong reason**

Run: `.venv/bin/pytest scripts/tests/test_dashboard.py::test_template_has_placeholder_and_no_external_urls -v`
Expected: PASS on the stub — then replace the stub; it must still PASS afterwards.

- [ ] **Step 3: Write the template**

- [ ] **Step 4: Check it renders with real-shaped data**

Run: `.venv/bin/pytest` → all pass. Then build against the fixture vault and open it:
`CAIRN_ROOT=<tmp fixture copy> .venv/bin/python scripts/dashboard.py --open`, and against the learner's own vault: `.venv/bin/python scripts/dashboard.py --open`.
Expected in the browser: no console errors; tabs hidden with one subject; clicking a stage swaps milestones; a concept chip opens the note in the configured editor; light and dark both readable; at 375px wide, no horizontal page scroll. Add a temporary mistake line containing `</script><b>x</b>` to a fixture concept and confirm it shows as literal text.

- [ ] **Step 5: Commit**

```bash
git add templates/dashboard.html scripts/tests/test_dashboard.py
git commit -m "feat(dashboard): interactive page template"
```

---

### Task 4: Wiring and docs

**Files:**
- Modify: `skills/learn/SKILL.md` (wrap-up steps 6 and 8), `skills/review/SKILL.md` (steps 6–7), `skills/checkpoint/SKILL.md` (step 6 and its closing step), `skills/assess/SKILL.md` (the render/validate step)
- Modify: `skills/learn/style.md` ("What moved" shape)
- Modify: `AGENTS.md` (conventions "After any change…" line; open-ended start paragraph)
- Modify: `templates/vault.gitignore` (add `dashboard.html`)
- Modify: `scripts/init.sh` (closing message)
- Modify: `README.md` (Quickstart paragraph; status line mentions the dashboard)
- Modify: `docs/design.md` (§14 Phase 4 entry and the §13 script table: add `dashboard.py`, point to the spec)

Exact rules to write (wording is the builder's; the rule is fixed):
- In every wrap-up, after `validate.py` prints `OK`: run `.venv/bin/python scripts/dashboard.py`, adding `--open` if this session changed any concept's `status` or wrote a milestone `Result:` line; `assess` always passes `--open`.
- The closing message ends with `📊 Your dashboard: <the file:// URL the script printed>`, directly after "What moved" (add this line to the "What moved" shape in `style.md`).
- AGENTS.md open-ended start: also run `scripts/dashboard.py` (no `--open`) and end the suggestion with the same dashboard line.
- AGENTS.md conventions: "After any change to vault files, run `render_roadmap.py <subject>`, then `validate.py <subject>`, then `dashboard.py`."
- `init.sh`: one line, e.g. "Your progress dashboard appears at vault/dashboard.html after your first session."
- README: one line on where the dashboard is and that it opens itself after sessions with progress; existing vaults with their own git repo should add `dashboard.html` to `vault/.gitignore`.

- [ ] **Step 1: Make the edits**

- [ ] **Step 2: Verify**

Run: `grep -n "dashboard.py" AGENTS.md skills/*/SKILL.md scripts/init.sh README.md docs/design.md` → each listed file has a hit (init.sh/README mention `dashboard`).
Run: `grep -n "Your dashboard" skills/learn/style.md` → one hit.
Run: `.venv/bin/pytest` → all pass. Run: `.venv/bin/python scripts/validate.py` → `OK`.

- [ ] **Step 3: Commit**

```bash
git add skills AGENTS.md templates/vault.gitignore scripts/init.sh README.md docs/design.md
git commit -m "feat(dashboard): rebuild and link the dashboard at every wrap-up"
```
