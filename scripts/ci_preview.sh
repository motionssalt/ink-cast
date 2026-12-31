#!/usr/bin/env bash
# ci_preview.sh FILM_NAME SHEET_TIMES(or -) VIDEO(yes/no)   -> results in /tmp/out
set -uo pipefail
name=$1 times=$2 video=$3
[[ $name =~ ^[a-z0-9]+(-[a-z0-9]+)*$ && ( $video == yes || $video == no ) ]] || exit 2
out=/tmp/out/$name film=/tmp/films/$name
mkdir -p "$out" /tmp/films; cp -r "episodes/$name" "$film"
studio=/tmp/work/tools/studio.mjs
python3 scripts/overlay.py prepare /tmp/ccs/cartoon-cast-studio/cartoon-cast-studio /tmp/work || exit 1
ids=$(python3 -c "import json;print(' '.join(json.load(open('$film/film.json'))['cast']))")
python3 scripts/overlay.py cast /tmp/work "$film" $ids || exit 1
rc=0
if node "$studio" gate "$film"; then
  printf 'CCS gate: PASS\n' > "$out/gate.txt"
else
  printf 'CCS gate: FAIL\n' > "$out/gate.txt"
  exit 1
fi
if [ "$times" != - ]; then node $studio sheet "$film" "$out/sheet.jpg" "$times" 4 --width 480 || rc=1; fi
if [ "$video" = yes ]; then
  raw=$(mktemp --suffix=.mp4)
  trap 'rm -f "$raw"' EXIT
  if node "$studio" render "$film" "$raw" --jobs 3 &&
     ffmpeg -v error -y -i "$raw" -vf scale=-2:540 -crf 26 -an "$out/preview.mp4" &&
     [ "$(stat -c %s "$out/preview.mp4")" -lt 10000000 ]; then
    :
  else
    rm -f "$out/preview.mp4"
    rc=1
  fi
fi
exit $rc
