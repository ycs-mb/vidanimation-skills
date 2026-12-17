---
name: compare-video
description: Make a narrated comparison or decision video (1080p MP4) that puts two to four options, tools or versions side by side with animated scorecards and a clear recommendation.
---

# Comparison and decision video

Use this when Yash asks for a video that compares tools, approaches, vendors, versions (before versus after) or options for a decision. Output is a 2 to 4 minute 1920x1080, 30 fps MP4 with narration and an English subtitle track.

This is a sibling of the explainer-video skill. Reuse its pipeline unchanged (script.py / scenes.py / lib.py / build.py, Kokoro af_heart at 1.12, audio first, cue-timed scenes, parallel render, contact sheet, ffprobe, same deliverables). Only the arc and the visuals change.

## Workflow

1. **Gather facts per option from sources** (docs, repos, benchmarks, pricing pages). Record each fact with its source in `sources.md`. Anything not confirmed is shown as "unverified", never as a score.
2. **Pick 4 to 7 criteria** that matter for the decision, and the weight of each. State the weights on screen.
3. **Write `script.md`** with 8 to 12 scenes:
   - Title and the decision being made
   - The contenders, one card each
   - One scene per criterion: the options side by side, bars or chips filling in as the narration names each
   - A worked example: the same task run through each option
   - Scorecard: weighted totals animate up
   - Recommendation, the case where another option wins, and outro
4. **Encode, generate audio, draw, render and check** as in explainer-video steps 3 to 7.

## Visual vocabulary

- Split screen with one column per option, each in its own accent colour, the same colour throughout the video.
- Horizontal bars that grow to their value, with the number counting up; a crown chip on the winner per criterion.
- Before and after: a vertical wipe divider that slides across the frame.
- Radar chart for the final profile, drawn stroke by stroke.
- Sources line at the bottom of each scene in the muted colour.

## Narration rules

- Fair to every option: name each one's real strength.
- Numbers exact from sources, with units.
- The recommendation says who it is for, not that one option is best for everyone.
