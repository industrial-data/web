"""Film I face topology, groom, jacket and PPE, with Film II performances."""

from stage import *
from plan import *
import cast
import numpy as np

acting = json.loads((CACHE / "acting.json").read_text())
names = dict(E="Elena Marín", T="Tom Ellis", A="Maya Ellis", M="Ruth Shaw")
ids = dict(E="10", T="20", A="30", M="40")
ribbons = dict(E="247d99", T="255873", A="ffa622", M="cb3928")


def swatch(m, rgb):
    m.diffuse_color = (*color(rgb), 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = m.diffuse_color


def eased(t, a, b):
    v = cast.limit((t - a) / (b - a))
    return v * v * (3 - 2 * v)


def read(points, t):
    for (a, y, p), (b, z, q) in zip(points, points[1:]):
        if t <= b:
            f = eased(t, a, b)
            return y + (z - y) * f, p + (q - p) * f
    return points[-1][1:]


def identity(actor, who):
    # The jaw, eyelids and resting surface all receive the same local sculpt.
    maya = who == "A"
    face = next(o for o in actor.face.children if o.type == "MESH" and o.data.shape_keys)
    face.name = names[who]
    tone = face.data.color_attributes["Skin tone"]
    for i, pt in enumerate(face.data.vertices):
        x, y, z = pt.co
        w = cast.limit((-y - 36) / 36)
        cheek = cast.gauss((abs(x) - 41) / 21) * cast.gauss((z + 31) / 20)
        jaw = cast.gauss((z + 74) / 26)
        nose = cast.gauss(x / 12) * cast.gauss((z + 27) / 15)
        dx = w * x * ((0.045 * cheek - 0.086 * jaw) if maya else (0.095 * jaw + 0.045 * cheek))
        dy = w * ((-2.1 * cheek + 1.6 * nose) if maya else (1.7 * cheek - 2.5 * nose))
        dz = w * jaw * cast.limit((-z - 72) / 27) * (4 if maya else -3)
        for block in face.data.shape_keys.key_blocks:
            block.data[i].co += V((dx, dy, dz))
        pt.co += V((dx, dy, dz))
        col = tone.data[i].color
        f = (1.34, 1.26, 1.22) if maya else (0.93, 0.93, 0.91)
        tone.data[i].color = (*(col[k] * f[k] for k in range(3)), 1)
    for o in list(actor.face.children):
        if o.name.startswith(("Ponytail", "Beauty mark", "Tie")):
            bpy.data.objects.remove(o, do_unlink=True)
    brown = next(o.data.materials[0] for o in actor.face.children if o.name.startswith("Knot"))
    swatch(brown, "70341e" if maya else "70655f")
    for o in actor.face.children:
        if o.name.startswith("Swept crown") and o.data.materials[0] != brown:
            swatch(o.data.materials[0], "b36438" if maya else "cec4b2")
    if maya:
        # Distinct swept auburn bun. Fine marks lie on the evaluated cheek surface.
        oval("Auburn • bun", (0, 114, -44), (57, 48, 54), brown, actor.face)
        lines = []
        rand = random.Random(44)
        for j in range(480):
            a = rand.uniform(0, tau)
            lines.append(
                [
                    (
                        (54 + rand.uniform(1, 5)) * cos(a + t * 0.011) * sin(t * pi / 20),
                        114 - 49 * cos(t * pi / 20),
                        -44 + 55 * sin(a + t * 0.011) * sin(t * pi / 20),
                    )
                    for t in range(21)
                ]
            )
        strands("Wound strands", lines, 0.65, brown, actor.face, 0)
        skin = face.data.materials[0].node_tree
        inp = skin.nodes["Principled BSDF"].inputs["Base Color"]
        link = skin.links.new
        coord = skin.nodes.new("ShaderNodeTexCoord")
        n = skin.nodes.new("ShaderNodeTexVoronoi")
        n.inputs["Scale"].default_value = 0.31
        link(coord.outputs["Object"], n.inputs["Vector"])
        ramp = skin.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.42, 0.25, 0.19, 1)
        ramp.color_ramp.elements[1].position = 0.16
        link(n.outputs["Distance"], ramp.inputs[0])
        mix = skin.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 0.8
        link(ramp.outputs[0], mix.inputs[2])
        link(inp.links[0].from_socket, mix.inputs[1])
        link(mix.outputs[0], inp)


