"""Visible equipment and pipe spools of the hero unit. Dimensions in metres."""

from stage import *


def train(a):
    # Constant-radius bends on orthogonal runs, tangent to each straight.
    def run(name, points, bore, bend=None, mat=steel):
        points = list(map(V, points))
        path = [points[0]]
        for p, q, w in zip(points, points[1:], points[2:]):
            d, e = q - p, w - q
            r = min(bend or bore * 3, 0.46 * d.length, 0.46 * e.length)
            d.normalize()
            e.normalize()
            assert abs(d.dot(e)) < 0.001, name
            c = q - r * d + r * e
            for k in range(13):
                t = k * pi / 24
                path.append(c + r * (sin(t) * d - cos(t) * e))
        tube(path + [points[-1]], bore, mat, name=name)

    def joint(p, axis, r, blind=False):
        p = V(p)
        w = V(axis).normalized()
        u = w.orthogonal().normalized()
        v = w.cross(u)
        R = r + 0.086
        for sign in (-1, 1):
            a.rod(p + sign * w * 0.005, p + sign * w * 0.048, R, steel, 36)
            if not (sign == 1 and blind):
                a.rod(p + sign * w * 0.04, p + sign * w * 0.081, r + 0.018, chrome, 24)
        a.rod(p - w * 0.005, p + w * 0.005, R - 0.012, black, 36)
        for i in range(12 if r > 0.14 else 8):
            angle = i * tau / (12 if r > 0.14 else 8)
            b = p + (R - 0.036) * (cos(angle) * u + sin(angle) * v)
            a.rod(b - 0.065 * w, b + 0.078 * w, 0.021, black, 6)

    # Overhead outlet turns outside the ring walk. Separate reflux and feed legs.
    run(
        "OH • overhead vapour to condenser",
        [
            (0, 0, 37.48),
            (0, 0, 38.94),
            (-3.87, 0, 38.94),
            (-3.87, 0, 10.55),
            (-3.87, 5.7, 10.55),
            (-3.87, 5.7, 9.35),
        ],
        0.285,
        0.84,
    )
    joint((0, 0, 38.06), (0, 0, 1), 0.285)
    joint((-3.87, 0, 36.76), (0, 0, 1), 0.285)
    joint((-3.87, 5.7, 10.16), (0, 0, 1), 0.285)
    run(
        "RF • pumped reflux",
        [
            (0.54, 4.36, 1.08),
            (0.54, 4.36, 2.1),
            (3.68, 4.36, 2.1),
            (3.68, 0, 2.1),
            (3.68, 0, 34),
            (2.09, 0, 34),
        ],
        0.104,
    )
    run(
        "Feed from west pipeway",
        [
            (-5.55, 2.25, 3.78),
            (-3.69, 2.25, 3.78),
            (-3.69, 2.25, 17.74),
            (-1.32, 2.25, 17.74),
            (-1.32, 1.54, 17.74),
        ],
        0.097,
    )
    for x, y, z in [(3.68, 0, 33), (-3.87, 0, 36), (-3.69, 2.25, 17)]:
        r = 0.285 if x < -3.8 else 0.104
        for h in range(4 if x > 0 else 12 if x < -3.8 else 4, z + 1, 4):
            aft = (3.05 if x > 0 else -3.05) if y == 0 else -2.02
            a.rod((aft, y, h - 0.05), (x, y, h - 0.05), 0.074, iron, 8)
            a.rod((x, y, h - 0.05), (aft * 0.66, y, h - 0.94), 0.055, iron, 8)
            for k in (0, 0.18):
                a.rod((x, y, h - 0.1 + k), (x, y, h - 0.04 + k), r + 0.052, chrome, 32)
    joint((2.54, 0, 34), (-1, 0, 0), 0.104)
    joint((-1.32, 1.97, 17.74), (0, -1, 0), 0.097)
    # Tube bundle and horizontal receiver sit on saddles on an open frame.
    for x in (-4.2, -0.92):
        for y in (4.72, 6.65):
            a.block((x, y, 4.36), (0.21, 0.21, 8.72), iron)
            a.block((x, y, 0.15), (0.64, 0.64, 0.34), steel)
            for z in (4.55, 8.52):
                a.rod((x, y, z - 3.78), (-5.12 - x, y, z), 0.055, iron, 6)
        for z in (4.55, 8.52):
            a.block((x, 5.69, z), (0.32, 2.34, 0.22), iron)
            a.block((x, 5.7, z + 0.29), (0.26, 0.9, 0.42), iron)
    for h, r, left, right in [(9.35, 0.55, -4.88, -0.25), (5.62, 0.80, -4.51, -0.61)]:
        a.rod((left, 5.7, h), (right, 5.7, h), r, steel, 64)
        for x in (left, right):
            if h < 7:
                oval("Reflux receiver • head", (x, 5.7, h), (0.43, r, r), steel)
            else:
                joint((x, 5.7, h), (1 if x == right else -1, 0, 0), r, True)
        for x in (-4.2, -0.92):
            a.rod((x - 0.066, 5.7, h), (x + 0.066, 5.7, h), r + 0.022, iron, 48)
    run("Condensate to accumulator", [(-1.53, 5.7, 8.95), (-1.53, 5.7, 6.33)], 0.124)
    for h in (9.1, 9.6):
        run(
            "Condenser • coolant",
            [
                (-0.7, 5.48, h),
                (-0.7, 8.6 + (h - 9.1), h),
                (-10 - (h - 9.1), 8.6 + (h - 9.1), h),
                (-10 - (h - 9.1), 8.6 + (h - 9.1), 4.86),
                (-9.4, 8.6 + (h - 9.1), 4.86),
            ],
            0.088,
        )
        joint((-0.7, 6.55, h), (0, 1, 0), 0.088)
    a.block((-5.7, 8.6, 4.55), (0.18, 0.18, 9.12), iron)
    a.block((-5.7, 8.6, 8.96), (0.27, 0.75, 0.16), iron)
    run(
        "Flooded suction",
        [(-2.87, 5.7, 4.9), (-2.87, 5.7, 1.05), (-2.87, 4.36, 1.05), (0.54, 4.36, 1.05)],
        0.127,
    )
    run(
        "Distillate takeoff",
        [(1.48, 4.36, 2.1), (1.48, 7.86, 2.1), (1.48, 7.86, 2.7), (5, 7.86, 2.7)],
        0.086,
    )
    a.block((1.48, 7.86, 1), (0.21, 0.18, 2), iron)
    for x in (0.54,):
        a.block((x + 0.05, 4.36, 0.33), (1.33, 0.81, 0.65), iron)
        a.rod((x - 0.12, 4.36, 1.05), (x + 0.14, 4.36, 1.05), 0.4, steel, 32)
        a.rod((x + 0.12, 4.36, 1.05), (x + 0.64, 4.36, 1.05), 0.29, iron, 32)
        joint((x - 0.36, 4.36, 1.05), (1, 0, 0), 0.127)
    # Vertical external reboiler on the opposite side.
    x, y = 3.19, 2.61
    a.rod((x, y, 0.2), (x, y, 4.3), 0.548, iron, 48)
    a.rod((x, y, 1.3), (x, y, 4.61), 0.608, steel, 48)
    joint((x, y, 1.39), (0, 0, 1), 0.60)
    joint((x, y, 4.53), (0, 0, 1), 0.60)
    run(
        "Bottoms circulation",
        [(0, 1.96, 2.42), (0, 2.61, 2.42), (0, 2.61, 1.04), (3.19, 2.61, 1.04)],
        0.16,
    )
    run("Two-phase return", [(x, y, 4.54), (x, y, 5.58), (0, y, 5.58), (0, 1.99, 5.58)], 0.212)
    for z, b in [(3.95, 6.65), (1.86, 7.75)]:
        run("Reboiler utility", [(x + 0.47, y, z), (b, y, z), (b, y, 2.7)], 0.078)
    # Field pressure pickup and local level bridle, with root valves and conduit.
    for z in (4.7, 5.79):
        run("Bridle branch", [(-1.3, -1.62, z), (-1.3, -2.36, z)], 0.054)
        joint((-1.3, -2.03, z), (0, -1, 0), 0.054)
    a.rod((-1.3, -2.36, 4.48), (-1.3, -2.36, 5.98), 0.087, steel, 28)
    a.block((-1.3, -2.449, 5.26), (0.068, 0.038, 1.12), white)
    a.block((-1.3, -2.47, 5.01), (0.052, 0.009, 0.62), gold)
    for z in (9.52, 17.56, 25.45, 33.48):
        for t in (0.25,):
            a.rod((t, -2.07, z), (t, -2.5, z), 0.044, chrome, 18)
            a.rod((t, -2.38, z), (t + 0.14, -2.38, z), 0.034, iron, 12)
            a.rod((t + 0.14, -2.38, z - 0.075), (t + 0.14, -2.38, z + 0.075), 0.014, gold)
            a.rod((t, -2.46, z), (t, -2.56, z), 0.132, iron, 32)
            a.rod((t, -2.56, z), (t, -2.57, z), 0.117, white, 32)
            a.rod((t, -2.57, z), (t - 0.045, -2.57, z + 0.088), 0.006, black)
            a.rod((t + 0.38, -2.14, z), (t + 0.38, -2.41, z), 0.121, steel, 32)
            joint((t + 0.38, -2.34, z), (0, -1, 0), 0.108, True)
            a.rod((t + 0.38, -2.405, z), (t + 0.38, -2.412, z), 0.08, black, 32)
    for z in (5.15, 13.15, 21.15, 29.15, 33.15):
        p = V((1.13, -2.09, z))
        n = V((1.13, -2.09, 0)).normalized()
        a.rod(p - 0.35 * n, p + 0.12 * n, 0.355, steel, 40)
        joint(p + 0.12 * n, n, 0.355, True)
        a.rod(p + V((0.46, 0, 0.05)), p + V((0.46, 0.79, 0.05)), 0.045, iron)
        a.rod(p + 0.46 * V((1, 0, 0)), p + 0.46 * V((1, 0, 0)) + V((0, 0, 0.62)), 0.031, iron)
        a.rod(p + V((0.46, 0, 0.62)), p + V((0, -0.16, 0.62)), 0.031, iron)
        a.rod(p + V((0, -0.16, 0.62)), p + V((0, -0.16, 0.4)), 0.023, chrome)


