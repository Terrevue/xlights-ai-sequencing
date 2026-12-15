#!/usr/bin/env python3
"""Score a rendered sequence against its music (run after review_lights.py + Demucs stems).

    .venv311/bin/python review_audio.py output/review/songs.json [name filter...]

For every song it loads output/review/<slug>/lights.npz (what the yard did, per prop
family per 25 ms frame), the mix + 4 Demucs stems, and the .xsq, then measures:

  timing   global light-vs-music lag (cross-correlation), lag drift through the song,
           how close the big light hits land to real onsets, how many strong drum
           accents / vocal entries get a visible light hit
  dark     moments where the yard is (nearly) black while music plays
  frozen   moments where lights are on but nothing changes while music plays
  scale    how often the whole yard is lit / hit at once, how many props move at once
  dynamics does light level / motion follow the loudness of the song
  casting  which props are never used, which props follow vocals / drums / bass / other
  xsq      effects on models/groups that no longer exist (lost work), effect variety,
           effect starts vs. onsets (authoring timing)
Writes metrics.json + overview.png in that folder.
"""
from __future__ import annotations

import json
import os
import re
import sys
import xml.etree.ElementTree as ET

import numpy as np

import analyze_song

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUT = os.path.join(HERE, "..", "christmas", "xlights_rgbeffects.xml")
SR, HOP = 24000, 600                       # one hop = one 25 ms frame
FR = HOP / SR


def slug(name):
    return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")[:60]


# ---------------------------------------------------------------- audio
def load(path):
    import librosa
    y, _ = librosa.load(path, sr=SR, mono=True)
    return y


def rms_db(y, n):
    fr = y[: (len(y) // HOP) * HOP].reshape(-1, HOP)
    db = 20 * np.log10(np.maximum(np.sqrt((fr ** 2).mean(1)), 1e-7))
    return fit(db, n, -140.0)


def fit(a, n, pad=0.0):
    a = np.asarray(a, float)
    return a[:n] if len(a) >= n else np.concatenate([a, np.full(n - len(a), pad)])


def onset_env(y, n):
    import librosa
    o = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP, center=True)
    return fit(o, n)


def peaks(x, min_gap_frames, top_q):
    from scipy.signal import find_peaks
    if x.max() <= 0:
        return np.array([], int)
    p, _ = find_peaks(x, distance=max(1, min_gap_frames))
    if len(p) == 0:
        return p
    thr = np.quantile(x[p], top_q)
    return p[x[p] >= thr]


def smooth(x, frames):
    k = np.ones(frames) / frames
    return np.convolve(x, k, mode="same")


def runs(mask, min_len):
    """[(start, end)) frame runs where mask is True and length >= min_len."""
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]:
                j += 1
            if j - i >= min_len:
                out.append((i, j))
            i = j
        else:
            i += 1
    return out


def z(x):
    s = x.std()
    return (x - x.mean()) / s if s > 0 else x * 0


def xcorr_lag(a, b, maxlag):
    """lag (frames) maximising corr(a[t], b[t+lag]); positive = b (lights) comes after a."""
    a, b = z(a), z(b)
    best = (-9, 0)
    n = len(a)
    for L in range(-maxlag, maxlag + 1):
        if L >= 0:
            c = float(np.dot(a[: n - L], b[L:]) / max(1, n - L))
        else:
            c = float(np.dot(a[-L:], b[: n + L]) / max(1, n + L))
        if c > best[0]:
            best = (c, L)
    return best[1], best[0]


# ---------------------------------------------------------------- layout / xsq
def layout_names():
    r = ET.parse(LAYOUT).getroot()
    models = {m.get("name"): m for m in r.iter("model")}
    groups = {g.get("name"): [x.strip() for x in g.get("models", "").split(",") if x.strip()]
              for g in r.iter("modelGroup")}
    return models, groups


