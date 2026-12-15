#!/usr/bin/env python3
"""Decode a rendered .fseq into per-prop light features (what the yard actually did).

Needs Python 3.14+ (stdlib compression.zstd) + numpy:
    python3 review_lights.py output/review/songs.json      # all songs listed there
Writes output/review/<slug>/lights.npz with, per prop family and 25 ms frame:
    bright  mean pixel value (max of R,G,B)/255
    rise    mean positive frame-to-frame increase of pixel value (a "hit")
    change  mean |dRGB| per channel (any motion or colour change)
    lit     share of the family's pixels visibly on (max channel > 10 %)
    jump    share of the family's pixels whose value rose >= 25 % (64/255) within 50 ms (1 frame at 50 ms steps)
    rgb     mean colour (R,G,B 0..1, colour order undone)
plus fam names, pixel counts, frame step.
"""
from __future__ import annotations

import json
import os
import re
import struct
import sys

import numpy as np
from compression import zstd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "live"))
import yardmap  # noqa: E402

# absolute 1-based start channel of each controller (xlights_networks.xml order; FPP=ch 1)
BASE = {"wled-walkway": 2, "wled-house": 3602, "wled-matrix-left": 9602,
        "wled-matrix-right": 15059, "wled-trees": 19871, "wled-megatree": 25430}

from review_families import FAMILIES  # noqa: E402


def layout():
    L = yardmap.Layout()
    fam = {f: ([], [], 0) for f, _ in FAMILIES}
    rows = []
    for ctrl, base in BASE.items():
        ch = base - 1                                   # 0-based
        for name, pts in L.controller(ctrl):
            n = len(pts)
            st = L.m[name].get("StringType", "RGB Nodes")
            order = "GRB" if st.startswith("GRB") else "RGB"
            f = next((f for f, rx in FAMILIES if re.search(rx, name)), None)
            if f is None:
                raise SystemExit(f"no family for {name}")
            rows.append((name, f, ch, n, order))
            ch += 3 * n
    return rows


def fseq_frames(path: str):
    """Yield (first_frame, uint8 array [frames, channels]) blocks. FSEQ v2, zstd or none."""
    with open(path, "rb") as fh:
        hdr = fh.read(32)
        assert hdr[:4] == b"PSEQ", path
        data_off, minor, major, var_off, nch, nfr, step = struct.unpack("<HBBHIIB", hdr[4:19])
        assert major == 2, (path, major)
        ctype = hdr[20] & 0x0F
        nblk = ((hdr[20] & 0xF0) << 4) | hdr[21]
        nsparse = hdr[22]
        idx = [struct.unpack("<II", fh.read(8)) for _ in range(nblk)]
        rng = []
        for _ in range(nsparse):
            b6 = fh.read(6)
            rng.append((int.from_bytes(b6[:3], "little"), int.from_bytes(b6[3:], "little")))
        if nsparse > 1:
            # xLights writes one range per run of models that have effects; expand to the full channel width.
            # Range starts are 0-based absolute channels, the same numbering layout() uses (verified 2026-12-08:
            # WalkwayArch01 is at channel 1 there and the first range of a v1 Bad Times render is (1, 13500)).
            width = max(a + n for a, n in rng)
            def expand(arr, rng=rng, width=width):
                out = np.zeros((arr.shape[0], width), np.uint8)
                o = 0
                for a, n in rng:
                    out[:, a:a + n] = arr[:, o:o + n]; o += n
                return out
        else:
            expand = None
        fh.seek(data_off)
        if ctype == 0:
            for f0 in range(0, nfr, 500):
                k = min(500, nfr - f0)
                arr = np.frombuffer(fh.read(k * nch), np.uint8).reshape(k, nch)
                yield f0, (expand(arr) if expand else arr)
            return
        assert ctype == 1, f"compression {ctype}"
        f_done = 0
        for i, (f0, ln) in enumerate(idx):
            if ln == 0:
                continue
            raw = zstd.decompress(fh.read(ln))
            k = len(raw) // nch
            arr = np.frombuffer(raw[:k * nch], np.uint8).reshape(k, nch)
            yield f_done, (expand(arr) if expand else arr)
            f_done += k
    return


