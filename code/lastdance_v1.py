#!/usr/bin/env python3
"""Last Dance (Donna Summer) - import Brent Yakymyk's 2019 sequence onto our props and modernise it.

1. Merge import: vendor rows -> our closest props (their matrix pictures on both bush matrices, small props kept).
2. Recolour: gold/blue/pink for the slow opening, magenta/cyan/purple/gold from the disco entry at 80.5 s.
3. New layers: shaders on the megatree, phrase/bar motion on the tunnel, dancing arches, walkway, floods, garlands.

    python3 code/lastdance_v1.py        (run from the xlights folder)
"""
import colorsys, copy, os, re, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from xsq_copy import Seq  # noqa: E402

XL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "christmas")  # your xLights show folder
SEQ = XL + "/sequences"
SRC = SEQ + "/Last Dance/Last Dance.xml"
OUT = SEQ + "/Donna Summer - Last Dance.xsq"
MEDIA = SEQ + "/Audio/Donna Summer - Last Dance.mp3"
VENDOR_MEDIA = "<media folder path as written in the vendor file>"
OUR_MEDIA = SEQ + "/Last Dance/Media/"

# ours -> vendor rows (top layer first)
MAP = {
    "Whole House": ["Whole House"],
    "Roof": ["Roof"],
    "Door and Windows": ["Windows"],
    "Meteor Tubes": ["Windows Sm"],
    "Front Tree Lines": ["Flat Trees"],
    "Snowflakes": ["SnowFlakes"],
    "StarFlakeSpinner_Small-2": ["SnowFlake L"],
    "StarFlakeSpinner_Small-3": ["SnowFlake R"],
    "Wreath Mailbox": ["Wreaths"],
    "Spiral Trees": ["Spirals Trees", "Spirals All"],
    "SpiralTree1": ["C Spiral Tree L"],
    "SpiralTree2": ["C Spiral Tree R"],
    "TreeStars": ["Spiral Stars"],
    "SpiralTree1-Star": ["Star"],
    "SpiralTree2-Star": ["Star-2"],
    "BushMatrix01": ["Matrix Steps"],
    "BushMatrix02": ["Matrix Steps"],
}
AUTHORED = ["Floodlights", "Garland", "Walkway", "Sidewalk", "WalkwayStars", "Arches", "Star", "Tree"]
ORDER = ["Whole House", "Roof", "Door and Windows", "Meteor Tubes", "Floodlights", "Garland", "Walkway", "Sidewalk",
         "WalkwayStars", "Arches", "Front Tree Lines", "Snowflakes", "StarFlakeSpinner_Small-2", "StarFlakeSpinner_Small-3",
         "Wreath Mailbox", "Spiral Trees", "SpiralTree1", "SpiralTree2", "TreeStars", "SpiralTree1-Star", "SpiralTree2-Star",
         "BushMatrix01", "BushMatrix02", "Star", "Tree"]
DROP = {"Whole House": {"Pictures"}, "Front Tree Lines": {"Pictures"}}

GOLD, AMBER, BLUE, PINK, WARM = "#FFB000", "#FF7A00", "#2040FF", "#FF5AA8", "#FFD890"
MAG, CYA, PUR = "#FF00C8", "#00D8FF", "#8A2BFF"
DISCO_AT = 80500
SECS = [(700, 17100, "ballad"), (17100, 29200, "ballad"), (29200, 46300, "ballad"), (46300, 61500, "build"),
        (61500, 74800, "build"), (74800, 80500, "hush"), (80500, 91900, "disco"), (91900, 95700, "turn"),
        (95700, 110900, "disco"), (110900, 126100, "disco"), (126100, 137400, "disco"), (137400, 143200, "turn"),
        (143200, 160200, "disco"), (160200, 174900, "disco"), (174900, 186800, "finale"), (186800, 196600, "out")]
FAST = {"disco", "turn", "finale"}

