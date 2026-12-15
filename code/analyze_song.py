#!/usr/bin/env python3
"""Phase 1 of the xLights auto-sequencer: audio analysis.

Given any audio file, produce:
  1. A "musical score" JSON describing the song's structure — tempo, beats,
     bars, drum accents, an energy curve, and labeled sections
     (intro/verse/build/chorus/outro) with energy tiers.
  2. A timing-tracks-only .xsq (Beats / Bars / Accents / Sections) that can
     be opened in xLights to eyeball the analysis against the waveform.

Run from the code/ directory with its venv:
    .venv311/bin/python analyze_song.py "../christmas/sequences/Audio/Song.mp3"

Outputs land in code/output/<song stem>/ unless overridden.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

import xsq_timing
from xsq_timing import TimingTrack

HOP = 512  # librosa hop length used throughout


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------

def analyze(audio_path: str, section_target_sec: float = 20.0) -> dict:
    import librosa
    import scipy.ndimage

    y, sr = librosa.load(audio_path, sr=22050, mono=True)
    duration = float(len(y) / sr)

    # --- beats & tempo ---------------------------------------------------
    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP)
    tempo, beat_frames = librosa.beat.beat_track(
        onset_envelope=onset_env, sr=sr, hop_length=HOP)
    tempo = float(np.atleast_1d(tempo)[0])

    # Octave correction: trackers often lock onto half tempo on dance/pop
    # (e.g. 86 instead of 171 BPM). If doubling the tempo still lands beats
    # on strong onsets, prefer the doubled grid.
    if tempo < 100:
        tempo2, frames2 = librosa.beat.beat_track(
            onset_envelope=onset_env, sr=sr, hop_length=HOP,
            bpm=tempo * 2)
        strength = np.median(onset_env[np.clip(beat_frames, 0, len(onset_env) - 1)])
        strength2 = np.median(onset_env[np.clip(frames2, 0, len(onset_env) - 1)])
        if strength2 >= 0.7 * strength:
            tempo, beat_frames = float(np.atleast_1d(tempo2)[0]), frames2

    beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=HOP)
    # The tracker drops out where nothing is percussive (breakdowns, held
    # notes at the end); keep the grid continuous through those spots the
    # way xLights' own beat track does.
    beat_times = _fill_beat_gaps(beat_times, duration)
    beat_frames = librosa.time_to_frames(beat_times, sr=sr, hop_length=HOP)

    # Downbeat phase: assume 4/4 and pick the phase whose beats carry the
    # most onset energy. Good enough for bar lines; editable in xLights.
    strengths = onset_env[np.clip(beat_frames, 0, len(onset_env) - 1)]
    phase = int(np.argmax([strengths[p::4].mean() for p in range(4)])) if len(strengths) >= 8 else 0
    beat_labels = [str(((i - phase) % 4) + 1) for i in range(len(beat_times))]
    bar_times = beat_times[phase::4]

    # --- percussive accents (the "Flourishes"/drum-hit track) ------------
    y_perc = librosa.effects.percussive(y, margin=3.0)
    perc_env = librosa.onset.onset_strength(y=y_perc, sr=sr, hop_length=HOP)
    onset_frames = librosa.onset.onset_detect(
        onset_envelope=perc_env, sr=sr, hop_length=HOP)
    onset_strengths = perc_env[np.clip(onset_frames, 0, len(perc_env) - 1)]
    onset_times = librosa.frames_to_time(onset_frames, sr=sr, hop_length=HOP)
    accents = []
    if len(onset_times):
        threshold = float(np.percentile(onset_strengths, 75))
        last = -1.0
        for t, s in zip(onset_times, onset_strengths):
            if s >= threshold and t - last >= 0.35:  # min spacing
                accents.append(float(t))
                last = t

    # --- energy curve ----------------------------------------------------
    rms = librosa.feature.rms(y=y, hop_length=HOP)[0]
    # ~1 s smoothing so the curve tracks musical dynamics, not note attacks
    frames_per_sec = sr / HOP
    smooth = scipy.ndimage.uniform_filter1d(rms, size=max(3, int(frames_per_sec)))
    energy = smooth / (smooth.max() or 1.0)
    energy_times = librosa.frames_to_time(np.arange(len(energy)), sr=sr, hop_length=HOP)

    # --- structural segmentation -----------------------------------------
    sections = _segment(y, sr, beat_frames, bar_times,
                        energy, energy_times, duration, section_target_sec)

    # Downsample energy curve for the JSON (4 samples/sec)
    step = max(1, int(frames_per_sec / 4))
    energy_out = {
        "times": [round(float(t), 3) for t in energy_times[::step]],
        "values": [round(float(v), 4) for v in energy[::step]],
    }

    return {
        "source": os.path.abspath(audio_path),
        "duration_sec": round(duration, 3),
        "tempo_bpm": round(tempo, 1),
        "beats": [round(float(t), 3) for t in beat_times],
        "beat_labels": beat_labels,
        "bars": [round(float(t), 3) for t in bar_times],
        "onsets": [round(float(t), 3) for t in onset_times],
        "accents": [round(t, 3) for t in accents],
        "energy": energy_out,
        "sections": sections,
    }


def _fill_beat_gaps(beat_times: "np.ndarray", duration: float) -> "np.ndarray":
    """Interpolate through gaps in the detected beat grid and extend it to
    the end of the song at the local tempo."""
    if len(beat_times) < 8:
        return beat_times
    intervals = np.diff(beat_times)
    median_iv = float(np.median(intervals))

    filled = [float(beat_times[0])]
    for t in beat_times[1:]:
        gap = t - filled[-1]
        if gap > 1.6 * median_iv:
            n = int(round(gap / median_iv))
            step = gap / n
            filled.extend(filled[-1] + step * i for i in range(1, n))
        filled.append(float(t))

    # Extend to the end at the tempo of the last stretch of real beats
    tail_iv = float(np.median(intervals[-16:]))
    while filled[-1] + tail_iv < duration - tail_iv / 2:
        filled.append(filled[-1] + tail_iv)
    return np.array(filled)


def _segment(y, sr, beat_frames, bar_times,
             energy, energy_times, duration, target_sec) -> list[dict]:
    """Beat-synchronous MFCC+chroma agglomerative segmentation, then label
    sections by energy tier and shape."""
    import librosa

    n_beats = len(beat_frames)
    if n_beats < 16:
        # Not enough rhythmic structure to segment; one section.
        return [{"index": 0, "label": "SONG", "start": 0.0,
                 "end": round(duration, 3), "energy_mean": round(float(energy.mean()), 3),
                 "energy_tier": "mid", "rising": False}]

    mfcc = librosa.feature.mfcc(y=y, sr=sr, hop_length=HOP, n_mfcc=13)
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=HOP)
    sync_frames = np.unique(beat_frames)
    msync = librosa.util.sync(mfcc, sync_frames)
    csync = librosa.util.sync(chroma, sync_frames)

    def znorm(m):
        return (m - m.mean(axis=1, keepdims=True)) / (m.std(axis=1, keepdims=True) + 1e-9)

    features = np.vstack([znorm(msync), znorm(csync)])
    sync_times = librosa.frames_to_time(sync_frames, sr=sr, hop_length=HOP)
    k = int(np.clip(round(duration / target_sec), 4, 24))
    k = min(k, features.shape[1] - 1)
    bound_beats = librosa.segment.agglomerative(features, k)
    bound_times = [float(sync_times[min(b, len(sync_times) - 1)]) for b in bound_beats]

    # Snap boundaries to the nearest bar line, dedupe, bracket with 0/end
    snapped = []
    for t in bound_times:
        if len(bar_times):
            t = float(bar_times[np.argmin(np.abs(np.asarray(bar_times) - t))])
        if not snapped or t - snapped[-1] > 4.0:  # merge tiny fragments
            snapped.append(t)
    if not snapped or snapped[0] > 2.0:
        snapped.insert(0, 0.0)
    else:
        snapped[0] = 0.0
    bounds = snapped + [duration]

    # Per-section energy stats
    raw = []
    for i in range(len(bounds) - 1):
        start, end = bounds[i], bounds[i + 1]
        mask = (energy_times >= start) & (energy_times < end)
        seg = energy[mask] if mask.any() else np.array([float(energy.mean())])
        x = np.linspace(0.0, 1.0, len(seg))
        slope = float(np.polyfit(x, seg, 1)[0]) if len(seg) > 8 else 0.0
        raw.append({"start": start, "end": end,
                    "energy": float(seg.mean()), "slope": slope})

    # Energy tiers by terciles across sections
    means = np.array([s["energy"] for s in raw])
    lo, hi = np.percentile(means, [33, 66])

    def tier(e):
        return "low" if e <= lo else ("high" if e > hi else "mid")

    sections, counters = [], {}
    for i, s in enumerate(raw):
        t = tier(s["energy"])
        next_tier = tier(raw[i + 1]["energy"]) if i + 1 < len(raw) else t
        rising = s["slope"] > 0.15
        order = {"low": 0, "mid": 1, "high": 2}
        if rising and order[next_tier] > order[t]:
            name = "BUILD"
        elif t == "high":
            name = "CHORUS"
        elif t == "mid":
            name = "VERSE"
        elif i == 0:
            name = "INTRO"
        elif i == len(raw) - 1:
            name = "OUTRO"
        else:
            name = "BREAK"
        counters[name] = counters.get(name, 0) + 1
        label = name if name in ("INTRO", "OUTRO") else f"{name} {counters[name]}"
        sections.append({
            "index": i, "label": label,
            "start": round(s["start"], 3), "end": round(s["end"], 3),
            "energy_mean": round(s["energy"], 3),
            "energy_tier": t, "rising": rising,
        })
    return sections


# ---------------------------------------------------------------------------
# Outputs
# ---------------------------------------------------------------------------

def read_tags(audio_path: str) -> tuple[str, str, str]:
    try:
        from tinytag import TinyTag
        tag = TinyTag.get(audio_path)
        return tag.title or "", tag.artist or "", tag.album or ""
    except Exception:
        return "", "", ""


def score_to_xsq(score: dict, media_path: str) -> "xsq_timing.ET.ElementTree":
    duration = score["duration_sec"]
    tracks = [
        TimingTrack("Beats", xsq_timing.marks_from_times(
            score["beats"], duration, score["beat_labels"])),
        TimingTrack("Bars", xsq_timing.marks_from_times(
            score["bars"], duration, [str(i + 1) for i in range(len(score["bars"]))])),
        TimingTrack("Accents", xsq_timing.marks_from_times(
            score["accents"], duration)),
        TimingTrack("Sections", xsq_timing.marks_from_spans(
            [(s["start"], s["end"], s["label"]) for s in score["sections"]],
            duration), active=True),
    ]
    song, artist, album = read_tags(media_path)
    return xsq_timing.build_xsq(os.path.abspath(media_path), duration, tracks,
                                song=song, artist=artist, album=album)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("audio", help="Path to an audio file (mp3/wav/...)")
    parser.add_argument("--out-dir", default=None,
                        help="Output directory (default: code/output/<stem>/)")
    parser.add_argument("--no-xsq", action="store_true",
                        help="Skip writing the timing .xsq")
    parser.add_argument("--section-target", type=float, default=20.0,
                        help="Target average section length in seconds")
    args = parser.parse_args()

    if not os.path.isfile(args.audio):
        print(f"error: no such file: {args.audio}", file=sys.stderr)
        return 1

    stem = os.path.splitext(os.path.basename(args.audio))[0]
    out_dir = args.out_dir or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                           "output", stem)
    os.makedirs(out_dir, exist_ok=True)

    print(f"Analyzing: {args.audio}")
    score = analyze(args.audio, section_target_sec=args.section_target)

    json_path = os.path.join(out_dir, f"{stem}.score.json")
    with open(json_path, "w") as f:
        json.dump(score, f, indent=2)
    print(f"  score  -> {json_path}")

    if not args.no_xsq:
        xsq_path = os.path.join(out_dir, f"{stem} - timing.xsq")
        xsq_timing.write_xsq(xsq_path, score_to_xsq(score, args.audio))
        print(f"  xsq    -> {xsq_path}")

    print(f"\n{score['tempo_bpm']:.0f} BPM, {score['duration_sec']:.0f}s, "
          f"{len(score['beats'])} beats, {len(score['bars'])} bars, "
          f"{len(score['accents'])} accents")
    for s in score["sections"]:
        bar = "#" * int(s["energy_mean"] * 30)
        rise = " ^" if s["rising"] else ""
        print(f"  {s['start']:7.1f}s  {s['label']:<10} [{s['energy_tier']:>4}]"
              f" {bar}{rise}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
