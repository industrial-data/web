"""Build the English picture edit, including all cut boundaries, from the checked-in EDL."""

import os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
for mod in ["stage", "plant", "cast", "room", "gauge", "process", "deck", "fluid"]:
    sys.modules.pop(mod, None)
from stage import *
import stage


def init():
    if bpy.data.filepath or bpy.data.is_dirty and not bpy.app.driver_namespace.get("film_folder"):
        raise RuntimeError("Start a fresh Blender session before building")
    if not bpy.app.background and (
        bpy.app.driver_namespace.get("film_folder") != str(ROOT)
        or set(o.name for o in scene.objects) != {"Camera", "Cube", "Light"}
    ):
        raise RuntimeError("Use connect.py in a new factory-startup session only")
    for o in list(scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    scene.timeline_markers.clear()
    scene.world = bpy.data.worlds.new("Estuary skies")
    scene.name = "Three Points • East Quay"
    scene.frame_start = 1
    scene.frame_end = 6720
    scene.render.fps = 24
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 2
    scene.cycles.volume_bounces = 0
    scene.cycles.use_denoising = True
    scene.cycles.sample_clamp_indirect = 3
    scene.cycles.use_adaptive_sampling = False
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 810
    scene.render.resolution_percentage = 100
    scene.render.use_persistent_data = True
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 98
    scene.render.filepath = str(WORK / "frames" / "view-")
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    stage.palette()


init()
from plant import *

layer("00  /  Camera • weather")
world()
camera = obj("35 mm • East Quay", bpy.data.cameras.new("Scope"))
camera.data.clip_start = 0.006
camera.data.clip_end = 560
camera.data.dof.use_dof = True
camera.data.dof.aperture_blades = 9
camera.data.dof.aperture_ratio = 1.18
scene.camera = camera


def take(index, start, end, target, lens, stop=4, offset=zero, pan=zero):
    first, last = frames(index)
    scene.timeline_markers.new("%02d   %s" % (index + 1, EDL[index][1].upper()), frame=first)
    # Carry Euler continuity within each shot when a lens tracks across 180 degrees.
    previous = None
    for k in range(5):
        u = k * 0.25
        t = first + round((last - first) * u)
        p = V(offset) + V(start).lerp(V(end), u)
        q = V(offset) + V(target) + V(pan) * u
        key(camera, "location", t, p)
        quat = (q - p).to_track_quat("-Z", "Y")
        direction = quat.to_euler("XYZ", previous) if previous is not None else quat.to_euler()
        if previous is not None:
            assert max(abs(a - b) for a, b in zip(direction, previous)) < 0.6, index
        key(camera, "rotation_euler", t, direction)
        previous = direction
        key(camera.data, "lens", t, lens)
        key(camera.data.dof, "focus_distance", t, (q - p).length)
        key(camera.data.dof, "aperture_fstop", t, stop)


part = os.getenv("UNIT", "all")
if part in ("yard", "deck", "all"):
    yard()
if part in ("yard", "all"):
    shots = {
        "quay": ((-16, -78, 22), (-9, -66, 20), (-2, 0, 21), 26),
        "look": ((-4, -18, 2), (0.4, -14, 2), (0, 0, 21), 24),
        "road": ((0.3, -31, 2), (-0.6, -21, 1.5), (-1, 0, 6), 25),
        "rails": ((3.42, -20, 4), (3.3, -12, 4.7), (3, -1, 5), 31),
        "drum": ((16, -28, 25), (11, -21, 26), (0, 0, 20), 41),
        "crown": ((-9, -17, 41), (-3, -16, 40), (-2, 0, 35.6), 27),
        "inlet": ((-3, -31, 2.4), (-2, -24, 2.5), (-4, -10, 3.8), 34),
        "blue": ((12, -19, 39), (7, -17, 38), (-3, 0, 28), 30),
        "shift": ((30, -56, 31), (20, -46, 25), (-3, 0, 18), 37),
        "wake": ((-2.2, -26, 2.1), (-1.3, -22, 2.4), (0, 0, 22), 28),
        "sun": ((-18, -89, 33), (-13, -81, 30), (-4, 0, 19), 34),
        "closing": ((-19, -61, 24), (-23, -81, 29), (-5, 0, 20), 40),
    }
    for i in sorted(OUT - DECK):
        take(i, *shots[EDL[i][1]])
if part in ("deck", "all"):
    rng.seed(1971)
    import deck

    deck.build(take)
if part in ("room", "all"):
    rng.seed(1942)
    import room

    room.build(take)
if part in ("gauge", "all"):
    rng.seed(1942)
    import gauge

    gauge.build(take)
if part == "all":
    assert len(scene.timeline_markers) == len(EDL) - 1
    strip = scene.sequence_editor_create().strips.new_sound(
        "English • 48 kHz", str(WORK / "English.m4a"), 1, 1
    )
    scene.render.use_sequencer = False
    scene.sync_mode = "AUDIO_SYNC"
    scene.render.filepath = "//work/full/view-"
    scene["edition"] = "English • East Quay I • picture without the final overlays"
    scene["editor"] = "Add the original graphics and captions with finish.py"
    if hasattr(scene, "blendermcp_server_running"):
        scene.blendermcp_server_running = False
scene.frame_set(144 if part in ("room", "all") else 1)
for area in bpy.context.screen.areas if bpy.context.screen else []:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.overlay.show_overlays = False
        area.spaces.active.shading.color_type = "MATERIAL"
        area.spaces.active.shading.show_cavity = True
        area.spaces.active.shading.show_object_outline = False
bpy.ops.file.pack_all()
dest = ROOT / "Three Points.blend" if part == "all" else WORK / (part + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
print(
    "Saved", dest, len(scene.timeline_markers), "shots", len(scene.objects), "objects", flush=True
)
