---
name: "explainer-video"
description: "Make a narrated 2–5 min landscape (1920x1080) explainer video with animated infographics, Kokoro voiceover and captions for a tool, project, spec or idea. Default factual video; not for architecture-first walkthroughs (system-design-video), character stories (story-video), scored comparisons (compare-video), vertical shorts (vertical-short / editorial-explainer-short), or maths/transform-led pieces (manim-video)."
version: "1.0.0"
core_version: "1.0.0"
---

# Explainer video with infographics and voice

Use this when Yash asks for an explainer, walkthrough or overview video of a tool, spec, plan or idea. The output is a 2 to 5 minute 1920x1080, 30 fps MP4 with animated infographic scenes, a local text-to-speech narration, burned-in timing from the audio and an English subtitle track.

The reference build is the AI Brain explainer (pycairo + ffmpeg + Kokoro TTS): script.py holds the narration, scenes.py draws each scene, lib.py is the drawing toolkit, build.py synthesizes audio and renders. Reuse that structure.

## Workflow

1. **Read the source first.** Read the spec, repo, doc or notes the video is about. Note what is built versus planned, and never show planned work as done.
2. **Write the script and storyboard** to `script.md` before any code: 8 to 14 scenes, each with a title, an "On screen" line describing the infographic, and 2 to 5 short narration lines. Arc: title, problem, idea, how it works (one scene per part), architecture, status or roadmap, outro. Lines are plain spoken English, one idea each, under about 25 words.
3. **Encode the narration** in `script.py` as `SCENES = [(key, label, [(caption, tts_or_None), ...]), ...]`. Give a separate TTS string only where the voice would misread a term (for example "sequel light" for SQLite, "launch D" for launchd).
4. **Generate audio first** (`python build.py audio`). Kokoro ONNX (`kokoro-v1.0.onnx`, `voices-v1.0.bin`), voice `af_heart`, speed 1.12, 24 kHz. Per scene: 0.5 s lead, 0.35 s gap between lines, 0.95 s tail. Record every cue's start time and each caption's start and end in `timeline.json`. Normalize the full track to 0.89 peak.
5. **Draw scenes timed to the cues.** Each scene function is `scene(g, t, cue, dur)`: elements appear when their narration line starts (`p(t, cue[i])` ease-out progress), so edits to the script re-time the animation automatically.
6. **Render** (`python build.py video`): render scenes in parallel to raw BGRA frames piped into ffmpeg (libx264, CRF 18, yuv420p), concat the segments, then mux the narration (AAC 160k), the SRT as a `mov_text` subtitle track and `+faststart`.
7. **Check before delivering.** Render a still from the middle of every scene into a contact sheet and look at it for overlaps, cut-off text and empty frames. Confirm duration and streams with ffprobe. Say plainly that the audio wasn't listened to if it wasn't.

## Visual style

- Dark navy background (#0A0F1E) with a soft second tone, panels #131C33 with #2A3858 hairlines, text #E8ECF4, muted #8C98B3.
- Accent palette: teal #2DD4BF, violet #A78BFA, amber #FBBF24, coral #FB7185, blue #60A5FA, green #4ADE80. One accent per scene.
- Inter for text, a monospace font for paths, code and commands.
- Infographic vocabulary: rounded cards with a faint glow, chips/pills for labels, flow diagrams with animated particles along arrows, app tiles, an animated force-laid-out knowledge graph, progress and memory bars, code that types itself out.
- Motion: fade plus slide-up appear (ease-out cubic), back-ease for pops, 0.45 s crossfade between scenes, slow background drift. Nothing moves without a reason tied to the narration.
- Persistent chrome: scene number and label, a thin overall progress bar.

## Deliverables

Put everything in one folder named for the subject:
- `<name>.mp4` (H.264 1080p30, AAC narration, English subtitle track)
- `<name>.srt`
- `script.md` (storyboard and narration with timestamps)
- `contact-sheet.png` (one frame per scene)
- `src/` (script.py, scenes.py, lib.py, build.py) and a README with rebuild steps

## Writing rules for the narration

- Natural, plain sentences. No hype words, no em dashes, no filler like "let's dive in".
- Say what something does for the viewer, then how.
- Keep numbers and names exact from the source.

## Dependencies

Python venv with `pycairo numpy pillow kokoro-onnx soundfile`, plus ffmpeg and the Inter font. Download the Kokoro model files from the kokoro-onnx GitHub release into `~/voices/`. Long renders run in a cloud thread, not in the chat.