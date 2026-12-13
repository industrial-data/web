"""Reopen the packed project and check the actual camera, rigid parts and cache."""

import bpy, sys
import numpy as np
from pathlib import Path
from math import hypot, tau
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import *
from soundtrack import FILM, STEMS, TRACKS
from clearance import clearance, bridges
from balance import measure
import csv

s = bpy.context.scene
objects = s.objects
assert (s.frame_start, s.frame_end, s.render.fps) == (1, 8928, 24)
assert (s.render.resolution_x, s.render.resolution_y) == (1920, 810)
assert s.render.engine == "CYCLES" and not s.render.use_sequencer
assert [m.frame for m in sorted(s.timeline_markers, key=lambda m: m.frame)] == [
    c + 1 for c in CUTS[:-1]
]
assert all(image.packed_file for image in bpy.data.images if image.source == "FILE")

strips = sorted(s.sequence_editor.strips, key=lambda strip: strip.channel)
assert len(strips) == len(TRACKS)
for channel, (strip, (_, filename)) in enumerate(zip(strips, TRACKS), 1):
    assert strip.type == "SOUND" and strip.channel == channel
    assert strip.frame_start == 1 and strip.frame_duration == 8928
    assert strip.volume == 1 and not strip.mute and not strip.sound.packed_file
    assert strip.sound.filepath == "//soundtrack/" + filename
    assert Path(bpy.path.abspath(strip.sound.filepath)).samefile(STEMS / filename)
review = bpy.data.scenes.get("Ten High • Picture review")
if review:
    assert not review.objects and review.render.use_sequencer
    layers = sorted(review.sequence_editor.strips, key=lambda strip: strip.channel)
    assert len(layers) == 6 and layers[-1].type == "MOVIE"
    assert layers[-1].filepath == "//" + FILM.name
    assert all(layer.frame_start == 1 and layer.frame_duration == 8928 for layer in layers)
    assert all(a.sound == b.sound and a.channel == b.channel for a, b in zip(strips, layers))
print("Verified five linked soundtrack stems", flush=True)
assert len([o for o in objects if o.name.startswith("Paddle")]) == 18
rotor = objects["D • rotor"]
cake = objects["Wet cake • 10500 parcels"]
keys = cake.data.shape_keys
assert len(keys.key_blocks) == STATES and len(cake.data.vertices) == 10500
assert not keys.use_relative
source = np.fromfile(CACHE / "paste.bin", dtype="<f4").reshape((STATES, 10500, 4))
radii = np.empty(10500, dtype=np.float32)
cake.data.attributes["parcel_radius"].data.foreach_get("value", radii)
original = np.fromfile(CACHE / "cohesive.bin", dtype="<f4").reshape((216, 10500, 4))
assert np.array_equal(radii, original[0, :, 3])
assert np.array_equal(source[:, :, 3], np.broadcast_to(original[0, :, 3], (STATES, 10500)))
assert not np.array_equal(source[0, :, 0], original[0, :, 0])
ties = np.fromfile(CACHE / "ties.bin", dtype="<i4").reshape((-1, 3))
visible, strain = bridges(source, ties)
necks = objects["Wet cake • tensile bridges"]
assert len(necks.data.shape_keys.key_blocks) == STATES
assert np.bincount(visible[:, 0], minlength=STATES).min() > 0
assert strain.max() > 2
print(
    "Filament samples from live tensile contacts",
    len(visible),
    "largest length ratio",
    float(strain.max()),
    flush=True,
)
co = np.empty(31500, dtype=np.float32)
for j, block in enumerate(keys.key_blocks):
    block.data.foreach_get("co", co)
    pts = co.reshape(-1, 3)
    assert (
        np.array_equal(pts[:, 0], source[j, :, 0])
        and np.array_equal(pts[:, 1], source[j, :, 2])
        and np.array_equal(pts[:, 2], source[j, :, 1])
    )
print(
    "Checked all packed centres and original radius values",
    len(radii),
    int((radii > 0).sum()),
    flush=True,
)


# Test the actual evaluated paddle corners relative to the shaft, not just its nominal radius.
def family(name):
    return [o for o in objects if o.name.startswith(name)]


