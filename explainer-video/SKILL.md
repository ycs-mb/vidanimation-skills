---
name: "explainer-video"
description: "Make a narrated 2–5 min landscape (1920x1080) explainer video with animated infographics, Kokoro voiceover and captions for a tool, project, spec or idea. Default factual video; not for architecture-first walkthroughs (system-design-video), character stories (story-video), scored comparisons (compare-video), vertical shorts (vertical-short / editorial-explainer-short), or maths/transform-led pieces (manim-video)."
version: "1.0.0"
core_version: "1.0.0"
---

# Explainer video with infographics and voice

Use this when Yash asks for an explainer, walkthrough or overview video of a
tool, spec, plan or idea. Duration and scene count per
`references/CORE.md` §3.1. This is the default factual video; routing
negatives are in the frontmatter description.

The reference build is the smoke/reference build in this skill's
`examples/smoke/` (migration step 6): `script.py` holds the narration,
`scenes.py` draws each scene, `lib.py` is the drawing toolkit, `build.py`
synthesises audio and renders. Copy that structure; do not reference
another skill folder or an external reference build at runtime.

## Shared core

Format, script format, timeline, audio, captions/safe zones, style tokens,
encode, deliverables, sources/assets, dependency pinning, writing rules and
QA are defined once in `references/CORE.md` (§3.1–§3.9, §4). Follow it;
do not restate its numbers here. Where this skill deliberately differs, the
difference is listed under Overrides below and names the core section it
replaces.

## Workflow

1. **Read the source first.** Read the spec, repo, doc or notes the video is
   about. Note what is built versus planned, and never show planned work as
   done (`references/CORE.md` §3.8).
2. **Write the script and storyboard** to `script.md` before any code, in
   the format in `references/CORE.md` §3.2. Arc: title, problem, idea, how
   it works (one scene per part), architecture, status or roadmap, outro.
3. **Encode the narration** in `script.py` as the unified 3-tuple `SCENES`
   in `references/CORE.md` §3.2 (speaker always present; `narrator` is the
   default). Give a separate TTS string only where the voice would misread
   a term (for example "sequel light" for SQLite, "launch D" for launchd).
4. **Generate audio first** with the vendored builder:
   `python references/audio_builder.py script.py --out-dir build`
   (landscape profile is the default; `--mode kokoro` for a real build,
   estimated mode is smoke-only and must not ship). It emits the schema
   timeline, SRT and voice track per `references/CORE.md` §3.3–§3.4;
   loudness is measured/set per core, no local peak rule.
5. **Draw scenes timed to the cues** using `examples/smoke/timeline_loader.py`
   (the pycairo adapter). Each scene function is `scene(g, t, cue, dur)`:
   elements appear when their narration line starts (`p(t, cue[i])`
   ease-out progress), so edits to the script re-time the animation
   automatically.
6. **Render** (`python build.py video`): render scenes in parallel to raw
   BGRA frames piped into ffmpeg, concat the segments, then mux narration,
   SRT subtitle track and fast-start flag, all per `references/CORE.md`
   §3.4–§3.5.
7. **Check before delivering** per `references/CORE.md` §4, including the
   plain listened-to note.

## Visual vocabulary

Style tokens, fonts, motion and chrome per `references/CORE.md` §3.6.
Infographic vocabulary specific to this skill: rounded cards with a faint
glow, chips/pills for labels, flow diagrams with animated particles along
arrows, app tiles, an animated force-laid-out knowledge graph, progress
and memory bars, code that types itself out.

## Deliverables and dependencies

Per `references/CORE.md` §3.7 and §3.9. Long renders run in a cloud
thread, not in the chat (core §3.9).

## Overrides

None. This skill is the base the core was extracted from; any number it
needs lives in `references/CORE.md`.
