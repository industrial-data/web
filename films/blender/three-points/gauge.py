"""Unit 07. Damped Bourdon pointer and buoyant bubbles in a bolted sight port."""

from stage import *

origin = (-350, 0, 0)


def band(name, profile, mat, parent, n=96):
    return lathe(name, [(z, r, r, 0, 0) for z, r in profile], mat, parent, n)


def window(parent, radius):
    glass = material("Borosilicate • soft reflections", "bbcdd5", 0.103, 0.38)
    glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.075
    glass.surface_render_method = "DITHERED"
    band("Glass disc", [(0.0054, radius), (0.0054, 0)], glass, parent)
    # A thin meniscus along the graphite seal catches the overhead strip light.
    band(
        "Glass edge",
        [(0.0046, radius), (0.0056, radius - 0.0009), (0.0048, radius - 0.002)],
        glass,
        parent,
    )


def shell(root, rim, brass):
    # Radial patch around the physical opening in a 4.36 m diameter column.
    # A matched collar meets the curved wall all around the penetration.
    jacket = material("Jacketing • brushed alloy", "78828a", 0.39, 0.76, grain=(330, 0.38, 0.00029))
    seam = material("Heat tint", "644839", 0.46, 0.75, grain=(485, 0.54, 0.00041))

    def wall(x):
        return 0.092 + 2.18 - sqrt(2.18**2 - (x - 0.4) ** 2)

    def ring(r, z=0):
        points = []
        for i in range(160):
            a = i * tau / 160
            x = 0.4 + r * sin(a)
            points.append((x, wall(x) + z, r * cos(a)))
        return points

    rows = [ring(0.09, 0.022), ring(0.09)]
    rows.extend(ring(0.095 + 0.017 * j) for j in range(88))
    grid("Unit 07 • curved shell and sight opening", rows, jacket, root)
    for r, depth, thick, mat in [
        (0.157, -0.001, 0.005, seam),
        (0.151, -0.004, 0.003, rim),
        (0.162, 0, 0.0017, chrome),
    ]:
        row = ring(r, depth)
        tube(row + [row[0]], thick, mat, root, "Weld toe")
    collar = obj("Weld neck", None, (0.4, 0, 0), root)
    collar.rotation_euler.x = pi / 2
    band(
        "Pad flange • neck",
        [
            (-0.107, 0.145),
            (-0.092, 0.153),
            (-0.084, 0.15),
            (-0.076, 0.125),
            (-0.066, 0.118),
            (-0.049, 0.118),
            (-0.044, 0.138),
            (-0.027, 0.138),
            (-0.025, 0.094),
            (-0.104, 0.094),
            (-0.107, 0.145),
        ],
        rim,
        collar,
        144,
    )
    band(
        "Inner throat",
        [(-0.104, 0.095), (-0.021, 0.09), (-0.004, 0.09), (-0.003, 0.086), (-0.104, 0.086)],
        iron,
        collar,
    )
    band(
        "Gasket", [(-0.026, 0.129), (-0.022, 0.129), (-0.022, 0.09), (-0.026, 0.09)], black, collar
    )
    for z in (-0.232, 0.244):
        for dz, r, m in [(0, 0.006, iron), (0.011, 0.0022, chrome), (-0.012, 0.003, chrome)]:
            tube(
                [(x, wall(x) - 0.002, z + dz) for x in [i * 0.015 for i in range(-58, 96)]],
                r,
                m,
                root,
                "Cladding lap",
            )
        for i in range(-6, 10):
            x = i * 0.124
            oval("Button head", (x, wall(x) - 0.007, z), (0.0042, 0.0027, 0.0042), steel, root, 14)
    for x in (0.184, 0.692):
        box("Vertical sheet lap", (x, wall(x) - 0.001, 0), (0.016, 0.004, 1.8), rim, root, 0.001)
        for j in range(-8, 9):
            oval(
                "Sheet fastener",
                (x, wall(x) - 0.004, j * 0.09),
                (0.0032, 0.002, 0.0032),
                chrome,
                root,
                12,
            )
    # Stainless tubing secured to the jacket on stand-off clips.
    for x in [-0.225, -0.19, 0.636, 0.758]:
        y = wall(x) - 0.053
        tube([(x, y, -1), (x, y, 1)], 0.009, steel, root, "Impulse tubing")
        for z in [-0.169, 0.154]:
            box("Saddle", (x, wall(x) - 0.024, z), (0.036, 0.054, 0.021), iron, root, 0.002)
            box("Clamp", (x, y - 0.006, z), (0.038, 0.011, 0.022), chrome, root, 0.002)
            for dx in [-0.014, 0.014]:
                oval("Clamp screw", (x + dx, y - 0.013, z), (0.003, 0.002, 0.003), iron, root, 8)
    # Separate lower connection for the adjacent local pressure indicator.
    a = Fabrication()
    y = 0.043
    a.rod((0, 0.01, 0), (0, 0.067, 0), 0.094, iron, 96)
    a.rod((0, 0.019, 0), (0, 0.057, 0), 0.099, steel, 96)
    for z, b, r, m, n in [
        (-0.122, -0.082, 0.012, chrome, 24),
        (-0.13, -0.11, 0.019, rim, 6),
        (-0.151, -0.13, 0.011, steel, 32),
        (-0.162, -0.149, 0.018, brass, 6),
        (-0.205, -0.161, 0.015, steel, 28),
    ]:
        a.rod((0, y, z), (0, y, b), r, m, n)
    a.block((0, y, -0.185), (0.046, 0.05, 0.044), rim)
    for u, v, r, m, n in [
        (0.053, 0.151, 0.013, chrome, 24),
        (0.08, 0.094, 0.023, iron, 6),
        (0.102, 0.144, 0.034, rim, 36),
        (0.125, 0.146, 0.045, iron, 32),
    ]:
        a.rod((0, u, -0.185), (0, v, -0.185), r, m, n)
    a.rod((0, y, -0.185), (-0.043, y, -0.185), 0.013, chrome, 20)
    a.rod((-0.039, y, -0.185), (-0.059, y, -0.185), 0.014, brass, 6)
    a.rod((-0.059, y, -0.185), (-0.073, y, -0.185), 0.006, steel)
    a.rod((-0.073, y, -0.22), (-0.073, y, -0.15), 0.005, iron, 18)
    a.finish("Dial • bottom socket, union and isolation valve", root)