assert len(family("Saddle • load pad")) == 2
for pad in family("Saddle • load pad"):
    radius = [hypot(v.co.y, v.co.z - 1.48) for v in pad.data.vertices]
    assert min(radius) < 0.932 and max(radius) > 0.950
assert len(family("Amber glass")) == 21
for vial in family("Amber glass"):
    assert abs(vial.matrix_world.translation.z - 0.004) < 0.00001
    assert (
        abs(
            max(abs(v.co.x) for v in vial.data.vertices) * vial.matrix_world.to_scale().x - 0.011375
        )
        < 1e-6
    )
    assert (
        abs(max(v.co.z for v in vial.data.vertices) * vial.matrix_world.to_scale().z - 0.075) < 1e-6
    )

# Independently re-evaluate the packed, unmasked charge at every solver
# state. Use an arbitrary common density and report mass relative to state 0.
profile = json.loads((CACHE / "balance.json").read_text())
target = profile["target"]
assert target == 3.40
mass = (source[:, :, 3].astype(float) ** 3).sum(axis=1)
assert np.all(mass == mass[0])
assert rotor.scale.y == -1
control = cake.modifiers[0].node_group.nodes["Volume control"].inputs[1]
state_frames = {i: [] for i in range(STATES)}
for i in sorted(INTERNAL):
    for frame in range(span(i)[0], span(i)[1] + 1):
        state_frames[cache_frame(i, frame)].append(frame)
assert all(state_frames.values())
audit = []
for state, cuts in state_frames.items():
    frame = cuts[0]
    s.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    surface = cake.evaluated_get(graph).data
    xyz = np.empty((len(surface.vertices), 3), np.float32)
    assert len(xyz) > 10000
    surface.vertices.foreach_get("co", xyz.ravel())
    assert np.max(np.hypot(xyz[:, 1], xyz[:, 2] - 1.48)) < 0.856
    assert np.max(np.abs(xyz[:, 0])) < 2.031
    litres = measure(surface) * 1000
    deviation = 100 * (litres / (1000 * target) - 1)
    assert abs(deviation) < 0.1, (state, frame, litres, deviation)
    audit.append(
        [state, " ".join(map(str, cuts)), len(radii), mass[state] / mass[0], litres, deviation]
    )
    if state % 40 == 0:
        print(
            "State",
            state,
            "mass ratio",
            audit[-1][3],
            "surface volume L",
            round(litres, 4),
            flush=True,
        )
(HERE / "assets").mkdir(exist_ok=True)
with (HERE / "assets" / "mass-balance.csv").open("w") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        [
            "solver_state",
            "blender_frames",
            "parcels",
            "relative_mass",
            "closed_surface_L",
            "error_percent",
        ]
    )
    writer.writerows(audit)
print(
    "Actual volume range L",
    min(x[4] for x in audit),
    max(x[4] for x in audit),
    "peak error %",
    max(abs(x[5]) for x in audit),
    flush=True,
)
# Avoid re-meshing the surface when only testing rigid transforms and key times.
cake.modifiers[0].show_viewport = False
s.frame_set(span(14)[0])
yy, zz = -source[:, :, 2], source[:, :, 1] - 1.48
# Centre constraints use a 0.1 mm projection tolerance. The drawn surface is
# constrained separately in Geometry Nodes and evaluated directly above.
assert np.all(np.hypot(yy, zz) + radii <= 0.8561)
assert np.all(abs(source[:, :, 0]) + radii <= 2.0311)
minimum = min(clearance(p[:, :3], i).min() for i, p in enumerate(source))
assert minimum > 0, minimum
assert len(family("Scraper • countersunk heads")) == 18
print("Positive section margins at all 3654000 centres, minimum", minimum, flush=True)
h = source[:, :, 1]
raised = np.maximum.accumulate(h, axis=0) > 1.75
returned = (raised & (h < 1.28)).any(axis=0).sum()
resting = ((0.856 - np.hypot(yy, zz) - source[:, :, 3] < 0.0005) & (h < 1)).sum(axis=1).min()
assert returned > 0 and resting > 0
print(
    "Verified support contacts, 21 vials and 18 swept paddles. Bed paths lifted and returned",
    returned,
    flush=True,
)
assert len(family("Removable section")) == 4
assert len(family("Axle ")) == 5
assert len(family("Helmet band")) == 10
for o in family("PPE •"):
    assert sum(c.name.startswith("Earmuff shell") for c in o.children) == 2
    assert sum(c.name.startswith("Eye protection") for c in o.parent.children) == 2
    assert sum(c.name.startswith("Helmet band") for c in o.children) == 1
