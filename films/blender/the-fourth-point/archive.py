"""One physical key, one archive brief and the fourth cabinet."""

from shop import *
import os

origin = (0, 57, 34 if os.environ.get("UNIT", "all") == "all" else 0)


def build(take):
    layer("30  /  Records • Project Tide")
    # Keep millimetre details local to the bench for the two macro lenses.
    base = obj("Records", None, origin)
    oak = material("Oiled walnut", "724630", 0.44, 0.08, grain=(137, 0.12, 0.00034))
    blue = material("Worn enamel", "0860a0", 0.26, 0.41, grain=(280, 0.16, 0.00007))
    brass = material("Burnished brass", "bd8138", 0.325, 0.78, grain=(350, 0.24, 0.00013))
    satin = material("Nickel rim", "efc984", 0.248, 0.81)
    paper = material("Folder", "cfa96d", 0.54)
    box("Archive desk", (0, 0, -0.027), (1.6, 0.81, 0.054), oak, base, 0.004)
    # Pore bands across the grain, broken by the roughness map.
    for j in range(125):
        y = U(-0.32, 0.32)
        tube(
            [(-0.6 + j * 0.024, y + 0.00043 * sin(j * 0.36), 0.00001) for j in range(51)],
            U(0.00003, 0.00017),
            pick([oak, oak, black]),
            base,
        )
    for k in range(4):
        box(
            "Brief folder",
            (0.21, 0.089, 0.0016 + k * 0.003),
            (0.323, 0.204, 0.003),
            paper if k % 2 == 0 else white,
            base,
            0.0009,
            (0, 0, 0.074 - 0.017 * k),
        )
    sheet = board(
        "Signed brief • REV 04",
        base,
        8,
        (0.21, 0.089, 0.01218),
        0.32,
        0.18,
        atlas("plans", 0.041),
        0.04,
    )
    # Approval in blue-black ink, written as a continuous, slanted R. Shaw.
    ink = material("Fountain pen", "092454", 0.55)
    strokes = [
        [(0, 2), (4, 7), (9, 14), (12, 16), (10, 12), (4, 0), (6, 6), (10, 12)],
        [
            (2, 9),
            (6, 14),
            (15, 17),
            (19, 15),
            (18, 12),
            (14, 9),
            (7, 8),
            (10, 7),
            (14, 3),
            (20, -1),
            (27, -2),
        ],
        [(18, 1), (18.5, 1.5)],
        [
            (39, 13),
            (41, 17),
            (36, 17),
            (29, 14),
            (26, 11),
            (27, 9),
            (34, 6),
            (35, 3),
            (32, 1),
            (25, 0),
            (22, 2),
            (26, 4),
            (36, 5),
        ],
        [
            (33, 1),
            (39, 7),
            (45, 16),
            (46, 13),
            (42, 8),
            (37, 1),
            (43, 7),
            (46, 7),
            (44, 1),
            (47, 2),
            (51, 7),
            (54, 7),
            (51, 3),
            (48, 1),
            (47, 3),
            (51, 7),
            (54, 7),
            (52, 1),
            (55, 3),
            (59, 8),
            (57, 2),
            (60, 1),
            (64, 7),
            (62, 2),
            (64, 1),
            (70, 8),
            (69, 5),
            (75, 6),
            (80, 9),
        ],
        [(76, 1), (63, 0), (46, -1), (18, -4), (8, -6), (23, -5), (48, -3), (65, -4)],
    ]
    for j, stroke in enumerate(strokes):
        curve = []
        for i in range(len(stroke) - 1):
            a, b, c, d = [V(stroke[max(0, min(i + k, len(stroke) - 1))]) for k in (-1, 0, 1, 2)]
            for k in range(10):
                u = k / 10
                X, Y = 0.5 * (
                    (2 * b)
                    + (-a + c) * u
                    + (2 * a - 5 * b + 4 * c - d) * u * u
                    + (-a + 3 * b - 3 * c + d) * u * u * u
                )
                w = max(0.31, 0.76 + 0.19 * sin(i + u) + 0.25 * (b.y > c.y))
                curve.append((0.268 + 0.00093 * X, 0.026 + 0.00088 * Y + 0.000075 * X, 0.01235, w))
        strands("R. Shaw • pen stroke", [curve], 0.00049, ink, base, 3)
    for j in range(3):
        box(
            "Binder",
            (-0.34, 0.056, 0.008 + 0.016 * j),
            (0.23, 0.29, 0.016),
            pick([navy, black]),
            base,
            0.003,
            (0, 0, 0.058 * j),
        )
        box(
            "Pages",
            (-0.34, 0.056, 0.008 + 0.016 * j),
            (0.231, 0.291, 0.012),
            white,
            base,
            0.001,
            (0, 0, 0.058 * j),
        )
    mag = obj("Archive key • EQ04", None, (-0.045, -0.065, 0), base)
    mag.rotation_euler.z = -0.29
    # Extruded cut blade, milled shoulder and bow with a real hole.
    profile = [
        (-0.008, -0.0048),
        (-0.019, -0.0048),
        (-0.019, -0.0033),
        (-0.025, -0.0033),
        (-0.027, -0.0012),
        (-0.03, -0.0033),
        (-0.034, -0.0033),
        (-0.036, -0.0016),
        (-0.038, -0.0033),
        (-0.043, -0.0033),
        (-0.046, -0.0002),
        (-0.043, 0.0031),
        (-0.019, 0.0031),
        (-0.019, 0.0047),
        (-0.008, 0.0047),
    ]
    n = len(profile)
    blade = mesh(
        "Bitted shaft",
        [(x, y, z) for z in (0.00045, 0.0034) for x, y in profile],
        [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)],
        brass,
        mag,
    )
    b = blade.modifiers.new("Worn edges", "BEVEL")
    b.width = 0.00035
    b.segments = 3
    box("Flute", (-0.03, 0.0017, 0.0034), (0.026, 0.00092, 0.00049), satin, mag, 0.0002)
    lathe(
        "Bow",
        [
            (z, r, r, 0, 0)
            for z, r in [
                (0, 0.0048),
                (0, 0.0112),
                (0.0006, 0.0119),
                (0.0032, 0.0119),
                (0.0038, 0.0112),
                (0.0038, 0.0048),
                (0.0033, 0.0043),
                (0.0006, 0.0043),
                (0, 0.0048),
            ]
        ],
        brass,
        mag,
    )
    hoop(0, 0, 0.00371, 0.0104, 0.00032, satin, mag)
    text3("EQ", (-0.007, 0, 0.00385), 0.003, black, mag, True)
    from linkage import poses, helix, EYE, L, B, WIRE

    tag = obj("Enamel fob • 04", None, zero, base)
    ring = obj("Split ring • spring steel", None, zero, base)
    steel_wire = material("Drawn spring steel", "cddeec", 0.205, 0.9)
    tube(helix().tolist(), WIRE, steel_wire, ring, "Split ring • two turns")
    # Vertical bails with a real air gap for both turns of the steel wire.
    for sign, body, label, x, edge in [
        (1, mag, "Key bail", L, 0.0108),
        (-1, tag, "Fob bail", -B, -0.0146),
    ]:
        loop = hoop(0, 0, 0, 0.00392, 0.00092, satin, body, label)
        loop.rotation_euler.x = pi / 2
        loop.location = (x, 0, EYE)
        box(
            "Crimp",
            (edge + sign * 0.00077, 0, 0.00308),
            (0.0033, 0.0033, 0.0045),
            brass,
            body,
            0.00074,
        )
        rod(edge, 0, 0.0035, 0.00487, 0.00141, satin, body)
    lathe(
        "Rolled bezel",
        [
            (z, r, r, 0, 0)
            for z, r in [
                (0, 0),
                (0, 0.0144),
                (0.0006, 0.0156),
                (0.0014, 0.0159),
                (0.0031, 0.0159),
                (0.004, 0.0151),
                (0.004, 0.0144),
                (0.0038, 0),
            ]
        ],
        satin,
        tag,
        96,
    )
    rod(0, 0, 0.00378, 0.00402, 0.0149, blue, tag)
    hoop(0, 0, 0.00404, 0.0138, 0.00034, satin, tag)
    text3("04", (0, 0, 0.00405), 0.013, white, tag, True).data.extrude = 0.000042
    for j in range(32):
        a = U(0, tau)
        tube(
            [(0.014 * cos(a + u), 0.014 * sin(a + u), 0.0042) for u in (0, 0.021, 0.054)],
            0.00012,
            brass,
            tag,
        )
    # Leo draws the tag towards himself with the pad of his right forefinger.
    finger = obj("Leo • index", None, zero, base)
    skin = material("Leo • hand", "94583b", 0.51, grain=(650, 0.16, 0.00009))
    nail = material("Nail", "bc8569", 0.33)
    # Distal and middle phalanges bend at the distal joint. The next
    # finger is relaxed above the table, clear of the tag.
    for j in range(2):
        ph = obj("Distal phalanx", None, (j * 0.018, j * 0.021, j * 0.009), finger)
        ph.rotation_euler.z = 0.11 * j
        profile = [
            (-0.009, 0, 0, 0),
            (-0.008, 0.005, 0.004, 0),
            (-0.005, 0.008, 0.0063, 0),
            (0.002, 0.009, 0.0073, 0),
            (0.011, 0.0081, 0.0071, 0.002),
            (0.016, 0.0089, 0.008, 0.004),
            (0.019, 0.0091, 0.0081, 0.005),
            (0.023, 0.0089, 0.0079, 0.008),
            (0.035, 0.0091, 0.0086, 0.018),
            (0.041, 0.0096, 0.0094, 0.022),
            (0.047, 0.01, 0.0098, 0.023),
            (0.061, 0.0104, 0.01, 0.025),
            (0.09, 0.013, 0.011, 0.029),
        ]
        grid(
            "Finger",
            [
                [(x, ry * cos(i * tau / 32), h + rz * sin(i * tau / 32)) for i in range(32)]
                for x, ry, rz, h in profile
            ],
            skin,
            ph,
            sub=2,
        )
        oval("Natural nail", (0.001, 0, 0.00552), (0.007, 0.006, 0.00194), nail, ph)
        for x, h in [(0.015, 0.0036), (0.017, 0.004), (0.043, 0.0223), (0.045, 0.0227)]:
            tube(
                [
                    (
                        x + 0.00034 * cos(i * 0.6),
                        0.007 * sin(i * 0.18),
                        h + (0.0079 if x < 0.02 else 0.00954) * cos(i * 0.18),
                    )
                    for i in range(-6, 7)
                ],
                0.000123,
                skin,
                ph,
            )
    a, b = span(91)
    for f, k, ky, r, ry, roll, p, py in poses():
        for o, loc, yaw, pitch in [(mag, k, ky, 0), (ring, r, ry, roll), (tag, p, py, 0)]:
            key(o, "location", f, loc)
            key(o, "rotation_euler", f, (pitch, 0, yaw))
        if f < a:
            continue
        reach = max(0, 1 - (f - a) / 7.6) ** 2
        key(
            finger,
            "location",
            f,
            V(p) + V((0.004 + 0.073 * reach, 0.0002 + 0.014 * reach, 0.01123 + 0.022 * reach)),
        )
        key(finger, "rotation_euler", f, (0, -0.104, -0.075))
    state(finger, [(a, b)])
    lamp((-0.245, 0.23, 0.195), (0, 0, 0), 8, "ffb35a", 0.164, base)
    lamp((0.02, -0.16, 0.41), zero, 3.8, "8bdcff", 0.28, base)
    lamp((0.346, 0.25, 0.35), (0.21, 0.09, 0), 3.7, "ffdda1", 0.3, base)
    take(
        0,
        (-0.108, -0.252, 0.119),
        (-0.05, -0.233, 0.118),
        (-0.039, -0.072, 0.004),
        54,
        13,
        origin,
    )
    take(
        91,
        (-0.017, -0.283, 0.199),
        (0.106, -0.26, 0.196),
        (-0.035, -0.074, 0.004),
        54,
        12,
        origin,
        (0.096, -0.012, 0),
    )
    for i, dx, dy, dz, mm in [(69, -0.056, -0.125, 0.282, 32), (70, -0.012, -0.031, 0.421, 28)]:
        p = (0.21 + dx, 0.089 + dy, dz)
        take(i, p, p, (0.198 if i == 69 else 0.21, 0.091, 0.012), mm, 12, origin)
    drawers = obj("Filing wall", None, (0, 1.92, -0.92), base)
    enamel = material("Cabinet", "335467", 0.384, 0.48, grain=(95, 0.087, 0.00041))
    for j in range(-3, 4):
        x = j * 0.52
        box("Case", (x, 0.31, 0.76), (0.516, 0.62, 1.52), iron, drawers, 0.007)
        for k in range(4):
            z = 0.245 + 0.36 * k
            d = obj("Cabinet %02d • %d" % (j + 4, k + 1), None, (x, -0.021, z), drawers)
            box("Drawer", (0, 0, 0), (0.502, 0.036, 0.348), enamel, d, 0.008)
            box("Card frame", (0, -0.02, 0.057), (0.194, 0.012, 0.08), chrome, d, 0.004)
            box("Card", (0, -0.027, 0.057), (0.174, 0.002, 0.058), white, d)
            text3("0%d   /   %s" % (j + 4, "ABCD"[k]), (0, -0.0282, 0.056), 0.039, navy, d)
            for dx in (-0.086, 0.086):
                front(dx, -0.018, -0.054, 0.049, 0.01, chrome, d)
            box("Pull", (0, -0.063, -0.054), (0.19, 0.019, 0.017), chrome, d, 0.007)
            if j or k != 2:
                continue
            for sign in (-1, 1):
                box("Side", (sign * 0.228, 0.265, -0.04), (0.016, 0.5, 0.195), iron, d, 0.002)
                box("Runner", (sign * 0.239, 0.265, -0.069), (0.011, 0.5, 0.024), chrome, d)
            for l in range(32):
                box(
                    "Hanging file",
                    (0, 0.04 + 0.0149 * l, -0.012),
                    (0.435, 0.012, U(0.24, 0.289)),
                    pick([paper, white, navy]),
                    d,
                    0.001,
                )
            for f in range(span(67)[0], span(67)[1] + 1):
                u = cast_limit((f - span(67)[0] - 42) / 37)
                key(d, "location", f, (x, -0.021 - 0.32 * u * u * (3 - 2 * u), z))
    lamp((-0.48, -0.89, 1.69), (0, 0, 0.9), 51, "8fc9fd", 0.55, drawers)
    lamp((0.72, -0.31, 1.91), (0, 0, 1), 42, "ffad5c", 0.4, drawers)
    take(
        67,
        (-0.93, 0.486, 0.611),
        (-0.58, 0.65, 0.677),
        (-0.26, 1.89, 0.139),
        41,
        6,
        origin,
        (0.103, -0.211, 0.092),
        focus=(0, 1.69, 0.105),
    )


def cast_limit(u):
    return min(1, max(0, u))
