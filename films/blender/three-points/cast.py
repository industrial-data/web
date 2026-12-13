"""Marín and Ellis. Facial geometry is in millimetres, relative to the eyes."""

from stage import *
import numpy as np
from mathutils.bvhtree import BVHTree

assets = ROOT / "assets"


def limit(x):
    return max(0, min(1, x))


def gauss(x):
    return exp(-x * x)


def shape(o, name, v, fn):
    sk = o.shape_key_add(name=name)
    for k, (x, y, z) in enumerate(v):
        sk.data[k].co = fn(x, y, z)
    return sk


def face(sex, head):
    data = json.loads((SRC / (sex + ".json")).read_text())
    e, h, d = data["joints"]["joint-l-eye"]
    a = np.load(assets / (sex + ".npz"))
    used, remap = np.unique(a["quads"].flatten(), return_inverse=True)
    pts = [
        (x * 105, (d - y) * 105 - 86, (z - h) * 105)
        for x, z, y in (data["vertices"][i] for i in used)
    ]

    # The source mesh includes the tops of the shoulders. Tuck them under the jacket
    # so a head turn cannot pull them through the collar.
    def tuck(x, y, z):
        scale = min(1, 51 / max(1, hypot(x, y)))
        s = 1 - limit((-z - 108) / 22) * (1 - scale)
        return x * s, y * s, z

    def mature(x, y, z):
        # Slightly heavier supraorbital ridge, cheek hollow, lower lid and jowl.
        if sex == "female":
            return x, y, z
        u = abs(x)
        front = limit((-y - 59) / 28)
        brow = gauss((u - 30) / 21) * gauss((z - 16) / 8)
        lid = gauss((u - 30) / 18) * gauss((z + 11) / 5)
        hollow = gauss((u - 44) / 17) * gauss((z + 49) / 20)
        jowl = gauss((u - 42) / 18) * gauss((z + 83) / 21)
        return (
            x * (1 + 0.072 * jowl),
            y + front * (2.2 * hollow - 2.8 * brow - 1.6 * lid),
            z - front * (2.1 * jowl + 1.4 * lid),
        )

    pts = [mature(*tuck(*p)) for p in pts]
    quads = remap.reshape((-1, 4)).tolist()
    female = sex == "female"
    skin = material(
        sex + " • warm skin",
        "cd8767",
        0.51,
        grain=(1.87, 0.35, 0.19),
        image=assets / (sex + ".jpg"),
    )
    bs = skin.node_tree.nodes["Principled BSDF"]
    bs.inputs["Specular IOR Level"].default_value = 0.31
    bs.inputs["Subsurface Weight"].default_value = 0.048
    bs.inputs["Subsurface Scale"].default_value = 0.003
    o = mesh(
        "Elena Marín" if female else "Tom Ellis",
        pts,
        quads,
        skin,
        head,
        smooth=True,
        sub=2,
        uv=a["uv"].reshape((-1, 2)),
    )
    # Epidermal colour, shadow around the orbits and a short beard under Tom's whiskers.
    tree = skin.node_tree
    tone = o.data.color_attributes.new(name="Skin tone", type="FLOAT_COLOR", domain="POINT")
    for k, (x, y, z) in enumerate(pts):
        eye = gauss((abs(x) - 30) / 17) * gauss((z - 2) / 11) * limit((-y - 60) / 30)
        stubble = (
            0
            if female
            else limit((-z - 83 + abs(x) * 0.94) / 12)
            * limit((-y - 26) / 22)
            * limit((z + 125) / 22)
        )
        shade = (1 - 0.50 * eye) * (1 - 0.68 * stubble)
        rgb = (0.51, 0.34, 0.23) if female else (0.49, 0.32, 0.24)
        if not female:
            bag = gauss((abs(x) - 32) / 17) * gauss((z + 12) / 4)
            fold = gauss((abs(x) - 20 + 0.37 * (z + 50)) / 3) * gauss((z + 60) / 21)
            shade *= 1 - limit((-y - 55) / 30) * (0.19 * bag + 0.18 * fold)
        tone.data[k].color = (*[c * shade for c in rgb], 1)
    att = tree.nodes.new("ShaderNodeVertexColor")
    att.layer_name = "Skin tone"
    mult = tree.nodes.new("ShaderNodeMixRGB")
    mult.blend_type = "MULTIPLY"
    mult.inputs[0].default_value = 1
    tree.links.new(att.outputs[0], mult.inputs[2])
    tree.links.new(bs.inputs["Base Color"].links[0].from_socket, mult.inputs[1])
    tree.links.new(mult.outputs[0], bs.inputs["Base Color"])
    o.shape_key_add(name="Rest")
    # Split the upper and lower vermilion by mesh connectivity. A horizontal
    # plane alone would pull the upper lip down around the cupid's bow.
    from collections import deque

    adj = [set() for _ in pts]
    for q in quads:
        for i, j in zip(q, q[1:] + q[:1]):
            adj[i].add(j)
            adj[j].add(i)

    def distance(indices):
        d = {int(np.searchsorted(used, i)): 0 for i in indices}
        queue = deque(d)
        while queue:
            i = queue.popleft()
            if d[i] > 24:
                continue
            for j in adj[i]:
                if j not in d:
                    d[j] = d[i] + 1
                    queue.append(j)
        return [d.get(k, 30) for k in range(len(pts))]

    top = distance([455, 466, 467, 468, 474, 509, 537, 554])
    bottom = distance([492, 493, 494, 495, 496, 513, 540, 557])
    mouth_z = -63.6 if female else -75.2
    lower = {}
    for i, (x, y, z) in enumerate(pts):
        system = limit((top[i] - bottom[i] + 1) / 2)
        r = limit((28 - abs(x)) / 9) * limit((14 - abs(z - mouth_z)) / 6)
        lower[x, y, z] = system * r + (1 - r) * limit((mouth_z - z + 8) / 16)

    def jaw(x, y, z):
        w = limit((-y - 57) / 37) * limit((42 - abs(x)) / 25)
        w *= lower[x, y, z] * limit((z + 151) / 44)
        return x, y + 1.2 * w, z - 5.9 * w

    def blink(x, y, z):
        w = (
            limit((-y - 89) / 10)
            * limit((17 - abs(abs(x) - e * 105)) / 6)
            * limit((13 - abs(z)) / 7)
        )
        return x, y - w * 1.35, z + w * (-1.65 - z)

    def smile(x, y, z):
        w = limit((-y - 70) / 20) * gauss((abs(x) - 23) / 14) * gauss((z - mouth_z) / 17)
        return x + copysign(w * 2, x), y + w * 2.7, z + w * 4.8

    tooth = material("Enamel • incisors", "cdb9a2", 0.45, emit=0.12)
    for i in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):
        x = i * 6.6
        y = (-109 if female else -104) + 0.022 * x * x
        box(
            "Upper teeth",
            (x, y, mouth_z + 1.6),
            (6.58, 3.8, 7.8),
            tooth,
            head,
            1.1,
            (0, 0, 0.03 * x),
        )
    mouth = shape(o, "Jaw • speech", pts, jaw)
    lids = shape(o, "Eyelids", pts, blink)
    happy = shape(o, "Smile", pts, smile)
    bvh = BVHTree.FromPolygons(pts, quads)

    def surface(x, z):
        pt = bvh.ray_cast(V((x, -180, z)), V((0, 1, 0)), 230)[0]
        return pt.y if pt else 0

    if female:
        oval(
            "Beauty mark",
            (-32, surface(-32, -32), -32),
            (1.4, 1, 1.3),
            material("Mole", "523126"),
            head,
            12,
        )
    if not female:
        crease = material("Tom • expression lines", "765345", 0.7)
        folds = []
        for i in range(3):
            line = []
            for j in range(41):
                u = j / 20 - 1
                x = u * (36 - i * 4)
                z = 29 + 6.6 * i + 1.95 * cos(u * pi) + 0.48 * cos(u * 9 + i)
                line.append((x, surface(x, z) - 0.028, z, 0.02 + (0.81 - 0.2 * i) * (1 - u * u)))
            folds.append(line)
        for side in (-1, 1):
            for i in range(4):
                line = []
                for j in range(19):
                    u = j / 18
                    x = side * (44 + 14 * u)
                    z = -2.2 - (i - 1) * 1.5 + (3.8 - 3.1 * i) * u + sin(pi * u)
                    line.append((x, surface(x, z) - 0.08, z, 0.06 + sin(pi * u) * 0.85))
                folds.append(line)
            for i in range(2):
                line = []
                for j in range(23):
                    u = j / 22
                    x = side * (17 + 30 * u)
                    z = -7 - 4 * i - 5.3 * sin(pi * u) + u * 2
                    line.append((x, surface(x, z) - 0.09, z, 0.03 + 0.72 * sin(pi * u)))
                folds.append(line)
        strands("Expression lines", folds, 0.19, crease, head, 0)
    brown = material(
        "Hair • espresso" if female else "Hair • graphite", "201815" if female else "434244", 0.57
    )
    fleck = material("Strand • highlight", "48332b" if female else "a4a8ab", 0.55)
    if not female:
        gray = material("Salt & pepper", "d6d3cd", 0.58)
        whiskers = [[], [], []]
        for j in range(16500):
            x = U(-69, 69)
            z = U(-117, -14)
            if z > -94 + 1.04 * abs(x) + U(-7, 7) and not (
                -73 < z < -57 and abs(x) < 29 and z < -57 - abs(x) * 0.23
            ):
                continue
            if (x / 25) ** 2 + ((z + 75) / 8) ** 2 < 1:
                continue
            y = surface(x, z)
            if y > -46 or z < -111:
                continue
            t = U(1.2, 4.7)
            whiskers[pick([0, 1, 1, 1, 2, 2] if z < -80 else [0, 0, 0, 1, 1, 2])].append(
                [
                    (x, y + 0.6, z),
                    (x + U(-0.9, 0.9), y - t * 0.45, z - t * 0.43),
                    (x + U(-1.5, 1.5), y - t * 0.6, z - t, 0.08),
                ]
            )
        for group, m in zip(whiskers, [brown, fleck, gray]):
            strands("Beard • stubble", group, 0.24, m, head, 0)
    sclera = material("Sclera", "aa9883", 0.245)
    pupil = material("Pupil", "0d0908", 0.15)
    iris = material(
        "Iris • umber" if female else "Iris • hazel",
        "59321e" if female else "645842",
        0.18,
        grain=(1, 0.1, 0.02),
    )
    eyes = []
    for side in (-1, 1):
        cx = side * e * 105
        eye = obj("Gaze", None, (cx, -86, 0), head)
        eyes.append(eye)
        oval("Sclera", zero, (16.1, 16.9, 16.6), sclera, eye, 48)
        oval("Limbus", zero, (6.25, 17.13, 6.25), pupil, eye, 40)
        oval("Iris", (0, -16, 0), (5.85, 1.52, 5.85), iris, eye, 40)
        oval("Pupil", (0, -16.94, 0), (2.93, 0.84, 2.9), pupil, eye, 32)
        lines = []
        for i in range(365):
            u = U(0, 1)
            x = (13 + 40 * u) * side
            z = 12 + 6 * sin(3 * u) - 1.9 * u + U(-3.15, 3.15) * (1 - 0.62 * u)
            l = U(3, 6)
            line = []
            for j in (0, 0.5, 1):
                X = x + side * l * j * (0.42 + 0.59 * u)
                Z = z + j * l * (0.9 - u * 1.45)
                line.append((X, surface(X, Z) - 0.51 - U(0, 0.35), Z, 1 - 0.85 * j))
            lines.append(line)
        strands("Brow", lines, 0.32 if female else 0.37, brown, head, 0)
    groom(head, bvh, female, brown, fleck)
    return eyes, (mouth, lids, happy)


