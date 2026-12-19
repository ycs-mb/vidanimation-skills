---
name: motion-canvas-video
description: "Make a narrated landscape vector-animation video with Motion Canvas (TypeScript generators), timed to a Kokoro voiceover, for diagrams that build, code walkthroughs and UI-style motion. Not for heavy maths, equations or transforms (manim-video), character stories (story-video), or when Manim/Remotion/editorial style was named."
version: "1.0.0"
core_version: "1.0.0"
---

# Motion Canvas Video

Scenes are written in Motion Canvas (github.com/motion-canvas/motion-canvas, MIT):
TypeScript scenes built from generator functions, with tweens, signals, layouts,
LaTeX, code blocks and a camera. Voice, audio-first flow, format, captions, style
tokens, encode, deliverables and QA are the shared core's — see below.

Use it when the video is mostly crisp 2D vector motion: diagrams that build, code that
types and highlights, shapes that morph, UI mockups. For heavy math use manim-video. For
character stories use story-video.

## Shared core

Format, script format, timeline, audio, captions/safe zones, style tokens,
encode, deliverables, sources/assets, dependency pinning, writing rules and
QA are defined once in `references/CORE.md` (§3.1–§3.9, §4). Follow it; do
not restate its numbers here. Deliberate differences are listed under
Overrides at the end.

## Stack

- Node and npm per `references/CORE.md` §3.9 (tested versions recorded in
  `shared/versions.md` once the smoke test lands, migration step 6)
- Motion Canvas project scaffolded with `npm init @motion-canvas@latest`
  - pick TypeScript
  - exporters: Image sequence (built in). Video (FFmpeg) is optional; this skill muxes
    audio itself with ffmpeg, which is easier to check.
  - scaffold versions get pinned in the lockfile per core §3.9
- Kokoro TTS, ffmpeg and ffprobe per core §3.4/§3.9
- Playwright (Chromium) to press RENDER headlessly on a cloud machine

## Workflow

1. **Script.** Write narration per scene as short sentences. Mark cue points with `[cue]`
   where a visual change should land. Keep each scene 8 to 25 s.
