# motion-canvas-video smoke build

First real headless render for this skill (migration step 6), verified
2026-12-19: 151 PNG frames, muxed MP4 1920x1080@30, 5.033 s.

## Rebuild

```bash
cd motion-canvas-video/examples/smoke
npm install
node render.mjs   # vite on :9000 + Playwright clicks RENDER, polls output/
ffmpeg -y -framerate 30 -i output/project/%06d.png \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart out/smoke.mp4
```

Confirmed facts (folded back into SKILL.md): RENDER selector
`getByRole('button', {name: /render/i})` matches exactly one button;
pre-seeded `src/project.meta` round-trips (rendering fps defaults to 60
without it — the meta pins 30); frames are `output/project/%06d.png`,
zero-based, inclusive end frame. Do not add `"type": "module"` to
package.json (CJS interop breaks `motionCanvas()`).

Browser: `render.mjs` uses Playwright with `CHROME_PATH` if set, else
the `@sparticuz/chromium` npm binary (Playwright's own Chromium download
stalled on the smoke machine; on a normal machine
`npx playwright install --only-shell chromium` should work and
`@sparticuz/chromium` can be dropped). Kill the Vite process group after
rendering or port 9000 stays held.

No audio track in this smoke (scene has no voiceover); mux-with-audio
uses the core §3.4 encode and `src/cues.ts` for cue timing.
