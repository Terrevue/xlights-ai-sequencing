"""Full .xsq sequence writer for the auto-sequencer.

Extends the timing-only writer (xsq_timing) to complete sequences: model
elements with layered effects, a deduplicated EffectDB and ColorPalettes
pool — mirroring the file structure xLights 2025.10.2 saves.

Rules enforced here so the composer can't emit a corrupt file:
  - all times quantized to the frame grid
  - within one (element, layer), effects may not overlap (adds are
    rejected, not clipped — the composer decides what to do)
  - EffectDB / palette strings are pooled and referenced by index
"""

from __future__ import annotations

import bisect
import xml.etree.ElementTree as ET

from xsq_timing import FRAME_MS, TimingTrack, quantize, _end_ms


class SequenceBuilder:
    def __init__(self) -> None:
        self._effectdb: dict[str, int] = {}
        self._palettes: dict[str, int] = {}
        self.timing_tracks: list[TimingTrack] = []
        # element name -> layer index -> sorted list of (start, end, name, ref, pal)
        self._elements: dict[str, dict[int, list[tuple]]] = {}
        self._element_order: list[str] = []

    # -- pools -----------------------------------------------------------
    def _pool(self, pool: dict[str, int], value: str) -> int:
        if value not in pool:
            pool[value] = len(pool)
        return pool[value]

    # -- content ---------------------------------------------------------
    def add_timing_track(self, track: TimingTrack) -> None:
        self.timing_tracks.append(track)

    def add_effect(self, element: str, layer: int, effect_name: str,
                   settings: str, palette: str,
                   start_ms: float, end_ms: float) -> bool:
        """Add one effect placement. Returns False (and adds nothing) if it
        would overlap an existing effect on the same element+layer or is
        shorter than one frame after quantization."""
        start, end = quantize(start_ms), quantize(end_ms)
        if end - start < FRAME_MS:
            return False
        layers = self._elements.setdefault(element, {})
        if element not in self._element_order:
            self._element_order.append(element)
        placed = layers.setdefault(layer, [])
        starts = [p[0] for p in placed]
        i = bisect.bisect_left(starts, start)
        if i > 0 and placed[i - 1][1] > start:
            return False
        if i < len(placed) and placed[i][0] < end:
            return False
        ref = self._pool(self._effectdb, settings)
        pal = self._pool(self._palettes, palette) if palette else None
        placed.insert(i, (start, end, effect_name, ref, pal))
        return True

    def occupied_until(self, element: str, layer: int, t_ms: float) -> int:
        """End of the effect covering t_ms on element+layer, or 0."""
        placed = self._elements.get(element, {}).get(layer, [])
        starts = [p[0] for p in placed]
        i = bisect.bisect_right(starts, quantize(t_ms))
        if i > 0 and placed[i - 1][1] > t_ms:
            return placed[i - 1][1]
        return 0

    def stats(self) -> dict:
        n = sum(len(v) for layers in self._elements.values() for v in layers.values())
        return {"effects": n, "elements": len(self._elements),
                "effectdb": len(self._effectdb), "palettes": len(self._palettes)}

    # -- serialization ---------------------------------------------------
    def build(self, media_path: str, duration_sec: float,
              song: str = "", artist: str = "", album: str = "",
              xlights_version: str = "2025.10.2") -> ET.ElementTree:
        root = ET.Element("xsequence", {
            "BaseChannel": "0", "ChanCtrlBasic": "0", "ChanCtrlColor": "0",
            "FixedPointTiming": "1", "ModelBlending": "true",
        })
        head = ET.SubElement(root, "head")
        for tag, text in [
            ("version", xlights_version), ("author", ""), ("author-email", ""),
            ("author-website", ""), ("song", song), ("artist", artist),
            ("album", album), ("MusicURL", ""), ("comment", ""),
            ("sequenceTiming", f"{FRAME_MS} ms"), ("sequenceType", "Media"),
            ("mediaFile", media_path),
            ("sequenceDuration", f"{duration_sec:.3f}"),
        ]:
            ET.SubElement(head, tag).text = text
        ET.SubElement(head, "imageDir")

        ET.SubElement(root, "nextid").text = "1"
        ET.SubElement(root, "Jukebox")

        palettes_el = ET.SubElement(root, "ColorPalettes")
        for pstr in self._palettes:  # insertion order == index order
            ET.SubElement(palettes_el, "ColorPalette").text = pstr
        db_el = ET.SubElement(root, "EffectDB")
        for settings in self._effectdb:
            ET.SubElement(db_el, "Effect").text = settings
        ET.SubElement(root, "DataLayers")

        display = ET.SubElement(root, "DisplayElements")
        for track in self.timing_tracks:
            ET.SubElement(display, "Element", {
                "collapsed": "1", "type": "timing", "name": track.name,
                "visible": "1", "views": "",
                "active": "1" if track.active else "0"})
        for name in self._element_order:
            ET.SubElement(display, "Element", {
                "collapsed": "0", "type": "model", "name": name,
                "visible": "1", "views": ""})

        ee = ET.SubElement(root, "ElementEffects")
        for track in self.timing_tracks:
            el = ET.SubElement(ee, "Element", {"type": "timing", "name": track.name})
            layer = ET.SubElement(el, "EffectLayer")
            for start, end, label in track.marks:
                ET.SubElement(layer, "Effect", {
                    "label": label, "startTime": str(start), "endTime": str(end)})
        for name in self._element_order:
            el = ET.SubElement(ee, "Element", {"type": "model", "name": name})
            layers = self._elements[name]
            for layer_idx in range(max(layers) + 1):
                layer_el = ET.SubElement(el, "EffectLayer")
                for start, end, ename, ref, pal in layers.get(layer_idx, []):
                    attrs = {"ref": str(ref), "name": ename,
                             "startTime": str(start), "endTime": str(end)}
                    if pal is not None:
                        attrs["palette"] = str(pal)
                    ET.SubElement(layer_el, "Effect", attrs)

        ET.SubElement(root, "lastView").text = "0"
        tags = ET.SubElement(root, "TimingTags")
        for n in range(10):
            ET.SubElement(tags, "Tag", {"number": str(n), "position": "-1"})

        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ")
        return tree

    def write(self, path: str, media_path: str, duration_sec: float, **meta) -> None:
        tree = self.build(media_path, duration_sec, **meta)
        tree.write(path, encoding="UTF-8", xml_declaration=True)


def sequence_end_ms(duration_sec: float) -> int:
    return _end_ms(duration_sec)
