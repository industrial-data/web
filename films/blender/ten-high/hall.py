"""One physical dryer for the exterior, the section views and the inspection."""

from stage import *
from plan import *
from bed import agitator, HEIGHT as H, RADIUS
from company import Player
from gallery import board

origin = (-360, 0, 0)


def plumb(a, path, r, mat, sweep=0.16, detail=16):
    # Circular tangent elbows on orthogonal runs, without overlapping capped cylinders.
    pts = [V(path[0])]
    for p, q, s in zip(path, path[1:], path[2:]):
        u, v = V(p) - V(q), V(s) - V(q)
        d = min(sweep, u.length * 0.47, v.length * 0.47)
        u.normalize()
        v.normalize()
        centre = V(q) + d * (u + v)
        pts.extend(centre - d * (v * cos(k * pi / 20) + u * sin(k * pi / 20)) for k in range(11))
    pts.append(V(path[-1]))
    rows = []
    for i, p in enumerate(pts):
        w = (pts[min(len(pts) - 1, i + 1)] - pts[max(i - 1, 0)]).normalized()
        u = w.orthogonal().normalized() if i == 0 else (u - u.dot(w) * w).normalized()
        v = w.cross(u)
        rows.append(
            [p + r * (cos(j * tau / detail) * u + sin(j * tau / detail) * v) for j in range(detail)]
        )
    a.add(
        [p for row in rows for p in row],
        [
            (
                j * detail + k,
                j * detail + (k + 1) % detail,
                (j + 1) * detail + (k + 1) % detail,
                (j + 1) * detail + k,
            )
            for j in range(len(rows) - 1)
            for k in range(detail)
        ],
        mat,
    )


def flange(a, c, r, axis=(1, 0, 0), n=12, depth=0.038):
    p = V(c)
    w = V(axis).normalized()
    u = w.orthogonal().normalized()
    v = w.cross(u)
    for sign in (-1, 1):
        a.rod(p + 0.003 * w * sign, p + depth * w * sign, r, steel, 64)
    a.rod(p - w * 0.004, p + w * 0.004, r * 0.96, black, 64)
    for j in range(n):
        pos = p + 0.884 * r * (u * cos(tau * j / n) + v * sin(tau * j / n))
        size = min(0.023, r * 0.084)
        a.rod(pos - w * (depth + size * 0.7), pos + w * (depth + size * 0.7), size, iron, 6)
        a.rod(pos - w * (depth + size), pos + w * (depth + size), size * 0.55, chrome, 12)


def switch(o, allowed):
    for i in UNITS["hall"]:
        for f in span(i):
            key(o, "hide_render", f, i not in allowed)
            key(o, "hide_viewport", f, i not in allowed)


