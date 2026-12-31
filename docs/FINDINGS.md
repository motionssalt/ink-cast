# Findings (append only)

## 2026-12-31 session 2 (first INKCAST run in `ink-cast`)
- Repo names: the prompt's `blood-cast` is a typo (Victor said there is one) for `blockcast`; `block-reel` is `blockreel`. Identified by content: blockreel = Minecraft-style Remotion pipeline; blockcast = a later stray test run.
- Renamed blockcast to ink-cast (HTTP 200). Old tree stays in git history.
- Decision: redact all four credential values in docs/BUILD_PROMPT.md, not only the vault key, because the prompt forbids writing any of them.
- Sandbox network test: saltvault.motionssalt.workers.dev, api.telegram.org and *.blob.core.windows.net give no connection; api.github.com and git over HTTPS work (GIT_ASKPASS). So vault work runs on Actions, and neither Actions artifacts nor job logs can be read here (redacted logs go to branch `ci-logs`).
- From the previous run: CCS is `/cartoon-cast-studio.zip` in the vault; `saltvault get` fails on a stale message id, so scripts/vault.py falls back to the file caption and verifies SHA-256.
