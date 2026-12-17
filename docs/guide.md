# Using Cairn Learn

[日本語](guide.ja.md) · [Back to the README](../README.md)

- [Starting a subject](#starting-a-subject)
- [A study session](#a-study-session)
- [What you can say](#what-you-can-say)
- [Milestones, projects and exams](#milestones-projects-and-exams)
- [Learning to program](#learning-to-program)
- [The dashboard](#the-dashboard)
- [From your phone](#from-your-phone)
- [Breaks, deadlines and changes of plan](#breaks-deadlines-and-changes-of-plan)
- [Your language](#your-language)
- [Your data and backups](#your-data-and-backups)
- [Settings](#settings)
- [Troubleshooting](#troubleshooting)

## Starting a subject

Start your agent in your learning folder and say what you want to learn, such as "I want to learn JavaScript" or "teach me basic statistics". The coach then:

1. **Asks about you, one question at a time:** your goal, how much time you have, whether there's a deadline, and what you already know.
2. **Tells you what it can check.** Cairn is honest about its limits:
   - **Checked here:** most subjects, from code to economics.
   - **Shown elsewhere:** skills Cairn can't see or hear, like playing an instrument or speaking a language. You practise away from the screen and tell the coach how it went.
   - **Needs a real teacher:** high-stakes areas like medicine or law. Cairn gives you background, not a qualification.
3. **Runs a short placement quiz**, so you don't relearn what you already know.
4. **Proposes a roadmap:** stages, then milestones, then concepts. Nothing is saved until you approve it, and you can ask for changes first.

## A study session

Say "learn <subject>", or "what should I do today?" and accept the suggestion. A session takes 20 to 45 minutes:

1. **Warm-up:** a few reviews of what's due.
2. **One new concept**, taught at your level, with examples first for beginners.
3. **Practice:** you always make something: code, a worked problem, a short analysis, a translation. Every open answer gets one follow-up question.
4. **Explain it back** in your own words. Your explanation is saved in the concept's note, word for word.
5. **A mixed quiz** of today's concept and older ones.
6. **Wrap-up:** what moved, your best moment, an optional short read, and a question to start with next time.

Say "wrap up" at any point to stop early. Everything so far is saved. Start a fresh agent session for each study session; the handoff in your files tells the coach where you stopped.

**Already know it?** Say so. The coach checks with a few hard questions and lets you skip ahead.

## What you can say

You don't need to remember any of these. Plain requests work, in any language.

| Say | What happens |
| --- | --- |
| "What should I do today?" / "I have 20 minutes" | One suggestion with the reason, and up to two alternatives |
| "I want to learn …" | Starts a new subject |
| "learn js" | A study session |
| "review" / "review js" | Only what's due, no new material |
| "quiz me on closures" / "refresh milestone 1.2" | A quiz or refresher on one topic |
| "project js" | Starts, continues or finishes a project |
| "checkpoint js" | Proves a finished milestone |
| "let me test out of milestone 1.2" | Skips a milestone you already know, if you pass its proof |
| "exam js" | A stage exam, or the final exam |
| "How am I doing?" | Your progress in the chat |
| "Open my dashboard" | Opens the dashboard |
| "change my roadmap" / "my goal changed" | Proposes changes for you to approve |
| "pause rust until March" / "archive econ" | Pauses or archives a subject |
| "wrap up" | Ends the session and saves |

## Milestones, projects and exams

- **Milestones** group a few concepts. When all of them are known, you prove the milestone in one of four ways:

  - a quiz
  - a teach-back, where you explain it as if to a beginner
  - a project
  - practice you show outside Cairn

  Passing marks the milestone as passed on your roadmap, with the date.
- **Projects** combine what you've learned into something real: a small tool, a case report, a letter. You build it; the coach checks it the way a real user would, and asks "why this way?". Help starts guided and fades as you get better. Each project ends with a short defence of your choices.
- **Exams** check a whole stage, with a few questions from earlier stages, or the whole subject in a final exam. You get a written report with what to work on.

## Learning to program

**Write code in your editor.** Learning an editor is part of learning to program, and it catches typos as you type. Any editor works; we suggest [VS Code](https://code.visualstudio.com/). A setup that works well:

1. Open `~/CairnLearn` in VS Code (File → Open Folder).
2. Open the built-in terminal (Terminal → New Terminal) and start your agent there.
3. Your code and your coach now sit side by side.

**Exercises** live in `code/<subject>/exercises/<exercise>/`:

- a `README.md` with the task, the concepts it practises, and how to run the checks
- starter code to edit
- tests, such as `node --test` for JavaScript or `pytest` for Python

Write your solution, then say "done". The coach saves your attempt, shows what you changed since the last try, runs the tests and reviews your code. Failing tests come back as "expected this, got that", never as the fix. The coach never writes the solution for you; it gives hints.

**Short code in the chat.** For a one-line fix or a small function (up to about 10 lines), you can type it straight into the chat; press Shift+Enter for a new line. The coach shows the task and what the tests check, saves your code word for word, and runs the tests. Ask "show my code" or "show the tests" at any time. For anything longer, the coach suggests the editor.

**Projects** are real folders of code in `code/<subject>/projects/`, built in your editor. Away from your computer, you can still plan the next step, review what you built, or do the defence.

**AI completions are off in the learning folder.** Gray suggestions in the editor would write the exercises for you. `~/CairnLearn/.vscode/settings.json` turns off inline suggestions and Copilot there. They stay on in your other projects. In another editor, turn its AI completions off for this folder yourself.

## The dashboard

The dashboard is `~/CairnLearn/vault/dashboard.html`, a page that works offline in any browser. It's rebuilt at the end of every session and never opens by itself. Open it once and bookmark it, or keep it as a pinned tab: the bookmark always shows your latest progress. You can also click the link at the end of each session, or say "open my dashboard".

- **Overview:**
  - your trail through the roadmap (click a stage to see its milestones)
  - your study calendar and streak
  - upcoming reviews and what to do next
  - your week compared with the last
  - how sure you were compared with how right you were
  - the mistakes to watch
- **Roadmap:** every concept, with search and filters. Click one to read its whole note in a side panel: the schedule, key ideas, your explanation, your mistakes and your exercises.
- **Projects:** your current project and every project on your path.

**Opening notes and exercises.** "Open note" and the exercise links open the file in VS Code when you use the dashboard in a normal browser like Chrome or Safari. VS Code's own built-in browser can't follow these links. There, click the path shown under the link to select it, copy it, press Cmd+P (Ctrl+P on Windows) in VS Code, and paste.

**Obsidian instead of VS Code:** open `~/CairnLearn/vault/` as an Obsidian vault, and set `dashboard: {editor: obsidian}` in your [settings](#settings).

The language switch at the top right shows the dashboard in English or Japanese. It starts in the language you study in.

## From your phone

Some agents let you continue a session on your computer from your phone; Claude Code calls this Remote Control. Every skill works there, since it's the same session on your computer. Two things change:

- The dashboard is a file on your computer, so the phone can't open it. Ask "How am I doing?" instead; you get the same picture in the chat.
- Code is best written in your editor. From the phone, keep to short answers, reviews, quizzes, planning, and project defences.

## Breaks, deadlines and changes of plan

- **Coming back after a break:** after about four weeks away, the coach starts with a short welcome-back check to see what stuck, then plans a gentle re-entry.
- **Pausing:** "pause rust until March" keeps the subject out of your reviews until then.
- **Deadlines:** if your goal has a deadline, the last week has no new material, only reviews, so everything gets one last look.
- **Changing course:** "change my roadmap" or "my goal changed". The coach proposes the change and saves it only when you approve. Passed milestones and their results are never removed.

## Your language

When you start, Cairn asks which language to teach in, or confirms the one you're writing in. English and Japanese are fully supported, including the dashboard; other languages work too. Technical terms get the English word the first time they appear, like クロージャ (closure). To switch later, say "teach me in Japanese from now on". Notes already written stay in their language.

## Your data and backups

Everything lives in `~/CairnLearn`:

- `vault/` holds your notes: a folder per subject with the roadmap, your profile, a note per concept, session logs and projects. It's plain Markdown, and it works as an Obsidian vault too.
- `code/` holds your exercises and projects.
- `config.yaml` holds your settings, if you make one.

See [examples](../examples/) for what these files look like.

- **Backup (optional):** run `git init` in `~/CairnLearn`. From then on, every session ends with a commit, plus a push if you've added a remote. Use a **private** repo. Cairn never creates repos or remotes for you, and a failed push only warns you.
- **Privacy:** your conversations are handled by the AI provider your agent uses, like any other use of that agent. Your files stay on your computer unless you push them somewhere.
- **Don't fork this repo to store your data.** Forks of public repos are public.

## Settings

The defaults are in [`config.default.yaml`](../config.default.yaml). To change one, create `~/CairnLearn/config.yaml` with only the keys you want to change. For example:

```yaml
session:
  default_minutes: 20
review:
  cap_per_session: 10
dashboard:
  editor: obsidian
```

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `claude: command not found` | Open a new terminal after installing. |
| `cairn` is missing or not connected in `/mcp` | Check that `uv --version` works, then quit and restart Claude Code in `~/CairnLearn`. |
| You're asked "Allow?" at every step | Start your agent in `~/CairnLearn` and answer Yes to trusting the folder. Set up before version 0.9.3? Say "run cairn init" once. |
| Gray answer suggestions appear as you type | Start Claude Code in `~/CairnLearn`, where they're turned off. Elsewhere, turn off **Prompt suggestions** in `/config`. |
| "Plugin updated" appears | Type `/reload-plugins`. |
| The dashboard is in the wrong language | Use the switch at the top right. Your browser remembers the choice. |
| "Open note" does nothing in VS Code's built-in browser | Click the path under the link, copy it, press Cmd+P in VS Code and paste. Or open the dashboard in Chrome or Safari. |
| The coach talks in the wrong language | Say "teach me in Japanese from now on" (or whichever language you want). |
| Codex asks before every write | Start it with `codex --add-dir ~/CairnLearn`. |
