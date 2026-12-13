"""Film I's yard, continued to the gate, loading lane and estuary."""

from stage import *
from plan import *
from company import Player
from gallery import board
import plant


def rails(a, x0, x1, y):
    n = ceil((x1 - x0) / 1.8)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        a.block((x, y, 0.54), (0.054, 0.054, 1.08), iron)
        a.block((x, y, 0.045), (0.139, 0.15, 0.09), iron)
        for dx in (-0.049, 0.049):
            a.rod((x + dx, y, 0.085), (x + dx, y, 0.11), 0.014, steel, 6)
    for h in (0.56, 1.09):
        a.rod((x0, y, h), (x1, y, h), 0.028, gold, 20)


def depart(actor, i):
    # Clear the background once the performer is off stage.
    key(actor.body, "location", span(i)[1] + 1, (0, 0, -28))


def gate(take):
    layer("31  /  Gatehouse • first shift")
    origin = (11, -51.8, 0)
    root = obj("Pedestrian entrance", None, origin)
    a = Fabrication()
    for side in (-1, 1):
        x = 1.72 * side
        a.block((x, 0.39, 1.68), (0.154, 0.15, 3.36), iron)
        a.block((x, 0, 3.361), (0.165, 3.53, 0.168), steel)
        a.block((x, 0.39, 0.682), (0.224, 0.27, 1.364), gold)
        a.block((x * 0.78, 0, 3.319), (0.23, 2.52, 0.055), ice)
        rails(a, side * 4.9 - 3, side * 4.9 + 3, 0.39)
        for j in range(3):
            a.rod((side * (j + 0.8), 2.11, 0), (side * (j + 0.8), 2.11, 1.13), 0.082, gold, 28)
            for h in (0.33, 0.73):
                a.rod(
                    (side * (j + 0.8), 2.11, h),
                    (side * (j + 0.8), 2.11, h + 0.162),
                    0.083,
                    black,
                    28,
                )
        a.block((side * 1.91, -0.22, 0.004), (0.091, 3.85, 0.008), gold)
    # Stainless pedestrian rotor and scanner pedestal behind the two actors.
    a.rod((0.949, 0.935, 0), (0.949, 0.935, 2.473), 0.086, steel, 38)
    for j in range(12):
        h = 0.224 + j * 0.182
        for k in range(3):
            t = tau * k / 3 + 0.21
            a.rod(
                (0.949, 0.935, h),
                (0.949 + 0.669 * cos(t), 0.935 + 0.669 * sin(t), h),
                0.023,
                chrome,
                20,
            )
    a.block((1.584, 0.235, 0.65), (0.16, 0.18, 1.3), iron)
    a.block((1.584, 0.132, 1.162), (0.119, 0.041, 0.19), black)
    a.block((1.584, 0.108, 1.221), (0.083, 0.012, 0.011), ice)
    a.block((0, 0, 3.489), (3.943, 3.56, 0.127), iron)
    a.block((0, 0.87, 2.543), (3.31, 0.153, 0.544), navy)
    a.finish("Portal • pedestrian turnstile", root)
    sign = board("Main gate", root, 10, (0, 0.79, 2.543), 3.17, 0.54, paint)
    sign.rotation_euler.x = pi / 2
    for who, x, h, base in [("T", -0.405, 1.673, 64), ("A", 0.405, 1.555, -64)]:
        actor = Player(who, (x, 0, h), root)
        actor.perform(1, base, 1, 1.07, True)
        depart(actor, 1)
    lamp((0, -1.14, 2.153), (0, 0, 1.52), 45, "b7dbff", 1.24, root)
    lamp((-0.32, 0.685, 2.03), (0.22, 0, 1.48), 96, "ffb65f", 0.67, root)
    lamp((1.37, -0.43, 1.88), (0.53, 0, 1.58), 17, "ffc68c", 0.62, root)
    take(1, (0.33, -1.994, 1.569), (-0.088, -1.668, 1.598), (0, 0, 1.572), 45, 7.1, origin)
    layer("32  /  Shift manager")
    p = (-9.6, -51.7, 0)
    root = obj("Shift manager", None, p)
    a = Fabrication()
    rails(a, -4, 4, 0.85)
    for j in range(6):
        x = -1.85 + j * 0.256
        a.rod((x, 0.9, 0), (x, 0.9, 5.51), 0.098, steel, 32)
        for h in (1.3, 1.944, 3.02):
            a.rod((x, 0.9, h), (x, 0.9, h + 0.121), 0.102, gold if j % 2 else blue, 28)
    a.finish("Office access", root)
    ruth = Player("M", (0, 0, 1.582), root)
    for i in (3, 60):
        ruth.perform(i, -44, -1, 1.1, True)
    depart(ruth, 60)
    lamp((-0.183, -1.143, 1.96), (0, 0, 1.51), 28, "cae8ff", 0.85, root)
    lamp((0.552, 0.526, 1.922), (0, 0, 1.49), 67, "ffab5d", 0.48, root)
    take(3, (-0.43, -1.194, 1.632), (-0.23, -1.158, 1.589), (-0.068, -0.073, 1.504), 47, 4.2, p)
    take(60, (-0.58, -1.081, 1.533), (-0.326, -0.883, 1.521), (-0.035, -0.068, 1.534), 45, 4.6, p)