def vessel(root):
    # Rear section with independent liner and outer jacket, two exposed section faces.
    cut = radians(65)
    a = Fabrication()
    jacket = material("Brushed cladding", "b4bfc1", 0.245, 0.84, grain=(67, 0.16, 0.0016))

    def ring(x, t, r):
        return x, -cos(t) * r, H + sin(t) * r

    for radius, mat in [(RADIUS, steel), (0.87, iron), (0.92, iron), (0.932, jacket)]:
        rows = [
            [ring(x, t, radius) for t in (cut + (tau - 2 * cut) * j / 144 for j in range(145))]
            for x in (-2.031, 2.031)
        ]
        if radius in (RADIUS, 0.92):
            rows.reverse()
        grid("Fixed jacket", rows, mat, root, False)
        panel = grid(
            "Removable section",
            [
                [ring(x, -cut + 2 * cut * j / 72, radius) for j in range(73)]
                for x in (-2.031, 2.031)
            ],
            mat,
            root,
            False,
        )
        switch(panel, set(UNITS["hall"]) - INTERNAL)
    section = Fabrication()
    cover = Fabrication()
    for sign in (-1, 1):
        for lo, hi, mat in [(RADIUS, 0.87, gold), (0.87, 0.92, iron), (0.92, 0.932, gold)]:
            section.add(
                [ring(x, sign * cut, r) for x in (-2.031, 2.031) for r in (lo, hi)],
                [(0, 1, 3, 2)],
                mat,
            )
    for x in (-1.88, -1.02, -0.16, 0.7, 1.13, 1.89):
        for part, t0, span_ in ((a, cut, tau - 2 * cut), (cover, -cut, 2 * cut)):
            n = 96
            for j in range(n):
                t = t0 + span_ * j / n
                k = t + span_ / n
                part.add(
                    [ring(x + dx, u, 0.937) for u in (t, k) for dx in (-0.014, 0.014)],
                    [(0, 1, 3, 2)],
                    chrome,
                )
    switch(section.finish("Section • liner, thermal space and jacket", root), INTERNAL)
    switch(cover.finish("Front cladding bands", root), set(UNITS["hall"]) - INTERNAL)
    for side in (-1, 1):
        flange(a, (side * 2.073, 0, H), 1.025, n=40, depth=0.042)
        a.rod((side * 2.111, 0, H), (side * 2.215, 0, H), 0.9, jacket, 96)
        a.rod((side * 2.03093, 0, H), (side * 2.039, 0, H), 0.856, steel, 96)
        flange(a, (side * 2.247, 0, H), 0.33, n=12)
        a.rod((side * 2.215, 0, H), (side * 2.44, 0, H), 0.212, iron, 64)
        a.rod((side * 2.28, 0, H), (side * 2.37, 0, H), 0.229, steel, 56)
        # A continuous curved bearing pad between the jacket and saddle web.
        x = side * 1.41
        a.block((x, 0, 0.097), (0.62, 1.81, 0.194), concrete)
        a.block((x, 0, 0.222), (0.51, 1.66, 0.056), iron)
        for y in (-0.72, 0.72):
            for dx in (-0.17, 0.17):
                a.rod((x + dx, y, 0.24), (x + dx, y, 0.293), 0.026, chrome, 6)
        pad = Fabrication()
        for j in range(56):
            theta = -pi / 2 + (j - 28) * 0.037
            sides = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6)]
            if j == 0:
                sides.append((0, 2, 6, 4))
            if j == 55:
                sides.append((1, 5, 7, 3))
            pad.add(
                [
                    ring(x + dx, t, r)
                    for r in (0.931, 0.951)
                    for dx in (-0.21, 0.21)
                    for t in (theta, theta + 0.037)
                ],
                sides,
                iron,
            )
            y = -0.95 * cos(theta + 0.0185)
            top = H + 0.95 * sin(theta + 0.0185)
            a.block((x, y, (0.25 + top) / 2), (0.054, 0.039, top - 0.25), iron)
        pad.finish("Saddle • load pad", root)
        for y in (-0.59, 0, 0.59):
            top = H - sqrt(0.944**2 - y * y)
            a.block((x, y, (0.25 + top) / 2), (0.376, 0.04, top - 0.25), iron)
    # Coupling cover continuous from gearbox output to bearing housing.
    a.rod((-2.99, 0, H), (-2.39, 0, H), 0.27, steel, 64)
    for x in (-2.94, -2.445):
        a.rod((x - 0.028, 0, H), (x + 0.028, 0, H), 0.282, gold, 64)
    a.block((-2.7, -0.27, H), (0.49, 0.026, 0.057), iron)
    for j in range(5):
        a.rod((-2.883 + j * 0.09, -0.281, H), (-2.883 + j * 0.09, -0.295, H), 0.012, chrome, 6)
    box("Gear reducer", (-3.265, 0, H), (0.632, 0.841, 0.862), blue, root, 0.064)
    for j in range(8):
        x = -3.51 + j * 0.07
        a.block((x, 0, H), (0.023, 0.87, 0.788), blue)
    for x in (-3.61, -2.965):
        a.rod((x - 0.061, 0, H), (x + 0.061, 0, H), 0.353, blue, 64)
    a.rod((-4.79, 0, H), (-3.56, 0, H), 0.374, blue, 72)
    for j in range(48):
        t = tau * j / 48
        y, z = 0.39 * cos(t), H + 0.39 * sin(t)
        a.rod((-4.59, y, z), (-3.73, y, z), 0.018, blue, 6)
    for x in (-4.65, -3.69):
        a.rod((x - 0.052, 0, H), (x + 0.052, 0, H), 0.41, blue, 72)
    a.rod((-4.86, 0, H), (-4.66, 0, H), 0.405, blue, 72)
    for j in range(-10, 11):
        y = 0.031 * j
        z = sqrt(0.34**2 - y * y)
        a.rod((-4.864, y, H - z), (-4.864, y, H + z), 0.01, black, 8)
    box("Terminal enclosure", (-4.16, -0.288, 1.76), (0.39, 0.27, 0.25), blue, root, 0.029)
    for j in (-1, 1):
        plumb(
            a,
            [
                (-4.1 + j * 0.05, -0.36, 1.7),
                (-4.1 + j * 0.05, -0.58, 1.7),
                (-4.1 + j * 0.05, -0.58, 0.44),
                (-5.09 + j * 0.05, -0.58, 0.44),
                (-5.09 + j * 0.05, 2.4, 0.44),
                (-5.09 + j * 0.05, 2.4, 7.79),
            ],
            0.024,
            black,
            0.093,
        )
    a.block((-3.83, 0, 0.493), (2.12, 1.02, 0.986), concrete)
    a.block((-3.83, 0, 1.017), (2.16, 1.07, 0.062), iron)
    for x in (-4.44, -3.86, -3.36, -3.14):
        a.block((x, 0, 1.105), (0.154, 0.815, 0.117), blue)
        for y in (-0.35, 0.35):
            a.rod((x, y, 1.144), (x, y, 1.194), 0.028, chrome, 6)
    # Charge valve, dust housing, vapour header. Clear headspace above the shaft.
    for x, r, z in [(-1.28, 0.165, 2.52), (0.555, 0.194, 2.61)]:
        a.rod((x, 0, 2.342), (x, 0, z + 0.175), r, steel, 48)
        flange(a, (x, 0, z), r + 0.074, (0, 0, 1))
    a.rod((0.555, 0, 2.674), (0.555, 0, 2.728), 0.244, iron, 48)
    a.rod((0.555, 0, 2.716), (0.555, -0.436, 2.716), 0.037, steel)
    a.block((0.555, -0.43, 2.716), (0.288, 0.16, 0.143), blue)
    plumb(
        a,
        [(0.555, 0, 2.72), (0.555, 0, 3.16), (0.555, 2.13, 3.16), (0.555, 2.13, 8.5)],
        0.192,
        steel,
        0.331,
        44,
    )
    a.rod((-1.28, 0, 2.615), (-1.28, 0, 3.214), 0.298, jacket, 56)
    for z in (2.65, 3.185):
        flange(a, (-1.28, 0, z), 0.34, (0, 0, 1), 16)
    plumb(
        a,
        [(-1.28, 0, 3.207), (-1.28, 0, 4.23), (2.54, 0, 4.23), (2.54, 0, 3.87)],
        0.13,
        steel,
        0.274,
        40,
    )
    for x in (-0.69, 1.38):
        flange(a, (x, 0, 4.23), 0.19)
    for x in (-0.46, 1.63):
        a.rod((x, 0, 4.35), (x, 0, 6.45), 0.018, iron)
        a.rod((x - 0.027, 0, 4.23), (x + 0.027, 0, 4.23), 0.145, iron, 48)
    # Flush product outlet drops below the floor to enclosed collection.
    a.rod((0, 0, -0.8), (0, 0, 0.59), 0.168, iron, 48)
    flange(a, (0, 0, 0.42), 0.221, (0, 0, 1))
    a.rod((0, 0, 0.251), (0, 0, 0.35), 0.218, steel, 48)
    a.block((0, -0.275, 0.301), (0.312, 0.25, 0.135), blue)
    # Separate jacket utility connections on the far side.
    for x, z in [(-0.71, 2.12), (1.72, 0.89)]:
        plumb(a, [(x, 0.666, z), (x, 2.59, z), (x, 2.59, 7.79)], 0.061, steel)
        flange(a, (x, 1.16, z), 0.103, (0, 1, 0), 8, 0.023)
    a.finish("D • closure, saddles, drive and services", root)
    label = material("Unit tag", "ffffff", emit=0.27, image=CACHE / "assets/displays.png")
    p = board("Batch dryer • original tag", root, 11, (0, -0.964, H), 1.26, 0.322, label)
    p.rotation_euler.x = pi / 2
    base = box("Backplate", (0, -0.946, H), (1.29, 0.032, 0.346), iron, root, 0.012)
    for o in (base, p):
        switch(o, set(UNITS["hall"]) - INTERNAL)


