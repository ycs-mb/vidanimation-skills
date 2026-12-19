---
name: manim-video
description: "Make a narrated 1–5 min landscape 3Blue1Brown-style video with ManimGL (3b1b/manim, never ManimCommunity), timed to a Kokoro voiceover, for maths, algorithms, signals, graphs and transforms. Not for UI mockups or code typing/highlighting (motion-canvas-video), character stories (story-video), or infographic-card explainers (explainer-video)."
version: "1.0.0"
core_version: "1.0.0"
---

# Manim video (ManimGL from 3b1b/manim)

Use this when Yash asks for a manim, 3Blue1Brown-style, math, algorithm or "precise animation" video, or for an explainer where shapes, graphs, equations or transforms carry the idea better than infographic cards. Output is a 1 to 5 minute 1920x1080, 30 fps MP4 with Kokoro narration and an English subtitle track.

This is a sibling of the explainer-video skill. It keeps the audio-first, cue-timed approach and the deliverables, but ManimGL draws and renders the scenes instead of pycairo.

## Engine facts (from the 3b1b/manim README and default_config.yml)

- Package is `manimgl` (`pip install manimgl`), not `manim`. Do not mix it with the ManimCommunity edition: install one per venv and never follow the other edition's docs or examples.
- Python 3.10 or higher. Needs FFmpeg and OpenGL. LaTeX is optional, only for `Tex` and `TexText`. On Linux also install `libpango1.0-dev`.
- Light LaTeX on Ubuntu/Debian: `texlive-science texlive-fonts-extra texlive-latex-extra`. On a Mac, BasicTeX instead of full MacTeX.
- Render: `manimgl scenes.py SceneName -w --hd` writes a 1920x1080 file. Other flags: `-l` 480p, `-m` 720p, `--uhd` 4K, `--fps 30`, `-s` final frame only, `-so` save final frame, `-n <k>` start at the k-th animation, `-t` transparent, `--file_name`, `-q` quiet.
- Defaults: 1920x1080, 30 fps, libx264, yuv420p, background #333333, frame height 8 units.
- Per-project settings go in a `custom_config.yml` next to the scene file (output folder, asset folders, background colour, quality).
- Sound: `Scene.add_sound(path, time_offset=0, gain=None)` places audio on the scene's timeline, and the writer muxes it into the video.
- On a headless Linux machine with no display, wrap the command in `xvfb-run -a` so OpenGL has a context. Test that first with `manimgl example_scenes.py OpeningManimExample -w -l` from a clone, or a one-line scene, before writing the real ones.

## Workflow

1. **Read the source** and note what is built versus planned, as in explainer-video step 1.
2. **Write `script.md`**: 6 to 12 scenes. For each: title, "On screen" (which mobjects and which transforms), and 2 to 5 narration lines. Pick one visual idea per scene that moves: a transform from one form to another, a graph being traced, a value tracker sweeping, a matrix acting on a grid, a packet moving along a path.
3. **Encode narration** in `script.py` with the same `SCENES` format as explainer-video, then **generate audio first** with Kokoro (af_heart, speed 1.12, 24 kHz, 0.5 s lead, 0.35 s gap, 0.95 s tail). Write one WAV per scene to `audio/<key>.wav` and every cue's start and end to `timeline.json`.
4. **Write one ManimGL `Scene` class per storyboard scene** in `scenes.py`, built on a small base class that reads the timeline:

   ```python
   from manimlib import *
   import json
   T = json.load(open("timeline.json"))

   class CueScene(Scene):
       key = ""
       def setup(self):
           self.cues = T[self.key]["cues"]          # [start_s, ...] per narration line
           self.total = T[self.key]["duration"]
           self.add_sound(f"audio/{self.key}.wav")
       def at(self, i):                            # wait until line i starts
           gap = self.cues[i] - self.time       # Scene.time: seconds elapsed in this scene
           if gap > 0: self.wait(gap)
       def finish(self):
           left = self.total - self.time
           if left > 0: self.wait(left)
   ```

   In `construct`, call `self.at(i)` before the animation tied to line i, give that `self.play(...)` a `run_time` that fits before the next cue, and end with `self.finish()`. The animation then stays in step with the voice, and a script edit re-times it after re-running the audio step.
5. **Render every scene** with `manimgl scenes.py <SceneName> -w --hd --fps 30` (under `xvfb-run -a` when headless). Run independent scenes in parallel.
6. **Assemble** with ffmpeg: concat the scene files in order (re-encode to libx264 CRF 18, yuv420p, AAC 160k), add the SRT as a `mov_text` track and `+faststart`.
7. **Check** as in explainer-video step 7: a contact sheet from `-so` stills or mid-scene frames, ffprobe for duration and streams, and say plainly if the audio wasn't listened to.

## Visual style

- Dark background #0A0F1E set in `custom_config.yml`, text #E8ECF4, one accent per scene from explainer-video's palette (teal #2DD4BF, violet #A78BFA, amber #FBBF24, coral #FB7185, blue #60A5FA, green #4ADE80).
- `Text` for labels in Inter, `Tex` only when there is real math, `Code`-style monospace for identifiers.
- Prefer the transforms manim is good at: `Transform` and `TransformMatchingTex` between forms, `ShowCreation` for lines and graphs, `Write` for equations, `FadeIn(shift=UP)` for labels, `ValueTracker` with updaters for anything that sweeps, `ApplyMatrix` for linear maps.
- Keep the frame uncluttered: at most one equation and one diagram at a time; fade out what the narration has moved past.
- Small persistent chrome (scene label top-left, progress bar) as a fixed-in-frame group, matching explainer-video.

## Deliverables

As in explainer-video: `<name>.mp4`, `<name>.srt`, `script.md`, `contact-sheet.png`, and `src/` (script.py, scenes.py, build.py, custom_config.yml, timeline.json) with a README of the rebuild steps.

## Writing rules

Same as explainer-video: plain sentences, no hype words, no em dashes, numbers and names exact from the source. Narrate what the viewer is looking at as it moves.

## Reference

The 3b1b/videos repo holds the code for 3Blue1Brown's own videos and is the best source of patterns, though older videos may not run on the current manimgl.