def groom(head, bvh, female, brown, fleck):
    # Hairline follows the actual skull surface. Comb individual locks away from the face.
    def scalp(a, t, lift):
        start = V((0, -8, 24))
        direction = V((cos(t) * sin(a), -cos(t) * cos(a), sin(t)))
        hit = bvh.ray_cast(start, direction, 156)[0]
        pt = hit if hit is not None else start + direction * 88
        # The ray occasionally hits the outer ear. Continue the scalp surface
        # beneath its rim so the cap and short hairs cannot form spikes.
        if abs(pt.x) > 55 and pt.z < 25:
            ymid = -12 if female else 3
            fall = limit((23 - pt.z) / 14) * limit((50 - abs(pt.y - ymid)) / 22)
            width = (
                (74 if female else 76) - 0.0028 * (pt.y - ymid) ** 2 - 0.003 * min(pt.z - 3, 0) ** 2
            )
            pt.x = copysign(abs(pt.x) * (1 - fall) + min(width, abs(pt.x)) * fall, pt.x)
            lift *= 1 - 0.56 * fall
        return pt + direction * lift

    # A tapered hairline that follows the temples. The vertex roots start
    # inside the scalp. No comb paths sweep across the forehead or the ears.
    def hairline(a):
        u = abs(a)
        smooth = lambda x: limit(x) ** 2 * (3 - 2 * limit(x))
        centre = 0.385 if female else 0.482
        peak = (0.038 if female else 0.117) * gauss((u - 0.59) / 0.32)
        # Match the projected helix on the left and right of each head. Angles
        # are measured about a centre 24 mm above eye level, 8 mm forward.
        front, back, rim = (1.34, 1.74, -0.249) if female else (1.48, 1.875, -0.169)
        temple = (0.362 if female else 0.408) + peak
        descent = smooth((u - 0.64) / (0.62 if female else 0.69))
        over = rim - 0.088 * ((u - (front + back) * 0.5) / ((back - front) * 0.5)) ** 2
        edge = (1 - descent) * temple + descent * min(rim, max(rim - 0.124, over))
        edge -= (0.456 if female else 0.448) * smooth((u - back + 0.018) / 0.275)
        return edge + 0.009 * sin(11 * a) + 0.005 * sin(21 * a)

    # Keep sideburns in front of the ears. A fine root fringe straddles the
    # fitted undercoat, which fades below the skin at its boundary.
    n = 144
    rows = []
    for j in range(34):
        row = []
        for k in range(n):
            a = k * tau / n - pi
            t = hairline(a) + (pi / 2 - hairline(a)) * j / 33
            row.append(scalp(a, t, (-2.2, 0.2, 1.3)[min(j, 2)]))
        rows.append(row)
    grid("Hairline • fitted cap", rows, brown, head, sub=1)
    salt = material("Silver • sideburns", "ced0cb", 0.58) if not female else fleck
    ash = material("Ash • lowlights", "73777b", 0.54) if not female else brown
    groups = [[], [], [], []]
    comb = random.Random(384 + int(female)).uniform

    def addlock(line, side):
        w = comb(0, 1)
        if female:
            slot = 0 if w < 0.89 else 1
        else:
            slot = (
                2
                if w < 0.13 + 0.19 * side
                else 1
                if w < 0.48 + 0.18 * side
                else 3
                if w < 0.88
                else 0
            )
        groups[slot].append(line)

    for i in range(9400 if not female else 7400):
        a = comb(-pi, pi)
        edge = hairline(a)
        root = comb(-0.017, 0.09) if i < 3550 else comb(0.025, 1.0) * (0.5 * pi - edge)
        t = edge + root
        side = limit((abs(a) - 0.61) / 0.72)
        peak = comb(4.5, 10.5) if female else comb(6, 15) * (1 - 0.39 * side)
        if root < 0.0:
            peak *= 0.62
        sweep = comb(0.12, 0.32)
        # Comb towards the nape in Cartesian space, with a part above the left temple.
        start = V((cos(t) * sin(a), -cos(t) * cos(a), sin(t)))
        length = comb(0.35, 0.91) if not female else comb(0.65, 1.23)
        q = (0.18 if female else 0.55) * limit(1.37 - abs(a)) * max(0, 1 - t * 0.37)
        line = []
        for k in range(11):
            u = k / 10
            angle = u * length
            drift = V(
                (
                    q + 0.038 * sin(6 * u + a * 4),
                    1.0,
                    0.66 * max(cos(a), 0) - 0.55 * max(-cos(a), 0),
                )
            )
            d = (start + angle * drift).normalized()
            b = atan2(d.x, -d.y)
            tilt = asin(d.z)
            if abs(a) < 1.9:
                tilt = max(tilt, hairline(b) - 0.036 + u * 0.06)
            lift = -1.35 + (peak + 2) * sin(pi * u) ** 0.66 + u * 1.6
            pt = scalp(b, tilt, lift)
            line.append((*pt, 0.13 + 0.87 * sin(pi * u) ** 0.53))
        addlock(line, side)
    for j in range(1700):
        a = comb(-1.43, 1.43)
        start = hairline(a) + comb(-0.045, 0.021)
        line = []
        sweep = comb(-0.04, 0.11)
        reach = comb(0.09, 0.27)
        for k in range(6):
            u = k / 5
            pt = scalp(a + sweep * u, start + reach * u, -1 + 4 * sin(2.35 * u))
            line.append((*pt, 0.75 * (1 - u) + 0.06))
        addlock(line, limit(abs(a) - 0.4))
    for group, mat in zip(groups, [brown, fleck, salt, ash]):
        if group:
            strands("Swept crown", group, 0.31 if not female else 0.39, mat, head, 0)
    # Fill the triangle in front of the ear with short overlapping, tapered
    # hairs. Each strand is planted on the mesh, just in front of the helix.
    taper = [[], [], []]
    for side in (-1, 1):
        for i in range(1850 if not female else 720):
            u = comb(0, 1)
            y0 = (-39 if female else -36) + u * (14 if female else 22)
            z0 = comb(-5 if female else -33, 22)
            end = comb(-19, -8) if female else comb(-39, -29) - 9 * (1 - u)
            drop = min(comb(8, 23), max(3, z0 - end))
            line = []
            lift = comb(0.4, 2.4)
            for k in range(8):
                t = k / 7
                z = z0 - t * drop
                y = y0 + (0.8 + 1.6 * u) * sin(t * pi) - max(0, 8 - z) * 0.114
                if female:
                    y -= 0.5
                q = bvh.ray_cast(V((side * 140, y, z)), V((-side, 0, 0)), 110)[0]
                if q is None:
                    continue
                q.x += side * (-0.55 + (lift + 0.55) * sin(t * 2.7))
                line.append((*q, (0.06 + sin(pi * t) ** 0.6) * (0.56 if female else 0.94)))
            if len(line) > 1:
                k = comb(0, 1)
                taper[0 if k < 0.48 else 1 if k < 0.65 else 2].append(line)
    for g, m in zip(taper, [ash, salt, brown]):
        strands("Temple taper", g, 0.254, m, head, 0)
    if not female:
        stubble = [[], [], []]
        for side in (-1, 1):
            for i in range(1600):
                z = comb(-67, -19)
                y = comb(-56, -16)
                if z > -0.83 * (-y - 29) - 16 + comb(-4, 4) or y > min(
                    -19, 0.62 * (z + 37) - 21
                ) + comb(-5, 5):
                    continue
                q = bvh.ray_cast(V((140 * side, y, z)), V((-side, 0, 0)), 110)[0]
                if q is None:
                    continue
                n = comb(1, 4.7)
                stubble[int(comb(0, 3))].append(
                    [
                        (q.x - side * 0.4, y, z),
                        (q.x + side * 0.9, y - 0.43 * n, z - 0.33 * n),
                        (q.x + side * 1.35, y - 0.74 * n, z - 0.91 * n, 0.06),
                    ]
                )
        for g, m in zip(stubble, [brown, ash, fleck]):
            strands("Faded sideburn", g, 0.24, m, head, 0)
    if female:
        oval("Knot", (0, 86, -49), (49, 47, 51), brown, head)
        oval("Tie", (0, 95, -78), (32, 34, 11), black, head)
        lines = []
        for j in range(680):
            x, y = U(-29, 29), U(-19, 19)
            lines.append(
                [
                    (
                        x * (1 + 0.25 * sin(k * 0.6)) + sin(k * 0.54 + x) * 4,
                        93 + y + 26 * sin(0.29 * k),
                        -54 - k * 14,
                        1 - 0.00034 * k**3,
                    )
                    for k in range(14)
                ]
            )
        strands("Ponytail", lines, 0.94, brown, head, 0)
        lines = []
        for j in range(54):
            a = pick([-1, 1])
            x, y, z = scalp(a * U(0.85, 1.15), 0.41, 6)
            lines.append(
                [
                    (
                        x + a * (8 * sin(k * 0.27) + 0.76 * k) + sin(k * 0.59 + j) * 2,
                        y + 4.4 * k + sin(k * 0.72 + j) * 2,
                        z - k * 6.6,
                        0.9 - 0.044 * k,
                    )
                    for k in range(19)
                ]
            )
        strands("Flyaway hair", lines, 0.19, brown, head, 0)


