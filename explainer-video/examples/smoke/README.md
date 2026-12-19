# explainer-video smoke / reference build

5–10 s pycairo reference build (migration step 6). This replaces the old
external "AI Brain" reference: everything needed is in this folder plus
the skill's vendored `references/` core.

## Rebuild from a clean checkout

```bash
cd explainer-video/examples/smoke
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt   # pycairo needs libcairo2-dev + pkg-config
# Kokoro models (real voice): download kokoro-v1.0.onnx + voices-v1.0.bin
# from the kokoro-onnx model-files-v1.0 release into ~/voices/
# (SHA-256s in shared/versions.md). Without them, use --mode estimated
# (labelled sine/silence, smoke only, must not ship).
python build.py all --mode kokoro      # or --mode estimated
ffprobe build/smoke.mp4
```

Outputs: `build/smoke.mp4`, `build/captions.srt`, `build/timeline.json`,
`build/contact-sheet.png`, `build/audio/voice.wav` (+ `BUILD-MODE.txt`).

Layout: `script.py` narration (core §3.2), `scenes.py` cue-timed scene
functions, `lib.py` token-driven drawing helpers, `timeline_loader.py`
adapter, `build.py` audio+render+mux. Copy this shape for a real
explainer; other pycairo skills copy `timeline_loader.py`/`lib.py` into
their own `examples/smoke/` rather than referencing this folder.
