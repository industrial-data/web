"""Common shop details and the source display atlas."""

from stage import *
from plan import *


def state(o, windows):
    for start, end in windows:
        for t, visible in [(start - 1, False), (start, True), (end, True), (end + 1, False)]:
            key(o, "scale", t, (1 if visible else 0.000001,) * 3)


def text3(s, pos, size, mat, root, flat=False):
    data = bpy.data.curves.new(s, "FONT")
    data.body = s
    data.size = size
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.materials.append(mat)
    o = obj(s, data, pos, root)
    if not flat:
        o.rotation_euler.x = pi / 2
    return o


def rod(x, y, z1, z2, r, m, parent, name="Shell", n=64):
    return lathe(
        name,
        [(z, rad, rad, x, y) for z, rad in [(z1, 0), (z1, r), (z2, r), (z2, 0)]],
        m,
        parent,
        n=n,
    )


def hoop(x, y, z, r, d, m, parent, name="Ring"):
    return lathe(
        name,
        [
            (z + d * sin(t * tau / 12), r + d * cos(t * tau / 12), r + d * cos(t * tau / 12), x, y)
            for t in range(13)
        ],
        m,
        parent,
        n=80,
    )


def front(x, y, z, l, r, m, parent, name="Seat", n=64):
    o = rod(0, 0, 0, l, r, m, parent, name, n)
    o.rotation_euler.x = pi / 2
    o.location = (x, y, z)
    return o


def atlas(name, emit=1.5):
    return material(name, "ffffff", 0.53, emit=emit, image=HERE / f"assets/{name}.png")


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
