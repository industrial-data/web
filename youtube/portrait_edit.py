"""East Quay sequels. Portrait camera trims, chart animation and delivery checks."""

import importlib.util
import json
import subprocess as sp
import sys
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import av
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from prepare import FF, FILMS, LANGS, ff, signature
from shorts import EDITS, LENGTH, SLUG, paths
from verify import subtitles

BASE = FILMS / "blender"
sys.path.insert(0, str(BASE / "three-points"))
from finish import grade

DRY = json.loads((FILMS / "ten-high/source/data.json").read_text())
RUNS = DRY["runs"]
PILOT = json.loads((BASE / "the-fourth-point/assets/pilot.json").read_text())
W, H = 1080, 1920
WHITE = "#fff8e9"
TEAL = "#77e6db"
GOLD = "#ffbf68"
MUTE = "#afc7d4"
GRID = "#345366"
INK = "#061421"
FONTS = Path("/Library/Fonts")
DARK = np.array([5, 15, 25], np.uint8)


@lru_cache(None)
def font(size, weight):
    return ImageFont.truetype(str(FONTS / f"Roboto-{weight}.ttf"), size)


def text(d, x, y, line, px, fill=WHITE, weight="Bold", anchor="ls", width=904):
    while font(px, weight).getlength(line) > width:
        px -= 1
    d.text((x, y), line, font=font(px, weight), fill=fill, anchor=anchor)


def marker(d, x, y, r, color):
    d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def unit(x):
    return max(0, min(1, x))


def ease(x):
    x = unit(x)
    return x * x * (3 - 2 * x)


def eyebrow(d, y, label):
    d.line((82, y - 14, 144, y - 14), GOLD, 6)
    text(d, 168, y, label.upper(), 36, TEAL, "Bold", width=760)


def hero(d, label, title, sub="", accent=WHITE, y=1200):
    eyebrow(d, y - 112, label)
    text(d, 78, y, title, 97, accent, "Black", width=847)
    if sub:
        text(d, 82, y + 78, sub, 49, WHITE, "Medium", width=834)


@lru_cache(None)
def backdrop(i):
    # Keep chart titles and hero values well clear of player controls.
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    halo = np.exp(-((xx - 820) ** 2 + (yy - 690) ** 2) / 670000.0)
    rgb = DARK + halo[:, :, None] * np.array([9, 27, 34], np.float32)
    rng = np.random.default_rng(42)
    rgb += rng.normal(0, 1.1, (H, W, 1)).astype(np.float32)
    im = Image.fromarray(rgb.astype(np.uint8))
    d = ImageDraw.Draw(im)
    eyebrow(d, 222, "East Quay   /   " + ("Ten High" if i == 2 else "The Fourth Point"))
    return im


def axis(d, axis_name, low, high, ticks, top=550, bottom=1100):
    text(d, 82, top - 62, axis_name, 38, MUTE, "Medium")
    for val in ticks:
        y = bottom - (val - low) / (high - low) * (bottom - top)
        d.line((170, y, 917, y), GRID, 3)
        text(d, 141, y + 12, str(val), 32, MUTE, "Medium", "rs")


def assay(d, f):
    late = f > 1200
    text(d, 78, 366, "71 lab results" if late else "Batch 71", 92, WHITE, "Black")
    axis(d, "Solvent left in the solids (%)", 4.0, 5.6, [4.0, 4.4, 4.8, 5.2, 5.6])
    start = 1803 if late else 762
    n = round(71 * ease((f - start) / 53)) if late else 61 + round(10 * ease((f - start) / 55))
    pts = [(170 + k * 747 / 70, 1100 - (r["solvent"] - 4) * 550 / 1.6) for k, r in enumerate(RUNS)]
    for k, (x, y) in enumerate(pts[:n]):
        col = TEAL if k < 61 else GOLD
        if k:
            d.line([pts[k - 1], (x, y)], col, 4)
        marker(d, x, y, 7 if k < 61 else 10, col)
    for k in (1, 20, 40, 60, 71):
        text(d, pts[k - 1][0], 1154, str(k), 33, MUTE, "Medium", "ms")
    text(d, 540, 1212, "Batch number", 36, MUTE, "Medium", "ms")
    if n == 71:
        x, y = pts[-1]
        r = 20 + 6 * np.sin(f * 0.14)
        d.ellipse((x - r, y - r, x + r, y + r), outline=GOLD, width=3)
    text(d, 82, 1375, "10 in a row" if late else "5.28%", 103, GOLD, "Black")
    text(d, 82, 1440, "High residual solvent" if late else "Final lab result", 44)


