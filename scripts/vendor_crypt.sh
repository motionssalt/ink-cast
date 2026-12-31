#!/usr/bin/env bash
# vendor_crypt.sh enc|dec IN OUT   (passphrase from $CCS_PASSPHRASE, never argv)
set -euo pipefail
[ "${#CCS_PASSPHRASE}" -ge 40 ] || { echo "CCS_PASSPHRASE must be 40+ chars" >&2; exit 2; }
c=(--batch --yes --quiet --pinentry-mode loopback --passphrase-fd 3)
case $1 in
  enc) gpg "${c[@]}" --symmetric --cipher-algo AES256 -o "$3" "$2" 3<<<"$CCS_PASSPHRASE" ;;
  dec) gpg "${c[@]}" --decrypt -o "$3" "$2" 3<<<"$CCS_PASSPHRASE" ;;
  *) exit 2 ;;
esac
