"""Blender background QA for the standalone project."""

from pathlib import Path
import bpy
import json

root = Path(__file__).resolve().parent
s = bpy.context.scene
edl = json.loads((root / "work/original/source/timeline.json").read_text())
assert len(s.timeline_markers) == 59
assert sorted(m.frame for m in s.timeline_markers) == [round(c[0] * 24) + 1 for c in edl[:-1]]
assert (s.frame_start, s.frame_end, s.render.fps) == (1, 6720, 24)
assert s.camera and s.render.engine == "CYCLES"
assert all(i.packed_file for i in bpy.data.images if i.source == "FILE")
strips = sorted(s.sequence_editor.strips, key=lambda strip: strip.channel)
stem_names = ["dialogue-en.flac", "music.flac", "effects.flac", "scene-effects.flac", "wait.flac"]
assert [strip.channel for strip in strips] == [1, 2, 3, 4, 5]
for strip, name in zip(strips, stem_names):
    assert Path(strip.sound.filepath).name == name and strip.sound.packed_file
    assert strip.frame_start == 1 and strip.frame_duration == 6720
    assert not strip.mute and strip.volume == 1
assert not s.render.use_sequencer

# A small pan across the +/-180 degree boundary must never spin the camera.
for row, next_row in zip(edl, edl[1:]):
    first = round(row[0] * 24) + 1
    last = round(next_row[0] * 24)
    previous = None
    for quarter in range(5):
        f = first + round((last - first) * quarter / 4)
        s.frame_set(f)
        angle = tuple(s.camera.rotation_euler)
        if previous is not None:
            assert max(abs(a - b) for a, b in zip(angle, previous)) < 0.6, (row[1], f)
        previous = angle
print("Verified continuous camera angles within all 59 shots")
for frame in [1, 144, 517, 2726, 4156, 5619, 5735, 6346, 6720]:
    s.frame_set(frame)
    print("Scene sample", frame, tuple(round(v, 3) for v in s.camera.location), s.camera.data.lens)
print(
    "Verified", len(s.objects), "objects,", len(s.timeline_markers), "cuts and five packed stems"
)

# Read the actual characters enabled for rendering, independently of the
# simulated value. Decode the mechanical angle against the 270 degree scale.
from math import degrees
from mathutils import Vector

digits = [o for o in s.objects if o.name.startswith("PT701[")]
assert digits and len([o for o in s.objects if o.name.startswith("Vapour • tray")]) == 340
dial = s.objects["Bourdon indicator"]
values = []
for f in range(round(24 * edl[35][0]) + 1, round(24 * edl[39][0]) + 1):
    s.frame_set(f)
    fields = [" "] * 6
    for o in digits:
        if not o.hide_render:
            slot = o["column"]
            assert fields[slot] == " ", (f, slot)
            fields[slot] = o.data.body
    digital = float("".join(fields))
    analog = 100 - degrees(dial.rotation_euler.z) / 6.75
    assert abs(digital - analog) < 0.0001, (f, digital, analog)
    values.append(digital)
assert values[0] == 100 and values[-1] == 91.98 and sorted(values, reverse=True) == values
print("Matched needle and LCD on", len(values), "frames", values[0], values[-1])
for label in (
    "OH • overhead vapour to condenser",
    "Condensate to accumulator",
    "Flooded suction",
    "RF • pumped reflux",
    "Bottoms circulation",
    "Two-phase return",
    "Unit 07 • curved shell and sight opening",
    "Meniscus • capillary waves",
):
    assert label in s.objects, label
for i in [1, 3, 8, 18, 53, 54, 55, 56, 57, 58]:
    group = [o for o in s.objects if o.name.startswith("Deck PPE" if i >= 54 else "Outdoor PPE")]
    assert len(group) == 2
    for f in (round(24 * edl[i][0]) + 1, round(24 * edl[i + 1][0])):
        s.frame_set(f)
        for gear in group:
            assert (gear.scale.x > 0.9) == (i in (1, 3) or i >= 54)
            assert sum(o.name.startswith("Earmuff shell") for o in gear.children) == 2
            if i == 56 or i == 58 and f == 6720:
                view = gear.matrix_world.to_quaternion() @ Vector((0, -1, 0))
                toward = (s.objects["Sun"].location - gear.matrix_world.translation).normalized()
                assert view.dot(toward) > 0.95, (i, gear.name, view.dot(toward))
print("Verified Unit 07 equipment, PPE changes and final sightlines")
