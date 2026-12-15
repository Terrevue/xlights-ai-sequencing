#!/usr/bin/env python3
"""We Need a Little Christmas (v2): one red/green/gold palette, section shaders on the big props,
phrase/bar motion on the house and arches, vendor beat effects kept only on the small props.

    python3 code/weneed_v2.py          (run from the xlights folder; writes a new file, source untouched)
"""
import os, re, shutil, sys, colorsys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from xsq_copy import Seq  # noqa: E402

XL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "christmas")  # your xLights show folder
SRC = XL + "/sequences/We Need a Little Christmas by the cast of Glee  Sequenced to Christmas Lights.xsq"
DST = XL + "/sequences/We Need a Little Christmas - v2.xsq"
SHD = XL + "/sequences/shaders/Noel %s.fs"

RED, GREEN, GOLD, EMER, WARM = "#FF0A08", "#00D81E", "#FF8F0D", "#00A040", "#FFCC6B"

# (start ms, end ms, kind, bars-per-unit for medium props)
SECS = [(450, 4150, "intro"), (4150, 22900, "verse"), (22900, 38000, "chorus"), (38000, 56650, "verse"),
        (56650, 71700, "chorus"), (71700, 90450, "verse"), (90450, 105400, "bridge"), (105400, 122400, "key"),
        (122400, 136500, "chorus"), (136500, 150600, "inst"), (150600, 160400, "tag"), (160400, 162850, "last")]
BIG = {"chorus", "key", "inst", "tag"}          # sections where red is allowed and motion is per bar
KEEP_VENDOR = {"Everything": {"Shockwave"}, "Tree": {"Pictures"}, "BushMatrix": {"Text", "Pictures"},
               "BushMatrix01": {"Text", "Pictures"}, "BushMatrix02": {"Text", "Pictures"}}
SMALL = {"Spiral Trees", "TreeStars", "Wreath Mailbox", "Spinner1", "Spinner2", "StarFlakeSpinner_Small-2",
         "StarFlakeSpinner_Small-3", "SpiralTree1", "SpiralTree2", "SpiralTree1-Star", "SpiralTree2-Star"}

ON = "E_TEXTCTRL_Eff_On_End={e},E_TEXTCTRL_Eff_On_Start={s}"
TWINKLE = "E_CHECKBOX_Twinkle_ReRandom=1,E_CHECKBOX_Twinkle_Strobe=0,E_CHOICE_Twinkle_Style=Old Render Method,E_SLIDER_Twinkle_Count={c},E_SLIDER_Twinkle_Steps={s}"
BARS = "{buf}E_CHECKBOX_Bars_3D=1,E_CHECKBOX_Bars_Gradient=0,E_CHECKBOX_Bars_Highlight=0,E_CHECKBOX_Bars_UseFirstColorForHighlight=0,E_CHOICE_Bars_Direction={d},E_SLIDER_Bars_BarCount=1,E_TEXTCTRL_Bars_Cycles={c:.1f}"
CHASE = "{buf}E_CHECKBOX_Chase_Group_All=0,E_CHOICE_Chase_Type1={d},E_CHOICE_Fade_Type=From Head,E_CHOICE_SingleStrand_Colors=Palette,E_NOTEBOOK_SSEFFECT_TYPE=Chase,E_SLIDER_Color_Mix1={mix},E_SLIDER_Number_Chases=1,E_TEXTCTRL_Chase_Offset=0.0,E_TEXTCTRL_Chase_Rotations={r:.1f}"
SHADER = "{buf}E_0FILEPICKERCTRL_IFS={f},E_SLIDER_Shader_Speed={sp},E_TEXTCTRL_Shader_LeadIn=0,E_TEXTCTRL_Shader_Offset_X=0,E_TEXTCTRL_Shader_Offset_Y=0,E_TEXTCTRL_Shader_Zoom=0,T_CHOICE_LayerMethod=Max"
RING = "E_CHECKBOX_Shockwave_Blend_Edges=1,E_CHECKBOX_Shockwave_Scale=0,E_NOTEBOOK_Shockwave=Position,E_SLIDER_Shockwave_Accel=0,E_SLIDER_Shockwave_CenterX=50,E_SLIDER_Shockwave_CenterY=50,E_SLIDER_Shockwave_End_Radius=120,E_SLIDER_Shockwave_End_Width=30,E_SLIDER_Shockwave_Start_Radius=1,E_SLIDER_Shockwave_Start_Width=6"
PM = "B_CHOICE_BufferStyle=Per Model Default,"
HPM = "B_CHOICE_BufferStyle=Horizontal Per Model,"
PP = "B_CHOICE_BufferStyle=Per Preview,"


