"""Build timing-track-only .xsq files that open cleanly in xLights.

The generated file mirrors the structure xLights itself writes (verified
against sequences saved by xLights 2025.10.2): an <xsequence> root with
head / nextid / Jukebox / ColorPalettes / EffectDB / DataLayers /
DisplayElements / ElementEffects / lastView / TimingTags children.

Timing marks are <Effect> elements with startTime/endTime in integer
milliseconds. Consecutive marks abut (each mark's endTime equals the next
mark's startTime), and all times are snapped to the sequence frame grid.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

FRAME_MS = 25  # xLights default "25 ms" sequence timing


def quantize(ms: float) -> int:
    """Snap a millisecond time to the frame grid."""
    return int(round(ms / FRAME_MS)) * FRAME_MS


def _end_ms(duration_sec: float) -> int:
    """Sequence end on the frame grid. xLights rounds the media duration UP
    to the next frame for the final timing mark's endTime."""
    import math
    return math.ceil(duration_sec * 1000 / FRAME_MS) * FRAME_MS


@dataclass
class TimingTrack:
    name: str
    # (start_ms, end_ms, label) triples; already abutting and quantized
    marks: list[tuple[int, int, str]] = field(default_factory=list)
    active: bool = False


def marks_from_times(times_sec: list[float], duration_sec: float,
                     labels: list[str] | None = None) -> list[tuple[int, int, str]]:
    """Turn a list of event times into abutting (start, end, label) marks.

    Each mark runs from its event to the next event; the final mark runs to
    the end of the sequence. Events that collapse onto the same frame after
    quantization are merged.
    """
    duration_ms = _end_ms(duration_sec)
    starts: list[int] = []
    kept_labels: list[str] = []
    for i, t in enumerate(times_sec):
        ms = quantize(t * 1000)
        if ms >= duration_ms:
            continue
        if starts and ms <= starts[-1]:
            continue
        starts.append(ms)
        kept_labels.append(labels[i] if labels else "")

    marks = []
    for i, start in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else duration_ms
        marks.append((start, end, kept_labels[i]))
    return marks


def marks_from_spans(spans: list[tuple[float, float, str]],
                     duration_sec: float) -> list[tuple[int, int, str]]:
    """Turn labeled (start_sec, end_sec, label) spans into abutting marks."""
    duration_ms = _end_ms(duration_sec)
    marks: list[tuple[int, int, str]] = []
    for start_s, end_s, label in spans:
        start = quantize(start_s * 1000)
        end = min(quantize(end_s * 1000), duration_ms)
        if marks:
            start = max(start, marks[-1][1])
        if end <= start:
            continue
        marks.append((start, end, label))
    return marks


def build_xsq(media_path: str, duration_sec: float, tracks: list[TimingTrack],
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
    ET.SubElement(root, "ColorPalettes")
    ET.SubElement(root, "EffectDB")
    ET.SubElement(root, "DataLayers")

    display = ET.SubElement(root, "DisplayElements")
    for track in tracks:
        ET.SubElement(display, "Element", {
            "collapsed": "1", "type": "timing", "name": track.name,
            "visible": "1", "views": "",
            "active": "1" if track.active else "0",
        })

    element_effects = ET.SubElement(root, "ElementEffects")
    for track in tracks:
        element = ET.SubElement(element_effects, "Element",
                                {"type": "timing", "name": track.name})
        layer = ET.SubElement(element, "EffectLayer")
        for start, end, label in track.marks:
            ET.SubElement(layer, "Effect", {
                "label": label, "startTime": str(start), "endTime": str(end),
            })

    ET.SubElement(root, "lastView").text = "0"
    timing_tags = ET.SubElement(root, "TimingTags")
    for n in range(10):
        ET.SubElement(timing_tags, "Tag", {"number": str(n), "position": "-1"})

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    return tree


def write_xsq(path: str, tree: ET.ElementTree) -> None:
    tree.write(path, encoding="UTF-8", xml_declaration=True)
