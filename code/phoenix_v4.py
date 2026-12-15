#!/usr/bin/env python3
"""The Phoenix v4 (the owner's notes on v3, 2026-12-05). Starts from v3 AS THE OWNER SAVED IT (his edits kept).

the owner on v3: front trees and dancing arches "great"; his own edits: Whole House Twinkle -> "Black Cherry Cosmos" shader
(intro..break 1 and verse 2), and in verse 2 the megatree's beat chases replaced by Black Cherry Cosmos (Average) over
Plasma Sparkle (Layered). "As for the chorus, it's still way too much ... the rest of the house is still spazzy. Keep
the walkway arches as they are but slow down everything else. The single strand effect on the matrix and tree is kind
of lame. The beat is great to emphasize but we need a different effect."

  1. Replicate the owner's verse-2 megatree treatment in verse 1 (14.75-29.35): beat chases out, his two shaders in, in
     verse-1 colours (his verse-2 palette was the section's bed + accent, so verse 1 gets indigo/steel/ember).
  2. Choruses and the builds into them: every beat-rate effect on the house and yard (except the walkway arches, the
     front props, the tree and matrices) becomes bar-rate: one effect per group of bars, stretched to fill it, so a
     chase sweeps slowly and a ring opens slowly. House lines, meteor tubes, spiral trees: 2 bars; small props
     (spinners, presents, wreath) too, as the owner asked for everything else to slow down.
  3. Megatree beat: the SingleStrand chases become short Spirals hits (3 arms, 3D, fading out over most of the beat,
     turning the other way each beat): textured, never a solid block, and not a ring.
  4. Matrices mimic the tree again: their tree-copy layers are rebuilt from the final megatree (so they get the owner's
     shaders and the spiral beats), cut wherever the matrices' own chorus media plays.

    python3 code/phoenix_v4.py      # writes christmas/sequences/Fall Out Boy - The Phoenix v4.xsq
"""
import copy, os, re, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phoenix_v2 import INDIGO, STEEL, EMBER, spans  # noqa: E402
from import_phoenix import SEQ  # noqa: E402

SRC = os.path.join(SEQ, "Fall Out Boy - The Phoenix v3.xsq")
OUT = os.path.join(SEQ, "Fall Out Boy - The Phoenix v4.xsq")
CHORUSES = [(42.3, 57.8), (57.8, 86.7), (103.2, 118.65), (118.65, 147.5), (190.0, 234.5)]
SLOW = {"Horizontals": 2, "Roof Line": 2, "House Outlines": 2, "Windows": 2, "Meteor Tubes": 2, "Spiral Trees": 2,
        "Snowflakes": 2, "TreeStars": 2, "Presents": 2, "Wreath Mailbox": 2}
SHORT = 1.6                       # an effect shorter than this (s) is a beat-rate effect
V1 = (14.75, 29.35)
SPIRAL = ("E_CHECKBOX_Spirals_3D=1,E_CHECKBOX_Spirals_Blend=1,E_CHECKBOX_Spirals_Grow=0,E_CHECKBOX_Spirals_Shrink=0,"
          "E_SLIDER_Spirals_Count=3,E_SLIDER_Spirals_Rotation=25,E_SLIDER_Spirals_Thickness=35,"
          "E_TEXTCTRL_Spirals_Movement={mv},T_TEXTCTRL_Fadeout={fo:.2f}")


def snap(ms):
    return int(round(ms / 50.0)) * 50


