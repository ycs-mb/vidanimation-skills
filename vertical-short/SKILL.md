---
name: vertical-short
description: "Make a generic 60–90 s vertical (9:16, 1080x1920) narrated short with burned-in word-highlight captions, of any explainer, system design, story or comparison. The default short; not when the editorial dot-grid/presenter/Remotion style is asked for (editorial-explainer-short), and not for landscape or over-90-second videos."
version: "1.0.0"
core_version: "1.0.0"
---

# Vertical short

Use this when Yash asks for a short, reel, story-format or mobile version of a video, or a vertical cut of an existing explainer-video, system-design-video, story-video or compare-video build. Output is a 60 to 90 second 1080x1920, 30 fps MP4 with narration and captions burned into the frame.

This is a sibling of the explainer-video skill. Reuse its pipeline (script.py / scenes.py / lib.py / build.py, Kokoro TTS, audio first with timeline.json, cue-timed scenes, parallel render to ffmpeg, contact sheet, ffprobe check). The changes are length, frame and captions.

## Workflow

1. **Start from the source or the long video's `script.md`.** Keep one idea: the problem, the one thing the tool does about it, and the payoff. Drop the roadmap and the deep parts.
2. **Write `script.md`** with 4 to 7 scenes and 8 to 16 narration lines in total:
   - Hook (first 2 seconds): the problem or a surprising number, on screen in large type before the voice starts
   - Two to four beats, one idea each
   - Payoff and a one-line close (no "like and subscribe")
   Lines are under 15 words. Total narration 55 to 85 seconds at speed 1.12.
3. **Generate audio** as in explainer-video step 4, with 0.3 s lead, 0.25 s gap and 0.6 s tail to keep the pace up.
4. **Draw scenes for 1080x1920.** Set `W, H = 1080, 1920` in lib.py and lay out top to bottom: title band (top 15%), visual (middle 55%), caption zone (bottom 30%, kept clear of the visual). Keep 90 px safe margins on every side, since phone apps cover the edges.
5. **Render** as in explainer-video step 6, then check as in step 7, with the contact sheet in a 4-column grid of vertical frames.

## Captions

- Burn captions into the frame; most people watch shorts muted. Also keep the SRT.
- Word-by-word highlight: show the current line in white, Inter Bold 64 px, and the word being spoken in the scene's accent colour. Get word timings by splitting each line's duration across its words in proportion to their character counts.
- At most two lines on screen, centred in the caption zone.

## Visual rules

- One visual per beat, large enough to read on a phone at arm's length: minimum text size 44 px.
- Cuts every 3 to 6 seconds; a quick scale-pop or slide on each new element.
- Same palette and fonts as explainer-video.
- A thin progress bar at the very top in place of the scene label chrome.

## Deliverables

In the same folder as the long video if there is one, otherwise a new folder: `<name>-short.mp4`, `<name>-short.srt`, `script.md`, `contact-sheet.png`, and the `src/` changes.
