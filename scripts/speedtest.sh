#!/usr/bin/env bash
# Feasibility of CCS on a runner. Prints only exit codes and timings (public log).
cd "$(dirname "$(find /tmp/ccs -name studio.mjs -path '*tools*' | head -1)")/.." || exit 1
pip install -q numpy pillow scipy
node tools/studio.mjs doctor > /tmp/doctor.txt 2>&1; echo "doctor exit $?"
grep -iE 'webgl|chrome|ffmpeg|node|python|pass|fail|missing|ok' /tmp/doctor.txt | cut -c1-120 | head -20
node tools/studio.mjs new speedfilm > /tmp/new.txt 2>&1; echo "new exit $?"
for v in "960 540" "1920 1080"; do
  set -- $v
  f=$(find . -path '*speedfilm*' -name film.json | head -1)
  [ -n "$f" ] && python3 - "$f" $1 $2 <<'PY'
import json,sys;p,w,h=sys.argv[1:];d=json.load(open(p));d.update(w=int(w),h=int(h),fps=30);json.dump(d,open(p,'w'))
PY
  s=$(date +%s); timeout 900 node tools/studio.mjs render speedfilm /tmp/o$1.mp4 > /tmp/r.txt 2>&1; rc=$?; e=$(date +%s)
  echo "render ${1}x${2} exit $rc wall $((e-s))s duration $(ffprobe -v error -show_entries format=duration -of csv=p=0 /tmp/o$1.mp4 2>/dev/null)"
  [ $rc -ne 0 ] && tail -4 /tmp/r.txt | cut -c1-160
done
