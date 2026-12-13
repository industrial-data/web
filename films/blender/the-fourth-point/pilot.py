"""Coating hall and physically separate pilot station. All lengths are metres."""

from shop import *

origin = (383, 0, 0)


def motor(root, x, y, z, s):
    blue = material("Motor enamel", "174378", 0.38, 0.46)
    for h, k, r, m in [
        (0, 0.17, 0.29, iron),
        (0.17, 0.43, 0.215, blue),
        (0.43, 0.58, 0.246, iron),
        (0.58, 0.68, 0.193, black),
        (0.68, 1.33, 0.206, blue),
        (1.33, 1.49, 0.222, iron),
    ]:
        rod(x, y, z + h * s, z + k * s, r * s, m, root)
    for j in range(28):
        t = tau * j / 28
        box(
            "Cooling fin",
            (x + 0.212 * s * cos(t), y + 0.212 * s * sin(t), z + 1 * s),
            (0.049 * s, 0.013 * s, 0.61 * s),
            blue,
            root,
            0.002 * s,
            (0, 0, t),
        )
    box(
        "Terminal box",
        (x - 0.226 * s, y, z + s),
        (0.19 * s, 0.25 * s, 0.23 * s),
        iron,
        root,
        0.012 * s,
    )
    for j in range(8):
        t = tau * j / 8
        rod(
            x + 0.246 * s * cos(t),
            y + 0.246 * s * sin(t),
            z + 0.17 * s,
            z + 0.193 * s,
            0.019 * s,
            chrome,
            root,
            n=6,
        )