def main():
    if os.path.exists(OUT):
        raise SystemExit(f"{OUT} exists - delete it first")
    tree = ET.parse(SRC)
    root = tree.getroot()
    edb, cps = root.find("EffectDB"), root.find("ColorPalettes")
    DB = [e.text or "" for e in edb]
    PL = [p.text or "" for p in cps]
    dbi = {s: i for i, s in enumerate(DB)}
    pli = {s: i for i, s in enumerate(PL)}

    def db_index(s):
        if s not in dbi:
            ET.SubElement(edb, "Effect").text = s; dbi[s] = len(edb) - 1; DB.append(s)
        return dbi[s]

    def pal_index(s):
        if s not in pli:
            ET.SubElement(cps, "ColorPalette").text = s; pli[s] = len(cps) - 1; PL.append(s)
        return pli[s]

    ee = root.find("ElementEffects")
    bars = sorted(int(e.get("startTime")) for el in ee if el.get("name") == "Bars" for l in el for e in l)
    E = {el.get("name"): el for el in ee if el.get("type") == "model"}
    log = []

    def t(e, k):
        return int(e.get(k))

    # ---- 1. verse 1 megatree = the owner's verse 2 treatment
    tl = E["Tree"].findall("EffectLayer")
    src = {}
    for li, lay in enumerate(tl):
        for e in lay:
            if e.get("name") == "Shader" and t(e, "startTime") == 86700:
                src[li] = e
    assert set(src) == {0, 1}, src
    n = 0
    for lay in tl:
        for e in list(lay):
            if e.get("name") == "SingleStrand" and V1[0] * 1000 <= t(e, "startTime") < V1[1] * 1000:
                lay.remove(e); n += 1
    for li, e in src.items():
        if any(t(x, "startTime") < V1[1] * 1000 and t(x, "endTime") > V1[0] * 1000 for x in tl[li]):
            raise SystemExit(f"tree layer {li} busy in verse 1")
        ne = copy.deepcopy(e)
        ne.attrib.pop("id", None)
        ne.set("startTime", str(snap(V1[0] * 1000))); ne.set("endTime", str(snap(V1[1] * 1000)))
        p = PL[int(e.get("palette"))]
        for slot, c in zip((1, 2, 3), (INDIGO, STEEL, EMBER)):
            p = re.sub(rf"C_BUTTON_Palette{slot}=#\w+", f"C_BUTTON_Palette{slot}={c}", p)
        ne.set("palette", str(pal_index(p)))
        tl[li].append(ne)
        tl[li][:] = sorted(tl[li], key=lambda x: t(x, "startTime"))
    log.append(f"verse 1 tree: {n} chases out, the owner's 2 shaders in")

    # ---- 2. choruses: beat-rate -> bar-rate on the house and yard
    for name, nb in SLOW.items():
        before = after = 0
        for lay in E[name].findall("EffectLayer"):
            for a, b in CHORUSES:
                A, B = a * 1000, b * 1000
                inwin = [e for e in lay if A <= t(e, "startTime") < B and t(e, "endTime") - t(e, "startTime") < SHORT * 1000]
                if not inwin:
                    continue
                inwin.sort(key=lambda e: t(e, "startTime"))
                wb = [x for x in bars if A - 200 <= x < B - 200]
                groups = {}
                for e in inwin:
                    k = sum(1 for x in wb if x <= t(e, "startTime") + 100) // nb
                    groups.setdefault(k, []).append(e)
                keep = [g[0] for _, g in sorted(groups.items())]
                for e in inwin:
                    if e not in keep:
                        lay.remove(e)
                others = [e for e in lay if e not in inwin]
                for i, e in enumerate(keep):
                    s0 = t(e, "startTime")
                    nxt = t(keep[i + 1], "startTime") if i + 1 < len(keep) else int(B)
                    k_end = [x for x in wb if x > s0 + 100]
                    gend = k_end[nb - 1] if len(k_end) >= nb else int(B)
                    end = min(nxt, gend, int(B))
                    blockers = [t(o, "startTime") for o in others if s0 < t(o, "startTime") < end]
                    end = min([end] + blockers)
                    e.set("endTime", str(max(t(e, "endTime"), end)))
                before += len(inwin); after += len(keep)
        log.append(f"{name}: chorus beat effects {before} -> {after} ({nb} bar{'s' * (nb > 1)} each)")

    # ---- 3. megatree beat chases -> spiral hits
    n = 0
    for lay in E["Tree"].findall("EffectLayer"):
        dirn = 1
        for e in lay:
            if e.get("name") != "SingleStrand":
                continue
            d = (t(e, "endTime") - t(e, "startTime")) / 1000
            keys = [kv for kv in DB[int(e.get("ref"))].split(",") if kv[:2] in ("B_", "T_") and "Fade" not in kv]
            st = ",".join(keys + [SPIRAL.format(mv=f"{0.35 * dirn:.2f}", fo=max(0.15, 0.7 * d))])
            e.set("name", "Spirals"); e.set("ref", str(db_index(st)))
            dirn = -dirn; n += 1
    log.append(f"tree: {n} beat chases -> spiral hits")
    # under the hits, a dim slow spiral wherever they run, so each beat pumps up from a glow instead of from black
    beats = [e for lay in E["Tree"].findall("EffectLayer") for e in lay if e.get("name") == "Spirals"]
    bed = ET.SubElement(E["Tree"], "EffectLayer")
    for a, b in spans(beats, gap=1.0):
        first = min((e for e in beats if t(e, "startTime") >= a), key=lambda e: t(e, "startTime"))
        p = re.sub(r",?C_SLIDER_Brightness=\d+", "", PL[int(first.get("palette"))]) + ",C_SLIDER_Brightness=30"
        keys = [kv for kv in DB[int(first.get("ref"))].split(",") if not kv.startswith(("E_TEXTCTRL_Spirals_Movement", "T_TEXTCTRL_Fade"))]
        st = ",".join(keys + [f"E_TEXTCTRL_Spirals_Movement={(b - a) / 1000 / 8:.2f}"])
        ET.SubElement(bed, "Effect", ref=str(db_index(st)), name="Spirals", startTime=str(a), endTime=str(b),
                      palette=str(pal_index(p)))
    log.append(f"tree: dim spiral bed under the hits, {len(bed)} spans")

    # ---- 4. matrices copy the final megatree under their own media
    for m in ("BushMatrix01", "BushMatrix02"):
        lays = E[m].findall("EffectLayer")
        media_lays = lays[:2]                                   # vendor garage matrix: 2 layers (pictures/shaders, video)
        assert not any(e.get("name") == "SingleStrand" for l in media_lays for e in l), m
        media = spans([e for l in media_lays for e in l], gap=0.6)
        for lay in lays[2:]:
            E[m].remove(lay)
        for lay in E["Tree"].findall("EffectLayer"):
            nl = copy.deepcopy(lay)
            for e in list(nl):
                e.attrib.pop("id", None)
                a, b = t(e, "startTime"), t(e, "endTime")
                for ma, mb in media:
                    if a < mb and b > ma:
                        if a >= ma and b <= mb:
                            nl.remove(e); break
                        if a < ma:
                            e.set("endTime", str(ma)); b = ma
                        else:
                            e.set("startTime", str(mb)); a = mb
                if b - a < 100 and e in list(nl):
                    nl.remove(e)
            if len(nl):
                E[m].append(nl)
        log.append(f"{m}: media spans {len(media)}, tree copy layers {len(E[m].findall('EffectLayer')) - 2}")

    root.find("head").find("author").text = "Daniel Moore (imported, recoloured, front props calmed, choruses slowed)"
    ET.indent(tree, "  ")
    tree.write(OUT, encoding="UTF-8", xml_declaration=True)
    print("wrote", OUT); print("\n".join(log))


if __name__ == "__main__":
    main()