def fades(fi=0.5, fo=0.5):
    return f",T_TEXTCTRL_Fadein={fi:.2f},T_TEXTCTRL_Fadeout={fo:.2f}"


def pal(cols, bright=100, sparkle=0):
    full = (list(cols) + ["#FFFFFF", "#FF0000", "#00FF00", "#0000FF", "#FFFF00", "#000000", "#00FFFF", "#FF00FF"])[:8]
    s = ",".join(f"C_BUTTON_Palette{i+1}={c}" for i, c in enumerate(full))
    s += "," + ",".join(f"C_CHECKBOX_Palette{i+1}={1 if i < len(cols) else 0}" for i in range(8))
    if bright != 100:
        s += f",C_SLIDER_Brightness={bright}"
    if sparkle:
        s += f",C_SLIDER_SparkleFrequency={sparkle},C_COLOURPICKERCTRL_SparklesColour={WARM}"
    return s


def hue_name(c):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", c):
        return None
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if v < 0.15:
        return "black"
    if s < 0.25:
        return "white"
    h *= 360
    return ("red" if h < 15 or h >= 345 else "orange" if h < 45 else "yellow" if h < 70 else "green" if h < 165
            else "cyan" if h < 200 else "blue" if h < 255 else "purple" if h < 290 else "magenta")


MAP_BIG = {"red": RED, "magenta": RED, "purple": RED, "orange": GOLD, "yellow": GOLD, "blue": GOLD,
           "green": GREEN, "cyan": GREEN, "white": WARM}
MAP_CALM = {"red": GOLD, "magenta": EMER, "purple": EMER, "orange": GOLD, "yellow": GOLD, "blue": EMER,
            "green": GREEN, "cyan": GREEN, "white": WARM}


def recolour(p, big):
    m = MAP_BIG if big else MAP_CALM
    def sub(mt):
        n = hue_name(mt.group(2))
        return mt.group(1) + (m[n] if n in m else mt.group(2))
    return re.sub(r"(C_BUTTON_Palette\d=)(#[0-9a-fA-F]{6})(?![0-9a-fA-F])", sub, p)


def kind_at(t):
    for a, b, k in SECS:
        if a <= t < b:
            return k
    return "last" if t >= SECS[-1][0] else "intro"


