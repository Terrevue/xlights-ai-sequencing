#!/usr/bin/env python3
"""Welcome to the Black Parade v13 = v12 + the owner's notes:

1. ~3:50 guitar part before the final chorus -> reproduced on the walkway arches: each guitar note lights one arch,
   pitch -> depth (low = front arch 01, high = back arch 12), 229.9 s to "I" (243.04), easing off from 241.5.
2. The last drum hit (304.56) -> the red flag gradient (Parade Torn Standard) flashes across the whole display and fades fast.
3. Second intro, "He said, son" (88.6) until the fill into the verse (106.98): the whole house pulses once per bar.
4. Second intro from the screamed line (1:16) to the end of the repeat: each piano hit on an arch echoes outward
   through the neighbouring arches in both directions, fading as it goes.

    python3 code/parade_v13.py
"""
import json, os, shutil, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from parade_v7 import Doc, pal, SH, CRIMSON, WHITE  # noqa: E402

SEQ = os.path.join(HERE, "..", "christmas", "sequences")
SRC = os.path.join(SEQ, "Welcome to the Black Parade - v12.xsq")
DST = os.path.join(SEQ, "Welcome to the Black Parade - v13.xsq")
STUDY = os.path.join(HERE, "..", "studies", "black-parade")
MS = lambda t: int(round(t * 1000))
ARCH = [f"WalkwayArch{i:02d}" for i in range(1, 13)]          # front -> back (WorldPosZ 60 ... 346)
HOUSE = ["Roof Line", "House Strip", "House Strip-Garage", "Windows", "Door Frame01", "Meteor Tubes",
         "Garland 1", "Garland 2", "Wreath Mailbox", "Floodlights"]

G0, G1, GEASE = 229.9, 243.04, 241.5        # guitar part on the arches
END_HIT = 304.56                            # last drum hit (kick strength 5.0, drums -12 dB)
PULSE_FROM, PULSE_TO = 88.6, 106.98         # "He said, son" -> fill into the verse
ECHO_FROM, ECHO_TO = 75.5, 102.55           # screamed line -> end of the repeat


def guitar_notes():
    A = json.load(open(os.path.join(STUDY, "measurements", "attacks.json")))
    on = sorted((a["t"], a["strength"]) for a in A if a["part"] == "guitar" and G0 <= a["t"] < G1 and a["strength"] >= 0.6)
    sr = 22050
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(G0 - 0.5), "-t", str(G1 - G0 + 1.5), "-i",
                                      os.path.join(STUDY, "stems", "guitar.wav"), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    notes = []
    for t, st in on:
        i = int((t - G0 + 0.5 + 0.03) * sr)
        w = x[i:i + 2048] * np.hanning(2048)
        if len(w) < 2048:
            continue
        S = np.abs(np.fft.rfft(w, 8192))
        f = np.fft.rfftfreq(8192, 1 / sr)
        hps = S.copy()
        for h in (2, 3):
            hps[:len(S[::h])] *= S[::h]
        band = (f >= 80) & (f <= 1200)
        notes.append((t, st, float(f[band][np.argmax(hps[band])])))
    lp = np.log2([n[2] for n in notes])
    lo, hi = np.percentile(lp, 5), np.percentile(lp, 95)
    return [(t, st, int(np.clip(round((np.log2(hz) - lo) / (hi - lo) * 11), 0, 11))) for t, st, hz in notes]


TORN_OVERLAY_ENV = "    float env = exp(-TIME / 0.16);\n    gl_FragColor = vec4(scene * env, env);\n"


