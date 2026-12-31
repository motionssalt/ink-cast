#!/usr/bin/env bash
# Commit named files back to main from a workflow.
set -euo pipefail
msg=$1; shift
git config user.name inkcast-ci; git config user.email ci@users.noreply.github.com
git add "$@"
git diff --cached --quiet && exit 0
python3 scripts/guard.py
git commit -qm "$msg"
git pull -q --rebase --autostash && git push -q
