"""Render widescreen or vertical camera clips for the Spanish edit."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import subprocess as sp

import numpy as np
from PIL import Image

from shots import shots

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--short", action="store_true")
parser.add_argument("mode", choices=["all", "test", "maps"])
parser.add_argument("names", nargs="*")
args = parser.parse_args()
size = (900, 1600) if args.short else (1536, 648)
timeline = json.loads(Path("cuts.json" if args.short else "timeline.json").read_text())


def prepare():
    for name in ["room", "result", "home", "yard", "deck"]:
        lights, centers = json.loads(Path(name + ".json").read_text())
        pivots = np.zeros((8, 3), "f")
        for i, *point in centers:
            pivots[i] = point
        pivots.tofile(name + ".piv")
        np.array(lights, "f").tofile(name + ".lamps")
    for name in ["dials", "pending"]:
        image = Image.open(name + ".png").convert("RGBA")
        Path(name + ".raw").write_bytes(image.tobytes())
        if args.short and name == "dials":
            # The replay replaces just the PT 701 tile on the distillation deck.
            for gauge in ["gauge0", "gauge1"]:
                image.paste(Image.open(gauge + ".png"), (1536, 1536))
                Path(gauge + ".raw").write_bytes(image.tobytes())


def render(key):
    scene, duration, a, b, c, d, fov, focus, aperture, dawn, *extra = shots[key]
    frames = round(duration * 24)
    camera = []
    for x in np.linspace(0, 1, frames):
        eye = np.array(a) * (1-x) + np.array(c) * x
        target = np.array(b) * (1-x) + np.array(d) * x
        distance = focus or np.linalg.norm(eye - target)
        if isinstance(focus, list):
            distance = np.interp(x, [0, 1], focus)
        action = np.interp(x, [.22, .55, .88], [0, 1, .97]) * (extra[0] if extra else 0)
        camera.append([*eye, *target, fov, distance, aperture, x * duration, action])
    texture = "pending" if key == "wait" else "dials"
    if args.short and key == "press":
        texture = "gauge0"
    cmd = ["./render", scene, texture, str(dawn)]
    if args.mode == "test":
        raw = sp.check_output(cmd, input=np.array(camera[:1], "f").tobytes())
        image = Image.frombytes("RGBA", size, raw).convert("RGB")
        image.thumbnail((960, 960))
        image.save(f"review/{key}.jpg", quality=96)
        return
    out = Path(f"clips/{key}.mp4")
    length = max(round(timeline[j+1][0]*24) - round(t[0]*24) +
                 math.ceil((t[3] if len(t)==4 else 0)*24) + 2
                 for j, t in enumerate(timeline) if t[1] == key)
    if args.mode == "maps":
        from film_maps import project
        return project(key, cmd, np.array(camera[:length], "f"))
    if out.exists():
        return
    print("Rendering", key, length, flush=True)
    with sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE) as proc:
        enc = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
                        "-s", f"{size[0]}x{size[1]}", "-r", "24", "-i", "-", "-filter_threads", "1",
                        "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-threads", "2",
                        "-crf", "13", "-g", "24", str(out)+".tmp.mp4"], stdin=proc.stdout)
        proc.stdout.close()
        proc.stdin.write(np.array(camera[:length], "f").tobytes())
        proc.stdin.close()
        if proc.wait() or enc.wait():
            raise RuntimeError(f"Failed to render {key}")
    Path(str(out)+".tmp.mp4").replace(out)


if args.mode != "maps":
    prepare()
keys = args.names or list(dict.fromkeys(t[1] for t in timeline[:-1]))
with ThreadPoolExecutor(2) as pool:
    list(pool.map(render, keys))
