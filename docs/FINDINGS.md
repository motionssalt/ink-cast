# Findings (append only)

## 2026-12-31 session 2 (first INKCAST run in `ink-cast`)
- Repo names: the prompt's `blood-cast` is a typo (Victor said there is one) for `blockcast`; `block-reel` is `blockreel`. Identified by content: blockreel = Minecraft-style Remotion pipeline; blockcast = a later stray test run.
- Renamed blockcast to ink-cast (HTTP 200). Old tree stays in git history.
- Decision: redact all four credential values in docs/BUILD_PROMPT.md, not only the vault key, because the prompt forbids writing any of them.
- Sandbox network test: saltvault.motionssalt.workers.dev, api.telegram.org and *.blob.core.windows.net give no connection; api.github.com and git over HTTPS work (GIT_ASKPASS). So vault work runs on Actions, and neither Actions artifacts nor job logs can be read here (redacted logs go to branch `ci-logs`).
- From the previous run: CCS is `/cartoon-cast-studio.zip` in the vault; `saltvault get` fails on a stale message id, so scripts/vault.py falls back to the file caption and verifies SHA-256.
- Archives verified (f_b04e5ac2ae21420e, f_8eee89aa2f064ee8); blockreel deleted (204, then 404). Fetch run 52909695866 passed.
- Unquoted `: ` in a workflow `run` line breaks the YAML; the run fails with no jobs.
- Speed test run 52909931673 passed with the default Chrome launcher; numbers in reports/speedtest.md. Render plan decided: 1080p30, 20 slices.
- Voice runs: 120 wpm / -15.2 LUFS, then 141 wpm / -0.9 dBTP, then 151 wpm / -14.5 LUFS / -1.7 dBTP (52911689214). loudnorm alone falls short on peaky speech: gain into a limiter at 0.71 fixes it.
- Mistake: one commit went in with a failing test because a pipe hid the exit code; fixed in the next commit. Use `set -o pipefail`.
- BLOCKER: P2 onwards needs the package source read (character format, painter options, scene and motion API, 134 rules). Not reachable from this sandbox. Unblock: allow *.blob.core.windows.net (then fetch a gpg-encrypted Actions artifact), or attach the zip to the chat.
- Decision: did not print package contents to logs or commit them, encrypted or not, because section 3.2 forbids it; did not write a substitute renderer.
