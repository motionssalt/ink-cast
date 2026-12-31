# New episode (PARTIAL: the render steps do not exist yet, see BUILD_STATE.json)
1. `python3 scripts/new_episode.py <id>` and write every file in `episodes/<id>/plan/`. Script lines are `NAME: text`, beats are `[B1 name]`.
2. Add `episodes/<id>/voices.json` (copy keke-envelope's). Run `voice.py`, `sound_synth.py`, then `qa.py` on `build/mix.wav` (workflow `voice`; its `EP` is currently fixed to keke-envelope).
3. `python3 scripts/plan_audit.py episodes/<id>` until PASS.
4. Build every missing asset until `python3 scripts/asset_gap.py episodes/<id>` passes.
5. Still check by a separate agent (`docs/CHECKER.md`), then render (not built), then publish (not built).