def rank(d, f):
    text(d, 78, 361, "What predicts", 92, WHITE, "Black")
    text(d, 78, 458, "solvent?", 92, WHITE, "Black")
    text(d, 82, 583, "Random forest   /   Top four inputs", 43, TEAL)
    names = ["Torque variation / mean", "Mean torque", "Speed variation / mean", "Mean speed"]
    for k, (_, _, phase, value) in enumerate(DRY["initial"][:4]):
        y = 720 + 174 * k
        col = GOLD if k < 2 and f >= 4269 else TEAL
        text(d, 82, y, names[k], 47, width=615)
        text(d, 918, y, f"{value:.2f}%", 49, col, "Bold", "rs")
        progress = ease((f - 3495 - 12 * k) / 36)
        d.line((82, y + 44, 918, y + 44), GRID, 22)
        d.line((82, y + 44, 82 + 836 * value * progress / 17, y + 44), col, 22)
        text(
            d,
            82,
            y + 104,
            ("Heating" if phase == "Heat" else "Breaking up the cake"),
            34,
            MUTE,
            "Medium",
        )
    text(d, 82, 1450, "Share of total model importance", 39, MUTE, "Medium")


def torque(im, d, f):
    all_runs = f >= 4879
    text(d, 78, 368, "All 71 batches" if all_runs else "Two batches", 90, WHITE, "Black")
    axis(d, "Agitator torque (N·m)", 0, 80, [0, 20, 40, 60, 80])
    for n, label in enumerate(["Break up", "Heat", "Cool"]):
        x = 170 + 249 * n
        if n:
            d.line((x, 550, x, 1100), GRID, 3)
        text(d, x + 124, 1175, label, 41, WHITE, "Bold", "ms")

    def draw_run(ctx, r, color, width, p):
        vals = np.concatenate(
            [np.array(row)[:-1] for row in r["alignedTorque"]] + [r["alignedTorque"][-1][-1:]]
        )
        pts = [(170 + 747 * j / 90, 1100 - float(v) * 550 / 80) for j, v in enumerate(vals)]
        n = round(90 * p) + 1
        ctx.line(pts[:n], color, width, joint="curve")
        if not all_runs and n > 1:
            marker(ctx, *pts[n - 1], 10, color)

    if all_runs:
        layer = im.copy()
        line = ImageDraw.Draw(layer)
        for r in RUNS[: round(71 * ease((f - 4879) / 40))]:
            draw_run(line, r, GOLD if r["quality"] == "High-Solvent" else TEAL, 3, 1)
        im.paste(Image.blend(im, layer, 0.56))
        text(d, 82, 1334, "Last ten", 52, GOLD)
        text(d, 82, 1414, "Earlier batches", 52, TEAL)
    else:
        for j, k in enumerate([34, 69]):
            r = RUNS[k - 1]
            color = (TEAL, GOLD)[j]
            draw_run(d, r, color, 7, ease((f - 4717 - 11 * j) / 81))
            text(d, 82, 1320 + 82 * j, f"Batch {k}", 48, color)
            text(d, 925, 1320 + 82 * j, f"{r['solvent']:.2f}% solvent", 46, color, "Medium", "rs")