class Player(cast.Actor):
    def __init__(self, who, pos, parent):
        super().__init__(who != "T", pos)
        self.who = who
        self.body.name = names[who] + " • breathing"
        self.body.parent = parent
        self.voice = np.load(CACHE / "speech.npz")[who]
        self.gear.name = "PPE • " + who
        if who in "AM":
            identity(self, who)
            cloth = navy.copy()
            swatch(cloth, "204e6a" if who == "A" else "513040")
            for o in self.body.children:
                if (
                    o.data
                    and hasattr(o.data, "materials")
                    and o.data.materials
                    and o.data.materials[0] == navy
                ):
                    o.data.materials[0] = cloth
        trim = material(names[who] + " • helmet stripe", ribbons[who], 0.32)
        lathe(
            "Helmet band",
            [(54, 100, 124, 0, -9), (61, 102, 125, 0, -9), (71, 99, 122, 0, -8)],
            trim,
            self.gear,
            96,
        )
        # Keep the safety spectacles in the control room, independently of the helmet.
        for o in list(self.gear.children):
            if o.name.startswith(
                (
                    "Eye protection",
                    "Temple arm",
                    "Lens surround",
                    "Side shield",
                    "Bridge",
                    "Inner nose support",
                    "Nose pad",
                )
            ) or (o.type == "CURVE" and o.name.startswith("Conduit")):
                o.parent = self.face
        if who == "M":
            box("Radio • shoulder mic", (-128, -133, -232), (61, 34, 81), black, self.body, 9)
            for k in range(6):
                box("Radio grille", (-128, -151, -217 - k * 6), (43, 3, 2.4), iron, self.body, 1)
            oval("Tx lamp", (-119, -151, -203), (4, 2, 3), red, self.body)
            tube(
                [
                    (-148 + 3 * cos(0.65 * j), -144 + 3 * sin(0.65 * j), -269 - 1.6 * j)
                    for j in range(135)
                ],
                2.3,
                black,
                self.body,
            )

    def perform(self, i, base=0, direction=-1, amount=1.48, helmet=False, custom=None):
        a, b = span(i)
        name = TIMELINE[i][1]
        points = custom or acting["tracks"].get(name, {}).get(ids[self.who], [[0, 0, 6]])
        beats = acting["pauses"].get(name, {}).get(ids[self.who], [(b - a) / 24 * U(0.22, 0.77)])
        mouth, lids, smile = self.keys
        phase = U(0, tau)
        for f in (a, b):
            key(self.gear, "scale", f, (1 if helmet else 0.00001,) * 3)
        for f in range(a, b + 1):
            t = (f - a) / 24
            voiced = float(self.voice[f - 1])
            key(mouth, "value", f, voiced * 0.94)
            key(
                lids,
                "value",
                f,
                max(cast.gauss((t - v) / (0.058 if t < v else 0.079)) for v in beats),
            )
            if (f - a) % 2 and f != b:
                continue
            warm = (
                0.58 * eased(t, 1.3, 2.1) * (1 - eased(t, 4.7, 5.7))
                if i == 33
                else 0.55 * eased(t, 4, 7)
                if i == 70
                else 0.24
                if i in (1, 12, 68)
                else 0.025
            )
            key(smile, "value", f, warm)
            yaw, pitch = read(points, t)
            advance = read(points, t + 0.11)[0] - yaw
            sway = sin(1.69 * t + phase)
            z = base + direction * yaw * amount + 1.32 * sin(2 * t + phase) + 0.68 * sway
            x = pitch + 0.91 * sin(3.2 * t + phase) + voiced * 1.14
            key(
                self.head,
                "rotation_euler",
                f,
                (radians(x), radians(1.83 * sway), radians(z * 0.64)),
            )
            key(
                self.body,
                "rotation_euler",
                f,
                (radians(1.1 + 0.61 * sway), radians(0.85 * sway), radians(z * 0.36)),
            )
            key(
                self.body,
                "location",
                f,
                V(self.origin)
                + V((0.004 * sway, 0.004 * sin(2.7 * t), 0.0035 * sin(t * 2 + phase))),
            )
            for k, eye in enumerate(self.eyes):
                key(
                    eye,
                    "rotation_euler",
                    f,
                    (
                        radians(1 + 0.75 * sin(3.33 * t + phase)),
                        0,
                        radians(
                            2.1
                            - 4.2 * k
                            + direction * (min(6, max(-6, advance)) + 0.10 * yaw)
                            + 0.78 * sway
                        ),
                    ),
                )
