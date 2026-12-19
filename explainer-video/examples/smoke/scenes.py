"""Smoke scenes: scene(g, t, cue, dur), cue-timed via timeline_loader."""
from __future__ import annotations

import math

from lib import H, TOKENS, W, background, card, chrome, set_color, text
from timeline_loader import p


def intro(g, t, cue, dur):
    background(g)
    chrome(g, "The problem", t / dur * 0.6)
    a = p(t, cue[0])
    text(g, "Message queues", 96, 240 + 30 * (1 - a), size=96, bold=True, alpha=a)
    text(g, "look simple.", 96, 350 + 30 * (1 - a), size=96,
         color=TOKENS["accents"][0], bold=True, alpha=a)
    b = p(t, cue[1])
    card(g, 96, 520, 760, 300, accent=TOKENS["accents"][4], alpha=b)
    text(g, "backlog", 150, 620, size=44, color=TOKENS["muted"], alpha=b)
    for i in range(5):
        fill = p(t, cue[1] + 0.15 * i)
        set_color(g, TOKENS["accents"][4], b)
        g.rectangle(150 + i * 130, 760 - 90 * fill, 90, 90 * fill)
        g.fill()
    text(g, "SQLite", 980, 700, size=72, bold=True, alpha=b)


def turn(g, t, cue, dur):
    background(g)
    chrome(g, "The turn", 0.6 + t / dur * 0.4)
    a = p(t, cue[0])
    text(g, "Then the queue", 96, 300, size=96, bold=True, alpha=a)
    text(g, "drains itself.", 96, 420, size=96,
         color=TOKENS["accents"][5], bold=True, alpha=a)
    for i in range(5):
        drain = p(t, cue[0] + 0.2 * i, 0.8)
        set_color(g, TOKENS["accents"][5])
        g.rectangle(150 + i * 160, 760 - 160 * (1 - drain), 110, 160 * (1 - drain) + 4)
        g.fill()
    cx = 1300 + 220 * math.sin(t * 2)
    set_color(g, TOKENS["accents"][2])
    g.arc(cx, 620, 54, 0, 2 * math.pi)
    g.fill()


SCENE_FUNCS = {"intro": intro, "turn": turn}
