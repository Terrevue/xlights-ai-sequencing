#!/usr/bin/env python3
"""Stem mirror: split a song into stems and make one prop mimic each stem.

The simplest possible faithful mapping — no musical interpretation:

  1. Demucs 4-stem separation (vocals / drums / bass / other), cached in
     output/<stem>/stems/htdemucs/<stem>/.
  2. Each part's loudness envelope is measured on xLights' own 25 ms frame
     grid (so every hit lands on the right frame), converted to a perceptual
     0-1 level, given a natural release per part (drums snap, vocals follow,
     pads swell), and simplified into straight-line ramps.
  3. Each ramp becomes an "On" effect (start % -> end % brightness) on that
     part's prop, so the prop's brightness *is* the stem.

Default parts (edit PARTS below):
    Vocals          vocals.wav          -> Tree             (the lead)
    Beat            drums.wav           -> Floodlights
    Instrumentation bass.wav+other.wav  -> House Outlines

Run:
    .venv311/bin/python stems.py "../christmas/sequences/Audio/Song.mp3"
Writes output/<stem>/<stem> - stems.xsq (+ Beats / Bars / Vocal hits timing tracks).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

import numpy as np

import analyze_song
import xsq_timing
from xsq_timing import TimingTrack
from xsq_writer import SequenceBuilder

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
SR, HOP = 24000, 600            # 600 samples @ 24 kHz = exactly one 25 ms xLights frame
FRAME = HOP / SR

PARTS = [
    # name,            stems,               prop,             colour,    release (s), range dB, gamma, peak
    # vocals are the lead: the tree gets full brightness, the others are capped below it
    ("Vocals",          ["vocals"],          "Tree",           "#FFFFFF", 0.15, 30, 1.3, 1.00),
    ("Beat",            ["drums"],           "Floodlights",    "#0030FF", 0.06, 30, 1.6, 0.80),
    ("Instrumentation", ["bass", "other"],   "House Outlines", "#7000FF", 0.30, 30, 1.2, 0.60),
]


def separate(audio: str, out_dir: str) -> str:
    stem = os.path.splitext(os.path.basename(audio))[0]
    d = os.path.join(out_dir, "stems", "htdemucs", stem)
    if not all(os.path.isfile(os.path.join(d, f"{s}.wav")) for s in ("vocals", "drums", "bass", "other")):
        print("Separating stems with Demucs (htdemucs, 4 stems)...")
        dev = ["-d", "mps"] if sys.platform == "darwin" else []
        subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs", *dev,
                        "-o", os.path.join(out_dir, "stems"), audio], check=True)
    return d


def envelope(stem_dir: str, stems: list[str], release: float, range_db: float, gamma: float) -> np.ndarray:
    """Perceptual 0-1 level per 25 ms frame, frame k covering [k*25ms, (k+1)*25ms)."""
    import librosa
    parts = [librosa.load(os.path.join(stem_dir, f"{s}.wav"), sr=SR, mono=True)[0] for s in stems]
    m = min(len(p) for p in parts)
    y = np.sum([p[:m] for p in parts], axis=0)
    n = len(y) // HOP
    # peak-ish loudness inside each frame (RMS over the frame itself, no look-ahead)
    fr = y[:n * HOP].reshape(n, HOP)
    rms = np.sqrt((fr ** 2).mean(axis=1))
    db = 20 * np.log10(np.maximum(rms, 1e-7))
    ref = np.percentile(db[db > db.max() - 60], 99)
    lvl = np.clip((db - (ref - range_db)) / range_db, 0, 1) ** gamma
    # instant attack, exponential release
    k = np.exp(-FRAME / release)
    out = np.empty_like(lvl)
    prev = 0.0
    for i, v in enumerate(lvl):
        prev = v if v > prev else prev * k
        out[i] = prev
    out[out < 0.04] = 0
    return out


def simplify(env: np.ndarray, tol: float = 0.05) -> list[int]:
    """Ramer-Douglas-Peucker on (frame, level); returns kept frame indices."""
    keep = np.zeros(len(env), bool)
    keep[0] = keep[-1] = True
    # always keep onsets (a jump up) and the frames just before them, so hits stay sharp
    jump = np.diff(env, prepend=0) > 0.12
    keep |= jump
    keep[np.flatnonzero(jump) - 1] = True
    stack = []
    idx = np.flatnonzero(keep)
    for a, b in zip(idx[:-1], idx[1:]):
        stack.append((a, b))
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        seg = env[a:b + 1]
        line = np.linspace(env[a], env[b], b - a + 1)
        i = int(np.argmax(np.abs(seg - line)))
        if abs(seg[i] - line[i]) > tol:
            keep[a + i] = True
            stack += [(a, a + i), (a + i, b)]
    return [int(i) for i in np.flatnonzero(keep)]


def mirror(sb: SequenceBuilder, prop: str, colour: str, env: np.ndarray, peak: float = 1.0) -> int:
    pts = simplify(env)
    pal = f"C_BUTTON_Palette1={colour},C_CHECKBOX_Palette1=1"
    n = 0
    for a, b in zip(pts[:-1], pts[1:]):
        v0, v1 = env[a], env[b]
        if max(v0, v1) < 0.04:
            continue
        # a jump up happens AT frame b: hold the previous level until then
        if v1 - v0 > 0.12:
            v1_eff = v0
        else:
            v1_eff = v1
        if max(v0, v1_eff) < 0.04:
            continue
        if v0 < 0.04 and b - a > 8:       # rising out of darkness: start at the hit
            a, v0 = b - 1, 0.0
        s = (f"E_TEXTCTRL_Eff_On_End={int(round(v1_eff * peak * 100))},"
             f"E_TEXTCTRL_Eff_On_Start={int(round(v0 * peak * 100))}")
        if sb.add_effect(prop, 0, "On", s, pal, a * FRAME * 1000, b * FRAME * 1000):
            n += 1
    return n


def onsets(stem_dir: str, stem: str) -> list[float]:
    import librosa
    y, sr = librosa.load(os.path.join(stem_dir, f"{stem}.wav"), sr=SR, mono=True)
    o = librosa.onset.onset_detect(y=y, sr=sr, hop_length=HOP, units="time", backtrack=True)
    return [float(x) for x in o]


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("audio")
    ap.add_argument("--out-dir", default=None)
    a = ap.parse_args()
    stem = os.path.splitext(os.path.basename(a.audio))[0]
    out_dir = a.out_dir or os.path.join(CODE_DIR, "output", stem)
    os.makedirs(out_dir, exist_ok=True)
    sd = separate(a.audio, out_dir)

    sb = SequenceBuilder()
    duration = 0.0
    for name, stems, prop, colour, rel, rng, gam, peak in PARTS:
        env = envelope(sd, stems, rel, rng, gam)
        duration = len(env) * FRAME
        n = mirror(sb, prop, colour, env, peak)
        active = (env > 0.04).mean()
        print(f"  {name:16s} {'+'.join(stems):12s} -> {prop:15s} {n:5d} ramps, active {active:4.0%}, peak {peak:.0%}")

    # timing tracks for editing / checking
    dp = os.path.join(out_dir, f"{stem}.dynamics.json")
    if os.path.isfile(dp):
        d = json.load(open(dp))
        sb.add_timing_track(TimingTrack("Beats", xsq_timing.marks_from_times(d["beats"], duration)))
        sb.add_timing_track(TimingTrack("Bars", xsq_timing.marks_from_times(
            d["bars"], duration, [str(i + 1) for i in range(len(d["bars"]))])))
    vo = onsets(sd, "vocals")
    sb.add_timing_track(TimingTrack("Vocal hits", xsq_timing.marks_from_times(vo, duration), active=True))
    song, artist, album = analyze_song.read_tags(a.audio)
    xp = os.path.join(out_dir, f"{stem} - stems.xsq")
    sb.write(xp, os.path.abspath(a.audio), duration, song=song, artist=artist, album=album)
    print(f"{len(vo)} vocal hits marked; xsq -> {xp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
