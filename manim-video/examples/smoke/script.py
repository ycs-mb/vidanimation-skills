"""Narration for the manim-video smoke example (core 1.0.0, step 6).

Unified format (CORE.md section 3.2): SCENES is a list of
(key, label, [(speaker, caption, tts_or_None), ...]) 3-tuples.
One scene, three cues, roughly 7 seconds at the landscape pacing
profile (0.5 s lead / 0.35 s gap / 0.95 s tail, CORE.md section 3.4).
The topic is a transform, which is what this skill exists for: a
circle stretched into an ellipse, with its equation changing form.
"""

SCENES = [
    ("transform", "Stretching a circle", [
        ("narrator", "A circle has one smooth rule.", None),
        ("narrator", "Stretch it horizontally, into an ellipse.", None),
        ("narrator", "Same points, new shape.", None),
    ]),
]

VOICES = {"narrator": "af_heart"}
