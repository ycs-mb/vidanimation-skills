/**
 * Remotion timeline adapter (core 1.0.0, step 5) — editorial-explainer-short.
 *
 * Target path in repo:
 *   editorial-explainer-short/examples/smoke/src/timeline.ts
 * (copied into a build's src/; timeline.json + audio/voice.wav come from
 * tools/audio_builder.py with --profile vertical. A supplied VO is only
 * accepted with a timeline built from it — CORE.md / draft section 5 #7.)
 *
 * Pure functions over schema-1.0.0 timeline.json: no Remotion import, so
 * this file unit-tests under plain Node and the components stay thin.
 * Frames are round(seconds * 30) at the core 30 fps (CORE.md 3.3).
 * Caption chunks are word groups of 3-6 with hinge words flagged for the
 * crimson italic serif treatment; pose switches at cue starts (no
 * lip-sync claim — draft section 5 #6).
 */

export const FPS = 30;

export interface TimelineWord {
  text: string;
  start: number; // scene-relative seconds
  end: number;
  estimated?: boolean;
}

export interface TimelineCue {
  index: number;
  speaker: string;
  caption: string;
  tts?: string;
  start: number; // scene-relative seconds
  end: number;
  pose?: string; // editorial presenter pose ID
  words?: TimelineWord[];
}

export interface TimelineScene {
  key: string;
  label?: string;
  start: number; // track-relative seconds
  duration: number;
  cues: TimelineCue[];
}

export interface Timeline {
  schema_version: string;
  core_version?: string;
  audio?: string;
  duration: number;
  voices?: Record<string, string>;
  scenes: TimelineScene[];
}

/** A cue flattened to track time, in both seconds and frames. */
export interface FlatCue extends TimelineCue {
  sceneKey: string;
  startS: number; // track-relative
  endS: number;
  startFrame: number;
  endFrame: number;
}

export function toFrame(seconds: number, fps: number = FPS): number {
  return Math.round(seconds * fps);
}

export function assertTimeline(t: Timeline): Timeline {
  if (t.schema_version !== '1.0.0') {
    throw new Error(
      `timeline.json schema_version ${t.schema_version}, expected 1.0.0 ` +
        `(rebuild audio with tools/audio_builder.py)`,
    );
  }
  return t;
}

/** Total composition length in frames: <Sequence>/durationInFrames. */
export function durationInFrames(t: Timeline, fps: number = FPS): number {
  return toFrame(t.duration, fps);
}

/** All cues across scenes, track-relative, ordered. */
export function flatCues(t: Timeline, fps: number = FPS): FlatCue[] {
  const out: FlatCue[] = [];
  for (const scene of t.scenes) {
    for (const cue of scene.cues) {
      const startS = scene.start + cue.start;
      const endS = scene.start + cue.end;
      out.push({
        ...cue,
        sceneKey: scene.key,
        startS,
        endS,
        startFrame: toFrame(startS, fps),
        endFrame: toFrame(endS, fps),
      });
    }
  }
  return out.sort((a, b) => a.startS - b.startS);
}

/** Scene <Sequence> placement: from/durationInFrames per scene. */
export function sceneSequences(
  t: Timeline,
  fps: number = FPS,
): {key: string; from: number; durationInFrames: number}[] {
  return t.scenes.map(s => ({
    key: s.key,
    from: toFrame(s.start, fps),
    durationInFrames: toFrame(s.duration, fps),
  }));
}

export interface CaptionChunkWord {
  text: string;
  hinge: boolean;
  startFrame: number; // track-relative
  endFrame: number;
}

export interface CaptionChunk {
  text: string;
  words: CaptionChunkWord[];
  startFrame: number;
  endFrame: number;
  sceneKey: string;
  cueIndex: number;
}

function normalise(word: string): string {
  return word.toLowerCase().replace(/[^a-z0-9']/g, '');
}

/**
 * Split one cue's words into balanced chunks of 3-6 words (a cue with
 * fewer than 3 words is one chunk). Balanced sizing avoids a 1-2 word
 * orphan chunk at the end: 7 words -> 4+3, not 6+1.
 * `hingeWords` (from script.md) are flagged for serif styling.
 * Word timings are estimated:true from the builder; chunk boundaries
 * inherit that drift risk (CORE.md 3.3) — QA samples 3 cues.
 */
export function chunkCue(
  cue: FlatCue,
  hingeWords: ReadonlySet<string> = new Set(),
  fps: number = FPS,
): CaptionChunk[] {
  const words = cue.words ?? [];
  if (words.length === 0) {
    return [
      {
        text: cue.caption,
        words: [],
        startFrame: cue.startFrame,
        endFrame: cue.endFrame,
        sceneKey: cue.sceneKey,
        cueIndex: cue.index,
      },
    ];
  }
  const sceneOffsetS = cue.startS - cue.start;
  const nChunks = Math.max(1, Math.ceil(words.length / 6));
  const base = Math.floor(words.length / nChunks);
  const extra = words.length % nChunks;
  const chunks: CaptionChunk[] = [];
  let i = 0;
  for (let c = 0; c < nChunks; c++) {
    const size = base + (c < extra ? 1 : 0);
    const slice = words.slice(i, i + size);
    i += size;
    const chunkWords: CaptionChunkWord[] = slice.map(w => ({
      text: w.text,
      hinge: hingeWords.has(normalise(w.text)),
      startFrame: toFrame(sceneOffsetS + w.start, fps),
      endFrame: toFrame(sceneOffsetS + w.end, fps),
    }));
    chunks.push({
      text: slice.map(w => w.text).join(' '),
      words: chunkWords,
      startFrame: chunkWords[0].startFrame,
      endFrame: chunkWords[chunkWords.length - 1].endFrame,
      sceneKey: cue.sceneKey,
      cueIndex: cue.index,
    });
  }
  return chunks;
}

/** Every caption chunk in the video, in order, for the caption layer. */
export function captionChunks(
  t: Timeline,
  hingeWords: ReadonlySet<string> = new Set(),
  fps: number = FPS,
): CaptionChunk[] {
  return flatCues(t, fps).flatMap(cue => chunkCue(cue, hingeWords, fps));
}

export interface PoseSpan {
  pose: string;
  fromFrame: number;
  toFrame: number; // exclusive: next pose switch or track end
}

/** Presenter pose switches at cue starts. Cues without a pose keep the
 *  previous pose; before the first posed cue, `fallback` is used. */
export function poseSpans(
  t: Timeline,
  fallback = 'neutral',
  fps: number = FPS,
): PoseSpan[] {
  const spans: PoseSpan[] = [];
  let current = fallback;
  let from = 0;
  for (const cue of flatCues(t, fps)) {
    if (cue.pose && cue.pose !== current) {
      if (cue.startFrame > from) {
        spans.push({pose: current, fromFrame: from, toFrame: cue.startFrame});
      }
      current = cue.pose;
      from = cue.startFrame;
    }
  }
  const end = durationInFrames(t, fps);
  if (end > from) {
    spans.push({pose: current, fromFrame: from, toFrame: end});
  }
  return spans;
}

export function poseAtFrame(spans: PoseSpan[], frame: number): string {
  for (const span of spans) {
    if (frame >= span.fromFrame && frame < span.toFrame) return span.pose;
  }
  return spans.length ? spans[spans.length - 1].pose : 'neutral';
}

/** Chunk active at a frame (for useCurrentFrame-driven captions). */
export function chunkAtFrame(
  chunks: CaptionChunk[],
  frame: number,
): CaptionChunk | undefined {
  return chunks.find(c => frame >= c.startFrame && frame < c.endFrame);
}
