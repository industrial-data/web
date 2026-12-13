"""East Quay exterior and practical instrument inserts."""

from stage import *

DECK = set(range(54, 59))
OUT = DECK | {0, 4, 7, 11, 13, 19, 20, 21, 25, 28, 29, 34, 39, 42, 43, 46, 47, 48, 51, 56, 58}


def tower(x, y, r, h, detail=True):
    a = Fabrication()

    def shaft(u, v, z, w, lo, ma, n=14):
        a.rod((x + u, y + v, z), (x + u, y + v, w), lo, ma, n)

    n = 64 if detail else 24
    lathe(
        "Jacket • column",
        [
            (z, rad, rad, x, y)
            for z, rad in [(0, r), (h, r)]
            + [(h + 0.57 * r * sin(i * pi / 16), r * cos(i * pi / 16)) for i in range(1, 9)]
        ],
        steel,
        n=n,
    )
    for i in range(1, int(h / 1.26)):
        shaft(0, 0, i * 1.26, i * 1.26 + 0.034, r + 0.024, chrome, n)
    shaft(0, 0, -0.05, 0.48, r + 0.49, iron, n)
    shaft(0, 0, 0.49, 2.1, r + 0.018, iron, n)
    shaft(0, 0, 0.44, 0.55, r + 0.25, steel, n)
    if detail:
        from process import train, stairs

        train(a)
        stairs(a, r + 0.98, int(h))
        for i in range(36):
            t = i * tau / 36
            shaft((r + 0.168) * cos(t), (r + 0.168) * sin(t), 0.51, 0.64, 0.041, iron, 6)
        for i in range(10):
            t = i * tau / 10
            shaft(r * cos(t), r * sin(t), 2.1, h, 0.015, chrome, 8)
    else:
        u, v = r + 1.4, 0
        tube(
            [
                (x, y, h + r * 0.42),
                (x, y, h + 1.64),
                (x + u - 0.29, y, h + 1.64),
                (x + u - 0.09, y, h + 1.55),
                (x + u, y, h + 1.36),
                (x + u, y, 1.3),
                (x + u - 0.19, y, 1.13),
                (x + r * 0.86, y, 1.13),
            ],
            0.149,
            steel,
            name="Remote column line",
        )
        for z in range(4, int(h), 4):
            a.rod((x + r, y, z), (x + u, y, z), 0.061, iron)
            shaft(u, v, z, z + 0.13, 0.184, chrome)
        end = int(h / 4) * 4 + 1.11
        for sign in (-1, 1):
            u = x - r - 1.23
            v = y + 0.335 * sign
            a.rod((u, v, 0), (u, v, end), 0.036, iron, 6)
            for k in range(2, int(h), 2):
                a.rod((u, v, k), (x - r + 0.14, v, k), 0.034, iron, 6)
        for k in range(1, int((end - 1) * 3.5)):
            a.rod((u, y - 0.34, k / 3.5), (u, y + 0.34, k / 3.5), 0.024, gold, 6)
    for j in range(1, int(h / 4) + 1):
        z = 4 * j
        R = r + 0.98
        shaft(0, 0, z - 0.17, z, R, iron, n)
        shaft(0, 0, z - 0.12, z - 0.08, R + 0.03, gold, n)
        count = 32 if detail else 12
        for i in range(count):

            def p(k, b):
                return (x + R * cos(k * tau / count), y + R * sin(k * tau / count), z + b)

            a.rod(p(i, 0), p(i, 1.08), 0.032, iron, 6)
            if detail and i % 3 == 0:
                u, v, w = p(i, -0.1)
                a.rod((x + (u - x) * 0.67, y + (v - y) * 0.67, w - 1.21), (u, v, w), 0.068, iron, 8)
            if not detail and i in (5, 6):
                continue
            if detail and i in ((18, 19, 20) if j % 2 else (27, 28, 29)):
                continue
            for k in [0.091, 0.56, 1.08]:
                a.rod(p(i, k), p(i + 1, k), 0.029, gold, 6)
            if (detail and i in (2, 14)) or (not detail and i in (3, 9)):
                a.rod(p(i, 1.08), p(i, 1.77), 0.036, iron)
                a.block(p(i, 1.74), (0.145, 0.12, 0.19), bulb)
                if detail:
                    u, v, w = p(i, 1.72)
                    lamp((u, v - 0.22, w), zero, 260, "ffb15e", 0.38, kind="POINT")
    shaft(0, r * 0.58, h, h + 2.35, 0.055, iron)
    shaft(0, r * 0.58, h + 2.35, h + 2.65, 0.115, red)
    a.finish("Catwalks, railings & service lines")


