#!/usr/bin/env bash
# Set up a local Cairn Learn workspace after cloning (design spec §13, §19).
# Idempotent: never overwrites existing learner files.
#   - creates vault/ and code/ (gitignored learner data) with their own .gitignore files
#   - creates the Python venv and installs scripts/requirements.txt
#   - links agent instructions and skills (scripts/link_skills.sh)
#   - runs scripts/validate.py
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

python="${PYTHON:-python3}"
if ! "$python" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then
  echo "ERROR Python 3.11+ is required (set PYTHON=/path/to/python3.11+)" >&2
  exit 1
fi

mkdir -p vault/subjects code
for dir in vault code; do
  if [[ ! -e "$dir/.gitignore" ]]; then
    cp "templates/$dir.gitignore" "$dir/.gitignore"
    echo "created $dir/.gitignore"
  fi
done

if [[ ! -x .venv/bin/python ]]; then
  "$python" -m venv .venv
  echo "created .venv"
fi
.venv/bin/python -m pip install --quiet --disable-pip-version-check -r scripts/requirements.txt
echo "installed scripts/requirements.txt"

scripts/link_skills.sh
.venv/bin/python scripts/validate.py

cat <<'EOF'

Ready. Next:
  - Open vault/ as an Obsidian vault.
  - Start your agent here and say "assess me on <subject>".
  - Your progress dashboard appears at vault/dashboard.html after your first session.
  - Optional backup: git init inside vault/ (and code/) and push to a PRIVATE remote.
EOF
