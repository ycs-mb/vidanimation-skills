# vidanimation-skills

Agent skills for making narrated, animated 1080p videos with free tools (pycairo, ffmpeg, Kokoro TTS).

| Skill | What it makes |
|---|---|
| [explainer-video](explainer-video/SKILL.md) | Explainer with animated infographics, voiceover and captions. The base pipeline the others reuse. |
| [system-design-video](system-design-video/SKILL.md) | Architecture walkthrough: context and container views, sequence diagrams, failure paths, trade-offs. |
| [story-video](story-video/SKILL.md) | Animated story with original characters and a voice per character. |
| [compare-video](compare-video/SKILL.md) | Side-by-side comparison with weighted scorecards and a recommendation. |
| [vertical-short](vertical-short/SKILL.md) | 60 to 90 second 9:16 short with burned-in word-by-word captions, for mobile. |
| [editorial-explainer-short](editorial-explainer-short/SKILL.md) | 9:16 editorial Short in a dot-grid paper, neo-brutalist style with crimson serif captions and a 6-pose presenter (Remotion). |
| [manim-video](manim-video/SKILL.md) | 3Blue1Brown-style animation with ManimGL (3b1b/manim), timed to a Kokoro voiceover. |
| [motion-canvas-video](motion-canvas-video/SKILL.md) | Vector animation in TypeScript with Motion Canvas, timed to a Kokoro voiceover. |

## Install

Copy a skill folder into `~/.claude/skills/` (Claude Code) or upload it as a skill in Claude.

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
