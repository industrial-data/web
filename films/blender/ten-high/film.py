"""Assemble the alternate English picture with the original East Quay stage and cast."""

from pathlib import Path
import sys, os

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import *

sys.path.insert(1, str(FIRST))
import stage

stage.EDL = TIMELINE
stage.frames = span
from stage import *

assert bpy.app.background and not bpy.data.filepath
bpy.ops.wm.read_factory_settings(use_empty=True)
stage.scene = scene = bpy.context.scene
scene.name = "Ten High • East Quay II"
scene.world = bpy.data.worlds.new("Estuary skies")
scene.frame_start, scene.frame_end = 1, CUTS[-1]
scene.unit_settings.system = "METRIC"
r = scene.render
r.fps = 24
r.engine = "CYCLES"
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 810, 100
r.image_settings.file_format = "JPEG"
r.image_settings.quality = 98
r.use_persistent_data = True
r.use_sequencer = False
r.filepath = "//work/full/view-"
c = scene.cycles
c.samples = 32
c.use_adaptive_sampling = False
c.use_denoising = True
c.max_bounces = 4
c.diffuse_bounces = 1
c.glossy_bounces = 2
c.volume_bounces = 0
c.sample_clamp_indirect = 3
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
stage.palette()
import plant

layer("00  /  Scope • East Quay")
# Translate Film I's lighting cues into the first shift and the evening.
plant.frames = lambda i: span({48: 44, 51: 60, 54: 67}[i])
plant.world()
plant.frames = span
camera = obj("East Quay • 2.37:1", bpy.data.cameras.new("Scope"))
camera.data.clip_start = 0.004
camera.data.clip_end = 315
dof = camera.data.dof
dof.use_dof = True
dof.aperture_blades = 9
dof.aperture_ratio = 1.18
scene.camera = camera
unit = os.getenv("UNIT", "all")
used = set()


def take(index, start, end, target, lens, stop=4, offset=zero, pan=zero, focus=None):
    assert index not in used
    used.add(index)
    first, last = span(index)
    scene.timeline_markers.new("%02d   %s" % (index, TIMELINE[index][1].upper()), frame=first)
    previous = None
    for j in range(9):
        t = first + round((last - first) * j / 8)
        u = (t - first) / (last - first)
        u = 0.7 * u + 0.3 * u * u * (3 - 2 * u)
        p = V(offset) + V(start).lerp(V(end), u)
        q = V(offset) + V(target) + V(pan) * u
        key(camera, "location", t, p)
        rot = (q - p).to_track_quat("-Z", "Y")
        direction = rot.to_euler("XYZ", previous) if previous is not None else rot.to_euler()
        if previous is not None:
            assert max(abs(a - b) for a, b in zip(direction, previous)) < 0.55, index
        previous = direction
        key(camera, "rotation_euler", t, direction)
        key(camera.data, "lens", t, lens)
        key(
            dof,
            "focus_distance",
            t,
            (q - p).length if focus is None else (V(offset) + V(focus) - p).length,
        )
        key(dof, "aperture_fstop", t, stop)


for name, shots in UNITS.items():
    if unit in ("all", name):
        rng.seed(1942 + list(UNITS).index(name))
        __import__(name).build(take)
        assert used.issuperset(shots), set(shots) - used
if unit == "all":
    assert len(used) == 74
    scene["editor"] = "Original English compositor • run finish.py after rendering"
    scene.frame_set(134)
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.region_3d.view_perspective = "CAMERA"
            space.overlay.show_overlays = False
            space.shading.color_type = "MATERIAL"
            space.shading.show_cavity = True
            space.shading.show_object_outline = False
else:
    scene.frame_set(middle(UNITS[unit][0]))
bpy.ops.file.pack_all()
if unit == "all":
    # Pack the existing textures first. Keep the five audio files replaceable.
    from sound_strips import add_soundtrack

    add_soundtrack(scene)
dest = HERE / "Ten High.blend" if unit == "all" else CACHE / (unit + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True, relative_remap=False)
print("Saved", dest, len(used), "shots", len(scene.objects), "objects", flush=True)
