---
name: compare-video
description: "Make a narrated 2–4 min landscape comparison/decision video putting 2–4 options side by side with weighted criteria, animated scorecards, sourced facts and a recommendation. Not for single-option reviews or pros/cons without a decision (explainer-video), more than 4 options, or unscored claims (no source, no score)."
version: "1.0.0"
core_version: "1.0.0"
---

# Comparison and decision video

Use this when Yash asks for a video that compares tools, approaches,
vendors, versions (before versus after) or options for a decision.
Duration and scene count per `references/CORE.md` §3.1. Only the arc and
the visuals change; the pipeline is the shared one.

## Shared core

Format, script format, timeline, audio, captions/safe zones, style tokens,
encode, deliverables, sources/assets, dependency pinning, writing rules and
QA are defined once in `references/CORE.md` (§3.1–§3.9, §4). Follow it;
do not restate its numbers here. Where this skill deliberately differs, the
difference is listed under Overrides below and names the core section it
replaces.

## Workflow

1. **Gather facts per option from sources** (docs, repos, benchmarks,
   pricing pages) and record them per `references/CORE.md` §3.8:
   anything not confirmed is shown as "unverified", never as a score.
2. **Pick 4 to 7 criteria** that matter for the decision, and the weight
   of each. State the weights on screen.
3. **Write `script.md`** (core §3.2) in this arc:
   - Title and the decision being made
   - The contenders, one card each
   - One scene per criterion: the options side by side, bars or chips
     filling in as the narration names each
   - A worked example: the same task run through each option
   - Scorecard: weighted totals animate up
   - Recommendation, the case where another option wins, and outro
4. **Encode, generate audio, draw, render and check** per
   `references/CORE.md` §3.2–§3.5 and §4, using the pycairo reference
   build structure.

## Visual vocabulary

Tokens and fonts per `references/CORE.md` §3.6, plus:
- Split screen with one column per option, each in its own accent colour,
  the same colour throughout the video (core §3.6 compare rule).
- Horizontal bars that grow to their value, with the number counting up;
  a crown chip on the winner per criterion.
- Before and after: a vertical wipe divider that slides across the frame.
- Radar chart for the final profile, drawn stroke by stroke.
- Sources line at the bottom of each scene in the muted token colour.

## Narration

Writing rules per `references/CORE.md` §3.2, plus: fair to every option
(name each one's real strength), and the recommendation says who it is
for, not that one option is best for everyone.

## Overrides

None. The sources/unverified rules that started here now live in core
§3.8 and apply to every factual skill.