def scatter(d, f):
    text(d, 78, 370, "Mean torque", 93, WHITE, "Black")
    axis(d, "Residual solvent (%)", 4, 5.6, [4.0, 4.4, 4.8, 5.2, 5.6])
    for r in RUNS[: round(71 * ease((f - 4993) / 45))]:
        marker(
            d,
            170 + 747 * (r["heatStats"][0] - 5) / 30,
            1100 - (r["solvent"] - 4) * 550 / 1.6,
            10,
            GOLD if r["quality"] == "High-Solvent" else TEAL,
        )
    for k in [5, 15, 25, 35]:
        text(d, 170 + 747 * (k - 5) / 30, 1160, str(k), 35, MUTE, "Medium", "ms")
    text(d, 82, 1247, "Average during heating (N·m)", 44)
    text(d, 82, 1408, f"r = {DRY['heatMeanR']:.3f}", 90, GOLD, "Black")


@lru_cache(None)
def surface():
    # The archived Gaussian process grid has temperature increasing upward.
    z = np.array(PILOT["prior"]).reshape(41, 41, 2)[::-1]
    mu, sd = cv.split(cv.resize(z, (736, 736), interpolation=cv.INTER_CUBIC))
    v = np.clip((mu - 0.62) / 0.18, 0, 1)[:, :, None]
    a = np.clip(sd, 0, 1)[:, :, None] ** 2
    rgb = (1 - v) * np.array([9, 46, 74]) + v * np.array([25, 154, 144])
    rgb = rgb * (1 - a) + np.array([201, 214, 220]) * a
    # Mean-score contours, with the palest regions showing high uncertainty.
    for t in np.arange(0.64, 0.80, 0.02):
        lines, _ = cv.findContours((mu > t).astype(np.uint8), cv.RETR_LIST, cv.CHAIN_APPROX_NONE)
        cv.drawContours(rgb, lines, -1, (91, 179, 178), 2)
    return Image.fromarray(rgb.astype(np.uint8))


def trial_map(im, d, f):
    design = f < 3200
    choose = f > 6500
    step = f - 2637 if design else f - 3695
    title = (
        "Plan the first three"
        if design
        else "Three options"
        if choose
        else "One trial left"
        if f >= 3988
        else "A rough map"
    )
    text(d, 78, 364, title, 90, WHITE, "Black")
    text(d, 82, 490, "Temperature", 44, MUTE, "Medium")
    if not design:
        base = im.crop((143, 536, 879, 1272))
        im.paste(Image.blend(base, surface(), ease(step / 35)), (143, 536))
    for k in range(5):
        d.line((143, 536 + 184 * k, 879, 536 + 184 * k), GRID, 2)
        d.line((143 + 184 * k, 536, 143 + 184 * k, 1272), GRID, 2)
    text(d, 890, 1336, "Flow", 44, MUTE, "Medium", "rs")

    def xy(row):
        return 143 + 184 * (row[0] + 2), 1272 - 184 * (row[1] + 1)

    pts = [xy(row) for row in PILOT["points"]]
    if design:
        for j, p in enumerate(pts):
            q = pts[(j + 1) % 3]
            ratio = ease((step - 124 - 22 * j) / 24)
            d.line((p, (p[0] + ratio * (q[0] - p[0]), p[1] + ratio * (q[1] - p[1]))), TEAL, 6)
    for j, (x, y) in enumerate(pts):
        if design and step < 8 + j * 32:
            continue
        marker(d, x, y, 36, WHITE)
        marker(d, x, y, 30, INK)
        text(d, x, y + 14, str(j + 1), 40, WHITE, "Bold", "ms")
        if not design:
            tx = x + (-55 if j == 2 else 53)
            d.text(
                (tx, y + 14),
                f"{PILOT['points'][j][2]:.2f}",
                font=font(39, "Black"),
                fill=WHITE,
                stroke_fill=INK,
                stroke_width=5,
                anchor="rs" if j == 2 else "ls",
            )
    if design:
        for j in range(4):
            x = 178 + j * 190
            d.rounded_rectangle(
                (x - 63, 1370, x + 63, 1480), radius=15, outline=TEAL if j < 3 else GOLD, width=4
            )
            text(
                d,
                x,
                1442,
                str(j + 1) if j < 3 else "?",
                55,
                WHITE if j < 3 else GOLD,
                "Black",
                "ms",
            )
    elif choose or f >= 3988:
        for j, row in enumerate(PILOT["candidates"]):
            x, y = xy(row)
            col = GOLD if j == PILOT["chosen"] else WHITE
            marker(d, x, y, 20, col)
            marker(d, x, y, 9, INK)
            if choose:
                d.text(
                    (x, y - 46),
                    f"{row[2]:.2f}",
                    font=font(44, "Black"),
                    fill=col,
                    stroke_fill=INK,
                    stroke_width=5,
                    anchor="ms",
                )
            if j == PILOT["chosen"]:
                r = 36 + 7 * np.sin(f * 0.13)
                d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=5)
        text(d, 82, 1442, "Best forecast    0.76", 62, GOLD, "Black")
    else:
        if f >= 3831:
            cx, cy = 231, 1148
            radius = 55 + 25 * np.sin(f * 0.1)
            d.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=INK, width=5)
        note = "Three measured scores" if f < 3831 else "Paler areas mean more uncertainty."
        text(d, 82, 1430, note, 44, WHITE, "Medium", width=842)