def expand(name, models, groups, seen=None):
    seen = seen or set()
    if name in seen:
        return set()
    seen.add(name)
    base = name.split("/")[0]
    if base in models:
        return {base}
    if name in groups:
        out = set()
        for m in groups[name]:
            out |= expand(m, models, groups, seen)
        return out
    return set()


def xsq_stats(path, models, groups, fams_rx, onset_times, dur):
    s = open(path, encoding="utf-8", errors="ignore").read()
    root = ET.fromstring(s)
    out = dict(orphans=[], effects=0, types={}, whole_house_ms=0, starts=[])
    fam_count = len(fams_rx)
    for el in root.iter("Element"):
        if el.get("type") != "model":
            continue
        name = el.get("name")
        effs = el.findall(".//Effect")
        if not effs:
            continue
        mem = expand(name, models, groups)
        if not mem:
            out["orphans"].append((name, len(effs)))
            continue
        fam = {f for m in mem for f, rx in fams_rx if re.search(rx, m)}
        for e in effs:
            st, en = int(e.get("startTime", 0)), int(e.get("endTime", 0))
            out["effects"] += 1
            t = e.get("name", "?")
            out["types"][t] = out["types"].get(t, 0) + 1
            out["starts"].append(st / 1000)
            if len(fam) >= 0.7 * fam_count:
                out["whole_house_ms"] += max(0, en - st)
    st = np.array(sorted(set(out.pop("starts"))))
    st = st[(st > 0.05) & (st < dur - 0.05)]
    if len(st) and len(onset_times):
        idx = np.searchsorted(onset_times, st)
        lo = onset_times[np.clip(idx - 1, 0, len(onset_times) - 1)]
        hi = onset_times[np.clip(idx, 0, len(onset_times) - 1)]
        d = np.where(np.abs(st - lo) < np.abs(st - hi), st - lo, st - hi)
        out["author_starts"] = len(st)
        out["author_within_50ms"] = round(float((np.abs(d) <= 0.05).mean()), 3)
        out["author_median_offset_ms"] = round(float(np.median(d)) * 1000)
    out["orphans"].sort(key=lambda x: -x[1])
    out["orphan_effects"] = sum(n for _, n in out["orphans"])
    tt = sorted(out["types"].items(), key=lambda x: -x[1])
    out["types"] = tt[:12]
    out["distinct_types"] = len(tt)
    cnt = np.array([n for _, n in tt], float)
    p = cnt / cnt.sum() if cnt.sum() else cnt
    out["type_entropy_bits"] = round(float(-(p * np.log2(p)).sum()), 2) if len(p) else 0
    return out


