---
name: story-video
description: "Make a 1–4 min landscape animated story video with original characters and a Kokoro voice per character, telling the story of a tool, idea or concept. Use only for character-led arcs; not for factual walkthroughs (explainer-video), known/look-alike characters (never), or vertical format (vertical-short primary, this as modifier)."
version: "1.0.0"
core_version: "1.0.0"
---

# Animated story video with characters

Use this when Yash asks for a story, animated short, character-led or
"tell it as a story" video about a tool, concept, process or idea.
Duration and scene count per `references/CORE.md` §3.1. The changes from
the other pycairo skills are the story arc, characters and multiple
voices; the pipeline is the shared one.

## Shared core

Format, script format, timeline, audio, captions/safe zones, style tokens,
encode, deliverables, sources/assets, dependency pinning, writing rules and
QA are defined once in `references/CORE.md` (§3.1–§3.9, §4). Follow it;
do not restate its numbers here. Where this skill deliberately differs, the
difference is listed under Overrides below and names the core section it
replaces.

## Characters

- Every character is original. Never draw or name a known character,
  mascot or brand figure, and never a look-alike of one (also core §3.8).
- Draw characters in pycairo from simple shapes: rounded body, head
  circle, two dot eyes, a mouth path, simple limbs. Give each a distinct
  colour from the core accent set (`references/CORE.md` §3.6) and one prop
  or trait (headset, clipboard, antenna).
- Keep a `characters.py` with a
  `draw_character(g, name, x, y, pose, mouth_open, blink)` function.
  Poses: idle, point, think (hand to chin), cheer, worried.
- Animate cheaply and consistently: idle bob (2 px sine), blink every 3 to
  5 s, mouth opens on the character's own voice lines (drive it from the
  audio amplitude envelope of that line), walk-ins with a back-ease.
- Two to four characters at most. The product or concept can itself be a
  character (a friendly robot for an agent, a folder for a file).

## Voices

Per `references/CORE.md` §3.4: the narrator is the core voice; characters
get distinct Kokoro voices (for example `am_michael`, `bf_emma`,
`bm_george`, `af_bella`) recorded in `VOICES` in `script.py`. The unified
3-tuple `SCENES` format (core §3.2) carries the speaker per line, and
subtitle speaker prefixes follow core §3.5.

## Story arc

Write `script.md` first (core §3.2):
1. Setting: who the hero is and their normal day.
2. The problem: what keeps going wrong (show it, with a short worried beat).
3. The guide appears: the tool or idea, introduced as a character or object.
4. Two or three tries: each shows one feature solving one piece of the
   problem, with a small visual metaphor.
5. The turn: the hero uses it on their own.
6. The new normal, then a one-line takeaway and title card.

Each scene has a background (desk, road, cloud, server room drawn as flat
shapes), the characters on stage, and 2 to 6 lines. Keep facts about the
tool true to the source; the story frames them, it does not invent
features.

## Visual style and checks

Tokens and fonts per `references/CORE.md` §3.6, with the override below.
Speech is shown as subtitles, not bubbles, unless a scene needs a one-word
bubble for emphasis. Infographic overlays (chips, small diagrams) may pop
in over the scene when a character explains a feature. Camera: gentle pans
and push-ins only; hold each shot at least 2 s.

QA per `references/CORE.md` §4, plus: on the contact sheet, confirm every
character is on screen when they speak and mouths move only on their own
lines.

## Overrides

- **Warmer backgrounds (replaces part of core §3.6):** per-scene
  backgrounds (gradient sky, room wall) at low saturation over the base
  tokens. Text, accents and chrome still come from core tokens.
- **Multiple voices (extends core §3.4):** one distinct Kokoro voice per
  character, as above; narrator and pacing stay core.
- **Vertical story is a flagged override, not first-class** (approved
  default): route via `vertical-short` primary with this skill as
  modifier, using core §3.5 vertical safe zones.
