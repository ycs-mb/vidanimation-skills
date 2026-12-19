---
name: editorial-explainer-short
description: "Make a 60–90 s vertical (9:16, 1080x1920) editorial explainer Short in Remotion: dot-grid paper, neo-brutalist metaphors, crimson-serif hinge-word captions, saveable prompt cards and a 6-pose presenter. Only when that style, presenter or Remotion is explicitly asked for; not the default short (vertical-short), not landscape, not for character stories or architecture walkthroughs."
version: "1.0.0"
core_version: "1.0.0"
---

# Agent Skill: `editorial-explainer-short`

## 1. Purpose & Trigger
Use this skill whenever the user asks to create a high-retention vertical explainer video (YouTube Shorts, Reels, TikTok) in the **Editorial Paper & Neo-Brutalist Motion** style—characterized by rapid 2–3 second visual beats, tangible UI/physical metaphors, saveable prompt/takeaway cards, and a bottom-right illustrated presenter.

---

## Shared core and Overrides

Format, script format, timeline, audio, captions/safe zones, encode,
deliverables, sources/assets, dependency pinning, writing rules and QA are
defined once in `references/CORE.md` (§3.1–§3.9, §4). This skill's
deliberate differences are named overrides: the editorial paper palette and
component geometry below (replacing core §3.6 base tokens), burned-in
hinge-word captions (core §3.5 editorial variant), and the contrarian hook
plus triple Save/Share/Comment CTA fenced to this skill (core §3.2
exception). Internal inconsistencies in the geometry below are fixed in
migration step 7; until then core safe zones (§3.5) win on conflict.

## 2. Core Visual & Layout DNA (9:16 Vertical — `1080x1920`)

### Safe-Zone 3-Zone Stack
1. **Top Band (`y: 140px – 420px`) — Kinetic Editorial Captions**
   * Left-aligned, clean grotesque sans-serif (`Inter` / `Plus Jakarta Sans`, Bold, `56–64px`).
   * Short 3–6 word chunks synced to speech cadence.
   * **Hinge-Word Emphasis:** 1–2 key words per chunk swap to **Deep Crimson Italic Serif** (`Playfair Display` / `Instrument Serif`, Italic).
2. **Middle Stage (`y: 440px – 1320px`) — Rapid Metaphor & UI Canvas**
   * Refreshes every **2.0–3.0 seconds** with snappy spring physics (`damping: 14, stiffness: 220`).
   * Mixes 2D neo-brutalist UI wireframes, physical metaphors (switches, balance scales, fishing hooks, file drawers, binders), and an expressive boxy robot/mascot.
   * Right-edge margin (`x > 940px`) kept clear for native Shorts/Reels UI icons.
3. **Bottom-Right Anchor (`x: 580px – 1020px, y: 1280px – 1840px`) — Illustrated Presenter**
   * Chest-up 2D illustrated avatar with crisp black outlines.
   * Lip-syncs to voiceover and swaps between **6 expressive pose states** synced to script beats.

---

## 3. Design System Reference

### Color Tokens (named override of core §3.6 base tokens)
| Role | Hex | Usage |
| :--- | :--- | :--- |
| **Paper Canvas** | `#F7F5F0` | Warm off-white background |
| **Dot Grid** | `#D8D3C8` | Subtle 24px-spaced background dots (`2px` radius) |
| **Ink Black** | `#141414` | Primary strokes (`3px–4px`), headlines, hard shadows |
| **Card Surface** | `#FFFFFF` | Floating UI cards, prompt cards, binders |
| **Crimson Accent** | `#C82829` | Italic serif hinge words, stamps (`CLOSED`), arrows, active badges |
| **Status Green** | `#1E8E3E` | Strictly reserved for `RUNNING`, `SAVED`, and verified checkmarks |
| **Muted Slate** | `#6B6860` | Secondary labels, inactive stepper nodes, cobwebs/disabled states |

### Neo-Brutalist Styling Rules
* **Strokes:** Crisp `3px` solid `#141414` borders on all cards, buttons, and icons.
* **Hard Offset Shadows:** `6px 6px 0px #141414` (zero blur).
* **Micro-SFX Cues:** Pair every visual pop with tactile sound design (mechanical switch click, paper rustle, stamp thud, service bell ding, cassette rewind, keyboard clack).

### 6-Pose Presenter State Machine
| Pose ID | Visual Description | Script Trigger |
| :--- | :--- | :--- |
| `POINT_UP` | Looking up, index finger pointing to middle stage | Introducing a diagram, stepper, or prompt card |
| `OPEN_PALM` | Welcoming, palms open, slight shrug | Explaining a concept or offering a better way |
| `THUMBS_UP` | Confident smile, thumbs up | Validating a win, checkmark, or `SAVED` state |
| `STRESSED` | Hands on head, wide eyes | Relatable pain, tangled workflows, errors |
| `THINKING` | Hand on chin, furrowed brow | Diagnosis, questioning assumptions |
| `CELEBRATE` | Both hands raised / fist pump | Payoff, final loop completion, CTA |

---

## 4. The 6-Beat Narrative & Pacing Blueprint (60–90 Seconds)

