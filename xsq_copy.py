#!/usr/bin/env python3
"""Copy effect rows between elements inside one .xsq (text-level, keeps xLights formatting).

    from xsq_copy import Seq
    q = Seq("song.xsq"); q.copy("Tree", "BushMatrix01", strands=range(15)); q.save()

copy(src, dst, strands=None): dst gets src's model-level EffectLayers; with `strands`, also src's
<Strand index=i> rows for those indices (renumbered 0..). Refuses if dst already has effects.
Adds a visible row for dst in <DisplayElements> (after src's row) if missing. save() backs up first.
"""
import re, shutil, time


class Seq:
    def __init__(self, path):
        self.path = path
        self.s = open(path, encoding="utf-8").read()

    def block(self, name):
        m = re.search(r'([ \t]*)<Element type="model" name="%s">.*?\n\1</Element>\n' % re.escape(name), self.s, re.S)
        if m:
            return m
        return re.search(r'[ \t]*<Element type="model" name="%s" ?/>\n' % re.escape(name), self.s)

    def has_effects(self, name):
        b = self.block(name)
        return bool(b) and "<Effect " in b.group(0)

    def copy(self, src, dst, strands=None):
        if self.has_effects(dst):
            raise SystemExit(f"{dst} already has effects")
        b = self.block(src)
        assert b and "<Effect " in b.group(0), src
        txt = b.group(0)
        sp = re.compile(r'([ \t]*)<Strand index="(\d+)">.*?\n\1</Strand>\n|[ \t]*<Strand index="(\d+)" ?/>\n', re.S)
        keep = list(strands) if strands is not None else []
        def strand_sub(m):
            i = int(m.group(2) or m.group(3))
            if i in keep:
                return re.sub(r'<Strand index="\d+"', f'<Strand index="{keep.index(i)}"', m.group(0), 1)
            return ""
        txt = sp.sub(strand_sub, txt)
        txt = txt.replace(f'name="{src}"', f'name="{dst}"', 1)
        old = self.block(dst)
        if old:
            self.s = self.s.replace(old.group(0), txt, 1)
        else:
            self.s = self.s.replace(b.group(0), b.group(0) + txt, 1)
        a = self.s.index("<DisplayElements>"); z = self.s.index("</DisplayElements>")
        de = self.s[a:z]
        row = re.search(r'([ \t]*)<Element collapsed="\d" type="model" name="%s" visible="(\d)" ?/>\n' % re.escape(dst), de)
        if row:
            de = de.replace(row.group(0), row.group(0).replace(f'visible="{row.group(2)}"', 'visible="1"'), 1)
        else:
            srow = re.search(r'([ \t]*)<Element collapsed="\d" type="model" name="%s" visible="\d" ?/>\n' % re.escape(src), de)
            new = f'{srow.group(1) if srow else "    "}<Element collapsed="0" type="model" name="{dst}" visible="1" />\n'
            de = de.replace(srow.group(0), srow.group(0) + new, 1) if srow else de + new
        self.s = self.s[:a] + de + self.s[z:]

    def save(self):
        import xml.etree.ElementTree as ET
        ET.fromstring(self.s)
        # every effect must point at an existing EffectDB / ColorPalette entry
        for tag, inner, attr in (("EffectDB", "Effect", "ref"), ("ColorPalettes", "ColorPalette", "palette")):
            a = self.s.index(f"<{tag}>"); z = self.s.index(f"</{tag}>", a)
            n = len(re.findall(r"<%s>" % inner, self.s[a:z]))
            top = max([int(x) for x in re.findall(r'<Effect ref="\d+"[^>]*? %s="(\d+)"' % attr if attr == "palette" else r'<Effect ref="(\d+)"', self.s)] or [-1])
            if top >= n:
                raise SystemExit(f"refusing to save: an effect points at {tag} entry {top}, only {n} exist")
        shutil.copy2(self.path, self.path + time.strftime("_backup_%Y%m%d_%H%M%S"))
        open(self.path, "w", encoding="utf-8").write(self.s)


def _layers(block):
    return list(re.finditer(r'([ \t]*)<EffectLayer>.*?\n\1</EffectLayer>\n|[ \t]*<EffectLayer ?/>\n', block, re.S))


def _extend(self, element, layer, start_ms, new_end_ms):
    """Set the end of the effect starting at start_ms on element's layer; refuses to overlap the next one."""
    b = self.block(element)
    blk = b.group(0)
    L = _layers(blk)[layer]
    lt = L.group(0)
    effs = [(int(m.group(1)), int(m.group(2))) for m in re.finditer(r'startTime="(\d+)" endTime="(\d+)"', lt)]
    starts = sorted(s for s, _ in effs)
    nxt = [s for s in starts if s > start_ms]
    if nxt and new_end_ms > nxt[0]:
        raise SystemExit(f"{element} L{layer}: {new_end_ms} would overlap effect at {nxt[0]}")
    lt2, n = re.subn(r'startTime="%d" endTime="\d+"' % start_ms, f'startTime="{start_ms}" endTime="{new_end_ms}"', lt)
    assert n == 1, (element, layer, start_ms, n)
    blk2 = blk[:L.start()] + lt2 + blk[L.end():]
    self.s = self.s.replace(blk, blk2, 1)


def _add_db(self, tag, text):
    """Append an EffectDB / ColorPalettes entry; returns its index."""
    a = self.s.index(f"<{tag}>"); z = self.s.index(f"</{tag}>", a)
    sec = self.s[a:z]
    inner = "Effect" if tag == "EffectDB" else "ColorPalette"
    n = len(re.findall(r"<%s>" % inner, sec))
    ind = re.search(r"\n([ \t]*)<%s>" % inner, sec)
    pad = ind.group(1) if ind else "    "
    esc = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    self.s = self.s[:z].rstrip(" \t") + f"{pad}<{inner}>{esc}</{inner}>\n  " + self.s[z:]
    return n


def _add_layer(self, element, effects):
    """Append a new EffectLayer to element with [(name, start_ms, end_ms, ref, palette)]."""
    b = self.block(element)
    blk = b.group(0)
    ind = re.match(r"[ \t]*", blk).group(0)
    rows = "".join(f'{ind}    <Effect ref="{r}" name="{n}" startTime="{s}" endTime="{e}" palette="{p}" />\n'
                   for n, s, e, r, p in effects)
    layer = f"{ind}  <EffectLayer>\n{rows}{ind}  </EffectLayer>\n"
    if blk.rstrip().endswith("/>"):
        blk2 = blk.replace(" />", ">", 1).replace("/>", ">", 1) + layer + f"{ind}</Element>\n"
    else:
        # insert after the last model-level EffectLayer (before any Strand/SubModel rows)
        Ls = _layers(blk)
        at = Ls[-1].end() if Ls else blk.index("\n") + 1
        blk2 = blk[:at] + layer + blk[at:]
    self.s = self.s.replace(blk, blk2, 1)


Seq.extend = _extend
Seq.add_db = _add_db
Seq.add_layer = _add_layer
