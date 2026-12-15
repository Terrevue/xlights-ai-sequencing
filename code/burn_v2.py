#!/usr/bin/env python3
"""Burn (Papa Roach) v2: sequenced in passes (the owner's notes on v1, 2026-12-04).

  Pass 1  FLOW     one song-long layer that shows the whole arc: "heat". Flames, colour temperature and the number of
                   burning props grow with it; a fuse runs down the walkway tunnel from the breakdown to the bridge.
  Pass 2  THEMES   one bed per section and prop, never static (candle flicker, slow chases, plasma, breathing washes).
  Pass 3  MAJOR    each section's dominant element, measured from the stems (stem level relative to the mix), gets
                   the most visible props: e.g. the kick rolls of "I never was a part of you" hit the house, floods,
                   matrices and tree flames; the build's double-kick gallop speeds the fuse and the house chase.
  Pass 4  MINOR    song-specific accents: the eyes opening ("something inside of me has opened up its eyes"), the eyes
                   looking down ("I look down there where you're standing"), lightning on "screams", flames leaping on
                   every "burn", the bridge's "I am ..." lines answered left/right by the two matrices.
  Pass 5  EDGES    stops, the BURN ending, the hard stop.

Every major hit snaps to the measured onset it belongs to (+-120 ms). Roles still respect the stem masks (a prop whose
part stopped goes dark). Matrices follow the tree only where the song says so.

    python3 code/burn_v2.py           # writes christmas/sequences/Burn - v2.xsq
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import burn_v1 as V1  # noqa: E402  (measurements, masks, phrases, sections, intro notes)
from xsq_writer import SequenceBuilder  # noqa: E402
from xsq_timing import TimingTrack, marks_from_times, marks_from_spans  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "christmas", "sequences", "Burn - v2.xsq")
IMG = os.path.join(ROOT, "christmas", "sequences", "Images", "Burn")
DUR, SECTIONS, BARS, ONS, WORDS, PHRASES = V1.DUR, V1.SECTIONS, V1.BARS, V1.ONS, V1.WORDS, V1.PHRASES
M_GUITAR, M_BASS, M_DRUMS, M_VOX, M_OTHER, M_BAND = V1.M_GUITAR, V1.M_BASS, V1.M_DRUMS, V1.M_VOX, V1.M_OTHER, V1.M_BAND
clip, section, in_mask = V1.clip, V1.section, V1.in_mask

BLUE, ICE, STEEL, WHITE = "#0030FF", "#9CB4FF", "#4060A0", "#FFFFFF"
ARCH = [f"WalkwayArch{i:02d}" for i in range(1, 13)]

# ---------------------------------------------------------------- timing grid: major hits land on measured onsets
KICKS = [o for o in ONS["kick"]]
GRID = sorted({round(o["t"], 3) for o in ONS["kick"] if o["strength"] >= 0.45} |
              {round(o["t"], 3) for o in ONS["guitar"]} | {round(o["t"], 3) for o in ONS["snare"] if o["strength"] >= 0.5})
VGRID = sorted(o["t"] for o in ONS["vocal_onsets"])


def snap(t, grid=GRID, tol=0.12):
    if not grid:
        return t
    i = int(np.searchsorted(grid, t))
    c = [g for g in grid[max(0, i - 1):i + 1] if abs(g - t) <= tol]
    return min(c, key=lambda g: abs(g - t)) if c else t


SNAPS = []


def hit(t, grid=GRID, tol=0.12):
    s = snap(t, grid, tol)
    SNAPS.append((round(t, 3), round(s, 3)))
    return s


# ---------------------------------------------------------------- pass 1: the heat curve (song-level flow)
HEAT = {"Intro A": (0.03, 0.05), "Intro riff": (0.25, 0.3), "Verse 1": (0.12, 0.18), "Pre-chorus": (0.2, 0.32),
        "Chorus 1": (0.45, 0.55), "Verse 2": (0.25, 0.3), "Chorus 2": (0.55, 0.65), "Stops": (0.62, 0.62),
        "Breakdown": (0.2, 0.3), "Stop-start": (0.32, 0.45), "Build": (0.5, 0.88), "Bridge": (0.9, 1.0),
        "BURN": (1.0, 1.0), "Outro": (0.25, 0.0)}


def heat(t):
    for a, b, name, _ in SECTIONS:
        if a <= t < b:
            h0, h1 = HEAT[name]
            return h0 + (h1 - h0) * (t - a) / (b - a)
    return 0.0


def fire_cols(h):
    """Colour temperature rises with heat: ember red -> red/orange -> orange/amber -> amber/white-hot."""
    if h < 0.3: return ["#8A0000", "#FF0000"]
    if h < 0.55: return ["#FF0000", "#FF3000"]
    if h < 0.8: return ["#FF2800", "#FF7000"]
    return ["#FF6000", "#FFB040"]


# ---------------------------------------------------------------- effect strings (from the owner's own sequences; see studies/playbook/effects_reference.md)
PM = "B_CHOICE_BufferStyle=Per Model Default,"
FIRE = "E_CHECKBOX_Fire_GrowWithMusic=0,E_CHOICE_Fire_Location=Bottom,E_SLIDER_Fire_Height={h},E_SLIDER_Fire_HueShift=0,E_TEXTCTRL_Fire_GrowthCycles=0.0"
FIRE_RAMP = ("E_CHECKBOX_Fire_GrowWithMusic=0,E_CHOICE_Fire_Location=Bottom,E_SLIDER_Fire_HueShift=0,E_TEXTCTRL_Fire_GrowthCycles=0.0,"
             "E_VALUECURVE_Fire_Height=Active=TRUE|Id=ID_VALUECURVE_Fire_Height|Type=Ramp|Min=1.00|Max=100.00|P1={h0:.2f}|P2={h1:.2f}|RV=TRUE|")
CANDLE = "E_CHECKBOX_PerNode=1,E_TEXTCTRL_Candle_FlameAgility={ag},E_TEXTCTRL_Candle_WindBaseline=120,E_TEXTCTRL_Candle_WindCalmness=3,E_TEXTCTRL_Candle_WindVariability=3"
CHASE = ("E_CHECKBOX_Chase_Group_All=0,E_CHOICE_Chase_Type1={typ},E_CHOICE_Fade_Type=Head and Tail,E_CHOICE_SingleStrand_Colors=Palette,"
         "E_CHOICE_Skips_Direction=Left,E_NOTEBOOK_SSEFFECT_TYPE=Chase,E_SLIDER_Color_Mix1={mix},E_SLIDER_Number_Chases={n},E_SLIDER_Skips_Advance=0,"
         "E_SLIDER_Skips_BandSize=1,E_SLIDER_Skips_SkipSize=1,E_SLIDER_Skips_StartPos=1,E_TEXTCTRL_Chase_Rotations={rot:.2f}")
PLASMA = "E_CHOICE_Plasma_Color=Normal,E_SLIDER_Plasma_Line_Density=1,E_SLIDER_Plasma_Speed={sp},E_SLIDER_Plasma_Style=1"
LIGHTNING = ("E_CHECKBOX_ForkedLightning=1,E_CHOICE_Lightning_Direction=Down,E_SLIDER_Lightning_BOTX=0,E_SLIDER_Lightning_TopX=0,"
             "E_SLIDER_Lightning_TopY=0,E_SLIDER_Number_Bolts=12,E_SLIDER_Number_Segments=6")
METEORS = ("E_CHECKBOX_Meteors_UseMusic=0,E_CHOICE_Meteors_Effect={d},E_CHOICE_Meteors_Type=Palette,E_SLIDER_Meteors_Count={n},"
           "E_SLIDER_Meteors_Length={L},E_SLIDER_Meteors_Speed={sp},E_SLIDER_Meteors_Swirl_Intensity=0")
ON = "E_TEXTCTRL_Eff_On_Start={s},E_TEXTCTRL_Eff_On_End={e},E_TEXTCTRL_On_Cycles=1.00"
WASH = "E_CHECKBOX_ColorWash_HFade=0,E_CHECKBOX_ColorWash_VFade=0,E_TEXTCTRL_ColorWash_Cycles=1.0"
TWINKLE = "E_CHECKBOX_Twinkle_ReRandom=1,E_CHECKBOX_Twinkle_Strobe=0,E_CHOICE_Twinkle_Style=New Render Method,E_SLIDER_Twinkle_Count={n},E_SLIDER_Twinkle_Steps=20"
PICT = ("E_CHECKBOX_LoopGIF=0,E_CHECKBOX_Pictures_PixelOffsets=0,E_CHECKBOX_Pictures_Shimmer=0,E_CHECKBOX_Pictures_TransparentBlack=1,"
        "E_TEXTCTRL_Pictures_TransparentBlack=0,E_CHECKBOX_Pictures_WrapX=0,E_CHECKBOX_SuppressGIFBackground=1,E_CHOICE_Pictures_Direction=none,"
        "E_CHOICE_Scaling=Scale To Fit,E_FILEPICKER_Pictures_Filename={f},E_SLIDER_PicturesXC=0,E_SLIDER_PicturesYC=0,E_SLIDER_Pictures_EndScale=100,"
        "E_SLIDER_Pictures_StartScale=100,E_TEXTCTRL_Pictures_FrameRateAdj=1.0,E_TEXTCTRL_Pictures_Speed=1.0")


def pal(colors, br=100, ramp=None):
    p = ",".join(f"C_BUTTON_Palette{i + 1}={c},C_CHECKBOX_Palette{i + 1}=1" for i, c in enumerate(colors))
    if ramp:
        return p + f",C_VALUECURVE_Brightness=Active=TRUE|Id=ID_VALUECURVE_Brightness|Type=Ramp|Min=0.00|Max=400.00|P1={ramp[0]:.2f}|P2={ramp[1]:.2f}|RV=TRUE|"
    return p + f",C_SLIDER_Brightness={int(round(br))}"


def fades(fi=0.0, fo=0.0):
    s = ([f"T_TEXTCTRL_Fadein={fi:.2f}"] if fi > 0 else []) + ([f"T_TEXTCTRL_Fadeout={fo:.2f}"] if fo > 0 else [])
    return ("," + ",".join(s)) if s else ""


B = SequenceBuilder()
PEND, CLIPPED, DROPPED = {}, [], []


def add(el, layer, name, st, p, a, b):
    if b - a >= 0.05:
        PEND.setdefault((el, layer), []).append([a, b, name, st, p])


def flush():
    for (el, layer), L in PEND.items():
        L.sort(key=lambda x: x[0])
        for i, (a, b, name, st, p) in enumerate(L):
            if i + 1 < len(L) and L[i + 1][0] < b:
                CLIPPED.append((el, round(a, 2))); b = L[i + 1][0]
            if b - a < 0.05 or not B.add_effect(el, layer, name, st, p, a * 1000, b * 1000):
                DROPPED.append((el, layer, name, round(a, 2)))


def sec(name):
    return next((a, b) for a, b, n, _ in SECTIONS if n == name)


def bars_in(a, b):
    return [(x, y) for x, y in zip(BARS, BARS[1:] + [DUR]) if a - 0.05 <= x < b]


def kicks(a, b, smin=0.3):
    return [o["t"] for o in KICKS if a <= o["t"] < b and o["strength"] >= smin]


LOG = []
# layers: 4 heat bed, 3 section theme, 2 major element, 1 minor accents, 0 edges/hits


# ================================================================ PASS 1: FLOW (heat)
def pass_flow():
    # the tree's inner fire: present from the intro riff on, height and colour follow heat, only while the band plays
    for a, b, name, world in SECTIONS:
        if name in ("Intro A", "BURN"):
            continue
        h0, h1 = heat(a), heat(b - 0.01)
        for s, e, fo in clip(a, b, M_BAND):
            k0, k1 = heat(s), heat(e - 0.01)
            add("Tree", 4, "Fire", FIRE_RAMP.format(h0=12 + 70 * k0, h1=12 + 70 * k1) + fades(0.3 if s > a + 0.05 else 0.05, max(fo, 0.2)),
                pal(fire_cols(k0), ramp=(35 + 55 * k0, 35 + 55 * k1)), s, e)
    # embers rising up the icicles: count grows with heat; cold sections drift down slowly (the pad)
    for a, b, name, world in SECTIONS:
        if name in ("BURN",):
            continue
        for s, e, fo in clip(a, b, M_BAND if name != "Intro A" else [(0.3, 4.9)]):
            h = heat(s)
            if world == "cold":
                add("Meteor Tubes", 4, "Meteors", PM + METEORS.format(d="Down", n=4, L=40, sp=6) + fades(0.5, max(fo, 0.4)), pal([ICE, BLUE], 30), s, e)
            else:
                add("Meteor Tubes", 4, "Meteors", PM + METEORS.format(d="Up", n=int(6 + 20 * h), L=45, sp=int(6 + 10 * h)) + fades(0.4, max(fo, 0.3)),
                    pal(fire_cols(h), 50 + 50 * h), s, e)
    # THE FUSE: the walkway arches catch fire one by one, front to back, from the breakdown to the bridge.
    # arch 1 at the breakdown; arches 2-5 on the four stop-start hits; arches 6-12 on the build's kicks, accelerating.
    hits = [hit(t) for t in (105.13, 107.98, 110.88, 113.8)]
    a6, a12 = 117.0, 127.6
    acc = [a6 + (a12 - a6) * (1 - (1 - k / 6) ** 1.6) for k in range(7)]     # spacing shrinks: the gallop speeds up
    ign = [hit(93.53)] + hits + [snap(t, sorted(kicks(116.5, 128.2, 0.5)), 0.35) for t in acc]
    for k, (arch, t0) in enumerate(zip(ARCH, ign)):
        # smoulder -> flame; flames grow with heat until the bridge; out in reverse during the outro
        out_t = 166.0 - k * 0.7
        add(arch, 3, "Fire", FIRE_RAMP.format(h0=25, h1=55) + fades(0.15, 0), pal(fire_cols(heat(t0)), ramp=(45, 70)), t0, 128.2)
        add(arch, 3, "Fire", FIRE.format(h=75) + fades(0, 0.1), pal(fire_cols(0.95), 85), 128.2, 151.85)
        add(arch, 3, "Fire", FIRE_RAMP.format(h0=45, h1=15) + fades(0, 0.6), pal(fire_cols(0.25), ramp=(55, 10)), 156.83, out_t)
        add(arch, 1, "On", ON.format(s=100, e=0), pal(["#FFB040"], 100), t0, t0 + 0.35)    # the moment it catches
    LOG.append("fuse ignitions: " + ", ".join(f"{t:.2f}" for t in ign))
    return ign


# ================================================================ PASS 2: THEMES (never static)
def pass_themes():
    # Intro A: a lone clean guitar. Each note lights one arch (pitch -> depth) and fades.
    for t, k in V1.intro_notes():
        add(ARCH[k], 1, "On", ON.format(s=100, e=0), pal([ICE], 40), t, t + 0.4)
    # Matrices = "the world" in the cold sections: slow cold plasma (one screen across both)
    for name in ("Intro riff", "Verse 1", "Pre-chorus", "Verse 2"):
        a, b = sec(name)
        cols = {"Pre-chorus": [BLUE, "#A00030"], "Intro riff": [STEEL, "#600010"]}.get(name, [BLUE, STEEL])
        for s, e, fo in clip(a, b, M_BAND):
            add("BushMatrix", 3, "Plasma", PLASMA.format(sp=35) + fades(0.4, max(fo, 0.3)), pal(cols, 30 if name != "Verse 1" else 22), s, e)
    # Matrices burn in the fire sections (each its own buffer; heat-driven), smoke in the breakdown
    for name in ("Chorus 1", "Chorus 2", "Build", "Bridge"):
        a, b = sec(name)
        for s, e, fo in clip(a, b, M_BAND):
            k0, k1 = heat(s), heat(e - 0.01)
            add("BushMatrix", 3, "Fire", PM + FIRE_RAMP.format(h0=25 + 60 * k0, h1=25 + 60 * k1) + fades(0.2, max(fo, 0.15)),
                pal(fire_cols(k0), ramp=(45 + 45 * k0, 45 + 45 * k1)), s, e)
    for name in ("Breakdown", "Stop-start"):
        a, b = sec(name)
        for s, e, fo in clip(a, b, M_BAND):
            add("BushMatrix", 3, "Plasma", PLASMA.format(sp=25) + fades(0.5, max(fo, 0.3)), pal(["#300000", "#900000"], 25), s, e)
    # House outlines: an ember flicker under everything that is "on fire"; a slow blue drift when it's the cold world
    for a, b, name, world in SECTIONS:
        if name in ("Intro A", "BURN"):
            continue
        h = heat(a)
        for s, e, fo in clip(a, b, M_BAND):
            if world == "cold":
                n_bars = max(1, len(bars_in(s, e)))
                add("House Outlines", 3, "SingleStrand", CHASE.format(typ="Left-Right", mix=50, n=1, rot=n_bars / 2) + fades(0.4, max(fo, 0.3)),
                    pal([BLUE, ICE], 22), s, e)
            else:
                add("House Outlines", 3, "Candle", CANDLE.format(ag=4 if h > 0.5 else 2) + fades(0.3, max(fo, 0.2)), pal(fire_cols(h), 15 + 40 * h), s, e)
    # Floods = bass: one wash per bar that breathes (starts at the bar's level, eases to 60 % of it)
    for x, y in zip(BARS, BARS[1:] + [DUR]):
        name, world = section(x)
        if name in ("Intro A",):
            continue
        rel = float(np.clip((V1.level("bass", x, y) + 30) / 18, 0.3, 1.0))
        lv = (18 + 55 * heat(x)) * rel
        cols = [BLUE] if world == "cold" else fire_cols(heat(x))[:1]
        for s, e, fo in clip(x, y, M_BASS):
            add("Floodlights", 3, "Color Wash", WASH + fades(0, fo), pal(cols, ramp=(lv, lv * 0.6)), s, e)


# ================================================================ PASS 3: MAJOR elements per section
def pass_major(ign):
    # Intro riff + choruses: the guitar riff runs along the house, one chase per bar, direction turns each 4-bar phrase
    for name in ("Intro riff", "Chorus 1", "Chorus 2", "Bridge"):
        a, b = sec(name)
        for i, (x, y) in enumerate(bars_in(a, b)):
            typ = ["Left-Right", "Right-Left", "From Middle", "To Middle"][(i // 4) % 4]
            y = min(y, b)
            for s, e, fo in clip(x, y, M_GUITAR):
                h = heat(s)
                add("House Outlines", 2, "SingleStrand", CHASE.format(typ=typ, mix=35, n=2, rot=(e - s) / (y - x)) + fades(0, fo),
                    pal(fire_cols(h)[::-1], 40 + 50 * h), s, e)
    # Verses: the bass is the groove (stem -1.4 dB vs mix) -> floods breathe harder (pass 2) and the small props take the kick
    # Pre-chorus + verse 2: guitar stabs hit the house (snapped)
    for o in ONS["guitar"]:
        t = o["t"]
        name, world = section(t)
        if name in ("Pre-chorus", "Verse 2"):
            add("House Outlines", 1, "On", ON.format(s=100, e=0), pal(["#FF2000"] if name == "Pre-chorus" else [ICE], 70), t, t + 0.4)
    # Stops 89.0-90.6: the drums are the whole sound (-1.2 dB) -> every kick punches the floods, house and tree
    for t in kicks(89.0, 90.62, 0.3):
        add("Floodlights", 0, "On", ON.format(s=100, e=10), pal(["#FF2000"]), t, t + 0.18)
        add("House Outlines", 0, "On", ON.format(s=90, e=0), pal(["#FF3000"]), t, t + 0.18)
        add("Tree", 2, "Fire", FIRE.format(h=70), pal(fire_cols(0.65), ramp=(90, 12)), t, t + 0.16)
    # Stop-start: each band hit carries a 5-stroke kick roll; the roll IS the section -> it hits the house, floods,
    # matrices (flames jolt per stroke) and the tree; the gaps keep bass (floods breathing) and voice (tree)
    for t0 in (105.13, 107.98, 110.88, 113.8):
        roll = [k for k in kicks(t0 - 0.05, t0 + 0.85, 0.25)]
        for j, t in enumerate(roll):
            lv = 100 - 12 * j
            add("House Outlines", 0, "On", ON.format(s=lv, e=10), pal(["#FF4000"]), t, t + 0.17)
            add("Floodlights", 0, "On", ON.format(s=lv, e=20), pal(["#FF2000"]), t, t + 0.17)
            add("BushMatrix", 2, "Fire", PM + FIRE.format(h=90 - 10 * j), pal(fire_cols(0.6), ramp=(lv, 12)), t, t + 0.17)
            add("Tree", 2, "Fire", FIRE.format(h=85 - 8 * j), pal(fire_cols(0.6), ramp=(lv, 12)), t, t + 0.17)
            add("Presents", 0, "On", ON.format(s=100, e=0), pal(["#FF2000"]), t, t + 0.15)
    LOG.append("kick rolls: " + ", ".join(str(len(kicks(t0 - 0.05, t0 + 0.85, 0.25))) for t0 in (105.13, 107.98, 110.88, 113.8)))
    # Build: the double-kick gallop speeds up -> the house chase speeds up bar by bar, walkway/sidewalk run toward the
    # house on every strong kick, the front trees catch fire at the half-way line
    a, b = sec("Build")
    bl = bars_in(a, b)
    for i, (x, y) in enumerate(bl):
        y = min(y, b)
        for s, e, fo in clip(x, y, M_BAND):
            add("House Outlines", 2, "SingleStrand", CHASE.format(typ="From Middle", mix=30, n=2 + i // 2, rot=(1 + 2.0 * i / len(bl)) * (e - s) / (y - x)) + fades(0, fo),
                pal(fire_cols(heat(s))[::-1], 50 + 40 * i / len(bl)), s, e)
    for t in kicks(119.0, 128.2, 0.5):
        add("Walkway and Sidewalk", 1, "SingleStrand", CHASE.format(typ="Left-Right", mix=40, n=1, rot=1.0), pal(fire_cols(heat(t))[::-1], 70), t, t + 0.3)
    for s, e, fo in clip(122.5, 151.9, M_GUITAR):
        add("Front Tree Lines", 2, "Fire", PM + FIRE.format(h=60) + fades(0.4, fo), pal(fire_cols(heat(s)), 70), s, e)
    for s, e, fo in clip(70.5, 89.0, M_GUITAR):        # chorus 2's return difference: the bigger synth + front trees
        add("Front Tree Lines", 2, "Fire", PM + FIRE.format(h=45) + fades(0.4, fo), pal(fire_cols(0.6), 55), s, e)
    # Bridge (peak): the whole yard burns; spiral trees, garlands, wreath only here
    a, b = sec("Bridge")
    for s, e, fo in clip(a, b, M_BAND):
        add("Spiral Trees", 2, "Twinkle", PM + TWINKLE.format(n=45) + fades(0.3, fo), pal(fire_cols(0.95), 75), s, e)
        add("Garland", 2, "Candle", CANDLE.format(ag=6) + fades(0.3, fo), pal(fire_cols(0.95), 70), s, e)
        add("Wreath Mailbox", 2, "Candle", CANDLE.format(ag=6) + fades(0.3, fo), pal(fire_cols(0.95), 60), s, e)
        add("Walkway and Sidewalk", 3, "Candle", CANDLE.format(ag=5) + fades(0.3, fo), pal(fire_cols(0.95), 55), s, e)
    for i, (x, y) in enumerate(bars_in(a, b)):            # the burning tunnel pulses toward the house each bar
        if i % 2 == 0:
            t0 = hit(x)
            for k, arch in enumerate(ARCH):
                add(arch, 1, "On", ON.format(s=70, e=0), pal(["#FFB040"]), t0 + k * 0.05, t0 + k * 0.05 + 0.4)
    # drums on the small props everywhere they play (ground = kick, mid = snare)
    for t in kicks(4.9, DUR, 0.25):
        name, world = section(t)
        if in_mask(t, M_DRUMS) and name not in ("Stop-start",):
            add("Presents", 0, "On", ON.format(s=100, e=0), pal([BLUE] if world == "cold" else fire_cols(heat(t))[1:]), t, t + 0.18)
    for t in V1.backbeat_snares():
        name, world = section(t)
        if in_mask(t, M_DRUMS):
            add("Arches", 0, "On", ON.format(s=100, e=0), pal([ICE] if world == "cold" else ["#FF7000"], 45 + 50 * heat(t)), t, t + 0.22)
            if name == "Bridge":
                add("Snowflakes", 0, "On", ON.format(s=100, e=0), pal(["#FFB040"], 80), t, t + 0.22)


# ================================================================ PASS 4: MINOR / song-specific accents
def word_t(w, after=0, before=999):
    return [x["start"] for x in WORDS if w in x["word"].lower() and after <= x["start"] < before]


def pass_minor():
    # "something inside of me has OPENED up its EYES": the two matrices are two eyes opening (36.9-41.3)
    t_open = hit(word_t("opened", 36, 39)[0], VGRID, 0.15) - 0.3          # the lid starts to part 0.3 s before "opened"
    add("BushMatrix", 1, "Pictures", PM + PICT.format(f=os.path.join(IMG, "eye_open.gif")) + fades(0, 0.5), pal([WHITE], 100), t_open, t_open + 4.2)
    # "I LOOK DOWN there where you're standing": the eyes return and look down
    t_look = hit(word_t("look", 58.5, 60)[0], VGRID, 0.15)
    add("BushMatrix", 1, "Pictures", PM + PICT.format(f=os.path.join(IMG, "eye_lookdown.gif")) + fades(0, 0.4), pal([WHITE], 100), t_look - 0.2, t_look + 2.8)
    # "it SCREAMS the loudest": lightning through the tree and the matrices
    for t in word_t("scream"):
        t = hit(t, VGRID, 0.15)
        add("Tree", 1, "Lightning", LIGHTNING + fades(0, 0.25), pal([WHITE, "#FFB040"], 100), t, t + 0.9)
        add("BushMatrix", 1, "Lightning", PM + LIGHTNING + fades(0, 0.25), pal([WHITE, "#FFB040"], 90), t + 0.05, t + 0.85)
    # the intro shout (12.3) and BURN: lightning too (the same "scream" look)
    add("Tree", 1, "Lightning", LIGHTNING + fades(0, 0.3), pal([ICE, WHITE], 80), hit(12.3, VGRID, 0.2), hit(12.3, VGRID, 0.2) + 1.2)
    # every "burn": flames leap on the tree, the floods flare; same look each time, bigger with the heat
    for t in word_t("burn", 0, 155):
        t = hit(t, VGRID, 0.15)
        h = heat(t)
        add("Tree", 0, "Fire", FIRE_RAMP.format(h0=40, h1=100) + fades(0, 0.5), pal(fire_cols(max(h, 0.6)), 100), t, t + 1.0)
        add("Floodlights", 0, "On", ON.format(s=100, e=30), pal(fire_cols(max(h, 0.6))[1:]), t, t + 0.8)
        for k, arch in enumerate(ARCH):
            add(arch, 0, "On", ON.format(s=80, e=0), pal(["#FF7000"]), t + k * 0.04, t + k * 0.04 + 0.35)
    # voice lines on the tree (the lead): in fire sections a flame surge per line; in cold ones the ember swells
    for a, b, text in PHRASES:
        name, world = section(a)
        if name in ("Intro A", "BURN") or text == "(vocal)" and b - a < 1.0:
            continue
        a2 = hit(a, VGRID, 0.12)
        h = heat(a2)
        if world == "cold" or world == "pre":
            add("Tree", 3, "Fire", FIRE_RAMP.format(h0=15, h1=35) + fades(0.25, 0.4), pal(["#B00000", "#FF2000"], ramp=(35, 65)), a2, b)
        elif name != "Bridge":
            add("Tree", 3, "Fire", FIRE_RAMP.format(h0=30 + 50 * h, h1=50 + 50 * h) + fades(0.15, 0.4), pal(fire_cols(h), 85), a2, b)
    # bridge "I am ..." lines: answered left/right by the two matrices; the star marks each line
    lines = [(a, b, t) for a, b, t in PHRASES if 128.0 <= a < 151.9]
    for i, (a, b, text) in enumerate(lines):
        a2 = hit(a, VGRID, 0.12)
        side = "BushMatrix02" if i % 2 == 0 else "BushMatrix01"         # left first (02 = left)
        add(side, 1, "Fire", FIRE_RAMP.format(h0=70, h1=100) + fades(0.05, 0.4), pal(["#FF6000", "#FFE0A0"], 100), a2, b)
        add("Star", 0, "On", ON.format(s=100, e=10), pal([WHITE]), a2, min(b, a2 + 1.5))
        add("Tree", 3, "Fire", FIRE_RAMP.format(h0=75, h1=95) + fades(0.1, 0.3), pal(fire_cols(0.95), 95), a2, b)
    # "swallowed up in FIRE" (the last bridge line): everything flares white-hot into the stop
    t = hit(word_t("fire", 148, 151)[0], VGRID, 0.15) if word_t("fire", 148, 151) else 149.6
    add("Floodlights", 0, "On", ON.format(s=100, e=60), pal(["#FFB040"]), t, 151.85)
    LOG.append(f"eyes at {t_open:.2f} / look down {t_look:.2f}; screams {word_t('scream')}; bridge lines {len(lines)}")


# ================================================================ PASS 5: EDGES (stops, BURN, end)
def pass_edges():
    # 92.5-93.4: band stops under "gonna burn this whole world down" -> only the tree (voice) keeps a thread (pass 4 leap)
    # 151.9-152.4: everything stops -> nothing is scheduled there (all beds end at 151.85-151.9 with fades)
    h1, h2, h3 = hit(152.43), hit(153.9), hit(155.3)
    # three band hits, each reaching further: tree+matrices, + tunnel, + house; the guitar rings between them (house thread)
    for t, reach in ((h1, 1), (h2, 2), (h3, 3)):
        add("Tree", 1, "On", ON.format(s=70, e=0), pal(["#FF5000"]), t, t + 0.3)
        add("BushMatrix", 1, "On", PM + ON.format(s=70, e=0), pal(["#FF5000"]), t, t + 0.3)
        add("Tree", 0, "Fire", FIRE_RAMP.format(h0=60, h1=100) + fades(0, 0.4), pal(fire_cols(1.0), 100), t, t + 0.7)
        add("BushMatrix", 0, "Fire", PM + FIRE_RAMP.format(h0=60, h1=100) + fades(0, 0.4), pal(fire_cols(1.0), 100), t, t + 0.7)
        if reach >= 2:
            for k, arch in enumerate(ARCH):
                add(arch, 0, "On", ON.format(s=100, e=0), pal(["#FFB040"]), t + k * 0.03, t + k * 0.03 + 0.5)
        if reach >= 3:
            add("House Outlines", 0, "On", ON.format(s=100, e=0), pal(["#FF6000"]), t, t + 0.6)
            add("Floodlights", 0, "On", ON.format(s=100, e=0), pal(["#FF4000"]), t, t + 0.6)
    for s, e, fo in clip(152.4, 156.1, M_GUITAR):
        add("House Outlines", 2, "Candle", CANDLE.format(ag=3) + fades(0.1, fo), pal(["#B00000", "#FF2000"], 30), s, e)
    # BURN (screamed into silence): the whole yard catches fire and burns down into the outro, lightning on the tree
    tb = hit(156.05, VGRID, 0.15)
    add("Everything", 0, "Fire", FIRE_RAMP.format(h0=50, h1=100), pal(["#FF4000"], ramp=(100, 0)), tb, tb + 1.7)
    add("Tree", 1, "Lightning", LIGHTNING, pal([WHITE, "#FFB040"], 100), tb, tb + 0.6)
    # outro: embers. House outline smoulders out; floods follow the bass (pass 2); small props keep the drums
    a, b = sec("Outro")
    for s, e, fo in clip(a, b, M_BAND):
        add("House Outlines", 2, "Candle", CANDLE.format(ag=2) + fades(0.2, fo), pal(["#600000", "#B00000"], ramp=(30, 5)), s, e)
    LOG.append(f"BURN hits {h1:.2f} {h2:.2f} {h3:.2f}, scream {tb:.2f}")


ORDER = (["Tree", "Star", "BushMatrix", "BushMatrix01", "BushMatrix02", "House Outlines", "Floodlights", "Meteor Tubes",
          "Front Tree Lines", "Spiral Trees", "Garland", "Walkway and Sidewalk"] + ARCH +
         ["Arches", "Presents", "Snowflakes", "Wreath Mailbox", "Everything"])


def main():
    if os.path.exists(OUT):
        raise SystemExit(f"{OUT} exists - delete it first")
    ign = pass_flow()
    pass_themes()
    pass_major(ign)
    pass_minor()
    pass_edges()
    flush()
    for el in ORDER:
        if el not in B._element_order:
            B._element_order.append(el); B._elements[el] = {0: []}
    B._element_order = [e for e in ORDER if e in B._element_order] + [e for e in B._element_order if e not in ORDER]
    B.add_timing_track(TimingTrack("Sections", marks_from_spans([(a, b, n) for a, b, n, _ in SECTIONS], DUR)))
    B.add_timing_track(TimingTrack("Bars", marks_from_times(BARS, DUR)))
    B.add_timing_track(TimingTrack("Vocal lines", marks_from_spans(PHRASES, DUR)))
    B.add_timing_track(TimingTrack("Kick", marks_from_times(sorted(o["t"] for o in ONS["kick"] if o["strength"] >= 0.45), DUR)))
    B.add_timing_track(TimingTrack("Fuse", marks_from_times(ign, DUR, [f"arch {i + 1}" for i in range(12)])))
    B.write(OUT, V1.MEDIA, DUR, song="Burn", artist="Papa Roach", xlights_version="2026.21")
    moved = [(a, s) for a, s in SNAPS if abs(a - s) > 0.001]
    print("wrote", OUT, B.stats())
    print("\n".join(LOG))
    print(f"snapped {len(moved)} of {len(SNAPS)} hits to onsets (largest move {max([abs(a - s) for a, s in moved] or [0]) * 1000:.0f} ms)")
    print(f"{len(CLIPPED)} effects shortened to the next one; {len(DROPPED)} dropped", DROPPED[:6])


if __name__ == "__main__":
    main()