def stairs(a, R, top):
    # Two distinct runs. Only the ends have decks, leaving open headroom.
    lead = -R - 0.87
    far = lead - 1.23
    for side in (-1, 1):
        for x in (2.43 * side, 3.54 * side):
            for y in (lead + 0.6, far - 0.6):
                a.block((x, y, 0.17), (0.59, 0.59, 0.38), steel)
                a.block((x, y, top / 2), (0.121, 0.135, top), iron)
                a.block((x, y, 0.36), (0.33, 0.31, 0.05), iron)
                for i in (-1, 1):
                    for j in (-1, 1):
                        a.rod(
                            (x + i * 0.118, y + j * 0.112, 0.374),
                            (x + i * 0.118, y + j * 0.112, 0.426),
                            0.025,
                            chrome,
                            6,
                        )

    def guard(p, q, n=1):
        p, q = V(p), V(q)
        for i in range(n + 1):
            b = p.lerp(q, i / n)
            a.rod(b, b + V((0, 0, 1.08)), 0.026, iron, 8)
        for h in (0.06, 0.56, 1.08):
            d = V((0, 0, h))
            a.rod(p + d, q + d, 0.047 if h == 0.06 else 0.028, gold, 8)

    for j in range(1, top // 4 + 1):
        z = j * 4
        s = (-1) ** j
        Y = lead if j % 2 else far
        for sign in (-1, 1):
            x = sign * 3.54
            for y in (lead + 0.6, far - 0.6):
                a.block((sign * 2.99, y, z - 0.18), (1.24, 0.15, 0.22), iron)
            a.rod((x, lead + 0.6, z - 3.98), (x, far - 0.6, z - 0.18), 0.062, iron, 6)
            a.rod((x, far - 0.6, z - 3.98), (x, lead + 0.6, z - 0.18), 0.062, iron, 6)
        inner, outer = s * 2.4, s * 3.59
        a.block((s * 3, far + 0.62, z - 0.066), (1.2, 2.52, 0.132), iron)
        a.block((s * 3, lead + 1.79, z - 0.066), (1.2, 2.4, 0.132), iron)
        a.block((s * 2.04, lead + 2.42, z - 0.066), (0.9, 1.14, 0.132), iron)
        a.rod((s * 3, lead + 2.44, z - 0.13), (s * 3.54, lead + 0.6, z - 2.2), 0.069, iron, 8)
        a.rod((s * 2.4, lead + 0.6, z - 0.15), (s * 2.4, lead + 2.92, z - 0.15), 0.091, iron, 8)
        guard((inner, far - 0.62, z), (outer, far - 0.62, z))
        guard((outer, far - 0.62, z), (outer, lead + 2.98, z), 4)
        guard((outer, lead + 2.98, z), (s * 2.99, lead + 2.98, z))
        guard((inner, lead + 0.58, z), (inner, lead + 1.88, z))
        if z == top:
            guard((inner, far - 0.6, z), (inner, far + 0.6, z))
        for dy in (-0.556, 0.556):
            for dz in (-0.118, 0.57, 1.08):
                a.rod(
                    (-2.4 * s, Y + dy, z + dz - 4),
                    (2.4 * s, Y + dy, z + dz),
                    0.072 if dz < 0 else 0.03,
                    iron if dz < 0 else gold,
                    8,
                )
            for i in range(5):
                p = V((s * (-2.4 + i * 1.2), Y + dy, z - 4 + i))
                a.rod(p - V((0, 0, 0.13)), p + V((0, 0, 1.08)), 0.028, iron, 8)
        for i in range(22):
            p = V((s * (-2.4 + (i + 0.5) * 4.8 / 22), Y, z - 4 + (i + 1) * 4 / 22 - 0.036))
            a.block(p, (0.252, 1.12, 0.072), steel)
            a.block(p + V((-0.111 * s, 0, 0.038)), (0.027, 1.094, 0.008), gold)
        a.block((s * 2.96, far + 0.22, z - 0.19), (0.76, 0.19, 0.13), bulb)
        lamp((s * 2.96, far + 0.22, z - 0.45), (0, lead, z - 3), 195, "ffbc71", 0.8)
