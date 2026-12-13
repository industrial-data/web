"""The four positions are a single physical rack. The result appears only on confirmation."""

from shop import *

origin = (0, 325, 0)


def build(take):
    layer("20  /  Pilot • laboratory")
    bench = obj("Bench", None, origin)
    benchmat = material("Brushed bench", "6f8089", 0.286, 0.65, grain=(183, 0.08, 0.00019))
    box("Worktop", (0, 0.1, -0.027), (2.3, 1.31, 0.054), benchmat, bench, 0.012)
    glass = material("Amber borosilicate", "914719", 0.113, 0.09)
    shader = glass.node_tree.nodes["Principled BSDF"]
    shader.inputs["Transmission Weight"].default_value = 0.58
    shader.inputs["IOR"].default_value = 1.48
    paper = atlas("early", 0.11)
    sample = material("Coating", "ddbd86", 0.41)
    foil = material("Crimp • aluminium", "c9c4b8", 0.25, 0.84, grain=(2.4, 0.15, 0.035))
    rack = obj("Four-place QC rack", None, zero, bench)
    rack.scale = (0.001,) * 3
    box("Pan", (0, 0, 2), (188, 50, 4), steel, rack, 1)
    for k in range(5):
        box("Rib", ((k - 2) * 45, 0, 11), (2.5, 46, 16), steel, rack, 0.5)
    for y in (-23, 23):
        box("Lip", (0, y, 11), (182, 3, 16), iron, rack, 0.6)
    for i, cut in enumerate([38, 39, 40, 80]):
        x, y = (i - 1.5) * 45, 0
        main = False
        hoop(x, y, 7, 13.7, 1.8, chrome, rack)
        rod(x, y, 4, 7, 15.52, black, rack, "Rubber seat")
        text3("0" + str(i + 1), (x, -24.6, 11), 10, white, rack)
        vial = obj("Pilot sample 0" + str(i + 1), None, (x, y, 7), rack)
        state(vial, [(span(cut)[0], 9408)])
        vial.rotation_euler.z = [0.12, 0.03, -0.12, -0.19][i]
        lathe(
            "Amber glass",
            [
                (z, r, r, 0, 0)
                for z, r in [
                    (0, 0.01),
                    (0, 9),
                    (0.7, 11.02),
                    (1.6, 11.375),
                    (57.5, 11.375),
                    (60, 11.05),
                    (63, 8.48),
                    (64, 8.13),
                    (68, 8.13),
                    (69, 9.7),
                    (74.9, 9.7),
                    (75, 6.94),
                    (65, 6.94),
                    (62, 8.041),
                    (59, 10.06),
                    (57, 10.17),
                    (2.9, 10.17),
                    (2, 9),
                    (2, 0.01),
                ]
            ],
            glass,
            vial,
            64,
        )
        rod(0, 0, 2.1, 42, 10.05, sample, vial, "Pilot aliquot")
        lathe(
            "Crimp",
            [
                (z, r, r, 0, 0)
                for z, r in [
                    (68.2, 8.042),
                    (68.5, 9.41),
                    (69.4, 10.02),
                    (75.14, 10.02),
                    (75.54, 9.68),
                    (75.54, 5.08),
                    (75.29, 5.08),
                ]
            ],
            gold if main else foil,
            vial,
            64,
        )
        rod(0, 0, 75, 75.44, 5.24, black, vial, "Septum")
        rows = []
        faces = []
        uv = []
        u0 = i * 0.25
        for k in range(49):
            t = -1.24 + k * 2.48 / 48
            for z in (19, 44):
                rows.append((11.475 * sin(t), -11.475 * cos(t), z))
            if k:
                faces.append((2 * k - 2, 2 * k, 2 * k + 1, 2 * k - 1))
                u = u0 + 0.25 * k / 48
                uv.extend([(u - 0.25 / 48, 0), (u, 0), (u, 0.25), (u - 0.25 / 48, 0.25)])
        mesh("QC • original barcode", rows, faces, paper, vial, smooth=True, uv=uv)
    box("Monitor", (0, 0.55, 0.31), (0.621, 0.046, 0.362), black, bench, 0.012)
    for name, start, end in [
        ("early", 0, 22),
        ("plans", 23, 40),
        ("tests", 41, 76),
        ("last", 77, 80),
        ("done", 81, 102),
    ]:
        o = board("Lab • " + name, bench, 3, (0, 0.524, 0.309), 0.595, 0.337, atlas(name))
        o.rotation_euler.x = pi / 2
        state(o, [(span(start)[0], span(end)[1])])
    box("Stand", (0, 0.55, 0.071), (0.084, 0.071, 0.142), iron, bench)
    for k in (-1, 1):
        box(
            "Equipment chassis", (k * 0.498, 0.46, 0.173), (0.331, 0.53, 0.346), steel, bench, 0.014
        )
        for j in range(10):
            box("Vent", (k * 0.498, 0.191, 0.318 - j * 0.009), (0.25, 0.008, 0.004), iron, bench)
        for j in range(5):
            box(
                "Indicator",
                (k * 0.498 + j * 0.036 - 0.072, 0.19, 0.104),
                (0.016, 0.01, 0.004),
                ice if j % 2 else bulb,
                bench,
            )
    lamp((0, -0.153, 0.298), (0, 0, 0.033), 1.53, "bde7ff", 0.24, bench)
    lamp((-0.175, 0.099, 0.206), (0, 0, 0.051), 3.7, "ffb65f", 0.144, bench)
    lamp((0.185, 0.144, 0.171), (0, 0, 0.034), 4.3, "82ceff", 0.213, bench)
    for i in UNITS["qc"]:
        if i in (38, 39, 40, 80, 83, 33):
            t = {
                33: (0, -0.32, 0.19),
                38: (-0.114, -0.328, 0.132),
                39: (0.091, -0.342, 0.19),
                40: (-0.044, -0.346, 0.103),
                80: (0.133, -0.252, 0.111),
                83: (0.076, -0.333, 0.119),
            }[i]
            q = (0.053 if i == 80 else 0, -0.006, 0.039)
            take(i, t, t, q, 47 if i == 80 else 51, 17, origin, focus=(q[0], -0.011, 0.043))
        else:
            p = (0.087 if i % 2 else -0.076, -0.24, 0.335)
            take(i, p, p, (0, 0.524, 0.309), 30 if i in (21, 81) else 31, 7, origin)