def main():
    if os.path.exists(DST):
        raise SystemExit(f"{DST} exists - delete it first")
    shutil.copy2(SRC, DST)
    d = Doc(DST)
    els = [m.group(2) for m in Doc.EL.finditer(d.q.s)]
    def edit(el, fn):
        Ls = d.layers(el); Ls = fn(Ls) or Ls; d.set_layers(el, Ls)
    p = lambda cols, br=100: d.pl(pal(cols, f"C_SLIDER_Brightness={br}"))
    on = lambda a, b: d.fx(f"E_TEXTCTRL_Eff_On_Start={int(a)},E_TEXTCTRL_Eff_On_End={int(b)},T_CHOICE_LayerMethod=Max")
    log = []

    # 1. guitar on the arches
    notes = guitar_notes()
    per = {a: [] for a in ARCH}
    for k, (t, st, idx) in enumerate(notes):
        nxt = notes[k + 1][0] if k + 1 < len(notes) else t + 0.4
        dur = max(0.12, min(0.45, nxt - t + 0.08))
        lvl = 45 + 40 * min(st, 2.0) / 2.0
        if t > GEASE:
            lvl *= 1.0 - 0.6 * (t - GEASE) / (G1 - GEASE)
        per[ARCH[idx]].append([on(100, 15), "On", MS(t), MS(min(t + dur, G1)), p([WHITE], int(lvl))])
    for a in ARCH:
        def fx(Ls, a=a):
            Ls = [[x for x in L if not (x[1] == "On" and MS(G0) - 400 <= x[2] < MS(G1))] for L in Ls]
            L = sorted(per[a], key=lambda x: x[2])
            for u, v in zip(L, L[1:]):
                u[3] = min(u[3], v[2])
            return [L] + Ls
        edit(a, fx)
    used = sorted({i for _, _, i in notes})
    log.append(f"guitar: {len(notes)} notes on arches {used[0] + 1}-{used[-1] + 1}")

    # 4. piano echoes through the arches (before 3 so the pulse layers don't matter here)
    src = []
    for k, a in enumerate(ARCH):
        for L in d.layers(a):
            for ref, name, s, e, pi in L:
                if name == "On" and MS(ECHO_FROM) <= s < MS(ECHO_TO) and not d.db[ref].endswith("LayerMethod=Max"):
                    src.append((k, s, pi))
    echoes = {a: {dd: [] for dd in range(1, 5)} for a in ARCH}
    for k, s, pi in src:
        for dd in range(1, 5):
            for j in (k - dd, k + dd):
                if 0 <= j < 12:
                    st = s + 75 * dd
                    echoes[ARCH[j]][dd].append([on(100 * 0.55 ** dd, 0), "On", st, st + 420, pi])
    n = 0
    for a in ARCH:
        layers = []
        for dd in range(1, 5):
            L = sorted(echoes[a][dd], key=lambda x: x[2])
            for u, v in zip(L, L[1:]):
                u[3] = min(u[3], v[2])
            layers.append([x for x in L if x[3] - x[2] >= 60]); n += len(layers[-1])
        edit(a, lambda Ls, layers=layers: layers + Ls)
    log.append(f"piano echoes: {len(src)} hits -> {n} echoes")

    # 3. whole-house pulse per bar from "He said, son" to the fill
    pm = json.load(open(os.path.join(STUDY, "measurements", "piano_repeat_map.json")))
    bars = [x["repeat"] for x in pm if x["intro"] in (25.78, 29.0, 32.22, 35.44, 38.62)]
    while bars[-1] + 3.1 < PULSE_TO:
        bars.append(round(bars[-1] + 3.1, 2))
    beats = [PULSE_FROM] + [b for b in bars if PULSE_FROM + 0.5 < b < PULSE_TO]
    for el in HOUSE:
        if el not in els:
            continue
        lvl = 45 if el == "Floodlights" else 60
        ends = beats[1:] + [PULSE_TO]
        effs = [[on(100, 0), "On", MS(b), MS(min(b + 1.3, nx)), p([WHITE], lvl)] for b, nx in zip(beats, ends)]
        edit(el, lambda Ls, effs=effs: [effs] + Ls)
    log.append(f"house pulses at {', '.join(f'{b:.2f}' for b in beats)}")

    # 2. the last drum hit: the red flag gradient flashes over everything and fades fast
    torn = open(os.path.join(SH, "Parade Torn Standard.fs")).read()
    assert "    gl_FragColor = vec4(scene,1.0);\n" in torn
    open(os.path.join(SH, "Parade Torn Flash.fs"), "w").write(
        torn.replace("    gl_FragColor = vec4(scene,1.0);\n", TORN_OVERLAY_ENV)
            .replace('"DESCRIPTION": "', '"DESCRIPTION": "FLASH OVERLAY (alpha = exp(-t/0.16)) of: ', 1))
    flash = d.fx(f"E_0FILEPICKERCTRL_IFS={SH}Parade Torn Flash.fs,E_SLIDER_Shader_Speed=100,E_TEXTCTRL_Shader_LeadIn=0")
    edit("Everything", lambda Ls: [[[flash, "Shader", MS(END_HIT), MS(END_HIT + 0.9), p([WHITE])]]] + Ls)
    log.append(f"end flash at {END_HIT}")

    d.q.save()
    for f in os.listdir(SEQ):
        if f.startswith("Welcome to the Black Parade - v13.xsq_backup_"):
            os.remove(os.path.join(SEQ, f))
    print("v13 written: " + "; ".join(log))


if __name__ == "__main__":
    main()