ON = "E_TEXTCTRL_Eff_On_End={e},E_TEXTCTRL_Eff_On_Start={s}"
TWINKLE = "E_CHECKBOX_Twinkle_ReRandom=1,E_CHECKBOX_Twinkle_Strobe=0,E_CHOICE_Twinkle_Style=Old Render Method,E_SLIDER_Twinkle_Count={c},E_SLIDER_Twinkle_Steps={s}"
BARS = "{buf}E_CHECKBOX_Bars_3D=1,E_CHECKBOX_Bars_Gradient=0,E_CHECKBOX_Bars_Highlight=0,E_CHECKBOX_Bars_UseFirstColorForHighlight=0,E_CHOICE_Bars_Direction={d},E_SLIDER_Bars_BarCount=1,E_TEXTCTRL_Bars_Cycles={c:.1f}"
CHASE = "{buf}E_CHECKBOX_Chase_Group_All=0,E_CHOICE_Chase_Type1={d},E_CHOICE_Fade_Type=From Head,E_CHOICE_SingleStrand_Colors=Palette,E_NOTEBOOK_SSEFFECT_TYPE=Chase,E_SLIDER_Color_Mix1={mix},E_SLIDER_Number_Chases=1,E_TEXTCTRL_Chase_Offset=0.0,E_TEXTCTRL_Chase_Rotations={r:.1f}"
RING = "E_CHECKBOX_Shockwave_Blend_Edges=1,E_CHECKBOX_Shockwave_Scale=0,E_NOTEBOOK_Shockwave=Position,E_SLIDER_Shockwave_Accel=0,E_SLIDER_Shockwave_CenterX=50,E_SLIDER_Shockwave_CenterY=50,E_SLIDER_Shockwave_End_Radius=120,E_SLIDER_Shockwave_End_Width=30,E_SLIDER_Shockwave_Start_Radius=1,E_SLIDER_Shockwave_Start_Width=6"
TAIL = ",E_TEXTCTRL_Shader_LeadIn=0,E_TEXTCTRL_Shader_Offset_X=0,E_TEXTCTRL_Shader_Offset_Y=0,E_TEXTCTRL_Shader_Zoom=0,T_CHOICE_LayerMethod=Max"
SHADERS = {
    "cloud": "E_0FILEPICKERCTRL_IFS=" + SEQ + "/shaders/CloudEleven.fs,E_SLIDER_SHADERXYZZY_centerX=2,E_SLIDER_SHADERXYZZY_centerY=0,E_SLIDER_SHADERXYZZY_hue=0,E_SLIDER_SHADERXYZZY_rate=25,E_SLIDER_SHADERXYZZY_rot=20,E_SLIDER_SHADERXYZZY_seed=51422900,E_SLIDER_SHADERXYZZY_zoom=50,E_SLIDER_Shader_Speed={sp},E_TEXTCTRL_Shader_LeadIn=0,E_TEXTCTRL_Shader_Offset_X=39,E_TEXTCTRL_Shader_Offset_Y=-1,E_TEXTCTRL_Shader_Zoom=-34,T_CHOICE_LayerMethod=Max",
    "candle": "E_0FILEPICKERCTRL_IFS=" + SEQ + "/shaders/Noel Candle.fs,E_SLIDER_Shader_Speed={sp}" + TAIL,
    "ball": "E_0FILEPICKERCTRL_IFS=" + SEQ + "/shaders/Disco Mirrorball.fs,E_SLIDER_Shader_Speed={sp}" + TAIL,
    "floor": "E_0FILEPICKERCTRL_IFS=" + SEQ + "/shaders/Disco Floor.fs,E_SLIDER_Shader_Speed={sp}" + TAIL,
    "beams": "E_0FILEPICKERCTRL_IFS=" + SEQ + "/shaders/Disco Beams.fs,E_SLIDER_Shader_Speed={sp}" + TAIL,
}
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
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if v < 0.15:
        return "black"
    if s < 0.25:
        return "white"
    h *= 360
    return ("red" if h < 15 or h >= 345 else "orange" if h < 45 else "yellow" if h < 75 else "green" if h < 165
            else "cyan" if h < 200 else "blue" if h < 255 else "purple" if h < 290 else "magenta")


MAP_FAST = {"red": MAG, "magenta": MAG, "orange": GOLD, "yellow": GOLD, "green": CYA, "cyan": CYA, "blue": PUR,
            "purple": PUR, "white": WARM}
