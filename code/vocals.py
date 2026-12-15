#!/usr/bin/env python3
"""Phase 4c: vocal analysis — the lead voice as a performer the lights follow.

  1. Separate the vocal stem with Demucs (htdemucs, two stems) — cached in
     output/<stem>/stems/.
  2. Track pitch with pYIN on the stem; keep only confidently pitched,
     audible frames (this rejects pad/synth bleed).
  3. Segment notes (onset, end, pitch, loudness, glide), group notes into
     phrases, and describe every phrase: register (low / mid / high),
     contour (rise / fall / arch / flat), longest sustain, note density,
     loudness, and its *kind*: SUSTAIN (held line), RUN (fast notes),
     CHOP (short rhythmic stabs), LINE (ordinary sung line).
  4. Find repeated phrases (same melodic shape) — the most frequent repeated
     shape in the mid register is the HOOK.
  5. Pick highlights: the highest notes, longest holds, loudest moments.

Run:
    .venv311/bin/python vocals.py "../christmas/sequences/Audio/Song.mp3"
Writes output/<stem>/<stem>.vocals.json and prints a phrase map.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

import numpy as np

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
SR, HOP = 16000, 320          # 20 ms frames
PHRASE_GAP = 0.40             # silence that ends a phrase (s)


def stem_path(audio: str, out_dir: str) -> str:
    stem = os.path.splitext(os.path.basename(audio))[0]
    p = os.path.join(out_dir, "stems", "htdemucs", stem, "vocals.wav")
    if not os.path.isfile(p):
        print("Separating vocals with Demucs...")
        subprocess.run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs",
                        "-o", os.path.join(out_dir, "stems"), audio], check=True)
    return p


def track_pitch(path: str, cache: str):
    import librosa
    if os.path.isfile(cache):
        z = np.load(cache)
        return z["t"], z["f0"], z["vprob"], z["rms"]
    y, sr = librosa.load(path, sr=SR, mono=True)
    f0, _, vprob = librosa.pyin(y, fmin=70, fmax=1100, sr=sr, frame_length=1280, hop_length=HOP)
    rms = librosa.feature.rms(y=y, frame_length=1280, hop_length=HOP)[0][:len(f0)]
    t = librosa.frames_to_time(np.arange(len(f0)), sr=sr, hop_length=HOP)
    np.savez(cache, t=t, f0=f0, vprob=vprob, rms=rms)
    return t, f0, vprob, rms


def segment_notes(t, f0, vprob, rms) -> list[dict]:
    import librosa
    from scipy.ndimage import median_filter
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    loud_ref = np.percentile(db[np.isfinite(f0)], 95) if np.isfinite(f0).any() else db.max()
    ok = np.isfinite(f0) & (vprob > 0.5) & (db > loud_ref - 30)
    midi = np.where(ok, librosa.hz_to_midi(np.where(np.isfinite(f0), f0, 1.0)), np.nan)
    sm = midi.copy()
    sm[ok] = median_filter(np.nan_to_num(midi), size=5)[ok]
    dt = float(t[1] - t[0])
    notes, i, n = [], 0, len(t)
    while i < n:
        if not ok[i]:
            i += 1; continue
        j, run = i, [sm[i]]
        while j + 1 < n:
            if not ok[j + 1]:
                # tolerate a 1-frame dropout inside a note
                if j + 2 < n and ok[j + 2] and abs(sm[j + 2] - np.median(run)) < 0.8:
                    j += 2; run.append(sm[j]); continue
                break
            if abs(sm[j + 1] - np.median(run[-8:])) > 0.8:   # pitch moved: new note
                if j + 3 < n and np.all(np.abs(sm[j + 1:j + 4] - sm[j + 1]) < 0.6):
                    break
            j += 1; run.append(sm[j])
        dur = (j - i + 1) * dt
        if dur >= 0.08:
            seg = sm[i:j + 1]
            seg = seg[np.isfinite(seg)]
            notes.append({"start": round(float(t[i]), 3), "end": round(float(t[j] + dt), 3),
                          "midi": round(float(np.median(seg)), 2),
                          "glide": round(float(seg[-min(5, len(seg)):].mean() - seg[:min(5, len(seg))].mean()), 2),
                          "db": round(float(db[i:j + 1].max() - loud_ref), 1)})
        i = j + 1
    # merge same-pitch fragments split by tiny gaps
    merged = []
    for nt in notes:
        if merged and nt["start"] - merged[-1]["end"] < 0.06 and abs(nt["midi"] - merged[-1]["midi"]) < 0.5:
            merged[-1]["end"] = nt["end"]; merged[-1]["db"] = max(merged[-1]["db"], nt["db"])
        else:
            merged.append(nt)
    return merged


def contour_of(ms: np.ndarray) -> str:
    if len(ms) < 2 or ms.max() - ms.min() < 1.5:
        return "flat"
    k = len(ms) // 3 or 1
    a, m, b = ms[:k].mean(), ms[k:-k].mean() if len(ms) > 2 * k else ms.mean(), ms[-k:].mean()
    if m > a + 1 and m > b + 1:
        return "arch"
    if m < a - 1 and m < b - 1:
        return "dip"
    return "rise" if b > a else "fall"


def build_phrases(notes: list[dict], low_hi: tuple[float, float]) -> list[dict]:
    phrases, cur = [], []
    for nt in notes:
        if cur and nt["start"] - cur[-1]["end"] > PHRASE_GAP:
            phrases.append(cur); cur = []
        cur.append(nt)
    if cur:
        phrases.append(cur)
    out = []
    lo, hi = low_hi
    for ph in phrases:
        ms = np.array([n["midi"] for n in ph]); durs = np.array([n["end"] - n["start"] for n in ph])
        start, end = ph[0]["start"], ph[-1]["end"]
        span = end - start
        if span < 0.25:
            continue
        med = float(np.median(np.repeat(ms, np.maximum(1, (durs * 50).astype(int)))))
        reg = "low" if med < lo else "high" if med > hi else "mid"
        density = len(ph) / span
        longest = float(durs.max())
        if longest >= 0.9 and longest / span > 0.45:
            kind = "SUSTAIN"
        elif density >= 4.5 and np.median(durs) < 0.18:
            kind = "CHOP" if ms.max() - ms.min() < 2.5 else "RUN"
        else:
            kind = "LINE"
        out.append({"start": round(start, 3), "end": round(end, 3), "n_notes": len(ph),
                    "median_midi": round(med, 2), "min_midi": round(float(ms.min()), 2),
                    "max_midi": round(float(ms.max()), 2), "register": reg, "contour": contour_of(ms),
                    "longest_note": round(longest, 2), "density": round(density, 2),
                    "peak_db": round(max(n["db"] for n in ph), 1), "kind": kind,
                    "notes": [[n["start"], n["end"], n["midi"]] for n in ph]})
    return out


def shape(ph: dict, n: int = 16) -> np.ndarray:
    """Melodic shape: pitch over normalized time (rests excluded)."""
    ts = np.linspace(ph["start"], ph["end"], n)
    vals = np.full(n, np.nan)
    for a, b, m in ph["notes"]:
        vals[(ts >= a) & (ts <= b)] = m
    ok = ~np.isnan(vals)
    if ok.sum() < 2:
        return np.full(n, ph["median_midi"])
    return np.interp(np.arange(n), np.flatnonzero(ok), vals[ok])


def find_repeats(phrases: list[dict]) -> None:
    """Greedy clustering of phrases by melodic shape + register + length."""
    S = [shape(p) for p in phrases]
    gid, next_id = [-1] * len(phrases), 0
    for i in range(len(phrases)):
        if gid[i] >= 0:
            continue
        gid[i] = next_id
        for j in range(i + 1, len(phrases)):
            if gid[j] >= 0:
                continue
            di = phrases[i]["end"] - phrases[i]["start"]; dj = phrases[j]["end"] - phrases[j]["start"]
            if max(di, dj) / max(0.1, min(di, dj)) > 1.6:
                continue
            dist = float(np.mean(np.abs(S[i] - S[j])))
            if dist < 1.2:
                gid[j] = next_id
        next_id += 1
    counts = {g: gid.count(g) for g in set(gid)}
    for p, g in zip(phrases, gid):
        p["group"] = g
        p["repeats"] = counts[g]
    # the hook: most-repeated shape (>=3) in the mid register, longest total time
    best, best_score = None, 0.0
    for g, c in counts.items():
        if c < 3:
            continue
        mem = [p for p in phrases if p["group"] == g]
        if sum(p["register"] == "mid" for p in mem) < c / 2:
            continue
        score = c * np.mean([p["end"] - p["start"] for p in mem])
        if score > best_score:
            best, best_score = g, score
    for p in phrases:
        p["is_hook"] = p["group"] == best


def highlights(notes: list[dict], phrases: list[dict], n: int = 8) -> dict:
    hi = sorted(notes, key=lambda x: -x["midi"])
    top, used = [], []
    for nt in hi:  # highest notes, at least 2 s apart
        if all(abs(nt["start"] - u) > 2 for u in used) and nt["end"] - nt["start"] >= 0.15:
            top.append(nt); used.append(nt["start"])
        if len(top) >= n:
            break
    holds = sorted(notes, key=lambda x: -(x["end"] - x["start"]))[:n]
    loud = sorted(phrases, key=lambda p: -p["peak_db"])[:n]
    return {"highest_notes": sorted(top, key=lambda x: x["start"]),
            "longest_holds": sorted(holds, key=lambda x: x["start"]),
            "loudest_phrases": sorted([[p["start"], p["end"], p["peak_db"]] for p in loud])}


def analyze(audio: str, out_dir: str) -> dict:
    vp = stem_path(audio, out_dir)
    t, f0, vprob, rms = track_pitch(vp, os.path.join(out_dir, "vocal_pitch.npz"))
    notes = segment_notes(t, f0, vprob, rms)
    ms = np.array([n["midi"] for n in notes])
    w = np.array([n["end"] - n["start"] for n in notes])
    # register bands from this singer's own range (time-weighted)
    lo, hi = np.percentile(np.repeat(ms, (w * 50).astype(int) + 1), [20, 85])
    lo, hi = float(min(lo + 1, hi - 4)), float(max(hi, lo + 7))
    phrases = build_phrases(notes, (lo, hi))
    find_repeats(phrases)
    return {"stem": vp, "register_bounds_midi": [round(lo, 2), round(hi, 2)],
            "range_midi": [round(float(ms.min()), 2), round(float(ms.max()), 2)],
            "notes": notes, "phrases": phrases, "highlights": highlights(notes, phrases)}


def main() -> int:
    import librosa
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("audio")
    ap.add_argument("--out-dir", default=None)
    a = ap.parse_args()
    stem = os.path.splitext(os.path.basename(a.audio))[0]
    out_dir = a.out_dir or os.path.join(CODE_DIR, "output", stem)
    os.makedirs(out_dir, exist_ok=True)
    v = analyze(a.audio, out_dir)
    json.dump(v, open(os.path.join(out_dir, f"{stem}.vocals.json"), "w"), indent=1)
    nm = lambda m: librosa.midi_to_note(int(round(m)), unicode=False)
    lo, hi = v["register_bounds_midi"]
    print(f"{len(v['notes'])} notes, {len(v['phrases'])} phrases; range {nm(v['range_midi'][0])}-{nm(v['range_midi'][1])}; "
          f"low < {nm(lo)} <= mid <= {nm(hi)} < high")
    for p in v["phrases"]:
        tag = " HOOK" if p["is_hook"] else (f" x{p['repeats']}" if p["repeats"] > 1 else "")
        print(f"  {int(p['start']//60)}:{p['start']%60:05.2f}-{int(p['end']//60)}:{p['end']%60:05.2f} "
              f"{p['register']:4} {p['kind']:7} {p['contour']:5} {nm(p['min_midi']):>4}-{nm(p['max_midi']):<4} "
              f"{p['n_notes']:2d}n hold {p['longest_note']:4.1f}s {p['peak_db']:6.1f}dB  g{p['group']}{tag}")
    print("highest notes:", ", ".join(f"{n['start']:.1f}s {nm(n['midi'])}" for n in v["highlights"]["highest_notes"]))
    print("longest holds:", ", ".join(f"{n['start']:.1f}s {n['end']-n['start']:.1f}s" for n in v["highlights"]["longest_holds"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
