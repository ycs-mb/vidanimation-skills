"""Smoke storyboard: 2 scenes, ~8 s. Unified 3-tuple format (core 3.2)."""

SCENES = [
    ("intro", "The problem", [
        ("narrator", "Message queues look simple.", None),
        ("narrator", "SQLite stores the backlog.", "sequel light stores the backlog."),
    ]),
    ("turn", "The turn", [
        ("narrator", "Then the queue drains itself.", None),
    ]),
]
VOICES = {"narrator": "af_heart"}