def dispatch(take):
    layer("33  /  Dispatch • articulated lorry")
    p = (-2, -59, -0.02)
    road = obj("Dispatch", None, p)
    a = Fabrication()
    for side in (-1, 1):
        a.block((0, side * 2.39, 0.003), (107, 0.095, 0.006), gold)
        for i in range(-10, 11):
            a.block((i * 4, side * 3.13, 0.003), (1.6, 0.096, 0.006), white)
    rails(a, -38, 30, 3.54)
    a.block((0, 5.22, 5.39), (78, 0.228, 0.222), iron)
    for k in range(-9, 10):
        x = k * 4
        a.block((x, 5.22, 2.65), (0.177, 0.19, 5.3), iron)
        a.block((x, 5.22, 0.157), (0.39, 0.38, 0.314), steel)
        a.rod((x, 5.22, 4.05), (x + 1.3, 5.22, 5.35), 0.061, iron)
        a.block((x, 5.22, 5.55), (0.19, 1.33, 0.115), steel)
        a.block((x, 4.735, 5.448), (0.59, 0.203, 0.09), bulb)
        a.rod((x, 5.734, 5.6), (x, 5.734, 6.41), 0.069, iron)
        if k % 2 == 0:
            lamp((x, 4.62, 5.325), (x, 0, 0), 412, "ff9b4a", 0.314, road, "POINT")
    for j in range(4):
        a.rod((-39, 4.76 + 0.272 * j, 5.72), (39, 4.76 + 0.272 * j, 5.72), 0.111, steel, 24)
    a.finish("Dispatch lane • barrier and service bridge", road)
    rig = obj("Tractor and box trailer", None, zero, road)
    stripe = material("Trailer • satin alloy", "aeb8b7", 0.378, 0.56, grain=(6, 0.06, 0.008))
    glass = material("Cab • laminated", "172b38", 0.147, 0.646)
    rubber = material("Tyre • tread", "16191b", 0.73, 0.02, grain=(36, 0.28, 0.006))
    a = Fabrication()
    box("Enclosed box", (2.12, 0, 2.57), (10.07, 2.458, 2.79), stripe, rig, 0.043)
    box("Cab • high roof", (-5, 0, 2.169), (2.681, 2.367, 2.239), blue, rig, 0.142)
    box("Deflector", (-4.72, 0, 3.422), (2.085, 2.33, 0.617), blue, rig, 0.142, (0, -0.139, 0))
    box("Windscreen", (-6.322, 0, 2.563), (0.139, 2.186, 1.069), glass, rig, 0.06, (0, 0.058, 0))
    box("Lower grille", (-6.34, 0, 1.483), (0.131, 1.833, 0.798), black, rig, 0.048)
    a.block((-4.03, 0, 0.794), (4.59, 1.395, 0.35), iron)
    a.block((2.122, 0, 1.081), (10.091, 1.58, 0.223), iron)
    a.block((-6.119, 0, 0.77), (0.55, 2.398, 0.571), blue)
    a.block((-6.39, 0, 0.501), (0.111, 2.394, 0.167), iron)
    a.block((7.183, 0, 0.47), (0.121, 2.42, 0.148), steel)
    for k in range(7):
        a.block((-6.415, 0, 1.148 + 0.109 * k), (0.035, 1.818, 0.036), iron)
    a.block((-6.426, 0, 1.87), (0.034, 1.846, 0.039), chrome)
    for side in (-1, 1):
        y = side * 1.239
        a.block((2.12, y, 1.373), (10.143, 0.047, 0.31), blue)
        a.block((2.12, y, 1.59), (10.143, 0.054, 0.045), gold)
        for h in (1.178, 3.943):
            a.block((2.12, y, h), (10.154, 0.068, 0.071), steel)
        for j in range(30):
            x = -2.861 + j * 0.343
            a.block((x, y, 2.76), (0.026, 0.023, 2.298), steel)
            a.block((x, 1.275 * side, 1.298), (0.068, 0.042, 0.183), iron)
        for x in (-2.924, 7.148):
            a.block((x, y, 2.573), (0.12, 0.096, 2.837), chrome)
        a.block((1.34, side * 1.121, 0.667), (3.953, 0.087, 0.314), steel)
        a.block((-0.706, side * 0.9, 0.753), (1.651, 0.332, 0.419), steel)
        a.block((-5.38, 1.188 * side, 2.564), (1.507, 0.045, 0.953), glass)
        a.block((-5.403, 1.221 * side, 1.981), (1.646, 0.027, 0.059), gold)
        a.block((-4.771, 1.213 * side, 1.868), (0.191, 0.034, 0.056), chrome)
        a.block((-6.096, side * 1.42, 2.524), (0.18, 0.18, 0.561), black)
        for h in (2.31, 2.742):
            a.rod((-6.097, 1.154 * side, h), (-6.087, 1.42 * side, h), 0.028, iron)
        for h in (0.346, 0.577, 0.789):
            a.block((-6.04, side * 1.009, h), (0.427, 0.391, 0.054), steel)
        a.block((-6.434, side * 0.911, 0.834), (0.086, 0.435, 0.194), ice)
        a.block((-6.409, side * 0.918, 1.02), (0.088, 0.41, 0.069), bulb)
        a.block((-6.304, side * 0.981, 3.186), (0.08, 0.121, 0.064), bulb)
        for j in range(2):
            a.rod(
                (-6.431, side * (0.13 + j * 0.48), 2.11),
                (-6.452, side * (0.533 + j * 0.44), 2.372),
                0.014,
                black,
            )
        for x in (-5.074, -2.436, 0.89, 2.01, 4.364, 5.542, 6.736):
            a.block((x, side * 1.273, 1.203), (0.127, 0.031, 0.047), bulb)
        # Recessed paired doors, perimeter seals, hinges, locking bars and light clusters.
        a.block((7.172, side * 0.602, 2.564), (0.051, 1.196, 2.71), iron)
        a.block((7.207, side * 0.607, 2.564), (0.047, 1.139, 2.643), stripe)
        for y in (0.238, 0.911):
            a.rod((7.268, y * side, 1.19), (7.268, y * side, 3.946), 0.024, chrome, 20)
            a.block((7.312, (y + 0.105) * side, 1.705), (0.054, 0.249, 0.048), iron)
            for h in (1.309, 1.937, 2.762, 3.838):
                a.block((7.268, y * side, h), (0.09, 0.084, 0.093), steel)
        for h in (1.394, 2.024, 2.963, 3.731):
            a.block((7.257, 1.089 * side, h), (0.074, 0.236, 0.065), steel)
        a.block((7.188, side * 0.931, 0.859), (0.153, 0.525, 0.209), black)
        a.block((7.278, side * 0.937, 0.859), (0.036, 0.409, 0.142), red)
        a.block((7.156, side * 0.932, 0.676), (0.115, 0.073, 0.602), iron)
        lamp(
            (7.341, side * 0.937, 0.839), (8, side * 0.937, 0.06), 13, "ff3018", 0.126, rig, "POINT"
        )
    a.finish("Chassis • cab • sealed rear doors", rig)
    axles = []
    for j, x in enumerate((-5.074, -2.436, 4.364, 5.542, 6.736)):
        hub = obj("Axle %d" % j, None, (x, 0, 0.53), rig)
        axles.append(hub)
        a = Fabrication()
        a.rod((0, -0.97, 0), (0, 0.97, 0), 0.081, iron)
        for side in (-1, 1):
            for y, r, t in [
                (0.978, 0.53, 0.184),
                (1.159, 0.477, 0.029),
                (1.191, 0.323, 0.021),
                (1.215, 0.264, 0.017),
                (1.241, 0.129, 0.026),
            ]:
                a.rod(
                    (0, (y - t) * side, 0),
                    (0, (y + t) * side, 0),
                    r,
                    rubber if r > 0.34 else steel if r > 0.3 else iron,
                    56,
                )
            for k in range(10):
                dx = 0.193 * cos(tau * k / 10)
                dz = 0.193 * sin(tau * k / 10)
                a.rod((dx, 1.23 * side, dz), (dx, 1.265 * side, dz), 0.023, chrome, 6)
        a.finish("Tyres and hubs", hub)
    a0, b0 = span(61)
    for f in [1, a0 - 1, *range(a0, b0 + 1), b0 + 1, CUTS[-1]]:
        t = (f - a0) / 24
        d = 0 if f < a0 else 1.26 * t + 0.52 * t * t if f <= b0 else 370
        key(rig, "location", f, (-d, 0, 0))
        for wheel in axles:
            key(wheel, "rotation_euler", f, (0, -d / 0.53, 0))
    lamp((-8, -5, 6), (-4, 0, 1.73), 1330, "b4ddff", 5, road)
    lamp((10, -4, 5), (5, 0, 1.8), 946, "8cbde5", 4, road)
    take(8, (15, -12.1, 1.61), (13.278, -12.44, 2.235), (1.174, 0, 2.323), 33, 5.6, p)
    take(44, (-11.351, -6.274, 1.478), (-9.281, -5.796, 1.825), (-5.189, 0, 1.984), 34, 4, p)
    take(
        61,
        (-4.207, -13.688, 1.438),
        (0.145, -13.247, 1.732),
        (-0.282, 0, 2.053),
        28,
        5.6,
        p,
        (-3.1, 0, 0.012),
    )
    take(73, (15, -12.1, 1.61), (15.38, -12.4, 1.93), (1.174, 0, 2.323), 33, 5.6, p)


