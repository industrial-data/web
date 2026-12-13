"""Control gallery with catwalk on the same axis. Stage coordinates in metres."""

from stage import *
from cast import Actor
from plant import OUT

origin = (360, 0, 0)


def display(index, x, y, z, w, material, stand, angle=0, h=None):
    if h is None:
        h = w * 9 / 16
    pivot = obj("Station • " + str(index), None, (x, y, z), stand)
    pivot.rotation_euler.z = angle
    box("Monitor", (0, -0.021, 0), (w + 0.021, 0.04, h + 0.021), black, pivot, 0.007)
    a = index % 4 / 4
    b = 0.75 - index // 4 / 4
    screen = mesh(
        "Laboratory" if index in (3, 11) else "HMI",
        [(w / 2, 0, -h / 2), (-w / 2, 0, -h / 2), (-w / 2, 0, h / 2), (w / 2, 0, h / 2)],
        [(0, 1, 2, 3)],
        material,
        pivot,
        uv=[(a, b), (a + 0.25, b), (a + 0.25, b + 0.25), (a, b + 0.25)],
    )
    return pivot


def staging():
    stand = obj("Gallery", None, origin)
    m = material("Monitor phosphor", "ffffff", emit=1.5, image=ROOT / "assets/displays.png")
    pending = material("Pending", "ffffff", emit=1.5, image=ROOT / "assets/waiting.png")
    for mat in [m, pending]:
        bs = mat.node_tree.nodes["Principled BSDF"]
        bs.inputs["Specular IOR Level"].default_value = 0.06
        bs.inputs["Roughness"].default_value = 0.32
    for j in range(-2, 3):
        x = j * 0.638
        y = -1.57 + 0.04 * j * j
        for k in (0, 1):
            z = 1.29 + k * 0.382
            idx = [[1, 0, 3, 5, 6], [4, 2, 7, 0, 1]][k][j + 2]
            panel = display(idx, x, y, z, 0.611, m, stand, j * 0.147)
            if idx == 3:
                wait = display(3, x, y + 0.002, z, 0.611, pending, stand)
                result = display(11, x, y + 0.004, z, 0.611, m, stand)
                for f, active in [
                    (1, panel),
                    (frames(49)[0] - 1, panel),
                    (frames(49)[0], wait),
                    (frames(50)[0] - 1, wait),
                    (frames(50)[0], result),
                ]:
                    for part in (panel, wait, result):
                        key(part, "scale", f, (1.0,) * 3 if part is active else (0.0,) * 3)
        box("Support", (x, y - 0.08, 1.32), (0.041, 0.05, 0.79), iron, stand, 0.005)
    top = material("Phenolic • graphite", "263744", 0.34, 0.08, grain=(130, 0.12, 0.0004))
    paper = material("Card stock", "e7d4b8", 0.8, 0.0, 0.08, image=ROOT / "assets/displays.png")
    box("Console", (0, -1.23, 0.944), (4, 1.12, 0.084), top, stand, 0.025)
    card = display(8, 0, -0.893, 0.996, 0.213, paper, stand, -0.12, 0.135)
    card.rotation_euler.x = pi / 2
    for j in range(5):
        box(
            "Induction • sheets",
            (0, -0.89, 0.987 + j * 0.0015),
            (0.218, 0.14, 0.0012),
            white,
            stand,
            0.0005,
            (0, 0, -0.12 + j * 0.009),
        )
    tube([(-0.146, -0.947, 0.993), (-0.151, -0.83, 0.993)], 0.004, chrome, stand)
    for x in (-0.68, 0.64):
        box("Keys", (x, -1.073, 0.999), (0.44, 0.16, 0.017), black, stand, 0.006)
        a = Fabrication()
        for i in range(-9, 10):
            for j in range(6):
                a.block(
                    (x + i * 0.021, -1.01 - j * 0.024, 1.013),
                    (0.018, 0.021, 0.014),
                    iron if i % 7 else black,
                )
        a.finish("Keyboard", stand)
        # A wired trackball at each station. Keep the operating desk clear.
        box("Trackball base", (x * 0.51, -1.052, 0.998), (0.10, 0.145, 0.024), black, stand, 0.009)
        oval("Trackball", (x * 0.51, -1.04, 1.012), (0.021, 0.021, 0.015), chrome, stand)
        for slot in (-1, 1):
            box(
                "Mouse button",
                (x * 0.51 + slot * 0.023, -1.10, 1.013),
                (0.04, 0.04, 0.008),
                iron,
                stand,
                0.002,
            )
        for dx in (0, -x * 0.49):
            tube(
                [
                    (x + dx, -1.115, 1.001),
                    (x + dx, -1.18, 0.994),
                    (x + dx + 0.02, -1.235, 0.994),
                    (x + dx + 0.05, -1.3, 0.99),
                    (x + dx + 0.05, -1.3, 0.96),
                ],
                0.0028,
                black,
                stand,
                "I/O lead",
            )
            oval(
                "Desk grommet",
                (x + dx + 0.05, -1.3, 0.987),
                (0.023, 0.023, 0.003),
                black,
                stand,
                18,
            )
    for x in (-1.6, 0, 1.6):
        box("Console cabinet", (x, -1.28, 0.45), (0.61, 0.9, 0.91), iron, stand, 0.02)
    for j in range(5):
        x = (j - 2) * 0.638
        y = -1.57 + 0.04 * (j - 2) ** 2
        box("VESA mount", (x, y - 0.058, 1.29), (0.12, 0.066, 0.117), black, stand, 0.004)
        box("Monitor stand", (x, y - 0.09, 0.993), (0.24, 0.18, 0.014), iron, stand, 0.006)
        for z in (1.29, 1.67):
            tube(
                [
                    (x + 0.14, y - 0.07, z),
                    (x + 0.12, y - 0.1, z - 0.08),
                    (x + 0.038, y - 0.11, z - 0.13),
                    (x + 0.025, y - 0.115, 0.98),
                ],
                0.004,
                black,
                stand,
                "Display loom",
            )
    # Large dark window panes, distant pipework and practical lights on both sides.
    a = Fabrication()
    for side in (-1, 1):
        for i in range(13):
            a.block(((i - 6) * 1.23, side * 2.35, 1.55), (0.052, 0.09, 3.8), iron)
        for z in (0.54, 2.52):
            a.block((0, side * 2.35, z), (14, 0.09, 0.05), iron)
        for i in range(17):
            x = (i - 8) * 1.36
            y = side * U(6, 14)
            r = U(0.12, 0.59)
            a.rod((x, y, -3), (x, y, 7), r, steel, 28)
            for k in range(7):
                a.rod((x, y, k * 0.86), (x, y, k * 0.86 + 0.047), r + 0.028, chrome, 24)
            for k in range(4):
                z = U(0.35, 3.8)
                a.block(
                    (x + 0.4, side * U(4.5, 6), z),
                    (U(0.048, 0.15), 0.067, U(0.06, 0.18)),
                    pick([bulb, ice, bulb]),
                )
        for z in (0.16, 0.35, 0.57, 1.09, 2.4, 2.61):
            a.rod((-18, side * 6, z), (18, side * 6, z), 0.053, steel, 16)
        for j in range(6):
            a.block((side * 2.4, (j - 3) * 0.65, 1.3), (0.4, 0.6, 2.6), black)
            for k in range(15):
                a.block((side * 2.18, (j - 3) * 0.65, 0.18 + k * 0.145), (0.05, 0.59, 0.12), iron)
                a.block(
                    (side * 2.13, (j - 3) * 0.65 + 0.14, 0.21 + k * 0.145),
                    (0.04, 0.04, 0.021),
                    pick([ice, bulb]),
                )
    a.finish("Through glass • east and west gantries", stand)
    box("Floor", (0, 0, -0.1), (26, 16, 0.2), iron, stand)
    box("Ceiling", (0, 0, 3.4), (12, 9, 0.16), iron, stand)
    for k in range(-3, 4):
        box("Gantry", (k * 0.9, 2, 1.06), (0.037, 0.045, 2.13), iron, stand, 0.006)
    for z in (0.72, 1.14):
        tube([(-5, 2, z), (5, 2, z)], 0.016, gold, stand)
    # Soft monitor keys, alternating warm edges, fill from the lab desk.
    lamp((-0.84, -1.11, 1.81), (0, 0, 1.41), 21, "a1deff", 0.81, stand)
    lamp((0.96, -1, 1.56), (0, 0, 1.52), 7, "86d8ff", 0.67, stand)
    lamp((0, -0.48, 2.45), (0, -0.9, 0.98), 4, "f5ddbd", 1.25, stand)
    lamp((-0.86, 0.32, 1.96), (-0.22, 0, 1.43), 44, "ffb15e", 0.38, stand)
    lamp((0.91, 0.54, 1.81), (0.27, 0, 1.52), 48, "ffa65a", 0.42, stand)
    lamp((0.1, 1.4, 2.93), (0, 0, 1), 44, "539bd6", 1.4, stand)
    lamp((0, -1.2, 2.34), (0, -1, 0.98), 4, "ffbe77", 0.6, stand)
    for side in (-1, 1):
        lamp((0, side * 3.2, 2.75), (0, side * 7, 1), 165, "71a5be", 3, stand)
    sun = lamp((1.33, 1.85, 2.2), (0, 0, 1.47), 0, "ffa54a", 1.2, stand)
    for f, power in [(1, 0), (frames(48)[0] - 1, 0), (frames(48)[0], 142), (6720, 235)]:
        key(sun.data, "energy", f, power)
    return stand


