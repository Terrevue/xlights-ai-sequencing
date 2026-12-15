#!/usr/bin/env python3
"""Make both bush matrices identical in a sequence: everything goes onto the "BushMatrix" group row.

  - group effects stay; Video/Pictures switch to "Per Model Default" (each matrix shows the whole
    frame - two 50x15 screens instead of one squashed 100x15), generative effects keep spanning both.
  - BushMatrix01/02 own effects are merged (deduped) onto extra group layers as "Per Model Default",
    so both matrices render them identically; the individual rows are emptied.
Dry run unless --live (backup first).   python3 unify_matrices.py [--live] file.xsq
"""
import re, sys
from xsq_copy import Seq

PER_MODEL = ("Video", "Pictures")


def effects_of(block):
    """[[(attrs dict, raw line)] per model-level layer]"""
    out = []
    for L in re.finditer(r'([ \t]*)<EffectLayer>(.*?)\n\1</EffectLayer>\n|[ \t]*<EffectLayer ?/>\n', block, re.S):
        out.append([dict(re.findall(r'(\w+)="([^"]*)"', m.group(0))) for m in re.finditer(r'<Effect [^>]*/>', L.group(0))])
    return out


def main():
    live = "--live" in sys.argv
    path = [a for a in sys.argv[1:] if not a.startswith("--")][0]
    q = Seq(path)
    db_sec = q.s[q.s.index("<EffectDB>"):q.s.index("</EffectDB>")]
    db = [x.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">") for x in re.findall(r"<Effect>(.*?)</Effect>|<Effect/>", db_sec)]
    db = re.findall(r"<Effect>(.*?)</Effect>|<Effect ?/>", db_sec)
    db = [x.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">") for x in db]
    cache = {}

    def per_model(ref):
        s = db[int(ref)]
        if "B_CHOICE_BufferStyle=" in s:
            s2 = re.sub(r"B_CHOICE_BufferStyle=[^,]*", "B_CHOICE_BufferStyle=Per Model Default", s)
        else:
            s2 = ",".join(sorted(([x for x in s.split(",") if x] + ["B_CHOICE_BufferStyle=Per Model Default"]),
                                 key=lambda k: k.split("=")[0]))
        if s2 == s:
            return ref
        if s2 not in cache:
            cache[s2] = q.add_db("EffectDB", s2)
            db.append(s2)
        return str(cache[s2])

    def key(a):
        s = re.sub(r"B_CHOICE_BufferStyle=[^,]*,?", "", db[int(a.get("ref", 0))])
        return (a["name"], a["startTime"], a["endTime"], s)

    g = effects_of(q.block("BushMatrix").group(0))
    seen = {key(a) for L in g for a in L}
    changed = 0
    for L in g:
        for a in L:
            if a["name"] in PER_MODEL:
                nr = per_model(a.get("ref", "0"))
                changed += nr != a.get("ref", "0"); a["ref"] = nr
    extra = []                       # individual effects not already on the group
    for name in ("BushMatrix02", "BushMatrix01"):
        b = q.block(name)
        for L in effects_of(b.group(0)) if b else []:
            for a in L:
                k = key(a)
                if k in seen:
                    continue
                seen.add(k)
                a = dict(a); a["ref"] = per_model(a.get("ref", "0")); a.pop("id", None)
                extra.append(a)
    # pack the extra effects into as few layers as possible (keeping their order)
    layers = []
    for a in extra:
        s, e = int(a["startTime"]), int(a["endTime"])
        for L in layers:
            if all(e <= int(x["startTime"]) or s >= int(x["endTime"]) for x in L):
                L.append(a); break
        else:
            layers.append([a])
    allL = g + [sorted(L, key=lambda x: int(x["startTime"])) for L in layers]
    blk = q.block("BushMatrix").group(0)
    ind = re.match(r"[ \t]*", blk).group(0)
    def row(a):
        attrs = " ".join(f'{k}="{v}"' for k, v in a.items())
        return f"{ind}    <Effect {attrs} />\n"
    new = f'{ind}<Element type="model" name="BushMatrix">\n' + "".join(
        f"{ind}  <EffectLayer>\n" + "".join(row(a) for a in L) + f"{ind}  </EffectLayer>\n" for L in allL) + f"{ind}</Element>\n"
    tail = re.search(r'([ \t]*)<(Strand|SubModelEffectLayer)\b', blk)
    assert not tail, "group has strand rows - not handled"
    q.s = q.s.replace(blk, new, 1)
    for name in ("BushMatrix01", "BushMatrix02"):
        b = q.block(name)
        if b:
            i2 = re.match(r"[ \t]*", b.group(0)).group(0)
            q.s = q.s.replace(b.group(0), f'{i2}<Element type="model" name="{name}">\n{i2}  <EffectLayer/>\n{i2}</Element>\n', 1)
    n_g = sum(len(L) for L in g)
    print(f"{path}: group kept {n_g} effects ({changed} video/pictures -> per model), "
          f"added {len(extra)} merged individual effects on {len(layers)} new layers; 01/02 rows emptied")
    if live:
        q.save()


if __name__ == "__main__":
    main()
