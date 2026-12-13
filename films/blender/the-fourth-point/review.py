"""Chaptered review reels extracted at the original edit points."""

from plan import *
from fractions import Fraction
import av, imageio_ffmpeg, subprocess as sp
from soundtrack import MASTER

excerpts = [
    (0, 0, "The archive key"),
    (25, 28, "Repeatability, curvature and the run budget"),
    (40, 42, "Three samples and one trial remaining"),
    (51, 52, "Conditional prediction profiles"),
    (69, 70, "The signed copy"),
    (90, 91, "Handover"),
    (98, 99, "The crossing"),
]


maths = [
    (22, 29, "Twelve runs, one centre retained for curvature"),
    (30, 34, "Start with a triangle"),
    (37, 46, "The Gaussian process and the fourth trial"),
    (47, 53, "A random input on the distillation column"),
    (54, 56, "Sixteen runs, a thousand comparisons"),
    (57, 64, "Length scales and stopping"),
    (71, 77, "Choose among three settings"),
    (80, 87, "Measure, update and validate"),
    (100, 101, "The handover and the coating trials"),
]


def make(excerpts, name):
    tmp = CACHE / f"{name}.tmp.mp4"
    out = CACHE / f"The Fourth Point - {name}.mp4"
    chapters = CACHE / f"{name}.txt"
    meta = [";FFMETADATA1", "title=The Fourth Point • Revised sequences"]
    filters = []
    clips = []
    n = 0
    args = [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-v", "error", "-nostdin", "-y"]
    for j, (a, b, title) in enumerate(excerpts):
        start = CUTS[a]
        end = CUTS[b + 1]
        length = end - start
        meta.extend(
            ["[CHAPTER]", "TIMEBASE=1/24", f"START={n}", f"END={n + length}", f"title={title}"]
        )
        n += length
        # Decode only the selected intervals with short ramps on the music and room tone.
        args.extend(
            ["-threads", "2", "-ss", str(start / 24), "-t", str(length / 24), "-i", str(MASTER)]
        )
        left = j == 0 or excerpts[j-1][1]+1 != a
        right = j+1 == len(excerpts) or excerpts[j+1][0] != b+1
        vi = ",fade=t=in:s=0:n=4" if left else ""
        vo = f",fade=t=out:s={length - 5}:n=5" if right else ""
        ai = ",afade=t=in:ns=6700" if left else ""
        ao = f",afade=t=out:ss={length * 2000 - 6700}:ns=6700" if right else ""
        filters.extend(
            [
                f"[{j}:v]trim=end_frame={length},setpts=PTS-STARTPTS{vi}{vo}[v{j}]",
                f"[{len(excerpts)}:a]atrim=start_sample={start * 2000}:end_sample={end * 2000},asetpts=N/SR/TB{ai}{ao}[a{j}]",
            ]
        )
        clips.extend([f"[v{j}]", f"[a{j}]"])
    chapters.write_text("\n".join(meta) + "\n")
    filters.append("".join(clips) + f"concat=n={len(excerpts)}:v=1:a=1[v][a]")
    args += [
        "-i",
        str(CACHE / "mix.wav"),
        "-i",
        str(chapters),
        "-filter_complex_threads",
        "2",
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[v]",
        "-map",
        "[a]",
        "-map_metadata",
        str(len(excerpts) + 1),
        "-map_chapters",
        str(len(excerpts) + 1),
        "-r",
        "24",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-threads",
        "5",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(tmp),
    ]
    sp.run(args, check=True)
    with av.open(str(tmp)) as movie:
        v = movie.streams.video[0]
        a = movie.streams.audio[0]
        print(
            "Review reel", n, v.frames, a.duration * a.time_base, len(movie.chapters()), flush=True
        )
        assert v.frames == n and len(movie.chapters()) == len(excerpts)
        assert abs(a.duration * a.time_base - Fraction(n, 24)) < 0.002
        for i, pic in enumerate(movie.decode(video=0)):
            assert pic.pts * pic.time_base == Fraction(i, 24)
        assert i == n - 1
    tmp.replace(out)


if __name__ == "__main__":
    make(excerpts, "changes")
    make(maths, "maths")
    make([(23, 28, "Keep one centre run to check curvature")], "curvature")
    make([(53, 56, "Changing the random column")], "noise")
    make([(90, 102, "The handover and the last ferry")], "ending")
    make([(91, 99, "Where to sit on the ferry")], "ferry")
