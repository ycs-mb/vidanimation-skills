---
name: story-video
description: "Make a 1–4 min landscape animated story video with original characters and a Kokoro voice per character, telling the story of a tool, idea or concept. Use only for character-led arcs; not for factual walkthroughs (explainer-video), known/look-alike characters (never), or vertical format (vertical-short primary, this as modifier)."
version: "1.0.0"
core_version: "1.0.0"
---

# Animated story video with characters

Use this when Yash asks for a story, animated short, character-led or "tell it as a story" video about a tool, concept, process or idea. Output is a 1 to 4 minute 1920x1080, 30 fps MP4 with simple vector characters, a narrator plus character voices, and an English subtitle track.

This is a sibling of the explainer-video skill. Reuse its pipeline: script.py / scenes.py / lib.py / build.py, Kokoro TTS, audio first with timeline.json, cue-timed scenes, parallel render to ffmpeg, contact sheet and ffprobe check, same deliverables folder. The changes are the story arc, characters and multiple voices.

## Characters

- Every character is original. Never draw or name a known character, mascot or brand figure, and never a look-alike of one.
- Draw characters in pycairo from simple shapes: rounded body, head circle, two dot eyes, a mouth path, simple limbs. Give each a distinct colour from the accent palette and one prop or trait (headset, clipboard, antenna).
- Keep a `characters.py` with a `draw_character(g, name, x, y, pose, mouth_open, blink)` function. Poses: idle, point, think (hand to chin), cheer, worried.
- Animate cheaply and consistently: idle bob (2 px sine), blink every 3 to 5 s, mouth opens on the character's own voice lines (drive it from the audio amplitude envelope of that line), walk-ins with a back-ease.
- Two to four characters at most. The product or concept can itself be a character (a friendly robot for an agent, a folder for a file).

## Voices

- Narrator: af_heart, speed 1.12 (same as explainer-video).
- Characters: pick distinct Kokoro voices, for example am_michael, bf_emma, bm_george, af_bella. Record the voice per character in `script.py`.
- Extend the script format to `SCENES = [(key, label, [(speaker, caption, tts_or_None), ...]), ...]`. The build synthesizes each line with that speaker's voice and writes the speaker into timeline.json.
- Subtitles prefix character lines with the name ("Mira: ..."); narrator lines have no prefix.

## Story arc

Write `script.md` first with 6 to 12 scenes:
1. Setting: who the hero is and their normal day.
2. The problem: what keeps going wrong (show it, with a short worried beat).
3. The guide appears: the tool or idea, introduced as a character or object.
4. Two or three tries: each shows one feature solving one piece of the problem, with a small visual metaphor.
5. The turn: the hero uses it on their own.
6. The new normal, then a one-line takeaway and title card.

Each scene has a background (desk, road, cloud, server room drawn as flat shapes), the characters on stage, and 2 to 6 lines. Keep facts about the tool true to the source; the story frames them, it does not invent features.

## Visual style

- Same palette and Inter font as explainer-video, but warmer backgrounds per scene (gradient sky, room wall) at low saturation.
- Speech is shown as subtitles, not bubbles, unless a scene needs a one-word bubble for emphasis.
- Infographic overlays (chips, small diagrams) may pop in over the scene when a character explains a feature.
- Camera: gentle pans and push-ins only. Hold each shot at least 2 s.

## Checks

As in explainer-video, plus: on the contact sheet, confirm every character is on screen when they speak and mouths move only on their own lines.
