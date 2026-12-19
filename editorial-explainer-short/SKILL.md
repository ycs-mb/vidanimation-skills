---
name: editorial-explainer-short
description: "Make a 60–90 s vertical (9:16, 1080x1920) editorial explainer Short in Remotion: dot-grid paper, neo-brutalist metaphors, crimson-serif hinge-word captions, saveable prompt cards and a 6-pose presenter. Only when that style, presenter or Remotion is explicitly asked for; not the default short (vertical-short), not landscape, not for character stories or architecture walkthroughs."
version: "1.0.0"
core_version: "1.0.0"
---

# Agent Skill: `editorial-explainer-short`

## 1. Purpose & Trigger

Use this skill only when the user explicitly asks for a vertical explainer
short (YouTube Shorts, Reels, TikTok) in the **Editorial Paper &
Neo-Brutalist Motion** style, names Remotion, or asks for the presenter
avatar: rapid 2–3 second visual beats, tangible UI/physical metaphors,
saveable prompt/takeaway cards, and a bottom-right illustrated presenter.
It is opt-in by style, never the default short — a plain "make a short"
routes to `vertical-short`.

This skill follows the shared core in `references/CORE.md` (vendored copy;
edit `shared/CORE.md` in the repo and re-sync, never the copy). Script
format, `timeline.json`, audio, captions/SRT, encode, deliverables,
sources/assets rules and QA are core contracts — this file states only the
editorial deltas and the overrides in §7. Where a number below duplicates
the core, the core wins.

## 2. Core Visual & Layout DNA (9:16 Vertical — `1080x1920`)

Format, frame rate and duration range per `references/CORE.md` §3.1
(target ~75 s, 160–210 words); safe zones per §3.5. Editorial layout is a
3-zone stack inside those safe zones:

1. **Top Band (`y: 140px – 420px`) — Kinetic Editorial Captions**
   * Left-aligned **Inter** Bold, `56–64px` (pinned font, §3).
   * Short 3–6 word chunks, chunked from the timeline cue's `words[]`
     (§3.3 adapter) so captions track the voiceover; hinge words are
     marked in `script.md` and carried into the caption data.
   * **Hinge-Word Emphasis:** 1–2 key words per chunk swap to **Deep
     Crimson Italic Serif** (**Playfair Display Italic**, pinned, §3).
   * Caption box `left: 90px; right: 140px` so text ends at `x = 940`,
     clear of the right-edge platform UI strip (§3.5).
2. **Middle Stage (`y: 440px – 1320px`) — Rapid Metaphor & UI Canvas**
   * Refreshes every **2.0–3.0 seconds** with snappy spring physics
     (`damping: 14, stiffness: 220`).
   * Mixes 2D neo-brutalist UI wireframes, physical metaphors (switches,
     balance scales, fishing hooks, file drawers, binders), and an
     expressive boxy robot/mascot.
   * Right-edge margin (`x > 940px`) kept clear of essential content for
     native Shorts/Reels UI icons (§3.5); the presenter below is sized
     and placed to end exactly at `x = 940`.
3. **Bottom-Right Anchor (`x: 580px – 940px, y: 1200px – 1760px`) —
   Illustrated Presenter**
   * Chest-up 2D illustrated avatar with crisp black outlines:
     `width: 360px; right: 140px; bottom: 160px; max-height: 560px`.
   * **Static poses, no mouth animation.** The presenter does not
     lip-sync; it swaps between **6 expressive pose states** at cue
     starts, driven by the timeline cue's `pose` field (§3.3). Do not
     claim speech-synced mouth movement until mouth-shape poses exist.

## 3. Design System Reference

Editorial palette is a named override of the core base tokens
(`references/CORE.md` §3.6); everything else about style tokens is core.

### Color Tokens
| Role | Hex | Usage |
| :--- | :--- | :--- |
| **Paper Canvas** | `#F7F5F0` | Warm off-white background |
| **Dot Grid** | `#D8D3C8` | Subtle 24px-spaced background dots (`2px` radius) |
| **Ink Black** | `#141414` | Primary strokes, headlines, hard shadows |
| **Card Surface** | `#FFFFFF` | Floating UI cards, prompt cards, binders |
| **Crimson Accent** | `#C82829` | Italic serif hinge words, stamps (`CLOSED`), arrows, active badges, prompt-card step labels |
| **Status Green** | `#1E8E3E` | Strictly reserved for `RUNNING`, `SAVED`, and verified checkmarks |
| **Muted Slate** | `#6B6860` | Secondary labels, inactive stepper nodes, cobwebs/disabled states |

### Fonts (pinned)

* Grotesque: **Inter** (captions, cards, labels).
* Hinge words: **Playfair Display Italic**.
* These two are the default and the only fonts the template code uses.
  Plus Jakarta Sans / Instrument Serif are *variants only*: use one only
  if the user asks, and record it with a licence line in the build's
  `assets.md` first (§3.8). Font files are local assets — every font
  used gets an `assets.md` entry before render.

