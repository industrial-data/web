"""Reopen the packed project and check the actual camera, rigid parts and cache."""

import bpy, sys
import numpy as np
from pathlib import Path
from math import hypot, tau
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import *
from soundtrack import FILM, STEMS, TRACKS
import csv

s = bpy.context.scene
objects = s.objects
assert (s.frame_start, s.frame_end, s.render.fps) == (1, 9408, 24)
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
    assert strip.frame_start == 1 and strip.frame_duration == 9408
    assert strip.volume == 1 and not strip.mute and not strip.sound.packed_file
    assert strip.sound.filepath == "//soundtrack/" + filename
    assert Path(bpy.path.abspath(strip.sound.filepath)).samefile(STEMS / filename)
review = bpy.data.scenes.get("The Fourth Point • Picture review")
if FILM.is_file():
    assert review, "Rebuild the project after the screening encode to link the finished picture"
if review:
    assert not review.objects and review.render.use_sequencer
    layers = sorted(review.sequence_editor.strips, key=lambda strip: strip.channel)
    assert len(layers) == 6 and layers[-1].type == "MOVIE"
    assert layers[-1].filepath == "//" + FILM.name
    assert all(layer.frame_start == 1 and layer.frame_duration == 9408 for layer in layers)
    assert all(a.sound == b.sound and a.channel == b.channel for a, b in zip(strips, layers))
print("Verified five linked soundtrack stems", flush=True)
cut = bpy.data.scenes["The Fourth Point • Clean cut"]
picture = sorted(
    (x for x in cut.sequence_editor.strips if x.type != "SOUND"), key=lambda x: x.frame_final_start
)
assert len(picture) == 103
trims = json.load(open(HERE / "assets/reel.json"))
for i, item in enumerate(picture):
    a, b = span(i)
    assert (item.frame_final_start, item.frame_final_end) == (a, b + 1)
    if i in STOCK:
        assert item.type == "MOVIE" and item.filepath == "//assets/East Quay selects.mp4"
        assert (item.frame_offset_start, item.frame_final_duration) == tuple(trims[str(i)])
        assert Path(bpy.path.abspath(item.filepath)).is_file()
    else:
        assert item.type == "SCENE" and item.scene == s and item.scene_input == "CAMERA"
assert not any(
    o.name.startswith(("Tom Ellis", "Maya Ellis", "Elena Marín", "Ruth Shaw")) for o in objects
)
assert objects["Leo Grant"].data.shape_keys
print(
    len(STOCK),
    "archived takes and",
    len(GENERATED),
    "new Blender shots, all edit points intact",
    flush=True,
)
tank = objects["T-04 • 40 000 L working"]
barrel = np.pi * (tank["id_m"] / 2) ** 2 * tank["straight_m"]
assert barrel > tank["working_l"] * 0.001 == 40 and tank["inventory_l"] == 0
print("Straight wall volume", barrel, "m³, inventory zero")
trace = []
for i in [37, 77]:
    a, b = span(i)
    for f in range(a, b + 1):
        s.frame_set(f)
        row = []
        for j in (0, 1):
            rotation = objects["Set point " + str(j + 1)].rotation_euler.y
            actual = (np.degrees(rotation) + 132) / 264 * 4 + RANGES[j][0]
            vals = [
                o.data.body
                for o in objects
                if o.name.startswith(f"X{j + 1} LCD ") and o.scale.x > 0.5
            ]
            assert len(vals) == 1, (f, j, vals)
            val = settings(i, f)[j]
            assert abs(actual - val) < 1e-5 and vals == [f"{val:+.2f}"], (f, j, actual, val, vals)
            row.extend([round(actual, 6), vals[0]])
        trace.append([i, f, *row])
    print(i, trace[-1], flush=True)
assert np.allclose(settings(37, span(37)[1]), RESULTS["points"][0][:2])
assert np.allclose(settings(77, span(77)[0]), RESULTS["points"][2][:2])
assert np.allclose(settings(77, span(77)[1]), RESULTS["candidates"][RESULTS["chosen"]][:2])
assert RESULTS["points"][1][0] == RESULTS["candidates"][RESULTS["chosen"]][0]
with open(CACHE / "dial-audit.csv", "w") as stream:
    writer = csv.writer(stream)
    writer.writerow(["shot", "frame", "X1 needle", "X1 display", "X2 needle", "X2 display"])
    writer.writerows(trace)
for i, n in [(33, 0), (38, 1), (39, 2), (40, 3), (80, 4), (81, 4), (83, 4)]:
    for f in span(i):
        s.frame_set(f)
        shown = [j for j in range(1, 5) if objects[f"Pilot sample 0{j}"].scale.x > 0.99]
        assert shown == list(range(1, n + 1))
        assert all(abs(objects[f"Pilot sample 0{j}"].location.z - 7) < 1e-6 for j in shown)
        if i == 81:
            assert objects["Lab • done"].scale.x == 1
        if i < 81:
            assert objects["Lab • done"].scale.x < 0.01
