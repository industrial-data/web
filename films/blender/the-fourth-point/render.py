"""Cycles takes. Complete renders can also be run against the saved editable project."""

import bpy, sys, os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import *

scene = bpy.context.scene
r = scene.render
c = scene.cycles
if sys.platform == "darwin":
    pref = bpy.context.preferences.addons["cycles"].preferences
    pref.compute_device_type = "METAL"
    pref.refresh_devices()
    for dev in pref.devices:
        dev.use = dev.type == "METAL"
    if any(d.use for d in pref.devices):
        c.device = "GPU"
        c.denoising_use_gpu = True
print("Cycles", c.device, flush=True)
part = os.getenv("UNIT", "all")
mode = os.getenv("MODE", "render")
args = sys.argv[sys.argv.index("--") + 1 :]
shots = list(map(int, args)) or (UNITS[part] if part != "all" else sorted(GENERATED))
allowed = set(UNITS[part]) if part != "all" else GENERATED
if not set(shots) <= allowed:
    raise ValueError(f"Shots outside {part} or on the archived reel: {set(shots) - allowed}")
if mode == "render":
    shots = sorted(shots, key=lambda i: (i in MOVING, i in CHARTS))
r.use_persistent_data = True
r.use_overwrite = mode in ("proof", "edges")
dest = CACHE / ("frames" if mode == "render" else mode)
dest.mkdir(exist_ok=True)
r.filepath = str(dest / "view-")
for i in shots:
    if mode == "render" and i in EXTEND:
        continue
    a, b = span(i)
    width, ns = {
        "leo": (1024, 8),
        "river": (1280, 10),
        "archive": (1152, 9),
        "pilot": (1280, 10),
    }.get(part, (1920, 32))
    times = [(a, b)]
    if mode in ("proof", "edges"):
        width, ns = 896, 6
        times = [(n, n) for n in ([middle(i)] if mode == "proof" else [a, middle(i), b])]
    elif mode != "full" and i not in MOVING:
        times = [(middle(i), middle(i))]
        width, ns = (2112, 20) if i in INSERTS else (1024, 6)
        if i in UNITS["pilot"] and i in INSERTS:
            width, ns = 1792, 12
    r.resolution_x = int(os.getenv("WIDTH", width))
    r.resolution_y = round(r.resolution_x * 27 / 64)
    c.samples = int(os.getenv("SAMPLES", ns))
    for start, end in times:
        if not r.use_overwrite:
            while start <= end and (dest / f"view-{start:04d}.jpg").is_file():
                start += 1
            if start > end:
                continue
        print("Shot", i, TIMELINE[i][1], start, end, flush=True)
        scene.frame_start = start
        scene.frame_end = end
        bpy.ops.render.render(animation=True)
