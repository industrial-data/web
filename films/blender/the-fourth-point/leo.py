"""Film III's only new cast member, built from the series' CC0 male base."""

from stage import *
from plan import *
import cast
import numpy as np


def curls(head, bvh, female, brown, fleck):
    # Short, tapered curls planted on the actual head, with a fade over the ears.
    dark = material("Leo • curls", "1e1210", 0.64)
    highlight = material("Auburn edges", "3b2018", 0.56)
    center = V((0, -8, 24))

    def scalp(a, u):
        edge = (
            0.27
            - 0.47 * cast.limit((abs(a) - 0.67) / 0.66)
            - 0.51 * cast.limit((abs(a) - 1.81) / 0.58)
        )
        t = edge + (pi / 2 - edge) * u
        normal = V((cos(t) * sin(a), -cos(t) * cos(a), sin(t)))
        p = bvh.ray_cast(center, normal, 155)[0]
        if p is None:
            p = center + normal * 86
        return p, normal

    rows = []
    for j in range(25):
        row = []
        for i in range(96):
            pt, n = scalp(tau * i / 96 - pi, j / 24)
            row.append(pt + n * (-1 + min(j, 4) * 1.25))
        rows.append(row)
    grid("Fitted undercoat", rows, dark, head, sub=1)
    groups = [[], []]
    for i in range(3600):
        a = U(-pi, pi)
        u = 1 - sqrt(U(0, 1))
        p, n = scalp(a, u)
        tu = n.orthogonal().normalized()
        tv = n.cross(tu)
        radius = U(2.1, 5.3) * min(1, 0.34 + u * 5)
        height = U(8, 21) * min(1, 0.24 + u * 3.4)
        phase = U(0, tau)
        groups[int(U(0, 1) < 0.114)].append(
            [
                (
                    *(
                        p
                        + n * (height * j / 18 - 0.6)
                        + radius * (cos(phase + j * 0.76) * tu + sin(phase + j * 0.76) * tv)
                    ),
                    min(1, (19 - j) / 4),
                )
                for j in range(19)
            ]
        )
    for lines, m in zip(groups, (dark, highlight)):
        strands("Coils", lines, 0.88, m, head, 1)


def build(take):
    layer("10  /  Leo Grant • incoming engineer")
    origin = (0, -325, 0)
    root = obj("Operations • east station", None, origin)
    cast.groom = curls
    actor = cast.Actor(False, (0, 0, 1.634))
    actor.body.name = "Leo Grant • breathing"
    actor.body.parent = root
    actor.voice = np.load(HERE / "assets/speech.npz")["L"]
    face = next(o for o in actor.face.children if o.type == "MESH" and o.data.shape_keys)
    face.name = "Leo Grant"
    tone = face.data.color_attributes["Skin tone"]
    for i, v in enumerate(face.data.vertices):
        x, y, z = v.co
        w = cast.limit((-y - 43) / 28)
        cheek = cast.gauss((abs(x) - 39) / 24) * cast.gauss((z + 34) / 23)
        nose = cast.gauss(x / 15) * cast.gauss((z + 26) / 17)
        jaw = cast.gauss((z + 85) / 28)
        delta = V(
            (
                x * w * (0.047 * cheek - 0.106 * jaw + 0.17 * nose),
                w * (3 * nose - 3.1 * cheek),
                w * jaw * cast.limit((-z - 67) / 33) * 5,
            )
        )
        for b in face.data.shape_keys.key_blocks:
            b.data[i].co += delta
        v.co += delta
        shade = 1 - 0.33 * cast.gauss((abs(x) - 30) / 17) * cast.gauss(z / 11)
        tone.data[i].color = (0.32 * shade, 0.172 * shade, 0.108 * shade, 1)
    for o in list(actor.face.children):
        if o.name.startswith(("Beard", "Expression lines")):
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(actor.gear.children):
        if o.name.startswith(
            (
                "Eye protection",
                "Temple arm",
                "Lens surround",
                "Side shield",
                "Bridge",
                "Inner nose",
                "Nose pad",
                "Conduit",
            )
        ):
            o.parent = actor.face
    teal = material("Leo • petrol twill", "164b52", 0.67, grain=(1.9, 0.18, 0.43))
    for o in actor.body.children:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] == navy:
            o.data.materials[0] = teal
    box("Ceiling", (0, 0.1, 3), (10, 8, 0.1), iron, root)
    for k in range(-10, 11):
        x = k * 0.47
        box("Window mullion", (x, 1.83, 1.5), (0.049, 0.084, 3), iron, root, 0.006)
        box("Window rail", (0, 1.84, 1.1), (10, 0.065, 0.044), gold, root) if k == 0 else None
        for j in range(5):
            box(
                "Works",
                (x, 3.8 + j * 0.42, 1.4),
                (0.106, 0.09, 4),
                pick([iron, steel, black]),
                root,
            )
            box(
                "Quay lamp",
                (x, 3.73 + j * 0.42, U(0.84, 2.1)),
                (0.08, 0.02, 0.14),
                pick([bulb, ice]),
                root,
                0.005,
            )
    for side in (-1, 1):
        for j in range(9):
            box(
                "Louvre",
                (side * 1.76, 0.94, 0.61 + j * 0.218),
                (0.83, 0.065, 0.18),
                iron,
                root,
                0.01,
            )
            box(
                "Practical",
                (side * 1.76, 0.903, 0.61 + j * 0.218),
                (0.26, 0.008, 0.024),
                bulb if j % 3 == 0 else black,
                root,
            )
    lamp((-0.84, -1.11, 1.89), (0, 0, 1.55), 31, "a1deff", 0.81, root)
    lamp((0.96, -1, 1.63), (0, 0, 1.53), 11, "86d8ff", 0.67, root)
    lamp((-0.86, 0.32, 2), (0, 0, 1.54), 49, "ffb15e", 0.38, root)
    lamp((0.91, 0.54, 1.81), (0, 0, 1.52), 45, "ffa65a", 0.42, root)
    for i in UNITS["leo"]:
        archive = i in (1, 2, 66, 88, 90)
        side = 1 if archive or i in (30, 53, 75) else -1
        yaw = side * (17 if archive else 12)
        actor.act(
            i,
            yaw,
            12 if i in (1, 66) else 4,
            side * (15 if i in (2, 47, 53, 90) else -11),
            -9 if i in (1, 66) else -3,
        )
        for t in span(i):
            key(actor.keys[2], "value", t, 0.32 if i in (2, 90) else 0.045)
        x = side * ([0.46, 0.11, 0.32, 0.56][i % 4])
        z = 1.644 + 0.021 * (i % 3)
        dist = 1.22 if i in (1, 88) else 0.92
        take(
            i,
            (x, -dist, z),
            (x - 0.164 * side, -dist + 0.11, z - 0.04),
            (-0.097 if i in (2, 75) else 0.051 * side, -0.088, 1.589),
            44 if i in (1, 88) else 53,
            4,
            origin,
            focus=(0.015 * side, -0.095, 1.614),
        )
