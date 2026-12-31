#!/usr/bin/env bash
# Decrypt vendor/*.gpg into /tmp/ccs (never the working tree). Needs CCS_PASSPHRASE.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); mkdir -p /tmp/ccs; t=$(mktemp)
for f in "$here"/vendor/*.gpg; do
  bash "$here/scripts/vendor_crypt.sh" dec "$f" "$t"; tar -xzf "$t" -C /tmp/ccs
done
rm -f "$t"
