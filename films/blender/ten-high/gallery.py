"""Ten High control room, two QC states and shift handover."""

from stage import *
from plan import *
from company import Player
import room


def board(name, parent, index, c, w, h, mat, roll=0):
    a, b = index % 4 / 4, 0.75 - index // 4 / 4
    o = mesh(
        name,
        [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)],
        [(0, 1, 2, 3)],
        mat,
        parent,
        c,
        uv=[(a, b), (a + 0.25, b), (a + 0.25, b + 0.25), (a, b + 0.25)],
    )
    o.rotation_euler.z = roll
    return o


def build(take):
    layer("10  /  Control room • East Quay")
    room.ROOT = CACHE
    # In Film I the central panel can show three results. Here only the lab report
    # and HOLD are present. Reuse its original screen switch and desk fixtures.
    room.frames = lambda i: span({48: 44, 49: 59, 50: 73}[i])
    desk = room.staging()
    room.frames = span
    stations = [o for o in desk.children if o.name.startswith("Station • 3")]
    assert len(stations) == 2
    for o in desk.children:
        if o.name.startswith("Station • 11"):
            for child in list(o.children):
                bpy.data.objects.remove(child, do_unlink=True)
            bpy.data.objects.remove(o, do_unlink=True)
    for j, o in enumerate(stations):
        o.animation_data_clear()
        for f in (1, CUTS[59], CUTS[59] + 1, 8928):
            key(o, "scale", f, (1 if j == int(f > CUTS[59]) else 0.00001,) * 3)
    # Binder on the induction pad, first seen at handover.
    book = obj("Shift book", None, (0, -0.897, 1.005), desk)
    book.rotation_euler.z = pi - 0.106
    paper = material(
        "Log • warm stock", "ffeedb", 0.72, emit=0.15, image=CACHE / "assets/waiting.png"
    )
    box("Binding", (0, 0, 0), (0.275, 0.18, 0.012), navy, book, 0.004)
    box("Notebook", (0, 0, 0.01), (0.261, 0.168, 0.009), white, book, 0.002)
    board("Maya • handover", book, 14, (0, 0, 0.0147), 0.26, 0.162, paper)
    for j in range(-5, 6):
        tube(
            [
                (-0.128 + 0.011 * cos(t * 0.2), j * 0.013, 0.008 + 0.011 * sin(t * 0.2))
                for t in range(33)
            ],
            0.00085,
            chrome,
            book,
        )
    tube([(0.123, -0.071, 0.019), (0.123, 0.067, 0.019)], 0.0037, gold, book)
    for f in (1, CUTS[65], CUTS[65] + 1, 8928):
        key(book, "scale", f, (1 if f > CUTS[65] else 0.00001,) * 3)
    layer("11  /  Incident review")
    for j, who in enumerate("EAT"):
        actor = Player(
            who, [(-0.63, 0.045, 1.535), (0, -0.095, 1.506), (0.63, 0.08, 1.64)][j], desk
        )
        for i in UNITS["gallery"]:
            actor.perform(i, base=[9, 1, -10][j], amount=1.39 if who != "T" else 1.24)

    def lens(i, p, q, target, mm, f, pan=zero):
        take(i, p, q, target, mm, f, room.origin, pan)

    # Look across the panel at eye height. E and T flank Maya in the reverse.
    shots = {
        0: ((0.08, -0.63, 1.28), (0.035, -0.66, 1.26), (0, -0.896, 0.996), 41, 7),
        7: ((0.12, -0.54, 1.29), (0.014, -0.59, 1.312), (0, -1.57, 1.294), 37, 5),
        9: ((0.01, -0.8, 1.58), (0.12, -0.74, 1.56), (0.519, -0.01, 1.596), 53, 3.8),
        10: ((-0.21, 0.79, 2.225), (0.13, 0.5, 2.19), (0, -1.5, 1.38), 36, 7),
        11: ((-0.085, -0.91, 1.49), (-0.19, -0.78, 1.519), (-0.536, -0.05, 1.502), 57, 3.4),
        12: ((0.4, -1.01, 1.53), (0.33, -0.94, 1.54), (0.082, -0.174, 1.479), 50, 4),
        13: ((-0.6, 1.58, 2.05), (-0.22, 1.43, 1.94), (0, -0.47, 1.43), 30, 6.3),
        22: ((-0.58, -0.87, 1.54), (-0.41, -0.78, 1.52), (-0.074, -0.187, 1.48), 53, 3.6),
        26: ((-0.49, -0.796, 1.123), (-0.568, -0.789, 1.117), (-0.65, -1.065, 1.015), 43, 4),
        31: ((0.38, -0.97, 1.487), (0.46, -0.84, 1.501), (0.094, -0.176, 1.49), 53, 4),
        33: ((-0.09, -1.391, 1.546), (0.05, -1.44, 1.567), (0, 0, 1.466), 28, 7),
        40: ((-0.49, -0.9, 1.52), (-0.31, -0.85, 1.51), (-0.052, -0.19, 1.48), 54, 3.4),
        45: ((0.21, -0.909, 1.59), (0.052, -0.724, 1.6), (0.524, -0.013, 1.607), 57, 3.8),
        46: ((0.439, -0.77, 1.578), (0.468, -0.696, 1.581), (0.102, -0.174, 1.494), 52, 3.2),
        47: ((0.034, -0.477, 1.56), (0.067, -0.451, 1.563), (0.513, 0.025, 1.602), 46, 3.7),
        48: ((0.53, -0.668, 1.572), (0.413, -0.612, 1.556), (0.108, -0.154, 1.485), 48, 3.9),
        50: ((-0.19, -0.773, 1.544), (-0.063, -0.736, 1.535), (-0.545, -0.034, 1.505), 58, 3.7),
        51: ((-0.021, -0.602, 1.532), (0.096, -0.689, 1.558), (0.526, -0.01, 1.606), 56, 3.4),
        55: ((-0.085, -1.119, 1.468), (0.243, -0.957, 1.534), (0.046, -0.186, 1.485), 49, 3.5),
        58: ((-0.265, -0.875, 1.59), (-0.122, -0.756, 1.55), (-0.524, -0.049, 1.485), 60, 3.6),
        59: ((0.066, -0.49, 1.34), (-0.045, -0.642, 1.308), (0, -1.569, 1.29), 36, 6),
        65: ((0.029, -0.648, 1.441), (0.02, -0.64, 1.476), (0, -0.899, 1.019), 40, 11),
        66: ((0.104, -1.276, 1.573), (0.319, -1.169, 1.56), (0.302, -0.05, 1.523), 39, 6),
    }
    for i in UNITS["gallery"]:
        lens(
            i,
            *shots.get(
                i, ((-0.096, -0.556, 1.351), (0.091, -0.748, 1.406), (-0.571, -1.55, 1.321), 43, 4)
            ),
        )