def estuary(take):
    layer("34  /  River • evening")
    # Ground ends at the near quay wall. Opposite footpath has a continuous rail.
    water = material("Estuary • ripples", "36516b", 0.158, 0.67, grain=(1.34, 0.5, 0.122))
    box("Tide", (0, -142, -0.82), (490, 200, 0.14), water)
    for y in (-72, -115):
        box("Quay wall", (0, y, -0.68), (240, 0.55, 1.341), iron)
    p = (0, -116.27, 0)
    root = obj("River walk", None, p)
    a = Fabrication()
    a.block((0, -0.974, -0.079), (232, 4.237, 0.158), iron)
    rails(a, -33, 33, 0.887)
    rails(a, -33, 33, -2.945)
    for j in range(41):
        a.block((0, 1.018 - j * 0.099, 0.002), (67, 0.005, 0.004), black)
    for j in range(-5, 6):
        if j == 0:
            continue
        x = 6 * j
        a.rod((x, 0.597, 0), (x, 0.597, 3.319), 0.052, steel, 28)
        a.block((x, 0.42, 3.334), (0.203, 0.609, 0.117), bulb)
        lamp((x, 0.35, 3.23), (x, 0, 0), 142, "ffbd7c", 0.19, root, "POINT")
    a.finish("Riverside handrails", root)
    for who, x, h, side in [("T", -0.432, 1.684, 1), ("A", 0.432, 1.564, -1)]:
        actor = Player(who, (x, 0, h), root)
        actor.perform(68, side * 27, 1, 1.24, True)
        actor.perform(70, side * 27, 1, 1.24, True)
    lamp((0, -1.62, 2.29), (0, 0, 1.54), 32, "b6dbff", 1.637, root)
    lamp((0.884, 0.734, 2.321), (-0.415, 0, 1.56), 65, "ffb65a", 0.71, root)
    lamp((-1.06, 0.371, 1.873), (0.41, 0, 1.5), 39, "ffc074", 0.63, root)
    take(68, (-0.84, -2.156, 1.515), (-0.262, -1.845, 1.561), (-0.021, -0.041, 1.572), 41, 7.1, p)
    take(
        70,
        (0.834, -1.683, 1.66),
        (0.102, -2.362, 1.561),
        (0.022, -0.042, 1.61),
        42,
        8,
        p,
        (-0.022, 0.03, -0.034),
    )


