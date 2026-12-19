"""ManimGL timeline adapter (core 1.0.0, step 5).

Target path in repo: manim-video/examples/smoke/cue_scene.py
(copied into a build's src/ next to scenes.py).

Replaces the old ad-hoc timeline shape ``T[key]["cues"] = [starts...]``
with schema-1.0.0 timeline.json from tools/audio_builder.py, keeping the
CueScene shape the skill already teaches: ``at(i)`` waits until line i,
``finish()`` pads to the scene duration.

Audio: build with ``--scene-wavs`` so each scene has audio/<key>.wav
sliced from the master track; CueScene adds it at time_offset=0.
ManimGL only (3b1b/manim), never ManimCommunity.

Usage in scenes.py:

    from cue_scene import CueScene

    class Intro(CueScene):
        key = "intro"
        def construct(self):
            self.at(0)
            self.play(Write(title), run_time=self.cue_window(0))
            self.at(1)
            ...
            self.finish()

The manimlib import is guarded so the timing logic can be unit-tested
without ManimGL installed; in a real build manimlib is present and
CueScene is a genuine Scene subclass.
"""

from __future__ import annotations

import json
from pathlib import Path

try:
    from manimlib import Scene
    HAVE_MANIMLIB = True
except ImportError:                      # timing-only test environment
    Scene = object                       # type: ignore[assignment,misc]
    HAVE_MANIMLIB = False

TIMELINE_PATH = Path("timeline.json")
AUDIO_DIR = Path("audio")


def load_scene_timing(key: str, path: Path = TIMELINE_PATH) -> dict:
    """Return the schema-1.0.0 scene dict for `key` (pure, testable)."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema_version") != "1.0.0":
        raise ValueError(
            f"{path}: schema_version {data.get('schema_version')!r}, "
            f"expected '1.0.0' (rebuild audio with tools/audio_builder.py)")
    for scene in data["scenes"]:
        if scene["key"] == key:
            return scene
    raise KeyError(f"scene {key!r} not in {path} "
                   f"(have: {[s['key'] for s in data['scenes']]})")


class CueScene(Scene):
    key = ""
    timeline_path = TIMELINE_PATH
    audio_dir = AUDIO_DIR

    def setup(self):
        scene = load_scene_timing(self.key, self.timeline_path)
        self.scene_timing = scene
        self.cues = [c["start"] for c in scene["cues"]]   # [start_s, ...]
        self.cue_ends = [c["end"] for c in scene["cues"]]
        self.total = scene["duration"]
        wav = self.audio_dir / f"{self.key}.wav"
        if not wav.exists():
            raise FileNotFoundError(
                f"{wav} missing; build audio with "
                f"`python tools/audio_builder.py script.py --scene-wavs`")
        self.add_sound(str(wav))

    def at(self, i: int):
        """Wait until narration line i starts (scene-local seconds)."""
        gap = self.cues[i] - self.time
        if gap > 0:
            self.wait(gap)

    def cue_window(self, i: int) -> float:
        """Seconds available from cue i until the next cue (or scene end):
        the budget a play() tied to line i must fit inside."""
        nxt = self.cues[i + 1] if i + 1 < len(self.cues) else self.total
        return max(0.0, nxt - max(self.cues[i], self.time))

    def finish(self):
        left = self.total - self.time
        if left > 0:
            self.wait(left)
