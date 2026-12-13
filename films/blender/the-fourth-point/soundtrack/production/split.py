import os, json, subprocess as sp
from pathlib import Path
import numpy as np


R = 48000


def read(path, channels=1):
    return (
        np.frombuffer(
            sp.check_output(
                [
                    os.environ["FF"],
                    "-v",
                    "error",
                    "-i",
                    str(path),
                    "-vn",
                    "-ar",
                    str(R),
                    "-ac",
                    str(channels),
                    "-f",
                    "f32le",
                    "-",
                ]
            ),
            "<f4",
        )
        .copy()
        .reshape(-1, channels)
        .squeeze()
    )


scripts = json.load(open("dialogue.json"))


def silence(x, thr=-42):
    e = np.sqrt((x[: len(x) // 240 * 240].reshape(-1, 240) ** 2).mean(axis=1))
    s = np.diff(np.r_[0, (e < 10 ** (thr / 20)).astype(int), 0])
    return [
        (a / 200, b / 200)
        for a, b in zip(np.flatnonzero(s == 1), np.flatnonzero(s == -1))
        if b - a > 7
    ]
