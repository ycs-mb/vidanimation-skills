/**
 * Motion Canvas timeline adapter (core 1.0.0, step 5).
 *
 * Target path in repo: motion-canvas-video/examples/smoke/src/cues.ts
 * (copied into a build's src/, next to the generated src/timeline.json;
 * the builder's timeline.json goes in src/ and audio/voice.wav in audio/,
 * as the skill already lays out).
 *
 * Replaces the old {start, duration, cues: [floats]} shape and retires
 * [cue] script markers: cues are narration lines (CORE.md 3.3), timed by
 * schema-1.0.0 timeline.json from tools/audio_builder.py, landscape
 * pacing profile. Time is driven by the timeline, not editor time
 * events, so a re-recorded voiceover only needs a new JSON.
 *
 * Scene usage (unchanged in shape from the current skill):
 *
 *   import {cues} from '../cues';
 *   const c = cues('intro');
 *   yield* c.at(0);
 *   yield* c.run(0.8, title().opacity(1, 0.8));
 *   yield* c.at(1);
 *   ...
 *   yield* c.finish();
 */
import {waitFor} from '@motion-canvas/core';
import T from './timeline.json';

export interface TimelineWord {
  text: string;
  start: number;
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
  pose?: string;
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

const timeline = T as unknown as Timeline;
if (timeline.schema_version !== '1.0.0') {
  throw new Error(
    `timeline.json schema_version ${timeline.schema_version}, expected ` +
      `1.0.0 (rebuild audio with tools/audio_builder.py)`,
  );
}

export function sceneTiming(key: string): TimelineScene {
  const scene = timeline.scenes.find(s => s.key === key);
  if (!scene) {
    throw new Error(
      `scene '${key}' not in timeline.json ` +
        `(have: ${timeline.scenes.map(s => s.key).join(', ')})`,
    );
  }
  return scene;
}

export function cues(key: string) {
  const s = sceneTiming(key);
  let used = 0; // seconds this scene has spent so far
  return {
    scene: s,
    /** Cue start times (scene-relative), for layout/preview code. */
    starts: s.cues.map(c => c.start),
    duration: s.duration,
    cue: (i: number): TimelineCue => s.cues[i],
    /** Seconds from cue i to the next cue / scene end: tween budget. */
    window(i: number): number {
      const next = i + 1 < s.cues.length ? s.cues[i + 1].start : s.duration;
      return Math.max(0, next - Math.max(s.cues[i].start, used));
    },
    /** Wait until cue i starts, given what already ran. */
    *at(i: number) {
      const gap = s.cues[i].start - used;
      if (gap > 0) {
        yield* waitFor(gap);
        used += gap;
      }
    },
    /** Wait until cue i ends (line finished speaking). */
    *atEnd(i: number) {
      const gap = s.cues[i].end - used;
      if (gap > 0) {
        yield* waitFor(gap);
        used += gap;
      }
    },
    /** Run an animation and count its length. Pass the same duration
     *  you gave the tween, so `used` stays accurate. */
    *run(dur: number, anim: Generator) {
      yield* anim;
      used += dur;
    },
    *finish() {
      const left = s.duration - used;
      if (left > 0) {
        yield* waitFor(left);
        used += left;
      }
    },
    /** Seconds spent so far (for debugging sync). */
    spent: () => used,
  };
}
