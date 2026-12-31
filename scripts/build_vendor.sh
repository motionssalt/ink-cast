#!/usr/bin/env bash
# build_vendor.sh PRIVATE_SOURCE_ROOT OUTPUT_DIR
# Store only encrypted archives. A vault ZIP may contain SFX nested inside the engine.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
source_root=$(realpath "$1")
out=$(realpath -m "$2")
expected=cartoon-cast-studio/cartoon-cast-studio
[[ -f "$source_root/$expected/LICENSE.txt" ]] || { echo 'Engine source is missing' >&2; exit 2; }
if [[ -d "$source_root/$expected/sfx" ]]; then
  effects="$expected/sfx"
else
  mapfile -d '' candidates < <(find "$source_root" -mindepth 1 -maxdepth 2 -type d -iname '*sfx*' -print0)
  [[ ${#candidates[@]} == 1 ]] || { echo 'Expected exactly one effects source' >&2; exit 2; }
  effects=${candidates[0]#"$source_root/"}
fi
[[ -n $(find "$source_root/$effects" -type f \( -iname '*.mp3' -o -iname '*.wav' -o -iname '*.ogg' -o -iname '*.flac' \) -print -quit) ]] || { echo 'No source effects audio' >&2; exit 2; }
private_tmp=$(mktemp -d)
trap 'rm -rf "$private_tmp"' EXIT
tar -C "$source_root" --exclude="$expected/sfx" -czf "$private_tmp/ccs.tar.gz" "$expected"
if [[ "$effects" = "$expected/sfx" ]]; then
  tar -C "$source_root" -czf "$private_tmp/sfx.tar.gz" "$effects"
else
  tar -C "$source_root/$effects" --transform="s|^\.|$expected/sfx|" -czf "$private_tmp/sfx.tar.gz" .
fi
bash "$here/vendor_crypt.sh" enc "$private_tmp/ccs.tar.gz" "$private_tmp/ccs.tar.gz.gpg"
bash "$here/vendor_crypt.sh" enc "$private_tmp/sfx.tar.gz" "$private_tmp/ccs-sfx.tar.gz.gpg"
mkdir -p "$out"
install -m 0644 "$private_tmp/ccs.tar.gz.gpg" "$private_tmp/ccs-sfx.tar.gz.gpg" "$out/"