def main():
    shutil.copy2(SRC, DST)
    q = Seq(DST)
    # timing: beats -> bars per section
    blk = re.search(r'<Element type="timing" name="Beats">.*?</Element>', q.s, re.S).group(0)
    beats = [int(x) for x in re.findall(r'startTime="(\d+)"', blk)]
    def bars(a, b):
        bs = [t for t in beats if a - 60 <= t < b - 60]
        st = [a] + bs[4::4]
        return [(s, e) for s, e in zip(st, st[1:] + [b]) if e - s > 600]

    # ---- 1. strip vendor effects everywhere except the small props (and text/pictures on the screens)
    removed = 0
    for name in re.findall(r'<Element type="model" name="([^"]+)">', q.s):
        if name in SMALL:
            continue
        keep = KEEP_VENDOR.get(name, set())
        m = q.block(name)
        old = m.group(0)
        def drop(mt):
            nonlocal removed
            if re.search(r'name="([^"]*)"', mt.group(0)).group(1) in keep:
                return mt.group(0)
            removed += 1
            return ""
        new = re.sub(r'[ \t]*<Effect [^>]*/>\n', drop, old)
        q.s = q.s.replace(old, new, 1)

    # ---- 2. recolour what is left of the vendor's work, by section
    a = q.s.index("<ColorPalettes>"); z = q.s.index("</ColorPalettes>")
    pals = re.findall(r"<ColorPalette>(.*?)</ColorPalette>", q.s[a:z], re.S)
    cache = {}
    def repal(mt):
        tag = mt.group(0)
        st = int(re.search(r'startTime="(\d+)"', tag).group(1))
        pm = re.search(r'palette="(\d+)"', tag)
        if not pm:
            return tag
        key = (int(pm.group(1)), kind_at(st) in BIG)
        if key not in cache:
            cache[key] = recolour(pals[key[0]], key[1])
        return tag.replace(pm.group(0), "palette=\"@%d,%d@\"" % (key[0], int(key[1])))
    ee_a = q.s.index("<ElementEffects>")
    body = re.sub(r'<Effect ref="\d+"[^>]*/>', repal, q.s[ee_a:])
    q.s = q.s[:ee_a] + body
    for key, text in cache.items():
        idx = q.add_db("ColorPalettes", text.replace("&amp;", "&"))
        q.s = q.s.replace('palette="@%d,%d@"' % (key[0], int(key[1])), f'palette="{idx}"')
    assert "@" not in "".join(re.findall(r'palette="[^"]*"', q.s))

    # lyric text on the screens: one warm colour so it reads over the dimmed shader
    tp = q.add_db("ColorPalettes", pal([WARM]))
    q.s = q.s[:ee_a] + re.sub(r'(<Effect ref="\d+" name="Text"[^>]*?palette=")\d+(")', r'\g<1>%d\2' % tp, q.s[ee_a:])
    dbc, pc = {}, {}
    def ref(t):
        if t not in dbc:
            dbc[t] = q.add_db("EffectDB", t)
        return dbc[t]
    def pref(t):
        if t not in pc:
            pc[t] = q.add_db("ColorPalettes", t)
        return pc[t]
    L = {}
    def put(el, layer, name, s, e, settings, palette):
        L.setdefault(el, {}).setdefault(layer, []).append((name, int(round(s / 25)) * 25, int(round(e / 25)) * 25, ref(settings), pref(palette)))

    n_sec = len(SECS)
    for i, (a, b, k) in enumerate(SECS):
        bs = bars(a, b)
        nb = max(1, len(bs))
        big = k in BIG
        fi = 2.0 if k == "intro" else 0.5
        fo = 2.2 if k == "last" else 0.5
        f = fades(fi, fo)

        # ---------- megatree + bush matrices: one shader per section, real crossfades on two layers
        look, sp = {"intro": ("Candle", 100), "verse": ("Ribbons", 100), "chorus": ("Swirl", 100 if a < 100000 else 130),
                    "bridge": ("Candle", 100), "key": ("Baubles", 100), "inst": ("Baubles", 130),
                    "tag": ("Swirl", 150), "last": ("Candle", 100)}[k]
        x0 = a - 400 if i else a
        x1 = b + 400 if i < n_sec - 1 else b
        xf = fades(2.0 if k == "intro" else 0.8, 2.2 if k == "last" else 0.8)
        put("Tree", 10 + i % 2, "Shader", x0, x1, SHADER.format(buf="", f=SHD % look, sp=sp) + xf, pal([GREEN]))
        # matrices: same shader, but dimmed while the lyric text is on them so the words read
        cuts = [(x0, x1, 100)]
        if a == 122400:
            cuts = [(x0, x1, 22)]
        if k == "tag":
            cuts = [(x0, 158400, 100), (158400, x1, 22)]
        if k == "last":
            cuts = [(x0, x1, 30)]
        for c0, c1, br in cuts:
            xf2 = fades(0.8 if c0 == x0 else 0.3, (2.2 if k == "last" else 0.8) if c1 == x1 else 0.3)
            put("BushMatrix", 10 + i % 2, "Shader", c0, c1, SHADER.format(buf=PM, f=SHD % look, sp=sp) + xf2, pal([GREEN], br))

        # ---------- megatree star
        put("Star", 0, "On", a, b, ON.format(s=100, e=100) + f,
            pal([GOLD], {"intro": 40, "verse": 45, "bridge": 40, "last": 70}.get(k, 100), 0 if k in ("intro", "verse") else 120))

        # ---------- windows and door: candles in the window, all song
        put("Door and Windows", 0, "On", a, b, ON.format(s=100, e=100) + f,
            pal([GOLD], {"intro": 35, "verse": 50, "bridge": 35, "last": 60}.get(k, 70), 60))

        # ---------- roof and house strips: section colour; gold run along the roof line in the big sections
        base = {"intro": None, "verse": (GREEN, 45), "chorus": (RED, 60), "bridge": (GOLD, 18), "key": (GREEN, 55),
                "inst": (RED, 55), "tag": (RED, 65), "last": (GOLD, 55)}[k]
        if base:
            put("Roof", 0, "On", a, b, ON.format(s=100, e=100) + f, pal([base[0]], base[1]))
        if big:
            unit = 1 if k in ("inst", "tag") or a > 120000 else 2
            put("Roof Line", 0, "SingleStrand", a, b,
                CHASE.format(buf=PP, d="From Middle", mix=25, r=nb / unit) + f, pal([GOLD]))

        # ---------- floods: one slow colour per section
        fl = {"intro": None, "verse": (GREEN, 35), "chorus": (RED, 50), "bridge": (GOLD, 22), "key": (GREEN, 45),
              "inst": (GOLD, 45), "tag": (RED, 55), "last": (GOLD, 50)}[k]
        if fl:
            put("Floodlights", 0, "On", a, b, ON.format(s=100, e=100) + fades(max(fi, 0.75), max(fo, 0.75)), pal([fl[0]], fl[1]))

        # ---------- walkway arches (tunnel): a colour wave rolling through, per 2 bars (per bar late in the song)
        if k in ("intro",):
            pass
        elif k in ("bridge", "last"):
            put("WalkwayStars", 0, "Twinkle", a, b, TWINKLE.format(c=20, s=60) + f, pal([GOLD], 55))
        else:
            cols, br = {"verse": ([GREEN, GOLD], 55), "chorus": ([RED, GREEN], 70), "key": ([GREEN, GOLD, RED], 70),
                        "inst": ([RED, GOLD], 70), "tag": ([RED, GREEN], 75)}[k]
            unit = 1 if k in ("inst", "tag") or (k == "chorus" and a > 50000) else 2   # chorus 1 is the gentlest
            if k == "chorus":
                br = 60 if a < 50000 else 70 if a < 120000 else 80
            put("WalkwayStars", 0, "Bars", a, b, BARS.format(buf=HPM, d="Left", c=nb / unit) + f, pal(cols, br))

        # ---------- dancing arches: dim bed + one head per arch (2 bars in verses, 1 bar in big sections)
        if k not in ("intro",):
            bedc, headc = {"verse": (GREEN, GOLD), "chorus": (RED, GREEN), "bridge": (GOLD, None), "key": (GREEN, GOLD),
                           "inst": (GOLD, RED), "tag": (RED, GREEN), "last": (GOLD, None)}[k]
            if headc:
                put("Arches", 0, "SingleStrand", a, b,
                    CHASE.format(buf=PM, d="Bounce from Left", mix=40, r=nb / (1 if big else 2)) + f, pal([headc], 80))
                put("Arches", 1, "On", a, b, ON.format(s=100, e=100) + f, pal([bedc], 22))
            else:
                put("Arches", 1, "Twinkle", a, b, TWINKLE.format(c=20, s=60) + f, pal([bedc], 50))

        # ---------- front tree lines (close to the street): slow twinkle in calm parts, rising bars in big parts
        if k not in ("intro",):
            if big:
                cols = {"chorus": [RED, GREEN], "key": [GREEN, GOLD], "inst": [RED, GOLD], "tag": [RED, GREEN]}[k]
                put("Front Tree Lines", 0, "Bars", a, b, BARS.format(buf="", d="up", c=nb / (1 if a > 120000 else 2)) + f, pal(cols, 65))
            elif k == "verse" and a > 70000:      # verse 3: the trees join the build with a slow rise
                put("Front Tree Lines", 0, "Bars", a, b, BARS.format(buf="", d="up", c=nb / 4) + f, pal([GREEN, GOLD], 55))
            else:
                put("Front Tree Lines", 0, "Twinkle", a, b, TWINKLE.format(c=25, s=60) + f,
                    pal([GOLD] if k in ("bridge", "last") else [GREEN, GOLD], 55))

        # ---------- garlands: steady colour with a little gold sparkle
        if k not in ("intro", "bridge"):
            put("Garland", 0, "On", a, b, ON.format(s=100, e=100) + f,
                pal([RED if k in ("chorus", "tag") else GOLD if k in ("inst", "last") else GREEN], 55, 90))

        # ---------- medium props: one sweep per bar (big sections) or per 2 bars (verses)
        if k in ("verse",) or big:
            every = 1 if big else 2
            verse_no = sum(1 for s in SECS[:i + 1] if s[2] == "verse")
            for n, (s, e) in enumerate(bs):
                if n % every:
                    continue
                e2 = bs[min(n + every - 1, len(bs) - 1)][1]
                right = (n // every) % 2 == 0
                if big:
                    col = [RED, GREEN, GOLD][(n // every) % 3] if k != "key" else [GREEN, GOLD][(n // every) % 2]
                else:
                    col = [GOLD, GREEN][(n // every) % 2]
                put("Meteor Tubes", 0, "Bars", s, e2, BARS.format(buf="", d="Right" if right else "Left", c=1.0), pal([col, "#000000"], 80))
                put("Walkway", 0, "SingleStrand", s, e2,
                    CHASE.format(buf=PP, d="Left-Right" if right else "Right-Left", mix=35, r=1.0), pal([col], 85))
                if big or verse_no >= 2:
                    put("Sidewalk", 0, "SingleStrand", s, e2,
                        CHASE.format(buf=PP, d="Right-Left" if right else "Left-Right", mix=35, r=1.0), pal([col], 85))

    # ---------- accents: the four held hits that end the bridge (tree-top stars), and three landmark rings on the tree
    for t in (101700, 102600, 103600, 104550):
        put("TreeStars", 0, "On", t, t + 800, ON.format(s=100, e=0), pal([GOLD]))
    for t in (105400, 154150, 159400):
        put("Tree", 0, "Shockwave", t, t + 1200, RING + ",T_TEXTCTRL_Fadeout=0.50", pal([WARM, GOLD]))

    n = 0
    for el, layers in L.items():
        assert q.block(el), el
        for layer in sorted(layers):
            effs = sorted(layers[layer], key=lambda x: x[1])
            for (x, y) in zip(effs, effs[1:]):
                assert x[2] <= y[1], (el, layer, x, y)
            q.add_layer(el, effs)
            n += len(effs)
    q.save()
    for bk in [p for p in os.listdir(os.path.dirname(DST)) if p.startswith(os.path.basename(DST) + "_backup_")]:
        os.remove(os.path.join(os.path.dirname(DST), bk))
    print(f"vendor effects removed {removed}, recoloured palettes {len(cache)}, new effects {n} on {len(L)} rows, "
          f"db +{len(dbc)}, palettes +{len(pc)}")


if __name__ == "__main__":
    main()