for i in range(74):
    a, b = span(i)
    prev = None
    for f in (a, round(a + (b - a) * 0.25), middle(i), round(a + (b - a) * 0.75), b):
        s.frame_set(f)
        angle = tuple(s.camera.rotation_euler)
        if prev is not None:
            assert max(abs(u - v) for u, v in zip(prev, angle)) < 0.6, (f, angle, prev)
        prev = angle
        if i in UNITS["hall"]:
            assert all(o.hide_render == (i in INTERNAL) for o in family("Removable section"))
            assert cake.hide_render == necks.hide_render == (i not in INTERNAL)
            if i == 63:
                assert all(
                    o.matrix_world.translation.y < -1.685 and o.scale.x > 0.9
                    for o in family("PPE •")
                    if o.users_collection[0].name.startswith("22")
                )
        if i in (7, 59):
            states = sorted(family("Station • 3"), key=lambda o: o.name)
            assert [o.scale.x > 0.9 for o in states] == [i == 7, i == 59]
        if i in (1, 3, 60, 68, 70):
            n = "31" if i == 1 else "32" if i in (3, 60) else "34"
            crew = [o for o in family("PPE •") if o.users_collection[0].name.startswith(n)]
            assert len(crew) == (1 if n == "32" else 2) and all(o.scale.x > 0.9 for o in crew)
        if i in (68, 70) and f == middle(i):
            p, q = crew
            for actor, other in ((p, q), (q, p)):
                gaze = actor.matrix_world.to_quaternion() @ Vector((0, -1, 0))
                target = (
                    other.matrix_world.translation - actor.matrix_world.translation
                ).normalized()
                assert gaze.dot(target) > 0.86, (actor.name, gaze.dot(target))
print("Verified 74 camera ranges, PPE, QC states and inspection separation", flush=True)
max_rad = max_x = 0
n = 0
for i in sorted(INTERNAL):
    a, b = span(i)
    offset = START_STATE[i]
    for f in range(a, b + 1):
        s.frame_set(f)
        j = offset + f - a
        assert abs(control.default_value - profile["factors"][j]) < 1e-5, (i, j)
        assert abs(necks.data.shape_keys.eval_time - 10 * j) < 0.003
        assert abs(keys.eval_time - 10 * j) < 0.003, (i, f, keys.eval_time)
        assert abs(rotor.rotation_euler.x - tau * 8.01 * j / (60 * 24)) < 1e-5
        assert (s.camera.location - rotor.matrix_world.translation).yz.length > 0.94
        if n == 0:
            graph = bpy.context.evaluated_depsgraph_get()
            components = [
                o
                for o in objects
                if o.parent and o.parent.parent == rotor and o.type in ("MESH", "CURVE")
            ]
            for paddle in components:
                obj = paddle.evaluated_get(graph)
                geometry = obj.to_mesh()
                for pt in geometry.vertices:
                    v = obj.matrix_world @ pt.co - rotor.matrix_world.translation
                    max_rad = max(max_rad, hypot(v.y, v.z))
                    max_x = max(max_x, abs(v.x))
                obj.to_mesh_clear()
        n += 1
assert max_rad < 0.856 and max_x < 2.031
print(
    "Matched solver and shaft on",
    n,
    "frames. Radial and axial minimum shell gaps in mm",
    round(1000 * (0.856 - max_rad), 2),
    round(1000 * (2.031 - max_x), 2),
    flush=True,
)
for f in range(CUTS[61] + 1, CUTS[62] + 1):
    s.frame_set(f)
    d = -objects["Tractor and box trailer"].location.x
    for axle in family("Axle "):
        assert abs(axle.rotation_euler.y + d / 0.53) < 1.0e-5
        assert abs(axle.matrix_world.translation.z - 0.51) < 1.0e-5
s.frame_set(middle(73))
assert objects["Tractor and box trailer"].location.x < -100
print(
    "Five wheel sets follow travel. Packed",
    len(objects),
    "objects,",
    strips[0].frame_duration,
    "sound frames.",
    flush=True,
)
