#!/usr/bin/env bash
# Set up a local Cairn Learn workspace after cloning (design spec §13, §19).
# Idempotent: never overwrites existing learner files.
#   - creates the Python venv and installs scripts/requirements.txt
#   - creates the data folder (vault/, code/; default ~/CairnLearn, or $CAIRN_HOME; spec §21.4)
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

if [[ ! -x .venv/bin/python ]]; then
  "$python" -m venv .venv
  echo "created .venv"
fi
.venv/bin/python -m pip install --quiet --disable-pip-version-check -r scripts/requirements.txt
echo "installed scripts/requirements.txt"

.venv/bin/python scripts/cairn.py init

scripts/link_skills.sh
.venv/bin/python scripts/validate.py

cat <<'EOF'

Ready. Next:
  - Start your agent here and say "assess me on <subject>".
  - Your notes and progress dashboard live in the data folder above (vault/, vault/dashboard.html).
    Obsidian is optional: open vault/ there as a vault.
  - Optional backup: git init inside the data folder and push to a PRIVATE remote.
EOF
