# Current truth
- CCS is fetched in CI only (`scripts/fetch_ccs.sh`, into /tmp/ccs), never committed. Its source has NOT been read by any builder yet.
- Runner render (4 CPU, default Chrome launcher): 540p30 13.4 s and 1080p30 53 s per film second; `--jobs` gives no gain; `--from/--to` slices join with no lost frames.
- Render plan: 1080p30, 20 parallel slices, `--jobs 1`; a 10-minute film takes about 27 minutes plus setup (measured on the packaged 4 s film; heavier scenes will be slower).
- Ours: castgen/faces.py and tint.py (not yet fitted to real painter output), voice.py, sound_synth.py, qa.py, plan_audit.py, vault.py, guard.py.
