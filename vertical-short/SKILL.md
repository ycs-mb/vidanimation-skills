---
name: vertical-short
description: "Make a generic 60–90 s vertical (9:16, 1080x1920) narrated short with burned-in word-highlight captions, of any explainer, system design, story or comparison. The default short; not when the editorial dot-grid/presenter/Remotion style is asked for (editorial-explainer-short), and not for landscape or over-90-second videos."
version: "1.0.0"
core_version: "1.0.0"
---

# Vertical short

Use this when Yash asks for a short, reel, story-format or mobile version
of a video, or a vertical cut of an existing explainer, system-design,
story or comparison build. This is the default short and a format: it
always needs a genre arc (default explainer arc). Duration, frame and
line limits per `references/CORE.md` §3.1–§3.2. The pipeline is the
shared pycairo one; the changes are length, frame and captions.

## Shared core

Format, script format, timeline, audio, captions/safe zones, style tokens,
encode, deliverables, sources/assets, dependency pinning, writing rules and
QA are defined once in `references/CORE.md` (§3.1–§3.9, §4). Follow it;
do not restate its numbers here. Where this skill deliberately differs, the
difference is listed under Overrides below and names the core section it
replaces.

## Workflow

1. **Start from the source or the long video's `script.md`.** Keep one
   idea: the problem, the one thing the tool does about it, and the
   payoff. Drop the roadmap and the deep parts.
2. **Write `script.md`** (core §3.2, vertical line limits):
   - Hook (first 2 seconds): the problem or a surprising number, on
     screen in large type before the voice starts
   - Two to four beats, one idea each
   - Payoff and a one-line close (no "like and subscribe" — core §3.2
     named exception)
3. **Generate audio** with the vendored builder:
   `python references/audio_builder.py script.py --out-dir build --profile vertical`
   (core §3.3–§3.4; word timings labelled estimated when
   character-count split).
4. **Draw scenes for the vertical frame** (core §3.1, safe zones §3.5):
   lay out top to bottom — title band (top 15%), visual (middle 55%),
   caption zone (bottom 30%, kept clear of the visual).
5. **Render and check** per core §3.4–§3.5 and §4, with the contact
   sheet in a 4-column grid of vertical frames.

## Captions

Burned-in word-highlight captions plus SRT, exactly per
`references/CORE.md` §3.5 (size, lines, caption zone, estimated word
timings labelled in the timeline and noted in QA).

## Visual rules

Tokens and fonts per `references/CORE.md` §3.6. One visual per beat,
large enough to read on a phone at arm's length (minimum text size per
core §3.5). Cuts every 3 to 6 seconds; a quick scale-pop or slide on each
new element. A thin progress bar at the very top in place of the scene
label chrome (core §3.6).

## Deliverables

Per `references/CORE.md` §3.7 vertical naming: in the same folder as the
long video if there is one, otherwise a new folder.

## Overrides

- **Vertical pacing profile (core §3.4):** tighter lead/gap/tail than
  landscape, as defined in core — not restated here.
- **No-CTA close (core §3.2 exception):** no "like and subscribe"; the
  editorial triple CTA does not leak into this skill.