### Neo-Brutalist Styling Rules
* **Strokes:** Crisp `3px` solid `#141414` borders on all cards, buttons,
  chips and icons — including `PromptCard`. No thicker "hero" borders;
  if a card needs extra weight, use the crimson step label.
* **Hard Offset Shadows:** `6px 6px 0px #141414` (zero blur) everywhere,
  including `PromptCard`.
* **Dot grid:** `backgroundSize: '24px 24px'`, dot radius `2px` — the
  design table and the `DotGridPaper` code state the same value.
* **Micro-SFX Cues:** Pair every visual pop with tactile sound design
  (mechanical switch click, paper rustle, stamp thud, service bell ding,
  cassette rewind, keyboard clack). SFX level relative to voice per
  `references/CORE.md` §3.4; every SFX file gets an `assets.md` entry
  before render (§3.8).

### 6-Pose Presenter State Machine
| Pose ID | Visual Description | Script Trigger |
| :--- | :--- | :--- |
| `POINT_UP` | Looking up, index finger pointing to middle stage | Introducing a diagram, stepper, or prompt card |
| `OPEN_PALM` | Welcoming, palms open, slight shrug | Explaining a concept or offering a better way |
| `THUMBS_UP` | Confident smile, thumbs up | Validating a win, checkmark, or `SAVED` state |
| `STRESSED` | Hands on head, wide eyes | Relatable pain, tangled workflows, errors |
| `THINKING` | Hand on chin, furrowed brow | Diagnosis, questioning assumptions |
| `CELEBRATE` | Both hands raised / fist pump | Payoff, final loop completion, CTA |

Pose switches happen at cue starts only (timeline `pose` field, §3.3) —
one pose per narration line, never mid-word. If any of the 6 pose PNGs
is missing, stop before render: either generate simple original poses
or ask the user for the artwork. Never substitute a known or look-alike
character (§3.8). The same applies to missing SFX: generate simple
originals, drop the cue, or ask — no unlicensed substitutes.

## 4. The 6-Beat Narrative & Pacing Blueprint (60–90 Seconds)

Beat timings below are the **75 s target**. For a 60 s or 90 s cut, scale
every beat boundary proportionally (×0.8 / ×1.2) and scale the word count
with it (~128–168 words at 60 s, ~192–252 at 90 s); Beat 4 always keeps
at least 1/3 of the runtime. Actual cue timings come from the generated
audio and `timeline.json` (§3.3) — beats are storyboard targets, not a
substitute for the timeline.

1. **Beat 1: Contrarian Hook & Effort Comparison (`0–8 s`)**
   * *Script:* Challenge a real, widely held belief or hype trend in the
     first 3 seconds — never invent a belief nobody holds. Contrast the
     "hard/broken way" with a simpler "better way."
   * *Visuals:* Mechanical `ON -> OFF` switch + red `CLOSED` stamp ->
     Door opening -> Balance scale tipping heavily toward the simpler
     system + clickable service bell.
2. **Beat 2: Relatable Pain & Blame Removal (`8–20 s`)**
   * *Script:* Call out the viewer's exact frustration, then explicitly
     remove their guilt ("It's not your fault").
   * *Visuals:* Stick-figure "YOU" pulled by a hook into a cluttered
     15-card `half done` dashboard -> Spinning "Who's to Blame?" wheel
     pointing away from the viewer.
3. **Beat 3: Diagnosis & Rewind Pivot (`20–31 s`)**
   * *Script:* Show *why* the old way breaks, then hard-pivot to the new
     mental model.
   * *Visuals:* 5 separate nodes/bots tangled in sparking, glitching
     wires -> Retro `REW` button + halftone dot-wipe -> Single clean desk
     with labeled binders under a lightbulb banner.
4. **Beat 4: 3-Step Framework + Saveable Prompt Cards (`31–56 s`)**
   * *Script:* Walk through 3 crisp, actionable steps. Give a concrete,
     copyable prompt or rule for each. Every factual claim on a card
     traces to `sources.md` (§3.8).
   * *Visuals:* Persistent top stepper (`01 [STEP]` -> `02 [STEP]` ->
     `03 [STEP]`). Each step animates a distinct metaphor (chat UI, file
     drawer with red connecting lines, magnifying glass checking off a
     checklist) and reveals a floating **Prompt Card** with a `COPY`
     button.
5. **Beat 5: Failure-Recovery Loop (`56–67 s`)**
   * *Script:* Explain what to do when the system fails so it compounds
     over time instead of breaking.
   * *Visuals:* Smoking/failed output with red siren -> Reject patching
     the symptom (red X) -> Edit the core rule/playbook directly -> Zoom
     out to a clean circular feedback loop.
