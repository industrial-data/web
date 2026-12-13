"""One-based frames for Blender, zero-based shot IDs for the English editor."""

from pathlib import Path
import json, math

HERE = Path(__file__).resolve().parent
FIRST = HERE.parent / "three-points"
ORIGINAL = HERE.parents[1] / "the-fourth-point"
REFERENCE = HERE / "work/editor/films/the-fourth-point"
CACHE = HERE / "work"
TIMELINE = json.loads((ORIGINAL / "source/timeline.json").read_text())
CUTS = [math.floor(row[0] * 24 + 0.5) for row in TIMELINE]
assert len(CUTS) == 104 and CUTS[-1] == 9408


def span(i):
    return CUTS[i] + 1, CUTS[i + 1]


def middle(i):
    return sum(span(i)) // 2


# These are source shots from the clean Film II Blender negative, before text.
# Individual trims are matched to the dialogue envelope by conform_cast.py.
STOCK = {
    3: 9,
    4: 3,
    5: 12,
    6: 11,
    7: 60,
    8: 2,
    11: 3,
    12: 31,
    14: 9,
    15: 11,
    18: 6,
    19: 33,
    20: 40,
    22: 11,
    27: 11,
    28: 9,
    29: 22,
    31: 12,
    34: 11,
    36: 60,
    41: 9,
    42: 40,
    45: 50,
    48: 45,
    49: 58,
    52: 48,
    56: 46,
    59: 50,
    62: 58,
    63: 51,
    64: 55,
    65: 3,
    68: 47,
    71: 60,
    74: 50,
    76: 55,
    78: 3,
    79: 48,
    82: 58,
    84: 60,
    85: 51,
    89: 45,
    92: 68,
    93: 70,
    94: 68,
    96: 70,
    97: 68,
    98: 70,
    100: 69,
}
# Inserts keep Ruth's radio dialogue over the listener, production and evidence.
UNITS = {
    "leo": (1, 2, 17, 24, 30, 47, 53, 57, 66, 75, 88, 90),
    "archive": (0, 67, 69, 70, 91),
    "qc": (
        21,
        23,
        25,
        26,
        32,
        33,
        38,
        39,
        40,
        43,
        44,
        46,
        51,
        54,
        55,
        58,
        60,
        61,
        72,
        73,
        80,
        81,
        83,
        87,
    ),
    "pilot": (9, 10, 13, 16, 35, 37, 50, 77, 86, 101),
    "river": (95, 99, 102),
}
# Hold one source through adjacent speech beats. Overlays change independently.
# Mapping is from the original shot index to the camera supplying that interval.
EXTEND = {
    14: 13,
    24: 23,
    25: 23,
    26: 23,
    27: 23,
    28: 23,
    30: 32,
    31: 32,
    33: 32,
    41: 40,
    42: 40,
    44: 43,
    45: 43,
    46: 43,
    49: 50,
    52: 51,
    55: 54,
    56: 54,
    59: 58,
    61: 60,
    62: 60,
    68: 69,
    73: 72,
    82: 81,
    85: 86,
}
for i in EXTEND:
    STOCK.pop(i, None)
for name, ids in list(UNITS.items()):
    additions = [j for j, src in EXTEND.items() if src in ids]
    UNITS[name] = tuple(sorted(set(ids).difference(EXTEND) | set(additions)))
GENERATED = set(sum(UNITS.values(), ()))
assert sorted([*sum(UNITS.values(), ()), *STOCK]) == list(range(103))
CHARTS = {23, 25, 26, 32, 33, 43, 44, 46, 50, 51, 54, 55, 58, 60, 61, 72, 73, 87, 101}
INSERTS = {
    9: 0.075,
    10: 0.09,
    13: -0.065,
    16: 0.07,
    21: 0.07,
    35: -0.085,
    38: 0.06,
    39: -0.05,
    40: 0.07,
    69: 0.12,
    70: 0.065,
    80: 0.09,
    81: 0.07,
    83: -0.095,
    86: 0.085,
}
for i, src in EXTEND.items():
    if src in INSERTS:
        INSERTS[i] = INSERTS[src]
    else:
        CHARTS.add(i)


def run(i):
    src = EXTEND.get(i, i)
    group = [src] + [n for n, s in EXTEND.items() if s == src]
    assert len(group) == max(group) - min(group) + 1
    return span(min(group))[0], span(max(group))[1]


MOVING = GENERATED - CHARTS - INSERTS.keys()
RESULTS = json.loads((HERE / "assets/pilot.json").read_text())

SPEED = 2.58


def sail(f):
    return -9 + SPEED * (f - span(95)[0]) / 24


# These dial faces are remote setting indicators, never physical units.
RANGES = ((-2, 2), (-1, 3))


def settings(shot, f):
    a, b = span(shot)
    t = (f - a) / (b - a)
    u = max(0, min(1, (t - 0.15) / 0.60))
    u = u * u * (3 - 2 * u)
    p = RESULTS["points"]
    best = RESULTS["candidates"][RESULTS["chosen"]]
    start, end = ([0, 1], p[0]) if shot == 37 else (p[2], best)
    return tuple(x + u * (y - x) for x, y in zip(start[:2], end[:2]))


def angle(j, val):
    lo, hi = RANGES[j]
    return math.radians(-132 + 264 * (val - lo) / (hi - lo))
