#!/usr/bin/env bash
# Fetch CCS into /tmp/ccs (never inside the repo). SHA-256 is verified by `saltvault get` against the vault index.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
bash "$here/install_vault.sh"
python3 "$here/vault_fetch.py"