def vapour(x, y, z, span, offset):
    # A finite, turbulent density field. Expansion with height and crosswind advection.
    m = bpy.data.materials.new("Steam • crosswind")
    m.use_nodes = True
    nd = m.node_tree.nodes
    link = m.node_tree.links.new
    nd.remove(nd.get("Principled BSDF"))

    def node(t):
        return nd.new("ShaderNode" + t)

    def calc(op, l, r):
        b = node("Math")
        b.operation = op
        for s, v in zip(b.inputs, [l, r]):
            if isinstance(v, (float, int)):
                s.default_value = v
            else:
                link(v, s)
        return b.outputs[0]

    tc = node("TexCoord").outputs["Generated"]
    distance = node("VectorMath")
    distance.operation = "DISTANCE"
    link(tc, distance.inputs[0])
    distance.inputs[1].default_value = (0.5, 0.5, 0.5)
    falloff = calc("MAXIMUM", 0, calc("SUBTRACT", 0.48, distance.outputs["Value"]))
    scroll = node("VectorMath")
    scroll.operation = "ADD"
    link(tc, scroll.inputs[0])
    noise = node("TexNoise")
    noise.inputs["Scale"].default_value = 4.5
    noise.inputs["Detail"].default_value = 4
    link(scroll.outputs[0], noise.inputs[0])
    for f in (1, 6720):
        s = (f - 1) / 24
        key(scroll.inputs[1], "default_value", f, (offset - 0.091 * s, offset, -0.13 * s))
    density = calc(
        "MULTIPLY", calc("MAXIMUM", 0, calc("SUBTRACT", noise.outputs[0], 0.415)), falloff
    )
    vol = node("VolumeScatter")
    link(calc("MULTIPLY", density, 4.2), vol.inputs["Density"])
    link(vol.outputs[0], nd.get("Material Output").inputs["Volume"])
    o = box("Vent plume", (x, y, z), (span, span * 0.48, span * 0.76), m, rot=(0, 0.48, 0))
    return o


