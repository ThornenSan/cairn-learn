# Installing Cairn Learn

[日本語](install.ja.md) · [Back to the README](../README.md)

Cairn has two parts:

- **The system:** the skills that teach, and an MCP server that saves your progress. It comes as a Claude Code plugin, or as a clone of this repo.
- **Your learning folder:** `~/CairnLearn`, where your notes and exercises live. Updating the system never touches it. To keep it somewhere else, set `CAIRN_HOME` to that folder.

## Let your agent do it

If you already use an AI agent, it can follow this guide for you. Open it in any folder and paste:

```text
Set up Cairn Learn for me. Read the install guide at
https://raw.githubusercontent.com/ThornenSan/cairn-learn/main/docs/install.md
and follow the steps for the agent you are. Before each command, tell me what it does.
At the end, tell me which steps I still have to do myself.
```

What stays with you:

- **Installing the agent itself.** This works from an agent you already have.
- **Saying yes** to the commands it wants to run, and to installing uv if it's missing.
- **Claude Code:** starting `claude` in `~/CairnLearn` and answering **Yes** to "Do you trust the files in this folder?". Turning on auto-update in the `/plugin` menu ([step 4](#claude-code)) is also yours, if you want it.
- **Codex:** starting Codex in the clone with `--add-dir ~/CairnLearn` ([step 2](#codex)).

To do it yourself instead, pick your agent:

- [Claude Code](#claude-code) (recommended: the plugin sets everything up)
- [Codex](#codex)
- [Another agent](#another-agent)

## What you need

- [ ] **An AI agent and an account for it.** For example, a paid Claude plan (Pro or higher) or an Anthropic API account for Claude Code, or a ChatGPT plan for Codex.
- [ ] **uv**, which runs Cairn's MCP server. It installs Python and everything else the server needs. Paste this into a terminal:
  ```sh
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
  Open a new terminal and run `uv --version`. If it prints a version, you're set. More in the [uv docs](https://docs.astral.sh/uv/).
- [ ] **Git.** On macOS, running `git --version` offers to install it if it's missing.
- [ ] **A code editor**, for coding subjects. Any editor works; we suggest [VS Code](https://code.visualstudio.com/).
- [ ] **Your language's tools**, for coding subjects. For JavaScript, install the LTS version of [Node.js](https://nodejs.org/). For other languages, the coach tells you what to install in your first session.

Tested on macOS. Linux should work. Windows isn't tested yet; WSL is the safest bet there.

## Claude Code

1. **Install Claude Code.** Paste this into a terminal and press Enter. Nothing shows while it downloads, so wait until it finishes.
   ```sh
   curl -fsSL https://claude.ai/install.sh | bash
   ```
   Open a new terminal and run `claude --version`. New to the terminal? Anthropic's [terminal guide for new users](https://code.claude.com/docs/en/terminal-guide) helps.

2. **Install Cairn in your learning folder.** Installed there, Cairn loads only when you study, and it stays out of your other work with Claude Code.
   ```sh
   mkdir -p ~/CairnLearn && cd ~/CairnLearn
   claude plugin marketplace add ThornenSan/cairn-learn
   claude plugin install cairn@cairn-learn --scope project
   ```
   The plugin brings:

   - the skills (`/cairn:learn` and the rest)
   - the `cairn` MCP server, which saves your progress
   - the `Cairn coach` output style, so Claude talks to you as your coach

   If you'd rather have Cairn in every Claude Code session, run the two `claude plugin` commands from any folder and leave out `--scope project`. It adds about 900 tokens to each session.

3. **Start it and trust the folder.**
   ```sh
   cd ~/CairnLearn
   claude
   ```
   The first time, Claude Code asks "Do you trust the files in this folder?" Answer **Yes**.
   - With that, the folder's settings apply, and lessons run without an "Allow?" at every step: Cairn's tools, edits in `vault/` and `code/`, reading the plugin's skill files, and running exercise tests.
   - Anything else, like installing a package, still asks.
   - The same settings turn off Claude Code's prompt suggestions (the gray text that guesses your next message, and so can give quiz answers away).

4. **Turn on updates.** Claude Code leaves auto-update off for plugins outside its official marketplaces.
   1. In Claude Code, type `/plugin`.
   2. Open **Marketplaces** and pick `cairn-learn`.
   3. Turn on auto-update.

   When Claude Code says `Plugin updated: cairn · Run /reload-plugins to apply`, type `/reload-plugins`. To update by hand instead, run this in `~/CairnLearn`:
   ```sh
   claude plugin marketplace update cairn-learn
   claude plugin update cairn@cairn-learn --scope project
   ```

5. **Check it works.** In Claude Code, type `/mcp`. `cairn` should be listed as connected. Then say "I want to learn …" to start your first subject.

## Codex

Codex reads Cairn's instructions (`AGENTS.md`) and skills from a clone of this repo. Tested with Codex CLI 0.174 on 2026-12-17: starting a subject, "what should I do today?" and a study session all work.

1. **Clone and set up.** You need Python 3.11 or newer for this step.
   ```sh
   git clone https://github.com/ThornenSan/cairn-learn.git ~/cairn-learn   # clone, don't fork
   cd ~/cairn-learn
   scripts/init.sh
   ```
   `init.sh`:

   - creates `~/CairnLearn`
   - installs what the scripts need into `.venv`
   - links the skills where Codex looks for them (`.agents/skills`)

2. **Start Codex in the clone**, not in the learning folder:
   ```sh
   cd ~/cairn-learn
   codex --add-dir ~/CairnLearn
   ```
   `--add-dir` lets Codex write your notes in `~/CairnLearn`, which is outside the clone.

3. **Optional: the MCP server.** Without it, the skills save through `scripts/cairn.py`, which works fine. To add it (not yet tested with Codex):
   ```sh
   codex mcp add cairn -- uv run --quiet ~/cairn-learn/scripts/mcp_server.py
   ```

4. **Update** with `git pull` in `~/cairn-learn`.

## Another agent

Cairn works with any agent that supports [Agent Skills](https://agentskills.io) and reads `AGENTS.md`. These haven't been tested yet; if you try one, an issue with what happened is very welcome.

1. Clone and run `scripts/init.sh` as in [Codex](#codex), step 1.
2. Point the agent at the instructions and skills:
   - Instructions: `AGENTS.md` in the clone. Most agents read it automatically.
   - Skills: link the folder your agent reads to `skills/`. For example: `ln -s ../skills .youragent/skills`. `scripts/link_skills.sh` shows how it's done for Claude Code and Codex.
3. Optional: add the MCP server to the agent's MCP settings. The command is `uv`, with the arguments `run --quiet /path/to/cairn-learn/scripts/mcp_server.py`. Without it, the skills use `scripts/cairn.py`.
4. Start the agent in the clone, and let it write to `~/CairnLearn`.

Claude Code works this way too, without the plugin: start `claude` in the clone, and it reads `AGENTS.md` and `.claude/skills`. You won't get the `Cairn coach` output style or the MCP server unless you add them.

## Tested agents

| Agent | How | Status |
| --- | --- | --- |
| Claude Code | plugin | works: starting a subject and a study session, tested from a fresh copy (2026-12-17) |
| Claude Code | clone | works: used throughout development |
| Codex CLI | clone | works: starting a subject, today, and a study session, with the sandbox on (2026-12-17); the MCP server not yet tested |
| Others with Agent Skills | clone | not tested yet |

## Moving from an older clone

Did an older version keep your notes in `vault/` inside the repo? Run `.venv/bin/python scripts/cairn.py migrate` once in the clone. It copies them to `~/CairnLearn`.