# ---------------------------------------------------------------- main analysis
def review(song, models, groups, fams_rx):
    d = os.path.join(HERE, "output", "review", slug(song["name"]))
    L = np.load(os.path.join(d, "lights.npz"))
    fams = list(L["fams"]); npx = L["npx"]
    bright, rise, change, rgb = L["bright"], L["rise"], L["change"], L["rgb"]
    step = int(L["step"])
    m_step = step
    if step != 25:                      # 50 ms renders: hold each frame twice on the 25 ms grid
        k = step // 25
        assert step % 25 == 0, step
        bright, rgb = np.repeat(bright, k, 1), np.repeat(rgb, k, 1)
        z_ = np.zeros_like(rise)
        rise = np.stack([rise] + [z_] * (k - 1), 2).reshape(rise.shape[0], -1)
        change = np.stack([change] + [z_] * (k - 1), 2).reshape(change.shape[0], -1)
    n = bright.shape[1]
    stem_dir = os.path.join(d, "stems", "htdemucs", "audio")
    mix = load(os.path.join(d, "audio.wav"))
    stems = {k: load(os.path.join(stem_dir, f"{k}.wav")) for k in ("vocals", "drums", "bass", "other")}
    audio_dur = len(mix) / SR
    seq_dur = n * FR

    w = np.sqrt(npx.astype(float)); w = w / w.sum()
    used = bright.max(1) > 0.05
    tot_b = (bright * w[:, None]).sum(0)
    tot_rise = (rise * w[:, None]).sum(0)
    tot_chg = (change * w[:, None]).sum(0)

    mix_db = rms_db(mix, n)
    ref = np.percentile(mix_db[mix_db > -100], 95)
    active = mix_db > ref - 30                                   # music clearly playing
    sdb = {k: rms_db(v, n) for k, v in stems.items()}
    on_mix = onset_env(mix, n)
    on = {k: onset_env(v, n) for k, v in stems.items()}

    sc = analyze_song.analyze(os.path.join(d, "audio.wav"))
    onset_times = np.array(sc["onsets"]); beats = np.array(sc["beats"])
    import librosa
    mix_on_t = librosa.onset.onset_detect(onset_envelope=on_mix, sr=SR, hop_length=HOP, units="time")
    all_on = np.unique(np.concatenate([mix_on_t, onset_times, beats]))

    m = {"name": song["name"], "audio_sec": round(audio_dur, 1), "seq_sec": round(seq_dur, 1),
         "tempo": sc["tempo_bpm"], "frame_ms": m_step}

    # ---- timing
    lag, c = xcorr_lag(on_mix, np.log1p(50 * tot_rise), 20)
    m["lag_ms"] = int(lag * 25); m["lag_corr"] = round(c, 3)
    win, hopw = int(20 / FR), int(10 / FR)
    drift = []
    for a in range(0, n - win, hopw):
        if active[a:a + win].mean() < 0.6 or tot_rise[a:a + win].max() < 0.01:
            continue
        lg, cc = xcorr_lag(on_mix[a:a + win], np.log1p(50 * tot_rise[a:a + win]), 16)
        if cc > 0.15:
            drift.append((round(a * FR), lg * 25, round(cc, 2)))
    m["lag_by_window"] = drift
    lp = peaks(tot_rise, 4, 0.6)                                  # the bigger light hits
    if len(lp) and len(all_on):
        t = lp * FR + FR / 2
        idx = np.searchsorted(all_on, t)
        lo = all_on[np.clip(idx - 1, 0, len(all_on) - 1)]; hi = all_on[np.clip(idx, 0, len(all_on) - 1)]
        dd = np.where(np.abs(t - lo) < np.abs(t - hi), t - lo, t - hi)
        m["hits"] = len(lp)
        m["hits_on_onset_50ms"] = round(float((np.abs(dd) <= 0.05).mean()), 3)
        ch = []
        for sh in (0.31, 0.43, 0.57, 0.71, -0.37, -0.53, -0.66):     # same hits, deliberately mistimed
            ts = t + sh
            ix = np.searchsorted(all_on, ts)
            lo2 = all_on[np.clip(ix - 1, 0, len(all_on) - 1)]; hi2 = all_on[np.clip(ix, 0, len(all_on) - 1)]
            ch.append(float((np.minimum(np.abs(ts - lo2), np.abs(ts - hi2)) <= 0.05).mean()))
        m["hits_on_onset_chance"] = round(float(np.mean(ch)), 3)
        m["timing_skill"] = round((m["hits_on_onset_50ms"] - m["hits_on_onset_chance"]) / max(1e-6, 1 - m["hits_on_onset_chance"]), 3)
        m["hits_off_150ms"] = round(float((np.abs(dd) > 0.15).mean()), 3)
        m["hit_median_offset_ms"] = round(float(np.median(dd)) * 1000)
        offbeat = [round(float(x), 2) for x, y in zip(t, dd) if abs(y) > 0.15]
        m["offbeat_hit_times"] = offbeat[:40]
    ap = peaks(on["drums"], int(0.15 / FR), 0.75)
    ap = ap[active[ap]]
    thr = np.quantile(tot_rise[tot_rise > 0], 0.5) if (tot_rise > 0).any() else 1
    cov = [tot_rise[max(0, p - 3): p + 4].max() >= thr for p in ap]
    m["drum_accents"] = len(ap); m["drum_accents_hit"] = round(float(np.mean(cov)), 3) if cov else None
    m["missed_accent_times"] = [round(p * FR, 2) for p, ok in zip(ap, cov) if not ok][:60]
    vd = sdb["vocals"]; vref = np.percentile(vd[vd > -100], 95) if (vd > -100).any() else -60
    voc = smooth((vd > vref - 22).astype(float), 3) > 0.5
    ventries = [a for a, b in runs(voc, 8) if a > 0 and not voc[max(0, a - 12):a].any()]
    vcov = [tot_rise[max(0, p - 4): p + 5].max() >= thr for p in ventries]
    m["vocal_entries"] = len(ventries); m["vocal_entries_hit"] = round(float(np.mean(vcov)), 3) if vcov else None
    m["vocal_frac"] = round(float(voc.mean()), 3)

    # ---- deliberate hits: many props jump together
    fu0 = np.where(used)[0]
    ris_share = (rise[fu0] > 0.05).sum(0) / max(1, len(fu0))
    dh = peaks(ris_share * (ris_share >= 0.3), 4, 0.0)
    dh = dh[ris_share[dh] >= 0.3]
    m["deliberate_hits"] = len(dh)
    if len(dh) >= 5:
        t = dh * FR + FR / 2
        def near(tt):
            ix = np.searchsorted(all_on, tt)
            lo2 = all_on[np.clip(ix - 1, 0, len(all_on) - 1)]; hi2 = all_on[np.clip(ix, 0, len(all_on) - 1)]
            return np.where(np.abs(tt - lo2) < np.abs(tt - hi2), tt - lo2, tt - hi2)
        dd = near(t)
        m["dhit_on_50ms"] = round(float((np.abs(dd) <= 0.05).mean()), 3)
        m["dhit_chance"] = round(float(np.mean([(np.abs(near(t + sh)) <= 0.05).mean()
                                                  for sh in (0.31, 0.43, 0.57, -0.37, -0.53, -0.66)])), 3)
        m["dhit_skill"] = round((m["dhit_on_50ms"] - m["dhit_chance"]) / max(1e-6, 1 - m["dhit_chance"]), 3)
        m["dhit_median_ms"] = round(float(np.median(dd)) * 1000)
        m["dhit_off_times"] = [round(float(a), 2) for a, b in zip(t, dd) if abs(b) > 0.1][:50]
    # ---- whole-timeline offset search (+-6 s) on 100 ms resolution
    k4 = n // 4
    A = smooth(on_mix, 3)[: k4 * 4].reshape(k4, 4).max(1)
    B = np.zeros(n); B[dh] = ris_share[dh] if len(dh) else 0
    B = (B + smooth(tot_rise, 2) * 0)[: k4 * 4].reshape(k4, 4).max(1)
    if B.max() > 0:
        lg, cc = xcorr_lag(A, B, 60)
        _, c0 = xcorr_lag(A, B, 0)
        m["offset_search_ms"] = lg * 100; m["offset_corr"] = round(cc, 3); m["offset_corr_at_0"] = round(c0, 3)

    # ---- dark / frozen
    dark = runs((tot_b < 0.015) & active, int(1.0 / FR))
    m["dark_gaps"] = [(round(a * FR, 1), round((b - a) * FR, 1)) for a, b in dark]
    m["dark_sec"] = round(sum(b - a for a, b in dark) * FR, 1)
    frozen = runs((smooth(tot_chg, 8) < 0.0015) & (tot_b >= 0.015) & active, int(4 / FR))
    m["frozen"] = [(round(a * FR, 1), round((b - a) * FR, 1)) for a, b in frozen]
    m["frozen_sec"] = round(sum(b - a for a, b in frozen) * FR, 1)
    a_idx = np.where(active)[0]
    first_audio = a_idx[0] * FR if len(a_idx) else 0
    last_audio = a_idx[-1] * FR if len(a_idx) else seq_dur
    lit = np.where(tot_b >= 0.015)[0]
    m["first_light_vs_audio"] = round((lit[0] * FR - first_audio) if len(lit) else 0, 2)
    m["last_light_vs_audio"] = round((lit[-1] * FR - last_audio) if len(lit) else 0, 2)

    # ---- scale / busyness
    fu = np.where(used)[0]
    nf = max(1, len(fu))
    lit_f = (bright[fu] > 0.08).sum(0) / nf
    ris_f = (rise[fu] > 0.03).sum(0) / nf
    chg_f = (change[fu] > 0.02).sum(0) / nf
    m["families_used"] = int(used.sum()); m["families_total"] = len(fams)
    m["unused_families"] = [f for f, u in zip(fams, used) if not u]
    m["whole_yard_lit_frac"] = round(float((lit_f >= 0.8)[active].mean()), 3)
    big = lp if len(lp) else np.array([], int)
    m["whole_yard_hits_frac"] = round(float((ris_f[big] >= 0.7).mean()), 3) if len(big) else None
    m["mean_props_moving_frac"] = round(float(chg_f[active].mean()), 3)
    m["busy_frac"] = round(float((chg_f >= 0.75)[active].mean()), 3)
    m["sparse_frac"] = round(float(((lit_f <= 0.25) & (tot_b > 0.015))[active].mean()), 3)

    # ---- dynamics
    S = int(2 / FR)
    lo_ = smooth(mix_db, S)[active]; lb = smooth(tot_b, S)[active]; lc = smooth(tot_chg, S)[active]
    m["dyn_corr_brightness"] = round(float(np.corrcoef(lo_, lb)[0, 1]), 3) if lb.std() > 0 else 0
    m["dyn_corr_motion"] = round(float(np.corrcoef(lo_, lc)[0, 1]), 3) if lc.std() > 0 else 0
    m["mean_brightness"] = round(float(tot_b[active].mean()), 3)

    # ---- casting: which prop follows which stem
    cast = {}
    for i in fu:
        r = np.log1p(50 * rise[i])
        row = {}
        for k in on:
            lg, cc = xcorr_lag(on[k], r, 4)
            row[k] = round(cc, 2)
        cast[fams[i]] = row
    m["casting"] = cast
    m["family_lit_frac"] = {fams[i]: round(float((bright[i] > 0.05)[active].mean()), 2) for i in fu}

    # ---- sections
    secs = []
    for s_ in sc["sections"]:
        a, b = int(s_["start"] / FR), min(n, int(s_["end"] / FR))
        if b - a < 20:
            continue
        secs.append(dict(label=s_["label"], start=s_["start"], end=s_["end"], tier=s_["energy_tier"],
                         audio_db=round(float(mix_db[a:b].mean() - ref), 1),
                         bright=round(float(tot_b[a:b].mean()), 3),
                         props_lit=round(float(lit_f[a:b].mean()), 2),
                         moving=round(float(chg_f[a:b].mean()), 2),
                         hits_per_s=round(float(((lp >= a) & (lp < b)).sum() / ((b - a) * FR)), 2)))
    m["sections"] = secs

    # ---- xsq
    m["xsq"] = xsq_stats(song["xsq"], models, groups, fams_rx, all_on, seq_dur)

    json.dump(m, open(os.path.join(d, "metrics.json"), "w"), indent=1)
    plot(d, m, fams, fu, bright, rgb, sdb, tot_rise, lp, dark, frozen, sc, n)
    return m


