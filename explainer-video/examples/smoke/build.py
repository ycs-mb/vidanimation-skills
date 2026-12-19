#!/usr/bin/env python3
"""Reference build: audio (vendored builder) -> frames -> mux -> contact sheet.

Usage (from this folder, in a venv with requirements.txt installed):
    python build.py audio [--mode kokoro|estimated]   # default auto
    python build.py video
    python build.py all [--mode ...]

Outputs in build/: audio/voice.wav, timeline.json, captions.srt,
smoke.mp4, contact-sheet.png. Estimated audio is smoke-only and the
resulting mp4 must not ship (see audio/BUILD-MODE.txt).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[1]
BUILD = HERE / "build"


def audio(mode: str) -> None:
    builder = SKILL / "references" / "audio_builder.py"
    if not builder.exists():  # repo checkout without vendoring step run
        builder = HERE.parents[2] / "tools" / "audio_builder.py"
    subprocess.run([sys.executable, str(builder), str(HERE / "script.py"),
                    "--out-dir", str(BUILD), "--mode", mode], check=True)


def video() -> None:
    import cairo

    sys.path.insert(0, str(HERE))
    from lib import FPS, H, W
    from scenes import SCENE_FUNCS
    from timeline_loader import load_timeline

    timeline = load_timeline(str(BUILD / "timeline.json"))
    total = sum(s.duration for s in timeline.values())
    frames = int(round(total * FPS))
    out = BUILD / "smoke.mp4"
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(BUILD / "audio" / "voice.wav"),
           "-i", str(BUILD / "captions.srt"),
           "-map", "0:v", "-map", "1:a", "-map", "2:s",
           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
           "-c:s", "mov_text", "-t", f"{total:.3f}", "-movflags", "+faststart",
           str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    g = cairo.Context(surface)
    scenes = sorted(timeline.values(), key=lambda s: s.start)
    contact_at = {int((s.start + s.duration / 2) * FPS) for s in scenes}
    contact = []
    for i in range(frames):
        t = i / FPS
        scene = next(s for s in scenes if s.start <= t < s.start + s.duration)
        SCENE_FUNCS[scene.key](g, t - scene.start, scene.cue_starts, scene.duration)
        surface.flush()
        stride = surface.get_stride()
        raw = bytes(surface.get_data())
        if stride == W * 4:
            data = raw
        else:  # strip row padding so ffmpeg rawvideo framing is exact
            data = b"".join(raw[r * stride:r * stride + W * 4] for r in range(H))
        if i in contact_at:
            contact.append(data)
        proc.stdin.write(data)
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg mux failed")
    # contact sheet: mid-scene frames side by side, scaled down by ffmpeg
    sheet_cmd = ["ffmpeg", "-y"]
    for _ in contact:
        sheet_cmd += ["-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-i", "-"]
    filt = "".join(f"[{i}:v]scale=640:360[v{i}];" for i in range(len(contact)))
    filt += "".join(f"[v{i}]" for i in range(len(contact))) + f"hstack=inputs={len(contact)}[out]"
    sheet_cmd += ["-filter_complex", filt, "-map", "[out]", "-frames:v", "1",
                  str(BUILD / "contact-sheet.png")]
    proc = subprocess.Popen(sheet_cmd, stdin=subprocess.PIPE)
    for data in contact:
        proc.stdin.write(data)
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("contact sheet failed")
    print(f"wrote {out} ({frames} frames, {total:.2f}s) and contact-sheet.png")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=["audio", "video", "all"])
    ap.add_argument("--mode", default="auto",
                    choices=["auto", "kokoro", "estimated"])
    args = ap.parse_args()
    if args.step in ("audio", "all"):
        audio(args.mode)
    if args.step in ("video", "all"):
        video()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
