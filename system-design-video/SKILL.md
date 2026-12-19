---
name: system-design-video
description: "Make a narrated 3–6 min landscape system design video: components, data flow, sequence diagrams, failure paths and trade-offs. Use when architecture carries the video; not for general product overviews (explainer-video), maths/algorithm animation (manim-video), or vertical format (vertical-short primary, this as modifier)."
version: "1.0.0"
core_version: "1.0.0"
---

# System design video

Use this when Yash asks for a system design, architecture walkthrough or
"how it works under the hood" video of a system, service, protocol stack
or spec (for example a SOME/IP service chain, an Adaptive AUTOSAR stack,
an ETL pipeline, an agent system). Duration and scene count per
`references/CORE.md` §3.1. Only the storyboard arc and visual vocabulary
differ from the other pycairo skills; the pipeline is the shared one.

## Shared core

Format, script format, timeline, audio, captions/safe zones, style tokens,
encode, deliverables, sources/assets, dependency pinning, writing rules and
QA are defined once in `references/CORE.md` (§3.1–§3.9, §4). Follow it;
do not restate its numbers here. Where this skill deliberately differs, the
difference is listed under Overrides below and names the core section it
replaces.

## Workflow

1. **Read the source** (spec, repo, ARXML, design doc). List the real
   components, interfaces and data stores. Mark what is built versus
   planned, and never draw planned parts as live (`references/CORE.md`
   §3.8).
2. **Write `script.md`** in the format in `references/CORE.md` §3.2, in
   this arc:
   - Title and the one-line purpose of the system
   - Requirements: functional and non-functional (latency, throughput,
     safety level, cost)
   - Context diagram: the system as one box, its users and external systems
   - Container view: the main components and how they talk (protocols on
     the arrows)
   - One scene per key flow as a sequence diagram (happy path), messages
     animated in order, one message per narration line (core §3.2)
   - Data model: the main entities and where they live
   - Failure path: what breaks, how it is detected, how it recovers
   - Scaling or deployment: where things run, what scales out
   - Trade-offs: two or three decisions with the option not taken
   - Status and roadmap, then outro
3. **Encode, generate audio, draw, render and check** per
   `references/CORE.md` §3.2–§3.5 and §4, using the pycairo reference
   build structure (`script.py` / `scenes.py` / `lib.py` / `build.py`,
   cue-timed `scene(g, t, cue, dur)`).

## Visual vocabulary

Tokens, fonts and motion per `references/CORE.md` §3.6, plus:
- C4-style boxes: person, system, container, database (cylinder), queue
  (stacked bars), external system (dashed border).
- Sequence diagrams: lifelines top to bottom, each message arrow animates
  in when its narration line starts, with a small label (method name,
  topic, service ID).
- Data flow: particles along arrows, colour-coded by message type, with a
  legend chip.
- Zoom transitions: the camera scales into one container to open its
  internals, then back out. Keep zoom at most 2.5x and ease in-out.
- Failure scenes: the failing component flashes the coral accent, a dashed
  retry arrow appears, a health chip turns green on recovery.
- Trade-off cards: two columns, chosen option in the teal accent, rejected
  one muted with a one-line reason.
- Monospace for interface names, ports, topics and IDs (core §3.6).

## Narration

Writing rules per `references/CORE.md` §3.2, plus: explain why a component
exists before what it does.

## Overrides

None.
