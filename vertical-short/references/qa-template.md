# QA template — copy into each build folder as `qa.md`

Every box ticked or marked N/A with a reason before delivery. Filled example: `explainer-video/examples/smoke/qa.md`. Reference commands are in `CORE.md` §4.

# QA — <name> (<skill>, core 1.0.0)

## Structure (ffprobe)
- [ ] Duration within 0.1 s of timeline.json duration
- [ ] Streams: 1× H.264 (1920x1080 or 1080x1920, 30 fps, yuv420p),
      1× AAC-LC 160k 48 kHz, 1× mov_text subtitles
- [ ] +faststart (moov before mdat)
- [ ] timeline.json validates against timeline.schema.json;
      scene durations sum to total ±0.05 s; cues ordered, in-scene

## Visual
- [ ] Contact sheet: mid-scene frame per scene, looked at — no overlaps,
      cut-off text, or empty frames
- [ ] Cue-boundary frames: still at cue start −0.15 s and +0.15 s for
      every cue (or a sampled third on long videos) — element appears
      with its line, not before/after
- [ ] Safe zones respected (§3.5); min text size respected
- [ ] Contrast ≥ 4.5:1 for text on its background (accents on bg checked)
- [ ] No flashing > 3 flashes/second; glitch effects checked frame by frame
- [ ] Skill-specific: characters on screen when speaking, mouths only on
      own lines (story); failing component/recovery states correct
      (system-design); weights + sources line on screen (compare)

## Captions
- [ ] SRT matches narration text exactly; speaker prefixes correct
- [ ] CPS ≤ 20, ≤ 42 chars/line, ≤ 2 lines, min duration 0.8 s
- [ ] Burned-in captions (vertical/editorial) in sync at 3 sampled cues;
      estimated word timings noted if used

## Audio
- [ ] Integrated loudness −16 LUFS ±1; true peak ≤ −1.0 dBTP (measured)
- [ ] Pronunciation spot-check: every tts-override term, name and number
- [ ] Listened to: full / first+last 10 s / NOT LISTENED TO (say which,
      plainly, in the delivery message — never imply otherwise)

## Provenance
- [ ] sources.md complete; unverified facts labelled, unscored
- [ ] assets.md complete; every asset has a licence line
- [ ] README rebuild steps run from a clean checkout (or marked untested)
