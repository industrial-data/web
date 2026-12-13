"""Shared mesh, lighting and movie units. Blender axes are X right, Y away, Z up."""

import bpy
import json
import random
from math import *
from mathutils import Vector as V, Euler
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
SRC = WORK / "original" / "source"
if not SRC.is_dir():
    SRC = ROOT.parents[1] / "three-points" / "source"
EDL = json.loads((SRC / "timeline.json").read_text())
scene = bpy.context.scene
rng = random.Random(1942)
U, pick = rng.uniform, rng.choice
zero = (0, 0, 0)


def add_soundtrack():
    stems = ROOT.parents[1] / "three-points" / "soundtrack" / "widescreen"
    strips = scene.sequence_editor_create().strips
    for channel, (name, filename) in enumerate([
        ("English dialogue", "dialogue-en.flac"),
        ("Music", "music.flac"),
        ("Plant ambience and effects", "effects.flac"),
        ("Scene effects", "scene-effects.flac"),
        ("Wait • suspense", "wait.flac"),
    ], 1):
        strips.new_sound(name, str(stems / filename), channel, 1)


def picture_review():
    """Scrub the finished graphics in Blender without burning them into camera renders."""
    movie = ROOT / "Three Points - Blender.mp4"
    if not movie.is_file():
        return
    # Share the five packed sounds and copy the cut markers. Keep the 3D sets in
    # the camera scene only, and use the video stream alone on channel six.
    review = scene.copy()
    review.name = "Three Points • Picture review"
    review.use_fake_user = True
    review.camera = None
    for collection in list(review.collection.children):
        review.collection.children.unlink(collection)
    review.render.resolution_y = 1080
    review.render.use_sequencer = True
    review.render.filepath = "//work/review/view-"
    review.view_settings.view_transform = "Standard"
    review.view_settings.look = "None"
    strip = review.sequence_editor.strips.new_movie("Finished picture", str(movie), 6, 1)
    assert strip.frame_duration == review.frame_end == 6720
    strip.filepath = "//" + movie.name
    review["edition"] = "English • East Quay I • finished picture and captions"
    review["editor"] = "Rebuild the model graphics with model-charts.cjs and finish.py"
    review.frame_set(146 * 24 + 1)
    return review


def short_review():
    """Keep the portrait edit on its own frame clock, with the Short's original mix."""
    movie = ROOT / "Three Points - Short.mp4"
    if not movie.is_file():
        return
    cuts = json.loads((SRC / "vertical/cuts.json").read_text())
    review = bpy.data.scenes.new("Three Points • Short review")
    review.use_fake_user = True
    review.render.fps = 24
    review.frame_start = 1
    review.frame_end = round(cuts[-1][0] * 24)
    review.render.resolution_x = 1080
    review.render.resolution_y = 1920
    review.render.resolution_percentage = 100
    review.render.use_sequencer = True
    review.render.filepath = "//work/short-review/view-"
    review.view_settings.view_transform = "Standard"
    review.sync_mode = "AUDIO_SYNC"
    for i, (start, name, *_) in enumerate(cuts[:-1], 1):
        review.timeline_markers.new(f"{i:02}   {name.upper()}", frame=round(start * 24) + 1)
    strips = review.sequence_editor_create().strips
    picture = strips.new_movie("Short picture", str(movie), 2, 1)
    audio = strips.new_sound("Short English mix", str(movie), 1, 1)
    assert picture.frame_duration == audio.frame_duration == review.frame_end
    picture.filepath = audio.sound.filepath = "//" + movie.name
    review["editor"] = "Rebuild the portrait graphics with short-charts.cjs and short.py"
    review.frame_set(50 * 24 + 1)
    return review


def frames(i):
    return round(EDL[i][0] * 24) + 1, round(EDL[i + 1][0] * 24)


def layer(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)


def obj(name, data=None, loc=zero, parent=None):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    o.parent = parent
    o.location = loc
    if data is None:
        o.empty_display_size = 0.06
    return o


def key(o, path, frame, value):
    setattr(o, path, value)
    o.keyframe_insert(data_path=path, frame=frame)