def recovery(root):
    a = Fabrication()
    z = 3.55
    # Vapour on the shell side, cooling services on the separated channel heads.
    a.rod((1.841, 0, z), (4.36, 0, z), 0.37, steel, 80)
    for x in (2.082, 4.092):
        flange(a, (x, 0, z), 0.429, n=20)
    for x in (1.84, 4.36):
        a.rod((x - 0.039, 0, z), (x + 0.039, 0, z), 0.381, iron, 64)
    for x in (2.32, 3.894):
        for y in (-0.53, 0.53):
            a.block((x, y, 1.576), (0.103, 0.111, 3.152), iron)
            a.block((x, y, 0.035), (0.26, 0.26, 0.07), steel)
            for s in (-1, 1):
                a.rod((x + s * 0.093, y, 0), (x + s * 0.093, y, 0.097), 0.021, iron, 6)
        a.block((x, 0, 3.13), (0.19, 1.224, 0.117), iron)
        a.rod((x - 0.078, 0, z), (x + 0.078, 0, z), 0.382, iron, 64)
        for s in (-1, 1):
            a.rod((x, s * 0.53, 2.82), (x, s * 0.22, 3.254), 0.037, iron)
    for x, h in ((1.92, 3.38), (4.26, 3.72)):
        plumb(a, [(x, 0.289, h), (x, 3.18, h), (x, 3.18, 7.79)], 0.052, steel)
        flange(a, (x, 0.59, h), 0.091, (0, 1, 0), 8, 0.02)
    # High noncondensable takeoff to the off-camera vacuum system, and an
    # uninterrupted vertical liquid leg from the shell low point into the receiver.
    plumb(
        a,
        [(3.63, 0, 3.888), (3.63, 0, 4.468), (3.63, 3.63, 4.468), (3.63, 3.63, 7.79)],
        0.068,
        steel,
    )
    flange(a, (3.63, 0, 4.115), 0.117, (0, 0, 1), 8, 0.025)
    x = 3.15
    a.rod((x, 0, 2.375), (x, 0, 3.23), 0.076, steel, 44)
    flange(a, (x, 0, 2.733), 0.132, (0, 0, 1))
    lathe(
        "Condensate receiver",
        [
            (h, r, r, x, 0)
            for h, r in [
                (0.51, 0.012),
                (0.537, 0.18),
                (0.594, 0.303),
                (0.662, 0.387),
                (0.75, 0.41),
                (2.166, 0.41),
                (2.241, 0.396),
                (2.32, 0.293),
                (2.378, 0.169),
                (2.395, 0.024),
            ]
        ],
        steel,
        root,
        64,
        1,
    )
    for h in (0.766, 2.16):
        flange(a, (x, 0, h), 0.457, (0, 0, 1), 16, 0.025)
    for u in (-1, 1):
        for v in (-1, 1):
            a.block((x + u * 0.242, v * 0.242, 0.35), (0.088, 0.09, 0.7), iron)
            a.block((x + u * 0.242, v * 0.242, 0.03), (0.172, 0.168, 0.06), steel)
    plumb(a, [(x, 0, 0.53), (x, 0, 0.208), (x, 4, 0.208), (x, 4, -1)], 0.047, steel, 0.119)
    a.rod((x, 0, 0.324), (x, 0, 0.426), 0.094, iron, 28)
    a.block((x, -0.151, 0.378), (0.12, 0.214, 0.098), blue)
    for h in (0.93, 2.018):
        a.rod((x + 0.237, -0.305, h), (x + 0.567, -0.305, h), 0.029, steel, 24)
        flange(a, (x + 0.408, -0.305, h), 0.058, n=6, depth=0.014)
    a.rod((x + 0.567, -0.305, 0.838), (x + 0.567, -0.305, 2.108), 0.049, steel, 28)
    a.block((x + 0.567, -0.354, 1.461), (0.061, 0.043, 0.996), iron)
    for j in range(38):
        a.block(
            (x + 0.567, -0.379, 1.021 + j * 0.024), (0.036, 0.013, 0.018), gold if j < 17 else white
        )
    a.finish("E • condenser / V • collection and level indicator", root)


