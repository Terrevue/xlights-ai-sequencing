#!/usr/bin/env python3
"""Musical fullness vs visual fullness, plus whole-yard flash rate (playbook Part 1b / Part 6).

Music fullness M(t) (0..1), per 0.5 s: each stem's level relative to its own loud level (95th percentile of its
audible frames), -30..0 dB -> 0..1; frames below -55 dBFS count as 0 (silence stays silence); a stem that is never
audible is left out. M = mean over stems.
Visual fullness V(t) (0..1): 0.5 * pixel-weighted brightness (normalised to its 99th percentile)
                             + 0.5 * share of all pixels visibly on (> 10 %).
Jumps (playbook Part 6), each a run of frames counted once, per minute, timestamps exported with --json:
  yard-wide jump: >= 50 % of ALL pixels each rise >= 0.25 within 50 ms (per-pixel test, review_lights `jump`);
  big-prop jump:  >= 25 % of the megatree's or of either bush matrix's pixels each rise >= 0.25 within 50 ms
                  (a broad pulse; a thin travelling ring does not count). Surface share exported per event.
Smoothed tracking uses complete windows only (no padding); constant curves are reported as undefined (nan).
--phrases <json list of boundary times, s> exports one row per phrase (music fullness, absolute brightness, lit share).

Only the leading/trailing silence of the song is trimmed (interior gaps stay). Ranks average ties. Each run of
consecutive "drop" frames counts once.

    python3 code/fullness.py <stems dir> <lights.npz> [label] [--json out.json]
"""
import glob, json, os, subprocess, sys
import numpy as np

HOP = 0.5
SR = 11025
FLOOR = -55.0


def load(path):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    h = int(HOP * SR)
    n = len(x) // h
    return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)


def music_fullness(stem_dir):
    stems = [p for p in sorted(glob.glob(os.path.join(stem_dir, "*.wav"))) if os.path.basename(p) != "mix.wav"]
    curves, names, raw = [], [], []
    for p in stems:
        d = load(p)
        raw.append(d)
        aud = d > FLOOR
        if aud.sum() < 4:
            continue
        ref = np.percentile(d[aud], 95)
        curves.append(np.where(aud, np.clip((d - ref + 30) / 30, 0, 1), 0.0))
        names.append(os.path.basename(p)[:-4])
    n = min(len(c) for c in raw)
    loud = np.max([r[:n] for r in raw], 0) > FLOOR           # anything audible at all
    return np.mean([c[:n] for c in curves], 0), loud, names


def visual(npz):
    z = np.load(npz)
    step = float(z["step"]) / 1000
    w = z["npx"].astype(float)
    k = int(round(HOP / step))
    def hop(a):
        n = a.shape[1] // k
        return a[:, :n * k].reshape(a.shape[0], n, k).mean(2)
    b, lit = hop(z["bright"]), hop(z["lit"])
    B = (b * w[:, None]).sum(0) / w.sum()
    L = (lit * w[:, None]).sum(0) / w.sum()
    V = 0.5 * (B / max(np.percentile(B, 99), 1e-6)).clip(0, 1) + 0.5 * L
    fam_on = (lit > 0.05).sum(0)
    J = z["jump"]                                            # per family: share of its pixels that jumped
    def starts(x):
        return np.flatnonzero(x & ~np.r_[False, x[:-1]])
    yard = starts((J * w[:, None]).sum(0) / w.sum() >= 0.5) * step
    fams = list(z["fams"])
    big = [fams.index(f) for f in ("Megatree", "Bush matrix L", "Bush matrix R") if f in fams]
    surf = J[big].max(0)
    bi = starts(surf >= 0.25)                                 # combined count (published results)
    bigj = [round(float(i * step), 3) for i in bi]
    per_prop = []                                             # inspection list: prop, start, end, peak share over the run
    for f in big:
        on = J[f] >= 0.25
        for i in starts(on):
            e = i
            while e + 1 < len(on) and on[e + 1]:
                e += 1
            per_prop.append(dict(prop=fams[f], start=round(float(i * step), 3), end=round(float((e + 1) * step), 3),
                                 peak_share=round(float(J[f, i:e + 1].max()), 2)))
    per_prop.sort(key=lambda x: x["start"])
    B_abs = (b * w[:, None]).sum(0) / w.sum()
    L_abs = (lit * w[:, None]).sum(0) / w.sum()
    return V, fam_on, yard, (bigj, per_prop), B_abs, L_abs


def rank(x):
    o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); xs = x[o]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and xs[j + 1] == xs[i]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2; i = j + 1
    return r


def corr(a, b):
    if len(a) < 3 or np.std(a) < 1e-9 or np.std(b) < 1e-9:
        return float("nan")
    return float(np.corrcoef(rank(a), rank(b))[0, 1])