def dial(panel, x, j):
    center = obj(["X1 • flow", "X2 • temperature"][j], None, (x, 0, 0), panel)
    ink = material("Scale ink", "102332", 0.36)
    face = material("Ivory dial", "fff0cd", 0.47, emit=0.44)
    needle = material("Pointer • enamel", "ba2418", 0.36, 0.3)
    for y, d, r, m in [
        (0, 0.041, 0.117, iron),
        (-0.041, 0.005, 0.112, chrome),
        (-0.046, 0.003, 0.106, black),
        (-0.049, 0.002, 0.102, face),
    ]:
        front(0, y, 0, d, r, m, center, n=96)
    rim = hoop(0, 0, 0, 0.108, 0.006, chrome, center)
    rim.rotation_euler.x = pi / 2
    rim.location.y = -0.05
    for i in range(41):
        theta = angle(j, RANGES[j][0] + i * 0.1)
        radius = 0.089 if i % 5 == 0 else 0.093
        box(
            "Graduation",
            (radius * sin(theta), -0.0513, radius * cos(theta)),
            (0.002 if i % 5 == 0 else 0.001, 0.0005, 0.014 if i % 5 == 0 else 0.007),
            ink,
            center,
            rot=(0, theta, 0),
        )
        if i % 10 == 0:
            text3(
                str(i // 10 + RANGES[j][0]),
                (0.07 * sin(theta), -0.05174, 0.07 * cos(theta)),
                0.016,
                ink,
                center,
            ).data.offset = 0.00039
    text3(
        ["X1    FLOW", "X2    TEMP"][j], (0, -0.052, -0.036), 0.012, ink, center
    ).data.offset = 0.00032
    box("Readout", (0, -0.052, -0.061), (0.071, 0.001, 0.027), ink, center, 0.0004)
    led = material("LCD • aqua", "92ffeb", 0.34, emit=1.98)
    schedule = {}
    for i in (37, 77):
        for f in range(span(i)[0], span(i)[1] + 1):
            val = f"{settings(i, f)[j]:+.2f}"
            times = schedule.setdefault(val, [])
            if times and times[-1][1] == f - 1:
                times[-1][1] = f
            else:
                times.append([f, f])
    for val, times in schedule.items():
        digit = text3(val, (0, -0.053, -0.061), 0.021, led, center)
        digit.data.offset = 0.00021
        digit.name = f"X{j + 1} LCD {val}"
        state(digit, times)
    pivot = obj("Set point " + str(j + 1), None, (0, -0.055, 0), center)
    box("Needle", (0, 0, 0.035), (0.0037, 0.002, 0.107), needle, pivot, 0.00062)
    front(0, -0.055, 0, 0.008, 0.0105, iron, center)
    front(0, -0.063, 0, 0.002, 0.0066, gold, center)
    glass = material("Dial glass", "92cbe8", 0.13, 0.37)
    glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.038
    front(0, -0.067, 0, 0.0007, 0.102, glass, center, n=96)
    for i in (37, 77):
        for f in range(span(i)[0], span(i)[1] + 1):
            val = settings(i, f)[j]
            key(pivot, "rotation_euler", f, (0, angle(j, val), 0))
    key(pivot, "rotation_euler", 1, (0, 0, 0))
    key(pivot, "rotation_euler", span(37)[0] - 1, (0, 0, 0))


def loop(base):
    r = obj("Pilot skid • closed circulation", None, (-2.95, -3.78, 0), base)
    a = Fabrication()
    for x in (-0.88, 0.88):
        for y in (-0.44, 0.44):
            a.block((x, y, 0.46), (0.061, 0.061, 0.9), steel)
            a.block((x, y, 0.025), (0.138, 0.125, 0.05), iron)
            a.rod((x, y, 0.25), (x * 0.6, y, 0.89), 0.022, steel)
    box("Skid tray", (0, 0, 0.93), (1.93, 1.04, 0.094), steel, r, 0.014)
    for side in (-1, 1):
        a.block((0.42 + side * 0.31, -0.15, 1.394), (0.044, 0.075, 0.834), steel)
    a.finish("Skid uprights and braces", r)
    # 380 mm jacketed vessel with lid motor, two service tails and bottom takeoff.
    x = -0.396
    rod(x, 0, 1.255, 1.797, 0.232, steel, r, "Jacket")
    oval("Dished base", (x, 0, 1.254), (0.228, 0.228, 0.119), steel, r)
    for z in (1.25, 1.33, 1.774, 1.802):
        hoop(x, 0, z, 0.23, 0.012, chrome, r)
    for j in range(12):
        t = tau * j / 12
        rod(x + 0.211 * cos(t), 0.211 * sin(t), 1.797, 1.82, 0.011, iron, r, n=6)
    motor(r, x, 0, 1.798, 0.32)
    for k in (-1, 1):
        box("Mount", (x + k * 0.184, 0, 1.118), (0.042, 0.095, 0.284), iron, r, 0.005)
    for z in (1.39, 1.664):
        tube(
            [
                (x - 0.21, 0, z),
                (x - 0.34, 0, z),
                (x - 0.39, 0.052, z),
                (x - 0.39, 0.39, z),
                (x - 0.39, 0.45, z - 0.05),
                (x - 0.39, 0.45, 0.979),
            ],
            0.014,
            chrome,
            r,
        )
    # Motor and pump foot, suction at the bottom and flow cell in the return.
    rod(x, 0, 0.976, 1.113, 0.09, iron, r, "Inline head")
    rod(x, 0, 1.11, 1.182, 0.024, chrome, r)
    box("Baseplate", (x, 0, 0.996), (0.23, 0.24, 0.036), iron, r, 0.006)
    tube(
        [
            (x + 0.075, 0, 1.06),
            (-0.054, 0, 1.06),
            (-0.017, 0, 1.077),
            (0, 0, 1.12),
            (0, 0, 1.81),
            (-0.017, 0, 1.842),
            (-0.048, 0, 1.86),
            (-0.202, 0, 1.86),
            (-0.238, 0, 1.822),
            (-0.238, 0, 1.79),
        ],
        0.0155,
        chrome,
        r,
        name="Recirculation return",
    )
    for z in (1.18, 1.32, 1.56, 1.74):
        rod(0, 0, z, z + 0.016, 0.031, chrome, r)
    rod(0, 0, 1.343, 1.551, 0.037, iron, r, "Flow cell")
    front(0, -0.021, 1.453, 0.09, 0.04, steel, r)
    front(0, -0.111, 1.453, 0.005, 0.035, black, r)
    text3("FT", (0, -0.117, 1.453), 0.021, white, r)
    box("Remote indicators", (0.42, -0.22, 1.573), (0.71, 0.185, 0.446), iron, r, 0.014)
    panel = obj("Calibrated setting indicators", None, (0.42, -0.313, 1.59), r)
    box("Bezel", (0, 0, 0), (0.684, 0.012, 0.412), steel, panel, 0.008)
    for j in (0, 1):
        dial(panel, (j - 0.5) * 0.303, j)
    box("Engraving", (0, -0.008, -0.163), (0.52, 0.01, 0.054), black, panel, 0.004)
    text3("PILOT    /    CODED SET POINTS", (0, -0.014, -0.163), 0.026, white, panel)
    for j in (-1, 1):
        for k in (-1, 1):
            front(j * 0.31, -0.006, k * 0.17, 0.006, 0.009, iron, panel, n=6)
        tube(
            [
                (0.42 + j * 0.16, -0.16, 1.35),
                (0.42 + j * 0.16, -0.16, 1.247),
                (0.42 + j * 0.17, -0.13, 1.19),
                (0.42 + j * 0.18, 0.076, 1.133),
                (0.42 + j * 0.18, 0.076, 0.974),
            ],
            0.011,
            black,
            r,
        )
    lamp((0.46, -1.23, 1.98), (0.42, -0.33, 1.65), 13, "b1dcff", 0.76, r)
    lamp((-0.86, -0.33, 2.38), (0, 0, 1.43), 44, "ffc577", 0.43, r)
    lamp((1.14, 0.36, 1.94), (0, 0, 1.32), 43, "ffab61", 0.31, r)


def tank(root):
    # T-04, 3.2 m clear ID x 6 m straight wall, insulated with an outer skin.
    vessel = obj("T-04 • 40 000 L working", None, zero, root)
    vessel["working_l"] = 40000
    vessel["id_m"] = 3.2
    vessel["straight_m"] = 6.0
    vessel["inventory_l"] = 0
    rod(0, 0, 0, 1.21, 1.62, iron, vessel, "Skirt")
    rod(0, 0, 0, 0.128, 1.84, steel, vessel, "Anchor ring")
    rod(0, 0, 1.2, 7.2, 1.69, steel, vessel, "Cladding", n=144)
    oval("Upper head", (0, 0, 7.19), (1.684, 1.684, 0.57), steel, vessel, n=96)
    for j in range(6):
        hoop(0, 0, 1.201 + 1.195 * j, 1.695, 0.013, chrome, vessel)
    a = Fabrication()
    for j in range(32):
        t = tau * j / 32

        def pos(r, z, t=t):
            return (r * cos(t), r * sin(t), z)

        a.rod(pos(1.746, 0.128), pos(1.746, 0.208), 0.037, iron, 6)
        if j % 2 == 0:
            a.rod(pos(1.687, 1.2), pos(1.687, 7.2), 0.009, chrome)
        angle = t + tau / 32
        a.add(
            [
                pos(r, z, q)
                for z in (6.97, 7.09)
                for r, q in [(1.69, t), (2.63, t), (2.63, angle), (1.69, angle)]
            ],
            [(0, 1, 2, 3), (4, 5, 6, 7), (1, 2, 6, 5)],
            iron,
        )
        if j % 2 == 0:
            a.rod(pos(2.58, 7.09), pos(2.58, 8.2), 0.026, steel)
            a.rod(pos(1.65, 6.11), pos(2.54, 6.99), 0.046, iron)
        if j not in (0, 31):
            for z in (7.19, 7.66, 8.2):
                a.rod(pos(2.58, z), pos(2.58, z, angle), 0.027, gold)
    a.block((4.92, 0, 7.021), (5.15, 1.14, 0.138), iron)
    for y in (-0.549, 0.549):
        for x in (2.59, 3.8, 5.1, 6.29, 7.4):
            a.rod((x, y, 7.09), (x, y, 8.2), 0.027, steel)
        for z in (7.19, 7.66, 8.2):
            a.rod((2.55, y, z), (7.5, y, z), 0.027, gold)
    a.finish("Walkway • access from gallery", vessel)
    motor(vessel, 0, 0, 7.731, 1)
    front(0, -1.61, 1.84, 0.23, 0.248, steel, vessel, "Manway")
    front(0, -1.84, 1.84, 0.034, 0.31, chrome, vessel)
    front(0, -1.874, 1.84, 0.047, 0.303, steel, vessel)
    for k in range(16):
        t = tau * k / 16
        front(0.27 * cos(t), -1.92, 1.84 + 0.27 * sin(t), 0.034, 0.022, iron, vessel, n=6)
    box("Tag", (0, -1.73, 3.24), (1.69, 0.195, 0.967), iron, vessel, 0.049)
    o = board(
        "Production • EMPTY", vessel, 2, (0, -1.833, 3.24), 1.622, 0.912, atlas("tests", 1.22)
    )
    o.rotation_euler.x = pi / 2
    for sign in (-1, 1):
        u = sign * 2.176
        tube(
            [
                (sign * 1.52, -0.539, 2.301),
                (u - sign * 0.15, -0.539, 2.301),
                (u - sign * 0.041, -0.539, 2.241),
                (u, -0.539, 2.15),
                (u, -0.539, 0.7),
                (u, -0.42, 0.59),
                (u, 6, 0.59),
            ],
            0.086,
            steel,
            vessel,
        )
        for z in (1.23, 1.84):
            rod(u, -0.539, z, z + 0.097, 0.137, chrome, vessel)
        for y in (0.16, 2, 4):
            box("Pipe shoe", (u, y, 0.26), (0.17, 0.16, 0.52), iron, vessel)
    lamp((2.86, -3.53, 4.52), (0, 0, 3.31), 231, "ffc68a", 1.42, vessel)
    lamp((-3.44, -4.21, 6.4), (0, 0, 3.85), 510, "adcfff", 3.31, vessel)


def build(take):
    layer("40  /  Pilot hall and production")
    base = obj("Coating hall", None, origin)
    tank(base)
    loop(base)
    floor = material("Sealed concrete", "41505a", 0.31, 0.24, grain=(3, 0.21, 0.012))
    box("Floor", (0, 0, -0.125), (48, 50, 0.25), floor, base)
    a = Fabrication()
    for j in range(-10, 11):
        x = j * 2.2
        a.block((x, 8, 5.24), (0.22, 0.23, 10.48), iron)
        a.block((x, 7.84, 4.55), (0.072, 0.081, 8.84), gold)
        a.block((x, 7.65, 6.321), (0.54, 0.18, 0.18), bulb)
        a.block((x, 8.21, 4.14), (2.16, 0.06, 8.28), navy)
        if j % 4 == 0:
            rod(x, 5, 0, 5.6, 1.28, steel, base)
            for k in range(5):
                hoop(x, 5, 1.02 + k, 1.29, 0.032, chrome, base)
        for sign in (-1, 1):
            a.block((sign * 7.5, x, 5), (0.26, 0.26, 10), iron)
            for z in (1.53, 3.82, 6.98):
                a.block((sign * 7.5, x, z), (1.72, 0.18, 0.145), steel)
                if z == 6.98:
                    a.block((sign * 7.5, x, z + 1.2), (0.054, 0.054, 2.25), gold)
    for sign in (-1, 1):
        for k in range(5):
            for h in (1.69, 4.04):
                a.rod(
                    (sign * (6.96 + 0.31 * k), -20, h),
                    (sign * (6.96 + 0.31 * k), 19, h),
                    0.113,
                    steel,
                    24,
                )
        for z in (7.1, 7.67, 8.2):
            a.rod((sign * 6.86, -20, z), (sign * 6.86, 19, z), 0.026, gold)
        a.block((sign * 7.51, 0, 7.02), (1.46, 40, 0.14), iron)
        a.block((sign * 3.12, 0, 0.002), (0.09, 41, 0.004), gold)
        lamp((sign * 5, 4, 7), (0, 1, 3), 1300, "ffb56e" if sign == -1 else "a2e3ff", 2.4, base)
    for side in (-1, 1):
        for j in range(-9, 10):
            # Rail stanchions meet the outside face of the service gallery.
            a.rod((side * 6.86, j * 2.2, 7.06), (side * 6.86, j * 2.2, 8.2), 0.032, steel)
    a.finish("Hall • service galleries", base)
    for i, p, q, mm in [
        (9, (6, -22, 4.15), (0, 0, 4.37), 32),
        (10, (1.74, -6.18, 3.15), (0, -1.69, 2.86), 37),
        (35, (-1.28, -6.67, 3.79), (0, -1.68, 3.02), 42),
        (86, (1.9, -6.97, 2.46), (0, -1.72, 3.01), 43),
        (13, (-4.19, -8.03, 1.74), (-2.97, -3.88, 1.512), 42),
        (16, (-1.99, -7.82, 1.96), (-2.97, -3.87, 1.506), 39),
        (101, (-4.31, -8.12, 1.95), (-2.97, -3.83, 1.521), 44),
        (50, (3.5, -11, 2.74), (0, 0, 4), 29),
    ]:
        take(i, p, p, q, mm, 9, origin)
    for i in (37, 77):
        s = -1 if i == 37 else 1
        take(
            i,
            (-2.53 + s * 0.249, -5.24, 1.694),
            (-2.53 - s * 0.088, -5.176, 1.58),
            (-2.53, -4.145, 1.568),
            45,
            10,
            origin,
        )
