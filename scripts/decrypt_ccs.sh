#!/usr/bin/env bash
# Decrypt vendor/*.gpg into /tmp/ccs (never the working tree). Needs CCS_PASSPHRASE.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")/.." && pwd)
private_tmp=$(mktemp -d)
trap 'rm -rf "$private_tmp"' EXIT
mkdir -p "$private_tmp/ccs"
for stem in ccs ccs-sfx; do
  f="$here/vendor/$stem.tar.gz.gpg"
  [[ -s "$f" ]] || { echo "Missing encrypted vendor input: $stem" >&2; exit 2; }
  bash "$here/scripts/vendor_crypt.sh" dec "$f" "$private_tmp/$stem.tar.gz"
  tar -xzf "$private_tmp/$stem.tar.gz" -C "$private_tmp/ccs"
done
package="$private_tmp/ccs/cartoon-cast-studio/cartoon-cast-studio"
[[ -f "$package/tools/studio.mjs" && -f "$package/sfx/CREDITS.txt" ]] || { echo 'Incomplete vendor bundle' >&2; exit 2; }
mkdir -p /tmp/ccs
cp -a "$private_tmp/ccs/." /tmp/ccs/