6. **Beat 6: Synchronized Triple CTA (`67–75 s`)**
   * *Script:* Tie Save, Share, and Comment directly to the value just
     delivered. This triple CTA is editorial's fenced exception to the
     core writing rules (§7) — no other skill inherits it.
   * *Visuals:* Right-edge social icons light up in sequence: Bookmark
     (`SAVED` green badge) -> Paper plane DM to "that friend" -> Comment
     box typing a keyword (e.g., `PLAYBOOK`) that fans out all 3 prompt
     cards.

## 5. Agent Execution Workflow

When invoked by a user, execute these steps in order:

1. **Check the Remotion licence and the assets first.** Remotion needs a
   company licence above a size threshold (`references/CORE.md` §3.9) —
   confirm the user's use is covered before building anything. In the
   same pass, confirm the 6 presenter pose PNGs, the micro-SFX and the
   pinned fonts (Inter, Playfair Display Italic) exist locally and start
   the build's `assets.md` with a licence line for each (§3.8). Missing
   poses/SFX: generate simple originals or stop and ask (§3) — do not
   render around the gap.
2. **Draft the 6-Beat Script:** `script.md` + machine-readable scenes
   per `references/CORE.md` §3.2 (160–210 words at the 75 s target,
   scaled per §4). Bold the **crimson italic serif** hinge words in
   every line, and assign one presenter pose ID per narration line.
   Writing rules per §3.2, with only the §7 exceptions.
3. **Build the Beat-by-Beat Storyboard Table:** Output a Markdown table
   with columns: `Timecode` | `Voiceover & Hinge Words` |
   `Middle-Stage Metaphor` | `Avatar Pose` | `SFX Cue`.
4. **Extract the 3 Saveable Cards:** Format the 3 floating Prompt/Rule
   Cards with crisp titles and <= 25-word copyable text. Start
   `sources.md` here: every claim on a card or in the narration gets a
   source line (§3.8); unconfirmed claims are labelled "unverified",
   never stated as fact.
5. **Generate the voiceover with the core audio builder.** Kokoro TTS,
   voice, speed and the vertical/editorial pacing profile per
   `references/CORE.md` §3.4, producing `vo.wav` and a schema-valid
   `timeline.json` (§3.3) with `words[]` timings and the per-cue `pose`
   field. Do not assume a supplied `public/vo.mp3`: accept a supplied
   voiceover only if a timeline is built from it, so captions and pose
   switches have real timings. SRT and subtitle track per §3.5.
6. **Generate Remotion Starter Code:** Ready-to-run React/TypeScript
   Remotion components (§6) populated with the script, timeline cues,
   caption chunks and pose switches. Pin Remotion/Node versions in the
   project lockfile (§3.9).
7. **Render, then verify before delivery** (§6 commands): render with
   the core encode spec (§3.4), mux the SRT as the subtitle track, then
   run the core QA checklist (§4) in full — ffprobe structure check,
   loudness measurement, contact sheet (one frame per beat plus
   cue-boundary frames), burned-in caption sync at sampled cues, pose
   switches landing on cue starts, safe zones, and the listened-to
   note. Fill in `qa.md`; do not deliver on a render alone.

## 6. Remotion Starter Template Reference

Use the following modular components when generating the video project
(frame and fps per `references/CORE.md` §3.1). Caption chunks and pose
selection are driven by `timeline.json` cues: frames =
`round(seconds * fps)` (§3.3 adapter).

