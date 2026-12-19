# manim-video smoke example

One ManimGL scene, three narration cues, about 7 seconds: a circle
stretched into an ellipse while its equation changes form. It exists
to prove the whole manim-video path end to end from a clean checkout:
`script.py` narration, audio-first timing, the `cue_scene.py`
timeline adapter, a cue-timed transform, and the core style tokens.
It is not a deliverable video; a real build follows
`../../SKILL.md` and `../../references/CORE.md`.

Files:

- `script.py` — narration in the unified format (core §3.2):
  one scene, `(speaker, caption, tts_or_None)` 3-tuples.
- `scenes.py` — `TransformSmoke`, a `cue_scene.CueScene` subclass.
  Text only, no `Tex`, so no LaTeX is needed (see conditions).
- `cue_scene.py` — the Manim timeline adapter (already in the repo;
  reads schema-1.0.0 `timeline.json`, adds the per-scene WAV).
- `custom_config.yml` — core background token `#0A0F1E`, 1920×1080
  at 30 fps, output under `build/videos/`.
- `requirements.txt` — exact pins (core §3.9), including the
  load-bearing `setuptools<81` pin explained in that file.

Everything generated lands in `build/`; delete it freely, and do
not commit it.

## Rebuild from a clean checkout

System dependencies first: Python 3.10+ (tested on 3.12.3), ffmpeg,
OpenGL, and pango (`libpango1.0-dev` on Debian/Ubuntu; ManimPango
builds from sdist against it). On headless Linux, `xvfb` as well.
LaTeX is not required. Inter is the core font; without it Pango
falls back to a system sans, which is fine for a smoke render.

```sh
cd manim-video/examples/smoke
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Kokoro models go in `~/voices/` (core §3.4). Download once and
verify the checksums:

```sh
mkdir -p ~/voices
curl -L -o ~/voices/kokoro-v1.0.onnx \
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -o ~/voices/voices-v1.0.bin \
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
sha256sum ~/voices/kokoro-v1.0.onnx ~/voices/voices-v1.0.bin
# kokoro-v1.0.onnx  7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
# voices-v1.0.bin   bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
```

Audio first (core §3.3–§3.4). `--scene-wavs` writes the per-scene
WAV ManimGL muxes; `--mode kokoro` fails loudly if the package or
models are missing, with no silent fallback:

```sh
.venv/bin/python ../../../tools/audio_builder.py script.py \
  --out-dir build --scene-wavs --mode kokoro
# writes build/audio/voice.wav, build/audio/transform.wav,
# build/timeline.json, build/captions.srt
```

Loudness (core §3.4: −16 LUFS ±1, true peak ≤ −1.0 dBTP, linear
gain only). Note the builder's `--normalize` gains only the master
`voice.wav`, not the per-scene WAVs ManimGL actually muxes, so gain
the scene WAV explicitly. This is exact for a one-scene smoke; a
multi-scene build must apply one shared gain from the master track
to every scene WAV, not normalise scenes individually.

```sh
.venv/bin/python ../../../tools/audio_builder.py loudness \
  build/audio/transform.wav build/audio/transform.norm.wav
mv build/audio/transform.norm.wav build/audio/transform.wav
```

Render. Run from this folder so ManimGL picks up
`custom_config.yml`. Do not pass `--fps` (broken in manimgl 1.7.2;
30 fps comes from the config). On a machine with a display, drop
the `xvfb-run` wrapper:

```sh
xvfb-run -a -s "-screen 0 1920x1080x24" \
  .venv/bin/manimgl scenes.py TransformSmoke -w --hd
# writes build/videos/TransformSmoke.mp4
```

Expected: 1920×1080, 30 fps, H.264 yuv420p, about 7.4 s, with the
narration muxed as AAC. Duration follows the timeline (7.334 s when
last measured); a script edit re-times it after the audio step.

No Kokoro models handy? `--mode estimated` in the audio step
renders the same timing with a labelled test sine instead of
speech. It proves sync and rendering only and must never ship
(core §3.3); the timeline and `build/audio/BUILD-MODE.txt` say so.

## Assemble and QA pointers

The ManimGL output is a scene render, not the core deliverable
(core §3.4, §3.7): its audio is mono 24 kHz AAC and there is no
subtitle track. Assemble the deliverable encode with ffmpeg:

```sh
ffmpeg -i build/videos/TransformSmoke.mp4 -i build/captions.srt \
  -map 0:v -map 0:a -map 1:s \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 160k -ar 48000 -ac 2 -c:s mov_text \
  -movflags +faststart build/transform-smoke.mp4
```

Then run the core §4 QA checklist: `ffprobe` structure and duration
against `build/timeline.json` (within 0.1 s), mid-scene and
cue-boundary frames looked at, SRT text against the narration,
caption CPS (the builder warns; ≤ 20 is the max, §3.5), loudness
re-measured on the final mux (`ffmpeg -i <file> -af
loudnorm=print_format=json -f null -`), and an honest
listened-to note. A real build also ships `script.md`,
`sources.md`/`assets.md` where required, a contact sheet and
`qa.md` (core §3.7); the smoke example skips those on purpose.

## Known conditions (measured 2026-12-19, manimgl 1.7.2)

- **`setuptools<81` is mandatory.** manimlib imports
  `pkg_resources`, removed in setuptools 81; a fresh
  `pip install manimgl` alone crashes on import. The pin is in
  `requirements.txt`; expect a `pkg_resources` deprecation warning.
- **Headless Linux needs Xvfb**, even with `-w`: without a display,
  pyglet raises `NoSuchDisplayException` at import. Wrap the render
  in `xvfb-run -a` as above.
- **`--fps` is broken** in 1.7.2 (the value arrives as a string and
  crashes). Omit it; the config already sets 30 fps.
- **No LaTeX needed, by design.** `Tex` fails without a TeX install
  (`latex` + `dvisvgm`); this scene uses `Text` and unicode
  superscripts. Real builds that want `Tex` must install TeX.
- **`CueScene.window(i)` is shadowed** by ManimGL's display window
  attribute, so calling it raises `TypeError`. `scenes.py` computes
  the same value as `cue_window(i)` until the adapter renames it.
- **manimgl does not put the scene folder on `sys.path`**, so
  `scenes.py` inserts its own folder before importing `cue_scene`.
- **Caption CPS runs above the 17 target** (17.9 and 18.8 when last
  measured, inside the 20 max): `af_heart` at speed 1.12 speaks at
  roughly that rate, so the target is hard to hit without pauses.
  Shorten or split lines that break 20; never speed narration up.
- **Loudness may land just outside −16 ±1 LUFS**: linear gain is
  capped by the −1.0 dBTP true-peak ceiling, and the ceiling wins
  (core §3.4 forbids dynamic compression). Last measured scene WAV:
  −17.13 LUFS at −1.00 dBTP after gain.