def build(take):
    global blue, paint
    plant.yard()
    # Do not freeze the crosswind at Film I's out-point.
    for m in bpy.data.materials:
        if m.name.startswith("Steam •"):
            for action in m.node_tree.animation_data.action.layers:
                for strip in action.strips:
                    for bag in strip.channelbags:
                        for curve in bag.fcurves:
                            curve.extrapolation = "LINEAR"
    sun = bpy.data.objects["Sun"]
    sun.animation_data_clear()
    for f, level in [(1, False), (CUTS[44], False), (CUTS[44] + 1, True), (8928, True)]:
        key(sun, "hide_render", f, not level)
        key(sun, "location", f, (35, 157, 39 if f < 7000 else 21))
    layer("30  /  Access road")
    blue = material("Dispatch • fleet blue", "1d3b59", 0.263, 0.42)
    paint = material(
        "Portal • main gate", "ffffff", emit=0.382, image=CACHE / "assets/displays.png"
    )
    box("Apron", (0, -62.996, -0.201), (240, 18.05, 0.362), bpy.data.materials["Wet asphalt"])
    boundary()
    gate(take)
    dispatch(take)
    estuary(take)
    for i in UNITS["outside"]:
        if i in (1, 3, 8, 44, 60, 61, 68, 70, 73):
            continue
        angles = {
            2: ((-34, -74, 21), (-26, -65, 18), (-1, 0, 16), 30),
            6: ((-4, -18, 2), (0.4, -14, 2), (0, 0, 21), 24),
            20: ((-31, -47, 23), (-28, -46, 24), (0, 0, 18), 30),
            24: ((3.42, -20, 4), (3.3, -12, 4.7), (3, -1, 5), 31),
            32: ((30, -56, 31), (20, -46, 25), (-3, 0, 18), 37),
            35: ((16, -28, 25), (11, -21, 26), (0, 0, 20), 41),
            53: ((13, -27, 22), (10, -23, 27), (0, 0, 22), 41),
            67: ((-18, -89, 33), (-13, -81, 30), (-4, 0, 19), 34),
            69: ((-23, -65, 19), (-34, -72, 23), (0, 0, 17), 37),
            71: ((-18, -105, 8), (-22, -109, 10), (-1, 0, 17), 34),
        }
        take(i, *angles.get(i, ((28, -47, 39), (19, -44, 31), (0, 0, 20), 32)), stop=6)


