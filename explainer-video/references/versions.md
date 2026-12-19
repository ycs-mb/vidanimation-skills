# Tested versions — vidanimation-skills

Measured on the smoke-test machine, 2026-12-19: Ubuntu 24.04.5 LTS
x86_64, Python 3.12.3, Node v24.22.1 (core §3.9 says Node 20 LTS; the
smoke renders below ran on Node 24 — re-verify on 20 LTS before calling
it tested there), ffmpeg/ffprobe 8.1.2, system cairo 1.18.0,
pango/pangocairo 1.52.1.

Only versions actually installed and run are listed. Anything not yet
rendered is marked UNTESTED, never guessed.

## Shared audio (Kokoro)

| Item | Tested |
|---|---|
| kokoro-onnx | 0.6.1 |
| onnxruntime | 1.32.0 |
| soundfile | 0.14.0 |
| numpy (kokoro/manim venvs) | 2.5.5 |
| phonemizer / espeakng-loader | 3.6.0 / 0.2.4 (espeak-ng bundled, no system espeak) |
| `kokoro-v1.0.onnx` (325,532,387 bytes) | SHA-256 `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5` |
| `voices-v1.0.bin` (28,214,398 bytes) | SHA-256 `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |
| Model source | kokoro-onnx GitHub release `model-files-v1.0`, into `~/voices/` |

Synthesis verified: `af_heart`, speed 1.12, 24 kHz (core §3.4).

## pycairo (explainer family)

| Item | Tested |
|---|---|
| pycairo | 1.29.2 (sdist build; needs system cairo headers, `libcairo2-dev`, + pkg-config) |
| Pillow | 13.0.0 |
| jsonschema | 4.10.3 |

Smoke render verified at 1920×1080@30 with AAC + mov_text mux
(`explainer-video/examples/smoke/`).

## ManimGL

| Item | Tested |
|---|---|
| manimgl | 1.7.2 (3b1b ManimGL, never ManimCommunity) |
| setuptools | **<81 required** (80.10.2 tested): manimlib imports `pkg_resources`, removed in setuptools ≥81 |
| ManimPango | 0.7.1 (sdist build against system pango) |
| moderngl / moderngl-window / pyglet / PyOpenGL | 5.13.0 / 3.1.1 / 2.1.19 / 4.0.0 |
| scipy | 1.18.1 |

Conditions verified: headless needs `xvfb-run -a` (pyglet needs a
display even with `-w`); the `--fps` CLI flag is broken in 1.7.2 (value
arrives as `str`) — omit it, default config fps is already 30; no LaTeX
on the smoke machine, so `Tex` fails until `latex` + `dvisvgm` are
installed (`Text`/Pango works). Smoke scene is Tex-free.

## Motion Canvas

| Item | Tested |
|---|---|
| @motion-canvas/core, /2d, /ffmpeg, /ui, /vite-plugin | 3.17.2 (all) |
| vite / typescript / playwright | 5.4.21 / 5.9.3 / 1.66.1 |
| @sparticuz/chromium | 158.0.1 (Chromium 158.0.8127.0) |

Headless render verified 2026-12-19 (151 frames, 1920×1080@30 PNG
sequence, muxed 5.033 s MP4): RENDER selector
`getByRole('button', {name: /render/i})`; pre-seeded `src/project.meta`
pins rendering fps to 30 (core default is 60); frames
`output/project/%06d.png` zero-based inclusive. Playwright's own
Chromium download stalled on this machine — the npm
`@sparticuz/chromium` binary was used instead. Node 24 tested, Node 20
LTS not yet.

## Remotion (editorial)

| Item | Tested |
|---|---|
| remotion / @remotion/cli | 4.0.550 |
| react / react-dom | 18.3.1 |
| @types/react / typescript | 18.3.18 / 5.9.3 |

Render verified 2026-12-19: 1080×1920@30, 150 frames, 5.000 s H.264,
using `--browser-executable` pointing at the `@sparticuz/chromium`
binary because Remotion's Chrome Headless Shell download stalled on
this machine. Default browser download path therefore UNTESTED here.

## Fonts

Inter and Playfair Display: system fonts on the smoke machine, version
not recorded — UNTESTED as a pin. Licence lines in `assets.md`.

## Pin and tag (core 1.0.0)

This file is the pin record for `core_version: 1.0.0`. Tag
`core-1.0.0` should point at the commit where migration steps 4–9 have
all merged and `python3 tools/sync_core.py --check` is green. The
GitHub connector available to the agent has no tag-creation tool
(checked 2026-12-19: `list_tags`/`get_tag` exist, no create), so the
tag is a manual step after the stack merges:

```bash
git tag -a core-1.0.0 -m "Shared core 1.0.0" <merge-commit>
git push origin core-1.0.0
```