def build(take):
    layer("02  /  Control room • instruments")
    stand = staging()
    layer("03  /  Elena Marín")
    E = Actor(True, (-0.318, 0, 1.535))
    E.body.parent = stand
    layer("04  /  Tom Ellis")
    T = Actor(False, (0.318, 0.10, 1.496))
    T.body.parent = stand
    poses = {
        1: ((24, -8, 14, -10), (-30, 9, 0, 0)),
        3: ((28, -12, 8, -11), (-18, 10, 0, 0)),
        8: ((9, 9, 16, 2), (-16, 10, -10, -9)),
        10: ((32, 6, 14, -5), (-15, 8, 7, 0)),
        17: ((8, 9, 42, -7), (-8, 8, 0, 0)),
        18: ((36, 4, 0, 0), (-8, 8, -29, -7)),
        23: ((12, 8, 49, -6), (-14, 7, -46, -6)),
        26: ((15, 7, 17, 1), (-6, 9, -28, -8)),
        27: ((53, 1, -10, 2), (-36, 3, 10, 0)),
        30: ((13, 11, 45, -8), (-12, 10, 20, 6)),
        31: ((45, 1, 4, 0), (14, 10, -49, -9)),
        44: ((11, 9, 38, -8), (-10, 6, -29, -4)),
        45: ((21, 4, 6, -7), (-12, 2, -14, 0)),
        49: ((6, 12, 22, -7), (-13, 10, -36, -8)),
        53: ((29, 6, 33, -6), (-18, 10, -39, -9)),
    }
    for i in range(59):
        if i in OUT or i in {35, 36, 37, 38}:
            continue
        pe, pt = poses.get(i, ((7, 10, -6, 2), (-8, 9, 8, 2)))
        E.act(i, *pe, helmet=i in (1, 3))
        T.act(i, *pt, helmet=i in (1, 3))
    # Lenses and framing are set in the active 2.37:1 aperture, before English titles.
    shots = {
        1: ((-0.47, -0.98, 1.43), (-0.34, -0.88, 1.415), (-0.268, -0.093, 1.513), 52, 2.8),
        2: ((-0.082, -0.43, 1.45), (0.02, -0.58, 1.36), (0, -1.57, 1.29), 39, 3.4),
        3: ((-0.486, -0.61, 1.452), (-0.375, -0.572, 1.468), (-0.264, -0.09, 1.525), 58, 2.5),
        5: ((0.05, 1.96, 1.78), (-0.18, 1.71, 1.69), (0, -0.68, 1.42), 35, 5),
        8: ((0.78, -1.27, 1.584), (0.55, -1.144, 1.562), (0.267, 0.012, 1.47), 65, 3),
        9: ((0.114, -0.64, 1.217), (-0.016, -0.6, 1.269), (0, -0.893, 0.99), 47, 5.6),
        10: ((0.358, -0.849, 1.554), (0.23, -0.761, 1.558), (-0.246, -0.083, 1.507), 65, 2.1),
        12: ((0.52, 0.47, 1.78), (0.33, 0.31, 1.7), (-0.33, -1.57, 1.46), 48, 3.1),
        14: ((-0.399, -0.811, 1.121), (-0.54, -0.808, 1.105), (-0.655, -1.06, 1.014), 44, 3.8),
        17: ((-0.053, -0.88, 1.59), (0.017, -0.806, 1.561), (-0.256, -0.086, 1.517), 62, 2.35),
        18: ((0.48, -0.77, 1.583), (0.394, -0.632, 1.56), (0.253, 0.005, 1.484), 61, 2.35),
        23: ((0, -1.406, 1.506), (0.073, -1.32, 1.524), (0, 0, 1.462), 45, 4.2),
        26: ((-0.34, -0.93, 1.527), (-0.27, -0.871, 1.583), (0.239, 0.013, 1.466), 57, 2.7),
        27: ((0.451, -0.47, 1.546), (0.395, -0.515, 1.54), (-0.24, -0.064, 1.502), 65, 2.35),
        30: ((0.42, 0.79, 2.29), (0.34, 0.48, 2.07), (0, -0.718, 1.252), 29, 5),
        31: ((0.221, -0.686, 1.516), (0.322, -0.646, 1.532), (0.285, 0, 1.496), 62, 2.9),
        44: ((0.15, 1.548, 1.681), (-0.116, 1.368, 1.642), (0, -0.51, 1.43), 32, 5),
        45: ((-0.03, -0.853, 1.572), (-0.109, -0.832, 1.558), (-0.27, -0.104, 1.51), 63, 3.2),
        49: ((0.1, 1.231, 1.732), (0.132, 1.03, 1.673), (0, -1.57, 1.29), 54, 5.6),
        50: ((0.084, -0.636, 1.311), (-0.028, -0.742, 1.282), (0, -1.57, 1.29), 33, 4),
        52: ((-0.095, -0.663, 1.215), (0.035, -0.622, 1.246), (0, -0.893, 0.99), 45, 5.6),
        53: ((0.52, -0.96, 1.535), (0.346, -0.852, 1.535), (0.237, 0.044, 1.464), 69, 3.3),
    }
    for i in range(59):
        if i in OUT or i in {35, 36, 37, 38}:
            continue
        default = ((0.084, 0.51, 1.62), (-0.132, 0.33, 1.58), (0, -1.56, 1.43), 41, 3.4)
        take(i, *shots.get(i, default), offset=origin)
