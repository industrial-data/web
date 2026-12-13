"""Last crossing. One continuous passage measured from the first view of the ferry."""

from shop import *


def build(take):
    layer("50  /  River • six o’clock sailing")
    from estuary import surface, attitude

    surface()
    shore = Fabrication()
    dark = material("Distant bank", "473c48", 0.68)
    mist = material("Far ridge", "6c5960", 0.85, emit=0.29)
    for y, m in ((150, mist), (128, dark)):
        row = [
            (
                j * 2,
                y,
                4.2 + 1.6 * sin(j * 0.47) + 0.86 * sin(j * 0.17) + U(0, 0.8) + (y - 128) * 0.19,
            )
            for j in range(-200, 221)
        ]
        grid("Hills beyond the works", [[(x, y, -1) for x, y, z in row], row], m, loop=False)
    for j in range(-49, 48):
        x = j * 3.1
        h = U(1.4, 4.84)
        shore.block((x, 107, h / 2), (U(2.9, 6.1), 5, h), iron)
        for k in range(3):
            shore.block(
                (x + k * 0.6, 104.46, h - 0.44), (0.3, 0.06, 0.22), pick([black, bulb, ice])
            )
        if j % 7 == 0:
            shore.rod((x, 108, 0), (x, 108, 13), 0.44, iron)
            shore.rod((x, 108, 12.7), (x, 108, 13.1), 0.47, red)
        if j in (-7, -5, 13, 16, 19, 21):
            shore.rod((x, 100, 0), (x, 100, 15), 0.19, iron)
            shore.rod((x - 6, 100, 11), (x + 12, 100, 11), 0.245, iron)
            for dx in (-6, 12):
                shore.rod((x, 100, 15), (x + dx, 100, 11), 0.073, black)
    shore.finish("East bank • berth lights and cranes")
    ferry = obj("East Quay • passenger ferry")
    cream = material("Ferry • cream enamel", "f4e3bf", 0.32, 0.19)
    hull = material("Hull • marine blue", "122939", 0.32, 0.49)
    vermilion = material("Livery", "b43b1e", 0.31, 0.1)
    window = material("Wheelhouse • glass", "15232e", 0.14, 0.61)
    amber = material("Cabin lighting", "ffbc69", emit=2.7)

    def line(z, w, tip, stern=-9):
        return [
            (stern, -w * 0.82, z),
            (stern + 0.75, -w, z),
            (4, -w, z),
            (6, -w * 0.89, z + 0.05),
            (8, -w * 0.62, z + 0.14),
            (tip, 0, z + 0.45),
            (8, w * 0.62, z + 0.14),
            (6, w * 0.89, z + 0.05),
            (4, w, z),
            (stern + 0.75, w, z),
            (stern, w * 0.82, z),
        ]

    for name, p, q, m in [
        ("Keel", (-1, 1.9, 8.25, -8.6), (0.27, 2.52, 9.5), hull),
        ("Boot stripe", (0.27, 2.52, 9.5), (0.42, 2.55, 9.6), vermilion),
        ("Bulwark", (0.42, 2.55, 9.6), (1.36, 2.68, 10), hull),
    ]:
        grid(name, [line(*p), line(*q)], m, ferry)
    deck = line(1.36, 2.68, 10)
    mesh("Bow deck", deck, [tuple(range(len(deck)))], cream, ferry)
    box("Saloon", (-1, 0, 2.42), (14.6, 4.6, 2.22), cream, ferry, 0.13)
    box("Upper deck", (-1.1, 0, 3.54), (15.36, 5.34, 0.186), cream, ferry, 0.088)
    box("Bridge", (4, 0, 4.61), (3.96, 4.28, 2.08), cream, ferry, 0.25)
    box("Canopy", (4, 0, 5.61), (4.18, 4.69, 0.2), vermilion, ferry, 0.09)
    a = Fabrication()
    for side in (-1, 1):
        for j in range(14):
            x = -7.65 + j
            box(
                "Cabin window",
                (x, side * 2.302, 2.59),
                (0.81, 0.057, 1.11),
                pick([amber, window, window]),
                ferry,
                0.027,
            )
            a.block((x, side * 2.344, 2.13), (0.83, 0.02, 0.04), steel)
            a.rod((x, side * 2.48, 3.55), (x, side * 2.48, 4.63), 0.028, cream)
        for h in (3.99, 4.31, 4.63):
            a.rod((-8.5, side * 2.48, h), (6.4, side * 2.48, h), 0.024, cream)
        for j in range(4):
            box(
                "Bridge light",
                (2.69 + j * 0.86, side * 2.143, 4.98),
                (0.76, 0.042, 0.882),
                window,
                ferry,
                0.02,
            )
        for j in range(3):
            a.block((5.99, side * (0.35 + 0.63 * j), 4.98), (0.036, 0.58, 0.87), window)
        a.block((-1, side * 2.31, 1.71), (14.55, 0.09, 0.181), vermilion)
        for j in range(6):
            x = -5.13 + j * 1.26
            a.block((x, side * 1.38, 4.07), (0.1, 1.08, 0.88), gold)
            a.block((x + 0.16, side * 1.38, 4.01), (0.42, 1.08, 0.08), iron)
        for x in (-7, 1):
            o = hoop(0, 0, 0, 0.33, 0.077, vermilion, ferry, "Life ring")
            o.rotation_euler.x = pi / 2
            o.location = (x, side * 2.56, 4.17)
        for j in range(6):
            x = -7 + j * 2.48
            a.rod((x, side * 2.71, 0.56), (x, side * 2.71, 1.45), 0.098, black)
    # Upper deck end returns and a port-side companionway from the afterdeck.
    for x in (-8.5, 6.4):
        for h in (3.99, 4.31, 4.63):
            a.rod((x, -2.48, h), (x, 2.48, h), 0.024, cream)
        for y in (-2.48, 0, 2.48):
            a.rod((x, y, 3.54), (x, y, 4.63), 0.028, cream)
    # Access hatch and inclined cover over the internal stairs.
    a.block((-6.88, 0, 3.63), (2.26, 1.08, 0.14), iron)
    for y in (-0.56, 0.56):
        for x in (-7.92, -5.84):
            a.rod((x, y, 3.64), (x, y, 4.56), 0.031, cream)
        a.rod((-7.92, y, 4.56), (-5.84, y, 4.56), 0.031, cream)
    a.rod((4, 0, 5.71), (4, 0, 7.53), 0.046, white)
    a.rod((3.41, 0, 6.39), (4.59, 0, 6.39), 0.057, white)
    a.rod((4, 0, 7.53), (4, 0, 7.68), 0.077, bulb)
    a.finish("Handrails, seating, mast and fenders", ferry)
    text3("E A S T   Q U A Y", (-3.29, -2.698, 0.95), 0.28, cream, ferry)
    for f in range(span(95)[0], 9409):
        position, rotation = attitude(f)
        key(ferry, "location", f, position)
        key(ferry, "rotation_euler", f, rotation)
    for i, dx, d, h, lens in [
        (95, -10, 38, 3.75, 41),
        (99, -22, 34, 4.2, 38),
        (102, -36, 48, 5, 30),
    ]:
        a, b = span(i)
        x = sail(a)
        dist = sail(b) - x
        take(
            i,
            (x + dx, -d, h),
            (x + dx + dist * 0.29, -d - 1, h + 0.49),
            (x + 2, 0, 3.01),
            lens,
            6,
            pan=(dist * 0.72, 0, 0),
        )
