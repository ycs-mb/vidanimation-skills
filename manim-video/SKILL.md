---
name: manim-video
description: "Make a narrated 1–5 min landscape 3Blue1Brown-style video with ManimGL (3b1b/manim, never ManimCommunity), timed to a Kokoro voiceover, for maths, algorithms, signals, graphs and transforms. Not for UI mockups or code typing/highlighting (motion-canvas-video), character stories (story-video), or infographic-card explainers (explainer-video)."
version: "1.0.0"
core_version: "1.0.0"
---

# Manim video (ManimGL from 3b1b/manim)

Use this when Yash asks for a manim, 3Blue1Brown-style, math, algorithm
or "precise animation" video, or for an explainer where shapes, graphs,
equations or transforms carry the idea better than infographic cards.
Duration and scene count per `references/CORE.md` §3.1. It keeps the
shared audio-first, cue-timed approach and deliverables, but ManimGL
draws and renders the scenes instead of pycairo.

## Shared core

Format, script format, timeline, audio, captions/safe zones, style tokens,
encode, deliverables, sources/assets, dependency pinning, writing rules and
QA are defined once in `references/CORE.md` (§3.1–§3.9, §4). Follow it;
do not restate its numbers here. Where this skill deliberately differs, the
difference is listed under Overrides below and names the core section it
replaces.

## Engine facts (from the 3b1b/manim README and default_config.yml)

- Package is `manimgl` (`pip install manimgl`), not `manim`. Do not mix
  it with the ManimCommunity edition: install one per venv and never
  follow the other edition's docs or examples (also core §3.9).
- Python 3.10 or higher. Needs FFmpeg and OpenGL. LaTeX is optional, only
  for `Tex` and `TexText`. On Linux also install `libpango1.0-dev`.
- Light LaTeX on Ubuntu/Debian: `texlive-science texlive-fonts-extra
  texlive-latex-extra`. On a Mac, BasicTeX instead of full MacTeX.
- Render flags: `-w` write to file, `--hd` for the core landscape frame
  (core §3.1), `-l` 480p, `-m` 720p, `--uhd` 4K, `--fps` to set frame
  rate, `-s` final frame only, `-so` save final frame, `-n <k>` start at
  the k-th animation, `-t` transparent, `--file_name`, `-q` quiet.
- Engine defaults that differ from core (frame height 8 units, default
  background) are overridden in `custom_config.yml` per Overrides below;
  frame size and frame rate come from core §3.1.
- Per-project settings go in a `custom_config.yml` next to the scene file
  (output folder, asset folders, background colour, quality).
- Sound: `Scene.add_sound(path, time_offset=0, gain=None)` places audio
  on the scene's timeline, and the writer muxes it into the video.
- On a headless Linux machine with no display, wrap the command in
  `xvfb-run -a` so OpenGL has a context. Test that first with a one-line
  scene before writing the real ones.

## Workflow

1. **Read the source** and note what is built versus planned (core §3.8).
2. **Write `script.md`** (core §3.2). Pick one visual idea per scene that
   moves: a transform from one form to another, a graph being traced, a
   value tracker sweeping, a matrix acting on a grid, a packet moving
   along a path.
3. **Encode narration** in `script.py` in the unified format (core §3.2),
   then **generate audio first** per core §3.4 (landscape profile),
   emitting the schema timeline (core §3.3). One WAV per scene sliced
   from the master track is allowed (core §3.3 Manim adapter).
4. **Write one ManimGL `Scene` class per storyboard scene** in
   `scenes.py`, built on a small base class that reads the schema
   timeline (adapter shape in core §3.3; the reference build in
   `examples/smoke/`, migration step 6, is the copyable version). In
   `construct`, wait until each cue before the animation tied to it,
   give that `self.play(...)` a `run_time` that fits before the next cue,
   and finish at the scene duration. A script edit re-times the video
   after re-running the audio step.
5. **Render every scene** with `manimgl scenes.py <SceneName> -w --hd`
   at the core frame rate (under `xvfb-run -a` when headless). Run
   independent scenes in parallel.
6. **Assemble** with ffmpeg per core §3.4–§3.5 (encode, subtitle track,
   fast-start flag).
7. **Check** per core §4, with the contact sheet from `-so` stills or
   mid-scene frames.

## Visual style

Tokens per `references/CORE.md` §3.6 (background set in
`custom_config.yml`, one accent per scene). `Text` for labels in the core
font, `Tex` only when there is real math, monospace for identifiers.
Prefer the transforms manim is good at: `Transform` and
`TransformMatchingTex` between forms, `ShowCreation` for lines and
graphs, `Write` for equations, `FadeIn(shift=UP)` for labels,
`ValueTracker` with updaters for anything that sweeps, `ApplyMatrix` for
linear maps. Keep the frame uncluttered: at most one equation and one
diagram at a time; fade out what the narration has moved past. Small
persistent chrome (scene label top-left, progress bar) as a
fixed-in-frame group (core §3.6).

## Deliverables and writing

Per `references/CORE.md` §3.7 (including `custom_config.yml` in `src/`)
and §3.2. Narrate what the viewer is looking at as it moves.

## Reference

The 3b1b/videos repo holds the code for 3Blue1Brown's own videos and is
the best source of patterns, though older videos may not run on the
current manimgl.

## Overrides

- **Background from core tokens (replaces engine default):** set the core
  background token in `custom_config.yml`; never ship the ManimGL default
  background.
- **Vertical Manim is a flagged override, not first-class** (approved
  default): named-engine routing may still pick this skill, using core
  §3.5 vertical safe zones and burned-in captions, flagged experimental
  until a vertical smoke test exists.
