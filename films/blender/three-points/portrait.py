"""Re-expose selected takes through a 9:16 aperture without modifying the source project."""

import os, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from stage import bpy, scene, key, obj, layer, V, WORK, ROOT
from conform import vertical, portrait_motion, portrait_plate, handle, bounds, vertical_stills

# Positions are relative to each of the four existing sets. Actor motion,
# materials, performance, lighting, and the original source clock are retained.
origins = {"room": (360, 0, 0), "deck": (0, -50, 17.4), "gauge": (-350, 0, 0), "yard": (0, 0, 0)}
lenses = {
    1: ((-0.43, -0.93, 1.43), (-0.356, -0.881, 1.45), (-0.306, -0.096, 1.505), 55, 4),
    2: ((-0.023, -0.54, 1.399), None, (0, -1.57, 1.29), 26, 5),
    3: ((-15, -80, 22), None, (-2, 0, 18), 33, 12),
    4: ((0.061, -0.601, 1.298), None, (0, -0.896, 0.993), 28, 8),
    5: ((0.36, -0.854, 1.554), (0.285, -0.799, 1.567), (-0.273, -0.066, 1.465), 77, 4.4),
    9: ((0.44, -0.796, 1.57), (0.368, -0.736, 1.56), (0.22, 0.024, 1.433), 56, 4.4),
    16: ((-0.342, -0.98, 1.562), (-0.257, -0.92, 1.541), (0.222, 0.02, 1.433), 67, 4.3),
    25: ((-0.017, -0.847, 1.557), (-0.095, -0.839, 1.565), (-0.263, -0.091, 1.46), 51, 4.4),
    26: ((0.042, 1.15, 1.675), (0.014, 1.036, 1.63), (0, -1.57, 1.317), 58, 5.6),
    29: ((0.55, -0.979, 1.519), (0.409, -0.89, 1.538), (0.198, 0.041, 1.439), 64, 4.0),
    8: ((-0.02, -0.88, 1.59), (0.054, -0.823, 1.573), (-0.258, -0.08, 1.467), 64, 4),
    12: ((0.29, -1.11, 1.51), (0.2, -1.088, 1.525), (-0.27, -0.062, 1.472), 79, 4.2),
    13: ((-0.34, -1.19, 1.53), (-0.266, -1.146, 1.541), (0.27, 0.025, 1.437), 78, 4),
    19: ((0.13, -0.888, 0.084), (0.295, -0.76, 0.04), (0.4, 0, 0.006), 47, 7.1),
    20: ((0.12, -0.745, -0.047), (0.035, -0.64, 0.018), (0.002, 0, 0.021), 47, 7.1),
    23: ((17, -31, 26), None, (0, 0, 23), 28, 11),
    24: ((0.049, 1.582, 1.68), (-0.025, 1.526, 1.638), (0, -0.22, 1.318), 22, 6),
    27: ((0.06, -0.55, 1.31), None, (0, -1.57, 1.32), 26, 6),
    28: ((-0.087, -0.64, 1.258), None, (0, -0.893, 0.993), 23, 8),
    30: ((-0.03, -2.36, 1.53), (0.045, -2.19, 1.55), (0, 0, 1.56), 22, 14),
    31: ((0.21, 0.46, 1.621), (0.25, 0.33, 1.60), (-0.552, 0.017, 1.514), 52, 5),
    32: ((-4, -70, 18), None, (2, 0, 18), 34, 11),
    33: ((-0.158, -0.74, 1.61), (-0.394, -0.885, 1.612), (-0.583, 0.058, 1.535), 47, 7),
    34: ((-0.22, -3.3, 1.7), None, (0.05, 0, 1.78), 29, 18),
}
p = bpy.context.preferences.addons["cycles"].preferences
gpu = sys.platform == "darwin" and not os.getenv("CPU_ONLY")
if gpu:
    p.compute_device_type = "METAL"
    p.refresh_devices()
    for dev in p.devices:
        dev.use = dev.type == "METAL"
    gpu = any(d.use for d in p.devices)