def comparison(d, f):
    text(d, 78, 360, "Will it be enough?", 88, WHITE, "Black")
    for j, (name, val, color) in enumerate(
        [("Forecast", 0.76, GOLD), ("Best measured", 0.80, TEAL), ("Target", 0.90, WHITE)]
    ):
        y = 662 + 264 * j
        text(d, 82, y, name, 55)
        text(d, 922, y, f"{val:.2f}", 84, color, "Black", "rs")
        d.line((82, y + 68, 922, y + 68), GRID, 38)
        d.line((82, y + 68, 82 + 840 * val * ease((f - 6901 - 6 * j) / 20), y + 68), color, 38)
    text(d, 82, 1448, "Only the lab result counts.", 48, MUTE, "Medium")


# Camera centre as a fraction of the clean exposure, height on the phone and
# optional end centre. Preserve the subject's proportions and source motion.
CAMERA = {
    2: {
        4: (0.52, 1100, 0.57),
        5: (0.54, 1260),
        8: (0.32, 1040, 0.26),
        9: (0.57, 1260),
        14: (0.54, 1330),
        15: (0.53, 800, 0.69),
        16: (0.43, 980, 0.48),
        17: (0.5, 1450),
        37: (0.34, 1080, 0.48),
        38: (0.57, 1220),
        39: (0.52, 1230, 0.58),
        40: (0.55, 1200),
        44: (0.51, 1340, 0.47),
        45: (0.547, 1200),
        46: (0.504, 1200),
        47: (0.503, 1240),
        48: (0.481, 1250),
        49: (0.52, 1380),
        50: (0.508, 1210),
        51: (0.55, 1160),
        55: (0.442, 1190),
        58: (0.47, 1170),
        59: (0.464, 710),
        60: (0.513, 1350),
        67: (0.54, 1280),
    },
    3: {
        9: (0.47, 1290),
        10: (0.468, 940),
        11: (0.534, 1290),
        12: (0.425, 1200),
        15: (0.45, 1190),
        16: (0.46, 1020),
        20: (0.54, 1190),
        21: (0.49, 658),
        29: (0.523, 1170),
        36: (0.512, 1350),
        37: (0.334, 1060),
        38: (0.249, 1290),
        39: (0.419, 1210),
        40: (0.416, 874),
        71: (0.505, 1360),
        74: (0.431, 1190),
        76: (0.446, 1200),
        77: (0.668, 1060),
        78: (0.534, 1300),
        79: (0.458, 1190),
        80: (0.598, 1260),
        81: (0.458, 800),
        83: (0.487, 575),
        84: (0.526, 1340),
        86: (0.47, 936),
        99: (0.46, 1230, 0.506),
    },
}
# Follow the actors as they turn to their colleagues during each reverse.
TRACK = {
    (2, 40): [0.484, 0.528, 0.557, 0.56, 0.56],
    (2, 45): [0.606, 0.564, 0.546, 0.54, 0.54],
    (2, 46): [0.38, 0.447, 0.51, 0.51, 0.51],
    (2, 50): [0.401, 0.465, 0.52, 0.52, 0.52],
    (2, 51): [0.46, 0.501, 0.564, 0.565, 0.565],
    (2, 55): [0.382, 0.401, 0.442, 0.492, 0.54],
    (2, 58): [0.389, 0.43, 0.478, 0.478, 0.478],
    (2, 60): [0.525, 0.525, 0.505, 0.487, 0.484],
    (3, 12): [0.324, 0.42, 0.49, 0.49, 0.49],
    (3, 15): [0.45, 0.49, 0.5, 0.436, 0.364],
    (3, 20): [0.48, 0.526, 0.556, 0.556, 0.556],
    (3, 29): [0.603, 0.543, 0.476, 0.476, 0.476],
    (3, 74): [0.373, 0.412, 0.527, 0.527, 0.527],
    (3, 76): [0.385, 0.413, 0.446, 0.483, 0.55],
    (3, 79): [0.5, 0.465, 0.42, 0.42, 0.419],
}
TITLES = {
    2: {
        4: ("East Quay   /   Film II", "Ten High"),
        8: ("Dispatch", "Truck waiting"),
        14: ("Inside the dryer", "Wet filter cake"),
        15: ("Solvent recovery", "Condensate tank"),
        16: ("Batch dryer", "Heat, then cool"),
        37: ("The drive", "Agitator torque"),
        38: ("During heating", "Torque variation", "Standard deviation ÷ mean"),
        39: ("Breaking up the cake", "Mean torque"),
        44: ("Dispatch", "Decision due"),
        59: ("Quality control", "Product on hold", "Lab release required"),
    },
    3: {
        9: ("East Quay   /   Film III", "The Fourth Point"),
        10: ("New coating", "40,000 litres"),
        16: ("Pilot rig", "Four trials"),
        36: ("Review at 6 pm", "Target   0.90"),
        77: ("Pilot rig", "Trial 04"),
        80: ("Sample 04", "Awaiting the lab"),
        81: ("Trial 04", "Lab confirmed", "Pilot scale only"),
        83: ("Four pilot trials", "0.93 measured", "Target   0.90"),
        86: ("Production on hold", "Repeat the trial"),
    },
}


