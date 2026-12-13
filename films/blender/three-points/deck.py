"""The last conversation on the waterside observation gallery."""

from stage import *
from cast import Actor

origin = (0, -50, 17.4)


def build(take):
    layer("06  /  Quayside gallery • first light")
    root = obj("South gallery")
    for f, p in [(1, (0, -50, -65)), (frames(54)[0] - 1, (0, -50, -65)), (frames(54)[0], origin)]:
        key(root, "location", f, p)
    a = Fabrication()
    for y in (0.63, -5):
        for x in range(-8, 9, 2):
            a.block((x, y, 0.54), (0.061, 0.061, 1.08), iron)
            a.block((x, y, 0.043), (0.169, 0.171, 0.086), steel)
            for dx in (-0.06, 0.06):
                a.rod((x + dx, y, 0.082), (x + dx, y, 0.11), 0.014, iron, 6)
            if y > 0:
                a.block((x, -2.185, -0.24), (0.2, 5.69, 0.2), iron)
            if x % 4 == 0:
                a.block((x, y, -8.7), (0.26, 0.26, 17.4), iron)
                a.block((x, y, -17.29), (0.74, 0.74, 0.38), steel)
                if x < 8:
                    for z in range(-16, 0, 4):
                        a.rod((x, y, z), (x + 4, y, z + 3.68), 0.086, iron)
        a.block((0, y, 0.093), (16, 0.025, 0.166), gold)
        a.block((0, y, -0.138), (16, 0.17, 0.22), iron)
        for z in (0.557, 1.082):
            a.rod((-8, y, z), (8, y, z), 0.03, gold, 24)
            for x in range(-8, 9, 2):
                a.rod((x - 0.049, y, z), (x + 0.049, y, z), 0.034, gold, 20)
    for x in (-8, 8):
        for z in (0.557, 1.082):
            a.rod((x, 0.63, z), (x, -5, z), 0.03, gold, 20)
        a.block((x, -2.185, 0.06), (0.02, 5.63, 0.12), gold)
        for y in (-1.247, -3.123):
            a.block((x, y, 0.54), (0.061, 0.061, 1.08), iron)
    for i in range(198):
        a.block((0, 0.63 - i * 0.0285, -0.043), (16, 0.008, 0.072), steel)
    for i in range(81):
        a.block((-8 + i * 0.20, -2.17, -0.045), (0.012, 5.62, 0.08), iron)
    a.finish("Grating • girder • kick plate • rails", root)
    # The walk is on the other side of the process road. They both face north.
    layer("07  /  Elena and Tom • sunrise")
    for female, side in [(True, 1), (False, -1)]:
        carrier = obj("Elena • deck" if female else "Tom • deck", None, zero, root)
        carrier.rotation_euler.z = pi
        h = 1.575 if female else 1.675
        actor = Actor(female, (side * 0.60, 0, h))
        actor.body.parent = carrier
        actor.gear.name = "Deck PPE • " + ("Elena" if female else "Tom")
        for sign in (-1, 1):
            # Extend the sleeves to the hip for the final pullback.
            x = sign * (222 if female else 251)
            lathe(
                "Cuff",
                [
                    (z, r, r, x, dy)
                    for z, r, dy in [
                        (-731, 41, -177),
                        (-710, 46, -168),
                        (-697, 43, -166),
                        (-690, 58, -163),
                        (-599, 61, -122),
                        (-533, 59, -82),
                        (-517, 51, -70),
                    ]
                ],
                navy,
                actor.body,
                36,
                1,
            )
            oval("Glove", (x, -185, -772), (43, 59, 86), iron, actor.body)
            lathe(
                "Coverall",
                [
                    (z - h * 1000, r, r * 1.15, sign * 94, 0)
                    for z, r in [
                        (88, 75),
                        (156, 78),
                        (411, 87),
                        (492, 98),
                        (600, 90),
                        (865, 103),
                        (h * 1000 - 610, 104),
                    ]
                ],
                navy,
                actor.body,
                32,
                1,
            )
            oval("Boot", (sign * 94, -41, 77 - h * 1000), (98, 162, 75), black, actor.body)
        # Angles are relative to the deck. Both turn toward the eastern skyline.
        poses = (
            {
                54: (-65, -6, -10, 0),
                55: (-75, -5, 59, 0),
                56: (-16, -5, 6, 0),
                57: (-12, -5, -51, 3),
                58: (-62, -3, 52, -2),
            }
            if female
            else {
                54: (78, 4, -23, -4),
                55: (55, 0, -56, -3),
                56: (-1, -3, -5, -2),
                57: (-6, -5, 15, 2),
                58: (9, -3, -15, -2),
            }
        )
        for i, pose in poses.items():
            actor.act(i, *pose, helmet=True)
    lamp((1, 1.04, 2.38), (0, 0, 1.49), 58, "ffd099", 1.14, root)
    lamp((-2.5, -1.42, 3.54), (0, 0, 1.46), 44, "94d0fc", 2.4, root)
    take(54, (-0.11, -2.35, 1.59), (0.08, -2.18, 1.62), (0, 0, 1.57), 42, 11, origin)
    take(55, (0.21, 0.46, 1.621), (0.25, 0.33, 1.6), (-0.58, 0.017, 1.565), 41, 4.8, origin)
    take(
        56,
        (-0.15, -1.87, 1.5),
        (-0.12, -2.19, 1.48),
        (0.013, 0, 1.72),
        24,
        36,
        origin,
        (0.016, 0, 0.091),
    )
    take(
        57,
        (-0.158, -0.74, 1.61),
        (-0.394, -0.885, 1.612),
        (-0.526, 0.058, 1.57),
        43,
        8,
        origin,
        (-0.027, 0.008, 0.02),
    )
    take(
        58,
        (-0.108, -2.41, 1.51),
        (-0.19, -3.54, 1.65),
        (0.046, 0, 1.693),
        34,
        36,
        origin,
        (-0.044, 0, 0.165),
    )

    # Camera-only solar aureole behind the plant. Keep the existing daylight rig.
    m = material("Sunrise • marine haze", "ff982d")
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    co = n.new("ShaderNodeTexCoord")
    length = n.new("ShaderNodeVectorMath")
    length.operation = "LENGTH"
    link(co.outputs["Object"], length.inputs[0])
    haze = n.new("ShaderNodeValToRGB")
    ramp = haze.color_ramp
    ramp.elements[0].color = (1, 0.94, 0.68, 1)
    ramp.elements[1].color = (0, 0, 0, 1)
    for x, c in [
        (0.06, (1, 0.81, 0.39, 1)),
        (0.082, (1, 0.46, 0.033, 1)),
        (0.135, (0.48, 0.13, 0.009, 1)),
        (0.28, (0.162, 0.045, 0.009, 1)),
        (0.57, (0.028, 0.005, 0.001, 1)),
    ]:
        ramp.elements.new(x).color = c
    ramp.interpolation = "B_SPLINE"
    link(length.outputs["Value"], haze.inputs["Fac"])
    emit = n.new("ShaderNodeEmission")
    emit.inputs[1].default_value = 7
    link(haze.outputs["Color"], emit.inputs[0])
    add = n.new("ShaderNodeAddShader")
    link(n.new("ShaderNodeBsdfTransparent").outputs[0], add.inputs[0])
    link(emit.outputs[0], add.inputs[1])
    link(add.outputs[0], n["Material Output"].inputs["Surface"])
    o = mesh(
        "East sky • light scatter",
        [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)],
        [(0, 1, 2, 3)],
        m,
    )
    o.scale = (58, 1, 58)
    o.visible_shadow = False
    o.visible_diffuse = False
    o.visible_glossy = False
    m.cycles.emission_sampling = "NONE"
    for f, hidden in [(1, True), (frames(54)[0], False)]:
        key(o, "hide_render", f, hidden)
    for f, z in [(frames(54)[0], 29.4), (6720, 34.8)]:
        key(o, "location", f, (34, 151, 19 + (z - 19) * 0.971))
    # Continue the shoreline around the west of the site in the reverse angle.
    for j in range(3):
        h = [U(0, 1.4) + 2 * sin(i * 0.36 + j) + sin(i * 2.7) + 5 * j + 14 for i in range(260)]
        grid(
            "West hills",
            [
                [(-231 - j * 5, 150 - 3 * i, m * height) for i, height in enumerate(h)]
                for m in (-1, 1)
            ],
            material("West • mist", ["45566b", "606c7a", "908992"][j], emit=0.2),
            loop=False,
        )