def equipment(head):
    shell = lathe(
        "Hard hat • ABS",
        [
            (z, a, b, 0, y)
            for z, a, b, y in [
                (37, 98, 133, -17),
                (38, 102, 143, -19),
                (41, 104, 144, -20),
                (45, 102, 143, -20),
                (48, 99, 124, -9),
                (55, 98, 122, -9),
                (60, 101, 123, -9),
                (65, 98, 122, -9),
                (84, 95, 115, -7),
                (110, 87, 97, -6),
                (133, 68, 76, -4),
                (141, 40, 47, -2),
                (144, 1, 1, 0),
            ]
        ],
        white,
        head,
        64,
        1,
    )
    for x in (-34, 0, 34):
        oval("Helmet ridge", (x, -9, 109 - abs(x) * 0.28), (9, 89, 40), white, head)
    # Sealed profile with two ear cups, pivot pins and helmet-slot carriers.
    cup = material("Earmuff • amber shell", "ed7b19", 0.36, 0.18)
    cushion = material("Hearing protection • foam", "151b20", 0.62)
    for k in (-1, 1):
        box("Helmet attachment", (k * 99, 1, 53), (13, 42, 20), iron, head, 4)
        box("Slot adapter", (k * 105, 1, 46), (12, 32, 28), black, head, 4)
        oval("Ear cushion", (k * 87, -4, -16), (13, 42, 54), cushion, head, 36)
        oval("Sealing ring", (k * 97, -4, -16), (15, 42, 54), black, head, 36)
        oval("Earmuff shell", (k * 107, -4, -16), (16, 38, 49), cup, head, 40)
        oval("Ear cup insert", (k * 118, -4, -16), (8, 28, 37), iron, head, 36)
        for side in (-1, 1):
            tube(
                [
                    (k * 108, side * 9, 55),
                    (k * 118, side * 15, 39),
                    (k * 124, side * 23 - 4, 17),
                    (k * 118, side * 24 - 4, -12),
                ],
                2.3,
                chrome,
                head,
                "Ear cup yoke",
            )
            oval("Pivot", (k * 118, side * 24 - 4, -12), (5, 7, 8), black, head)
            oval("Hinge pin", (k * 122, side * 24 - 4, -12), (2, 3.8, 3.8), chrome, head)
        box("Cup label", (k * 126, -4, -17), (1.2, 23, 10), gold, head, 0.55)
    lens = material("Safety lenses", "d1e5eb", 0.085, 0.15)
    bs = lens.node_tree.nodes["Principled BSDF"]
    bs.inputs["Alpha"].default_value = 0.092
    lens.surface_render_method = "DITHERED"
    tube(
        [(-11, -133, 5), (-6, -138, 13), (6, -138, 13), (11, -133, 5)], 2.35, black, head, "Bridge"
    )
    for k in (-1, 1):

        def wrap(x, z):
            return (k * x, -137 + 0.0068 * x * x + 0.09 * abs(z), z)

        def low(x):
            return -25 + 14 * abs((x - 46) / 39) ** 3

        xs = [7 + i * 2 for i in range(40)]
        grid(
            "Eye protection",
            [[wrap(x, low(x) + (17 - low(x)) * u / 9) for x in xs] for u in range(10)],
            lens,
            head,
            False,
            1,
        )
        tube(
            [wrap(x, 17) for x in xs] + [(k * 88, -71, 15), (k * 86, -39, 12), (k * 79, 9, 7)],
            2.35,
            black,
            head,
            "Temple arm",
        )
        tube(
            [wrap(7, 15), wrap(7, -8)] + [wrap(x, low(x)) for x in xs] + [wrap(85, 15)],
            1.08,
            chrome,
            head,
            "Lens surround",
        )
        tube([wrap(83, 15), (k * 88, -71, 13), (k * 86, -52, 12)], 1.2, gold, head)
        grid(
            "Side shield",
            [[wrap(85, z), (k * 88, -70, z + 2), (k * 84, -47, z + 5)] for z in (-12, 10)],
            lens,
            head,
            False,
        )
        tube(
            [wrap(7, 12), (k * 8, -129, 9), (k * 10, -117, -4)],
            1.55,
            iron,
            head,
            "Inner nose support",
        )
        oval("Nose pad", (k * 10, -116, -5), (2.3, 4.2, 5.6), lens, head, 18)
    tube(
        [(102 * cos(t * tau / 100), -9 + 123 * sin(t * tau / 100), 60) for t in range(101)],
        2.3,
        white,
        head,
        "Shell gutter",
    )


