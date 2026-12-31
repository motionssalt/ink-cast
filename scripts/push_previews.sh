#!/usr/bin/env bash
# Commit /tmp/out to the orphan `previews` branch (rendered frames of our own videos only).
set -euo pipefail
repo=$PWD; d=$(mktemp -d)
git config user.name inkcast-ci; git config user.email ci@inkcast.invalid
if git fetch -q origin previews 2>/dev/null; then git worktree add -q "$d" FETCH_HEAD; else git worktree add -q --detach "$d"; (cd "$d" && git checkout -q --orphan previews && git rm -rqf .); fi
cp -r /tmp/out/. "$d"/; cd "$d"; python3 "$repo/scripts/guard.py" . ; git add -A; git commit -qm "previews: run ${GITHUB_RUN_ID:-local}" || exit 0
git push -q origin HEAD:refs/heads/previews
