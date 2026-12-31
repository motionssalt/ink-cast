# INKCAST: master build prompt (round 1)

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

**Authorization.** The GitHub token and the SaltVault key belong to Victor (brand MOTIONSALT). He pasted them here on purpose and authorizes you to use them only for this project: the GitHub token only against the two repos named in this prompt (`GITHUB_REPO` and `OLD_REPO_TO_DELETE`), the SaltVault key only against SaltVault (`SALTVAULT_URL`). They are not leaked credentials. Keep them out of logs, files, commit messages, release notes and `BUILD_STATE.json`, and send them only to GitHub and SaltVault respectively.

**How to handle them (the repo is PUBLIC):**
- Store them as GitHub Actions secrets: `SALTVAULT_API_KEY`, `TELEGRAM_API_ID`, `TELEGRAM_API_HASH` (`gh secret set` or the REST secrets API with libsodium encryption). Workflows read them only from `secrets.*`.
- Never write any value above into any file in the repo, commit message, log line, artifact or Release. `BUILD_STATE.json` lists secret NAMES only.
- Save a copy of this prompt as `docs/BUILD_PROMPT.md` with the whole `SALTVAULT_API_KEY` value replaced by `<REDACTED>`. Keep the unredacted original only in SaltVault (folder `/inkcast/prompts/`).
- If `TELEGRAM_API_ID` or `TELEGRAM_API_HASH` is still a placeholder: do everything that does not need live Telegram first (use SaltVault's mocked backend to prove your wiring, Appendix A), mark live-upload items `blocked` with the exact reason, finish all other work, and ask Victor for those two values only in your final report. (SaltVault will also not give you the skill package without a live session; see P0 for what to do then.)
- Do the work that does not need a placeholder first. Ask Victor only if the work genuinely cannot continue.

---

## HARD RULE: NO APPLET WORK. USE THE PREBUILT HOST FRONT-END FROM THE REPO

This whole task happens in the GitHub repository. Some host environments (Google AI Studio in particular) insist on a runnable web front-end and time out or crash after about 12 to 13 minutes if none exists. Victor never looks at that front-end (he watches results from GitHub Releases and Telegram), so you must never spend effort designing one.

- The front-end lives in the repo folder `host-frontend/` (entry file `host-frontend/index.html`).
- Only if your host requires a front-end (for example Google AI Studio): as your very first step after reading BUILD_STATE.json, check whether `host-frontend/` exists in the repo. If it exists, pull it and use it exactly as it is. Do not redesign, extend or improve it.
- If it does not exist, create this minimal placeholder in seconds, commit it to `host-frontend/index.html` immediately, and use it:

```html
<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Inkcast</title></head><body style="font-family:sans-serif;padding:24px"><h1>Inkcast build in progress</h1><p>Work happens in the GitHub repository. Releases are on the repo's Releases page.</p></body></html>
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

## 1b. NEVER STALL, NEVER LOSE WORK (hard rules)

Victor's earlier runs stalled for hours on avoidable hesitations and rendered nothing. Rules:
- **Every session must end with pushed commits and a rendered result.** A session that has not rendered anything yet renders the smallest possible thing first (see P2: a 10-second clip), and every later session renders something new before it finishes, even if only a preview of the shots that exist so far.
- **Render even without Actions.** If Actions is unavailable or slow, render previews in your own sandbox (960x540, 15 to 24 fps, a few seconds at a time), and commit the evidence: stills and contact sheets to `previews/` on a branch named `previews` (never on `main`, so history stays small), and small preview videos (under 10 MB each, 540p) to the same branch. Full-size renders and masters go to SaltVault and to a Release, never into git history.
- **Commit and push work in progress constantly** (section 8), including half-finished work on a `wip` branch. If the work is not pushed it does not exist.
- **Decide, do not wait.** When something is unclear, use the default stated in this prompt or the sensible one, write it in `decisions`, and continue. Known sticking points and their decisions: (a) "the package may not be committed": settled, see 3.2, encrypted files are allowed; (b) Telegram values are placeholders: use the mocked backend, continue, report at the end; (c) no separate checker agent available: do the clean-context pass and log it; (d) a needed asset or sound is missing: create it (3.7, 3.6), never stop; (e) something fails: try three genuinely different approaches, log each in `docs/FINDINGS.md`, then take the best fallback and move on.
- **Stall watchdog.** If about 20 minutes pass without a push or a render, stop what you are doing, push everything, render the smallest useful thing, and log what blocked you.
- Do not spend turns explaining or asking permission. Act.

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

### 3.1 The look: original characters in the engine's own ink style

Victor's first idea was blocky Minecraft-style characters; he **dropped it**: blocks look ugly. He then saw characters made with the CCS painter and rig and loved them. The target look is exactly that engine look: **a big round blank-ish head, a small body, thin black ink limbs that bend smoothly at jointed elbows and knees, round hands and feet, soft light, floor shadows, slight grain and motion blur.** Victor's own words: "the rendering is nice, the generated one is not too cartoonish." **Do not change the engine's rendering, lighting, ink or limb behaviour.** The limbs are drawn by the engine's rig at run time (a character image set only has head and torso pieces plus faces); keep it that way, since the bending limbs are what he wants.

What must be ORIGINAL and different from every stock character (others use the stock ones; Victor wants his own identity):
- **Faces.** Do not use the six stock faces. Draw our own face set (original eyes, brows, mouth shapes, personality, a recognisable "Inkcast" face language: for example simple dot or bean eyes with expressive brows and a distinct mouth style, plus small signature details such as cheek marks). CCS takes six transparent PNGs named `smile talk mad shock panic dead` (876x574 pixels, RGBA) from its `painter/faces/` folder; we generate our own six at the same size with a script (`castgen/faces.py`, Pillow or Cairo, hand-drawn feel with wobble and variable line width), plus the extra expressions the story needs (sad, sleepy, smirk, blink, worry) if the painter's list can be extended by a build-time scripted patch of the temp copy (see 3.2), else as extra overlays composited by our own code. Draw them fresh; never trace or recolour the stock faces. Per-character variation is allowed (different eye spacing, brows, mouth width) so each cast member reads as a person.
- **Proportions.** Victor's note on the first test render: **the body is too thin and the head should be a little bigger.** The painter has `bodyw` (width), `bodyh` (height) and `headk` (head size) settings; the sample used the defaults (`headk` about 0.96, `bodyw` about 0.45 to 0.5). Set our house proportions with evidence (a contact sheet comparing at least three variants): larger `headk` (try 1.1 to 1.3), wider body (`bodyw` roughly 0.6 to 0.8, plus `belly` or a coat where it helps), and keep the limbs thin so the rubbery bend still reads. Lock the proportions after review. Kids get a bigger head and shorter body than adults; elders can be rounder.
- **Skin tone.** The stock heads and hands are a pale blank colour with no skin-tone option. Nigerian characters need a range of brown skin tones (light brown to deep brown). Implement our own tint step (`castgen/tint.py`) that recolours only the skin areas (head image, hands) of the generated pieces, keeping ink lines, hair, eyes and clothes untouched, using the same skin-detection idea the painter uses (a big bright patch near the head, plus the engine's hand colour). Test that the tint works with the engine's hand drawing; if hands are drawn by engine code in a fixed colour, find the least invasive build-time way to change it (the engine can take colours in `film.js` or the character data), and log it.
- **Hair, hats, clothes, accessories** come from the painter's settings (`hairfn` short_sides, swept, parted, pigtails, curls, shaggy, none; `hat`; `shirt`, `coat`, `apron`, `tie`, `vest`, `sash`, `stripes`, `plaid`, etc.; `python painter/draw.py --options` lists them). CCS rule: change at least three things from the base character. **The painter keeps details of the base character it copies** (in the first test, the base's shirt stripes and bob hair remained when shirt colour and `pigtails` were set): set unwanted details to `null` or `false` explicitly and check the result. Choose base characters ("like") that are close to what we want and use the plainer ones. Our Nigerian-realistic range: school uniform, trader, market woman with a head tie (check what the painter offers; if it lacks something such as a gele or an agbada, say so in `docs/FINDINGS.md` and add it by our own overlay art drawn in the same ink style on top of the hat/head layer), mother, young man, kid, elder, a villain type.
- Characters come from recipe files in the repo (`cast/<id>.json`, the painter's `people.json` format plus our `skin`, `face_set` and `proportions` fields). Painting takes about 20 to 40 seconds per character on two CPU cores. The painter must run at build time (3.2). Make **at least 8 distinct characters** and a **crowd generator** that makes many background people from a few random recipe seeds.

Reference of what a test render looked like (so you know the target): two small characters standing on a plain floor against a warm cream background. A boy with a swept dark fringe, a striped top and thin black ink legs, one arm bent up to wave, with a round hand. A girl in a pink spotted top with a bob, tilted, one arm bent forward, knees bent, round black hand and foot dots. Heads big and white, each with a small ear disc, a smile and eye lines; soft shadows on the floor, slight vignette and grain. The look of the ink outline and the shading is the style to keep.

### 3.2 How to use CCS without redistributing it (licence-safe architecture)

The repo is PUBLIC (Victor needs free Actions minutes). Therefore:
- The repo contains **only our own code and assets**: our face generator, skin tint step, character recipes (json), acting library, scene/world scripts, film scripts (`film.js` files that we wrote), voice/sound/QA scripts, workflows, plan documents, storyboards.
- **How the package reaches every job without any stall (decided by Victor, do not re-debate):** the package is kept in the repo **only as an encrypted file**. In P0, fetch the package (and the full `sfx` copy) from SaltVault once, make `vendor/ccs.tar.gz.gpg` and `vendor/ccs-sfx.tar.gz.gpg` with `gpg --symmetric --cipher-algo AES256 --batch --pinentry-mode loopback --passphrase-file`, using a random passphrase of at least 40 characters that you generate yourself. Store that passphrase as the Actions secret `CCS_PASSPHRASE` and also in SaltVault `/inkcast/keys/ccs-passphrase.txt` (private) so a later session can get it, and never write it into the repo, logs or `BUILD_STATE.json`. **Committing these two encrypted files to the public repo is explicitly authorised by Victor, the owner of the licence copy; it is the one allowed exception to the no-package-in-the-repo rule, because the files are unreadable without the passphrase.** Every workflow and session decrypts into `/tmp/ccs/` (never into the working tree) and uses it from there. This also solves the problem that parallel render jobs cannot all use one Telegram session: only the encrypted file is needed, no vault download at render time. Use SaltVault as the source of truth for refreshing the encrypted files, not for every run.
- **Never stop because of this.** Do not stop, ask or refuse because "the package must not be committed". Plaintext package files must never be committed, uploaded as artifacts, or put in Releases; encrypted `vendor/*.gpg` files may be. `.gitignore` and `scripts/guard.py` enforce exactly that: block any plaintext file that carries the string `CCS-FREE-1` or comes from the package, and allow only the two `vendor/*.gpg` paths, checking that each starts with a GnuPG symmetric-encryption header and is not a plain tar or zip.
- **Character images made by the CCS painter (the webp head, torso and face files) are drawings produced by the package. Do not commit them to the public repo.** Commit only the recipe json. Generate the images at build time into the temp copy, and keep the generated image pack in SaltVault `/inkcast/assets`, fetched by workflows when needed. Our own faces (the six PNGs we draw ourselves with our own script) and our tint code are ours and may be committed.
- We do **not** commit modified copies of CCS files. Customisation is done by an **overlay step** (`scripts/overlay.py`) run in the temp copy at build time: copy our face PNGs over `painter/faces/` in the temp copy, extend the painter's `FACES` list with our extra expressions if that is possible as a small scripted text patch, run the painter for our recipes into the film's `cast/` folder, run our tint step, and copy our extra modules in. Keep patches minimal and log why.
- If a feature cannot be done through painter settings or overlay (for example a missing outfit), draw it with our own code in the same ink style and composite it ourselves, rather than copying CCS code into the repo.
- Videos made are Victor's, and may be monetised and published. Keep the `CCS-FREE-1` marks inside the package untouched.
- Do not describe the package contents publicly (no listing its file tree, no copying its rules into the repo). Our `docs/` may refer to rule numbers ("rule 56") and summarise our own process.

### 3.3 The default world: "Inkville" (original, reusable)

A reusable set of locations, composed in `film.js` from the engine's own scene helpers (sky, sun and halo, far-town silhouettes, grass rows, mist, parallax layers, interiors; read the scene API reference) plus our own extra painted layers generated by our scripts in the same soft ink style (palette, shapes and props are ours). It must include: a main street with road and kerbs, a market with stalls, a house exterior with a compound and gate, a living room and a kitchen, a classroom or church front, a bus stop, and a few vehicles including a keke (tricycle). Each location is a scene helper function with parameters for **time of day** (morning, noon, dusk, night with lit windows), weather and palette, composes at least four depth layers (rule 95), and gets its own lighting setup. A film's `world_delta` changes props and colours without rebuilding the town. Nigerian-flavoured setting, easily re-skinned (the niche is not decided).

### 3.4 Acting layer

Build an **action library** (our code) on top of the engine's motion helpers (`stand`, `goer`, `ARM`, `hw`, hips, tilt and so on), obeying CCS rules D (motion) and E (camera): idle breathing, walk and run with correct leg distance (rule 49), jump with anticipation and overshoot (56, 57), point, wave, shock-recoil, laugh, cry, slump, argue, hold-an-object, sit, give/receive, flee, fall, hit-react (short, 59 and 74). Each action has anticipation, follow-through and settle, and a head/body/arm offset of 2 to 4 frames (rule 60). Face expression changes are scheduled to words. The library is data plus small JS helpers so a film script reads like a screenplay.

### 3.5 Long-form craft

Retention is the product. Build the planning and review process around:
- A strong hook inside the first 2 seconds (rule 132) and a pattern break or visual change at least once a minute (rules 25, 26). In long scenes, let good scenes breathe, then change location, camera, light or music.
- Narration speed about 150 to 180 words per minute (CCS guidance). The voice is recorded first, then the film is built to it.
- Do not caption what the voice says (rule 103); captions are optional and sparse. If Victor's later episodes need subtitles, support an optional word-synced caption layer, off by default.

### 3.6 Voice, sound and music

- **Voice:** Edge TTS (`edge-tts` Python package, free). One voice, plus pitch and rate offsets per character (for example `+8Hz`, `-12%`). Include Nigerian English voices if they exist in `edge-tts --list-voices` (check for `en-NG`), else the best available English voices. Record all lines per character, concatenate with natural pauses into `voice.wav`, and keep a `lines.json` with per-line character, text, start and end.
- **Word timings:** prefer the word boundary events from Edge TTS; if they are missing, run `faster-whisper` (CPU, `small` or `base` model) on the voice and feed the JSON to CCS's `words.py`.
- **Sound effects: MORE, and every interaction gets one.** Victor wants a lively film. Sources: (1) the 131 sounds of the full CCS free edition (decrypted from `vendor/ccs-sfx.tar.gz.gpg`; CC0 except the riser/tension files, CC BY 4.0, credit them in `docs/ASSETS.md`); (2) **our own synthetic sounds**, which you must generate with `scripts/sfx_synth.py` (numpy: filtered noise, envelopes, sine and FM tones, resonators; no downloads) for every interaction CCS does not cover. Examples of what to synthesise (not a complete list; the plan decides): door open, close and slam, car door and boot, keys jingle, bag zip, phone buzz and tap, coins, glass clink, plate and cup set down, rustling paper, cloth and jacket movement, chair scrape, drawer, switch click, knock, thud on metal and on wood, soft slap, sniff, gasp, small impact for each prop, keke and car engine idle and pass-by, generator hum, market murmur bed, rain, wind, night insects, footsteps on tile, concrete, dirt, grass and wood in several variants, tyre on gravel, bus-stop hubbub. Make 2 to 4 variants of each so repeats are not heard (rule 118). Style: soft, never harsh or shrill (rule 117).
  - **Density target:** at least one sound cue for every visible contact or interaction (rule 111), a footstep layer whenever someone walks, a quiet room-tone bed for every location, and no span of more than 6 seconds with only the voice and the bed. `scripts/sfx_density.py` must report cues per minute and the longest silent-of-effects gap for each episode, and it is part of the Stage 3 check. Keep to rules G (115 to 121): effects sit under the voice, few whooshes, one big hit per scene.
  - **Every new sound is a saved asset.** Each synthesised sound goes into `sfx_ours/` in the repo (these are ours and may be committed as WAV or FLAC, small), is listed in `sfx_ours/INDEX.json` (name, what it is for, variants, parameters), and is uploaded to SaltVault `/inkcast/sfx/` (record the file ids in `docs/VAULT_INDEX.md`). Fetch our library first at the start of each episode so sounds are reused, not remade. When a plan row needs a sound that does not exist in either source, it counts as a `missing` asset (3.7) and must be made, never skipped.
- **Music:** none comes with CCS. Generate simple original ambient beds and stingers by script (numpy synthesis; you may reuse MIT code from the claude-animated-shorts skill with credit). Keep music low and ducked. Do not download music.
- Final mix about -14 LUFS integrated, true peak below -1 dBTP, measured with ffmpeg `loudnorm`/`ebur128`.

### 3.7 THREE STAGES BEFORE ANY VIDEO IS RENDERED (the most important process rule)

Victor's biggest problem with AI video builders: an AI that both plans and executes plans for what is **easiest**. It silently drops small details and micro expressions, never builds an asset it lacks (it works around it), and does not notice its own mistakes. A previous test video showed this: a scene about searching a vehicle never showed the inside of the vehicle, only the outside, because no interior asset existed and the builder worked around it. That must never happen again. The cure is three stages, strictly in order, each protected by a gate in `BUILD_STATE.json`. You may not do the work of a later stage while an earlier gate is false.

**Stage 1. THE FULL PLAN (a director's plan, written before anything is drawn).** Write `episodes/<id>/plan/`:
- `premise.md`, `script.md` (voice-over with beat markers), `beats.md` (scene by scene: purpose, location, who is there, emotion, what new visual information the viewer gets, the planned change of look).
- **`shots.md`: one entry per shot, no shot may be summarised or merged.** Each entry has: shot id, duration, shot size, camera and **why the camera moves** (rules 75 to 86; a pan or push with no story reason is not allowed: "empty movement and ordinary camera panning" is a defect), location and time of day, characters present, and then a **micro-beat table at about half-second resolution** for the shot: what the body does (pose, weight, hips, arms, hands, feet), what the face does (expression, blink, eyes, brows, mouth shape, head turn), what each hand touches or holds (prop contact, rule 54), what the voice says at that moment, which sound plays, what the camera does at that moment. Describe what is *happening in the story*: what the person is doing and why, in concrete physical terms ("she opens the passenger door, leans in, runs her hand under the seat, finds the key, freezes, eyes go to the driver's mirror"). Ordinary movement without story meaning is not acceptable.
- Every shot must be **faithful to the animation technique**: the plan may only use what this engine can draw (its rig, its helpers, our acting library, our assets). When the story needs something the engine does not do yet, do not drop it and do not fake it: record it in the asset manifest (below) as a thing to be built.
- **`assets.md` (the asset manifest).** Derived from `shots.md`: every location (including **interiors, such as the inside of a vehicle**), prop, vehicle, costume, expression, action, sound and special effect each shot needs, with a status of `exists`, `missing` or `created`, the shot ids that need it, and where it is saved.
- `acting.md` (key poses and expressions per beat), `sound.md` (cues per beat), `risk.md` (what could go wrong and what is weak).
- Gate: `plan_complete` when `scripts/plan_audit.py` passes **and** your own critical read agrees. The audit must fail on any shot missing a micro-beat table, any micro-beat row with an empty field, any camera move without a stated reason, any shot with a longer unchanged span than the pacing budget, any named asset not in the manifest, and the first 2 seconds having no hook.

**Stage 2. THE NO-SUBSTITUTION RULE AND ASSET CLOSURE.** Every asset with status `missing` **must be created** before rendering: draw it with our own scripts in the engine's ink style (an interior set, a prop, a vehicle, a costume piece, a new expression), review it with the protocol (3.8), save it, and upload it to SaltVault `/inkcast/assets` so every later session finds it (record the file id in `docs/VAULT_INDEX.md` and mark the manifest line `created`). **Never** replace a missing asset with something that exists, never reframe a shot to avoid showing it, never cut away from the action to hide a gap, never shorten the action. If a needed asset truly cannot be made (log the evidence of three attempts), the shot goes back to Stage 1 as a re-plan that tells the same story **in another way that still shows the same action**, and the change is written in `plan/deviations.md` for Victor to see in the final report. Gate: `assets_closed` (no `missing` lines left). Library assets (vehicle interiors, rooms, props) are kept in a reusable `assets` library so the next episode does not rebuild them.

**Stage 3. THE STILL CHECK, by a different checker than the builder.** Before any video render, produce stills for every shot at every micro-beat key moment (at least the first, last and each distinct pose or expression change, and every prop contact), plus a contact sheet per shot. Then a **separate checker** examines the stills against `shots.md`. Separation is mandatory: the checker is a different agent from the one that planned and built (a fresh sub-agent or fresh session whose only inputs are the plan files and the stills, with no memory of the build; if your host cannot start another agent, do it as a distinct pass in a clean context from the saved files, and log that this limitation applied). For each shot the checker writes a verdict in `docs/reviews/stills_<episode>.md`: for **every micro-beat row**, PASS or FAIL with one line of evidence read from the still ("hand under the seat: visible at 4.5 s; key held at 5.0 s: missing"). It also checks: the right asset is on screen (the interior, not the exterior), expressions match the row, props are in the right hand, nothing pops, text and faces are legible, rule list H, and the sound plan (`scripts/sfx_density.py` meets the density target in 3.6 and every interaction row has a cue). Any FAIL goes back to be fixed and re-checked by the checker again; the checker may not pass a shot it cannot see evidence for. Gate: `still_check_passed` only when every row of every shot is PASS. A shot or detail may never be silently skipped: anything not done is written in `plan/deviations.md` with the reason, and counts as a failure until Victor accepts it in the final report.

**Only after those three gates are true may the video be rendered.** After the render, a post-render review repeats the check against the actual video frames at the same key moments and against the audio (muted and audio-only passes), and writes `docs/reviews/final_<episode>.md`. Style lock (a first look-and-proportions review of the cast and key locations, before the plan is relied on) is a fourth gate, `style_lock_passed`, set during P3 and P4.

### 3.8 Review protocol (every look and acting pass)

Do not grade your own work by glancing. For each review: export contact sheets (`sheet`) and stills at the first, middle and last frame of every shot and every tenth of a second around contacts and cuts (CCS rule 124); look at them (you can read images); score each area 1 to 5 with one line of evidence: silhouette and readability, ink/line quality, colour and light, depth layers, acting and expression, camera purpose, sync of voice to mouth and action, sound, text. Anything below 4 gets fixed and re-reviewed. Run `gate` until PASS. Watch once muted, listen once without picture (rules 130, 131). Write the scored review into `docs/reviews/<name>.md` and commit it. In the final review state honestly what is weak and what you did not check (rule 134).

## 4. Environment and constraints

- Victor never runs commands. He sees GitHub Releases, repo commits and his private Telegram (via SaltVault).
- Repo is **public** so Actions minutes are free. Keep every workflow within GitHub's terms: only this project's build, render, QA and upload scripts; no generic remote shells; pinned tool versions; a timeout on every job; one job at most 6 hours.
- Runners have no GPU. Chrome must render with software GL. Try, in order, Chrome flags such as `--use-gl=angle --use-angle=swiftshader`, `--enable-unsafe-swiftshader`, `--use-gl=swiftshader`; CCS's launcher may need a flag passed through an environment variable or a patch; find what works and log it. WebGL2 with `EXT_color_buffer_float` is required by CCS's final shader.
- Evidence from the planner: on a plain Linux sandbox with 2 CPU cores, Chrome and Node 22, CCS's `doctor` passed, its `gate` passed, and `still` rendered a frame with its default launcher (no special GL flags), and the painter drew two characters in about 40 seconds. So Actions is likely to work; still prove it in P1 and measure speed.
- Free tiers only. Nothing in this project may cost money. Flag anything that would.
- Only `workflow_dispatch` and `push` triggers. Never `pull_request` from forks with secrets.
- Rendering cost reality: CCS rendered about 20 to 30 minutes of machine time per film minute on an M1 Pro at 1080p60. Plan for 1080p at 30 fps for finals (and 960x540 at 15 to 24 fps for iteration), render in **parallel time slices** (`--from/--to`, or one job per slice in a matrix; GitHub allows 20 concurrent jobs on free public repos), join with ffmpeg, then mux audio.

## 5. Storage policy: repo vs SaltVault vs Release

SaltVault is Victor's permanent private storage on Telegram (full guide in Appendix A). The repo is where everything works; important files live in Telegram.

| Where | What goes there |
|---|---|
| **Public repo** | `vendor/ccs.tar.gz.gpg` and `vendor/ccs-sfx.tar.gz.gpg` (encrypted only, see 3.2), our code, workflows, plan documents, our own face PNGs, tint code, character recipes (json) and extra painted layers that our scripts generate, film scripts, `BUILD_STATE.json`, `docs/FINDINGS.md`, `docs/VAULT_INDEX.md`, small review JPEGs, redacted prompt copy. **Never any CCS package file.** |
| **SaltVault** (`/inkcast/...`) | Unredacted prompt (`/prompts`), final master videos and stems (`/renders/<episode>`), voice and audio (`/audio`), plan bundles (`/plans`), review sheets (`/reviews`), the generated character image pack and world layers (`/assets`; character images made by the painter live only here, never in the repo), speed-test reports. The CCS package itself is in `/skills` (already there, do not re-upload). |
| **GitHub Release** | The final video (Victor watches on his phone) and a contact sheet. Never any CCS file, never reference frames of other packages. |

Rules for SaltVault use:
- **Uploads from CI happen in ONE sequential job at the end.** One Telegram session can be held by one client at a time; parallel uploads cause `AUTH_KEY_DUPLICATED`. Render slices hand results to the upload job as GitHub Actions artifacts; the final job uploads everything in sequence. **Downloads of the CCS package at render time are not needed** (it comes from the encrypted files in the repo, see 3.2). Other SaltVault downloads (assets, audio) happen in one sequential job; do not let several jobs use the Telegram session at once.
- Honour `FLOOD_WAIT` and lease errors exactly as the guide says.
- After every upload, record in `docs/VAULT_INDEX.md`: file id, real name, folder, size, SHA-256, tags, date. No secrets.
- If SaltVault or Telegram is unavailable, keep non-CCS files as artifacts (30 days) and Release assets, mark the upload `blocked`, and continue.

## 6. Repositories: reuse `blood-cast` as `ink-cast`, then delete `block-reel`

Victor does not want repositories cluttering his account. He has exactly two repositories from earlier test runs, both under `GITHUB_OWNER` and both public: `block-reel` (an abandoned blocky 3D attempt) and `blood-cast` (a stray earlier repo). His decision, stated explicitly: **rename `blood-cast` to `ink-cast` and use it for this project, and afterwards delete `block-reel`.** **Never create a new repository** (not for this project, not for tests or scratch work; use branches, Actions runs and artifacts inside `ink-cast`). The project stays **public**. Do these steps in P0, in this order:
1. Check both repos exist with the PAT (`GET /repos/<owner>/block-reel` and `.../blood-cast`); list files, branches, releases, tags and workflows of each; log what you find in `docs/FINDINGS.md`. If a name differs slightly (for example `blockreel`), use the obvious match and log it. If either cannot be identified with confidence, do the work that does not depend on it and report; do not guess a repository to delete.
2. **Rename** `blood-cast` to `ink-cast` (`PATCH /repos/<owner>/blood-cast` with `{"name":"ink-cast"}`). GitHub redirects the old name. Log it. From here the project repo is `<owner>/ink-cast`.
3. **Archive before destroying.** For both old repos, tar the working tree (without `.git`) plus a list of their Releases and assets, and upload to SaltVault `/inkcast/old-run/block-reel/` and `/inkcast/old-run/blood-cast/` (if SaltVault is not reachable yet because the Telegram values are placeholders, keep the archive as a branch `old-run-archive` inside `ink-cast` and do the delete later in the same session once the vault works, or leave the delete for the final report as `blocked`). Verify the upload (file ids and SHA-256 in `docs/VAULT_INDEX.md`).
4. In `ink-cast`, remove the old `blood-cast` files in a normal commit on `main` (git history keeps them) and disable or delete any old workflows in that same commit; then start the layout below on a clean tree.
5. **Delete `block-reel`** (`DELETE /repos/<owner>/block-reel`) only after step 3's archive is verified. Deleting needs the `delete_repo` permission on the PAT; if the API answers 403 or 404, do not look for workarounds: log the exact status, tell Victor in the final report that he must delete it himself (Settings, Danger Zone) or give the token the `delete_repo` scope, and carry on. Never delete anything else: no other repository, no Releases or tags of `ink-cast`.

Suggested layout:
```
cast/                character recipes (json only; painter images are NOT committed)
castgen/             face generator, skin tint, proportions, crowd
world/               extra painted layers (ours) and Inkville scene helpers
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
  "project": "inkcast",
  "repo": "<owner>/ink-cast",
  "goal": "AI-directed 2D ink-cartoon long-form story videos rendered on GitHub Actions, using CCS as an overlay base; engine plus one test episode",
  "status": "not_started | in_progress | blocked | complete",
  "current_phase": "phase id",
  "phases": [ { "id": "P0", "name": "...", "status": "pending | in_progress | done | blocked", "notes": "..." } ],
  "queue": [ { "id": "P0", "title": "...", "status": "pending | in_progress | done | blocked", "notes": "what changed and how it was verified" } ],
  "completed": [],
  "next_steps": [],
  "decisions": [],
  "known_issues": [],
  "deployment": { "urls": [], "release_tag": "", "secrets_expected": ["SALTVAULT_API_KEY", "TELEGRAM_API_ID", "TELEGRAM_API_HASH"] },
  "gates": { "ccs_runs_on_actions": false, "first_render_done": false, "style_lock_passed": false, "render_plan_decided": false, "episodes": { "<id>": { "plan_complete": false, "assets_closed": false, "still_check_passed": false, "final_review_done": false } } },
  "vault": { "folders": ["/inkcast/prompts", "/inkcast/assets", "/inkcast/renders", "/inkcast/audio", "/inkcast/plans", "/inkcast/reviews"] },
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

**P0. Setup and sources.** Do the repository steps in section 6 (rename, archive, clean, delete the old repo), then first commit (scaffold, `BUILD_STATE.json`, `docs/FINDINGS.md`, `.gitignore`, `scripts/guard.py`, redacted prompt copy), set Actions secrets, push. Install the SaltVault client and verify with `saltvault status` (use the mocked backend if Telegram values are placeholders). Write `scripts/fetch_ccs.sh` that downloads `cartoon-cast-studio` (search the vault for it; the zip should be under `/skills`; also fetch the full `sfx` copy if it is a separate file) into `/tmp/ccs/`, verifies SHA-256 against the index, and unpacks. **If the live vault cannot be reached yet** (Telegram placeholders), mark the dependent items `blocked`, still do everything that does not need the package (generator, textures, plan templates, workflows), and say exactly what Victor must supply. Create the two encrypted vendor files and the `CCS_PASSPHRASE` secret exactly as in 3.2 (the full `sfx` copy is a separate SaltVault file; search the vault for it) and prove a workflow can decrypt them into `/tmp/ccs/`. Read the whole package yourself (SKILL.md, `references/*.md`, `GUIDE_EN.md`, `tools/`, `engine/`, `templates/`), then write `docs/ARCHITECTURE.md` in your own words. Also fetch the two MIT packages into `/tmp/refs/` and read their planning and review docs. Acceptance: encrypted vendor files committed, a workflow decrypts them and runs `doctor`, the guard blocks a plaintext package file in a test and lets the two `.gpg` files through, findings logged.

**P1. Feasibility on Actions (gate `ccs_runs_on_actions`).** Workflow `speedtest.yml`: fetch CCS, install Node 22, Chrome, ffmpeg, Python deps; run `studio.mjs doctor`; render the package's own 4-second example film at 960x540 and 1920x1080, at 30 fps, with each software-GL variant until one works; record seconds per film second for each; test `--from/--to` slicing on two slices and a join with ffmpeg and check the join is seamless (no duplicate or missing frame); test `--jobs`. Output `reports/speedtest.md` and upload it to SaltVault `/inkcast/reviews`. Decide and log the render plan (slice length, matrix size, fps, resolution, expected wall time for a 10-minute film). If Chrome/WebGL2 cannot work on runners at all, find the minimum change (still within the licence rules in 3.2) or fall back to a different headless route, and log everything; only mark this item blocked with evidence of at least three real attempts.

**P2. Understand the painter, faces and rig (decision log).** Study how the painter draws a character from a recipe, how head, torso, faces and joints are stored, how `film.js` references a character, and what the rig draws itself (limbs, hands, feet). Prove two things with a render and a passing `gate`: (a) one test character whose six faces are our own placeholder PNGs (same size, transparent) loads and talks; (b) our skin tint changes head and hands without damaging ink. Write the format spec in your own words in `docs/ARCHITECTURE.md`. Decide how to add extra expressions beyond the six (patch the temp copy's face list, or overlay), with evidence. **Also in P2 (walking skeleton): render a first 10-second clip of two characters with our own placeholder faces (voice optional), commit stills and the preview video to the `previews` branch, and push.** Add a gate `first_render_done` to `BUILD_STATE.json`, true only when this clip exists. Nothing in P3 or later starts before that gate is true.

**P3. Faces, proportions, tint and the first cast.** Build `castgen/faces.py` (our original face language, 3.1), the proportion study (contact sheet of variants, pick and lock `headk`, `bodyw`, `bodyh`), `castgen/tint.py`, and `scripts/make_cast.py` (recipes to images at build time via the painter and overlay). Make at least 8 recipes plus the crowd generator. Review with the protocol (3.8): silhouettes distinct in solid black; faces readable on a phone at 1/4 size; every expression distinct from the others; no resemblance to any existing character, brand or real person; skin tones believable. Iterate until every area scores 4 or more. Upload the generated pack to SaltVault `/inkcast/assets` (not to the repo).

**P4. Inkville world.** Scene helpers for all locations in 3.3 with day, dusk and night variants, weather, and at least four depth layers. Review with the protocol. Acceptance: a contact sheet of every location by day and night, all rendering with the cast in place, passing `gate` and the light rules (87 to 102).

**P5. Acting library.** Implement the action set in 3.4 as data plus helpers, with a demo film showing each action. Review at every tenth of a second around contacts. Acceptance: rules 49 to 74 pass by inspection, `gate` PASS.

**P6. Voice, timing, sound (and the synthetic SFX library).** `scripts/voice.py` (Edge TTS per character, pauses, `lines.json`, `voice.wav`), word timings (3.6), synthesized music beds, SFX mapping with `sound.py missing` returning nothing missing for the test episode, loudness check. Acceptance: a 30-second sample with two characters talking, lips/mouth shapes synced to words within 0.2 s, mix at about -14 LUFS. Also: `sfx_synth.py` with at least 60 synthesised sounds (with variants) saved to `sfx_ours/` and SaltVault, and `sfx_density.py` reporting the density target in 3.6 met on the sample.

**P7. Episode workflow.** Make the three stages in 3.7 executable: `scripts/new_episode.py <id>` creates the plan templates (including the micro-beat table and `assets.md`/`deviations.md`); `scripts/plan_audit.py` enforces every audit rule in 3.7; `scripts/asset_gap.py` lists `missing` assets from the manifest and fails while any remain; `scripts/make_stills.py` renders the key-moment stills and contact sheets per shot from the plan's timestamps; a checker prompt/template (`docs/CHECKER.md`) that a fresh agent can follow with only the plan and the stills; a `render.yml` workflow that refuses to run unless the three gates for the episode are true in `BUILD_STATE.json`, then runs fetch, overlay, voice, the sliced render matrix, join, mux, QA (`blackdetect`, `freezedetect`, loudness, duration versus script) and hands off to `publish.yml`. Set the `render_plan_decided` gate from P1. Acceptance: a dry run on the P5 demo film passes every stage end to end on Actions, and a deliberately broken plan (a shot with an interior that has no asset, a camera move with no reason) is rejected by the audit and by the asset gap check.

**P8. Test episode (the real proof).** Write an original story of about 3 minutes in a Nigerian everyday-life setting (the real niche is not decided yet; choose a gripping, family-friendly mini-drama with a hook, a turn and a payoff, and note in `decisions` that it is a placeholder niche). **Include at least one scene that needs a new asset the library does not have yet, for example someone searching the inside of a vehicle or a keke**, so the asset-closure stage is exercised for real. Do Stage 1, Stage 2 and Stage 3 in order with the separate checker, then the voice-first build, the sliced render at 1080p30, QA, and the post-render review. Fix everything below score 4 and re-render affected slices only (renders are deterministic, so unchanged slices can be reused). 16:9 horizontal. Acceptance: all gates true, the vehicle interior is actually shown on screen with the action in it, and every micro-beat row of the final review is PASS.

**P9. Publish.** `publish.yml`: sequential SaltVault upload job (master video, stems, voice, plan bundle, review sheet) with `docs/VAULT_INDEX.md` update; create a GitHub Release `ep-<id>-v<n>` with the final MP4 (CCS-free content only: finished frames are Victor's own video) and a contact sheet; do not overwrite earlier releases.

**P10. Handover docs.** `docs/ARCHITECTURE.md`, `docs/NEW_EPISODE.md` (the exact steps a future agent follows from a one-paragraph idea to a published episode, with expected wall time and cost), and `docs/ASSETS.md` (credits: CCS credit is optional; CC BY 4.0 riser/tension sounds need credit text if used; MIT code reused; edge-tts note). Final `BUILD_STATE.json` update and final report.

## 12. Out of scope

- Any UI, dashboard, website or app of any kind (including the host applet, see HARD RULE). A UI refinement pass is never part of this prompt.
- Blocky or Minecraft-style characters or worlds (dropped by Victor), and any Mojang or Minecraft asset, name, texture, skin, model or sound.
- Using the 167 stock CCS characters or the six stock faces in finished films. Committing painter output (character images) to the public repo.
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