def structure(root):
    a = Fabrication()
    box(
        "Sealed floor",
        (0, 0, -0.106),
        (31, 25, 0.212),
        material("Epoxy • wear", "43505a", 0.244, 0.37, grain=(8, 0.17, 0.004)),
        root,
    )
    a.block((0, 0, 7.56), (30, 24, 0.11), iron)
    for sign in (-1, 1):
        a.block((0, (6.5 if sign > 0 else -11.5), 3.54), (29, 0.096, 8), iron)
        a.block((sign * 11, 0, 3.54), (0.096, 19, 8), iron)
        for k in range(-5, 6):
            x = k * 1.94
            a.block((x, (6.28 if sign > 0 else -11.28), 3.72), (0.158, 0.21, 7.44), steel)
            if sign > 0:
                a.block((x, -2.5, 6.53), (0.19, 17.76, 0.18), iron)
            for y in (sign * 2.32,):
                a.block((x, y, 6.408), (0.463, 1.52, 0.13), iron)
                a.block((x, y, 6.324), (0.338, 1.38, 0.05), ice if k % 3 else bulb)
            for j in range(3):
                a.block(
                    (x + 0.645 * j, (6.439 if sign > 0 else -11.439), 3.5), (0.019, 0.059, 8), steel
                )
        for k in range(7):
            x = sign * (5.18 + k * 0.41)
            a.rod((x, 3, 0), (x, 3, 7.7), 0.136, steel, 28)
            for h in (0.56, 1.82, 3.98, 5.12):
                a.rod((x, 3, h), (x, 3, h + 0.085), 0.162, chrome, 24)
                a.rod((x, 3, h + 0.091), (x, 3, h + 0.162), 0.142, blue if k % 3 else gold, 24)
    for j in range(5):
        h = 0.61 + j * 0.39
        a.rod((-11, 4.355, h), (11, 4.355, h), 0.113, steel, 32)
        for k in range(-4, 5):
            flange(a, (k * 2.35, 4.355, h), 0.159, n=8, depth=0.022)
    for j in range(-5, 6):
        x = j * 2
        a.block((x, 4.69, 1.438), (0.168, 0.185, 2.876), iron)
        for h in (0.46, 0.85, 1.24, 1.63, 2.02):
            a.block((x, 4.45, h), (0.109, 0.751, 0.094), iron)
        a.block((x, 4.72, 2.819), (0.18, 2.33, 0.18), steel)
        if j < 5:
            a.rod((x, 4.69, 0.06), (x + 2, 4.69, 2.82), 0.068, iron)
        a.block((x, 3.66, 3.472), (0.056, 0.05, 1.13), gold)
        a.block((x, 5.839, 4.39), (0.655, 0.17, 0.143), bulb)
        a.block((x, 5.87, 1.12), (0.48, 0.16, 0.069), ice)
    a.block((0, 4.69, 2.916), (22, 2.134, 0.096), iron)
    for z in (2.876, 3.053, 3.506, 4.058):
        a.rod(
            (-11, 3.66, z), (11, 3.66, z), 0.033 if z > 3.1 else 0.074, gold if z > 3 else iron, 20
        )
    # Front rail is continuous and stays between observers and the drive.
    for j in range(-5, 6):
        x = j * 1.38
        a.block((x, -1.685, 0.55), (0.051, 0.055, 1.1), gold)
        a.block((x, -1.685, 0.036), (0.165, 0.173, 0.072), iron)
    for z in (0.559, 1.11):
        a.rod((-6.96, -1.685, z), (6.96, -1.685, z), 0.029, gold, 28)
    for y in (-1.588, -3.424):
        a.block((0, y, 0.003), (18, 0.072, 0.006), gold)
    for x in (-10.9, 10.9):
        for j in range(7):
            h = 0.58 + j * 0.82
            a.rod((x, -10, h), (x, 6, h), 0.116, steel, 28)
    for k in range(-5, 6):
        x = k * 1.94
        a.block((x, 0, 6.374), (0.089, 1.12, 0.138), iron)
    for x in (-0.46, 1.63):
        a.block((x, 0, 6.408), (0.138, 0.165, 0.247), iron)
    a.block((0, 0, 6.388), (21, 0.135, 0.142), iron)
    a.finish("Bay structure • services and segregated gallery", root)
    for x in (-7.76, -3.88, 0, 3.88, 7.76):
        lamp((x, -2.32, 6.27), (x, 0, 1.12), 590, "bfe7ff", 1.56, root)
        lamp((x, 2.32, 6.27), (x, 0, 1.92), 580, "ffbc77", 1.19, root)
    for x in (-8, -4, 0, 4, 8):
        lamp((x, 5.513, 4.3), (x, 4, 3.65), 118, "ffa54e", 0.36, root, "POINT")
    lamp((-5.7, -3.88, 2.41), (-3, 0, 1), 615, "7ec4ff", 3.3, root)
    lamp((4, -3.34, 2.51), (1, 0, 1.5), 477, "ffbd7c", 2.1, root)
    lamp((0.11, -1.47, 3.81), (0, 0, 1.19), 232, "baecff", 1.7, root)
    lamp((-0.77, 1.81, 2.48), (0, 0, 1.34), 264, "ff8f3e", 0.56, root)


