"""Source frames for the English widescreen and portrait edits. Indices start at zero."""

from pathlib import Path
import json

root = Path(__file__).resolve().parent
cache = root / "work"
src = cache / "original" / "source"
wide = json.loads((src / "timeline.json").read_text())
vertical = json.loads((src / "vertical/cuts.json").read_text())


def bounds(cuts, i):
    return round(cuts[i][0] * 24) + 1, round(cuts[i + 1][0] * 24)


def length(cuts, i):
    a, b = bounds(cuts, i)
    return b + 1 - a


# Shots where the action and all camera parallax come from consecutive frames.
live = {
    "room": (1, 10, 17, 18, 27, 8, 26, 45, 53, 23, 49, 30, 31, 44, 5, 3),
    "deck": (54, 55, 56, 57),
    "gauge": (35, 36, 38),
    "yard": (7, 11, 48, 0, 4, 19, 34),
}
action = {i for ids in live.values() for i in ids}
# Inserts contain no performers. A slow lens push keeps the fine lines, printed
# type and railings sharp. The charts themselves always animate at 24 fps.
inserts = {"room": (2, 9, 12, 14, 50, 52), "yard": (43, 46, 47, 51), "deck": (58,)}
plates = {i for ids in inserts.values() for i in ids}
assert not action.intersection(plates)


def plate(i):
    start, end = bounds(wide, i)
    if i in plates:
        return cache / "plates" / f"view-{(start + end) // 2:04d}.jpg"
    # Backplates under the chart animations use an existing frame from the take.
    return cache / "frames" / f"view-{start:04d}.jpg"


def widened_frame(i, k):
    return cache / "frames" / f"view-{bounds(wide, i)[0] + k:04d}.jpg"


# Wide take, source-frame offset. No speed changes on performances. For two
# short-only lines the alternate jaw track is attached in portrait.py.
takes = [
    (4, 28),
    (1, 47),
    (2, 0),
    (0, 0),
    (9, 0),
    (10, 0),
    (11, 19),
    (15, 0),
    (17, 36),
    (18, 87),
    (7, 12),
    (0, 15),
    (23, 1),
    (23, 42),
    (30, 17),
    (25, 0),
    (26, 0),
    (19, 5),
    (30, 0),
    (35, 7),
    (36, -30),
    (40, 0),
    (46, 0),
    (13, 0),
    (44, 0),
    (45, 0),
    (49, 72),
    (50, 0),
    (52, 0),
    (53, 6),
    (54, 4),
    (55, 4),
    (51, 0),
    (57, 1),
    (58, 0),
]
assert len(takes) == len(vertical) - 1
# Open the camera aperture in Blender where a vertical crop would lose a face,
# the edges of an instrument, or a label on a practical screen.
portrait_motion = {
    "room": (1, 8, 12, 13, 24, 5, 9, 16, 25, 26, 29),
    "deck": (30, 31, 33),
    "gauge": (19, 20),
}
portrait_plate = {"room": (2, 4, 27, 28), "yard": (3, 23, 32), "deck": (34,)}
fixed = {7, 15, 18, 21, 22}
vertical_live = {i for ids in portrait_motion.values() for i in ids}
vertical_stills = {i for ids in portrait_plate.values() for i in ids}


def handle(i):
    shot, offset = takes[i]
    first = bounds(wide, shot)[0] + offset
    last = first + length(vertical, i) - 1
    if i in vertical_stills:
        first = last = sum(bounds(wide, shot)) // 2
    return first, last


def portrait_file(i, k):
    first, last = handle(i)
    return cache / "portrait" / f"{i:02d}" / f"view-{min(first + k, last):04d}.jpg"
