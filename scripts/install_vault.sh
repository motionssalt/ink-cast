#!/usr/bin/env bash
# Install the SaltVault client, checksum verified. Needs SALTVAULT_URL and SALTVAULT_API_KEY.
set -euo pipefail
d=$(mktemp -d); cd "$d"
curl -fsSL -D h -H "Authorization: Bearer ${SALTVAULT_API_KEY}" "${SALTVAULT_URL}/api/v1/client.tar.gz" -o c.tar.gz
sum=$(awk -F': ' 'tolower($1)=="x-content-sha256"{gsub(/\r/,"",$2);print $2}' h)
echo "${sum}  c.tar.gz" | sha256sum -c - >/dev/null
tar -xzf c.tar.gz
python3 -m pip install -q ./saltvault-client
saltvault status >/dev/null && echo "saltvault status OK"