@lru_cache(2)
def plan(i):
    spec = importlib.util.spec_from_file_location(f"plan{i}", BASE / SLUG[i] / "plan.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    return p


@lru_cache(1)
def stock():
    reel = BASE / SLUG[3] / "assets"
    return cv.VideoCapture(str(reel / "East Quay selects.mp4")), json.loads(
        (reel / "reel.json").read_text()
    )


@lru_cache(4)
def plate(i, s):
    p = plan(i)
    img = cv.imread(str(p.CACHE / "frames" / f"view-{p.middle(s):04d}.jpg"))
    assert img is not None, (i, s)
    return grade(img, 48 if s >= (44 if i == 2 else 45) else 0)


@lru_cache(42)
def mask(h, typ):
    y = np.linspace(0, 1, h)
    alpha = np.interp(y, [0, 0.13, 0.61 if typ else 0.74, 1], [0.0, 1.0, 1.0, 0.0])
    alpha = alpha * alpha * (3 - 2 * alpha)
    return Image.fromarray(np.repeat(np.uint8(255 * alpha)[:, None], W, 1))


def take(i, s, f):
    p = plan(i)
    a, b = p.CUTS[s : s + 2]
    off = max(0, min(f - a, b - a - 1))
    u = off / (b - a - 1)
    if s in getattr(p, "STOCK", {}):
        cap, index = stock()
        pos = index[str(s)][0] + off
        if round(cap.get(cv.CAP_PROP_POS_FRAMES)) != pos:
            cap.set(cv.CAP_PROP_POS_FRAMES, pos)
        ok, pic = cap.read()
        assert ok
    elif s in p.MOVING:
        pic = cv.imread(str(p.CACHE / "frames" / f"view-{a + off + 1:04d}.jpg"))
        assert pic is not None, (s, f)
    else:
        pic = plate(i, s)
    if s in p.MOVING or s in getattr(p, "STOCK", {}):
        pic = grade(pic, 48 if s >= (44 if i == 2 else 45) else 0)
    x, h, *end = CAMERA[i][s]
    if end:
        x += (end[0] - x) * ease(u)
    if (i, s) in TRACK:
        knots = TRACK[i, s]
        j = min(3, int(4 * u))
        x = knots[j] + (knots[j + 1] - knots[j]) * ease(4 * u - j)
    src_h, src_w = pic.shape[:2]
    zoom = 1.0
    if s in p.INSERTS:
        zoom += 0.045 * (1 - u if p.INSERTS[s] < 0 else u)
    scale = h * zoom / src_h
    mat = np.float32([[scale, 0, W / 2 - x * src_w * scale], [0, scale, h * (1 - zoom) / 2]])
    patch = cv.warpAffine(pic, mat, (W, h), flags=cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE)
    im = Image.new("RGB", (W, H), tuple(DARK))
    title = TITLES[i].get(s)
    endcard = (i, s) in ((2, 67), (3, 99))
    scores = i == 3 and s in (38, 39, 40)
    has_text = bool(title or endcard or scores)
    y = (690 if has_text else 810) - h // 2
    im.paste(Image.fromarray(cv.cvtColor(patch, cv.COLOR_BGR2RGB)), (0, y), mask(h, has_text))
    d = ImageDraw.Draw(im)
    roles = {
        (2, 9): ("Senior engineer", "Tom Ellis"),
        (2, 40): ("Apprentice", "Maya Ellis"),
        (2, 50): ("Process engineer", "Elena Marín"),
        (3, 11): ("Shift manager", "Ruth Shaw"),
        (3, 12): ("Operations lead", "Maya Ellis"),
        (3, 15): ("Process engineer", "Elena Marín"),
    }
    if (i, s) in roles:
        label, name = roles[i, s]
        eyebrow(d, 1290, label)
        text(d, 80, 1380, name, 76)
    if title:
        hero(d, *title, y=1250)
    if scores:
        j = s - 38
        if f >= 3539:
            hero(d, "Material left", "One trial", y=1212)
        else:
            hero(d, "Pilot score   /   Target 0.90", f"Sample 0{j + 1}", y=1170)
            if off >= 9:
                text(d, 74, 1342, f"{PILOT['points'][j][2]:.2f}", 161, GOLD, "Black")
    if endcard:
        hero(
            d,
            "Watch the full film",
            ("Ten High" if i == 2 else "The Fourth Point"),
            "IndustrialData.org",
            y=1190,
        )
        text(
            d,
            82,
            1400,
            (
                "Recorded batches  /  Fictional story"
                if i == 2
                else "Fictional story  /  Simulated trials"
            ),
            38,
            MUTE,
            "Medium",
        )
    return im


def frame(i, s, f):
    if s in CAMERA[i]:
        return take(i, s, f)
    im = backdrop(i).copy()
    d = ImageDraw.Draw(im)
    if i == 2 and s in (7, 18):
        assay(d, f)
    elif i == 2 and s in (30, 36):
        rank(d, f)
    elif i == 2 and s in (41, 42):
        torque(im, d, f)
    elif i == 2 and s == 43:
        scatter(d, f)
    elif i == 3 and s in (30, 31, 32, 33, 43, 44, 45, 46, 72, 73):
        trial_map(im, d, f)
    elif i == 3 and s == 75:
        comparison(d, f)
    else:
        raise ValueError((i, s, f))
    return im


def sequence(i):
    # At the edit handles continue the adjacent picture instead of flashing a
    # few frames from a discarded scene. One clock drives the charts and sound.
    handles = {
        2: {6: 7, 13: 14, 31: 30, 52: 51, 56: 55, 57: 58, 61: 60},
        3: {13: 12, 34: 33, 35: 36, 41: 40, 42: 40, 47: 46, 82: 81, 85: 86, 87: 86},
    }
    p = plan(i)
    for a, b in EDITS[i]:
        for f in range(a, b):
            s = int(np.searchsorted(p.CUTS, f, side="right")) - 1
            yield handles[i].get(s, s), f


def render(i, proof):
    folder, _, target = paths(i)
    timeline = list(sequence(i))
    assert len(timeline) == LENGTH[i] * 24
    if proof:
        samples = []
        for s in dict.fromkeys(s for s, _ in timeline):
            times = [f for k, f in timeline if k == s]
            samples.append((s, times[int(0.65 * len(times))]))
        sheet = Image.new("RGB", (7 * 203, ((len(samples) + 6) // 7) * 381))
        for j, (s, f) in enumerate(samples):
            x, y = j % 7 * 203, j // 7 * 381
            sheet.paste(frame(i, s, f).resize((201, 357)), (x, y))
            text(ImageDraw.Draw(sheet), x + 4, y + 376, f"Shot {s}   /   {f}", 16)
        sheet.save(folder / "proof.jpg", quality=95)
        return
    tmp = folder / "encoding.mp4"
    track = folder / f"{SLUG[i]}-short.en.m4a"
    cmd = [
        FF,
        "-v",
        "error",
        "-nostdin",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1080x1920",
        "-r",
        "24",
        "-i",
        "-",
        "-i",
        track,
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-filter_threads",
        "2",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-threads",
        "5",
        "-crf",
        "15",
        "-g",
        "48",
        "-metadata:s:v:0",
        "language=eng",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        tmp,
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
        for j, (s, f) in enumerate(timeline):
            im = frame(i, s, f)
            if j >= len(timeline) - 14:
                im = Image.blend(Image.new("RGB", im.size), im, (len(timeline) - j) / 14)
            encoder.stdin.write(im.tobytes())
            if j % 240 == 0:
                print(i, j, len(timeline), flush=True)
        encoder.stdin.close()
        assert encoder.wait() == 0
    assert signature(tmp, LENGTH[i]) == signature(track, LENGTH[i])
    tmp.replace(target)


def verify(i):
    folder, subfolder, target = paths(i)
    duration = LENGTH[i]
    hashes = set()
    for lang in ["en", *LANGS]:
        name = f"{SLUG[i]}-short.{lang}"
        count = subtitles(subfolder / (name + ".srt"), duration)
        title, description = (subfolder / (name + ".txt")).read_text().strip().split("\n\n", 1)
        assert 0 < len(title) <= 100 and 0 < len(description) <= 5000
        track = folder / (name + ".m4a")
        digest = signature(track, duration)
        assert digest not in hashes
        hashes.add(digest)
        if lang == "en":
            assert digest == signature(target, duration)
        ff("-xerror", "-i", track, "-f", "null", "-")
        print(name, count, "captions", flush=True)
    with av.open(str(target)) as clip:
        (v,) = clip.streams.video
        assert (v.width, v.height, v.average_rate, v.frames) == (W, H, 24, duration * 24)
        assert not clip.streams.subtitles
        v.codec_context.thread_type = "AUTO"
        for n, fr in enumerate(clip.decode(video=0)):
            assert fr.pts * fr.time_base == Fraction(n, 24)
            y = np.frombuffer(fr.planes[0], np.uint8).reshape(H, -1)[:, :W]
            if n < duration * 24 - 14:
                assert y[::12, ::12].max() > 60, n
        assert n + 1 == duration * 24
    print(
        target.name,
        n + 1,
        "frames verified, English picture + audio, eight alternate mixes",
        flush=True,
    )
