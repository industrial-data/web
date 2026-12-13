"""One-based frames for Blender, zero-based shot IDs for the English editor."""

from pathlib import Path
import json, math

HERE = Path(__file__).resolve().parent
FIRST = HERE.parent / "three-points"
ORIGINAL = HERE.parents[1] / "ten-high"
REFERENCE = HERE.parent / "work/reference/films/ten-high"
CACHE = HERE / "work"
TIMELINE = json.loads((ORIGINAL / "source/timeline.json").read_text())
CUTS = [math.floor(row[0] * 24 + 0.5) for row in TIMELINE]
assert len(CUTS) == 75 and CUTS[-1] == 8928


def span(i):
    return CUTS[i] + 1, CUTS[i + 1]


def middle(i):
    return sum(span(i)) // 2


UNITS = {
    "gallery": (
        0,
        7,
        9,
        10,
        11,
        12,
        13,
        18,
        19,
        21,
        22,
        23,
        26,
        30,
        31,
        33,
        34,
        36,
        40,
        41,
        43,
        45,
        46,
        47,
        48,
        50,
        51,
        52,
        54,
        55,
        58,
        59,
        62,
        65,
        66,
    ),
    "hall": (4, 14, 15, 16, 25, 28, 37, 38, 39, 42, 49, 56, 57, 63, 72),
    "outside": (1, 2, 3, 6, 8, 20, 24, 27, 29, 32, 35, 44, 53, 60, 61, 64, 67, 68, 69, 70, 71, 73),
    "lab": (5, 17),
}
assert sorted(sum(UNITS.values(), ())) == list(range(74))
CHARTS = {18, 19, 20, 21, 23, 24, 25, 27, 28, 29, 30, 34, 35, 36, 41, 42, 43, 52, 53, 54, 62, 64}
# A slow reframing from an oversize exposure for printed inserts and locked scenery.
INSERTS = {
    0: 0.08,
    7: 0.075,
    8: 0.045,
    10: -0.052,
    26: 0.09,
    44: 0.069,
    59: 0.088,
    65: -0.065,
    71: -0.056,
    72: 0.065,
    73: -0.056,
}
MOVING = set(range(74)) - CHARTS - INSERTS.keys()
INTERNAL = {14, 15, 37, 38, 39, 49, 56, 57}

# Consecutive cuts use consecutive solver states, even where the old pictures
# restarted a take. The final editor uses its own original source offsets.
START_STATE = {14: 0, 15: 85, 37: 48, 38: 124, 39: 247, 49: 0, 56: 0, 57: 158}
STATES = 348
assert START_STATE.keys() == INTERNAL
for i in INTERNAL:
    if i + 1 in INTERNAL:
        assert START_STATE[i] + CUTS[i + 1] - CUTS[i] == START_STATE[i + 1]
    assert START_STATE[i] + CUTS[i + 1] - CUTS[i] <= STATES


def cache_frame(i, f):
    return START_STATE[i] + f - span(i)[0]