MAP_SLOW = {"red": PINK, "magenta": PINK, "orange": AMBER, "yellow": GOLD, "green": GOLD, "cyan": BLUE, "blue": BLUE,
            "purple": BLUE, "white": WARM}


def recolour(p, fast):
    m = MAP_FAST if fast else MAP_SLOW
    def sub(mt):
        n = hue_name(mt.group(0))
        return m.get(n, mt.group(0))
    return re.sub(r"#[0-9a-fA-F]{6}(?![0-9a-fA-F])", sub, p)


def import_vendor():
    tree = ET.parse(SRC)
    root = tree.getroot()
    head = root.find("head")
    head.find("mediaFile").text = MEDIA
    head.find("author").text = "Brent Yakymyk (imported and reworked)"
    head.find("sequenceDuration").text = "199.800"
    n_paths = 0
    for e in root.find("EffectDB"):
        if e.text and VENDOR_MEDIA in e.text:
            e.text = e.text.replace(VENDOR_MEDIA, OUR_MEDIA); n_paths += 1
    ee = root.find("ElementEffects")
    src = {el.get("name"): el for el in ee if el.get("type") == "model"}
    timing = [el for el in ee if el.get("type") != "model"]
    els, placed, used = {}, 0, set()
    for target, rows in MAP.items():
        el = ET.Element("Element", type="model", name=target)
        for row in rows:
            used.add(row)
            for lay in src[row].findall("EffectLayer"):
                lay = copy.deepcopy(lay)
                for e in list(lay):
                    if e.get("name") in DROP.get(target, ()):
                        lay.remove(e)
                    elif target == "Whole House" and int(e.get("startTime")) >= 174900 and int(e.get("endTime")) - int(e.get("startTime")) < 6000:
                        lay.remove(e)                  # ~90 stacked short fans = the whole yard strobing; keep the long slow one
                    elif target == "Whole House" and int(e.get("startTime")) < 76000 < int(e.get("endTime")) <= 80600:
                        e.set("endTime", "76000")      # the music stops before the beat drops: leave the yard dark
                if len(lay):
                    el.append(lay); placed += len(lay)
        els[target] = el
    for t in AUTHORED:
        els.setdefault(t, ET.Element("Element", type="model", name=t))
    unplaced = sorted(n for n, el in src.items() if n not in used and el.find(".//Effect") is not None)
    for el in list(ee):
        ee.remove(el)
    ee.extend(timing + [els[t] for t in ORDER])
    de = root.find("DisplayElements")
    keep = [d for d in de if d.get("type") == "timing"]
    for d in list(de):
        de.remove(d)
    de.extend(keep + [ET.Element("Element", collapsed="0", type="model", name=t, visible="1") for t in ORDER])
    ET.indent(tree, "  ")
    tree.write(OUT, encoding="UTF-8", xml_declaration=True)
    # ET writes empty table entries self-closed; Seq.add_db counts "<Effect>" tags, so spell them out
    t = open(OUT, encoding="utf-8").read()
    for tag, inner in (("EffectDB", "Effect"), ("ColorPalettes", "ColorPalette")):
        a = t.index(f"<{tag}>"); z = t.index(f"</{tag}>")
        t = t[:a] + t[a:z].replace(f"<{inner} />", f"<{inner}></{inner}>") + t[z:]
    open(OUT, "w", encoding="utf-8").write(t)
    total = sum(1 for el in src.values() for _ in el.iter("Effect"))
    print(f"vendor effects {total}; placed {placed} (matrix row feeds both bushes); media paths fixed {n_paths}")
    print("vendor rows not used:", unplaced)