def build(take):
    global blue, concrete
    layer("20  /  Solids • process bay")
    root = obj("Solids", None, origin)
    blue = material("Enamel • geared drive", "26547a", 0.31, 0.45, grain=(38, 0.13, 0.0019))
    concrete = material("Grouted foundation", "7c8183", 0.77, grain=(27, 0.49, 0.0052))
    structure(root)
    for o in root.children:
        if o.type == "LIGHT":
            o.data.energy *= 0.278
    vessel(root)
    recovery(root)
    layer("21  /  Wet cake • original solve")
    for x, power, hue in [(-1.28, 38, "abe2ff"), (0.93, 54, "ffd097")]:
        fill = lamp((x, -1.296, 1.836), (x * 0.74, 0, 1.2), power, hue, 1.18, root)
        switch(fill, INTERNAL)
    agitator(root)
    layer("22  /  Inspection • closed unit only")
    for who, x, z in [("E", -2.58, 1.581), ("T", -1.26, 1.68)]:
        anchor = obj("Inspection • " + who, None, zero, root)
        anchor.rotation_euler.z = pi
        actor = Player(who, (-x, 2.46, z), anchor)
        actor.perform(63, base=-11, amount=0.89, helmet=True)
        for f, on in [
            (1, False),
            (CUTS[63], False),
            (CUTS[63] + 1, True),
            (CUTS[64], True),
            (CUTS[64] + 1, False),
        ]:
            key(anchor, "location", f, (0, 0, 0 if on else -25))
    angles = {
        4: (
            (-5.59, -8.12, 1.29),
            (-4.42, -8.066, 1.552),
            (-0.56, 0, 2.183),
            27.5,
            5.6,
            (0.43, 0, 0.03),
        ),
        14: (
            (-0.88, -5.24, 2.22),
            (0.172, -4.88, 1.762),
            (-0.32, 0, 1.45),
            34,
            6.3,
            (0.433, 0, 0.04),
        ),
        15: (
            (0.01, -8.84, 2.571),
            (2.37, -7.51, 2.721),
            (0.544, 0, 2.30),
            24.8,
            6.3,
            (1.032, 0, -0.012),
        ),
        16: ((4.83, -7.258, 2.86), (3.043, -6.855, 2.561), (0.216, 0, 2.095), 28, 5.6),
        37: (
            (-4.64, -4.788, 2.154),
            (-3.078, -4.537, 1.859),
            (-2.51, 0, 1.584),
            43,
            5.6,
            (0.762, 0, -0.041),
        ),
        38: (
            (-1.69, -3.116, 1.778),
            (-0.09, -2.891, 1.701),
            (0.06, -0.18, 1.399),
            38,
            5.6,
            (0.14, 0, 0.065),
        ),
        39: (
            (0.51, -4.7, 2.219),
            (1.714, -4.412, 1.925),
            (0.155, 0, 1.43),
            37,
            5.6,
            (0.499, 0, 0.076),
        ),
        49: (
            (0.911, -2.369, 2.254),
            (0.289, -2.121, 1.99),
            (0.441, -0.28, 1.28),
            36,
            5.6,
            (-0.367, 0, -0.018),
        ),
        56: (
            (1.751, -1.357, 1.586),
            (0.872, -1.465, 1.839),
            (0.11, -0.281, 1.437),
            28,
            5.6,
            (-0.639, 0.032, 0.012),
        ),
        57: (
            (-0.25, -2.12, 1.606),
            (0.756, -2.411, 1.73),
            (0.051, -0.25, 1.385),
            34,
            5.6,
            (0.889, 0, 0.041),
        ),
        63: ((-2.01, -3.804, 1.684), (-1.85, -3.687, 1.734), (-1.875, 0, 1.565), 26, 12),
        72: ((-5.45, -8.52, 2.35), (-4.75, -8.51, 2.643), (-0.461, 0, 2.046), 33, 5.6),
    }
    for i in UNITS["hall"]:
        p, q, t, mm, f, *delta = angles.get(i, angles[16])
        take(i, p, q, t, mm, f, origin, *delta)
