#!/usr/bin/env python3
"""Phase 4a: dynamics analysis for the director.

Builds on the Phase 1 score with what the director needs to make *musical*
choices rather than fill-level choices:

  - a metronomic beat/bar grid fitted to the actual kick hits (dance music is
    quantized; the beat tracker drifts and misses the first bars)
  - per-beat instrument activity: kick, bass, hi-hats, vocal/lead, loudness,
    brightness (spectral centroid)
  - per-bar states (no kick / filtered / thin / full) grouped into sections
    with roles: INTRO, GROOVE, BREAK, GAP, FILTER, THIN, DROP, OUTRO
  - risers (the bars leading into a drop) and the drops themselves, ranked by
    contrast; each drop time is snapped to the real first kick
  - vocal phrases (start/end on the beat grid)

Run:
    .venv311/bin/python dynamics.py "../christmas/sequences/Audio/Song.mp3"
Writes output/<stem>/<stem>.dynamics.json and prints the section map.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

import analyze_song

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
SR, HOP = 22050, 256


# ---------------------------------------------------------------------------
# Grid
# ---------------------------------------------------------------------------

def fit_grid(beats: np.ndarray, kick_t: np.ndarray, kick_on: np.ndarray, duration: float,
             downbeat_hint: float) -> tuple[np.ndarray, np.ndarray, float, dict]:
    """Snap the tracker's beats to the actual kick hits and extend the grid
    across the whole song. Tempo is NOT assumed constant (mixed/stretched
    tracks drift), so each beat gets a locally smoothed correction: the median
    offset of strong kicks within +-6 beats. Returns
    (beat_times, bar_times, median_period, stats)."""
    win = 0.07
    offs = np.full(len(beats), np.nan)
    strength = np.zeros(len(beats))
    for i, b in enumerate(beats):
        m = (kick_t > b - win) & (kick_t < b + win)
        if m.any():
            j = np.argmax(kick_on[m]); offs[i] = kick_t[m][j] - b; strength[i] = kick_on[m][j]
    strong = strength > np.percentile(strength, 50)
    offs[~strong] = np.nan
    smooth = np.zeros(len(beats))
    for i in range(len(beats)):
        w = offs[max(0, i - 6):i + 7]
        w = w[~np.isnan(w)]
        smooth[i] = np.median(w) if len(w) >= 3 else np.nan
    if np.isnan(smooth).all():
        smooth[:] = 0
    else:  # fill gaps (breakdowns) by interpolation
        ok = ~np.isnan(smooth)
        smooth = np.interp(np.arange(len(beats)), np.flatnonzero(ok), smooth[ok])
    fixed = beats + smooth
    period = float(np.median(np.diff(fixed)))
    # extend back to the start and forward to the end at the local period
    p0 = float(np.median(np.diff(fixed[:16]))); p1 = float(np.median(np.diff(fixed[-16:])))
    head = np.arange(fixed[0] - p0, -1e-9, -p0)[::-1]
    tail = np.arange(fixed[-1] + p1, duration, p1)
    allb = np.concatenate([head, fixed, tail])
    # downbeats: the beat nearest the tracker's downbeat hint, every 4
    d0 = int(np.argmin(np.abs(allb - downbeat_hint)))
    bars = allb[d0 % 4::4]
    resid = offs[~np.isnan(offs)] - smooth[~np.isnan(offs)]
    stats = {"snapped_beats": int((~np.isnan(offs)).sum()),
             "resid_ms_p50": round(1000 * float(np.median(np.abs(resid))), 1) if len(resid) else None,
             "resid_ms_p90": round(1000 * float(np.percentile(np.abs(resid), 90)), 1) if len(resid) else None}
    return allb, bars, period, stats


# ---------------------------------------------------------------------------
# Features
# ---------------------------------------------------------------------------

def features(path: str):
    import librosa
    y, sr = librosa.load(path, sr=SR, mono=True)
    duration = len(y) / sr
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=HOP))
    fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    t = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=HOP)
    yh, _ = librosa.effects.hpss(y)
    Sh = np.abs(librosa.stft(yh, n_fft=2048, hop_length=HOP))

    def band(M, a, b):
        return M[(fr >= a) & (fr < b)].sum(0)

    low = band(S, 35, 120)
    f = {
        "t": t,
        "kick_on": np.maximum(0, np.diff(low, prepend=low[0])),
        "bass": band(S, 35, 250),
        "hats": band(S, 6000, 11000),
        "voc": band(Sh, 300, 3000),
        "loud": librosa.feature.rms(y=y, hop_length=HOP)[0][:S.shape[1]],
        "cent": librosa.feature.spectral_centroid(S=S, sr=sr)[0],
    }
    return f, duration


def per_window(f: dict, edges: np.ndarray) -> dict:
    """Mean of each feature over [edges[i], edges[i+1]); kick = peak onset
    within -60..+100 ms of each window start."""
    t = f["t"]; n = len(edges) - 1
    out = {k: np.zeros(n) for k in ("kick", "bass", "hats", "voc", "loud", "cent")}
    for i in range(n):
        a, b = edges[i], edges[i + 1]
        m = (t >= a) & (t < b)
        if not m.any():
            continue
        for k in ("bass", "hats", "voc", "loud", "cent"):
            out[k][i] = f[k][m].mean()
        mk = (t >= a - 0.06) & (t < a + 0.10)
        out["kick"][i] = f["kick_on"][mk].max() if mk.any() else 0
    return out


def norm(x: np.ndarray, pct: float = 95) -> np.ndarray:
    ref = np.percentile(x[x > 0], pct) if (x > 0).any() else 1.0
    return np.clip(x / (ref or 1.0), 0, 1.5)


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------

def bar_states(bf: dict) -> list[str]:
    K, B, C = norm(bf["kick"]), norm(bf["bass"]), bf["cent"]
    kick_bars = K >= 0.5
    med_c = np.median(C[kick_bars]) if kick_bars.any() else np.median(C)
    states = []
    for i in range(len(K)):
        if K[i] < 0.5:
            states.append("none")
        elif C[i] < 0.6 * med_c:
            states.append("filter")
        elif B[i] < 0.7:
            states.append("thin")
        else:
            states.append("full")
    return states


def build_sections(bars: np.ndarray, duration: float, states: list[str], bf: dict) -> list[dict]:
    energy = 0.35 * norm(bf["kick"]) + 0.25 * norm(bf["bass"]) + 0.2 * norm(bf["hats"]) + 0.2 * norm(bf["loud"])
    kb = 0.5 * norm(bf["kick"]) + 0.5 * norm(bf["bass"])
    runs, i = [], 0
    while i < len(states):
        j = i
        while j + 1 < len(states) and states[j + 1] == states[i]:
            j += 1
        runs.append((i, j, states[i]))
        i = j + 1
    first_kick = next((r for r in runs if r[2] != "none"), None)
    last_kick = next((r for r in reversed(runs) if r[2] != "none"), None)
    secs = []
    for a, b, st in runs:
        start = 0.0 if not secs and a == 0 else float(bars[a])
        end = float(bars[b + 1]) if b + 1 < len(bars) else duration
        nb = b - a + 1
        if st == "none":
            if first_kick and a < first_kick[0]:
                role = "INTRO"
            elif last_kick and a > last_kick[1]:
                role = "OUTRO"
            else:
                role = "GAP" if nb <= 1 else "BREAK"
        else:
            role = {"filter": "FILTER", "thin": "THIN", "full": "GROOVE"}[st]
        secs.append({"start": start, "end": end, "bar0": a, "bars": nb, "role": role, "state": st,
                     "energy": float(energy[a:b + 1].mean()),
                     "kb": float(kb[a:b + 1].mean()),
                     "hats": float(norm(bf["hats"])[a:b + 1].mean()),
                     "voc": float(norm(bf["voc"])[a:b + 1].mean())})
    # the very start of the song (before the first bar line) belongs to the intro
    if secs and secs[0]["role"] != "INTRO" and bars[0] > 0.5:
        secs.insert(0, {"start": 0.0, "end": float(bars[0]), "bar0": -1, "bars": 0, "role": "INTRO",
                        "state": "none", "energy": 0.0, "kb": 0.0, "hats": 0.0, "voc": 0.0})
    def absorb(dst, src):
        w0, w1 = dst["bars"], src["bars"]
        for k in ("energy", "kb", "hats", "voc"):
            dst[k] = (dst[k] * w0 + src[k] * w1) / max(1, w0 + w1)
        dst["end"] = src["end"]; dst["bars"] = w0 + w1

    # pass 1: a lone 1-bar THIN/FILTER between grooves is just a dip in the groove
    for i in range(1, len(secs) - 1):
        s = secs[i]
        if s["role"] in ("THIN", "FILTER") and s["bars"] == 1 and \
                secs[i - 1]["role"] == "GROOVE" and secs[i + 1]["role"] == "GROOVE":
            s["role"] = "GROOVE"
    # pass 2: runs of THIN/FILTER/GAP totalling >= 2 bars become one LIFT
    # (the build-up into whatever follows); same-role neighbours merge
    merged = []
    for s in secs:
        quiet = s["role"] in ("THIN", "FILTER", "GAP")
        if merged and quiet and merged[-1]["role"] in ("THIN", "FILTER", "GAP", "LIFT"):
            prev = merged[-1]
            absorb(prev, s)
            prev["role"] = "LIFT" if prev["bars"] >= 2 else prev["role"]
            prev.setdefault("parts", []).append(s["state"])
            continue
        if merged and s["role"] == merged[-1]["role"] and s["role"] in ("GROOVE", "BREAK"):
            absorb(merged[-1], s)
            continue
        merged.append(dict(s))
    for s in merged:  # a 2+ bar run of a single quiet state is also a LIFT
        if s["role"] in ("THIN", "FILTER") and s["bars"] >= 2:
            s["role"] = "LIFT" if s["role"] == "THIN" else "FILTER"
    return merged

def find_drops(secs: list[dict], beats: np.ndarray, beat_bass: np.ndarray, n_top: int = 3,
               downbeats: np.ndarray | None = None) -> list[dict]:
    """A drop = a GROOVE section that follows a quieter stretch (BREAK, LIFT,
    THIN, FILTER, GAP) of >= 2 bars. Ranked by how much kick + bass come back;
    time snapped to the downbeat where the bass actually returns."""
    cands = []
    for i, s in enumerate(secs):
        if s["role"] != "GROOVE" or i == 0:
            continue
        j, quiet_bars, quiet_kb = i - 1, 0, []
        while j >= 0 and secs[j]["role"] in ("BREAK", "LIFT", "THIN", "FILTER", "GAP"):
            quiet_bars += secs[j]["bars"]; quiet_kb.append(secs[j]["kb"]); j -= 1
        if quiet_bars < 2:
            continue
        contrast = s["kb"] - float(np.mean(quiet_kb))
        score = contrast * min(quiet_bars, 8) ** 0.5 * min(s["bars"], 16) ** 0.5
        bi = int(np.argmin(np.abs(beats - s["start"])))
        best, best_jump = bi, -1e9
        for k in range(max(2, bi - 4), min(len(beats) - 1, bi + 5)):
            if downbeats is not None and np.min(np.abs(downbeats - beats[k])) > 0.05:
                continue  # drops land on the "1"
            jump = beat_bass[k] - beat_bass[k - 2:k].mean()
            if jump > best_jump:
                best, best_jump = k, jump
        cands.append({"section": i, "time": float(beats[best]), "beat": best,
                      "quiet_bars": quiet_bars, "contrast": round(contrast, 3), "score": round(score, 3),
                      "riser_start": float(secs[j + 1]["start"])})
    ranked = sorted(cands, key=lambda c: -c["score"])
    for rank, c in enumerate(ranked):
        c["rank"] = rank + 1
    top = sorted(ranked[:n_top], key=lambda c: c["time"])
    for c in top:
        secs[c["section"]]["role"] = "DROP"
    return top


def vocal_phrases(beats: np.ndarray, voc: np.ndarray, duration: float) -> list[tuple[float, float]]:
    v = norm(voc)
    thr = max(0.35, float(np.percentile(v, 55)))
    on = v >= thr
    phrases, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j + 1 < len(on) and (on[j + 1] or (j + 2 < len(on) and on[j + 2])):
                j += 1
            if j - i + 1 >= 2:
                end = beats[j + 1] if j + 1 < len(beats) else duration
                phrases.append((float(beats[i]), float(end)))
            i = j + 1
        else:
            i += 1
    return phrases


# ---------------------------------------------------------------------------

def analyze(path: str, score: dict) -> dict:
    f, duration = features(path)
    beats0 = np.array(score["beats"])
    allb, bars, period, gstats = fit_grid(beats0, f["t"], f["kick_on"], duration, score["bars"][0])
    bt = per_window(f, np.append(allb, duration))

    def sections_for(bars):
        bf = per_window(f, np.append(bars, duration))
        states = bar_states(bf)
        secs = build_sections(bars, duration, states, bf)
        return states, secs, find_drops(secs, allb, norm(bt["bass"]), downbeats=bars)

    states, secs, drops = sections_for(bars)
    # Downbeat phase check: drops land on the "1". If the bass-return beats of
    # the drops agree on a different phase than the tracker's, re-phase.
    d0 = int(np.argmin(np.abs(allb - bars[0])))
    _, _, free = (None, None, find_drops([dict(s) for s in secs], allb, norm(bt["bass"])))
    shifts = [(d["beat"] - d0) % 4 for d in free]
    if shifts:
        vals, counts = np.unique(shifts, return_counts=True)
        best = int(vals[np.argmax(counts)])
        if best != 0 and counts.max() >= max(2, len(shifts) // 2 + 1):
            bars = allb[(d0 + best) % 4::4]
            states, secs, drops = sections_for(bars)
            gstats["downbeat_shift_beats"] = best
    kick_beats = (norm(bt["kick"]) >= 0.35) & (norm(bt["bass"]) >= 0.2)
    return {
        "duration_sec": duration,
        "tempo_bpm": round(60 / period, 3),
        "period_sec": period,
        "grid_fit": gstats,
        "beats": [round(float(x), 4) for x in allb],
        "bars": [round(float(x), 4) for x in bars],
        "kick_beats": [bool(x) for x in kick_beats],
        "beat_energy": {k: [round(float(x), 3) for x in norm(bt[k])] for k in ("kick", "bass", "hats", "voc", "loud")},
        "beat_cent": [round(float(x)) for x in bt["cent"]],
        "bar_states": states,
        "sections": secs,
        "drops": drops,
        "vocal_phrases": vocal_phrases(allb, bt["voc"], duration),
    }


def fmt(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:05.2f}"


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("audio")
    ap.add_argument("--out-dir", default=None)
    a = ap.parse_args()
    stem = os.path.splitext(os.path.basename(a.audio))[0]
    out_dir = a.out_dir or os.path.join(CODE_DIR, "output", stem)
    os.makedirs(out_dir, exist_ok=True)
    sp = os.path.join(out_dir, f"{stem}.score.json")
    if os.path.isfile(sp):
        score = json.load(open(sp))
    else:
        score = analyze_song.analyze(a.audio)
        json.dump(score, open(sp, "w"), indent=2)
    d = analyze(a.audio, score)
    json.dump(d, open(os.path.join(out_dir, f"{stem}.dynamics.json"), "w"), indent=1)
    print(f"grid snapped to kicks: {d['grid_fit']}")
    print(f"{d['tempo_bpm']} BPM, {len(d['beats'])} beats, {len(d['bars'])} bars, "
          f"{sum(d['kick_beats'])} kick beats, {len(d['vocal_phrases'])} vocal phrases")
    drop_secs = {x["section"]: x for x in d["drops"]}
    for i, s in enumerate(d["sections"]):
        extra = ""
        if i in drop_secs:
            x = drop_secs[i]; extra = f"  <== DROP #{x['rank']} at {fmt(x['time'])} (after {x['quiet_bars']} quiet bars)"
        print(f"  {fmt(s['start'])}-{fmt(s['end'])}  {s['role']:7} {s['bars']:3d} bars  "
              f"kick+bass {'#' * int(s['kb'] * 20):20s} hats {s['hats']:.2f} voc {s['voc']:.2f}{extra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