def header(path):
    """(channels stored per frame, frames, step ms, 0-based absolute channel of stored channel 0)."""
    with open(path, "rb") as fh:
        hdr = fh.read(32)
        _, _, _, _, nch, nfr, step = struct.unpack("<HBBHIIB", hdr[4:19])
        nblk = ((hdr[20] & 0xF0) << 4) | hdr[21]
        first = 0
        if hdr[22]:
            fh.seek(32 + 8 * nblk)
            b = fh.read(6)
            first, nch = int.from_bytes(b[:3], "little"), int.from_bytes(b[3:], "little")
            if hdr[22] > 1:                      # fseq_frames expands multi-range files to the full width
                rng = [(first, nch)]
                for _ in range(hdr[22] - 1):
                    b = fh.read(6)
                    rng.append((int.from_bytes(b[:3], "little"), int.from_bytes(b[3:], "little")))
                first, nch = 0, max(a + n for a, n in rng)
    return nch, nfr, step, first


def analyse(fseq: str, rows) -> dict:
    nch, nfr, step, first = header(fseq)
    fams = [f for f, _ in FAMILIES]
    # per-family channel index arrays in R,G,B (colour order undone)
    sel = {f: [] for f in fams}
    for name, f, ch, n, order in rows:
        c = ch - first + 3 * np.arange(n)
        r, g, b = (c + 1, c, c + 2) if order == "GRB" else (c, c + 1, c + 2)
        sel[f].append(np.stack([r, g, b], 1))
    sel = {f: np.concatenate(v) for f, v in sel.items() if v}
    fams = [f for f in fams if f in sel]
    F = len(fams)
    bright = np.zeros((F, nfr), np.float32)
    rise = np.zeros((F, nfr), np.float32)
    change = np.zeros((F, nfr), np.float32)
    rgb = np.zeros((F, nfr, 3), np.float32)
    lit = np.zeros((F, nfr), np.float32)
    jump = np.zeros((F, nfr), np.float32)
    dj = max(1, int(round(50 / step)))                     # frames in 50 ms
    prev = None
    prev_v = None
    for f0, blk in fseq_frames(fseq):
        if blk.shape[1] < nch:
            raise SystemExit("short frame")
        k = blk.shape[0]
        if f0 + k > nfr:
            k = nfr - f0
            blk = blk[:k]
        for i, f in enumerate(fams):
            px = blk[:, sel[f]].astype(np.int16)          # [k, n, 3]
            v = px.max(axis=2)                              # [k, n]
            p0 = prev[f] if prev is not None else np.zeros_like(px[:1])
            allpx = np.concatenate([p0, px], 0)
            dv = np.diff(allpx.max(axis=2), axis=0)
            bright[i, f0:f0 + k] = v.mean(1) / 255
            lit[i, f0:f0 + k] = (v > 25).mean(1)          # share of pixels visibly on (>10 %)
            pv = prev_v[f] if prev_v is not None else np.zeros((dj, v.shape[1]), np.int16)
            vv = np.concatenate([pv, v], 0)
            jump[i, f0:f0 + k] = ((vv[dj:] - vv[:-dj]) >= 64).mean(1)   # share of pixels rising >= 25 % within 50 ms
            rise[i, f0:f0 + k] = np.clip(dv, 0, None).mean(1) / 255
            change[i, f0:f0 + k] = np.abs(np.diff(allpx, axis=0)).mean((1, 2)) / 255
            rgb[i, f0:f0 + k] = px.mean(1) / 255
        prev = {f: blk[-1:, sel[f]].astype(np.int16) for f in fams}
        prev_v = {f: blk[-dj:, sel[f]].astype(np.int16).max(axis=2) for f in fams}
    npx = np.array([len(sel[f]) for f in fams])
    return dict(fams=np.array(fams), npx=npx, step=step, bright=bright, rise=rise,
                change=change, rgb=rgb, lit=lit, jump=jump)


def slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")[:60]


def main():
    songs = json.load(open(sys.argv[1]))
    only = sys.argv[2:]
    rows = layout()
    for s in songs:
        if only and not any(o.lower() in s["name"].lower() for o in only):
            continue
        out = os.path.join(HERE, "output", "review", slug(s["name"]), "lights.npz")
        if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(s["fseq"]):
            print("cached", s["name"]); continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        r = analyse(s["fseq"], rows)
        np.savez_compressed(out, **r)
        print(f"{s['name'][:50]:50} frames={r['bright'].shape[1]} step={r['step']}ms", flush=True)


if __name__ == "__main__":
    main()