1. **Beat 1: Contrarian Hook & Effort Comparison (`0:00 – 0:10`)**
   * *Script:* Challenge a widely held belief or hype trend in the first 3 seconds. Contrast the "hard/broken way" with a simpler "better way."
   * *Visuals:* Mechanical `ON -> OFF` switch + red `CLOSED` stamp -> Door opening -> Balance scale tipping heavily toward the simpler system + clickable service bell.
2. **Beat 2: Relatable Pain & Blame Removal (`0:10 – 0:25`)**
   * *Script:* Call out the viewer's exact frustration, then explicitly remove their guilt ("It's not your fault").
   * *Visuals:* Stick-figure "YOU" pulled by a hook into a cluttered 15-card `half done` dashboard -> Spinning "Who's to Blame?" wheel pointing away from the viewer.
3. **Beat 3: Diagnosis & Rewind Pivot (`0:25 – 0:38`)**
   * *Script:* Show *why* the old way breaks, then hard-pivot to the new mental model.
   * *Visuals:* 5 separate nodes/bots tangled in sparking, glitching wires -> Retro `REW` button + halftone dot-wipe -> Single clean desk with labeled binders under a lightbulb banner.
4. **Beat 4: 3-Step Framework + Saveable Prompt Cards (`0:38 – 1:10`)**
   * *Script:* Walk through 3 crisp, actionable steps. Give a concrete, copyable prompt or rule for each.
   * *Visuals:* Persistent top stepper (`01 [STEP]` -> `02 [STEP]` -> `03 [STEP]`). Each step animates a distinct metaphor (chat UI, file drawer with red connecting lines, magnifying glass checking off a checklist) and reveals a floating **Prompt Card** with a `COPY` button.
5. **Beat 5: Failure-Recovery Loop (`1:10 – 1:22`)**
   * *Script:* Explain what to do when the system fails so it compounds over time instead of breaking.
   * *Visuals:* Smoking/failed output with red siren -> Reject patching the symptom (red X) -> Edit the core rule/playbook directly -> Zoom out to a clean circular feedback loop.
6. **Beat 6: Synchronized Triple CTA (`1:22 – 1:30`)**
   * *Script:* Tie Save, Share, and Comment directly to the value just delivered.
   * *Visuals:* Right-edge social icons light up in sequence: Bookmark (`SAVED` green badge) -> Paper plane DM to "that friend" -> Comment box typing a keyword (e.g., `PLAYBOOK`) that fans out all 3 prompt cards.

---

## 5. Agent Execution Workflow

When invoked by a user, execute these 4 steps in order:

1. **Draft the 6-Beat Script:** Write a tight 160–210 word script (approx. 75 seconds at 155 WPM). Bold the **crimson italic serif** hinge words in every line.
2. **Build the Beat-by-Beat Storyboard Table:** Output a Markdown table with columns: `Timecode` | `Voiceover & Hinge Words` | `Middle-Stage Metaphor` | `Avatar Pose` | `SFX Cue`.
3. **Extract the 3 Saveable Cards:** Format the 3 floating Prompt/Rule Cards with crisp titles and <= 25-word copyable text.
4. **Generate Remotion Starter Code:** Provide ready-to-run React/TypeScript Remotion components populated with the user's script and scenes.

---

## 6. Remotion Starter Template Reference

Use the following modular components when generating the video project (`1080x1920`, `30fps`):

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
      backgroundSize: '28px 28px',
      position: 'relative',
      overflow: 'hidden',
      fontFamily: 'Inter, sans-serif',
      color: COLORS.ink,
    }}
  >
    {children}
  </div>
);

export const EditorialCaption: React.FC<{
  chunks: Array<{ text: string; accent?: boolean }>;
}> = ({ chunks }) => (
  <div
    style={{
      position: 'absolute',
      top: 160,
      left: 72,
      right: 120,
      fontSize: 60,
      lineHeight: 1.18,
      fontWeight: 800,
      letterSpacing: '-0.02em',
    }}
  >
    {chunks.map((chunk, i) => (
      <span
        key={i}
        style={
          chunk.accent
            ? {
                color: COLORS.crimson,
                fontFamily: 'Playfair Display, Georgia, serif',
                fontStyle: 'italic',
                fontWeight: 700,
              }
            : undefined
        }
      >
        {chunk.text}{' '}
      </span>
    ))}
  </div>
);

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
        border: `4px solid ${COLORS.ink}`,
        boxShadow: `8px 8px 0px ${COLORS.ink}`,
        borderRadius: 16,
        padding: 36,
        width: 820,
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <span style={{ color: COLORS.crimson, fontWeight: 800, fontSize: 24 }}>{step}</span>
        <span
          style={{
            border: `2px solid ${COLORS.ink}`,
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

export const AvatarPresenter: React.FC<{ poseSrc: string }> = ({ poseSrc }) => (
  <img
    src={poseSrc}
    alt="Presenter"
    style={{
      position: 'absolute',
      right: 40,
      bottom: 60,
      width: 440,
      height: 'auto',
      objectFit: 'contain',
      filter: 'drop-shadow(6px 6px 0px rgba(20,20,20,0.18))',
    }}
  />
);
```

### Local Render Command
Supply your generated voiceover (`public/vo.mp3`) and 6 presenter pose PNGs (`public/poses/*.png`), then render:
```bash
npx remotion render src/index.ts EditorialShort out/short.mp4 --codec=h264
```