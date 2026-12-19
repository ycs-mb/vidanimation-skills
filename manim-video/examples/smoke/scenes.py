"""ManimGL smoke scene for manim-video (core 1.0.0, step 6).

One scene, three cues, driven by the schema-1.0.0 timeline that
tools/audio_builder.py emits (see README.md in this folder). The
timing adapter is cue_scene.CueScene, which already lives in this
folder in the repo; a script edit re-times the render after the
audio step is re-run.

Tex-free on purpose: labels and the equation are Text (Pango), so
the smoke render works on a machine with no LaTeX installed. Real
builds may use Tex for genuine maths (SKILL.md), but the committed
smoke example must not depend on it.

Style tokens are core section 3.6: background #0A0F1E is set in
custom_config.yml (never the ManimGL default), text #E8ECF4, muted
#8C98B3, hairline #2A3858, and one accent for the scene (#2DD4BF).
"""

import sys
from pathlib import Path

from manimlib import (
    DOWN,
    LEFT,
    UP,
    Circle,
    Ellipse,
    FadeIn,
    FadeTransform,
    Indicate,
    Line,
    ShowCreation,
    Text,
    Transform,
    VGroup,
)

HERE = Path(__file__).resolve().parent
# manimgl's module loader does not put the scene file's folder on
# sys.path, so a plain `from cue_scene import CueScene` fails even
# when run from this folder (verified on manimgl 1.7.2).
sys.path.insert(0, str(HERE))

from cue_scene import CueScene  # noqa: E402

TEXT = "#E8ECF4"
MUTED = "#8C98B3"
HAIRLINE = "#2A3858"
ACCENT = "#2DD4BF"  # one accent per scene (core section 3.6)


def fit(window: float, wanted: float) -> float:
    """A run_time that fits inside the cue window, with a small
    breath before the next line starts."""
    return max(0.3, min(wanted, window - 0.1))


class TransformSmoke(CueScene):
    key = "transform"
    # Audio is built into build/ (README.md); CueScene reads the
    # timeline and the per-scene WAV from there, wherever manimgl
    # is invoked from.
    timeline_path = HERE / "build" / "timeline.json"
    audio_dir = HERE / "build" / "audio"

    def cue_window(self, i: int) -> float:
        """Seconds from cue i until the next cue (or scene end).

        This is what cue_scene.CueScene.window(i) is meant to return,
        but on manimgl 1.7.2 Scene.__init__ sets self.window to the
        display window, shadowing the method, so calling
        self.window(i) raises TypeError. Computed here from the
        adapter's own cues/total until cue_scene renames the method.
        """
        nxt = self.cues[i + 1] if i + 1 < len(self.cues) else self.total
        return max(0.0, nxt - max(self.cues[i], self.time))

    def construct(self):
        # Persistent chrome: scene label top-left, inside the safe
        # zone (core sections 3.5-3.6).
        label = Text("SMOKE - TRANSFORM", font_size=36, color=MUTED)
        label.to_corner(UP + LEFT, buff=0.55)

        title = Text("Stretching a circle", font_size=56, color=TEXT)
        title.to_edge(UP, buff=0.95)

        # Faint axes through the centre, hairline token.
        axes = VGroup(
            Line((-4.2, 0.35, 0), (4.2, 0.35, 0), color=HAIRLINE),
            Line((0, -1.75, 0), (0, 2.25, 0), color=HAIRLINE),
        )

        circle = Circle(radius=1.55)
        # Explicit set_stroke: with only color=ACCENT plus set_fill,
        # the rendered stroke stayed the default red on manimgl
        # 1.7.2 (checked on extracted frames), so set both directly.
        circle.set_stroke(ACCENT, width=5)
        circle.set_fill(ACCENT, opacity=0.12)
        circle.move_to((0, 0.35, 0))

        ellipse = Ellipse(width=5.6, height=2.5)
        ellipse.set_stroke(ACCENT, width=5)
        ellipse.set_fill(ACCENT, opacity=0.12)
        ellipse.move_to((0, 0.35, 0))

        # Unicode superscripts keep this Tex-free.
        eq_circle = Text("x\u00b2 + y\u00b2 = r\u00b2", font_size=44, color=TEXT)
        eq_circle.next_to(circle, DOWN, buff=0.85)
        eq_ellipse = Text("(x/a)\u00b2 + (y/b)\u00b2 = 1", font_size=44, color=TEXT)
        eq_ellipse.move_to(eq_circle)

        shape = circle

        # Cue 0: "A circle has one smooth rule."
        self.at(0)
        self.play(
            FadeIn(label, shift=UP * 0.15),
            FadeIn(title, shift=UP * 0.2),
            ShowCreation(axes),
            FadeIn(shape),
            FadeIn(eq_circle, shift=UP * 0.2),
            run_time=fit(self.cue_window(0), 1.6),
        )

        # Cue 1: "Stretch it horizontally, into an ellipse."
        self.at(1)
        self.play(
            Transform(shape, ellipse),
            FadeTransform(eq_circle, eq_ellipse),
            run_time=fit(self.cue_window(1), 1.9),
        )

        # Cue 2: "Same points, new shape."
        self.at(2)
        self.play(
            Indicate(shape, color=ACCENT, scale_factor=1.04),
            run_time=fit(self.cue_window(2), 1.2),
        )

        self.finish()