def jacket(parent, female):
    sx = 0.91 if female else 1.03
    rings = [
        (-675, 172, 140),
        (-615, 182, 142),
        (-512, 173, 136),
        (-480, 184, 139),
        (-445, 179, 136),
        (-400, 181, 137),
        (-367, 189, 145),
        (-349, 195, 146),
        (-320, 195, 148),
        (-275, 200, 139),
        (-242, 207, 122),
        (-217, 214, 106),
        (-193, 216, 99),
        (-168, 193, 96),
        (-143, 112, 86),
        (-135, 83, 71),
        (-132, 59, 59),
    ]

    def cloth(name, profile, m):
        rows = []
        for z, a, b in profile:
            line = []
            for j in range(72):
                t = j * tau / 72
                fold = 5.5 * sin(t * 12 + sin(z / 60) * 2) + 2 * cos(23 * t + z / 20)
                line.append(
                    (
                        (a * sx + fold) * cos(t),
                        (b + fold) * sin(t) - 6,
                        z + 3.1 * sin(t * 4 + z * 0.02),
                    )
                )
            rows.append(line)
        grid(name, rows, m, parent, sub=1)

    cloth("Jacket • stitched twill", rings, navy)
    cloth(
        "Reflective yoke",
        [(-255, 217, 139), (-251, 218, 139), (-226, 222, 127), (-224, 222, 127)],
        tape,
    )
    cloth("Band", [(-454, 192, 147), (-413, 192, 149)], tape)
    for sign in (-1, 1):
        rows = []
        for z, a, dy, r in [
            (-550, 244, -94, 60),
            (-485, 246, -44, 67),
            (-453, 239, -17, 77),
            (-416, 236, -12, 74),
            (-395, 233, -5, 83),
            (-340, 225, -4, 77),
            (-254, 214, 0, 82),
            (-216, 204, 0, 79),
            (-188, 192, 0, 62),
            (-165, 177, 0, 31),
            (-164, 166, 0, 1),
        ]:
            rows.append(
                [
                    (
                        sign * a * sx + cos(j * tau / 48) * r,
                        dy + sin(j * tau / 48) * r,
                        z + 4 * sin(j * tau / 48 * 3 + z * 0.05),
                    )
                    for j in range(48)
                ]
            )
        grid("Sleeve", rows, navy, parent, sub=1)
        lathe(
            "Sleeve • tape",
            [(-336, 86, 86, sign * 226 * sx, -4), (-302, 86, 86, sign * 221 * sx, -3)],
            tape,
            parent,
        )
        for t in (-0.88, 0.88):
            tube(
                [
                    (sign * sx * (a + 2) * cos(t), -6 + (b + 4) * sin(t), z)
                    for z, a, b in rings[1:-2]
                ],
                1.6,
                navy,
                parent,
            )
    rows = []
    for j in range(8):
        u = j / 7
        rows.append(
            [
                ((86 + 10 * u) * sin(t), -(82 + 7 * u) * cos(t), -179 + 94 * u - 48 * cos(t) * u)
                for t in [0.13 + u * 0.44 + i * (tau - 0.26 - u * 0.88) / 50 for i in range(51)]
            ]
        )
    grid("Raised collar", rows, navy, parent, False, 1)
    tube(rows[-1], 2, navy, parent)
    for edge in (0, -1):
        tube([r[edge] for r in rows], 2.2, navy, parent)
    tube([(0, -b - 12, z) for z, a, b in rings[1:-1]], 5, black, parent)
    box("Zip pull", (0, -128, -237), (11, 6, 29), chrome, parent, 1.5)
    lathe(
        "Undershirt",
        [
            (-198, 92, 81, 0, -12),
            (-130, 69, 67, 0, -8),
            (-109, 59, 54, 0, -6),
            (-109, 39, 39, 0, -6),
        ],
        black,
        parent,
        48,
        1,
    )


