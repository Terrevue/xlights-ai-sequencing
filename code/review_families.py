"""Prop families used by review_lights.py / review_audio.py (model-name regexes)."""
import re

# prop families, left->right / top->bottom-ish; first matching regex wins
FAMILIES = [
    ("Roof lines",        r"^Roof Line"),
    ("House strips",      r"^House Strip"),
    ("Windows & door",    r"^(Window Frame|Door Frame)"),
    ("Wreaths",           r"^Wreath"),
    ("Meteor tubes L",    r"^Meteor Tube (0[1-9]|1[0-7])$"),
    ("Meteor tubes R",    r"^Meteor Tube (1[89]|2\d|3\d)$"),
    ("House floods",      r"^Flood0[1-4]$"),
    ("Megatree",          r"^Tree$"),
    ("Megatree star",     r"^Star$"),
    ("Spiral trees",      r"^SpiralTree\d$"),
    ("Spiral stars",      r"^SpiralTree\d-Star$"),
    ("Bush matrix L",     r"^BushMatrix02$"),
    ("Bush matrix R",     r"^BushMatrix01$"),
    ("Front trees",       r"^Front Tree"),
    ("Dancing arches",    r"^DancingArch"),
    ("Walkway arches",    r"^WalkwayArch"),
    ("Walkways",          r"^Walkway0"),
    ("Sidewalks",         r"^Sidewalk"),
    ("Garlands",          r"^Garland"),
    ("Small props",       r"^(Nutcracker|Present|Snowman)"),
    ("Spinners",          r"^StarFlakeSpinner"),
    ("Yard floods",       r"^Flood0[5-7]$"),
]


def family(model):
    return next((f for f, rx in FAMILIES if re.search(rx, model)), None)
