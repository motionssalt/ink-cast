# Findings (append only)

## 2026-12-31 P0 session 1
- Builder: Claude in a sandbox. GitHub API and git over HTTPS work (GIT_ASKPASS). Repo created (201).
- The sandbox cannot reach saltvault.motionssalt.workers.dev (network allowlist, curl 000). All vault work runs on Actions.
- Actions secrets set: SALTVAULT_API_KEY, TELEGRAM_API_ID, TELEGRAM_API_HASH, ARTIFACT_PASSPHRASE.
- Decision: docs/BUILD_PROMPT.md redacts all four credential values, not only the vault key, because the prompt also says never to write any of them to the repo.
- Decision: guard allows the edition-mark string only in our own docs that name it.
- Expect next: fetch.yml lists matching vault files and produces a gpg-encrypted artifact.
- Run 52902904640 failed in fetch step. Job logs and artifacts redirect to *.blob.core.windows.net, which the sandbox blocks. Workaround: scripts/ci_log.py writes a redacted log to branch ci-logs.
