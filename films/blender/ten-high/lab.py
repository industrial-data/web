"""Crimped amber sample vials, nominal 23 x 75 mm, in a 3 x 7 stainless rack."""

from stage import *
from plan import *
from gallery import board

origin = (0, 365, 0)


def build(take):
    layer("40  /  QC • retains")
    bench = obj("QC • worktop", None, origin)
    benchmat = material("Polished bench", "6f8089", 0.286, 0.65, grain=(183, 0.08, 0.00019))
    box("Bench", (0, 0.1, -0.027), (2.3, 1.31, 0.054), benchmat, bench, 0.012)
    glass = material("Amber borosilicate", "914719", 0.113, 0.09)
    shader = glass.node_tree.nodes["Principled BSDF"]
    shader.inputs["Transmission Weight"].default_value = 0.58
    shader.inputs["IOR"].default_value = 1.48
    paper = material("QC • labels", "fff0d4", 0.59, emit=0.1, image=CACHE / "assets/displays.png")
    sample = material("Solid", "ddbd86", 0.67, grain=(2.7, 0.6, 0.35))
    foil = material("Crimp • aluminium", "c9c4b8", 0.25, 0.84, grain=(2.4, 0.15, 0.035))
    a = Fabrication()
    # Dimensions local to the glass are in mm. One flat bottom rests on each pad.
    rack = obj("Retain rack", None, zero, bench)
    rack.scale = (0.001,) * 3
    box("Pan", (0, 31, 2), (221, 99, 4), steel, rack, 1)
    for k in range(8):
        x = (k - 3.5) * 31
        a.block((x, 31, 9), (1.6, 98, 12), steel)
    for k in range(4):
        a.block((0, (k - 0.5) * 31, 9), (220, 1.6, 12), steel)
    for j in range(3):
        for i in range(-3, 4):
            main = i == j == 0
            x, y = i * 31, j * 31
            vial = obj("Batch 71" if main else "Retain", None, (x, y, 4), rack)
            vial.rotation_euler.z = 0.044 if main else U(-0.8, 0.8)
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
            a.rod((x, y, 6.1), (x, y, 15.51), 9.74, sample, 40)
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
            a.rod((x, y, 79), (x, y, 79.48), 5.24, black, 44)
            rows = []
            faces = []
            uv = []
            u0 = 0 if main else 0.25
            for k in range(49):
                t = -1.24 + k * 2.48 / 48
                for z in (21, 40):
                    rows.append((11.475 * sin(t), -11.475 * cos(t), z))
                if k:
                    faces.append((2 * k - 2, 2 * k, 2 * k + 1, 2 * k - 1))
                    u = u0 + 0.25 * k / 48
                    uv.extend([(u - 0.25 / 48, 0), (u, 0), (u, 0.25), (u - 0.25 / 48, 0.25)])
            mesh("QC • original barcode", rows, faces, paper, vial, smooth=True, uv=uv)
    a.finish("Rack dividers, solid fill and septa", rack)
    box("Monitor", (0, 0.55, 0.31), (0.621, 0.046, 0.362), black, bench, 0.012)
    o = board(
        "Lab • assay",
        bench,
        3,
        (0, 0.524, 0.309),
        0.595,
        0.337,
        material("LIMS", "ffffff", emit=1.67, image=CACHE / "assets/displays.png"),
    )
    o.rotation_euler.x = pi / 2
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
    take(5, (0.113, -0.225, 0.112), (0.043, -0.208, 0.089), (0, -0.01, 0.047), 41, 10, origin)
    take(17, (-0.051, -0.137, 0.057), (-0.009, -0.118, 0.041), (0, -0.011, 0.036), 47, 12, origin)