def yard():
    layer("01  /  Quay • distillation")
    ground = material("Wet asphalt", "263449", 0.235, 0.46, grain=(1.9, 0.26, 0.012))
    box("Service road", (0, 30, -0.2), (240, 168, 0.36), ground)
    tower(0, 0, 2.18, 36.4)
    for x, y, r, h in [
        (-24, 15, 1.73, 27),
        (18, 16, 1.93, 33),
        (-35, 29, 1.5, 20),
        (31, 29, 2.4, 23),
        (-14, 35, 1.45, 23),
        (52, 4, 1.3, 25),
        (-51, 4, 1.5, 18),
    ]:
        tower(x, y, r, h, False)
    a = Fabrication()
    for side in (-1, 1):
        for j in range(9):
            x = side * (5 + j * 0.55)
            z = 2.7 + j % 3 * 1.08
            a.rod((x, -50, z), (x, 36, z), 0.11 + 0.045 * (j % 3), steel, 20)
            for y in range(-48, 36, 4):
                a.rod((x, y, z), (x, y + 0.12, z), 0.145 + 0.045 * (j % 3), chrome, 18)
        for y in range(-46, 36, 6):
            for x in (4.68, 9.96):
                a.block((side * x, y, 3.8), (0.15, 0.16, 7.6), iron)
            for z in [2.4, 3.5, 4.55, 5.24, 7.6]:
                a.block((side * 7.3, y, z), (5.6, 0.15, 0.19), iron)
            a.block((side * 4.4, y, 5.3), (0.64, 0.19, 0.15), bulb)
            lamp((side * 4.25, y, 5.1), zero, 300, "ffb556", 0.4, kind="POINT")
            for x in (4.68, 9.96):
                a.block((side * x, y, 0.184), (0.55, 0.53, 0.398), steel)
                a.block((side * x, y, 0.41), (0.42, 0.42, 0.056), iron)
                if y < 30:
                    a.rod((side * x, y, 5.25), (side * x, y + 6, 7.58), 0.061, iron, 6)
                    a.block((side * x, y + 3, 7.6), (0.14, 6, 0.16), iron)
                a.rod((side * x, y, 6.45), (side * (x + (1 if x < 5 else -1)), y, 7.6), 0.065, iron)
            for k in range(9):
                x = side * (5 + 0.55 * k)
                a.block((x, y, (2.535, 3.588, 4.646)[k % 3]), (0.22, 0.38, 0.182), iron)
        for y in (-36, -24, -12, 0, 24):
            x = side * 16
            a.rod((x, y, -0.04), (x, y, 0.39), 3.98, iron, 48)
            a.rod((x, y, 0.36), (x, y, 8), 3.7, steel, 48)
            for h in (1.8, 3.52, 5.24, 6.96, 7.99):
                a.rod((x, y, h), (x, y, h + 0.055), 3.732, chrome, 48)
            a.rod((x, y, 7.95), (x, y, 8.15), 3.76, iron, 48)
            for i in range(22):

                def pt(k, z):
                    t = k * tau / 22
                    return (x + 3.6 * sin(t), y + 3.6 * cos(t), z)

                a.rod(pt(i, 8.14), pt(i, 9.21), 0.029, iron, 6)
                if i != 11:
                    for z in (8.65, 9.21):
                        a.rod(pt(i, z), pt(i + 1, z), 0.023, gold, 6)
            a.rod((x, y, 7.94), (x, y, 8.72), 0.184, steel, 16)
            a.rod((x, y, 8.72), (x, y, 8.8), 0.262, iron, 16)
            for dx in (-0.77, -0.15):
                a.rod((x + dx, y - 3.94, 0), (x + dx, y - 3.94, 9.2), 0.04, iron)
                for z in (1, 3, 5, 7, 8):
                    a.rod((x + dx, y - 3.94, z), (x + dx, y - 3.46, z), 0.037, iron, 6)
            for i in range(1, 28):
                a.rod((x - 0.77, y - 3.94, i * 0.3), (x - 0.15, y - 3.94, i * 0.3), 0.023, iron, 6)
            tube(
                [
                    (x - side * 3.48, y, 1.05),
                    (x - side * 4.29, y, 1.05),
                    (x - side * 4.55, y, 1.11),
                    (x - side * 4.68, y, 1.31),
                    (x - side * 4.68, y, 2.52),
                    (x - side * 4.74, y, 2.65),
                    (x - side * 4.9, y, 2.7),
                    (side * 8.3, y, 2.7),
                ],
                0.103,
                steel,
                name="Tank manifold",
            )
            a.block((x - side * 4.59, y, 0.49), (0.24, 0.33, 1), iron)
    for j in range(52):
        x, y = U(-94, 94), U(41, 104)
        h = U(4, 17)
        a.block((x, y, h / 2), (9, 9, h), iron)
        for i in range(6):
            a.block(
                (x + 1.32 * i - 3.4, y - 4.54, h - 1.6),
                (0.84, 0.1, 0.41),
                pick([ice, iron, bulb, iron]),
            )
        a.rod((x, y, h), (x, y, h * 1.38), 0.47, steel)
        a.block((x, y, h * 1.38), (0.11, 0.12, 0.12), red)
    for y in [10, 30]:
        for z in (10.45, 11.45, 12.45):
            a.rod((-60, y, z), (60, y, z), 0.17, steel, 16)
            for x in range(-60, 61, 6):
                a.block((x, y, z - 0.23), (0.25, 1.39, 0.14), iron)
        for x in range(-60, 61, 6):
            a.block((x, y - 0.58, 6.4), (0.185, 0.2, 12.8), iron)
            a.block((x, y - 0.58, 12.72), (0.15, 0.16, 0.17), bulb)
    for side in (-1, 1):
        for i in range(7):
            x = side * (4.15 + 0.22 * i)
            a.rod((x, -50, 0.48 + i * 0.195), (x, 0, 0.48 + i * 0.195), 0.09, steel, 12)
            a.rod((x, 0, 0.48 + i * 0.195), (x, 0, 0.06), 0.09, steel, 12)
        for y in range(-48, 0, 3):
            a.block((side * 4.6, y, 0.79), (0.12, 0.12, 1.58), iron)
            a.block((side * 3.47, y, 0.013), (0.08, 1.9, 0.012), gold)
            a.block((side * 4.1, y, 0.14), (0.48, 2.95, 0.28), iron)
            for k in range(7):
                x = 4.15 + 0.22 * k
                a.block(
                    ((x + 4.6) * side * 0.5, y, 0.346 + k * 0.195),
                    (abs(x - 4.6) + 0.25, 0.126, 0.091),
                    iron,
                )
    # Trussed service bays, each with a closed return bank at its outer end.
    for side in (-1, 1):
        for j in range(8):
            x = side * (26 + (j % 2) * 18)
            y = -20 + 13 * (j // 2)
            h = pick([8, 12, 16, 20])
            for z in range(3, h, 4):
                for i in range(3):
                    a.rod((x - 6, y, z + 0.23 * i), (x + 6, y, z + 0.23 * i), 0.094, steel, 10)
                a.block((x, y, z - 0.16), (12.3, 0.32, 0.2), iron)
                a.block((x - 3, y, z - 0.31), (0.39, 0.14, 0.12), pick([bulb, bulb, ice]))
                for k in (-6, 0, 6):
                    a.rod(
                        (x + k, y - 0.22, max(0, z - 4)), (x + k, y - 0.22, z + 0.8), 0.109, iron, 6
                    )
                    if k < 6:
                        a.rod(
                            (x + k, y - 0.22, max(0, z - 4)),
                            (x + k + 6, y - 0.22, z - 0.16),
                            0.054,
                            iron,
                            6,
                        )
            for k in (-6, 6):
                a.rod((x + k, y, 2.8), (x + k, y, h - 0.31), 0.225, steel, 16)
    a.finish("Tank farm • pipe bridges • pipe rack")
    for j in range(3):
        heights = [U(0, 2) + 2 * sin(i * 0.36 + j) + sin(i * 2.7) + 5 * j + 14 for i in range(161)]
        grid(
            "Coastal hills",
            [[(i * 3 - 240, 126 + j * 9, m * h) for i, h in enumerate(heights)] for m in (0, 1)],
            material("Blue distance", ["45566b", "606c7a", "908992"][j], emit=0.2),
            loop=False,
        )
    for j, (x, y, z, r) in enumerate(
        [(-6, -2, 9, 13), (11, 4, 13, 15), (-20, 21, 9, 21), (32, 13, 12, 18)]
    ):
        vapour(x, y, z, r, j)
    lamp((-7, -12, 28), (0, 0, 12), 4500, "92cbff", 14)
    lamp((9, 3, 33), (0, 0, 17), 11500, "ffc683", 10)


def world():
    w = scene.world
    w.use_nodes = True
    nodes = w.node_tree.nodes
    link = w.node_tree.links.new
    bg = nodes["Background"]
    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    link(tc.outputs["Normal"], sep.inputs[0])
    height = nodes.new("ShaderNodeMath")
    height.operation = "MULTIPLY_ADD"
    link(sep.outputs["Z"], height.inputs[0])
    height.inputs[1].default_value = -1.42
    height.inputs[2].default_value = 0.22
    horizon = nodes.new("ShaderNodeValToRGB")
    link(height.outputs[0], horizon.inputs[0])
    ramp = horizon.color_ramp
    for p in [0.22, 0.34, 0.65]:
        ramp.elements.new(p)
    sky = nodes.new("ShaderNodeMixRGB")
    sky.blend_type = "MULTIPLY"
    cloud = nodes.new("ShaderNodeTexNoise")
    cloud.inputs["Scale"].default_value = 6
    cloud.inputs["Detail"].default_value = 6
    scale = nodes.new("ShaderNodeVectorMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = (1, 1, 6)
    link(tc.outputs["Normal"], scale.inputs[0])
    link(scale.outputs[0], cloud.inputs[0])
    link(cloud.outputs[0], sky.inputs[2])
    link(horizon.outputs[0], sky.inputs[1])
    sky.inputs[0].default_value = 0.92
    link(sky.outputs[0], bg.inputs[0])
    sun = lamp((20, 90, 13), zero, 1, "ffaf66", 0.064, kind="SUN")
    for t, day in [(1, False), (frames(48)[0] - 1, False), (frames(48)[0], True), (6720, True)]:
        for i, e in enumerate(ramp.elements):
            rgb = (
                ["536170", "ffc687", "ffaf64", "866c6c", "454664"]
                if day
                else ["284367", "6585a2", "456589", "223c5a", "11223e"]
            )[i]
            key(e, "color", t, (*color(rgb), 1))
        key(bg.inputs[1], "default_value", t, 2.35 if day else 1.16)
        key(sun.data, "energy", t, 5.7 if day else 0.28)
    disc = material("Sunrise", "ffcf79", emit=32)
    sun = oval("Sun", (35, 157, 31), (3.25,) * 3, disc)
    for f, z in [
        (1, 19),
        (frames(48)[0], 22.5),
        (frames(51)[0], 26.6),
        (frames(54)[0], 29.4),
        (6720, 34.8),
    ]:
        key(sun, "location", f, (35, 157, z))
    sun.visible_shadow = False
    for f, value in [(1, True), (frames(48)[0], False)]:
        key(sun, "hide_render", f, value)