def plot(d, m, fams, fu, bright, rgb, sdb, tot_rise, lp, dark, frozen, sc, n):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    secs = n * FR
    fig_w = max(14, min(40, secs / 12))
    fig, axes = plt.subplots(2, 1, figsize=(fig_w, 9), sharex=True,
                             gridspec_kw=dict(height_ratios=[len(fams), 6], hspace=0.04))
    ax = axes[0]
    col = rgb.copy()
    mx = col.max(2, keepdims=True)
    col = np.where(mx > 0, col / np.maximum(mx, 1e-6) * np.sqrt(bright)[..., None], 0)
    ds = 4                                                         # 100 ms columns
    k = n // ds
    img = col[:, : k * ds].reshape(len(fams), k, ds, 3).mean(2)
    ax.imshow(np.clip(img, 0, 1), aspect="auto", interpolation="nearest",
              extent=[0, k * ds * FR, len(fams) - 0.5, -0.5])
    ax.set_yticks(range(len(fams)))
    ax.set_yticklabels([f if i in fu else f + " (unused)" for i, f in enumerate(fams)], fontsize=8)
    ax.set_facecolor("black")
    for s_ in sc["sections"]:
        ax.axvline(s_["start"], color="white", lw=0.6, alpha=0.5)
        ax.text(s_["start"] + 0.5, -0.4, s_["label"], color="white", fontsize=7, va="top")
    ax.set_title(f"{m['name']}  —  lag {m['lag_ms']:+d} ms, hits on onset {m.get('hits_on_onset_50ms')}, "
                 f"drum accents hit {m['drum_accents_hit']}, whole-yard lit {m['whole_yard_lit_frac']}, "
                 f"dark {m['dark_sec']} s, frozen {m['frozen_sec']} s", fontsize=10)
    ax2 = axes[1]
    t = np.arange(n) * FR
    for i, (k_, c) in enumerate([("vocals", "#ff6fb0"), ("drums", "#ffd34d"), ("bass", "#58a6ff"), ("other", "#7ee787")]):
        v = np.clip((sdb[k_] + 50) / 50, 0, 1)
        ax2.fill_between(t, 5 - i - 0.9 * v, 5 - i, color=c, lw=0, alpha=0.9)
        ax2.text(0.2, 5 - i - 0.5, k_, fontsize=7, color="white")
    r = tot_rise / (np.quantile(tot_rise, 0.995) + 1e-6)
    ax2.fill_between(t, 1 - 0.95 * np.clip(r, 0, 1), 1, color="white", lw=0)
    ax2.text(0.2, 0.5, "light hits", fontsize=7, color="black")
    for a, b in dark:
        ax2.axvspan(a * FR, b * FR, color="red", alpha=0.35)
    for a, b in frozen:
        ax2.axvspan(a * FR, b * FR, color="orange", alpha=0.25)
    ax2.set_facecolor("#111")
    ax2.set_ylim(0, 5); ax2.set_yticks([])
    ax2.set_xlim(0, secs)
    ax2.set_xticks(np.arange(0, secs, 10)); ax2.tick_params(labelsize=7)
    ax2.grid(axis="x", color="#444", lw=0.4)
    fig.savefig(os.path.join(d, "overview.png"), dpi=90, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    songs = json.load(open(sys.argv[1]))
    only = sys.argv[2:]
    models, groups = layout_names()
    import review_families
    fams_rx = review_families.FAMILIES
    for s in songs:
        if only and not any(o.lower() in s["name"].lower() for o in only):
            continue
        try:
            m = review(s, models, groups, fams_rx)
            print(f"{s['name'][:45]:45} lag {m['lag_ms']:+4d}ms c={m['lag_corr']:.2f} "
                  f"dskill={m.get('dhit_skill')}({m['deliberate_hits']}) off={m.get('offset_search_ms')}ms {m.get('offset_corr')}/{m.get('offset_corr_at_0')} drums={m['drum_accents_hit']} "
                  f"dark={m['dark_sec']}s frozen={m['frozen_sec']}s yard={m['whole_yard_lit_frac']} "
                  f"orphanFX={m['xsq']['orphan_effects']}", flush=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            print("FAILED", s["name"], e, flush=True)


if __name__ == "__main__":
    main()
