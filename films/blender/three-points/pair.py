"""Make a single-stream A/B movie for players that cannot load local HTML."""

from pathlib import Path
import os
import sys
import subprocess as sp
import av
import imageio_ffmpeg
from verify import original, alt, work, audio

font = Path(os.environ.get("LABEL_FONT", "/Library/Fonts/Roboto-Bold.ttf"))
portrait = "--portrait" in sys.argv
seconds = 117 if portrait else 280
if portrait:
    original = original.with_name("short.mp4")
    alt = alt.with_name("Three Points - Short.mp4")
target = work / (
    "Three Points - Short side by side.mp4" if portrait else "Three Points - side by side.mp4"
)
revision = "--revision" in sys.argv
if revision:
    if portrait:
        raise ValueError("There is no previous Blender Short")
    original = work / "revision2" / alt.name
    target = work / "Three Points - camera comparison.mp4"
job = target.with_suffix(".partial.mp4")


def export():
    current = audio(alt, seconds)
    previous = audio(original, seconds)
    # The earlier camera pass predates the new voices. Its timing and chapters still match.
    assert current[1:] == previous[1:]
    if not revision:
        assert current[0] == previous[0]
    # Both cuts keep the whole picture. For portrait, add a margin above
    # the active area. Widescreen already has a blank top matte.
    w, h = (648, 1152) if portrait else (960, 540)
    margin = 52 if portrait and font.exists() else 0
    vf = (
        f"[0:v]scale={w}:{h}:flags=lanczos,setsar=1[old];"
        f"[1:v]scale={w}:{h}:flags=lanczos,setsar=1[new];"
        "[old][new]hstack=inputs=2:shortest=1"
    )
    if margin:
        vf += f",pad=iw:ih+{margin}:0:{margin}:color=0x07121b"
    if font.exists():
        y = 16 if portrait else 22
        left, right = (
            ("Previous Blender", "Revised Blender") if revision else ("Three.js", "Blender")
        )
        for x, title, color in [(34, left, "ffbc75"), (w + 34, right, "90e6d9")]:
            vf += f",drawtext=fontfile='{font}':text='{title}':fontsize=22:fontcolor=0x{color}:x={x}:y={y}"
    vf += ",format=yuv420p[out]"
    sp.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-nostdin",
            "-loglevel",
            "error",
            "-y",
            "-threads",
            "2",
            "-i",
            str(original),
            "-threads",
            "2",
            "-i",
            str(alt),
            "-filter_complex_threads",
            "3",
            "-filter_complex",
            vf,
            "-map",
            "[out]",
            "-map",
            "1:a:0",
            "-map_chapters",
            "1",
            "-c:a",
            "copy",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-threads",
            "4",
            "-crf",
            "17",
            "-g",
            "48",
            "-movflags",
            "+faststart",
            str(job),
        ],
        check=True,
    )
    with av.open(str(job)) as movie:
        v = movie.streams.video[0]
        assert (
            v.average_rate == 24
            and v.duration * v.time_base == seconds
            and v.frames == seconds * 24
        )
        assert (v.cctx.width, v.cctx.height) == (w * 2, h + margin)
    assert audio(job, seconds) == current
    job.replace(target)
    print(
        "Side by side",
        target.stat().st_size,
        f"bytes, {seconds * 24} frames and original audio",
        flush=True,
    )


if __name__ == "__main__":
    export()