def main():
    import_vendor()
    q = Seq(OUT)

    # ---- recolour every vendor effect by where it starts (slow opening vs disco)
    a = q.s.index("<ColorPalettes>"); z = q.s.index("</ColorPalettes>")
    pals = re.findall(r"<ColorPalette>(.*?)</ColorPalette>", q.s[a:z], re.S)
    cache = {}
    def repal(mt):
        tag = mt.group(0)
        pm = re.search(r'palette="(\d+)"', tag)
        if not pm:
            return tag
        st = int(re.search(r'startTime="(\d+)"', tag).group(1))
        key = (int(pm.group(1)), st >= DISCO_AT - 100)
        cache.setdefault(key, recolour(pals[key[0]], key[1]))
        return tag.replace(pm.group(0), 'palette="@%d,%d@"' % (key[0], int(key[1])))
    ee_a = q.s.index("<ElementEffects>")
    q.s = q.s[:ee_a] + re.sub(r'<Effect [^>]*/>', repal, q.s[ee_a:])
    for key, text in cache.items():
        idx = q.add_db("ColorPalettes", text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        q.s = q.s.replace('palette="@%d,%d@"' % (key[0], int(key[1])), f'palette="{idx}"')

    # ---- bars from the vendor's beat track (labels 1-4), reliable once the disco tempo starts
    blk = re.search(r'<Element type="timing" name="Beats">.*?</Element>', q.s, re.S).group(0)
    ones = [int(m.group(2)) for m in re.finditer(r'<Effect label="(\d)" startTime="(\d+)"', blk) if m.group(1) == "1"]
    if not ones:
        ones = [int(m.group(1)) for m in re.finditer(r'startTime="(\d+)"[^>]*label="1"', blk)]
    def bars(a, b):
        st = [a] + [t for t in ones if a + 600 < t < b - 600]
        return list(zip(st, st[1:] + [b]))

    dbc, pc, L = {}, {}, {}
    def ref(t):
        if t not in dbc:
            dbc[t] = q.add_db("EffectDB", t)
        return dbc[t]
    def pref(t):
        if t not in pc:
            pc[t] = q.add_db("ColorPalettes", t)
        return pc[t]
    def put(el, layer, name, s, e, settings, palette):
        L.setdefault(el, {}).setdefault(layer, []).append((name, int(round(s / 25)) * 25, int(round(e / 25)) * 25, ref(settings), pref(palette)))

    # ---------- megatree: merge neighbouring sections that share a look, crossfade on two layers
    disco_n = 0
    looks = []
    for a, b, k in SECS:
        if k == "disco":
            look = [("floor", 100), ("ball", 100), ("beams", 100)][disco_n % 3]; disco_n += 1
        else:
            look = {"ballad": ("candle", 100), "build": ("ball", 45), "hush": ("ball", 20), "turn": ("beams", 100),
                    "finale": ("beams", 140), "out": ("ball", 50)}[k]
        br = {"hush": 25, "ballad": 80}.get(k, 100)
        if looks and looks[-1][2:] == (look, br):
            looks[-1] = (looks[-1][0], b, look, br)
        else:
            looks.append((a, b, look, br))
    for i, (a, b, (name, sp), br) in enumerate(looks):
        x0 = a - 400 if i else a
        x1 = b + 400 if i < len(looks) - 1 else b
        f = fades(3.0 if i == 0 else 0.8, 4.0 if i == len(looks) - 1 else 0.8)
        put("Tree", 10 + i % 2, "Shader", x0, x1, SHADERS[name].format(sp=sp) + f, pal([MAG, CYA, GOLD], br))
    for t in (DISCO_AT, 174900):          # the beat drops in; the finale opens
        put("Tree", 0, "Shockwave", t, t + 1200, RING + ",T_TEXTCTRL_Fadeout=0.50", pal([WARM, GOLD]))

    rot = [MAG, CYA, GOLD, PUR]
    n_fast = 0
    for i, (a, b, k) in enumerate(SECS):
        bs = bars(a, b) if k in FAST else []
        nb = max(1, len(bs))
        fi = 3.0 if i == 0 else 0.5
        fo = 4.0 if k == "out" else 0.5
        f = fades(fi, fo)
        c1, c2 = rot[n_fast % 4], rot[(n_fast + 1) % 4]
        slow_cycles = max(1.0, round((b - a) / 7600))

        put("Star", 0, "On", a, b, ON.format(s=100, e=100) + f, pal([GOLD], {"ballad": 45, "build": 60, "hush": 30}.get(k, 100), 0 if k == "ballad" else 120))

        fl = {"ballad": (BLUE, 30), "build": (AMBER, 35), "hush": None, "finale": (GOLD, 50), "out": (PUR, 40)}.get(k, (c1, 45))
        if fl:
            put("Floodlights", 0, "On", a, b, ON.format(s=100, e=100) + fades(max(fi, 0.75), max(fo, 0.75)), pal([fl[0]], fl[1]))

        if k not in ("hush",):
            put("Garland", 0, "On", a, b, ON.format(s=100, e=100) + f, pal([GOLD if k in ("ballad", "build", "out") else c2], 50, 90))

        # tunnel
        if k in ("ballad", "hush", "out"):
            put("WalkwayStars", 0, "Twinkle", a, b, TWINKLE.format(c=20, s=60) + f, pal([GOLD], 25 if k == "hush" else 45))
        elif k == "build":
            put("WalkwayStars", 0, "Bars", a, b, BARS.format(buf=HPM, d="Left", c=slow_cycles) + f, pal([GOLD, BLUE], 55))
        else:
            put("WalkwayStars", 0, "Bars", a, b, BARS.format(buf=HPM, d="Left", c=nb / (1 if k == "finale" else 2)) + f, pal([c1, c2], 70))

        # dancing arches
        if k in ("ballad", "hush", "out"):
            put("Arches", 1, "On", a, b, ON.format(s=100, e=100) + f, pal([BLUE if k != "out" else PUR], 20, 70))
        elif k == "build":
            put("Arches", 0, "SingleStrand", a, b, CHASE.format(buf=PM, d="Bounce from Left", mix=40, r=slow_cycles) + f, pal([GOLD], 80))
            put("Arches", 1, "On", a, b, ON.format(s=100, e=100) + f, pal([BLUE], 20))
        else:
            put("Arches", 0, "SingleStrand", a, b, CHASE.format(buf=PM, d="Bounce from Left", mix=40, r=nb) + f, pal([c2], 80))
            put("Arches", 1, "On", a, b, ON.format(s=100, e=100) + f, pal([PUR if c2 != PUR else MAG], 22))

        if k == "finale":                  # the vendor's roof row is empty here
            put("Roof", 0, "SingleStrand", a, b, CHASE.format(buf=PP, d="From Middle", mix=25, r=nb / 2) + f, pal([GOLD], 85))
            put("Roof", 1, "On", a, b, ON.format(s=100, e=100) + f, pal([MAG], 45))
            put("Door and Windows", 0, "On", a, b, ON.format(s=100, e=100) + f, pal([GOLD], 65, 80))
            for m in ("BushMatrix01", "BushMatrix02"):      # dance floor under the vendor's disco-ball picture
                put(m, 0, "Shader", a, b, SHADERS["floor"].format(sp=100) + f, pal([MAG], 70))
        # front tree lines and meteor tubes: the vendor rows stop early; give them a slow rise in the disco half
        if k in FAST:
            put("Front Tree Lines", 0, "Bars", a, b, BARS.format(buf="", d="up", c=nb / 2) + f, pal([c1, c2], 65))
            for n, (s, e) in enumerate(bs):
                col = rot[(n_fast + n) % 4]
                right = n % 2 == 0
                put("Walkway", 0, "SingleStrand", s, e, CHASE.format(buf=PP, d="Left-Right" if right else "Right-Left", mix=35, r=1.0), pal([col], 85))
                put("Sidewalk", 0, "SingleStrand", s, e, CHASE.format(buf=PP, d="Right-Left" if right else "Left-Right", mix=35, r=1.0), pal([col], 85))
            n_fast += 1

    n = 0
    for el, layers in L.items():
        assert q.block(el), el
        for layer in sorted(layers):
            effs = sorted(layers[layer], key=lambda x: x[1])
            for x, y in zip(effs, effs[1:]):
                assert x[2] <= y[1], (el, layer, x, y)
            q.add_layer(el, effs)
            n += len(effs)
    q.save()
    for bk in [p for p in os.listdir(SEQ) if p.startswith(os.path.basename(OUT) + "_backup_")]:
        os.remove(os.path.join(SEQ, bk))
    print(f"recoloured palettes {len(cache)}; new effects {n} on {len(L)} rows; bars found {len(ones)}")


if __name__ == "__main__":
    main()