def build(take):
    layer("05  /  Instrument bridge")
    root = obj("Column head", None, origin)
    brass = material("Aged bronze", "bd803b", 0.34, 0.83, grain=(142, 0.16, 0.0003))
    rim = material("Pitted steel", "8f979b", 0.32, 0.85, grain=(205, 0.32, 0.00018))
    wet = material("Condensate", "abb7b5", 0.1, 0.46)
    enamel = material("Enamel", "e7d6a9", 0.44, 0.14, grain=(380, 0.25, 0.0001))
    ink = material("Etching", "1c2021", 0.59)
    shell(root, rim, brass)
    for j in (0, 0.4):
        disc = obj("Sight port" if j else "Local indicator", None, (j, 0, 0), root)
        disc.rotation_euler.x = pi / 2
        if j:
            band(
                "Bolted cover flange",
                [
                    (-0.023, 0.128),
                    (-0.021, 0.133),
                    (0.006, 0.133),
                    (0.009, 0.13),
                    (0.009, 0.093),
                    (0.006, 0.089),
                    (-0.024, 0.089),
                    (-0.023, 0.128),
                ],
                rim,
                disc,
                128,
            )
            band(
                "Graphite seal",
                [(0.003, 0.0895), (0.006, 0.09), (0.006, 0.085), (0.003, 0.085)],
                black,
                disc,
            )
            for i in range(8):
                t = tau * (i + 0.5) / 8
                x, y = 0.111 * sin(t), 0.111 * cos(t)
                pin = obj("Stud", None, (x, y, 0), disc)
                band(
                    "Washer",
                    [(0.009, 0.016), (0.011, 0.016), (0.012, 0.014), (0.012, 0.006)],
                    iron,
                    pin,
                    40,
                )
                band(
                    "Hex nut",
                    [
                        (0.012, 0.012),
                        (0.013, 0.014),
                        (0.025, 0.014),
                        (0.027, 0.011),
                        (0.027, 0.006),
                    ],
                    chrome,
                    pin,
                    6,
                )
                band(
                    "Threaded end",
                    [(0.026, 0.0076), (0.032, 0.0076), (0.033, 0.0065), (0.033, 0)],
                    rim,
                    pin,
                    28,
                )
                for k in range(4):
                    z = 0.027 + 0.00135 * k
                    band(
                        "Exposed thread",
                        [(z, 0.0074), (z + 0.00058, 0.008), (z + 0.0013, 0.0075)],
                        steel,
                        pin,
                        28,
                    )
            for r in (0.095, 0.128):
                tube(
                    [(r * sin(i * tau / 120), r * cos(i * tau / 120), 0.009) for i in range(121)],
                    0.00064,
                    chrome,
                    disc,
                )
            fluid = obj("Inside the column", None, (0, 0, -0.013), disc)
            liquid(fluid)
        else:
            band(
                "Rolled bezel",
                [
                    (-0.024, 0.098),
                    (-0.021, 0.103),
                    (0.004, 0.103),
                    (0.008, 0.099),
                    (0.008, 0.092),
                    (0.005, 0.089),
                    (-0.002, 0.089),
                ],
                chrome,
                disc,
                112,
            )
            band(
                "Seal", [(0.004, 0.092), (0.005, 0.09), (0.005, 0.087), (0.002, 0.087)], black, disc
            )
            dial(disc, enamel, ink, brass)
        window(disc, 0.089)
        for i in range(75):
            t = U(0, tau)
            r = U(0.066, 0.084)
            b = U(0.00023, 0.0012)
            oval(
                "Dew", (r * sin(t), r * cos(t), 0.0055), (b, b * U(1, 1.7), b * 0.61), wet, disc, 8
            )
    lamp((-0.38, -0.31, 0.24), (0, 0, 0), 4.3, "ffca8e", 0.18, root)
    lamp((0.46, -0.31, 0.37), (0.29, 0, 0), 4.4, "a2d8ff", 0.24, root)
    lamp((0.82, -0.008, 0.05), (0.39, 0.04, 0), 3.7, "ff9941", 0.18, root)
    lamp((0.21, -0.135, -0.34), (0.38, 0.09, 0), 1.85, "ffac5c", 0.15, root)
    take(
        35,
        (0.025, -1.00, 0.116),
        (0.268, -0.677, 0.036),
        (0.382, 0, -0.009),
        39,
        6.3,
        origin,
        (0.016, 0, 0.009),
    )
    take(
        36,
        (0.257, -0.812, -0.063),
        (0.121, -0.582, 0.018),
        (0.041, 0, -0.035),
        40,
        6.3,
        origin,
        (-0.034, 0, 0.034),
    )
    take(37, (0.16, -0.58, 0.024), (0.02, -0.48, 0.027), (0.034, 0, 0), 46, 4, origin)
    take(38, (0.46, -0.58, 0.114), (0.59, -0.67, 0.14), (0.4, 0, 0), 42, 4, origin)


