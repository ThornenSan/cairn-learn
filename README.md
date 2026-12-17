# Cairn Learn

[日本語](README.ja.md)

**An AI coach for any subject, kept in plain Markdown files you own.**

Tell your AI agent what you want to learn. Cairn turns it into a coach: it finds out what you already know, builds a roadmap with you, and teaches in short sessions, mostly by asking you questions. It checks your answers, remembers your mistakes, and brings each idea back just before you'd forget it. Everything it knows about you is a folder of notes on your own computer.

A cairn is a stack of stones that marks a trail. Each idea you learn adds a stone.

![The dashboard's trail: each stage of the roadmap is a stack of stones, with the milestones of stage 2 below](docs/images/dashboard-trail.png)

## What a session feels like

A 2-minute demo: one short study session in Claude Code, then the dashboard. Music, no narration.

https://github.com/user-attachments/assets/63d93645-57d4-43f4-8748-932f47b44e07

> **Coach:** A warm-up from Tuesday. `const prices = [3, 5]; prices.push(8);` Does this throw an error?
>
> **You:** yes, prices is a const so it can't change
>
> **Coach:** Not quite, and it catches a lot of people. `const` stops you from *reassigning* `prices`, but the array itself can still change. So this runs, and `prices` is now `[3, 5, 8]`. I've noted it, and it'll come back in a few days.
>
> **You:** so `prices = []` is the one that throws?
>
> **Coach:** Exactly, that's the line. On to today's new idea: array methods.

A session takes 20 to 45 minutes. It goes like this:

1. A few reviews of what's due.
2. One new idea.
3. Practice where you make something: code, a worked problem, a short analysis.
4. You explain the idea back in your own words.
5. A short mixed quiz.
6. A wrap-up that saves everything.

## What you get

- **Any subject.** Programming, economics, a language, music theory, an exam. When you start a subject, Cairn tells you up front what it can check itself, what you'll show elsewhere (like playing or speaking), and what needs a real teacher.
- **Learning by doing.** You learn from questions, exercises and explaining things in your own words, not from reading long explanations. Answers are graded strictly, and feedback is kind.
- **Reviews at the right time.** Spaced repetition (FSRS) schedules every idea, and your mistakes keep coming back until they're fixed.
- **Milestones, projects and exams.**
  - Prove a milestone by a quiz, by teaching it back, with a project, or with practice you show outside Cairn.
  - Build real projects with help that fades as you improve.
  - Take stage and final exams.
  - Already know something? Test out of it.
- **A dashboard** with your trail, your study calendar, upcoming reviews, mistakes to watch, and every note.
- **Your files, your language.** Plain Markdown that works in Obsidian too, with optional git backup. English and Japanese are fully supported, and other languages work too.
- **More than one AI agent.** Cairn is a set of [Agent Skills](https://agentskills.io) plus an MCP server, so it isn't tied to one AI. Tested with Claude Code and Codex.

## How you use it

Start your agent in your learning folder and just talk:

| Say | What happens |
| --- | --- |
| "What should I do today?" | One suggestion, with the reason: reviews, the next idea, a project or a milestone |
| "I want to learn Rust" | Starts a subject: your goal, a short placement quiz, and a roadmap for you to approve |
| "learn rust" | A study session |
| "review" or "quiz me on closures" | Reviews only, or a quiz on one topic |
| "project rust" | Starts or continues a project |
| "checkpoint rust" or "exam rust" | Proves a milestone, or takes a stage exam |
| "How am I doing?" | Your progress, right in the chat (works from a phone) |
| "Open my dashboard" | Opens the dashboard in your browser |

Start a fresh agent session for each study session. Cairn picks up where you left off, because it's all in the files. Everything else you can say is in the [user guide](docs/guide.md).

## Get started

**What you need:**

- An AI agent that supports Agent Skills. Claude Code and Codex are tested.
- [uv](https://docs.astral.sh/uv/), which runs Cairn's MCP server and installs Python for it.
- For coding subjects, a code editor. We suggest VS Code.

Tested on macOS. Linux should work. Windows isn't tested yet; WSL is the safest bet there.

**The easy way: ask your agent.** If you already use Claude Code, Codex or another agent, open it and paste this:

```text
Set up Cairn Learn for me. Read the install guide at
https://raw.githubusercontent.com/ThornenSan/cairn-learn/main/docs/install.md
and follow the steps for the agent you are. Before each command, tell me what it does.
At the end, tell me which steps I still have to do myself.
```

It installs what's missing and sets Cairn up. A few steps stay with you, like answering **Yes** when the agent asks whether you trust the learning folder. The agent tells you which ones at the end.

**Or do it yourself. With Claude Code**, install the plugin in your learning folder only, so it stays out of your other work:

```sh
mkdir -p ~/CairnLearn && cd ~/CairnLearn
claude plugin marketplace add ThornenSan/cairn-learn
claude plugin install cairn@cairn-learn --scope project
claude
```

When Claude Code asks whether you trust the folder, answer **Yes**. Then say "I want to learn …".

**With Codex or another agent:** clone this repo and run `scripts/init.sh`.

The [install guide](docs/install.md) has step-by-step instructions for each agent, how to turn on updates, and how to check that everything works.

## Learning to program

Each exercise is a small folder with a README (the task), starter code and tests. You write the code in your editor and say "done". The coach runs the tests, looks at what you changed, and asks why you wrote it that way. Short answers, like one line or a small function, can go straight into the chat.

We suggest VS Code, but any editor works. Open `~/CairnLearn` in it and run your agent in its built-in terminal, so your code and your coach sit side by side. Inside the learning folder, the editor's AI code completions are switched off so they can't write the exercises for you. They stay on in your other projects. Details are in [the user guide](docs/guide.md#learning-to-program).

## The dashboard

![The Roadmap page with a concept's note open in the side panel](docs/images/dashboard-roadmap.png)

The dashboard is a page in your browser, rebuilt after every session. It shows your trail through the roadmap, your study calendar and streak, upcoming reviews, mistakes to watch, your projects, and every note in a side panel. It lives at `~/CairnLearn/vault/dashboard.html`. It never pops up on its own, so open it once and bookmark it: the bookmark always shows your latest progress. You can switch it between English and Japanese. More is in [the user guide](docs/guide.md#the-dashboard).

The screenshots show a made-up JavaScript learner. The [examples](examples/) folder has the files behind them.

## Your data

Everything Cairn knows about you is in `~/CairnLearn`: notes in `vault/`, exercises in `code/`. Updating Cairn never touches that folder. Make it a git repo and every session ends with a commit; push it to a **private** remote if you want a copy somewhere else. Your conversations go to the AI provider your agent uses, as they always do. Don't fork this repo to store your data, because forks of public repos are public.

## Learn more

- [Install guide](docs/install.md): every agent, updates, checking it works
- [User guide](docs/guide.md): sessions, milestones and projects, programming, the dashboard, using it from your phone, settings, troubleshooting
- [Examples](examples/): files from a made-up learner
- [Changelog](CHANGELOG.md): what's new in each version
- [Design spec](docs/design.md): how it works inside, for contributors

**Status:** early. Everything above is built and tested, and file formats may still change.

**Development:** after `scripts/init.sh`, run `.venv/bin/pytest`. The design spec is the source of truth for skills, scripts and file formats.

**License:** [MIT](LICENSE)
