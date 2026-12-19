#!/usr/bin/env python3
"""Step 5 test: storyboard SCENES -> audio_builder (estimated mode) ->
schema-1.0.0 timeline.json + SRT + voice.wav, invariants, adapters.

Target path in repo: tests/test_step5_timeline.py
Run:  python3 tests/test_step5_timeline.py [--keep-output DIR]
Schema: $TIMELINE_SCHEMA, else shared/timeline.schema.json next to the
repo root, else ../tree/shared/timeline.schema.json (staging layout).

Estimated mode is deliberate: this test must pass on a machine with no
Kokoro model. It also asserts the build is *labelled* estimated, that
--mode kokoro fails loudly instead of falling back, and that the
loudness helper round-trips a real ffmpeg loudnorm measurement.
Exit code 0 = all checks passed.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILURES: list[str] = []
CHECKS = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global CHECKS
    CHECKS += 1
    status = "PASS" if cond else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
    if not cond:
        FAILURES.append(name)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


STORYBOARD = '''
SCENES = [
    ("intro", "The problem", [
        ("narrator", "Message queues look simple at first glance.", None),
        ("narrator", "SQLite stores the backlog on disk.",
         "sequel light stores the backlog on disk."),
    ]),
    ("turn", "The turn", [
        ("Mira", "It just worked, until the disk filled up.", None),
        ("narrator", "Then every producer blocked at once.", None),
    ]),
    ("payoff", "The payoff", [
        ("narrator", "Bounded queues turn silent failure into backpressure.", None),
    ]),
]
VOICES = {"narrator": "af_heart", "Mira": "bf_emma"}
POSES = {("intro", 0): "neutral", ("turn", 0): "surprised",
         ("payoff", 0): "point"}
'''


def find_schema() -> Path:
    env = os.environ.get("TIMELINE_SCHEMA")
    candidates = [Path(env)] if env else []
    candidates += [ROOT / "shared" / "timeline.schema.json",
                   ROOT.parent / "tree" / "shared" / "timeline.schema.json"]
    for c in candidates:
        if c.exists():
            return c
    raise SystemExit(f"timeline.schema.json not found in {candidates}")


def run_builder(script: Path, out: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ROOT / "tools" / "audio_builder.py"),
         str(script), "--out-dir", str(out), *extra],
        capture_output=True, text=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep-output", type=Path,
                    help="directory to keep generated artifacts in")
    args = ap.parse_args()

    builder = load_module("audio_builder", ROOT / "tools" / "audio_builder.py")
    schema_path = find_schema()
    print(f"schema: {schema_path}")
    print(f"builder: {ROOT / 'tools' / 'audio_builder.py'}")

    work = (args.keep_output or Path(tempfile.mkdtemp(prefix="step5-"))).resolve()
    work.mkdir(parents=True, exist_ok=True)
    script = work / "script.py"
    script.write_text(STORYBOARD, encoding="utf-8")

    # ---- build, landscape profile, estimated mode, per-scene WAVs ----
    out = work / "build-landscape"
    proc = run_builder(script, out, "--mode", "estimated",
                       "--profile", "landscape", "--scene-wavs")
    print(proc.stdout.strip())
    if proc.stderr.strip():
        print("builder stderr:", proc.stderr.strip())
    check("builder exits 0 in estimated mode", proc.returncode == 0)
    check("builder warns estimated build must not ship",
          "ESTIMATED BUILD" in proc.stderr)

    timeline = json.loads((out / "timeline.json").read_text())
    check("schema_version is 1.0.0", timeline["schema_version"] == "1.0.0")
    check("x_audio_mode labels the build estimated (no fake TTS)",
          timeline.get("x_audio_mode") == "estimated"
          and "no TTS" in timeline.get("x_audio_warning", ""))
    check("BUILD-MODE.txt labels the build estimated",
          "ESTIMATED MODE" in (out / "audio" / "BUILD-MODE.txt").read_text())
    check("voices carried through incl. character voice",
          timeline["voices"] == {"narrator": "af_heart", "Mira": "bf_emma"})
    check("tts override recorded, caption untouched",
          timeline["scenes"][0]["cues"][1]["tts"].startswith("sequel light")
          and timeline["scenes"][0]["cues"][1]["caption"].startswith("SQLite"))
    check("pose carried through for editorial",
          timeline["scenes"][1]["cues"][0].get("pose") == "surprised")

    # ---- JSON Schema validation against the tree's schema ----
    import jsonschema
    schema = json.loads(schema_path.read_text())
    validator = jsonschema.Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(timeline), key=lambda e: e.path)
    check("timeline validates against shared/timeline.schema.json",
          not errors, "; ".join(e.message for e in errors) or "0 errors")

    # ---- CORE 3.3 invariants ----
    errors, warnings = builder.check_timeline(timeline)
    check("builder invariant check: no errors", not errors, "; ".join(errors))
    total = sum(s["duration"] for s in timeline["scenes"])
    check("scene durations sum to duration within 0.05s",
          abs(total - timeline["duration"]) <= 0.05,
          f"sum={total:.3f} duration={timeline['duration']:.3f}")
    ordered = all(
        c["end"] > c["start"] and 0 <= c["start"]
        and c["end"] <= s["duration"] + 0.001
        and (i == 0 or c["start"] >= s["cues"][i - 1]["end"])
        for s in timeline["scenes"] for i, c in enumerate(s["cues"]))
    check("cues ordered, non-overlapping, in-scene, end>start", ordered)
    tiles = all(
        c["words"][0]["start"] == c["start"]
        and c["words"][-1]["end"] == c["end"]
        and all(a["end"] == b["start"]
                for a, b in zip(c["words"], c["words"][1:]))
        and all(w["estimated"] is True for w in c["words"])
        for s in timeline["scenes"] for c in s["cues"])
    check("words tile each cue exactly, all estimated:true", tiles)
    first = timeline["scenes"][0]
    check("landscape pacing: lead 0.5s, gap 0.35s",
          first["cues"][0]["start"] == 0.5
          and abs(first["cues"][1]["start"] - first["cues"][0]["end"]
                  - 0.35) < 0.002,
          f"cue0 {first['cues'][0]['start']}..{first['cues'][0]['end']}, "
          f"cue1 starts {first['cues'][1]['start']}")
    tail = first["duration"] - first["cues"][-1]["end"]
    check("landscape pacing: tail 0.95s", abs(tail - 0.95) < 0.002,
          f"tail={tail:.3f}")

    # ---- WAV: duration, sine-in-cue vs silence-in-gap, scene slices ----
    with wave.open(str(out / "audio" / "voice.wav")) as wav:
        frames, rate = wav.getnframes(), wav.getframerate()
        raw = wav.readframes(frames)
    check("voice.wav is 24 kHz and matches timeline duration",
          rate == 24000 and abs(frames / rate - timeline["duration"]) < 0.01,
          f"{frames / rate:.3f}s vs {timeline['duration']:.3f}s")
    import array as _array
    pcm = _array.array("h")
    pcm.frombytes(raw)

    def rms(t0: float, t1: float) -> float:
        seg = pcm[int(t0 * rate):int(t1 * rate)]
        return math.sqrt(sum(s * s for s in seg) / max(1, len(seg)))

    cue = first["cues"][0]
    check("estimated audio: sine present during cue, silence in lead-in",
          rms(cue["start"] + 0.05, cue["end"] - 0.05) > 100
          and rms(0.0, 0.4) == 0,
          f"cue RMS={rms(cue['start'] + 0.05, cue['end'] - 0.05):.0f}, "
          f"lead RMS={rms(0.0, 0.4):.0f} (int16 scale)")
    for scene in timeline["scenes"]:
        p = out / "audio" / f"{scene['key']}.wav"
        with wave.open(str(p)) as wav:
            dur = wav.getnframes() / wav.getframerate()
        check(f"per-scene WAV audio/{scene['key']}.wav matches scene",
              abs(dur - scene["duration"]) < 0.01, f"{dur:.3f}s")

    # ---- SRT: structure, speaker prefix, CPS / line rules (CORE 3.5) ----
    srt = (out / "captions.srt").read_text()
    blocks = [b for b in srt.strip().split("\n\n") if b]
    pat = re.compile(r"^(\d+)\n(\d\d):(\d\d):(\d\d),(\d{3}) --> "
                     r"(\d\d):(\d\d):(\d\d),(\d{3})\n(.+)$", re.S)
    parsed, srt_ok, max_cps = [], True, 0.0
    for block in blocks:
        m = pat.match(block)
        if not m:
            srt_ok = False
            break
        g = m.groups()
        start = int(g[1]) * 3600 + int(g[2]) * 60 + int(g[3]) + int(g[4]) / 1000
        end = int(g[5]) * 3600 + int(g[6]) * 60 + int(g[7]) + int(g[8]) / 1000
        text = g[9].replace("\n", " ")
        lines = g[9].split("\n")
        max_cps = max(max_cps, len(text) / (end - start))
        srt_ok &= end > start and len(lines) <= 2 \
            and all(len(l) <= 42 for l in lines) and end - start >= 0.8
        parsed.append((start, end, text))
    check("SRT parses; <=42 chars/line, <=2 lines, min cue 0.8s", srt_ok,
          f"{len(blocks)} cues")
    check("SRT CPS <= 20 (CORE 3.5)", max_cps <= 20, f"max CPS={max_cps:.2f}")
    gaps = [b[0] - a[1] for a, b in zip(parsed, parsed[1:])]
    check("SRT cue gaps >= 80ms", all(g >= 0.08 for g in gaps),
          f"min gap={min(gaps):.3f}s")
    check("SRT speaker prefix for character, none for narrator",
          any(t.startswith("Mira: ") for _, _, t in parsed)
          and not any(t.startswith("narrator:") for _, _, t in parsed))
    flat = [(s["start"] + c["start"], s["start"] + c["end"])
            for s in timeline["scenes"] for c in s["cues"]]
    check("SRT times match timeline cue times",
          len(parsed) == len(flat) and all(
              abs(p[0] - f[0]) < 0.002 and abs(p[1] - f[1]) < 0.002
              for p, f in zip(parsed, flat)))
    check("no caption warnings for this storyboard", not warnings,
          "; ".join(warnings) or "none")

    # ---- vertical profile pacing ----
    out_v = work / "build-vertical"
    proc_v = run_builder(script, out_v, "--mode", "estimated",
                         "--profile", "vertical")
    tv = json.loads((out_v / "timeline.json").read_text())
    s0 = tv["scenes"][0]
    check("vertical pacing: lead 0.3s, gap 0.25s, tail 0.6s",
          proc_v.returncode == 0 and s0["cues"][0]["start"] == 0.3
          and abs(s0["cues"][1]["start"] - s0["cues"][0]["end"] - 0.25) < 0.002
          and abs(s0["duration"] - s0["cues"][-1]["end"] - 0.6) < 0.002)
    check("vertical build also schema-valid",
          not list(validator.iter_errors(tv)))

    # ---- failure modes must be loud, never silent fallbacks ----
    out_k = work / "build-kokoro-should-fail"
    proc_k = run_builder(script, out_k, "--mode", "kokoro")
    kokoro_present = importlib.util.find_spec("kokoro_onnx") is not None \
        and (Path.home() / "voices" / "kokoro-v1.0.onnx").exists()
    if kokoro_present:
        check("--mode kokoro succeeds when Kokoro is installed",
              proc_k.returncode == 0)
    else:
        check("--mode kokoro fails loudly when Kokoro/model absent",
              proc_k.returncode != 0 and "kokoro" in proc_k.stderr.lower()
              and not (out_k / "timeline.json").exists(),
              proc_k.stderr.strip().splitlines()[-1] if proc_k.stderr else "")

    bad = work / "script-old-format.py"
    bad.write_text('SCENES = [("intro", "X", [("Old two tuple line.", None)])]\n')
    proc_b = run_builder(bad, work / "build-bad", "--mode", "estimated")
    check("retired 2-tuple SCENES rejected with explanation",
          proc_b.returncode != 0 and "2-tuple" in proc_b.stderr)

    # ---- loudness helpers: parse, gain maths, real ffmpeg round-trip ----
    sample = ('[Parsed_loudnorm_0 @ 0x0] \n{\n\t"input_i" : "-23.50",\n'
              '\t"input_tp" : "-0.40",\n\t"input_lra" : "4.00",\n'
              '\t"input_thresh" : "-34.00",\n\t"target_offset" : "0.10"\n}\n')
    measured = builder.parse_loudnorm_json(sample)
    check("loudnorm JSON parsed from ffmpeg stderr",
          measured["input_i"] == -23.5 and measured["input_tp"] == -0.4)
    check("linear gain capped by true-peak ceiling",
          abs(builder.linear_gain_db(measured) - (-0.6)) < 1e-9,
          "want +7.5dB for -16 LUFS, capped to -0.6dB by -1dBTP")
    check("linear gain uncapped when peak allows",
          abs(builder.linear_gain_db(
              {"input_i": -23.5, "input_tp": -12.0}) - 7.5) < 1e-9)
    if shutil.which("ffmpeg"):
        gained = work / "voice-gained.wav"
        proc_l = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "audio_builder.py"),
             "loudness", str(out / "audio" / "voice.wav"), str(gained)],
            capture_output=True, text=True)
        print(proc_l.stdout.strip())
        after = builder.measure_loudness(gained)
        check("ffmpeg loudnorm round-trip lands at -16 LUFS +-1, TP <= -1",
              proc_l.returncode == 0
              and abs(after["input_i"] - (-16.0)) <= 1.0
              and after["input_tp"] <= -1.0,
              f"after: {after['input_i']:.2f} LUFS, "
              f"{after['input_tp']:.2f} dBTP")
    else:
        check("ffmpeg available for loudness round-trip", False, "not found")

    # ---- Python adapters against the generated timeline ----
    loader = load_module(
        "timeline_loader",
        ROOT / "explainer-video" / "examples" / "smoke" / "timeline_loader.py")
    scenes = loader.load_timeline(out / "timeline.json")
    check("pycairo adapter: cue_starts/duration match timeline",
          scenes["intro"].cue_starts
          == [c["start"] for c in timeline["scenes"][0]["cues"]]
          and scenes["intro"].duration == timeline["scenes"][0]["duration"])
    check("pycairo adapter: p() ease-out bounds and midpoint",
          loader.p(0.0, 0.5) == 0.0 and loader.p(0.95, 0.5) == 1.0
          and abs(loader.p(0.725, 0.5) - 0.875) < 1e-9)
    check("pycairo adapter: cue_at inside cue / in gap",
          scenes["intro"].cue_at(cue["start"] + 0.1) == 0
          and scenes["intro"].cue_at(0.1) is None)

    cue_scene = load_module(
        "cue_scene",
        ROOT / "manim-video" / "examples" / "smoke" / "cue_scene.py")
    timing = cue_scene.load_scene_timing("turn", out / "timeline.json")
    check("Manim adapter: load_scene_timing returns schema scene",
          timing["key"] == "turn" and len(timing["cues"]) == 2)

    class FakeCueScene(cue_scene.CueScene):
        """CueScene logic with ManimGL's Scene surface faked."""
        key = "intro"
        timeline_path = out / "timeline.json"
        audio_dir = out / "audio"

        def __init__(self):
            self.time = 0.0
            self.sounds, self.waits = [], []

        def add_sound(self, path, **kw):
            self.sounds.append(path)

        def wait(self, dur):
            self.waits.append(dur)
            self.time += dur

    fake = FakeCueScene()
    fake.setup()
    fake.at(0)
    fake.at(1)
    window = fake.cue_window(1)
    fake.finish()
    check("Manim CueScene: at()/finish() land on cue starts and total",
          fake.sounds and fake.sounds[0].endswith("audio/intro.wav")
          and abs(fake.time - fake.total) < 1e-9 and window > 0,
          f"waits={[round(w, 3) for w in fake.waits]}, "
          f"total={fake.total:.3f}, window(1)={window:.3f}")

    # ---- TypeScript adapters executed under Node (type stripping) ----
    node = shutil.which("node")
    check("node available for TS adapter tests", node is not None)
    if node:
        # cues.ts imports @motion-canvas/core + ./timeline.json in a real
        # build; stub both with the generated timeline to execute the
        # actual adapter logic here.
        cues_src = (ROOT / "motion-canvas-video" / "examples" / "smoke"
                    / "src" / "cues.ts").read_text()
        cues_src = cues_src.replace(
            "import {waitFor} from '@motion-canvas/core';",
            "function* waitFor(s: number) { (globalThis as any).__waits"
            ".push(s); yield s; }")
        cues_src = cues_src.replace(
            "import T from './timeline.json';",
            f"const T = {json.dumps(timeline)};")
        cues_test = work / "cues-under-test.ts"
        cues_test.write_text(cues_src)
        driver = work / "ts-driver.mjs"
        remotion = (ROOT / "editorial-explainer-short" / "examples"
                    / "smoke" / "src" / "timeline.ts")
        driver.write_text(f"""
import {{readFileSync}} from 'node:fs';
const timeline = JSON.parse(readFileSync({str(out / 'timeline.json')!r}, 'utf8'));
globalThis.__waits = [];
const mc = await import({str(cues_test)!r});
const c = mc.cues('intro');
const gen = (function* () {{
  yield* c.at(0);
  yield* c.run(0.8, (function* () {{ yield 0.8; }})());
  yield* c.at(1);
  yield* c.finish();
}})();
for (const _ of gen) {{}}
const mcResult = {{spent: c.spent(), duration: c.duration,
  starts: c.starts, waits: globalThis.__waits, window0: mc.cues('intro').window(0)}};

const rem = await import({str(remotion)!r});
rem.assertTimeline(timeline);
const chunks = rem.captionChunks(timeline, new Set(['backpressure']));
const spans = rem.poseSpans(timeline);
const remResult = {{
  durationInFrames: rem.durationInFrames(timeline),
  expectedFrames: Math.round(timeline.duration * 30),
  flat: rem.flatCues(timeline).map(f => [f.sceneKey, f.startFrame]),
  chunkSizes: chunks.map(ch => ch.words.length),
  hinge: chunks.flatMap(ch => ch.words).filter(w => w.hinge).map(w => w.text),
  spans, poseMid: rem.poseAtFrame(spans, spans[1].fromFrame + 1),
  sequences: rem.sceneSequences(timeline),
}};
console.log(JSON.stringify({{mcResult, remResult}}));
""")
        proc_n = subprocess.run([node, str(driver)],
                                capture_output=True, text=True)
        if proc_n.returncode != 0:
            print(proc_n.stdout, proc_n.stderr)
        check("TS adapters execute under Node", proc_n.returncode == 0)
        if proc_n.returncode == 0:
            res = json.loads(proc_n.stdout.strip().splitlines()[-1])
            mc, rem = res["mcResult"], res["remResult"]
            check("Motion Canvas cues(): at/run/finish spend scene duration",
                  abs(mc["spent"] - mc["duration"]) < 1e-9
                  and mc["starts"] == scenes["intro"].cue_starts,
                  f"spent={mc['spent']:.3f} duration={mc['duration']:.3f} "
                  f"waits={[round(w, 3) for w in mc['waits']]}")
            check("Remotion: frames = round(seconds*30)",
                  rem["durationInFrames"] == rem["expectedFrames"],
                  f"{rem['durationInFrames']} frames for "
                  f"{timeline['duration']:.3f}s")
            check("Remotion: caption chunks are 3-6 words, no orphan",
                  all(3 <= n <= 6 for n in rem["chunkSizes"]),
                  f"chunk sizes={rem['chunkSizes']}")
            check("Remotion: hinge word flagged",
                  rem["hinge"] == ["backpressure."])
            check("Remotion: pose spans switch at cue starts",
                  [s["pose"] for s in rem["spans"]]
                  == ["neutral", "surprised", "point"]
                  and rem["poseMid"] == "surprised",
                  f"spans={rem['spans']}")

    print(f"\n{CHECKS - len(FAILURES)}/{CHECKS} checks passed; "
          f"artifacts in {work}")
    if FAILURES:
        print("FAILED:", ", ".join(FAILURES))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
