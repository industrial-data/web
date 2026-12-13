"""Conform the clean Blender negative with the adapted Fourth Point graphics CLI."""

import argparse, sys, os, subprocess as sp, hashlib, time, importlib.util
import cv2 as cv
import av
from plan import *
import soundtrack

sys.path.insert(1, str(FIRST))
spec = importlib.util.spec_from_file_location("first_finish", FIRST / "finish.py")
first = importlib.util.module_from_spec(spec)
spec.loader.exec_module(first)
FF = first.FFMPEG
NODE = os.environ.get("NODE", "node")
FULL = os.environ.get("FRAMES") == "full"
FRAMES = CACHE / ("full" if FULL else "frames")
CLIPS = CACHE / ("full-cuts" if FULL else "cuts")
MASTER = CACHE / "The Fourth Point - master.mp4"
OUT = HERE / "The Fourth Point - Blender.mp4"
REF = CACHE / "original.mp4"
SHA = "e1e1aa83e8323ef0ea7f6ed44c1a3fd40077ecf91b69bf07a07bcbcf23833f05"


def check_reference():
    assert hashlib.sha256(REF.read_bytes()).hexdigest() == SHA
    assert json.loads((REFERENCE / "source/results.json").read_text()) == RESULTS
    for name in ("timeline.json",):
        assert (REFERENCE / "source" / name).read_bytes() == (
            ORIGINAL / "source" / name
        ).read_bytes()
    assert len(json.loads((REFERENCE / "work/cues.json").read_text())) == 123


REEL = HERE / "assets/East Quay selects.mp4"


def paths(i):
    if i in STOCK:
        return [REEL, HERE / "assets/reel.json"]
    frames = (
        range(CUTS[i] + 1, CUTS[i + 1] + 1) if i in MOVING or FULL else [middle(EXTEND.get(i, i))]
    )
    return [FRAMES / f"view-{n:04d}.jpg" for n in frames]


def read(path, i):
    a = cv.imread(str(path))
    if a is None:
        raise ValueError(path)
    return first.grade(a, 48 if EXTEND.get(i, i) >= 45 else 0)


def images(i, files):
    count = CUTS[i + 1] - CUTS[i]
    if i in STOCK:
        offset, length = json.load(open(files[1]))[str(i)]
        assert length == count
        with av.open(str(REEL)) as reel:
            v = reel.streams.video[0]
            reel.seek(round(offset / 24 / v.time_base), stream=v)
            j = 0
            for frame in reel.decode(video=0):
                n = round(frame.time * 24)
                if n < offset:
                    continue
                assert n == offset + j
                img = first.grade(frame.to_ndarray(format="bgr24"), 48 if i >= 45 else 0)
                yield cv.resize(img, (1536, 648), interpolation=cv.INTER_CUBIC)
                j += 1
                if j == count:
                    break
            assert j == count
    elif len(files) == 1:
        src = read(files[0], i)
        if i in INSERTS:
            for j in range(count):
                a, b = run(i)
                t = (span(i)[0] + j - a) / (b - a)
                yield first.travel(src, t, INSERTS[i], output=(1536, 648))
        else:
            assert i in CHARTS
            img = cv.resize(src, (1536, 648), interpolation=cv.INTER_CUBIC)
            # Pull focus off the LIMS characters behind the chart. Even at
            # 9% opacity large assay digits would compete with graph labels.
            if i in UNITS["qc"] or i in (49, 50):
                blur = cv.resize(
                    cv.GaussianBlur(cv.resize(img, (192, 81)), (27, 27), 6), (1536, 648)
                )
                for j in range(count):
                    w = 1.0
                    yield cv.addWeighted(img, 1 - w, blur, w, 0)
            else:
                for _ in range(count):
                    yield img
    else:
        assert len(files) == count
        for path in files:
            frame = read(path, i)
            if i == 99:
                # Trim the far edge of the backcloth and retain the trailing wake.
                h, w = frame.shape[:2]
                frame = frame[h // 16 : h - h // 16, : w * 7 // 8]
            yield cv.resize(frame, (1536, 648), interpolation=cv.INTER_CUBIC)


def composite(indices, source):
    command = [NODE, "source/edit.cjs", json.dumps(list(indices)), "render"]
    with sp.Popen(command, stdin=sp.PIPE, stdout=sp.PIPE, cwd=REFERENCE) as proc:
        for index, img in zip(indices, source, strict=True):
            proc.stdin.write(cv.cvtColor(img, cv.COLOR_BGR2RGBA).data)
            proc.stdin.flush()
            frame = proc.stdout.read(1920 * 1080 * 4)
            if len(frame) != 1920 * 1080 * 4:
                raise RuntimeError(f"Bad picture at {index}")
            yield frame
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("English compositor failed")


def edit(i):
    dest = CLIPS / f"{i:02d}.mp4"
    files = paths(i)
    if (
        not os.getenv("FORCE_EDIT")
        and dest.exists()
        and dest.stat().st_mtime > max(f.stat().st_mtime for f in files)
    ):
        return
    tmp = dest.with_suffix(".partial.mp4")
    cmd = [
        FF,
        "-v",
        "error",
        "-nostdin",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        "1920x1080",
        "-r",
        "24",
        "-i",
        "-",
        "-filter_threads",
        "1",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "3",
        "-crf",
        "17",
        "-g",
        "48",
        "-bf",
        "0",
        "-metadata:s:v:0",
        "language=eng",
        tmp,
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
        for raw in composite(range(CUTS[i], CUTS[i + 1]), images(i, files)):
            encoder.stdin.write(raw)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(f"Encoding shot {i}")
    with av.open(str(tmp)) as clip:
        assert clip.streams.video[0].frames == CUTS[i + 1] - CUTS[i]
    tmp.replace(dest)
    print("Edited", i, TIMELINE[i][1], flush=True)


def assemble():
    first.assemble(CLIPS, 103, REF, MASTER)
    soundtrack.remux(MASTER, soundtrack.encode(), MASTER)
    tmp = CACHE / "screening.mp4"
    # Preserve the AAC payload even when the picture needs a smaller screening encode.
    sp.run(
        [
            FF,
            "-v",
            "error",
            "-nostdin",
            "-y",
            "-i",
            MASTER,
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-map_metadata",
            "0",
            "-map_chapters",
            "0",
            "-c:a",
            "copy",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-threads",
            "8",
            "-crf",
            "18",
            "-maxrate",
            "1770k",
            "-bufsize",
            "5500k",
            "-g",
            "48",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            tmp,
        ],
        check=True,
    )
    assert tmp.stat().st_size < 99_000_000
    tmp.replace(OUT)
    print(OUT, OUT.stat().st_size, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--join", action="store_true")
    parser.add_argument("shots", type=int, nargs="*")
    args = parser.parse_args()
    check_reference()
    CLIPS.mkdir(exist_ok=True)
    todo = set(args.shots or range(103)) if not args.join else set()
    while todo:
        ready = [
            i
            for i in sorted(todo)
            if all(
                f.is_file()
                and f.stat().st_size > 0
                and (not args.watch or time.time() - f.stat().st_mtime > 2)
                for f in paths(i)
            )
        ]
        if not ready:
            if not args.watch:
                raise ValueError(f"Missing exposures for {sorted(todo)}")
            time.sleep(6)
        for i in ready:
            edit(i)
            todo.remove(i)
    if not args.shots:
        assemble()
