"""Fit the two complete English pictures side by side for local playback."""

import subprocess

import av
import imageio_ffmpeg

from plan import CACHE
from verify import film, sound, source


def export():
    reference = sound(film)
    assert reference[2:] == sound(source)[2:]
    target = CACHE / "The Fourth Point - side by side.mp4"
    temp = target.with_suffix(".partial.mp4")
    video = (
        "[0:v]scale=960:540:flags=lanczos,setsar=1[old];"
        "[1:v]scale=960:540:flags=lanczos,setsar=1[new];"
        "[old][new]hstack=inputs=2:shortest=1,format=yuv420p[out]"
    )
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-nostdin",
            "-v",
            "error",
            "-y",
            "-threads",
            "2",
            "-i",
            source,
            "-threads",
            "2",
            "-i",
            film,
            "-filter_complex_threads",
            "3",
            "-filter_complex",
            video,
            "-map",
            "[out]",
            "-map",
            "1:a:0",
            "-map_metadata",
            "0",
            "-map_chapters",
            "0",
            "-c:a",
            "copy",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-threads",
            "6",
            "-crf",
            "17",
            "-g",
            "48",
            "-movflags",
            "+faststart",
            temp,
        ],
        check=True,
    )
    with av.open(str(temp)) as movie:
        (v,) = movie.streams.video
        assert (v.frames, v.average_rate, v.duration * v.time_base) == (9408, 24, 392)
        assert (v.width, v.height) == (1920, 540)
    assert sound(temp) == reference
    temp.replace(target)
    print(target)


if __name__ == "__main__":
    export()
