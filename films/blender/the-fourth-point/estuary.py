"""Linear waves in a uniform current. All distances in metres, all times in seconds."""

from shop import *
import numpy as np

# Wavelength, amplitude, bearing and phase at the first view of the bow.
components = [
    (10.4, 0.046, 1.01, 2.4),
    (7.2, 0.032, -0.74, 0.19),
    (5.36, 0.028, 2.04, 4.2),
    (3.77, 0.020, -1.34, 0.74),
    (2.84, 0.018, 0.57, 1.3),
    (2.13, 0.013, 1.23, 2.82),
    (1.71, 0.011, 2.37, 5.6),
    (1.27, 0.008, 0.91, 4.6),
    (0.97, 0.006, -0.17, 1.1),
    (0.82, 0.005, -1.17, 0.54),
]
speed, depth = 0.38, 6.0
start = span(95)[0]


def waves():
    for wavelength, amplitude, bearing, phase in components:
        k = tau / wavelength
        kx, ky = k * cos(bearing), k * sin(bearing)
        w = sqrt(9.81 * k * tanh(k * depth)) + kx * (speed - SPEED)
        yield kx, ky, amplitude, phase, w


def attitude(f):
    t = (f - start) / 24
    # Weighted least-squares fit to incident surface across the waterplane.
    x, y = np.meshgrid(np.linspace(-8.5, 8, 19), np.linspace(-2.2, 2.2, 7))
    zout = sum(a * np.cos(kx * x + ky * y + phase - w * t) for kx, ky, a, phase, w in waves())
    heave = np.mean(zout)
    roll = np.sum(y * zout) / np.sum(y * y)
    pitch = -np.sum((x - x.mean()) * zout) / np.sum((x - x.mean()) ** 2)
    return (sail(f), 0, float(heave)), (float(roll), float(pitch), 0)


def surface():
    # Nonuniform spacing keeps detail near the craft, expanding into the far bank.
    xs = np.r_[
        np.linspace(-260, -55, 22, endpoint=False),
        np.arange(-55.0, 31.0, 0.204),
        np.linspace(31, 242, 22),
    ]
    ys = np.r_[
        np.linspace(-170, -43, 12, endpoint=False),
        np.arange(-43.0, 16.0, 0.182),
        np.linspace(16, 190, 42),
    ]
    x, y = np.meshgrid(xs, ys)
    m, n = x.shape
    # A ship-fixed elevation field with two diverging bow waves and stern wash.
    d = np.maximum(0, 8.4 - x)
    s = np.abs(y) - (1.2 + 1.43 * (1 - np.exp(-d / 3.2)) + 0.225 * d)
    u = np.maximum(0.0, -x - 8.5)
    bow = np.clip(d / 1.5, 0, 1) * np.exp(-d / 21)
    z = bow * (
        0.133 * np.exp(-((s / 0.49) ** 2))
        - 0.072 * np.exp(-(((s + 0.84) / 0.6) ** 2))
        + 0.055 * np.exp(-(((s - 1.42) / 0.55) ** 2))
    )
    z += (
        np.clip(u, 0, 1)
        * np.exp(-u / 16)
        * np.exp(-((y / (1.65 + 0.08 * u)) ** 2))
        * 0.079
        * np.sin(u * 2.88)
    )
    white = bow * np.exp(-((s / 0.59) ** 2)) + np.clip(u, 0, 1) * np.exp(-u / 16) * np.exp(
        -((y / (1.7 + 0.084 * u)) ** 2)
    )
    water = material("Estuary • moving sky reflections", "12374b", 0.103, 0.13)
    sea = mesh(
        "Flood tide",
        np.stack([x, y, z], axis=2).reshape(-1, 3).tolist(),
        [(i, i + 1, i + 1 + n, i + n) for i in range((m - 1) * n) if i % n != n - 1],
        water,
        smooth=True,
    )
    attr = sea.data.attributes.new("Foam potential", "FLOAT", "POINT")
    attr.data.foreach_set("value", white.astype("f").ravel())
    # Paired orthogonal modes give continuous phase at any point in the shot.
    sea.shape_key_add(name="Mean level and bow field")
    for j, (kx, ky, a, phase, w) in enumerate(waves()):
        for trig in (np.cos, np.sin):
            keyblock = sea.shape_key_add(name=f"Wave {j + 1:02d} • {trig.__name__}")
            keyblock.slider_min = -1
            verts = np.stack([x, y, z + a * trig(kx * x + ky * y + phase)], axis=2).astype("f")
            keyblock.data.foreach_set("co", verts.ravel())
            for f in range(start, 9409):
                key(keyblock, "value", f, float(trig(w * (f - start) / 24)))

    # Position of the water texture is independent of the ship frame.
    current = obj("Current • tidal drift")
    for f in range(start, 9409):
        key(sea, "location", f, (sail(f), 0, 0))
        key(current, "location", f, ((f - start) / 24 * speed, 0, 0))
    sea["current_m_s"] = speed
    sea["depth_m"] = depth
    nt = water.node_tree
    new = nt.nodes.new
    link = nt.links.new
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["IOR"].default_value = 1.333
    tex = new("ShaderNodeTexCoord")
    tex.object = current
    tex.location = (-1200, 0)

    def noise(scale, h, evolution):
        a = new("ShaderNodeTexNoise")
        a.location = (-930, h)
        a.noise_dimensions = "4D"
        link(tex.outputs["Object"], a.inputs[0])
        a.inputs["Scale"].default_value = scale
        a.inputs["Detail"].default_value = 2.7
        a.inputs["Roughness"].default_value = 0.59
        for f in range(start, 9409):
            key(a.inputs["W"], "default_value", f, evolution * (f - start) / 24)
        return a.outputs["Fac"]

    micro = noise(3.2, -355, 0.59)
    b = new("ShaderNodeBump")
    b.location = (-372, -400)
    link(micro, b.inputs["Height"])
    b.inputs["Strength"].default_value = 0.39
    b.inputs["Distance"].default_value = 0.031
    link(b.outputs[0], bs.inputs["Normal"])
    field = new("ShaderNodeAttribute")
    field.attribute_name = "Foam potential"
    field.location = (-950, 543)

    def mathnode(mode, p, q, loc):
        nd = new("ShaderNodeMath")
        nd.operation = mode
        nd.location = loc
        for i, s in enumerate([p, q]):
            if isinstance(s, float):
                nd.inputs[i].default_value = s
            else:
                link(s, nd.inputs[i])
        return nd.outputs[0]

    potentials = mathnode("MULTIPLY", field.outputs["Fac"], noise(2.4, 166, 1.44), (-623, 330))
    v = mathnode("SUBTRACT", potentials, 0.139, (-418, 360))
    fac = mathnode("MULTIPLY", v, 3.8, (-231, 421))
    fac.node.use_clamp = True
    mix = new("ShaderNodeMixRGB")
    mix.location = (-50, 345)
    link(fac, mix.inputs[0])
    mix.inputs[1].default_value = (*color("103244"), 1)
    mix.inputs[2].default_value = (*color("ffe3bc"), 1)
    bs.location = (241, 212)
    nt.nodes.get("Material Output").location = (620, 160)
    link(mix.outputs[0], bs.inputs["Base Color"])
    bs.inputs["Emission Color"].default_value = (*color("f4d0aa"), 1)
    link(mathnode("MULTIPLY", fac, 0.52, (10, -168)), bs.inputs["Emission Strength"])
    link(
        mathnode("ADD", mathnode("MULTIPLY", fac, 0.53, (-220, 101)), 0.105, (6, 82)),
        bs.inputs["Roughness"],
    )
    return sea