def dial(parent, enamel, ink, brass):
    lathe("Enamel dial", [(0, 0.089, 0.089, 0, 0), (0, 0, 0, 0, 0)], enamel, parent, 120)
    ticks = []
    for j in range(161):
        t = radians(-135 + 1.6875 * j)
        ticks.append(
            [
                (r * sin(t), r * cos(t), 0.0004)
                for r in (0.085, 0.068 if j % 20 == 0 else (0.073 if j % 4 == 0 else 0.079))
            ]
        )
    strands("Graduations", ticks, 0.00059, ink, parent)
    plate = material(
        "PT 701 • original readout", "ffffff", emit=0.49, image=ROOT / "assets/displays.png"
    )
    mesh(
        "Relative reference",
        [
            (-0.028, -0.066, 0.0004),
            (0.028, -0.066, 0.0004),
            (0.028, -0.035, 0.0004),
            (-0.028, -0.035, 0.0004),
        ],
        [(0, 1, 2, 3)],
        plate,
        parent,
        uv=[(0.5, 0.25), (0.75, 0.25), (0.75, 0.5), (0.5, 0.5)],
    )
    needle = mesh(
        "Bourdon indicator",
        [(-0.004, -0.022, 0), (0.004, -0.022, 0), (0.0006, 0.076, 0), (-0.0006, 0.076, 0)],
        [(0, 1, 2, 3)],
        ink,
        parent,
        (0, 0, 0.003),
    )
    oval("Pivot", (0.0, 0.0, 0.004), (0.01, 0.01, 0.004), brass, parent)
    oval("Lock nut", (0.0, 0.0, 0.007), (0.005, 0.005, 0.002), iron, parent)
    for i in range(-4, 5):
        angle = i * radians(33.75)
        text = bpy.data.curves.new("Relative scale", "FONT")
        text.size = 0.0125
        text.align_x = "CENTER"
        text.align_y = "CENTER"
        text.body = str(100 + i * 5)
        text.materials.append(ink)
        label = obj("Index", text, (0.058 * sin(angle), 0.058 * cos(angle), 0.00068), parent)
    # Keep the original PT 701, units and bezel. Only the numerical field changes.
    bg = material("PT 701 • screen", "173c41", 0.62, emit=0.5)
    cyan = material("PT 701 • LCD", "92f2e7", 0.56, emit=1.5)
    panel = box(
        "PT 701 • relative pressure", (0, -0.05085, 0.00065), (0.0559, 0.0142, 0.0003), bg, parent
    )
    start, last = frames(36)
    readings = []
    # Analytic response of a critically damped indicator in compressed screen time.
    for f in range(start, last + 1):
        t = max(0, (f - start) / 24 - 0.65)
        value = round(91.98 + 8.02 * (1 + 7.6 * t) * exp(-7.6 * t), 2)
        readings.append(f"{value:6.2f}")
        key(needle, "rotation_euler", f, (0, 0, radians((100 - value) * 6.75)))
        panel["relative_percent"] = value
        panel.keyframe_insert(data_path='["relative_percent"]', frame=f)
    for k, chars in enumerate(zip(*readings)):
        for char in sorted(set(chars) - {" "}):
            d = bpy.data.curves.new("Digit", "FONT")
            d.body = char
            d.align_x = "CENTER"
            d.align_y = "CENTER"
            d.size = 0.0157
            d.materials.append(cyan)
            o = obj(f"PT701[{k}]={char}", d, ((k - 2.5) * 0.00812, -0.051, 0.00094), parent)
            o["column"] = k
            for f, c in enumerate(chars, start):
                if f == start or c != chars[f - start - 1]:
                    key(o, "hide_render", f, c != char)
                    key(o, "hide_viewport", f, c != char)


def liquid(parent):
    from fluid import animate

    animate(parent)