print("Rack and lab reveal verified")
from linkage import helix, WIRE, EYE, L, B, HALF

trace = []
ring = objects["Split ring • spring steel"]
mag = objects["Archive key • EQ04"]
tag = objects["Enamel fob • 04"]
hand = objects["Leo • index"]
wire = helix()
opening, dolly = [], []
for i in [0, 91]:
    for f in range(span(i)[0], span(i)[1] + 1):
        s.frame_set(f)
        if i == 0:
            opening.append(np.stack([np.array(o.matrix_world) for o in (ring, mag, tag)]))
            dolly.append(np.array(s.camera.matrix_world.translation))
        rot = np.array(ring.rotation_euler.to_matrix())
        path = wire @ rot.T + np.array(ring.location)
        gap = [float(path[:, 2].min() - WIRE)]
        for obj, offset, d in [(mag, L, -HALF), (tag, -B, HALF)]:
            orientation = np.array(obj.rotation_euler.to_matrix())
            eye = np.array(obj.location) + orientation @ np.array([offset, 0, EYE])
            assert np.linalg.norm(eye - (np.array(ring.location) + rot[:, 0] * d)) < 1e-6
            x, y, z = ((path - eye) @ orientation).T
            radius = np.hypot(x, z)
            gap.append(float(np.hypot(radius - 0.00392, y).min() - 0.00092 - WIRE))
        assert min(gap) > 0, (f, gap)
        trace.append(
            [
                f,
                *[round(x * 1000, 4) for x in gap],
                *[round(np.degrees(o.rotation_euler.z), 3) for o in [mag, ring, tag]],
            ]
        )
        if i == 91 and f >= span(91)[0] + 8:
            centre = tag.location + Vector((0, 0, 0.00402))
            assert np.linalg.norm(np.array(hand.location - centre)[:2]) < 0.009
            assert abs(hand.location.z - 0.0073 - centre.z) < 0.00025
assert np.ptp(np.stack(opening), axis=0).max() < 1e-7, "Key assembly moved during opening"
travel = np.linalg.norm(np.diff(dolly, axis=0), axis=1)
assert np.all(travel > 1e-7), "Camera held during opening"
print(f"Key assembly stationary for {len(opening)} frames. Camera travel {travel.sum()*1000:.2f} mm.")
with open(CACHE / "linkage.csv", "w") as stream:
    writer = csv.writer(stream)
    writer.writerow(
        [
            "frame",
            "wire to desk mm",
            "wire to key eye mm",
            "wire to tag eye mm",
            "key yaw deg",
            "ring yaw deg",
            "tag yaw deg",
        ]
    )
    writer.writerows(trace)
print("Minimum wire gaps in mm", np.min(trace, axis=0)[1:4], flush=True)
for f in span(67):
    s.frame_set(f)
    assert (
        abs(objects["Cabinet 04 • 3"].location.y - (-0.021 if f == span(67)[0] else -0.341)) < 1e-5
    )
print("Drawer travel and key contact verified")
sys.path.insert(1, str(FIRST))
from estuary import attitude, start, speed, waves

sea = objects["Flood tide"]
assert sea.data.shape_keys and len(sea.data.shape_keys.key_blocks) == 21
heights = []
for i in UNITS["river"]:
    for f in range(span(i)[0], span(i)[1] + 1):
        s.frame_set(f)
        boat = objects["East Quay • passenger ferry"]
        pos, angles = attitude(f)
        assert np.allclose(boat.location, pos, atol=0.00001)
        assert np.allclose(boat.rotation_euler, angles, atol=0.00001)
        assert abs(sea.location.x - sail(f)) < 0.0001
        assert abs(objects["Current • tidal drift"].location.x - speed * (f - start) / 24) < 0.0001
        heights.append(pos[2])
        for j, (_, _, _, _, w) in enumerate(waves()):
            for name, trig in [("cos", math.cos), ("sin", math.sin)]:
                expected = trig(w * (f - start) / 24)
                actual = sea.data.shape_keys.key_blocks[f"Wave {j + 1:02d} • {name}"].value
                assert abs(actual - expected) < 1e-5, (f, j, actual, expected)
print("River wave phases, current and heave verified", min(heights), max(heights), flush=True)
for i in sorted(GENERATED):
    old = None
    for f in range(span(i)[0], span(i)[1] + 1, max(1, (span(i)[1] - span(i)[0]) // 8)):
        s.frame_set(f)
        rot = s.camera.rotation_euler.copy()
        if old is not None:
            assert max(abs(u - v) for u, v in zip(rot, old)) < 0.56, (i, f)
        old = rot
print("Camera continuity checked", flush=True)
if review:
    bpy.context.window.scene = review
    bpy.ops.sound.mixdown(
        filepath=str(CACHE / "review.wav"),
        container="WAV",
        codec="PCM",
        format="S16",
        split_channels=False,
    )
