# Findings (append only)

## 2026-12-31 P0 session 1
- Builder: Claude in a sandbox. GitHub API and git over HTTPS work (GIT_ASKPASS). Repo created (201).
- The sandbox cannot reach saltvault.motionssalt.workers.dev (network allowlist, curl 000). All vault work runs on Actions.
- Actions secrets set: SALTVAULT_API_KEY, TELEGRAM_API_ID, TELEGRAM_API_HASH, ARTIFACT_PASSPHRASE.
- Decision: docs/BUILD_PROMPT.md redacts all four credential values, not only the vault key, because the prompt also says never to write any of them to the repo.
- Decision: guard allows the edition-mark string only in our own docs that name it.
- Expect next: fetch.yml lists matching vault files and produces a gpg-encrypted artifact.
- Run 52902904640 failed in fetch step. Job logs and artifacts redirect to *.blob.core.windows.net, which the sandbox blocks. Workaround: scripts/ci_log.py writes a redacted log to branch ci-logs.
- Run 52903118033: vault has 7 files; CCS = f_a4437180861a4401 (/cartoon-cast-studio.zip, 60452342 bytes, sha256 8bc8ee53...). No separate sfx file matched. Refs: zelva f_14bd2b8ce0334a32, animated-shorts f_4eec080e416b41f7.
- `saltvault get` fails: index msg_id 19922944 (= 19<<20, TDLib-style id) not found by Telethon. vault_fetch.py falls back to matching the SV1 caption (or msg_id>>20) and verifies sha256. Read-only; index not rewritten.
- The index entry uses `path` (not `folder`) and `parts[].msg_id`.
- Run 52903346690: all three packages downloaded and sha256-verified via the fallback (msg ids 19, 16, 13).
- BLOCKER (reading CCS): artifact download also redirects to blob.core.windows.net (curl exit 6). The package can be used inside Actions but cannot be read by this builder without publishing it (repo/Release), which section 3.2 forbids.
- Decision: do not work around the licence rule. Build our own renderer (Python + Pillow, our code) so cast, world, acting and the episode do not depend on CCS internals. CCS integration (P2) stays blocked until the builder can reach SaltVault or *.blob.core.windows.net.
- Removed the encrypted package artifact step (nothing can consume it).