class Actor:
    def __init__(self, female, pos):
        self.female = female
        self.origin = pos
        self.body = obj("Elena • breathing" if female else "Tom • breathing", None, pos)
        self.body.scale = (0.001,) * 3
        self.head = obj("Atlas • pivot", None, (0, 0, -66), self.body)
        self.face = obj("Eye line", None, (0, 0, 66), self.head)
        self.eyes, self.keys = face("female" if female else "male", self.face)
        jacket(self.body, female)
        self.gear = obj("Outdoor PPE", None, zero, self.face)
        equipment(self.gear)
        self.voice = np.load(assets / "speech.npz")["E" if female else "T"]

    def act(self, i, yaw, pitch, turn=0, tilt=0, helmet=False):
        first, last = frames(i)
        mouth, lids, smile = self.keys
        phase = U(0, 6)
        for f in (first, last):
            key(self.gear, "scale", f, (1,) * 3 if helmet else (0.00001,) * 3)
            key(smile, "value", f, limit((f / 24 - 249.4) * 0.36) * (0.75 if i != 57 else 0.48))
        blink = first + int(U(0.21, 0.72) * (last - first))
        for f in range(first, last + 1):
            t = (f - first) / 24
            p = limit((f - first) / (last - first) * 2.5 - 0.55)
            p = p * p * (3 - 2 * p)
            weight = self.voice[f - 1]
            key(mouth, "value", f, float(weight) * 0.9)
            key(lids, "value", f, gauss((f - blink) / 1.62))
            if (f - first) % 3 and f != last:
                continue
            sway = sin(1.7 * t + phase)
            z = yaw + turn * p + 1.6 * sin(2 * t + phase) + 0.9 * sway
            x = pitch + tilt * p + 0.85 * sin(3.2 * t + phase) + weight * 1.1
            key(
                self.head, "rotation_euler", f, (radians(x), radians(1.8 * sway), radians(z * 0.65))
            )
            key(
                self.body,
                "rotation_euler",
                f,
                (radians(1.6 + 0.7 * sway), radians(sway), radians(z * 0.35)),
            )
            key(
                self.body,
                "location",
                f,
                V(self.origin)
                + V((0.004 * sway, 0.004 * sin(t * 2.7), 0.0035 * sin(t * 2 + phase))),
            )
            for k, eye in enumerate(self.eyes):
                look = sin(3.33 * t + phase)
                key(
                    eye,
                    "rotation_euler",
                    f,
                    (
                        radians(2 + 0.85 * look),
                        0,
                        radians(2.3 - 4.6 * k + 1.24 * look + 3.4 * tanh(turn * 0.05)),
                    ),
                )
