#!/usr/bin/env bash
# ci_preview.sh FILM_NAME SHEET_TIMES(or -) VIDEO(yes/no)   -> results in /tmp/out
set -uo pipefail
name=$1 times=$2 video=$3 out=/tmp/out/$1 film=/tmp/films/$1
mkdir -p "$out" /tmp/films; cp -r "episodes/$name" "$film"
studio=/tmp/work/tools/studio.mjs
python3 scripts/overlay.py prepare /tmp/ccs/cartoon-cast-studio/cartoon-cast-studio /tmp/work || exit 1
ids=$(python3 -c "import json;print(' '.join(json.load(open('$film/film.json'))['cast']))")
python3 scripts/overlay.py cast /tmp/work "$film" $ids || exit 1
rc=0
node $studio gate "$film" > "$out/gate.txt" 2>&1 || rc=1
if [ "$times" != - ]; then node $studio sheet "$film" "$out/sheet.jpg" "$times" 4 --width 480 || rc=1; fi
if [ "$video" = yes ]; then
  node $studio render "$film" /tmp/v.mp4 --jobs 3 || rc=1
  ffmpeg -v error -y -i /tmp/v.mp4 -vf scale=-2:540 -crf 26 -an "$out/preview.mp4" || rc=1
fi
exit $rc
