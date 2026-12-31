#!/usr/bin/env bash
# Archive both old-run trees (no .git) plus release lists and assets, then upload and verify.
set -euo pipefail
here=$PWD
bash scripts/install_vault.sh; cd "$here"
pack() { # name repo ref
  local w=/tmp/arch/$1
  mkdir -p "$w/tree" "$w/release-assets"
  git clone -q "https://github.com/$GITHUB_REPOSITORY_OWNER/$2.git" /tmp/src-$1
  git -C /tmp/src-$1 archive "$3" | tar -x -C "$w/tree"
  gh api "repos/$GITHUB_REPOSITORY_OWNER/$2/releases" > "$w/releases.json"
  for t in $(gh release list -R "$GITHUB_REPOSITORY_OWNER/$2" --json tagName -q '.[].tagName'); do
    gh release download "$t" -R "$GITHUB_REPOSITORY_OWNER/$2" -D "$w/release-assets/$t"
  done
  tar -czf /tmp/arch/$1.tar.gz -C /tmp/arch $1
}
pack block-reel blockreel origin/HEAD
pack blood-cast ink-cast "$OLD_SHA"
VAULT_TAG=old-run python3 scripts/vault.py put /inkcast/old-run/block-reel /tmp/arch/block-reel.tar.gz
VAULT_TAG=old-run python3 scripts/vault.py put /inkcast/old-run/blood-cast /tmp/arch/blood-cast.tar.gz
