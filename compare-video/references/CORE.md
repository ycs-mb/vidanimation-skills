<!-- GENERATED from shared/CORE.md (core_version: 1.0.0) by tools/sync_core.py.
     Do not edit this copy. Edit shared/CORE.md and re-run the sync. -->

# Shared core — vidanimation-skills

- **core_version:** 1.0.0
- **Status:** canonical. Edit `shared/CORE.md` in the repository, then run
  `python tools/sync_core.py` to refresh the vendored copy in each skill's
  `references/` folder. Never edit a vendored copy directly.
- **Standalone installs:** each skill folder carries generated copies of this
  file, `timeline.schema.json` and `tokens.json` under `references/`, so
  copying a single skill folder keeps it self-contained. No skill may
  reference `../shared/` or another skill folder at runtime; cross-skill
  references are routing references only.

## Approved defaults (2026-12-19)

These five choices were approved by the repository owner and are part of
core 1.0.0:

1. **Vendored core copies + sync check** (not `dist/` bundles), so
   copy-a-folder installs keep working.
2. **Loudness −16 LUFS ±1, true peak ≤ −1.0 dBTP** for landscape and shorts.
3. **Editorial's triple Save/Share/Comment CTA is kept, fenced to
   `editorial-explainer-short`** as its named exception to the writing
   rules; no other skill inherits it.
4. **Vertical Manim and vertical story are flagged overrides**, not
   first-class formats, until a vertical smoke test exists for them.
5. **MIT licence for skill text and code; presenter pose artwork and SFX
   stay local-only**, described in `assets.md` and not committed, until
   their licences are confirmed.

Migration status: steps 1–5 have landed or are in the stacked PRs (core,
sync tooling, routing, spec deduplication, unified script/timeline
builder). Smoke tests, editorial fixes, QA backfill and dependency
pinning follow as steps 6–9. Where a skill's local copy disagrees with
this core, this core wins.

## Contract


### 3.1 Formats and durations (preserved from the skills)

| Skill | Frame | Duration | Scenes/beats |
|---|---|---|---|
| explainer-video | 1920×1080, 30 fps | 2–5 min | 8–14 scenes |
| system-design-video | 1920×1080, 30 fps | 3–6 min | 10–16 scenes |
| story-video | 1920×1080, 30 fps | 1–4 min | 6–12 scenes |
| compare-video | 1920×1080, 30 fps | 2–4 min | 8–12 scenes |
| manim-video | 1920×1080, 30 fps | 1–5 min | 6–12 scenes |
| motion-canvas-video | 1920×1080, 30 fps | scene 8–25 s | per storyboard |
| vertical-short | 1080×1920, 30 fps | 60–90 s (narration 55–85 s) | 4–7 scenes, 8–16 lines |
| editorial-explainer-short | 1080×1920, 30 fps | 60–90 s (target ~75 s, 160–210 words) | 6 beats, visuals refresh every 2–3 s |

No 1:1 or 4:5 variant exists today. **[resolved: out of scope for core
v1.0.0; a square cut is a format override using vertical safe zones, flagged
experimental, until a skill owns it.]**

### 3.2 Script format

Two files, always, before any rendering code:

1. **`script.md`** — storyboard + narration. Per scene: key, title,
   "On screen:" line, narration lines, and (after audio) timestamps.
   Written and reviewed before code.
2. **`script.py`** (pycairo/Manim) or the generated equivalent for
   TypeScript engines — machine-readable narration:

   ```python
   # Unified format for ALL skills. Speaker is always present;
   # "narrator" is the default. tts is None unless the voice would
   # misread the caption (e.g. "sequel light" for SQLite).
   SCENES = [
       # (key, label, [(speaker, caption, tts_or_None), ...])
       ("intro", "The problem", [
           ("narrator", "Message queues look simple.", None),
           ("narrator", "SQLite stores the backlog.", "sequel light stores the backlog."),
       ]),
       ("turn", "The turn", [
           ("Mira", "It just worked.", None),   # story-video character
       ]),
   ]
   VOICES = {"narrator": "af_heart", "Mira": "bf_emma"}  # story-video only
   ```

   **[resolved: story-video's 3-tuple `(speaker, caption, tts)` becomes the
   format for every skill; explainer's 2-tuple is retired. One parser, one
   audio builder.]**

Narration line limits: landscape ≤ ~25 words, one idea per line;
vertical/editorial ≤ 15 words. Sequence-diagram scenes: one message per line.

**Writing rules (all skills):** plain spoken English; no hype words; no em
dashes; no filler ("let's dive in"); numbers, names, protocols and standards
exact from the source; say what it does for the viewer, then how; built vs
planned never blurred. **[resolved: these rules, today present in
explainer/system-design/manim only, apply everywhere. Two named exceptions:
editorial may use a contrarian hook and its Save/Share/Comment CTA (editorial fixes land in migration step 7);
vertical-short keeps its "no like and subscribe" close. No other skill gets
a CTA.]**

