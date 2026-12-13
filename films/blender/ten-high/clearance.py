"""Section test shared by the independent audit and the wet ligament mesh."""

import numpy as np
from profile_dryer import PROFILE, PITCH, RPM, HEIGHT, RADIUS, HUB, SHAFT, RAKE


def clearance(points, frames):
    """Signed section margins at source points (x, height, forward).
    Positive outside the rotor. Margins on a pitched face are measured in
    the local section coordinates, not Euclidean distances to the steel.
    """
    x, y, z = points.T
    y = y - HEIGHT
    radius = np.hypot(y, z)
    k = np.clip(np.rint(x / PITCH) + 4, 0, 8)
    d = x - (k - 4) * PITCH
    phase = k * np.pi / 3 - frames * (2 * np.pi * RPM / (60 * 24))
    cross = y * np.sin(phase) - z * np.cos(phase)
    dot = y * np.cos(phase) + z * np.sin(phase)
    phi = np.arctan2(cross * np.sign(dot), np.abs(dot)) - d * np.where(k < 4, RAKE, -RAKE)
    r, a, b, c = np.array(PROFILE).T
    width, back, front = [np.interp(radius, r, w) for w in (a, b, c)]
    shell = np.minimum(RADIUS - radius, 2.031 - abs(x))
    shaft = radius - np.where(np.abs(d) < 0.145, HUB, SHAFT)
    edge = radius * phi
    blade = np.maximum.reduce([abs(d) - width, back - edge, edge - front, radius - r[-1]])
    return np.minimum.reduce([shell, shaft, blade])


def bridges(data, links):
    # All azimuths are eligible. Cull only weak extensions and links crossing steel.
    f, a, b = links.T
    p, q = data[f, a], data[f, b]
    length = np.linalg.norm(p[:, :3] - q[:, :3], axis=1)
    stretch = length / (p[:, 3] + q[:, 3])
    ok = stretch > 2.26
    ok &= length > 0.076
    for t in (0.18, 0.35, 0.5, 0.65, 0.82):
        ids = np.flatnonzero(ok)
        xyz = (1 - t) * p[ids, :3] + t * q[ids, :3]
        ok[ids] &= clearance(xyz, f[ids]) > 0.016
    return links[ok], stretch[ok]


if __name__ == "__main__":
    from pathlib import Path

    root = Path(__file__).parent / "work"
    data = np.fromfile(root / "paste.bin", dtype="<f4").reshape((-1, 10500, 4))
    links = np.fromfile(root / "ties.bin", dtype="<i4").reshape((-1, 3))
    kept, s = bridges(data, links)
    n = np.bincount(kept[:, 0], minlength=len(data))
    print(
        "Selected ligaments",
        len(kept),
        "of",
        len(links),
        "per frame",
        n.min(),
        n.max(),
        "max strain ratio",
        s.max(),
    )
    gaps = np.array([clearance(x[:, :3], i) for i, x in enumerate(data)])
    print(
        gaps.min(),
        (gaps <= 0).sum(),
        np.percentile(gaps, [0.01, 0.1, 1, 5]),
        np.unravel_index(gaps.argmin(), gaps.shape),
    )
