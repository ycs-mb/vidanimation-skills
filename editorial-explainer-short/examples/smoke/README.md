# editorial-explainer-short smoke build

Remotion smoke composition (migration step 6), verified 2026-12-19:
1080x1920@30, 150 frames, 5.000 s, H.264. Dot-grid paper, caption chunk
with crimson hinge word, prompt card, CSS presenter placeholder at the
step-7 geometry (360 wide, right 140, bottom 160). No external assets;
real pose PNGs/SFX stay local-only per assets.md.

## Rebuild

```bash
cd editorial-explainer-short/examples/smoke
npm install
npx remotion render src/index.ts EditorialSmoke out/smoke.mp4 --codec=h264
```

If Remotion's Chrome Headless Shell download stalls (it did on the
smoke machine), pass a local Chromium:
`--browser-executable=<path-to-chromium>` (the `@sparticuz/chromium`
npm binary worked). Remotion licence: check the company-licence
threshold before commercial use (core §3.9).

This smoke passing does not by itself drop the skill's experimental
status: step 7 fixes + poses/SFX/fonts in assets.md are also required.
