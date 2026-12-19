# vidanimation-skills

Agent skills for making narrated, animated 1080p videos with free tools (pycairo, ffmpeg, Kokoro TTS).

| Skill | What it makes |
|---|---|
| [explainer-video](explainer-video/SKILL.md) | Explainer with animated infographics, voiceover and captions. The base pipeline the others reuse. |
| [system-design-video](system-design-video/SKILL.md) | Architecture walkthrough: context and container views, sequence diagrams, failure paths, trade-offs. |
| [story-video](story-video/SKILL.md) | Animated story with original characters and a voice per character. |
| [compare-video](compare-video/SKILL.md) | Side-by-side comparison with weighted scorecards and a recommendation. |
| [vertical-short](vertical-short/SKILL.md) | 60 to 90 second 9:16 short with burned-in word-by-word captions, for mobile. |
| [editorial-explainer-short](editorial-explainer-short/SKILL.md) | 9:16 editorial Short in a dot-grid paper, neo-brutalist style with crimson serif captions and a 6-pose presenter (Remotion). Experimental until its smoke test passes with real poses/SFX/fonts recorded in `assets.md`. |
| [manim-video](manim-video/SKILL.md) | 3Blue1Brown-style animation with ManimGL (3b1b/manim), timed to a Kokoro voiceover. |
| [motion-canvas-video](motion-canvas-video/SKILL.md) | Vector animation in TypeScript with Motion Canvas, timed to a Kokoro voiceover. |

## Routing — which skill for which request

Pick **one primary skill** (owns format, engine and deliverables) and,
optionally, **one modifier** (a genre arc borrowed from another skill).
Decide in this order:

1. **Explicit engine or style named by the user wins** — Manim,
   3Blue1Brown-style, Motion Canvas, Remotion, or the editorial
   dot-grid/presenter style makes that skill primary, whatever the genre.
2. **Format next** — vertical / 9:16 / Short / Reel / TikTok / 60–90 s
   makes `vertical-short` primary (unless step 1 chose editorial).
3. **Genre next** — architecture/flows/failures, character story,
   comparison, maths/transforms, UI/code motion, else `explainer-video`
   as the default.
4. **Modifiers compose, they don't compete** — a genre arc can be borrowed
   by a format/style primary (e.g. `vertical-short` + compare arc); the
   modifier's factual rules still apply.
5. **Ties** go to the more specific skill over `explainer-video`, and to
   `vertical-short` over `editorial-explainer-short`: editorial is opt-in
   by style, never the default short.

| Request signals | Primary skill | Modifier |
|---|---|---|
| "editorial", dot-grid paper, neo-brutalist, crimson serif captions, presenter avatar, Remotion, prompt cards | `editorial-explainer-short` | genre arc if any |
| Manim, 3Blue1Brown-style, equations, graphs, transforms, algorithm state, signals | `manim-video` | — |
| Motion Canvas, TypeScript animation, code typing/highlighting, UI mockup motion, layout-driven diagrams | `motion-canvas-video` | — |
| Short / Reel / TikTok / vertical / 9:16 / 60–90 s, no style named | `vertical-short` | genre arc if any |
| Architecture, components, data flow, sequence, failure paths, trade-offs, "under the hood" | `system-design-video` | — |
| Story, character-led, "tell it as a story", animated short with characters | `story-video` | — |
| Compare, versus, which one, before/after, decision between 2–4 options | `compare-video` | — |
| Explain / walkthrough / overview of a tool, spec, plan or idea (default) | `explainer-video` | — |

Vertical Manim and vertical story are **flagged overrides**, not
first-class formats: the named engine/format still wins, but the result
is experimental until a vertical smoke test exists. State the pick in
one line before building ("Routing: vertical-short (primary) + compare
arc (modifier)") so a wrong pick is cheap to correct.

## Shared core

All eight skills share one contract — script format, `timeline.json`
schema, audio/caption/style specs, deliverables and QA — in
[`shared/CORE.md`](shared/CORE.md) (core_version 1.0.0), with
[`shared/timeline.schema.json`](shared/timeline.schema.json) and
[`shared/tokens.json`](shared/tokens.json). Each skill folder carries
generated copies under `references/`, vendored by
`python tools/sync_core.py` (`--check` verifies they are in sync), so a
copied folder stays self-contained. Edit the core only in `shared/`.

## Install

Copy a skill folder into `~/.claude/skills/` (Claude Code) or upload it as a skill in Claude. Each folder is self-contained: the shared core travels with it under `references/`.

## Shared stack

Python venv with `pycairo numpy pillow kokoro-onnx soundfile`, ffmpeg, the Inter font, and the Kokoro model files (`kokoro-v1.0.onnx`, `voices-v1.0.bin`) from the kokoro-onnx GitHub release.

## Related open-source tools

- [3b1b/manim](https://github.com/3b1b/manim) and [ManimCommunity/manim](https://github.com/ManimCommunity/manim) with [manim-voiceover](https://github.com/ManimCommunity/manim-voiceover)
- [motion-canvas](https://github.com/motion-canvas/motion-canvas)
- [remotion](https://github.com/remotion-dev/remotion) (company licence needed above a size threshold)
- [OpenMontage](https://github.com/OpenMontageInc/OpenMontage)
- [anything2explainer](https://github.com/Vincentwei1021/anything2explainer)
- [html-video](https://github.com/nexu-io/html-video)
- [gitdiagram](https://github.com/ahmedkhaleel2004/gitdiagram)
- [Toonflow](https://github.com/HBAI-Ltd/Toonflow-app)
- [synctoon](https://github.com/Automate-Animation/synctoon)

## Licence

MIT for skill text and code — see [`LICENSE`](LICENSE). Presenter pose artwork and SFX are local-only and not covered by the MIT licence; see [`assets.md`](assets.md).