def boundary():
    # Film I never looks back at the last rack bay. Add shoes, blind flanges
    # and end frames where the new dispatch camera sees the battery limits.
    from hall import flange

    a = Fabrication()
    for side in (-1, 1):
        for x in (4.68, 9.96):
            a.block((x * side, -49.59, 2.77), (0.17, 0.18, 5.54), iron)
            a.block((x * side, -49.59, 0.204), (0.53, 0.53, 0.408), steel)
        for k, z in enumerate((2.7, 3.78, 4.86)):
            r = 0.11 + 0.045 * k
            a.block((side * 7.32, -49.59, z - r - 0.136), (5.618, 0.209, 0.179), iron)
            for x in (5 + 0.55 * k, 6.65 + 0.55 * k, 8.3 + 0.55 * k):
                a.block((x * side, -49.59, z - r - 0.023), (0.176, 0.3, 0.06), steel)
                flange(a, (x * side, -50.041, z), r + 0.065, (0, 1, 0), 12, 0.041)
                a.rod((x * side, -50.005, z), (x * side, -49.966, z), r, steel, 28)
        a.block((side * 4.6, -49.67, 0.884), (0.107, 0.141, 1.768), iron)
        for k in range(7):
            x = (4.15 + k * 0.22) * side
            z = 0.48 + k * 0.195
            a.block(
                ((x + 4.6 * side) / 2, -49.67, z - 0.132),
                (abs(x - 4.6 * side) + 0.124, 0.142, 0.094),
                iron,
            )
            a.rod((x, -50.019, z), (x, -49.964, z), 0.093, steel, 24)
        # Low-rise tank farm and dispatch buildings continue around the western horizon.
        for j in range(9):
            x = side * (39 + 6.6 * j)
            y = -34 - U(0, 7)
            h = U(6, 14)
            a.rod((x, y, 0), (x, y, h), 3.12, steel, 48)
            for k in range(5):
                a.rod((x, y, k * h / 5), (x, y, k * h / 5 + 0.066), 3.156, chrome, 48)
            a.rod((x, y, h), (x, y, h + 0.12), 3.21, iron, 48)
            a.block((x, y, h + 0.26), (0.11, 0.12, 0.29), red)
            a.block((x, -46, 3.132), (6.58, 4.3, 6.296), iron)
            for k in range(6):
                a.block(
                    (x - 2.455 + k, -48.18, 4.29), (0.894, 0.092, 0.535), pick([bulb, ice, iron])
                )
            a.block((x, -48.521, 5.612), (6.63, 1.3, 0.19), steel)
        for j in range(3):
            pts = [
                (
                    side * (126 + j * 24),
                    -180 + i * 2,
                    9 + j * 4 + 3 * sin(0.41 * i) + U(-0.84, 0.84),
                )
                for i in range(178)
            ]
            grid(
                "Headland",
                [[(x, y, -2) for x, y, z in pts], pts],
                material("Sea mist", "455a74", emit=0.27),
                loop=False,
            )
        for j in range(7):
            x = side * (10.3 + 6.2 * j)
            a.rod((x, -52.7, 0), (x, -52.7, 5.02), 0.082, iron, 16)
            a.block((x, -52.94, 5.06), (0.211, 0.69, 0.1), steel)
            a.block((x, -53.133, 4.986), (0.166, 0.255, 0.063), ice)
    a.finish("Battery limits • blind flanges, last bent and west sheds")
    # Damp patches break up the road reflection without changing the grade.
    n = bpy.data.materials["Wet asphalt"].node_tree
    tex = n.nodes["Noise Texture"]
    tex.inputs["Detail"].default_value = 6
    tex.inputs["Roughness"].default_value = 0.711
    ramp = n.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.316
    ramp.color_ramp.elements[0].color = (0.121, 0.121, 0.121, 1)
    ramp.color_ramp.elements[1].position = 0.622
    ramp.color_ramp.elements[1].color = (0.477, 0.477, 0.477, 1)
    n.links.new(tex.outputs["Fac"], ramp.inputs[0])
    n.links.new(ramp.outputs[0], n.nodes["Principled BSDF"].inputs["Roughness"])
