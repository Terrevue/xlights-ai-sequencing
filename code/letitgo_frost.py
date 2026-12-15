#!/usr/bin/env python3
"""Let It Go: replace held blankets of white with ice blue + white sparkles. Writes a copy; the source is not changed.
  python3 code/letitgo_frost.py [sparkle 0-200]"""
import re, sys
SRC = "christmas/sequences/Let It Go-20231204.xsq"
DST = "christmas/sequences/Let It Go - frost.xsq"
ICE = "#64B4FF"
SPARK = int(sys.argv[1]) if len(sys.argv) > 1 else 170

s = open(SRC, encoding="utf-8").read()
m = re.search(r"<ColorPalettes>(.*?)</ColorPalettes>", s, re.S)
pals = re.findall(r"<ColorPalette>(.*?)</ColorPalette>", m.group(1), re.S)
n0 = len(pals)

def white(c):
    return bool(re.fullmatch(r"#[0-9a-fA-F]{6}", c or "")) and min(int(c[i:i + 2], 16) for i in (1, 3, 5)) >= 200

def frost(p, kind):
    d = dict(x.split("=", 1) for x in p.split(",") if "=" in x)
    on = [i for i in range(1, 9) if d.get(f"C_CHECKBOX_Palette{i}") == "1"]
    hit = [i for i in (on[:1] if kind == "On" else on) if white(d.get(f"C_BUTTON_Palette{i}"))]
    if not hit:
        return None
    for i in hit:
        d[f"C_BUTTON_Palette{i}"] = ICE
    d["C_SLIDER_SparkleFrequency"] = str(SPARK)
    d.pop("C_CHECKBOX_MusicSparkles", None)
    d["C_COLOURPICKERCTRL_SparklesColour"] = "#FFFFFF"
    return ",".join(f"{k}={v}" for k, v in sorted(d.items()))

log = []
def fix(mt):
    tag = mt.group(0)
    a = dict(re.findall(r'(\w+)="([^"]*)"', tag))
    if a.get("name") not in ("On", "Color Wash") or "palette" not in a:
        return tag
    st, en = int(a["startTime"]), int(a["endTime"])
    if a["name"] == "On" and en - st < 1000:
        return tag
    if a["name"] == "Color Wash" and not (52000 <= st < 59000):
        return tag
    new = frost(pals[int(a["palette"])], a["name"])
    if new is None:
        return tag
    if new not in pals:
        pals.append(new)
    log.append((st / 1000, en / 1000, a["name"]))
    return re.sub(r'palette="\d+"', f'palette="{pals.index(new)}"', tag)

body = re.sub(r"<Effect [^>]*?/?>", fix, s)
block = "<ColorPalettes>\n" + "".join(f"    <ColorPalette>{p}</ColorPalette>\n" for p in pals) + "  </ColorPalettes>"
mm = re.search(r"<ColorPalettes>.*?</ColorPalettes>", body, re.S)
body = body[:mm.start()] + block + body[mm.end():]
assert all(int(x) < len(pals) for x in re.findall(r'palette="(\d+)"', body))
open(DST, "w", encoding="utf-8").write(body)
print(f"palettes {n0} -> {len(pals)}; effects changed {len(log)}")
import collections
for k, v in sorted(collections.Counter(log).items()):
    print(f"  {k[0]:7.2f}-{k[1]:7.2f} {k[2]:10s} x{v}")
