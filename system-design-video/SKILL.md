---
name: system-design-video
description: "Make a narrated 3–6 min landscape system design video: components, data flow, sequence diagrams, failure paths and trade-offs. Use when architecture carries the video; not for general product overviews (explainer-video), maths/algorithm animation (manim-video), or vertical format (vertical-short primary, this as modifier)."
version: "1.0.0"
core_version: "1.0.0"
---

# System design video

Use this when Yash asks for a system design, architecture walkthrough or "how it works under the hood" video of a system, service, protocol stack or spec (for example a SOME/IP service chain, an Adaptive AUTOSAR stack, an ETL pipeline, an agent system). Output is a 3 to 6 minute 1920x1080, 30 fps MP4 with narration and an English subtitle track.

This is a sibling of the explainer-video skill. Reuse its pipeline unchanged: script.py / scenes.py / lib.py / build.py, Kokoro TTS (af_heart, speed 1.12), audio first with timeline.json, cue-timed scenes `scene(g, t, cue, dur)`, parallel render to ffmpeg, contact sheet and ffprobe check, same deliverables folder. Only the storyboard arc and the visual vocabulary change.

## Workflow

1. **Read the source** (spec, repo, ARXML, design doc). List the real components, interfaces and data stores. Mark what is built versus planned, and never draw planned parts as live.
2. **Write `script.md`** with 10 to 16 scenes in this arc:
   - Title and the one-line purpose of the system
   - Requirements: functional and non-functional (latency, throughput, safety level, cost)
   - Context diagram: the system as one box, its users and external systems
   - Container view: the main components and how they talk (protocols on the arrows)
   - One scene per key flow as a sequence diagram (happy path), messages animated in order
   - Data model: the main entities and where they live
   - Failure path: what breaks, how it is detected, how it recovers
   - Scaling or deployment: where things run, what scales out
   - Trade-offs: two or three decisions with the option not taken
   - Status and roadmap, then outro
3. **Encode, generate audio, draw, render and check** exactly as in explainer-video steps 3 to 7.

## Visual vocabulary (adds to explainer-video's style)

- C4-style boxes: person, system, container, database (cylinder), queue (stacked bars), external system (dashed border).
- Sequence diagrams: lifelines drawn top to bottom, each message arrow animates in when its narration line starts, with a small label (method name, topic, service ID).
- Data flow: particles along arrows, colour-coded by message type, with a legend chip.
- Zoom transitions: the camera scales into one container to open its internals, then back out. Keep zoom at most 2.5x and ease in-out.
- Failure scenes: the failing component flashes coral, a dashed retry arrow appears, a health chip turns green on recovery.
- Trade-off cards: two columns, chosen option in teal, rejected one muted with a one-line reason.
- Use the monospace font for interface names, ports, topics and IDs.

## Narration rules

- Explain why a component exists before what it does.
- Name protocols and standards exactly as the source does.
- One message per narration line in sequence scenes, so the animation stays in step.
- No hype words, no em dashes, no filler.