```tsx
// src/components/EditorialPrimitives.tsx
import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';

export const COLORS = {
  paper: '#F7F5F0',
  dot: '#D8D3C8',
  ink: '#141414',
  white: '#FFFFFF',
  crimson: '#C82829',
  green: '#1E8E3E',
  slate: '#6B6860',
};

export const DotGridPaper: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div
    style={{
      width: 1080,
      height: 1920,
      backgroundColor: COLORS.paper,
      backgroundImage: `radial-gradient(${COLORS.dot} 2px, transparent 2px)`,
      backgroundSize: '24px 24px',
      position: 'relative',
      overflow: 'hidden',
      fontFamily: 'Inter, sans-serif',
      color: COLORS.ink,
    }}
  >
    {children}
  </div>
);

// One timeline cue's words[] (seconds, scene-relative), hinge words
// flagged from script.md. Chunks of 3-6 words; the chunk containing the
// current time is shown, so captions track the voiceover.
export type CaptionWord = { text: string; start: number; end: number; hinge?: boolean };

const chunkWords = (words: CaptionWord[]): CaptionWord[][] => {
  // Even 3-6 word chunks: no 1-2 word remainder chunk at the end.
  const n = Math.max(1, Math.round(words.length / 5));
  const chunks: CaptionWord[][] = [];
  for (let i = 0; i < n; i++) {
    chunks.push(words.slice(Math.floor((i * words.length) / n), Math.floor(((i + 1) * words.length) / n)));
  }
  return chunks;
};

export const EditorialCaption: React.FC<{ words: CaptionWord[] }> = ({ words }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const chunk =
    chunkWords(words).find((c) => t >= c[0].start && t < c[c.length - 1].end) ?? [];
  return (
    <div
      style={{
        position: 'absolute',
        top: 160,
        left: 90,
        right: 140,
        fontSize: 60,
        lineHeight: 1.18,
        fontWeight: 800,
        letterSpacing: '-0.02em',
      }}
    >
      {chunk.map((word, i) => (
        <span
          key={i}
          style={
            word.hinge
              ? {
                  color: COLORS.crimson,
                  fontFamily: "'Playfair Display', Georgia, serif",
                  fontStyle: 'italic',
                  fontWeight: 700,
                }
              : undefined
          }
        >
          {word.text}{' '}
        </span>
      ))}
    </div>
  );
};

export const PromptCard: React.FC<{ step: string; title: string; body: string }> = ({
  step,
  title,
  body,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scale = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });

  return (
    <div
      style={{
        transform: `scale(${scale})`,
        backgroundColor: COLORS.white,
        border: `3px solid ${COLORS.ink}`,
        boxShadow: `6px 6px 0px ${COLORS.ink}`,
        borderRadius: 16,
        padding: 36,
        width: 820,
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <span style={{ color: COLORS.crimson, fontWeight: 800, fontSize: 24 }}>{step}</span>
        <span
          style={{
            border: `3px solid ${COLORS.ink}`,
            borderRadius: 8,
            padding: '4px 14px',
            fontSize: 20,
            fontWeight: 700,
          }}
        >
          COPY PROMPT
        </span>
      </div>
      <div style={{ fontSize: 34, fontWeight: 800, marginBottom: 12 }}>{title}</div>
      <div style={{ fontSize: 28, lineHeight: 1.4, color: '#2E2E2E' }}>{body}</div>
    </div>
  );
};

// Static pose image. The parent picks poseSrc from the active cue's
// `pose` field, so the pose switches at cue starts; there is no mouth
// animation. Geometry ends the presenter at x = 940, y = 1760.
export const AvatarPresenter: React.FC<{ poseSrc: string }> = ({ poseSrc }) => (
  <img
    src={poseSrc}
    alt="Presenter"
    style={{
      position: 'absolute',
      right: 140,
      bottom: 160,
      width: 360,
      maxHeight: 560,
      height: 'auto',
      objectFit: 'contain',
      filter: 'drop-shadow(6px 6px 0px rgba(20,20,20,0.18))',
    }}
  />
);
```

### Render and verification

Inputs: generated `vo.wav` + `timeline.json` (workflow step 5), 6
presenter pose PNGs in `public/poses/`, micro-SFX in `public/sfx/`, and
an `assets.md` entry with a licence line for every pose, SFX file and
font — all confirmed in workflow step 1, before render.

```bash
npx remotion render src/index.ts EditorialShort out/short.mp4 --codec=h264
# then mux the SRT as mov_text and apply the core encode/loudness spec
# (references/CORE.md §3.4-§3.5); verify, do not eyeball:
ffprobe -v error -show_streams -show_format out/short.mp4
ffmpeg -i out/short.mp4 -af loudnorm=print_format=json -f null -
# contact sheet: one mid-beat frame per beat + cue-boundary frames (§4)
```

Deliverables per `references/CORE.md` §3.7 in full (`<name>.mp4`,
`<name>.srt`, `script.md`, `timeline.json`, `sources.md`, `assets.md`,
`contact-sheet.png`, filled-in `qa.md`, `src/`, rebuild `README.md`),
with `public/poses/` and the SFX files added to the `src/` inventory.
QA per §4 in full, including burned-in caption sync checks and the
listened-to note stated plainly in the delivery message.

## 7. Overrides (deliberate deltas from the core)

* **Palette and components (§3.6):** the paper/dot-grid token set above
  replaces the core dark base tokens for this skill only.
* **Presenter in the right-edge strip (§3.5):** the presenter is the one
  element allowed to reach `x = 940`; it never crosses into `x > 940`,
  and captions/stage content respect the same edge.
* **Contrarian hook + triple CTA (§3.2):** the Beat 1 hook and the
  Beat 6 Save/Share/Comment CTA are this skill's named exception to the
  core writing rules. Fenced: the hook must challenge a real belief,
  the CTA must tie to value just delivered, and no other skill inherits
  either. `vertical-short` keeps its no-CTA close.
* **Caption style (§3.5):** burned-in 3–6 word chunks with crimson
  italic-serif hinge words replace the core vertical word-highlight
  style; SRT, reading-speed and safe-zone rules are unchanged.
