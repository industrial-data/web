"""Make a Git-sized screening copy. Keep the higher-bitrate cut available in work/."""

import hashlib
import os
from pathlib import Path
import subprocess as sp
import imageio_ffmpeg

root = Path(__file__).resolve().parent
work = root / "work"
out = root / "Three Points - Blender.mp4"
master = work / "Three Points - master.mp4"
tmp = work / "screening.mp4"
if not out.is_file():
    raise RuntimeError("Run finish.py first")
if out.stat().st_size > 99_000_000:
    sp.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-nostdin",
            "-v",
            "error",
            "-y",
            "-i",
            str(out),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-map_chapters",
            "0",
            "-map_metadata",
            "0",
            "-c:a",
            "copy",
            "-c:v",
            "libx264",
            "-threads",
            "8",
            "-preset",
            "fast",
            "-crf",
            "19",
            "-maxrate",
            "2460k",
            "-bufsize",
            "7200k",
            "-g",
            "48",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(tmp),
        ],
        check=True,
    )
    assert tmp.stat().st_size < 99_000_000
    os.replace(out, master)
    os.replace(tmp, out)
print(out.name, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest())
