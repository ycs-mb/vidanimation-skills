# Changelog

All notable changes to the skills and the shared core are recorded here.
Each skill carries a `version:` in its frontmatter, bumped with the core
version it was synced against.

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
