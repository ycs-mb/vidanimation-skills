"""pycairo drawing toolkit for the explainer reference build.

Tokens mirror references/tokens.json (core 3.6); keep values in sync by
reading the vendored tokens file when present.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import cairo

W, H, FPS = 1920, 1080, 30


def _tokens() -> dict:
    for cand in (Path(__file__).resolve().parents[2] / "references" / "tokens.json",
                 Path(__file__).resolve().parents[3] / "shared" / "tokens.json"):
        if cand.exists():
            return json.loads(cand.read_text())["base"]
    return {"bg": "#0A0F1E", "panel": "#131C33", "hairline": "#2A3858",
            "text": "#E8ECF4", "muted": "#8C98B3",
            "accents": ["#2DD4BF", "#A78BFA", "#FBBF24", "#FB7185", "#60A5FA", "#4ADE80"]}


TOKENS = _tokens()


def rgb(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def set_color(g: cairo.Context, hex_color: str, alpha: float = 1.0) -> None:
    r, gg, b = rgb(hex_color)
    g.set_source_rgba(r, gg, b, alpha)


def background(g: cairo.Context) -> None:
    set_color(g, TOKENS["bg"])
    g.paint()


def rounded_rect(g, x, y, w, h, r=24):
    g.new_sub_path()
    g.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    g.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    g.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    g.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    g.close_path()


def card(g, x, y, w, h, accent=None, alpha=1.0):
    rounded_rect(g, x, y, w, h)
    set_color(g, TOKENS["panel"], alpha)
    g.fill_preserve()
    set_color(g, accent or TOKENS["hairline"], alpha)
    g.set_line_width(2)
    g.stroke()


def text(g, s, x, y, size=48, color=None, bold=False, alpha=1.0, mono=False):
    g.select_font_face("monospace" if mono else "Inter",
                       cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    g.set_font_size(size)
    set_color(g, color or TOKENS["text"], alpha)
    g.move_to(x, y)
    g.show_text(s)


def chrome(g, label, progress):
    """Scene label + thin progress bar (core 3.6 persistent chrome)."""
    text(g, label, 96, 72, size=40, color=TOKENS["muted"])
    set_color(g, TOKENS["hairline"])
    g.rectangle(96, 92, W - 192, 4)
    g.fill()
    set_color(g, TOKENS["accents"][0])
    g.rectangle(96, 92, (W - 192) * max(0.0, min(1.0, progress)), 4)
    g.fill()