def smooth(x, sec):
    k = max(1, int(sec / HOP))
    if len(x) < k:
        return np.array([])                                   # no complete window -> corr() reports undefined
    return np.convolve(x, np.ones(k) / k, "valid")            # complete windows only


def events(dM, dV, thr):
    sel = dM < -thr if thr > 0 else dM > -thr
    runs, i = [], 0
    while i < len(sel):
        if sel[i]:
            j = i
            while j + 1 < len(sel) and sel[j + 1]:
                j += 1
            m = i + int(np.argmax(np.abs(dM[i:j + 1])))
            runs.append((dM[m], dV[m])); i = j + 1
        else:
            i += 1
    return runs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    if out in args: args.remove(out)
    if "--phrases" in sys.argv: args.remove(sys.argv[sys.argv.index("--phrases") + 1])
    M, loud, names = music_fullness(args[0])
    V, fam_on, yard, bigj, B_abs, L_abs = visual(args[1])
    label = args[2] if len(args) > 2 else os.path.basename(os.path.dirname(args[1]))
    n = min(len(M), len(V))
    idx = np.flatnonzero(loud[:n])
    a, z = idx[0], idx[-1] + 1                                # trim only outside the song
    M, V, fam_on, B_abs, L_abs = M[a:z], V[a:z], fam_on[a:z], B_abs[a:z], L_abs[a:z]
    dur = (z - a) * HOP
    yard = yard[(yard >= a * HOP) & (yard < z * HOP)]
    bigj, per_prop = bigj
    bigj = [t for t in bigj if a * HOP <= t < z * HOP]
    per_prop = [e for e in per_prop if a * HOP <= e["start"] < z * HOP]
    dM = np.array([M[i:i + 2].mean() - M[max(0, i - 4):max(1, i)].mean() for i in range(len(M))])
    dV = np.array([V[i:i + 2].mean() - V[max(0, i - 4):max(1, i)].mean() for i in range(len(V))])
    drops, rises = events(dM, dV, 0.15), events(dM, dV, -0.15)
    q = np.digitize(M, np.percentile(M, [20, 40, 60, 80]))
    r = dict(label=label, seconds=dur, stems=names,
             corr_half=corr(M, V), corr_8s_smoothed=corr(smooth(M, 8), smooth(V, 8)),
             mean_abs_brightness=float(B_abs.mean()),
             q=[float(V[q == i].mean()) for i in range(5)],
             range=float(np.percentile(V, 90) - np.percentile(V, 10)),
             drops=len(drops), drops_same=float(np.mean([dv < 0 for _, dv in drops])) if drops else float("nan"),
             rises=len(rises), rises_same=float(np.mean([dv > 0 for _, dv in rises])) if rises else float("nan"),
             yard_jumps_per_min=len(yard) / dur * 60, big_prop_jumps_per_min=len(bigj) / dur * 60,
             yard_jump_times=[round(float(t), 3) for t in yard], big_prop_jump_times=bigj, big_prop_events=per_prop)
    if "--phrases" in sys.argv:
        bnd = json.load(open(sys.argv[sys.argv.index("--phrases") + 1]))
        rows = []
        for t0, t1 in zip(bnd, bnd[1:]):
            i0, i1 = int(t0 / HOP) - a, int(t1 / HOP) - a
            if i1 - i0 < 2 or i0 < 0 or i1 > len(M):
                rows.append(dict(t0=t0, t1=t1, skipped=True)); continue
            m, v = M[i0:i1], V[i0:i1]
            rows.append(dict(t0=t0, t1=t1, music=float(m.mean()), visual=float(v.mean()),
                             brightness=float(B_abs[i0:i1].mean()), lit=float(L_abs[i0:i1].mean()),
                             within=corr(m, v)))             # nan unless both vary
        for p0, p1 in zip(rows, rows[1:]):
            if p0.get("skipped") or p1.get("skipped"):
                continue                                      # never bridge a missing phrase
            dm, dv = p1["music"] - p0["music"], p1["visual"] - p0["visual"]
            p1["opposite"] = bool(abs(dm) > 0.05 and abs(dv) > 0.05 and np.sign(dm) != np.sign(dv))
        r["phrases"] = rows
    print(f"== {label} ({dur:.0f} s; stems {', '.join(names)})")
    print(f"   tracking 0.5 s {r['corr_half']:+.2f}  8 s smoothed {r['corr_8s_smoothed']:+.2f} | abs brightness {r['mean_abs_brightness']:.2f} | V by music quintile "
          + " ".join(f"{v:.2f}" for v in r["q"]) + f" | range {r['range']:.2f}")
    print(f"   drops {r['drops']} (visual follows {r['drops_same'] * 100:.0f} %), rises {r['rises']} "
          f"(follows {r['rises_same'] * 100:.0f} %) | yard-wide jumps {r['yard_jumps_per_min']:.1f}/min, big-prop {r['big_prop_jumps_per_min']:.1f}/min")
    if out:
        json.dump(r, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
