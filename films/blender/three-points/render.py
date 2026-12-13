"""Run in Blender after opening the project. Indices are zero-based EDL rows."""

import sys, os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from stage import *

p = bpy.context.preferences.addons["cycles"].preferences
if sys.platform == "darwin" and not os.getenv("CPU_ONLY"):
    p.compute_device_type = "METAL"
    p.refresh_devices()
    for d in p.devices:
        d.use = d.type == "METAL"
    if any(d.use for d in p.devices):
        scene.cycles.device = "GPU"
scene.render.resolution_x = int(os.getenv("WIDTH", "1152"))
scene.render.resolution_y = round(scene.render.resolution_x * 27 / 64)
scene.cycles.samples = int(os.getenv("SAMPLES", "10"))
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.cycles.denoising_use_gpu = not bool(os.getenv("CPU_ONLY"))
scene.render.use_persistent_data = True
indices = sys.argv[sys.argv.index("--") + 1 :]
out = WORK / os.getenv("OUT", "frames")
out.mkdir(exist_ok=True, parents=True)
scene.render.filepath = str(out / "view-")
scene.render.use_overwrite = False
from conform import action, inserts

if os.getenv("STILL") and not indices:
    indices = inserts[os.environ["UNIT"]]
for i in map(int, indices or range(len(EDL) - 1)):
    first, last = frames(i)
    step = int(os.getenv("STEP", "1"))
    if os.getenv("STILL"):
        first = last = (first + last) // 2
    elif i not in action and "STEP" not in os.environ:
        last = first
    print("Camera", i, EDL[i][1], first, last, step, flush=True)
    scene.frame_start = first
    scene.frame_end = last
    scene.frame_step = step
    bpy.ops.render.render(animation=True)
    if (last - first) % step:
        scene.frame_start = last
        bpy.ops.render.render(animation=True)
