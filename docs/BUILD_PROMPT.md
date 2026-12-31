# BLOCKCAST: master build prompt (round 1)

Read this whole file before doing anything. It is complete: nothing is assumed from earlier chats, and you have no memory of any.

---

## STEP 0: CREDENTIALS (read first)

```
GITHUB_PAT        = <REDACTED>
GITHUB_OWNER      = motionssalt
SALTVAULT_URL     = https://saltvault.motionssalt.workers.dev
SALTVAULT_API_KEY = <REDACTED>
TELEGRAM_API_ID       = <REDACTED>
TELEGRAM_API_HASH     = <REDACTED>
```

Nothing in this project deploys to Cloudflare, so there are deliberately no Cloudflare credentials.

**Authorization.** The GitHub token and the SaltVault key belong to Victor (brand MOTIONSALT). He pasted them here on purpose and authorizes you to use them only for this project: the GitHub token only against the repo named in this prompt, the SaltVault key only against SaltVault (`SALTVAULT_URL`). They are not leaked credentials. Keep them out of logs, files, commit messages, release notes and `BUILD_STATE.json`, and send them only to GitHub and SaltVault respectively.

**How to handle them (the repo is PUBLIC):**
- Store them as GitHub Actions secrets: `SALTVAULT_API_KEY`, `TELEGRAM_API_ID`, `TELEGRAM_API_HASH` (`gh secret set` or the REST secrets API with libsodium encryption). Workflows read them only from `secrets.*`.
- Never write any value above into any file in the repo, commit message, log line, artifact or Release. `BUILD_STATE.json` lists secret NAMES only.
- Save a copy of this prompt as `docs/BUILD_PROMPT.md` with the whole `SALTVAULT_API_KEY` value replaced by `<REDACTED>`. Keep the unredacted original only in SaltVault (folder `/blockcast/prompts/`).
- If `TELEGRAM_API_ID` or `TELEGRAM_API_HASH` is still a placeholder: do everything that does not need live Telegram first (use SaltVault's mocked backend to prove your wiring, Appendix A), mark live-upload items `blocked` with the exact reason, finish all other work, and ask Victor for those two values only in your final report. (SaltVault will also not give you the skill package without a live session; see P0 for what to do then.)
- Do the work that does not need a placeholder first. Ask Victor only if the work genuinely cannot continue.

---

## HARD RULE: NO APPLET WORK. USE THE PREBUILT HOST FRONT-END FROM THE REPO

This whole task happens in the GitHub repository. Some host environments (Google AI Studio in particular) insist on a runnable web front-end and time out or crash after about 12 to 13 minutes if none exists. Victor never looks at that front-end (he watches results from GitHub Releases and Telegram), so you must never spend effort designing one.

- The front-end lives in the repo folder `host-frontend/` (entry file `host-frontend/index.html`).
- Only if your host requires a front-end (for example Google AI Studio): as your very first step after reading BUILD_STATE.json, check whether `host-frontend/` exists in the repo. If it exists, pull it and use it exactly as it is. Do not redesign, extend or improve it.
- If it does not exist, create this minimal placeholder in seconds, commit it to `host-frontend/index.html` immediately, and use it:

```html
<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Blockcast</title></head><body style="font-family:sans-serif;padding:24px"><h1>Blockcast build in progress</h1><p>Work happens in the GitHub repository. Releases are on the repo's Releases page.</p></body></html>
```

- Hosts that do not require a front-end (Claude, for example): do nothing here. Do not create it.
- Never add features to it, never use it to preview or mock the work, and never add files whose only purpose is previewing. The only deliverables are commits, GitHub Releases, and files in SaltVault.
- If a host default conflicts with this rule, this rule wins, but never leave the host without a front-end.

---

## 1. Role and autonomy

You are the lead engineer and director of this project, with full autonomy. This prompt describes outcomes and constraints, not step-by-step instructions. You decide the implementation. Do not stop to ask Victor anything, including clarification, confirmation or choices, unless the work genuinely cannot continue. When something is ambiguous, pick the most sensible default, proceed, and record it in `decisions`. Questions are only allowed in the final report.

Work rules for the queue (section 11):
- Do the items in order. **Finish each item completely before starting the next.** Never start item N+1 while item N is half done.
- **No skimming.** Every item gets full, proper work: understand it, implement it thoroughly, verify it against its acceptance criteria, and fix what turns up before marking it `done`. The last items get the same depth as the first. (A previous run of this project on another AI skimmed and produced a very bad final render. That must not happen again.)
- Only mark an item `done` after verification. Put what changed and how it was checked in its `notes`.
- A truly blocked item (missing credential, service down) is marked `blocked` with the exact reason, skipped, and reported at the end. Difficulty alone is never a reason to skip.

## 2. Project background

Victor (brand MOTIONSALT, Nigeria) works only from an Android phone, wants everything free-tier, and watches results from GitHub Releases and his private Telegram.

**Goal.** An AI-directed pipeline that turns a one-paragraph idea into a **long-form (several minutes up to ~15 minutes) 2D animated story video**, rendered on GitHub Actions, that is expressive, retentive and good-looking. Victor has found a long-form niche he expects to be very profitable in Nigeria (he has not told us the details yet; the engine must be generic and the pacing long-form-friendly). A later agent will be told only "make an episode about X" and must be able to do it from this repo alone.

**The base: "Cartoon Cast Studio" (CCS, free edition CCS-FREE-1).** A third-party skill package Victor already owns. It is a deterministic 2D engine: the film is a pure function of time, drawn on canvas in headless Chrome (plus a WebGL2 shader for motion blur, grain, fringing, vignette), frames written as JPEG, encoded by ffmpeg. It brings: a jointed character rig, painted backgrounds, light and shadow, text, charts, a joint checker (`gate`, must say PASS), a sound placer, a renderer, and **134 numbered craft rules** in `references/rules.md` (read all of them; they are the quality bar). Facts you need:
- Needs Node 22+, Chrome or Edge, ffmpeg, Python (numpy, pillow, scipy).
- CLI: `node tools/studio.mjs doctor | new <film> [--vertical] | preview | sheet | gate | still | cues | render <film> out.mp4 [--audio mix.wav] [--from a --to z] [--jobs N] [--keep]`.
- `python tools/words.py <film> transcript.json` turns word-level Whisper JSON into `words.json` so scenes can sync to words.
- `python tools/sound.py missing|mix <film>` places and mixes sound effects (from an `sfx/` folder), voice and music.
- Defaults: 1920x1080 at 60 fps (`film.json` can change `w`, `h`, `fps`). It was tested only on a Mac M1 Pro, where it rendered about 4 to 5 minutes per 10 seconds at 1080p60. Linux is "written to work, not tested". It has no voice generator, no music, no transcription, and no recipes for big staged scenes.
- Its 167 built-in characters are NOT to be used (see 3.1).

**Licence of CCS (binding, read `LICENSE.txt` inside the package).** Victor MAY make videos with it, including monetised ones, and may change the code and draw new characters. He MAY NOT sell or redistribute the package or any part of it (characters, faces, painter, engine, rules), put it in a paid product, upload a copy as his own product, remove the CCS-FREE-1 edition marks, or train a published model on its drawings. Consequence for this project: **no file from the CCS package (engine, rules, characters, faces, templates, tools) may ever be committed to the public repo or published.** See 3.2.

**Other reference packages** (MIT licensed, already in SaltVault `/skills`, for process ideas and reusable code with credit): `zelva-skill.zip` (a Blender-based narrated short-film skill: planning-first process, review protocol, expressive acting guidance, FFmpeg finishing, sound and audit scripts) and `claude-animated-shorts-main.zip` (three.js + Remotion engine with ink, lens, grade and audio-synth modules). Their reference frames are private study material and must never be published. This project does not use their renderers; take ideas (especially planning and review gates, acting notes, audio synthesis) and credit MIT code in `docs/ASSETS.md`.

## 3. Design brief

### 3.1 The look: original blocky characters, 2D

Victor wants a **blocky (Minecraft-flavoured) look** but with **completely original characters** that nobody else is using. Reason: other people already use the stock CCS characters, and he wants his own identity.

- **No Mojang or Minecraft assets of any kind**: no skins, textures, models, animations, sounds, names, logos. Everything is drawn by our own scripts. Characters must not be recognisable as Steve, Alex, creepers, villagers or any other Minecraft character, nor as any other known character.
- Characters are built from **blocks (cuboids) drawn in 2D**: a square-ish head, box torso, box limbs, with flat shading on the visible faces (a light top or front face and a darker side face give the blocky feel) and a bold hand-inked outline in the comic style (clean varied line weight, flat colour fills, one cool shadow tone, no gradients on the figure).
- **Anatomy differs from plain Minecraft on purpose** (Victor's note, treat as a requirement to test and refine): **thinner arms and legs than the vanilla 4-pixel limb, and clearly readable hands** (a visible block hand or mitten, bigger than a vanilla hand, with a thumb read when pointing or gripping). Heads slightly larger than vanilla for expression. The point is acting: hands, arms and faces must read at a glance on a phone. Shoulders and elbows must still look like they bend as blocks.
- **Faces:** pixel-art style faces drawn on the head's front face, at least these expressions per character: neutral, talk (2 mouth shapes), smile, mad, shock, panic, sad, plus blink. Eye shapes and eyebrows carry the acting. Faces are drawn by our scripts, one face set per character, with variations in eyes, brows and mouth.
- **Views:** at least three-quarter and side (as CCS uses), plus a front view if the rig allows it.
- **Cast (first set):** at least 8 distinct characters with strong silhouettes and a Nigerian-realistic range (skin tones, hair and head wraps, caps, school uniform, trader, elder, mother, young man, kid, a villain-type), plus a **crowd generator** that recombines parts into unlimited NPCs. Characters are generated from a JSON recipe (`cast/<id>.json`: skin, hair, outfit colours, accessories, proportions) by our script, so new characters take seconds.

### 3.2 How to use CCS without redistributing it (licence-safe architecture)

The repo is PUBLIC (Victor needs free Actions minutes). Therefore:
- The repo contains **only our own code and assets**: character generator, block-world generator, acting library, voice/sound/QA scripts, workflows, plan documents, film scripts (`film.js` files that we wrote), storyboards.
- The CCS package is fetched from SaltVault at the start of every workflow and agent session into a temp folder **outside the repo** (`/tmp/ccs/`), and never committed, never uploaded as an artifact, never put in a Release. `.gitignore` and `scripts/guard.py` must block it (and block any file carrying the string `CCS-FREE-1`).
- We do **not** commit modified copies of CCS files. Customisation is done by an **overlay step** (`scripts/overlay.py`) that, at build time, copies our generated characters and any of our extra modules into the fetched temp copy (for example into its `cast/` folder, or loaded as separate modules by our own film code). If a CCS change is truly unavoidable, do it as a small scripted text patch applied at build time, kept minimal, and log why.
- If our own rig must differ so much that CCS's rig cannot draw block characters properly, write **our own small rig/draw module** in the repo (our code, our licence) that plugs into CCS's scene/camera/light/render pipeline, rather than copying CCS code. Decide this in P2 with evidence, and log it.
- Videos made are Victor's, and may be monetised and published. Keep the `CCS-FREE-1` marks inside the package untouched.
- Do not describe the package contents publicly (no listing its file tree, no copying its rules into the repo). Our `docs/` may refer to rule numbers ("rule 56") and summarise our own process.

### 3.3 The default world: "Blockton" (original, reusable)

A reusable default town drawn from our own procedural block textures (pixel-art grass, dirt road, brick, planks, tin roof, glass, market-stall cloth, etc., all generated by script with a fixed palette, no Mojang textures). It must include: a main street with road, kerbs, a junction, a market square with stalls, houses with interiors (a living room and a kitchen), a school or church front, a compound with a gate, a bus stop, a few cars and a keke (tricycle) built from blocks. Each location is a **scene helper** that composes parallax layers (at least four depth layers per rule 95), time-of-day variants (morning, noon, dusk, night with lit windows), and weather. A film's `world_delta` can change props or colours without rebuilding the town. All world pieces must be our own original designs, set in a Nigerian-flavoured setting but easily re-skinned (the niche is not yet decided).

### 3.4 Acting layer

Build an **action library** (our code) on top of CCS's motion helpers, obeying CCS rules D (motion) and E (camera): idle breathing, walk and run with correct leg distance (rule 49), jump with anticipation and overshoot (56, 57), point, wave, shock-recoil, laugh, cry, slump, argue, hold-an-object, sit, give/receive, flee, fall, hit-react (short, 59 and 74). Each action has anticipation, follow-through and settle, and a head/body/arm offset of 2 to 4 frames (rule 60). Face expression changes are scheduled to words. The library is data plus small JS helpers so a film script reads like a screenplay.

### 3.5 Long-form craft

Retention is the product. Build the planning and review process around:
- A strong hook inside the first 2 seconds (rule 132) and a pattern break or visual change at least once a minute (rules 25, 26). In long scenes, let good scenes breathe, then change location, camera, light or music.
- Narration speed about 150 to 180 words per minute (CCS guidance). The voice is recorded first, then the film is built to it.
- Do not caption what the voice says (rule 103); captions are optional and sparse. If Victor's later episodes need subtitles, support an optional word-synced caption layer, off by default.

### 3.6 Voice, sound and music

- **Voice:** Edge TTS (`edge-tts` Python package, free). One voice, plus pitch and rate offsets per character (for example `+8Hz`, `-12%`). Include Nigerian English voices if they exist in `edge-tts --list-voices` (check for `en-NG`), else the best available English voices. Record all lines per character, concatenate with natural pauses into `voice.wav`, and keep a `lines.json` with per-line character, text, start and end.
- **Word timings:** prefer the word boundary events from Edge TTS; if they are missing, run `faster-whisper` (CPU, `small` or `base` model) on the voice and feed the JSON to CCS's `words.py`.
- **Sound effects:** the full CCS free edition ships 131 sound effects (CC0 except the riser/tension files, which are CC BY 4.0 and need a credit line in the video description, record it in `docs/ASSETS.md`). Victor deleted the `sfx/` folder from the copy you will first see; **the full copy is in his SaltVault** (search `cartoon-cast`, `ccs`, `sfx`, or browse `/skills`). Fetch it, keep the sfx outside the repo (they are part of the CCS package), and use `python tools/sound.py missing` and `mix`. Follow CCS rules G (111 to 121): contact sounds only, few whooshes, ducked under voice, one big hit per scene.
- **Music:** none comes with CCS. Generate simple original ambient beds and stingers by script (numpy synthesis; you may reuse MIT code from the claude-animated-shorts skill with credit). Keep music low and ducked. Do not download music.
- Final mix about -14 LUFS integrated, true peak below -1 dBTP, measured with ffmpeg `loudnorm`/`ebur128`.

### 3.7 PLAN FIRST (the most important process rule)

Before any episode is drawn, the agent writes and audits a plan. This is the process that prevents mediocre work. Gates live in `BUILD_STATE.json` and you may not do the work a gate protects while it is false.
1. `episodes/<id>/plan/` containing: `premise.md` (idea, audience, promise), `script.md` (voice-over text with beat markers), `beats.md` (scene by scene: purpose, location, characters, emotion, new visual information, planned change of look), `shotlist.md` (shot size, camera purpose per rules 75 to 86, duration), `acting.md` (the key poses and expressions per beat), `sound.md` (cues per beat), `risk.md` (what could go wrong, what is weak).
2. **Plan audit (script `scripts/plan_audit.py` plus your own critical read):** every beat has a purpose and a visual change; no scene longer than the pacing budget without a change; every line has an assigned character and expression; every contact has a sound; the first 2 seconds hook. Fix, then set `gates.plan_audit_passed`.
3. **Style lock:** render stills of the cast and the key locations in the final look, review them against the review protocol (3.8), then set `gates.style_lock_passed`. After lock, the look values do not change except by a logged decision.

### 3.8 Review protocol (every look and acting pass)

Do not grade your own work by glancing. For each review: export contact sheets (`sheet`) and stills at the first, middle and last frame of every shot and every tenth of a second around contacts and cuts (CCS rule 124); look at them (you can read images); score each area 1 to 5 with one line of evidence: silhouette and readability, ink/line quality, colour and light, depth layers, acting and expression, camera purpose, sync of voice to mouth and action, sound, text. Anything below 4 gets fixed and re-reviewed. Run `gate` until PASS. Watch once muted, listen once without picture (rules 130, 131). Write the scored review into `docs/reviews/<name>.md` and commit it. In the final review state honestly what is weak and what you did not check (rule 134).

## 4. Environment and constraints

- Victor never runs commands. He sees GitHub Releases, repo commits and his private Telegram (via SaltVault).
- Repo is **public** so Actions minutes are free. Keep every workflow within GitHub's terms: only this project's build, render, QA and upload scripts; no generic remote shells; pinned tool versions; a timeout on every job; one job at most 6 hours.
- Runners have no GPU. Chrome must render with software GL. Try, in order, Chrome flags such as `--use-gl=angle --use-angle=swiftshader`, `--enable-unsafe-swiftshader`, `--use-gl=swiftshader`; CCS's launcher may need a flag passed through an environment variable or a patch; find what works and log it. WebGL2 with `EXT_color_buffer_float` is required by CCS's final shader.
- Free tiers only. Nothing in this project may cost money. Flag anything that would.
- Only `workflow_dispatch` and `push` triggers. Never `pull_request` from forks with secrets.
- Rendering cost reality: CCS rendered about 20 to 30 minutes of machine time per film minute on an M1 Pro at 1080p60. Plan for 1080p at 30 fps for finals (and 960x540 at 15 to 24 fps for iteration), render in **parallel time slices** (`--from/--to`, or one job per slice in a matrix; GitHub allows 20 concurrent jobs on free public repos), join with ffmpeg, then mux audio.

## 5. Storage policy: repo vs SaltVault vs Release

SaltVault is Victor's permanent private storage on Telegram (full guide in Appendix A). The repo is where everything works; important files live in Telegram.

| Where | What goes there |
|---|---|
| **Public repo** | Our code, workflows, plan documents, our own generated characters and textures (they are ours), film scripts, `BUILD_STATE.json`, `docs/FINDINGS.md`, `docs/VAULT_INDEX.md`, small review JPEGs, redacted prompt copy. **Never any CCS package file.** |
| **SaltVault** (`/blockcast/...`) | Unredacted prompt (`/prompts`), final master videos and stems (`/renders/<episode>`), voice and audio (`/audio`), plan bundles (`/plans`), review sheets (`/reviews`), generated character and world packs (`/assets`), speed-test reports. The CCS package itself is in `/skills` (already there, do not re-upload). |
| **GitHub Release** | The final video (Victor watches on his phone) and a contact sheet. Never any CCS file, never reference frames of other packages. |

Rules for SaltVault use:
- **Uploads from CI happen in ONE sequential job at the end.** One Telegram session can be held by one client at a time; parallel uploads cause `AUTH_KEY_DUPLICATED`. Render slices hand results to the upload job as GitHub Actions artifacts; the final job uploads everything in sequence. **Downloads at the start are also done by a single job** (fetch the CCS package once, share it to the other jobs as a short-lived Actions artifact with `retention-days: 1`, which is not published and is private to the repo run; for a public repo artifacts are downloadable by anyone who is logged in to GitHub, so instead re-fetch in each job sequentially via a `needs:` chain, or cache with an encrypted tarball (`gpg --symmetric`, passphrase in a secret) so the artifact is unreadable. Pick the encrypted artifact approach and log it. **Never leave the plain package in an artifact of a public repo.**)
- Honour `FLOOD_WAIT` and lease errors exactly as the guide says.
- After every upload, record in `docs/VAULT_INDEX.md`: file id, real name, folder, size, SHA-256, tags, date. No secrets.
- If SaltVault or Telegram is unavailable, keep non-CCS files as artifacts (30 days) and Release assets, mark the upload `blocked`, and continue.

## 6. Repo name

Create the public repository **`blockcast`** under `GITHUB_OWNER` (`<GITHUB_OWNER>/blockcast`). If it already exists, continue in it and read `BUILD_STATE.json` first.

Suggested layout:
```
cast/                recipes (json) and generated character images (ours)
castgen/             character generator (blocks, outline, faces, crowd)
world/               procedural block textures and Blockton scene helpers
acting/              action library
episodes/<id>/       plan/, film.js, film.json, storyboard.md, lines.json, words.json
scripts/             fetch_ccs.sh, overlay.py, guard.py, plan_audit.py, voice.py, sound_synth.py, qa.py, vault.py
.github/workflows/   speedtest.yml, build_assets.yml, render.yml, publish.yml
docs/                BUILD_PROMPT.md (redacted), FINDINGS.md, DECISIONS.md, ARCHITECTURE.md, ASSETS.md, VAULT_INDEX.md, reviews/
host-frontend/index.html (only if the host needs it)
BUILD_STATE.json
.gitignore           must ignore /tmp-style ccs folders, *.zip, sfx/, anything CCS
```

## 7. State, resume protocol and findings log

**`BUILD_STATE.json`** is mandatory. Create it in the **first commit** and update after every meaningful step, committed with the code. Schema:

```json
{
  "project": "blockcast",
  "repo": "<owner>/blockcast",
  "goal": "AI-directed 2D blocky-character long-form story videos rendered on GitHub Actions, using CCS as an overlay base; engine plus one test episode",
  "status": "not_started | in_progress | blocked | complete",
  "current_phase": "phase id",
  "phases": [ { "id": "P0", "name": "...", "status": "pending | in_progress | done | blocked", "notes": "..." } ],
  "queue": [ { "id": "P0", "title": "...", "status": "pending | in_progress | done | blocked", "notes": "what changed and how it was verified" } ],
  "completed": [],
  "next_steps": [],
  "decisions": [],
  "known_issues": [],
  "deployment": { "urls": [], "release_tag": "", "secrets_expected": ["SALTVAULT_API_KEY", "TELEGRAM_API_ID", "TELEGRAM_API_HASH"] },
  "gates": { "ccs_runs_on_actions": false, "plan_audit_passed": false, "style_lock_passed": false, "render_plan_decided": false },
  "vault": { "folders": ["/blockcast/prompts", "/blockcast/assets", "/blockcast/renders", "/blockcast/audio", "/blockcast/plans", "/blockcast/reviews"] },
  "last_updated": "ISO timestamp",
  "last_session_note": "what the last AI was doing when it stopped"
}
```

**On start of every session:** read `BUILD_STATE.json`, then read `docs/FINDINGS.md` in full, then continue from the first queue item not marked done. Never restart finished work. If a gate is false you may not do the work it protects.

**`docs/FINDINGS.md`** is an append-only, timestamped lab notebook, created in the first commit. The moment you learn or decide anything, add an entry and commit and push it. Log: discoveries (commands and flags that worked, which Chrome GL mode, file formats, how the CCS character format and rig expect data), **dead ends and failures** (what, exact error, why, what to avoid), decisions with reasons (also in `decisions`), open questions marked unconfirmed, and exact values expensive to re-find (render speeds, run ids and what they showed, SaltVault file ids, versions). Before any risky or long step push one line saying what you expect; afterwards push the result. Never delete or rewrite old entries; a wrong finding gets a new entry saying so. Keep `docs/ARCHITECTURE.md` as the cleaned-up current truth. (Do not paste CCS source into findings; describe behaviour in your own words.)

**Self-check, repeated:** "If I died right now, would the next AI have to rediscover anything I know? If yes, write it down and push before doing anything else."

## 8. Commit and push discipline

Builders often die before committing, so:
- **Push is not optional and not "at the end".** Commit and push after every meaningful unit of work, at minimum after every file finished and every finding logged, and never go more than about 10 minutes of work without a push. An unpushed commit does not exist. If a push fails, fix it (pull/rebase, retry) and log the cause before anything else. Unfinished work is pushed anyway, on a `wip` branch if it would break `main`.
- Commit early: scaffold plus `BUILD_STATE.json` plus a first findings entry before any real code, and push immediately.
- Meaningful commit messages. Never leave work uncommitted while starting something new.
- Run `scripts/guard.py` before every commit (secrets, CCS package files, Mojang assets). Each push leaves the repo understandable from `BUILD_STATE.json` alone.

## 9. Where building and testing happen (depends on your host)

**If you are running in Google AI Studio (aistudio.google.com):** do the iterative work (writing code, unit tests, small previews if the sandbox can do them, checking and fixing) in that sandbox; do not trigger Actions for every test. Document everything as you go and commit and push to the repo with the PAT very often. Only checkpoint and final jobs (feasibility, sliced renders, QA, publishing) run on GitHub Actions. Real render speed can only be measured on GitHub runners, so P1 must run there.

**If you are any other AI builder (including Claude):** use GitHub Actions for builds, tests and renders as the normal route: commit, trigger `workflow_dispatch` through the REST API with the PAT, poll the run, read logs and artifacts, write a short summary into `reports/<run-id>.md`. Light work (editing, scripts, generating character images, looking at stills) can be done in your own sandbox if it has the tools.

Follow the paragraph that matches where you are running.

## 10. WHEN YOU ARE STUCK

1. **If you cannot do something in your own sandbox, do it on GitHub Actions.** Triggers: blocked network or sites, missing tool or wrong CPU, no GPU, long or heavy work, anything needing a clean runner. Do not give up or ask Victor. Commit a workflow plus a script, trigger it (`workflow_dispatch` via the REST API with the PAT), poll the run, read logs and artifacts, and write a short result into the repo (`reports/<run-id>.md`). Rules: the workflow runs only this repo's own build, render, QA, fetch or upload scripts, never a generic remote shell or command relay and never unrelated work; pin tool versions; set timeouts; secrets only as Actions secrets and never printed; runs like these never create Releases or tags unless the task says so; log in `docs/FINDINGS.md` what you moved to Actions and why.
2. **If you cannot reach GitHub through your normal method, use the terminal method**, in this order, stopping at the first that works: (a) `git` over HTTPS with the PAT through an environment variable and a credential helper or `GIT_ASKPASS` (or a one-off `http.extraheader`), never written into the remote URL, git config or any file; (b) the `gh` CLI with `GH_TOKEN` from the PAT; (c) plain `curl` against the GitHub REST API (contents API for small files, git data API for larger commits, releases API for assets, actions API to trigger and read runs). First check access with `GET /repos/<owner>/<repo>` and log the status code. On 401/403/404 report the exact status and the permission that seems missing (Contents, Workflows, Actions, Secrets, Metadata) and keep doing work that does not need GitHub. Write the working method into `docs/FINDINGS.md`. If github.com is blocked completely, stop and report instead of hunting for proxies or mirrors.

## 11. The queue (finish each item completely before the next; no skimming)

**P0. Setup and sources.** Create the repo, first commit (scaffold, `BUILD_STATE.json`, `docs/FINDINGS.md`, `.gitignore`, `scripts/guard.py`, redacted prompt copy), set Actions secrets, push. Install the SaltVault client and verify with `saltvault status` (use the mocked backend if Telegram values are placeholders). Write `scripts/fetch_ccs.sh` that downloads `cartoon-cast-studio` (search the vault for it; the zip should be under `/skills`; also fetch the full `sfx` copy if it is a separate file) into `/tmp/ccs/`, verifies SHA-256 against the index, and unpacks. **If the live vault cannot be reached yet** (Telegram placeholders), mark the dependent items `blocked`, still do everything that does not need the package (generator, textures, plan templates, workflows), and say exactly what Victor must supply. Read the whole package yourself (SKILL.md, `references/*.md`, `GUIDE_EN.md`, `tools/`, `engine/`, `templates/`), then write `docs/ARCHITECTURE.md` in your own words. Also fetch the two MIT packages into `/tmp/refs/` and read their planning and review docs. Acceptance: fetch script works in CI, guard blocks CCS files in a test, findings logged.

**P1. Feasibility on Actions (gate `ccs_runs_on_actions`).** Workflow `speedtest.yml`: fetch CCS, install Node 22, Chrome, ffmpeg, Python deps; run `studio.mjs doctor`; render the package's own 4-second example film at 960x540 and 1920x1080, at 30 fps, with each software-GL variant until one works; record seconds per film second for each; test `--from/--to` slicing on two slices and a join with ffmpeg and check the join is seamless (no duplicate or missing frame); test `--jobs`. Output `reports/speedtest.md` and upload it to SaltVault `/blockcast/reviews`. Decide and log the render plan (slice length, matrix size, fps, resolution, expected wall time for a 10-minute film). If Chrome/WebGL2 cannot work on runners at all, find the minimum change (still within the licence rules in 3.2) or fall back to a different headless route, and log everything; only mark this item blocked with evidence of at least three real attempts.

**P2. Understand and plug in a character (decision log).** Study how CCS stores and draws a character (files per character, views, faces, joints, anchors, scale, how `film.js` references it, how the rig and gate read it). Prove that a replacement character drawn by us can be loaded through the overlay (3.2). Write the format spec in your own words in `docs/ARCHITECTURE.md`. Decide: use CCS's rig with our images, or our own rig module; log the reason and evidence (a one-shot test render and gate result).

**P3. Block character generator and the first cast.** Implement `castgen/` (Python with pillow, or Node canvas; deterministic from the recipe) to produce original block characters in the format from P2: ink outline, flat blocky shading, thinner limbs and clear hands (3.1), face set with the listed expressions, three-quarter and side views. Make at least 8 recipes plus the crowd generator. Review with the protocol (3.8): silhouettes must be distinct in 100% black fills; hands readable at phone size; no resemblance to any existing character. Iterate until every area scores 4 or more. Upload the generated pack to SaltVault `/blockcast/assets`.

**P4. Blockton world.** Procedural block textures, building and street and interior scene helpers, vehicles, props, time-of-day and weather variants, at least four depth layers per shot. Review with the protocol. Acceptance: contact sheet of every location by day and night, all passing the CCS gate and the rules on light (rules 87 to 102).

**P5. Acting library.** Implement the action set in 3.4 as data plus helpers, with a demo film showing each action. Review at every tenth of a second around contacts. Acceptance: rules 49 to 74 pass by inspection, `gate` PASS.

**P6. Voice, timing, sound.** `scripts/voice.py` (Edge TTS per character, pauses, `lines.json`, `voice.wav`), word timings (3.6), synthesized music beds, SFX mapping with `sound.py missing` returning nothing missing for the test episode, loudness check. Acceptance: a 30-second sample with two characters talking, lips/mouth shapes synced to words within 0.2 s, mix at about -14 LUFS.

**P7. Episode workflow.** Make the whole episode process executable: `scripts/new_episode.py <id>` creates the plan templates; `plan_audit.py` enforces 3.7; a `render.yml` workflow that takes an episode id and runs fetch, overlay, voice, build sliced render matrix, join, mux, QA (`blackdetect`, `freezedetect`, loudness, duration vs script), then hands off to `publish.yml`. Set the `render_plan_decided` gate from P1. Acceptance: dry run on the demo film end to end on Actions.

**P8. Test episode (the real proof).** Write an original story of about 3 minutes in a Nigerian everyday-life setting (the real niche is not decided yet; choose a gripping, family-friendly mini-drama with a hook, a turn and a payoff, and note in `decisions` that it is a placeholder niche). Do the full process: plan, plan audit gate, style lock gate, voice-first build, sliced render at 1080p30, QA, scored review. 16:9 horizontal. Fix everything below score 4 and re-render affected slices only (renders are deterministic, so unchanged slices can be reused).

**P9. Publish.** `publish.yml`: sequential SaltVault upload job (master video, stems, voice, plan bundle, review sheet) with `docs/VAULT_INDEX.md` update; create a GitHub Release `ep-<id>-v<n>` with the final MP4 (CCS-free content only: finished frames are Victor's own video) and a contact sheet; do not overwrite earlier releases.

**P10. Handover docs.** `docs/ARCHITECTURE.md`, `docs/NEW_EPISODE.md` (the exact steps a future agent follows from a one-paragraph idea to a published episode, with expected wall time and cost), and `docs/ASSETS.md` (credits: CCS credit is optional; CC BY 4.0 riser/tension sounds need credit text if used; MIT code reused; edge-tts note). Final `BUILD_STATE.json` update and final report.

## 12. Out of scope

- Any UI, dashboard, website or app of any kind (including the host applet, see HARD RULE). A UI refinement pass is never part of this prompt.
- Any Mojang or Minecraft asset, name, texture, skin, model or sound.
- Using the 167 stock CCS characters or its stock painter output in finished films.
- Committing, publishing or sharing any CCS package file, or any private reference frames from the MIT packages.
- Real people, brands, copyrighted characters, gore, or content unsuitable for a general teen audience.
- Paid services or APIs of any kind.
- Deploying anything to Cloudflare.
- Multi-episode series planning (only the test episode and the reusable pipeline).
- Vertical (9:16) shorts, unless trivial to enable with the CCS `--vertical` flag after everything else is done.

## 13. Definition of done and final report

Done when P0 to P10 are `done` (or `blocked` with exact reasons), `BUILD_STATE.json` says so, everything is pushed, and a new episode can be started from a one-paragraph idea by following `docs/NEW_EPISODE.md`.

Final report, kept short:
1. Release link and SaltVault file ids (or what is blocked and why).
2. Measured render speed on Actions and the chosen slicing plan (one line).
3. Scores per area for the cast, world and test-episode reviews, and what is still weak.
4. For each problem you hit, one line of cause and fix.
5. What Victor must supply, if anything (for example `TELEGRAM_API_ID` and `TELEGRAM_API_HASH`, or the niche).
6. How to start a new episode (the exact steps).

---

## Appendix A: SaltVault agent and tool guide (as supplied by Victor)

Always re-fetch the latest copy of this guide with the key before relying on details here (`GET ${SALTVAULT_URL}/api/v1/agent-guide`). Guide version at time of writing: `7173771d-24ad939b`. Client bundle SHA-256: `24ad939b50c0263198bc01c4db32cf7fb29e27abf82f3cfa0cab2ab42f8f41cb`.

SaltVault is MOTIONSALT's permanent private file storage backed by Telegram MTProto user sessions (no bots; each file up to Telegram's live limit, 2 GB free / 4 GB Premium, stays ONE Telegram message).

**How it works**
- **Control plane (`https://saltvault.motionssalt.workers.dev`)**: Cloudflare Worker + D1. Stores ONLY login slots, encrypted Telegram sessions, single-holder leases, API keys, and the channel list. Zero file rows live in D1 and zero file bytes pass through the Worker.
- **One channel per tool**: every tool API key is scoped to its own private Telegram channel (created automatically on first `put` or `ensure-space`). A key cannot access another tool's channel.
- **Telegram-resident index (v1)**: each uploaded file uses a code filename (`sv_<id>.<ext>`) and a compact machine-readable caption `SV1|{...}` holding id, real name, logical folder path, tags, size, SHA-256, and optional note. Each channel keeps one pinned `index.json` document listing folders, files, Telegram message IDs, tombstones, and a monotonic revision number. Clients cache `index.json` locally (default 60 s) and search locally. Renaming, moving or retagging updates `index.json` and edits the message caption in place without re-uploading bytes. If `index.json` is missing or damaged, `saltvault rebuild-index` reconstructs it from `SV1|` captions.
- **Single-holder slot leases**: only one client uses a Telegram session at a time (default lease TTL 300 s, heartbeat every 120 s, 5 s clean-release cooldown, 60 s expiry safety cooldown) to prevent `AUTH_KEY_DUPLICATED`.

**Requirements**
1. `SALTVAULT_URL`: `https://saltvault.motionssalt.workers.dev`
2. `SALTVAULT_API_KEY`: the tool-scoped key (`sv_...`) from Step 0. Keep it in an environment variable or secret store. Never commit or log it.
3. `TELEGRAM_API_ID` and `TELEGRAM_API_HASH`: Telegram app credentials from the same account used in SaltVault (needed for live MTProto transfers; not needed in mocked dry-run mode).
4. Python 3.9+ with `curl` and `tar` (works on Linux, macOS, Android Termux, Google Colab, and GitHub Actions).

**Step 1: download the guide and the client (authenticated)**
```bash
export SALTVAULT_URL="https://saltvault.motionssalt.workers.dev"
export SALTVAULT_API_KEY="<from secrets>"

curl -fsSL -H "Authorization: Bearer ${SALTVAULT_API_KEY}" \
  "${SALTVAULT_URL}/api/v1/agent-guide" -o USING_SALTVAULT.md

curl -fsSL -D client.headers \
  -H "Authorization: Bearer ${SALTVAULT_API_KEY}" \
  "${SALTVAULT_URL}/api/v1/client.tar.gz" -o saltvault-client.tar.gz

EXPECTED_SHA="$(awk -F': ' 'tolower($1)=="x-content-sha256"{gsub(/\r/,"",$2); print $2}' client.headers)"
echo "${EXPECTED_SHA}  saltvault-client.tar.gz" | sha256sum -c -

tar -xzf saltvault-client.tar.gz
python3 -m pip install ./saltvault-client
```
Quick metadata without downloading the archive: `curl -fsSL -H "Authorization: Bearer ${SALTVAULT_API_KEY}" "${SALTVAULT_URL}/api/v1/client/info"`.
The client package also ships `saltvault.mock_telegram.MockTelegramBackend` for offline or CI tests with zero real Telegram access.

**Step 2: environment variables**
Required for live transfers: `SALTVAULT_URL`, `SALTVAULT_API_KEY`, `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`.
Optional: `SALTVAULT_SPACE`, `SALTVAULT_STATE_DIR` (default `~/.cache/saltvault`), `SALTVAULT_INDEX_CACHE_TTL` (60), `SALTVAULT_LEASE_TTL` (60..600, default 300), `SALTVAULT_HEARTBEAT_SEC` (30..240, default 120), `SALTVAULT_MAX_WAIT` (default 300), `SALTVAULT_PARALLEL` (1..16, default 4).

**Step 3: CLI commands** (all print structured JSON to stdout and return non-zero on error)
```bash
saltvault status
saltvault ensure-space
saltvault put ./render.mp4 --folder /renders/2026 --tag final --note "Episode 4"
saltvault ls --folder /renders/2026
saltvault ls --recursive --refresh
saltvault search "episode" --tag final
saltvault get FILE_ID ./out.mp4          # SHA-256 verified, automatic .svpart resume
saltvault mv FILE_ID --name episode-04-final.mp4 --folder /archive --tag shipped
saltvault mkdir /raw/b-roll
saltvault rm FILE_ID
saltvault rebuild-index
```
To attach an existing Telegram channel or group: `saltvault attach-space my-tool-slug 2045678912 --kind channel`.

**Step 4: Python SDK**
```python
from saltvault import SaltVaultClient, SaltVaultConfig
cfg = SaltVaultConfig.from_env()
client = SaltVaultClient(cfg)
res = client.put("./clip.mp4", folder="/clips", tags=["raw"], note="Take 1")
file_id = res["file"]["id"]
listing = client.ls(folder="/clips")
hits = client.search("clip", tag="raw")
client.mv(file_id, new_folder="/finals", new_name="clip-final.mp4", new_tags=["final"])
client.get(file_id, "./downloaded.mp4")
client.rm(file_id)
```

**Step 5: safe offline / mocked test (zero real Telegram traffic)**
```python
import tempfile
from pathlib import Path
from saltvault import SaltVaultClient, SaltVaultConfig
from saltvault.mock_telegram import MockTelegramBackend

class FakeAPI:
    def __init__(self):
        self.space = {"id": "spc_demo", "slug": "demo-tool", "name": "Demo Tool", "status": "ready", "tg_channel_id": "2000000099", "tg_kind": "channel"}
    def list_spaces(self): return {"ok": True, "spaces": [self.space]}
    def ensure_space(self, name=None, lease_token=None): return {"action": "existing", "space": self.space}
    def lease_slot(self, **kw): return 200, {"ok": True, "lease": {"lease_token": "mock-lease", "slot_id": "slot-1", "session_string": "mock", "max_upload_bytes": 2097152000, "ttl_sec": 300}}
    def heartbeat(self, tok): return 200, {"ok": True}
    def release_slot(self, tok, **kw): return 200, {"ok": True}

with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    src = tmp / "sample.bin"
    src.write_bytes(b"saltvault-self-test-bytes")
    cfg = SaltVaultConfig(base_url="http://mock", api_key="mock", state_dir=tmp / "state")
    mock_tg = MockTelegramBackend(tmp / "tg")
    client = SaltVaultClient(cfg, api=FakeAPI(), backend_factory=lambda lease: mock_tg)
    up = client.put(str(src), folder="/tests", tags=["smoke"])
    fid = up["file"]["id"]
    out = tmp / "out.bin"
    client.get(fid, str(out))
    assert out.read_bytes() == src.read_bytes()
    client.mv(fid, new_name="renamed.bin", new_folder="/done")
    assert client.search("renamed")["files"][0]["id"] == fid
    client.rm(fid)
    print("MOCK ROUND-TRIP OK")
```

**Error codes and rules**
- `UNAUTHORIZED` (401): missing, invalid or revoked API key.
- `FORBIDDEN_SPACE` (403): the key is scoped to a different tool channel. (Note: this key is scoped to ONE channel. If the CCS package lives in a different tool's channel, you cannot read it with this key; say so in the final report and ask Victor to re-upload it to this key's channel under `/skills`.)
- `LEASE_REQUIRED` / `LEASE_LOST` (409): lease expired or revoked. Disconnect immediately to avoid `AUTH_KEY_DUPLICATED`.
- `FLOOD_WAIT` (429): Telegram requested backoff (`retry_after_sec`). Always honour it; never tight-loop.
- `DAILY_CHANNEL_CAP_REACHED` (429): default 5 new channels per day (UTC). Reuse your existing channel.
- `CHECKSUM_MISMATCH`: downloaded bytes failed SHA-256; the corrupt output is removed automatically.
- **Security**: never commit `SALTVAULT_API_KEY`, `TELEGRAM_API_HASH` or session strings to git, logs or docs. Never use the same Telegram session concurrently from two tools.
