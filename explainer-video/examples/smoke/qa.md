# QA — explainer smoke (explainer-video, core 1.0.0)

Filled example from the step-6 smoke build (2026-12-19). This is a
smoke build, not a real video: boxes that could not be verified from
the render record are left unticked with the reason, per template rules.

## Structure (ffprobe)
- [x] Duration within 0.1 s of timeline.json duration — 7.879 s, 236 frames
- [x] Streams: H.264 1920x1080 30 fps yuv420p; AAC-LC 48 kHz stereo
      (measured ~100 kbps on this short clip despite `-b:a 160k`);
      mov_text subtitles (6.929 s)
- [ ] +faststart — not recorded in the render log; verify on rebuild
- [x] timeline.json validates against timeline.schema.json (builder +
      step-5 tests); cues ordered, in-scene

## Visual
- [ ] Contact sheet generated (49 KB) but visual check not recorded —
      look at it on rebuild before claiming this box
- [ ] Cue-boundary frames — not sampled for the smoke build
- [x] Safe zones / min text size — scene code uses core tokens/margins
- [ ] Contrast ≥ 4.5:1 — core palette pairing, not measured per-frame
- [x] No flashing > 3 flashes/second — static cards, no glitch effects
- [x] Skill-specific: N/A (no characters/architecture/weights)

## Captions
- [x] SRT matches narration text (builder-generated from script.py)
- [ ] CPS ≤ 20 — builder emitted caption-CPS warnings on short lines
      (af_heart at 1.12); acceptable for smoke, fix wording for real builds
- [x] Burned-in captions: N/A (landscape, mov_text track instead)

## Audio
- [ ] Integrated loudness −16 LUFS ±1 — not measured on the final mux
      for this smoke; measure on rebuild (builder loudness helper +
      core §3.4)
- [x] Pronunciation spot-check: no tts-override terms in smoke script
- [ ] Listened to: NOT LISTENED TO — verified by stream/format only

## Provenance
- [x] sources.md complete (smoke script, no external facts)
- [x] assets.md complete (Kokoro models + Inter, licence lines present)
- [ ] README rebuild steps run from a clean checkout — run in-repo
      during step 6, not from a fresh clone; marked untested as such
