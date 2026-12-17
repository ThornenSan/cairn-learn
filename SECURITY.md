# Security

## Reporting a problem

Please don't open a public issue for a security problem. Report it privately instead:
[open a private report](https://github.com/ThornenSan/cairn-learn/security/advisories/new)
(Security tab → Report a vulnerability).

Only the latest version gets fixes. Check the version in `.claude-plugin/plugin.json` or the
[changelog](CHANGELOG.md).

## How Cairn handles your data

- Cairn works offline. Its scripts and the dashboard make no network requests. Your learning data
  stays in your learning folder (`~/CairnLearn`) unless you push it somewhere yourself.
- Your conversations go to the AI provider your agent uses, as with any other use of that agent.
- The MCP server talks only to the agent that started it (stdio). It never opens a network port.
- Cairn's tools only write inside the learning folder, and they refuse names that would reach
  outside it.

## What the learning folder pre-approves

For smooth lessons, `~/CairnLearn/.claude/settings.json` lets Claude Code do these without asking:
- use Cairn's tools
- edit files in `vault/` and `code/`
- read the plugin's skill files
- run exercise tests (`node --test`, `python3 -m pytest`, `cargo test`, `go test`)

Tests run code, so an agent that was tricked, for example by a web page it read, could write and
run code in `code/` without a prompt. Everything else, like installing packages or touching files
elsewhere, still asks. To be asked every time, remove those entries from the file.
