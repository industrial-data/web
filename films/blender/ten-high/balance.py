"""Balance the closed, smoothed density surface by measuring its actual signed volume."""

import sys
from pathlib import Path
import numpy as np
import bpy
import time, os

sys.path.insert(0, str(Path(__file__).parent))
from plan import *


def measure(surface):
    # Signed tetrahedra about a point near the charge. Includes internal voids.
    v = np.empty((len(surface.vertices), 3), np.float32)
    surface.vertices.foreach_get("co", v.ravel())
    v[:, 2] -= 1.48
    idx = np.empty((len(surface.loop_triangles), 3), dtype=np.int32)
    surface.loop_triangles.foreach_get("vertices", idx.ravel())
    a, b, c = (v[x] for x in idx.T)
    return abs(float(np.einsum("ij,ij->", np.cross(a, b), c, dtype=np.float64))) / 6


def run():
    cake = bpy.data.objects["Wet cake • 10500 parcels"]
    keys = cake.data.shape_keys
    keys.animation_data_clear()
    cake.animation_data_clear()
    cake.hide_viewport = False
    graph = cake.modifiers[0].node_group
    graph.animation_data_clear()
    scale = graph.nodes["Volume control"].inputs[1]
    ctx = bpy.context

    def vol(j, k):
        keys.eval_time = 10 * j
        scale.default_value = k
        ctx.view_layer.update()
        return measure(cake.evaluated_get(ctx.evaluated_depsgraph_get()).data)

    if os.getenv("SAMPLE"):
        for j in (0, 42, 80, 170, 246, 347):
            print(j, [(r, vol(j, r)) for r in (1.43, 1.66, 1.78)], flush=True)
        return
    target = float(os.getenv("TARGET", "3.40"))
    factors = []
    volumes = []
    start = time.time()
    factor = 1.66
    slope = 1.34
    for j in range(STATES):
        v = vol(j, factor)
        for it in range(6):
            if abs(v - target) / target < 0.00045:
                break
            new = factor + (target - v) / slope
            assert 1.05 < new < 2.1, (j, factor, new, v)
            nv = vol(j, new)
            estimate = (nv - v) / (new - factor)
            if 0.7 < estimate < 6:
                slope = estimate
            factor, v = new, nv
        assert abs(v - target) / target < 0.001, (j, v)
        factors.append(factor)
        volumes.append(v)
        if j % 10 == 0 or j == STATES - 1:
            print(
                j, round(time.time() - start, 1), round(factor, 6), v, round(slope, 3), flush=True
            )
    (CACHE / "balance.json").write_text(
        json.dumps(dict(target=target, factors=factors, volume=volumes))
    )
    print("volume", min(volumes), max(volumes), "kernel", min(factors), max(factors), flush=True)


if __name__ == "__main__":
    run()