scene.cycles.device = "GPU" if gpu else "CPU"
scene.cycles.use_denoising = True
scene.cycles.denoising_use_gpu = gpu
scene.cycles.use_adaptive_sampling = False
scene.cycles.max_bounces = 3
scene.render.use_persistent_data = True
scene.render.use_overwrite = False
scene.render.fps = 24
layer("9×16 • short camera")
camera = obj("Short • 9×16", bpy.data.cameras.new("Portrait"))
camera.data.clip_start = 0.006
camera.data.clip_end = 560
camera.data.dof.use_dof = True
camera.data.dof.aperture_blades = 9
scene.camera = camera
unit = os.environ["UNIT"]
arglist = sys.argv[sys.argv.index("--") + 1 :]
for i in map(int, arglist or portrait_plate.get(unit, ()) + portrait_motion.get(unit, ())):
    assert i in portrait_motion.get(unit, ()) + portrait_plate.get(unit, ())
    start, stop = handle(i)
    location, end, q, focal, fstop = lenses[i]
    off = V(origins[unit])
    target = off + V(q)
    camera.data.lens = focal
    camera.data.dof.aperture_fstop = fstop
    # Camera transforms are evaluated from the shot clock, including the
    # added lead-in on the existing animated pressure dial.
    camera.animation_data_clear()
    camera.data.animation_data_clear()
    old = None
    for f in range(start, stop + 1):
        u = (f - start) / max(1, stop - start)
        pos = off + V(location).lerp(V(end or location), u)
        key(camera, "location", f, pos)
        quat = (target - pos).to_track_quat("-Z", "Y")
        old = quat.to_euler("XYZ", old) if old is not None else quat.to_euler()
        key(camera, "rotation_euler", f, old)
        key(camera.data.dof, "focus_distance", f, (target - pos).length)
    if i == 16:
        # Keep the speaker in his existing pose for the last four frames while
        # this portrait angle holds slightly past the wide edit point.
        out = 3188
        scene.frame_set(out)
        face = bpy.data.objects["Tom Ellis"]
        for part in [face.parent.parent, face.parent.parent.parent]:
            for path in ["rotation_euler", "location"]:
                value = getattr(part, path).copy()
                for f in range(out, stop + 1):
                    key(part, path, f, value)
        jaw = face.data.shape_keys.key_blocks["Jaw • speech"]
        energy = np.load(ROOT / "assets" / "short-speech.npz")["T"]
        for f in range(start, stop + 1):
            t = bounds(vertical, i)[0] - 1 + f - start
            key(jaw, "value", f, float(energy[t]) * 0.9)
    if i == 24:
        # The reverse angle now includes the bases of both control chairs.
        from stage import material, box, oval

        fabric = material("Chair • mesh back", "172831", 0.73, grain=(115, 0.18, 0.002))
        edge = material("Chair • trim", "364853", 0.44, 0.38)
        for x, y in [(-0.318, 0), (0.318, 0.10)]:
            pos = off + V((x, y, 0))
            box("Backrest", pos + V((0, 0.241, 0.91)), (0.475, 0.114, 0.495), fabric, bevel=0.052)
            box("Support", pos + V((0, 0.302, 0.724)), (0.081, 0.037, 0.54), edge, bevel=0.017)
            box("Seat", pos + V((0, 0.018, 0.58)), (0.54, 0.51, 0.141), fabric, bevel=0.055)
            box("Column", pos + V((0, 0.02, 0.28)), (0.085, 0.085, 0.58), edge, bevel=0.01)
            for sign in (-1, 1):
                box(
                    "Armrest",
                    pos + V((sign * 0.261, -0.05, 0.805)),
                    (0.056, 0.323, 0.064),
                    edge,
                    bevel=0.02,
                )
                box(
                    "Armrest support",
                    pos + V((sign * 0.261, 0.061, 0.705)),
                    (0.026, 0.045, 0.211),
                    edge,
                    bevel=0.01,
                )
                oval("Trouser", pos + V((sign * 0.107, 0, 0.754)), (0.125, 0.22, 0.21), fabric)
    if i in (1, 8):
        energy = np.load(ROOT / "assets" / "short-speech.npz")["E"]
        jaw = bpy.data.objects["Elena Marín"].data.shape_keys.key_blocks["Jaw • speech"]
        for f in range(start, stop + 1):
            t = bounds(vertical, i)[0] - 1 + f - start
            key(jaw, "value", f, float(energy[t]) * 0.9)
    still = i in vertical_stills
    test = os.getenv("PROOF")
    if test:
        a = {"start": start, "end": stop, "mid": (start + stop) // 2}[test]
        start = stop = a
    w = int(os.getenv("WIDTH", 1080 if still else 576))
    scene.render.resolution_x = w
    scene.render.resolution_y = round(w * 16 / 9)
    scene.cycles.samples = int(os.getenv("SAMPLES", 20 if still else 10 if unit == "gauge" else 8))
    out = WORK / os.getenv("OUT", "portrait") / f"{i:02d}"
    out.mkdir(exist_ok=True, parents=True)
    scene.render.filepath = str(out / "view-")
    scene.frame_start = start
    scene.frame_end = stop
    scene.frame_step = 1
    print("Short", i, vertical[i][1], start, stop, flush=True)
    bpy.ops.render.render(animation=True)
