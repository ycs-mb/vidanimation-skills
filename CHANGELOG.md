# Changelog

All notable changes to the skills and the shared core are recorded here.
Each skill carries a `version:` in its frontmatter, bumped with the core
version it was synced against.

## Unreleased — migration step 9 (pin and tag)

- `shared/versions.md` is the pin record for core 1.0.0: measured
  versions only (Kokoro model SHA-256s included), UNTESTED labels kept
  for Node 20 LTS, Remotion's default browser download and font pins.
- Tag `core-1.0.0`: prepared but **not created** — the agent's GitHub
  connector has no tag-creation tool. Create it manually on the merge
  commit once steps 4–9 have merged and `sync_core.py --check` is green
  (commands in `shared/versions.md`).

## Unreleased — migration step 8 (QA + provenance backfill)

- `shared/qa-template.md` extracted from CORE §4 and vendored into
  every skill as `references/qa-template.md`; CORE §4 now points to it.
- Filled example from the explainer smoke build:
  `explainer-video/examples/smoke/qa.md` (+ `sources.md`, `assets.md`),
  with unverified boxes left unticked and reasons stated (not listened
  to, loudness not measured on final mux, CPS warnings present).
- `sources.md`/`assets.md`/`qa.md` were already required deliverables
  (core §3.7); the templates/example make that checkable for new builds.

## Unreleased — migration step 7 (editorial fixes)

- Draft §5 items 1–13 applied to `editorial-explainer-short`: dot grid
  24 px, borders 3 px / shadows 6 px, presenter 360 wide at right 140 /
  bottom 160, caption right 140, beats retimed to 75 s, lip-sync
  de-claimed (static poses at cue starts, timed caption chunks), Kokoro
  VO via core builder, core deliverables/QA/sources, assets.md
  pre-render gate, Inter + Playfair Display Italic pinned, Remotion
  licence check, triple CTA fenced as an override.
- `assets.md`: per-pose and per-SFX rows (licences TBD, local-only).
- README marks editorial experimental: the step-6 Remotion smoke
  rendered with a placeholder presenter, so the gate (smoke with real
  poses/SFX/fonts in assets.md) is not yet met.

## Unreleased — migration step 6 (reference builds / smoke tests)

- pycairo reference build in `explainer-video/examples/smoke/`
  (`lib.py`/`scenes.py`/`build.py`/`script.py`), retiring the external
  reference build. Rendered with real Kokoro audio: 7.879 s,
  1920x1080@30, AAC + mov_text, contact sheet.
- ManimGL smoke in `manim-video/examples/smoke/`: rendered 7.367 s
  1920x1080@30 with narration (Xvfb, Tex-free). Fixed
  `CueScene.window` -> `cue_window` (Scene.window shadowing) and builder
  `--normalize` now gains per-scene WAVs with the shared gain.
- Motion Canvas smoke in `motion-canvas-video/examples/smoke/`: first
  headless render verified (151 frames, 5.033 s mux); RENDER selector,
  `.meta` fps pinning and frame pattern confirmed and folded into the
  skill.
- Remotion editorial smoke in
  `editorial-explainer-short/examples/smoke/`: rendered 1080x1920@30,
  150 frames, 5.000 s (browser-executable fallback; default browser
  download stalled on the smoke machine).
- `shared/versions.md` records only measured versions, incl. Kokoro
  model SHA-256s; vendored into every skill. `.gitignore` for build
  outputs, node_modules, venvs and local-only assets.

## Unreleased — migration step 5 (unify script + timeline)

- Added canonical `tools/audio_builder.py`: 3-tuple `SCENES`/`VOICES`
  (optional editorial `POSES`) in, schema-1.0.0 `timeline.json`, SRT and
  voice WAV out; landscape/vertical pacing profiles; Kokoro mode fails
  loudly when unavailable; estimated smoke mode is labelled
  (`x_audio_mode`, `BUILD-MODE.txt`) and must not ship; loudness helper
  measures with ffmpeg loudnorm and linear-gains to the core target.
- `tools/sync_core.py` now also vendors the builder into every skill's
  `references/audio_builder.py` with `--check` drift detection, so
  single-folder installs can run the audio step.
- Engine adapters committed: pycairo `timeline_loader.py`, ManimGL
  `cue_scene.py`, Motion Canvas `src/cues.ts` (`[cue]` markers retired),
  Remotion `src/timeline.ts` helpers.
- `tests/test_step5_timeline.py`: 46 checks over schema validation,
  invariants, pacing, SRT, loudness maths/round-trip and all adapters.

## Unreleased — migration step 4 (deduplicate specs)

- Deleted local copies of core numbers (palette, Kokoro voice/speed,
  pacing, loudness, encode, deliverables, QA, writing rules) from all
  eight `SKILL.md` files; each now points at `references/CORE.md`
  sections, with deliberate differences kept only as named Overrides
  (story voices/warm backgrounds, vertical pacing/no-CTA, editorial
  palette/captions/CTA, Manim background/vertical override).
- Applied resolved values: loudness target replaces peak normalisation;
  Motion Canvas uses landscape pacing, core palette tokens and core AAC
  bitrate (former example colours and higher bitrate retired).
- Explainer no longer points at an external reference build; the
  in-repo reference build lands in step 6.

## Core 1.0.0 — 2026-12-19

Migration steps 1–3 of the shared-core proposal (docs only):

- Landed the shared core: `shared/CORE.md` (script format, timeline
  contract, audio/caption/style specs, deliverables, sources and asset
  rules, QA checklist), `shared/timeline.schema.json`, `shared/tokens.json`.
- Added `LICENSE` (MIT for skill text and code; presenter poses and SFX
  stay local-only, described in `assets.md`).
- Added `tools/sync_core.py` with `--check`; vendored the core into every
  skill's `references/` folder so single-folder installs stay
  self-contained; added `version:` / `core_version:` frontmatter.
- Added the routing table to the README and replaced all eight skill
  descriptions with versions carrying explicit negative triggers;
  `explainer-video` no longer claims "system" requests.
- Approved defaults recorded in the core: vendored copies + sync check;
  −16 LUFS ±1 / −1.0 dBTP; editorial triple CTA fenced to
  `editorial-explainer-short`; vertical Manim/story as flagged overrides;
  MIT licence with local-only presenter/SFX assets.

Steps 5–9 (unifying builders on the timeline schema, per-engine smoke
tests, editorial fixes, QA backfill, dependency pinning) follow as
separate changes.
