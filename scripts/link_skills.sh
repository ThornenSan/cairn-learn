#!/usr/bin/env bash
# Create per-agent links to the canonical AGENTS.md and skills/ (design spec §3.1).
# Idempotent: re-running replaces existing symlinks, never real files or directories.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

# link <relative target> <link path>
link() {
  local target="$1" path="$2"
  if [[ -e "$path" && ! -L "$path" ]]; then
    echo "ERROR $path exists and is not a symlink; refusing to replace it" >&2
    return 1
  fi
  mkdir -p "$(dirname "$path")"
  ln -sfn "$target" "$path"
  echo "linked $path -> $target"
}

# Claude Code: reads AGENTS.md natively (2.1.277+, when no CLAUDE.md exists) and .claude/skills/
link ../skills .claude/skills

# Codex: reads AGENTS.md natively; repo skills in .agents/skills/ (symlinks followed)
link ../skills .agents/skills

# Other agents: confirm their instructions filename and skills path in their docs, then add here.
