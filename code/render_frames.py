#!/usr/bin/env python3
"""Draw yard frames (megatree shows as a line: yardmap stores it as a flat spiral) from a rendered .fseq (front view from xLights coordinates).
    python3 render_frames.py song.fseq out.png 6 20 39 ...   (times in seconds)"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from review_lights import layout, fseq_frames, header, BASE
import yardmap
def main(fseq, out, times):
    L = yardmap.Layout(); nch, nfr, step, first = header(fseq)
    pts, chans, spans, names = [], [], [], []
    for ctrl, base in BASE.items():
        ch = base - 1
        for name, p in L.controller(ctrl):
            st = L.m[name].get("StringType", "RGB Nodes"); grb = st.startswith("GRB")
            spans.append((name, len(pts), len(pts) + len(p)))
            for i, q in enumerate(p):
                c = ch + 3 * i - first
                chans.append((c + 1, c, c + 2) if grb else (c, c + 1, c + 2)); pts.append((q[0], q[1]))
            ch += 3 * len(p)
    pts = np.array(pts, float); chans = np.array(chans)
    want = {int(t * 1000 / step): t for t in times}; got = {}
    for f0, blk in fseq_frames(fseq):
        for fi in list(want):
            if f0 <= fi < f0 + len(blk): got[fi] = blk[fi - f0][chans]
        if len(got) == len(want): break
    W, H, pad = 900, 420, 20
    x0, x1 = pts[:, 0].min(), pts[:, 0].max(); y0, y1 = pts[:, 1].min(), pts[:, 1].max()
    sc = min((W - 2 * pad) / (x1 - x0), (H - 2 * pad) / (y1 - y0))
    xy = np.c_[pad + (pts[:, 0] - x0) * sc, H - pad - (pts[:, 1] - y0) * sc]
    tiles = []
    for fi in sorted(got):
        im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
        for (x, y), c in zip(xy, got[fi]):
            if c.max() > 10: d.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=tuple(int(v) for v in c))
        d.text((8, 6), f"{want[fi]:.1f}s", fill=(200, 200, 200)); tiles.append(im)
    cols = 2; rows = (len(tiles) + 1) // 2
    sheet = Image.new("RGB", (W * cols, H * rows))
    for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * W, (i // cols) * H))
    sheet.save(out)
if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [float(t) for t in sys.argv[3:]])
