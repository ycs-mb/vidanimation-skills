#!/usr/bin/env python3
# GENERATED from tools/audio_builder.py (core_version: 1.0.0) by tools/sync_core.py.
# Do not edit this copy. Edit tools/audio_builder.py and re-run the sync.

"""Unified audio builder for vidanimation-skills (core 1.0.0, step 5).

Canonical home: ``tools/audio_builder.py`` in the repo. The shared core is
vendored into each skill as *docs only* (``references/CORE.md`` etc. by
``tools/sync_core.py``), so a builder that lived only in ``shared/`` would
not reach a standalone single-folder install, and one that lived only in
``explainer-video/examples/`` would re-create the cross-skill file
reference the core abolished. Proposal (see stage README): keep the
canonical copy here and extend ``sync_core.py`` to vendor it into every
skill as ``references/audio_builder.py`` with a generated header, exactly
like the docs. Until that lands, run it from the repo root.

Input: a ``script.py`` defining the unified format (CORE.md section 3.2)::

    SCENES = [
        # (key, label, [(speaker, caption, tts_or_None), ...])
        ("intro", "The problem", [
            ("narrator", "Message queues look simple.", None),
            ("narrator", "SQLite stores the backlog.",
             "sequel light stores the backlog."),
        ]),
    ]
    VOICES = {"narrator": "af_heart"}          # optional; this is the default
    POSES = {("intro", 0): "point"}            # optional, editorial only

Output (into --out-dir):
    audio/voice.wav    master narration track (24 kHz mono 16-bit PCM)
    audio/<key>.wav    per-scene slices, only with --scene-wavs (ManimGL)
    timeline.json      schema_version 1.0.0 (shared/timeline.schema.json)
    captions.srt       cue timings, speaker-prefixed for non-narrators
    audio/BUILD-MODE.txt   which synthesis mode produced voice.wav

Modes:
    kokoro     Kokoro ONNX TTS. Fails loudly if kokoro-onnx or the model
               files are missing; never falls back silently.
    estimated  SMOKE ONLY. No TTS happens. Each line gets an estimated
               duration and a quiet 440 Hz sine in place of speech, so
               timing, sync and rendering can be tested without the
               model. The timeline carries ``x_audio_mode: "estimated"``
               (schema 1.0.0 has no official mode field; unknown fields
               are ignored by consumers per CORE.md 3.3) and BUILD-MODE.txt
               says the same in plain text. Never ship an estimated build.
    auto       kokoro if available, else estimated with a loud warning.
               (Default, so a fresh checkout can smoke-test; the warning
               and the x_audio_mode flag keep it from passing as real.)

Pacing profiles (CORE.md 3.4): landscape lead/gap/tail 0.5/0.35/0.95 s,
vertical 0.3/0.25/0.6 s.

Loudness (CORE.md 3.4): -16 LUFS +-1, true peak <= -1.0 dBTP, measured
with ffmpeg loudnorm, then linear gain only (no dynamic compression).
``--normalize`` applies it to voice.wav and, with ``--scene-wavs``, the
same shared gain to every scene WAV; the same helpers
(``measure_loudness`` / ``linear_gain_db`` / ``apply_gain_db``) are meant
to be re-run on the final mux, which is where the spec is measured.
Estimated-mode audio is never normalized (gaining a test sine to -16 LUFS
would only make the fake louder).

Dependencies: stdlib only for estimated mode and WAV/SRT/timeline output.
numpy is used when present (Kokoro returns numpy arrays anyway);
soundfile is not required. kokoro-onnx + model files only for real TTS.

Usage:
    python tools/audio_builder.py path/to/script.py --out-dir build
    python tools/audio_builder.py path/to/script.py --out-dir build \
        --profile vertical --mode kokoro --scene-wavs --normalize
    python tools/audio_builder.py loudness in.wav [out.wav]   # measure/gain
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import re
import subprocess
import sys
import textwrap
import wave
from array import array
from dataclasses import dataclass
from pathlib import Path

SCHEMA_VERSION = "1.0.0"
CORE_VERSION = "1.0.0"
SAMPLE_RATE = 24000          # Kokoro native rate (CORE.md 3.4)
KOKORO_SPEED = 1.12
DEFAULT_VOICES = {"narrator": "af_heart"}
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")

# Caption rules (CORE.md 3.5), used for warnings, never silent fixes.
MAX_CPS = 20.0
TARGET_CPS = 17.0
MAX_LINE_CHARS = 42
MAX_LINES = 2
MIN_CUE_S = 0.8
MIN_GAP_S = 0.08

LOUDNESS_TARGET_LUFS = -16.0
TRUE_PEAK_CAP_DBTP = -1.0


@dataclass(frozen=True)
class Pacing:
    lead: float   # silence before a scene's first line
    gap: float    # silence between lines in a scene
    tail: float   # silence after a scene's last line


PROFILES = {
    "landscape": Pacing(lead=0.5, gap=0.35, tail=0.95),
    "vertical": Pacing(lead=0.3, gap=0.25, tail=0.6),
}


# --------------------------------------------------------------------------
# Script loading / validation
# --------------------------------------------------------------------------

def load_script(path: Path):
    """Import a script.py and return (SCENES, VOICES, POSES), validated."""
    spec = importlib.util.spec_from_file_location("vidanimation_script", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"cannot load script module from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    scenes = getattr(module, "SCENES", None)
    if not scenes:
        raise ValueError(f"{path}: SCENES is missing or empty")
    voices = dict(DEFAULT_VOICES)
    voices.update(getattr(module, "VOICES", {}) or {})
    poses = getattr(module, "POSES", {}) or {}

    seen_keys = set()
    for scene in scenes:
        if not (isinstance(scene, (tuple, list)) and len(scene) == 3):
            raise ValueError(f"scene must be (key, label, lines): {scene!r}")
        key, _label, lines = scene
        if not KEY_RE.match(key):
            raise ValueError(f"scene key {key!r} must match {KEY_RE.pattern}")
        if key in seen_keys:
            raise ValueError(f"duplicate scene key {key!r}")
        seen_keys.add(key)
        if not lines:
            raise ValueError(f"scene {key!r} has no narration lines")
        for line in lines:
            if not (isinstance(line, (tuple, list)) and len(line) == 3):
                raise ValueError(
                    f"line must be (speaker, caption, tts_or_None), "
                    f"got {line!r} (the old 2-tuple format is retired, "
                    f"CORE.md 3.2)")
            speaker, caption, tts = line
            if speaker not in voices:
                raise ValueError(
                    f"speaker {speaker!r} has no voice in VOICES "
                    f"(known: {sorted(voices)})")
            if not caption or not caption.strip():
                raise ValueError(f"empty caption in scene {key!r}")
            if tts is not None and not (isinstance(tts, str) and tts.strip()):
                raise ValueError(f"tts must be None or non-empty text: {line!r}")
    return scenes, voices, poses


# --------------------------------------------------------------------------
# Synthesis backends. Each returns mono float samples in [-1, 1] at
# SAMPLE_RATE for one line of text.
# --------------------------------------------------------------------------

class KokoroBackend:
    """Real TTS via kokoro-onnx. Construction fails if anything is missing."""

    mode = "kokoro"

    def __init__(self, model: Path, voices_bin: Path, speed: float):
        try:
            from kokoro_onnx import Kokoro
        except ImportError as exc:
            raise RuntimeError(
                "kokoro-onnx is not installed (pip install kokoro-onnx); "
                "use --mode estimated for a no-TTS smoke build") from exc
        for p in (model, voices_bin):
            if not p.exists():
                raise RuntimeError(
                    f"Kokoro model file missing: {p} (expected in ~/voices/, "
                    f"CORE.md 3.4); use --mode estimated for a smoke build")
        self._kokoro = Kokoro(str(model), str(voices_bin))
        self.speed = speed

    def synth(self, text: str, voice: str) -> list[float]:
        # Kokoro voice prefixes: a* = American English, b* = British.
        lang = "en-gb" if voice.startswith("b") else "en-us"
        samples, sr = self._kokoro.create(
            text, voice=voice, speed=self.speed, lang=lang)
        samples = [float(s) for s in samples]
        if sr != SAMPLE_RATE:
            samples = _resample_linear(samples, sr, SAMPLE_RATE)
        return samples


class EstimatedBackend:
    """No TTS. Estimated durations + a quiet sine where speech would be.

    Duration model: ~14.5 characters/second of spoken text (Kokoro at
    speed 1.12 lands near this for plain narration), plus a small pause
    per sentence-ending punctuation mark, floored at MIN_CUE_S. This is
    an estimate for layout/sync smoke tests, not a timing promise: a
    real build re-times everything from actual synthesis.
    """

    mode = "estimated"
    CHARS_PER_SECOND = 14.5
    SINE_HZ = 440.0
    SINE_AMPLITUDE = 0.03        # about -30 dBFS: audible, clearly not voice

    def estimate_duration(self, text: str) -> float:
        pauses = 0.12 * sum(text.count(c) for c in ".!?")
        return max(MIN_CUE_S, len(text) / self.CHARS_PER_SECOND + pauses)

    def synth(self, text: str, voice: str) -> list[float]:
        n = int(round(self.estimate_duration(text) * SAMPLE_RATE))
        fade = min(int(0.01 * SAMPLE_RATE), n // 2)
        out = []
        for i in range(n):
            env = 1.0
            if fade and i < fade:
                env = i / fade
            elif fade and i >= n - fade:
                env = (n - 1 - i) / fade
            out.append(self.SINE_AMPLITUDE * env
                       * math.sin(2 * math.pi * self.SINE_HZ * i / SAMPLE_RATE))
        return out


def _resample_linear(samples: list[float], src: int, dst: int) -> list[float]:
    if not samples:
        return samples
    n_out = int(round(len(samples) * dst / src))
    out = []
    for i in range(n_out):
        pos = i * src / dst
        lo = int(pos)
        hi = min(lo + 1, len(samples) - 1)
        out.append(samples[lo] + (samples[hi] - samples[lo]) * (pos - lo))
    return out


def pick_backend(mode: str, model: Path, voices_bin: Path,
                 speed: float):
    if mode == "estimated":
        return EstimatedBackend()
    if mode == "kokoro":
        return KokoroBackend(model, voices_bin, speed)   # raises if absent
    # auto: real TTS when possible, otherwise a loudly-labelled estimate.
    try:
        return KokoroBackend(model, voices_bin, speed)
    except RuntimeError as exc:
        print(f"WARNING: {exc}\n"
              f"WARNING: falling back to ESTIMATED mode: no TTS will "
              f"happen, voice.wav will contain a test sine, and timings "
              f"are estimates. Do not ship this build.", file=sys.stderr)
        return EstimatedBackend()


# --------------------------------------------------------------------------
# Timeline construction
# --------------------------------------------------------------------------

def _r3(x: float) -> float:
    """Millisecond precision, as the schema description specifies."""
    return round(x + 1e-9, 3)


def word_timings(caption: str, start: float, end: float) -> list[dict]:
    """Split [start, end] across caption words by character count.

    Always estimated:true (CORE.md 3.3): neither backend does forced
    alignment. Words tile the cue exactly: first starts at cue start,
    last ends at cue end, no gaps.
    """
    words = caption.split()
    if not words:
        return []
    weights = [len(w) + 1 for w in words]        # +1 for the space after
    total = sum(weights)
    out, cursor = [], start
    for i, (word, weight) in enumerate(zip(words, weights)):
        w_end = end if i == len(words) - 1 else cursor + (end - start) * weight / total
        out.append({"text": word, "start": _r3(cursor), "end": _r3(w_end),
                    "estimated": True})
        cursor = w_end
    # Millisecond rounding must not create a zero-length or backwards word.
    for i in range(1, len(out)):
        if out[i]["start"] < out[i - 1]["end"]:
            out[i]["start"] = out[i - 1]["end"]
        if out[i]["end"] <= out[i]["start"]:
            out[i]["end"] = _r3(out[i]["start"] + 0.001)
    out[-1]["end"] = _r3(end)
    return out


def build(scenes, voices, poses, backend, pacing: Pacing):
    """Synthesise every line; return (timeline_dict, master_samples,
    per_scene_samples). Cue times are scene-relative; scene starts are
    track-relative (CORE.md 3.3)."""
    timeline_scenes = []
    master: list[float] = []
    per_scene: dict[str, list[float]] = {}
    scene_start = 0.0

    for key, label, lines in scenes:
        scene_samples: list[float] = [0.0] * int(round(pacing.lead * SAMPLE_RATE))
        cursor = pacing.lead
        cues = []
        for index, (speaker, caption, tts) in enumerate(lines):
            spoken = tts if tts is not None else caption
            samples = backend.synth(spoken, voices[speaker])
            dur = len(samples) / SAMPLE_RATE
            cue = {
                "index": index,
                "speaker": speaker,
                "caption": caption,
                "tts": spoken,
                "start": _r3(cursor),
                "end": _r3(cursor + dur),
                "words": word_timings(caption, cursor, cursor + dur),
            }
            pose = poses.get((key, index))
            if pose is not None:
                cue["pose"] = pose
            cues.append(cue)
            scene_samples.extend(samples)
            cursor += dur
            if index < len(lines) - 1:
                scene_samples.extend([0.0] * int(round(pacing.gap * SAMPLE_RATE)))
                cursor += pacing.gap
        scene_samples.extend([0.0] * int(round(pacing.tail * SAMPLE_RATE)))
        cursor += pacing.tail

        # Scene duration is defined by the samples actually written, so
        # scene durations sum to the track duration exactly.
        scene_dur = len(scene_samples) / SAMPLE_RATE
        timeline_scenes.append({
            "key": key,
            "label": label,
            "start": _r3(scene_start),
            "duration": _r3(scene_dur),
            "cues": cues,
        })
        per_scene[key] = scene_samples
        master.extend(scene_samples)
        scene_start += scene_dur

    timeline = {
        "schema_version": SCHEMA_VERSION,
        "core_version": CORE_VERSION,
        "audio": "audio/voice.wav",
        "duration": _r3(len(master) / SAMPLE_RATE),
        "voices": voices,
        # Schema 1.0.0 has no official synthesis-mode field. x_audio_mode
        # is an extension field (unknown fields are ignored by consumers,
        # CORE.md 3.3) so an estimated smoke build can never be mistaken
        # for real TTS downstream. Proposed for formalising in schema 1.1.
        "x_audio_mode": backend.mode,
        "scenes": timeline_scenes,
    }
    if backend.mode == "estimated":
        timeline["x_audio_warning"] = (
            "ESTIMATED MODE: no TTS was performed. voice.wav contains a "
            "quiet test sine and all timings are estimates. Rebuild with "
            "--mode kokoro before shipping.")
    return timeline, master, per_scene


# --------------------------------------------------------------------------
# Outputs: WAV (stdlib), SRT, invariant + caption checks
# --------------------------------------------------------------------------

def write_wav(path: Path, samples: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = array("h", (max(-32768, min(32767, int(round(s * 32767))))
                      for s in samples))
    if sys.byteorder == "big":
        pcm.byteswap()
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(pcm.tobytes())


def _srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt_text(timeline: dict) -> str:
    blocks, n = [], 0
    for scene in timeline["scenes"]:
        for cue in scene["cues"]:
            n += 1
            text = cue["caption"]
            if cue["speaker"] != "narrator":
                text = f"{cue['speaker']}: {text}"
            wrapped = "\n".join(textwrap.wrap(
                text, width=MAX_LINE_CHARS, break_long_words=False,
                break_on_hyphens=False))
            blocks.append(
                f"{n}\n"
                f"{_srt_time(scene['start'] + cue['start'])} --> "
                f"{_srt_time(scene['start'] + cue['end'])}\n"
                f"{wrapped}\n")
    return "\n".join(blocks)


def check_timeline(timeline: dict) -> tuple[list[str], list[str]]:
    """(errors, warnings): CORE.md 3.3 invariants + 3.5 caption rules."""
    errors, warnings = [], []
    scenes = timeline["scenes"]
    total = sum(s["duration"] for s in scenes)
    if abs(total - timeline["duration"]) > 0.05:
        errors.append(f"scene durations sum to {total:.3f}s, timeline "
                      f"duration is {timeline['duration']:.3f}s (>0.05s off)")
    expect_start = 0.0
    prev_cue_end_global = None
    for scene in scenes:
        if abs(scene["start"] - expect_start) > 0.05:
            errors.append(f"scene {scene['key']}: start {scene['start']} "
                          f"!= expected {expect_start:.3f}")
        expect_start += scene["duration"]
        prev_end = None
        for cue in scene["cues"]:
            where = f"{scene['key']}[{cue['index']}]"
            if cue["end"] <= cue["start"]:
                errors.append(f"{where}: end <= start")
            if cue["start"] < 0 or cue["end"] > scene["duration"] + 0.001:
                errors.append(f"{where}: cue outside its scene")
            if prev_end is not None and cue["start"] < prev_end:
                errors.append(f"{where}: cues overlap or are unordered")
            prev_end = cue["end"]

            words = cue.get("words") or []
            if words:
                if abs(words[0]["start"] - cue["start"]) > 0.001 or \
                        abs(words[-1]["end"] - cue["end"]) > 0.001:
                    errors.append(f"{where}: words do not tile the cue")
                for a, b in zip(words, words[1:]):
                    if abs(a["end"] - b["start"]) > 0.001:
                        errors.append(f"{where}: gap between words "
                                      f"{a['text']!r} and {b['text']!r}")

            dur = cue["end"] - cue["start"]
            cps = len(cue["caption"]) / dur if dur > 0 else float("inf")
            if cps > MAX_CPS:
                warnings.append(f"{where}: {cps:.1f} CPS > {MAX_CPS:.0f} max "
                                f"(split the line or shorten it, CORE.md 3.5)")
            elif cps > TARGET_CPS:
                warnings.append(f"{where}: {cps:.1f} CPS above "
                                f"{TARGET_CPS:.0f} target")
            if dur < MIN_CUE_S:
                warnings.append(f"{where}: cue duration {dur:.2f}s < "
                                f"{MIN_CUE_S}s minimum")
            lines = textwrap.wrap(cue["caption"], width=MAX_LINE_CHARS)
            if len(lines) > MAX_LINES:
                warnings.append(f"{where}: caption needs {len(lines)} lines "
                                f"at {MAX_LINE_CHARS} chars (max {MAX_LINES})")
            global_start = scene["start"] + cue["start"]
            if prev_cue_end_global is not None and \
                    global_start - prev_cue_end_global < MIN_GAP_S:
                warnings.append(f"{where}: gap before cue < {MIN_GAP_S}s")
            prev_cue_end_global = scene["start"] + cue["end"]
    return errors, warnings


# --------------------------------------------------------------------------
# Loudness: ffmpeg loudnorm measure + linear gain (CORE.md 3.4)
# --------------------------------------------------------------------------

def parse_loudnorm_json(stderr: str) -> dict:
    """Extract the loudnorm JSON block ffmpeg prints to stderr."""
    start = stderr.rfind("{")
    # Walk back to the opening brace of the final JSON object.
    depth = 0
    for i in range(len(stderr) - 1, -1, -1):
        if stderr[i] == "}":
            depth += 1
        elif stderr[i] == "{":
            depth -= 1
            if depth == 0:
                start = i
                break
    try:
        data = json.loads(stderr[start:stderr.rfind("}") + 1])
    except (ValueError, IndexError) as exc:
        raise RuntimeError(f"could not parse loudnorm output:\n{stderr[-2000:]}") from exc
    out = {}
    for k, v in data.items():
        try:
            out[k] = float(v)      # "-inf" parses too; caller checks finite
        except (TypeError, ValueError):
            out[k] = v             # e.g. normalization_type: "dynamic"
    return out


def measure_loudness(path: Path) -> dict:
    """ffmpeg loudnorm measure pass. Returns input_i (LUFS), input_tp
    (dBTP), input_lra, input_thresh, target_offset."""
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path),
         "-af", "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg loudnorm failed on {path}:\n"
                           f"{proc.stderr[-2000:]}")
    return parse_loudnorm_json(proc.stderr)


def linear_gain_db(measured: dict,
                   target_lufs: float = LOUDNESS_TARGET_LUFS,
                   true_peak_cap: float = TRUE_PEAK_CAP_DBTP) -> float:
    """Gain that hits the LUFS target without breaching the peak cap.
    Linear only: if the cap binds, the result lands below target rather
    than being compressed (CORE.md 3.4)."""
    if not math.isfinite(measured["input_i"]):
        raise RuntimeError("integrated loudness is -inf (silence?); "
                           "cannot compute a linear gain")
    gain = target_lufs - measured["input_i"]
    if math.isfinite(measured["input_tp"]):
        gain = min(gain, true_peak_cap - measured["input_tp"])
    return gain


def apply_gain_db(src: Path, dst: Path, gain_db: float) -> None:
    proc = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-i", str(src),
         "-af", f"volume={gain_db:.3f}dB", str(dst)],
        capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg gain failed:\n{proc.stderr[-2000:]}")


def normalize_file(path: Path) -> dict:
    """Measure, apply linear gain in place, re-measure. Returns a report."""
    before = measure_loudness(path)
    gain = linear_gain_db(before)
    tmp = path.with_suffix(".norm.wav")
    apply_gain_db(path, tmp, gain)
    tmp.replace(path)
    after = measure_loudness(path)
    return {"before": before, "gain_db": gain, "after": after}


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def cmd_build(args) -> int:
    script = Path(args.script)
    scenes, voices, poses = load_script(script)
    backend = pick_backend(args.mode, Path(args.model).expanduser(),
                           Path(args.voices_bin).expanduser(), args.speed)
    pacing = PROFILES[args.profile]
    timeline, master, per_scene = build(scenes, voices, poses, backend, pacing)

    errors, warnings = check_timeline(timeline)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        return 1

    out = Path(args.out_dir)
    (out / "audio").mkdir(parents=True, exist_ok=True)
    write_wav(out / "audio" / "voice.wav", master)
    if args.scene_wavs:
        for key, samples in per_scene.items():
            write_wav(out / "audio" / f"{key}.wav", samples)
    (out / "timeline.json").write_text(
        json.dumps(timeline, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")
    (out / args.srt_name).write_text(srt_text(timeline), encoding="utf-8")
    (out / "audio" / "BUILD-MODE.txt").write_text(
        f"mode: {backend.mode}\n"
        + ("ESTIMATED MODE: no TTS was performed. voice.wav contains a "
           "quiet 440 Hz test sine where speech would be, and all timings "
           "are estimates. Rebuild with --mode kokoro before shipping.\n"
           if backend.mode == "estimated" else
           "Real Kokoro TTS synthesis.\n"),
        encoding="utf-8")

    if args.normalize:
        if backend.mode == "estimated":
            print("warning: --normalize skipped in estimated mode "
                  "(never gain a test sine to -16 LUFS)", file=sys.stderr)
        else:
            report = normalize_file(out / "audio" / "voice.wav")
            if args.scene_wavs:
                # Same shared gain for every scene WAV (Manim muxes those,
                # not the master); measuring per scene would drift levels.
                for key in per_scene:
                    scene_wav = out / "audio" / f"{key}.wav"
                    tmp = scene_wav.with_suffix(".norm.wav")
                    apply_gain_db(scene_wav, tmp, report["gain_db"])
                    tmp.replace(scene_wav)
            print(f"loudness: {report['before']['input_i']:.2f} LUFS "
                  f"-> gain {report['gain_db']:+.2f} dB -> "
                  f"{report['after']['input_i']:.2f} LUFS, "
                  f"TP {report['after']['input_tp']:.2f} dBTP "
                  f"(re-measure on the final mux, CORE.md 3.4)")

    n_cues = sum(len(s["cues"]) for s in timeline["scenes"])
    print(f"mode={backend.mode} profile={args.profile} "
          f"scenes={len(timeline['scenes'])} cues={n_cues} "
          f"duration={timeline['duration']:.3f}s")
    print(f"wrote {out / 'audio' / 'voice.wav'}, {out / 'timeline.json'}, "
          f"{out / args.srt_name}")
    if backend.mode == "estimated":
        print("ESTIMATED BUILD: no TTS happened; do not ship.", file=sys.stderr)
    return 0


def cmd_loudness(args) -> int:
    src = Path(args.input)
    measured = measure_loudness(src)
    gain = linear_gain_db(measured)
    print(f"{src}: {measured['input_i']:.2f} LUFS integrated, "
          f"{measured['input_tp']:.2f} dBTP true peak")
    print(f"linear gain to {LOUDNESS_TARGET_LUFS:.0f} LUFS "
          f"(cap {TRUE_PEAK_CAP_DBTP:.1f} dBTP): {gain:+.2f} dB")
    if args.output:
        apply_gain_db(src, Path(args.output), gain)
        after = measure_loudness(Path(args.output))
        print(f"wrote {args.output}: {after['input_i']:.2f} LUFS, "
              f"{after['input_tp']:.2f} dBTP")
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # Manual dispatch: argparse subparsers cannot coexist with the bare
    # `audio_builder.py script.py ...` build invocation.
    if argv[:1] == ["loudness"]:
        loud = argparse.ArgumentParser(
            prog="audio_builder.py loudness",
            description="Measure loudnorm; optionally write a "
                        "gain-adjusted copy (-16 LUFS, -1 dBTP cap).")
        loud.add_argument("input")
        loud.add_argument("output", nargs="?")
        try:
            return cmd_loudness(loud.parse_args(argv[1:]))
        except (ValueError, RuntimeError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1

    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        epilog="Subcommand: audio_builder.py loudness in.wav [out.wav]")
    parser.add_argument("script", help="path to script.py")
    parser.add_argument("--out-dir", default="build")
    parser.add_argument("--profile", choices=sorted(PROFILES),
                        default="landscape")
    parser.add_argument("--mode", choices=["auto", "kokoro", "estimated"],
                        default="auto")
    parser.add_argument("--model", default="~/voices/kokoro-v1.0.onnx")
    parser.add_argument("--voices-bin", default="~/voices/voices-v1.0.bin")
    parser.add_argument("--speed", type=float, default=KOKORO_SPEED)
    parser.add_argument("--srt-name", default="captions.srt")
    parser.add_argument("--scene-wavs", action="store_true",
                        help="also write audio/<scene-key>.wav (ManimGL)")
    parser.add_argument("--normalize", action="store_true",
                        help="linear-gain voice.wav to -16 LUFS / -1 dBTP "
                             "(kokoro mode only; re-measure final mux)")

    args = parser.parse_args(argv)
    try:
        return cmd_build(args)
    except (ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