def color(hexcode):
    return tuple((int(hexcode[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def material(name, rgb, rough=0.44, metal=0, emit=0, grain=None, image=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n = t.nodes
    bs = n.get("Principled BSDF")
    inp = bs.inputs
    m.diffuse_color = (*color(rgb), 1)
    inp["Base Color"].default_value = m.diffuse_color
    inp["Metallic"].default_value = metal
    inp["Roughness"].default_value = rough
    if image:
        tex = n.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(image), check_existing=True)
        tex.location = (-640, 300)
        t.links.new(tex.outputs["Color"], inp["Base Color"])
    if emit:
        inp["Emission Color"].default_value = m.diffuse_color
        inp["Emission Strength"].default_value = emit
        if image:
            t.links.new(tex.outputs[0], inp["Emission Color"])
        m.cycles.emission_sampling = "NONE"
    if grain:
        scale, strength, distance = grain
        f = n.new("ShaderNodeTexNoise")
        f.location = (-710, -100)
        tc = n.new("ShaderNodeTexCoord")
        tc.location = (-960, -90)
        t.links.new(tc.outputs["Object"], f.inputs[0])
        f.inputs["Scale"].default_value = scale
        f.inputs["Detail"].default_value = 3
        b = n.new("ShaderNodeBump")
        b.location = (-400, -100)
        b.inputs["Strength"].default_value = strength
        b.inputs["Distance"].default_value = distance
        t.links.new(f.outputs[0], b.inputs["Height"])
        t.links.new(b.outputs[0], inp["Normal"])
    return m


def mesh(name, v, f, m, parent=None, loc=zero, smooth=False, sub=0, uv=None):
    d = bpy.data.meshes.new(name)
    d.from_pydata(v, [], f)
    if m:
        d.materials.append(m)
    if smooth:
        d.shade_smooth()
    if uv is not None:
        layer = d.uv_layers.new()
        layer.data.foreach_set("uv", [x for pair in uv for x in pair])
    o = obj(name, d, loc, parent)
    if sub:
        mod = o.modifiers.new("Finish", "SUBSURF")
        mod.levels = min(1, sub)
        mod.render_levels = sub
    return o


def grid(name, rows, m, parent=None, loop=True, sub=0):
    a, b = len(rows), len(rows[0])
    faces = []
    for j in range(a - 1):
        for i in range(b if loop else b - 1):
            p = j * b + i
            q = j * b + (i + 1) % b
            faces.append((p, q, q + b, p + b))
    return mesh(name, [p for row in rows for p in row], faces, m, parent, smooth=True, sub=sub)


def lathe(name, rings, m, parent=None, n=48, sub=0):
    rows = [
        [(x + a * cos(t * tau / n), y + b * sin(t * tau / n), z) for t in range(n)]
        for z, a, b, x, y in rings
    ]
    return grid(name, rows, m, parent, sub=sub)


def oval(name, c, r, m, parent=None, n=32):
    o = lathe(
        name,
        [
            (r[2] * sin(t), r[0] * cos(t), r[1] * cos(t), 0, 0)
            for t in [pi * (i / (n // 2) - 0.5) for i in range(n // 2 + 1)]
        ],
        m,
        parent,
        n,
    )
    o.location = c
    return o


def box(name, c, size, m, parent=None, bevel=0, rot=zero):
    x, y, z = [s * 0.5 for s in size]
    v = [(a, b, h) for h in (-z, z) for a, b in [(-x, -y), (x, -y), (x, y), (-x, y)]]
    o = mesh(
        name,
        v,
        [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
        m,
        parent,
        c,
    )
    o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("Rolled edge", "BEVEL")
        b.width = bevel
        b.segments = 3
        b.harden_normals = True
    return o


def strands(name, lines, r, m, parent=None, res=1):
    d = bpy.data.curves.new(name, "CURVE")
    d.dimensions = "3D"
    d.bevel_depth = r
    d.bevel_resolution = res
    d.materials.append(m)
    for line in lines:
        s = d.splines.new("POLY")
        s.points.add(len(line) - 1)
        for p, a in zip(s.points, line):
            p.co = (*a[:3], 1)
            if len(a) > 3:
                p.radius = a[3]
    return obj(name, d, zero, parent)


def tube(path, r, m, parent=None, name="Conduit"):
    return strands(name, [path], r, m, parent, 2)


def aim(o, target):
    o.rotation_euler = (V(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def lamp(loc, target, power, hue, size, parent=None, kind="AREA"):
    d = bpy.data.lights.new("Practical", kind)
    d.energy = power
    d.color = color(hue)
    if kind == "POINT":
        d.shadow_soft_size = size
    elif kind == "AREA":
        d.shape = "DISK"
        d.size = size
    else:
        d.angle = size
    o = obj("Light • " + hue, d, loc, parent)
    aim(o, target)
    return o


def palette():
    global steel, iron, black, chrome, gold, bulb, ice, red, navy, white, tape
    steel = material("Worn stainless", "a9b6bd", 0.29, 0.83, grain=(6, 0.12, 0.012))
    chrome = material("Chrome", "d9d4c7", 0.18, 0.92)
    iron = material("Cold iron", "485763", 0.39, 0.69)
    black = material("Bakelite", "121b22", 0.36, 0.1)
    gold = material("Safety paint", "dc8a26", 0.36, 0.37)
    bulb = material("Sodium", "ffac50", emit=16)
    ice = material("Fluorescent", "b5ecff", emit=8)
    red = material("Indicator", "ff3414", emit=5)
    navy = material("Coverall • twill", "1c3046", 0.72, grain=(1.8, 0.18, 0.45))
    white = material("Porcelain", "e4e6df", 0.33)
    tape = material("Retroreflective weave", "a6b0ad", 0.48, 0.28, grain=(2, 0.3, 0.2))


class Fabrication:
    """Batch fixed members into a single mesh with separate material slots."""

    def __init__(self):
        self.v = []
        self.f = []
        self.m = []
        self.slots = []

    def add(self, v, faces, m):
        k = len(self.v)
        self.v.extend(v)
        self.f.extend(tuple(k + j for j in face) for face in faces)
        if m not in self.slots:
            self.slots.append(m)
        self.m.extend([self.slots.index(m)] * len(faces))

    def rod(self, a, b, r, m, n=10):
        a, b = V(a), V(b)
        w = (b - a).normalized()
        u = w.orthogonal().normalized() * r
        v = w.cross(u)
        ring = [u * cos(t * tau / n) + v * sin(t * tau / n) for t in range(n)]
        self.add(
            [p + c for p in (a, b) for c in ring],
            [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
            + [tuple(reversed(range(n))), tuple(range(n, 2 * n))],
            m,
        )

    def block(self, c, size, m):
        x, y, z = [s * 0.5 for s in size]
        self.add(
            [
                (c[0] + a, c[1] + b, c[2] + h)
                for h in (-z, z)
                for a, b in [(-x, -y), (x, -y), (x, y), (-x, y)]
            ],
            [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            m,
        )

    def finish(self, name, parent=None):
        o = mesh(name, self.v, self.f, None, parent)
        for m in self.slots:
            o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", self.m)
        return o
