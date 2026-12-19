"""pycairo timeline adapter (core 1.0.0, step 5).

Target path in repo: explainer-video/examples/smoke/timeline_loader.py
(the pycairo reference build; system-design / story / compare / vertical
copy this file into their own examples/smoke/ when their smoke builds
land in step 6, since a standalone skill folder may not reference
another skill's files).

Consumes timeline.json schema 1.0.0 as emitted by tools/audio_builder.py.
Keeps the existing scene shape: ``scene(g, t, cue, dur)`` where ``cue``
is the list of cue start times (scene-relative seconds) and elements
appear via ``p(t, cue[i])`` ease-out progress, so a script edit re-times
the animation after re-running the audio step.

Usage in build.py / scenes.py:

    from timeline_loader import load_timeline, p

    TIMELINE = load_timeline("timeline.json")   # {key: SceneTiming}
    scene = TIMELINE["intro"]
    cue, dur = scene.cue_starts, scene.duration
    # per frame at scene-local time t:
    alpha = p(t, cue[1])            # 0 before line 1, eases to 1
    active = scene.cue_at(t)        # index of the line being spoken, or None
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Cue:
    index: int
    speaker: str
    caption: str
    start: float            # scene-relative seconds
    end: float


@dataclass(frozen=True)
class SceneTiming:
    key: str
    label: str
    start: float            # track-relative seconds
    duration: float
    cues: tuple[Cue, ...]

    @property
    def cue_starts(self) -> list[float]:
        """The `cue` list scene functions already expect: cue[i] = start."""
        return [c.start for c in self.cues]

    def cue_at(self, t: float) -> int | None:
        """Index of the cue being spoken at scene-local time t, else None
        (lead-in, gaps between lines, tail)."""
        for cue in self.cues:
            if cue.start <= t < cue.end:
                return cue.index
        return None

    def progress(self, t: float, i: int, dur: float = 0.45) -> float:
        return p(t, self.cues[i].start, dur)


def load_timeline(path: str | Path = "timeline.json") -> dict[str, SceneTiming]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema_version") != "1.0.0":
        raise ValueError(
            f"{path}: schema_version {data.get('schema_version')!r}, "
            f"this adapter expects '1.0.0' (rebuild audio with "
            f"tools/audio_builder.py)")
    scenes = {}
    for scene in data["scenes"]:
        cues = tuple(
            Cue(index=c["index"], speaker=c["speaker"],
                caption=c["caption"], start=c["start"], end=c["end"])
            for c in scene["cues"])
        scenes[scene["key"]] = SceneTiming(
            key=scene["key"], label=scene.get("label", ""),
            start=scene["start"], duration=scene["duration"], cues=cues)
    return scenes


def p(t: float, start: float, dur: float = 0.45) -> float:
    """Ease-out cubic progress: 0 at/before `start`, 1 at start+dur.

    Default duration matches the core scene-crossfade/appear timing
    (tokens.json motion.sceneCrossfadeS = 0.45).
    """
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    x = (t - start) / dur
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 1.0 - (1.0 - x) ** 3