### 3.3 `timeline.json` — versioned schema

Audio is generated first; the timeline is the single timing source every
engine consumes. Times are seconds (float, millisecond precision), cue times
relative to scene start, scene `start` relative to the whole track.

```json
{
  "schema_version": "1.0.0",
  "core_version": "1.0.0",
  "audio": "audio/voice.wav",
  "duration": 14.2,
  "voices": { "narrator": "af_heart" },
  "scenes": [
    {
      "key": "intro",
      "label": "The problem",
      "start": 0.0,
      "duration": 14.2,
      "cues": [
        {
          "index": 0,
          "speaker": "narrator",
          "caption": "Message queues look simple.",
          "tts": "Message queues look simple.",
          "start": 0.5,
          "end": 2.41,
          "words": [
            { "text": "Message", "start": 0.5,  "end": 0.94, "estimated": true },
            { "text": "queues",  "start": 0.94, "end": 1.38, "estimated": true },
            { "text": "look",    "start": 1.38, "end": 1.72, "estimated": true },
            { "text": "simple.", "start": 1.72, "end": 2.41, "estimated": true }
          ]
        }
      ]
    }
  ]
}
```

JSON Schema (abridged; full file ships as `timeline.schema.json (vendored alongside this file)`):

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "vidanimation/timeline/1.0.0",
  "type": "object",
  "required": ["schema_version", "duration", "scenes"],
  "properties": {
    "schema_version": { "const": "1.0.0" },
    "core_version":   { "type": "string" },
    "audio":          { "type": "string" },
    "duration":       { "type": "number", "minimum": 0 },
    "voices":         { "type": "object", "additionalProperties": { "type": "string" } },
    "scenes": {
      "type": "array", "minItems": 1,
      "items": {
        "type": "object",
        "required": ["key", "start", "duration", "cues"],
        "properties": {
          "key":      { "type": "string", "pattern": "^[a-z0-9][a-z0-9_-]*$" },
          "label":    { "type": "string" },
          "start":    { "type": "number", "minimum": 0 },
          "duration": { "type": "number", "exclusiveMinimum": 0 },
          "cues": {
            "type": "array", "minItems": 1,
            "items": {
              "type": "object",
              "required": ["index", "speaker", "caption", "start", "end"],
              "properties": {
                "index":   { "type": "integer", "minimum": 0 },
                "speaker": { "type": "string" },
                "caption": { "type": "string", "minLength": 1 },
                "tts":     { "type": "string" },
                "start":   { "type": "number", "minimum": 0 },
                "end":     { "type": "number", "exclusiveMinimum": 0 },
                "pose":    { "type": "string" },
                "words": {
                  "type": "array",
                  "items": {
                    "type": "object",
                    "required": ["text", "start", "end"],
                    "properties": {
                      "text":      { "type": "string" },
                      "start":     { "type": "number", "minimum": 0 },
                      "end":       { "type": "number", "exclusiveMinimum": 0 },
                      "estimated": { "type": "boolean", "default": false }
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}
```

Invariants the audio builder must guarantee (checked in QA):

- Scene durations sum to `duration` within 0.05 s; last scene padded.
- Cues are ordered, non-overlapping, inside their scene; `end > start`.
- `words`, when present, tile the cue's `[start, end]` without gaps.
  Word timings from character-count splitting must set `"estimated": true`
  (today vertical-short does this silently — **[resolved: allowed, but
  labelled, and QA notes the drift risk]**). Forced alignment, if added
  later, flips `estimated` to `false` with no schema change.
- `pose` is editorial-only (one of its 6 pose IDs); other engines ignore it.
- Unknown fields are ignored by consumers; breaking changes bump
  `schema_version` major and the core version with it.

**Engine adapters** (each skill keeps only its adapter, ~20 lines):

| Engine | Consumes | Notes |
|---|---|---|
| pycairo | `scenes[].cues[].start` | `scene(g, t, cue, dur)`; `p(t, cue[i])` ease-out progress, as today |
| ManimGL | per-scene `cues[].start`, `duration` | Replaces today's `T[key].cues`/`T[key].duration`; `CueScene.at(i)`/`finish()` unchanged in shape; one `audio/<key>.wav` per scene still allowed, sliced from the master track |
| Motion Canvas | per-scene `start`, `duration`, `cues[].start` | Replaces today's `{start, duration, cues:[floats]}`; `cues.ts` helper reads the same fields. **[resolved: `[cue]` markers in the script are retired — cues are narration lines, as in every other skill]** |
| Remotion (editorial) | `cues[]` + `words[]` + `pose` | Caption chunks = word groups of 3–6 with hinge words marked in `script.md`; pose switches at cue starts; frames = `round(seconds * 30)` |

The canonical builder is `tools/audio_builder.py`, vendored into every
skill as `references/audio_builder.py` by `tools/sync_core.py` (same
generated-copy rule as this file). It reads the §3.2 `SCENES`/`VOICES`
(plus optional editorial `POSES`), synthesises with Kokoro, and emits
`audio/voice.wav`, schema-1.0.0 `timeline.json` and the SRT. Its
`--mode estimated` smoke path performs **no TTS** (labelled sine/silence,
estimated durations) and must never ship; such timelines carry the
extension fields `x_audio_mode: "estimated"` and `x_audio_warning`
(unknown fields are ignored by consumers, §3.3 invariants; formalising
the field is a schema-1.1 candidate). `--mode kokoro` fails loudly if
the package or model files are missing — no silent fallback.

### 3.4 Audio spec

- **TTS:** Kokoro ONNX (`kokoro-v1.0.onnx`, `voices-v1.0.bin` in `~/voices/`),
  voice `af_heart`, speed **1.12**, 24 kHz. Story characters: distinct
  Kokoro voices recorded in `VOICES` (e.g. `am_michael`, `bf_emma`,
  `bm_george`, `af_bella`); narrator stays `af_heart` at 1.12.
- **Pacing profiles** (lead / gap between lines / tail, per scene):
  - landscape: **0.5 s / 0.35 s / 0.95 s** (explainer + manim today).
  - vertical + editorial: **0.3 s / 0.25 s / 0.6 s** (vertical-short today).
  - **[resolved: motion-canvas's 0.25 s in-scene / 0.6 s between-scene gaps
    are retired; it uses the landscape profile like the other 16:9 skills.]**
- **Loudness:** integrated **−16 LUFS ±1**, true peak **≤ −1.0 dBTP**,
  measured on the final mux (ffmpeg `loudnorm` measure pass, then linear
  gain; no dynamic compression). **[resolved: replaces explainer's
  "normalize to 0.89 peak", which sets peak but not perceived loudness.]**
  Micro-SFX (editorial) sit ≥ 12 dB below voice; music, if ever used,
  ≥ 18 dB below and listed in the asset manifest.
- **Encode:** AAC-LC **160 kbps**, 48 kHz, stereo (voice duplicated if mono
  source). **[resolved: 160k everywhere; motion-canvas's 192k retired —
  160k is already transparent for TTS voice and matches explainer/manim.]**
- **Video encode:** H.264 libx264, CRF 18, yuv420p, 30 fps, `+faststart`,
  SRT muxed as `mov_text` subtitle track. (Preserved from explainer/manim.)

### 3.5 Captions, SRT and safe zones

- **SRT always**, generated from cue timings, plus the `mov_text` track.
  Character lines prefixed `Name: `; narrator unprefixed (story rule,
  generalised).
- **Reading speed:** ≤ 20 characters/second, target ≤ 17; max **42 chars
  per line, 2 lines**; min cue duration 0.8 s; ≥ 80 ms gap between cues.
  A line that breaks CPS gets split or the narration gets shortened —
  never sped up.
- **Burned-in captions:** vertical-short — Inter Bold 64 px, white, current
  word in scene accent, ≤ 2 lines centred in the caption zone (as today).
  Editorial — 56–64 px grotesque, 3–6 word chunks, 1–2 hinge words in
  crimson italic serif (as today). Landscape — no burned-in captions;
  subtitle track only.
- **Safe zones:**
  - 16:9 (1920×1080): 96 px side margins, 64 px top/bottom; persistent
    chrome (scene label, progress bar) inside the top 64 px band; nothing
    essential in the bottom 96 px (player controls/subtitles).
  - 9:16 (1080×1920): 90 px side margins (vertical-short today); top
    140 px and bottom 320 px kept free of essential content (platform UI);
    right edge `x > 940` free of essential content **except** the
    editorial presenter, which is sized/placed to end at x = 940 (editorial fix in migration step 7).
    **[resolved: editorial's caption `right: 120` (edge at x=960) becomes
    `right: 140`.]**
  - Minimum text size: 40 px at 1080p landscape (motion-canvas today),
    44 px vertical (vertical-short today).

### 3.6 Style tokens

Base (dark) token set — explainer/system-design/story/compare/vertical/
manim/motion-canvas. Ships as `shared/tokens.json`; values preserved:

```json
{
  "bg": "#0A0F1E", "panel": "#131C33", "hairline": "#2A3858",
  "text": "#E8ECF4", "muted": "#8C98B3",
  "accents": ["#2DD4BF", "#A78BFA", "#FBBF24", "#FB7185", "#60A5FA", "#4ADE80"],
  "font": "Inter", "fontMono": "monospace (paths, code, IDs)",
  "motion": { "appear": "fade + slide-up, ease-out cubic",
              "pop": "back-ease", "sceneCrossfadeS": 0.45 }
}
```

Rules: one accent per scene (compare: one accent per option, fixed for the
whole video); nothing moves without a reason tied to the narration;
persistent chrome = scene number/label + thin progress bar (vertical:
progress bar at the very top, no scene label).
**[resolved: motion-canvas's example colours `#0f1115 / #f5f5f5 / #4cc9f0`
are replaced by the tokens above — it claimed the explainer palette but
didn't use it. Manim background stays `#0A0F1E` via `custom_config.yml`,
not ManimGL's default `#333333`.]**

Editorial token set stays in its skill as a named override (paper `#F7F5F0`,
dot `#D8D3C8`, ink `#141414`, card `#FFFFFF`, crimson `#C82829`, green
`#1E8E3E`, slate `#6B6860`) — its internal fixes land in migration step 7. Story's warmer
per-scene backgrounds are an override at low saturation over the base tokens.

### 3.7 Deliverables (every skill, one folder named for the subject)

```text
<name>.mp4            # H.264, AAC 160k, mov_text subtitles, faststart
<name>.srt
script.md             # storyboard + narration + timestamps
timeline.json         # schema §3.3
sources.md            # §3.8 — required for factual videos
assets.md             # §3.8 — asset/licence manifest
contact-sheet.png     # §4
qa.md                 # §4 checklist, filled in, incl. listened-to note
src/                  # script.py, scenes.py, lib.py, build.py (or engine equiv.)
README.md             # rebuild steps, exact commands, versions used
```

Vertical cuts: `<name>-short.mp4` / `<name>-short.srt`, same folder as the
long video if one exists (vertical-short today). Editorial adds
`public/poses/` + SFX to `src/` inventory (editorial fixes, migration step 7). Thumbnail/title/description
are **not** core deliverables in v1.0.0 — **[resolved: optional extras,
listed in the folder README if made]**.

### 3.8 Sources and asset/licence manifest

- **`sources.md`** — required for explainer, system-design, compare and any
  factual short. Every on-screen fact, number and score traces to a source
  line (title, URL/path, date accessed). Unconfirmed ⇒ shown as
  "unverified", never as a score (compare rule, generalised). Built vs
  planned status noted per component (explainer/system-design rule).
- **`assets.md`** — every non-generated asset: fonts (Inter; editorial's
  serif — §3.6), presenter pose PNGs, SFX, music, screenshots, logos,
  trademarks. Columns: asset, source, licence, attribution required?,
  where used. Rules: original characters only, never known/look-alike
  characters or brand figures (story rule, generalised); logos/screenshots
  only when the video is *about* that product and the use is nominative;
  no asset without a licence line ships.
- **Repo level:** add a `LICENSE` for the skills themselves and a
  `CHANGELOG.md`; each skill carries `version:` in frontmatter, bumped with
  the core version it was synced against.

### 3.9 Dependency pinning

- `shared/versions.md` records the **tested** set: Python version, pip
  packages (`pycairo numpy pillow kokoro-onnx soundfile`, `manimgl` in its
  own venv — never mixed with ManimCommunity), Node 20 LTS + Motion Canvas
  / Remotion versions, ffmpeg version, Inter font version, and SHA-256
  checksums of `kokoro-v1.0.onnx` / `voices-v1.0.bin`.
- Per-project lockfiles where the engine has them (`package-lock.json` for
  Motion Canvas/Remotion; `requirements.txt` with exact pins for pycairo/
  Manim builds). **[resolved: `npm init @motion-canvas@latest` is a
  scaffold step only; the scaffolded versions get pinned in the lockfile
  and recorded in versions.md after the first successful render.]**
- Remotion licence note (company licence above a size threshold, today only
  in the repo README) moves into editorial's SKILL.md and core §3.9 so it
  surfaces at build time.
- "Long renders run in a cloud thread, not in the chat" (explainer today)
  becomes a core rule for all engines.

---

## 4. QA checklist (`qa.md` template)

Copy into each build folder as `qa.md`; every box ticked or marked N/A with
a reason before delivery.

```markdown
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
```

Reference commands:

```bash
ffprobe -v error -show_streams -show_format <name>.mp4
ffmpeg -i <name>.mp4 -af loudnorm=print_format=json -f null -   # measure
ffmpeg -i <name>.mp4 -vf "select='eq(n\,<frame>)'" -vframes 1 frame.png
```

---