2. **Audio first** per `references/CORE.md` §3.4 (landscape pacing profile —
   this skill's former shorter gaps are retired) and §3.3 timeline. Until the
   step-5 adapter lands, the builder writes one `audio/voice.wav` and
   `src/timeline.json` in the shape below; step 5 replaces it with the schema
   timeline and retires `[cue]` markers.
   ```json
   {"intro": {"start": 0.0, "duration": 14.2, "cues": [0.0, 3.1, 7.8, 11.0]},
    "flow":  {"start": 14.2, "duration": 19.6, "cues": [0.0, 4.4, 9.0, 15.2]}}
   ```
   Cue times are relative to the scene start. Scene durations must add up exactly to the
   wav length (pad the last scene).
3. **Scaffold.** `npm init @motion-canvas@latest` in the work folder, then `npm install`.
   Put the wav in `audio/` and `timeline.json` in `src/`.
4. **Project file** (`src/project.ts`):
   ```ts
   import {makeProject} from '@motion-canvas/core';
   import intro from './scenes/intro?scene';
   import flow from './scenes/flow?scene';
   import audio from '../audio/voice.wav';

   export default makeProject({
     scenes: [intro, flow],
     audio,
   });
   ```
5. **Cue helper** (`src/cues.ts`). Time is driven by timeline.json, not by editor time
   events, so a re-recorded voiceover only needs a new JSON:
   ```ts
   import {waitFor} from '@motion-canvas/core';
   import T from './timeline.json';

   export function cues(key: keyof typeof T) {
     const s = T[key];
     let used = 0;                       // seconds this scene has spent so far
     return {
       // wait until cue i, given that `spent` seconds of animation already ran
       *at(i: number) {
         const gap = s.cues[i] - used;
         if (gap > 0) { yield* waitFor(gap); used += gap; }
       },
       // run an animation and count its length
       *run(dur: number, anim: Generator) { yield* anim; used += dur; },
       *finish() {
         const left = s.duration - used;
         if (left > 0) yield* waitFor(left);
       },
     };
   }
   ```
   Pass every tween through `run(dur, ...)` with the same duration you gave the tween,
   so `used` stays accurate. Keep tween durations shorter than the gap to the next cue.
6. **Scene** (`src/scenes/intro.tsx`):
   ```tsx
   import {makeScene2D, Rect, Txt} from '@motion-canvas/2d';
   import {createRef, all} from '@motion-canvas/core';
   import {cues} from '../cues';

   export default makeScene2D(function* (view) {
     const c = cues('intro');
     view.fill(tokens.bg); // core §3.6 tokens, imported from references/tokens.json copy
     const title = createRef<Txt>();
     const box = createRef<Rect>();
     view.add(<Txt ref={title} text="Message queues" fontSize={96} fill={tokens.text} opacity={0} />);
     view.add(<Rect ref={box} width={420} height={220} radius={24} stroke={tokens.accents[4]} lineWidth={6} y={220} scale={0} />);

     yield* c.at(0);
     yield* c.run(0.8, title().opacity(1, 0.8));
     yield* c.at(1);
     yield* c.run(0.6, all(title().y(-260, 0.6), box().scale(1, 0.6)));
     yield* c.at(2);
     yield* c.run(1.0, box().position.x(300, 0.5).to(-300, 0.5));
     yield* c.finish();
   });
   ```
   Style: core tokens and rules (`references/CORE.md` §3.6, minimum text
   size §3.5); one accent per idea. Import token values rather than
   hard-coding palette hexes in scenes.
7. **Video settings.** Run `npm start` once, open the editor (localhost:9000), open Video
   Settings and set the core landscape frame and frame rate
   (`references/CORE.md` §3.1), scale 1, exporter Image sequence (PNG). The
   editor saves these to the project's `.meta` file, so later headless
   renders reuse them. Check the audio offset is 0.
8. **Render headless.** Motion Canvas renders from the editor's RENDER button (there is no
   official render CLI). On a cloud machine, start the dev server and press the button
   with Playwright:
   ```js
   // render.mjs
   import {chromium} from 'playwright';
   const b = await chromium.launch();
   const p = await b.newPage();
   await p.goto('http://localhost:9000/');
   await p.getByRole('button', {name: /render/i}).click();
   // wait until the frame count in output/ stops growing, then close
   ```
   Run `npm start &`, wait for the port, then `node render.mjs`. Frames land in
   `output/project/` (configurable with the `output` option in vite.config.ts). If the
   button selector misses, take a screenshot of the page and adjust it.
9. **Mux.**
   ```bash
   # encode settings per references/CORE.md §3.4 (AAC bitrate is the core
   # value everywhere; this skill's former higher bitrate is retired)
   ffmpeg -y -framerate <core fps> -i output/project/%06d.png -i audio/voice.wav \
     -c:v libx264 -crf <core crf> -pix_fmt yuv420p -c:a aac -b:a <core aac> -shortest \
     -movflags +faststart out/video.mp4
   ```
   Check the frame file pattern first (`ls output/project | head`) and match the padding.
   Add captions per core §3.5 (SRT from cue timings, subtitle track).
10. **Check** per `references/CORE.md` §4, including the listened-to note.

## Notes

- `waitUntil('name')` time events are the editor's own way to sync with audio. They are
  great when a person drags cues by hand, but this skill uses timeline.json so an agent can
  render without touching the editor.
- Animations ignore resolution changes, so lock the core frame (core §3.1)
  before writing scenes.
- Not test-rendered yet by this repo. The first real run should confirm the RENDER selector,
  the `.meta` settings path and the frame filename pattern, and fold fixes back in here.

## Overrides

None. Resolved core values applied in step 4: landscape pacing profile,
core palette tokens (former example colours retired), core AAC bitrate.
