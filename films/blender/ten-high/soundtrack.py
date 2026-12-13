"""Rebuild Ten High audio from lossless stems without rendering or changing picture."""

import argparse
import hashlib
import os
import subprocess
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
STEMS = ROOT / "soundtrack"
TRACKS = (
    ("English dialogue", "dialogue-en.flac"),
    ("Music", "music.flac"),
    ("Plant ambience and radio", "effects.flac"),
    ("Scene effects", "scene-effects.flac"),
    ("Suspense", "suspense.flac"),
)
RATE = 48000
SECONDS = 372
FILM = ROOT / "Ten High - Blender.mp4"
MASTER = WORK / "Ten High - master.mp4"
PAIR = WORK / "Ten High - side by side.mp4"


def ffmpeg(*args, **options):
    import imageio_ffmpeg

    binary = os.environ.get("FFMPEG") or imageio_ffmpeg.get_ffmpeg_exe()
    return subprocess.run(
        [binary, "-nostdin", "-v", "error", "-y", *args], check=True, **options
    )


def decode(path):
    import numpy as np

    raw = ffmpeg(
        "-i",
        path,
        "-map",
        "0:a:0",
        "-ar",
        str(RATE),
        "-ac",
        "2",
        "-f",
        "s16le",
        "-",
        stdout=subprocess.PIPE,
    ).stdout
    data = np.frombuffer(raw, "<i2").reshape(-1, 2)
    if len(data) != SECONDS * RATE:
        raise ValueError(
            f"{path} has {len(data)} samples per channel, expected {SECONDS * RATE}"
        )
    return data.astype(np.int32)


def write_mix(folder=WORK, dialogue=None):
    """The four non-dialogue stems sum at unity, independent of the performance."""
    import numpy as np

    background = sum(decode(STEMS / name) for _, name in TRACKS[1:])
    voices = decode(dialogue or STEMS / TRACKS[0][1])
    mix = voices + background
    outputs = {"mix.wav": mix}
    if dialogue is None:
        outputs["score-effects.wav"] = background
    for name, audio in outputs.items():
        if np.max(np.abs(audio)) >= 32767:
            raise ValueError(f"Clipping in {name}. Lower the gain of the input stem.")
    folder.mkdir(exist_ok=True, parents=True)
    for name, audio in outputs.items():
        with wave.open(str(folder / name), "wb") as stream:
            stream.setparams((2, 2, RATE, 0, "NONE", "NONE"))
            stream.writeframes(audio.astype("<i2").tobytes())
    return folder / "mix.wav"


def encode(folder=WORK, dialogue=None):
    mix = write_mix(folder, dialogue)
    audio = folder / "mix.m4a"
    ffmpeg(
        "-i",
        mix,
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-metadata:s:a:0",
        "language=eng",
        audio,
    )
    return audio


def picture(path):
    """Fingerprint every encoded picture packet, its timing and the decoder configuration."""
    import av

    digest = hashlib.sha256()
    with av.open(str(path)) as container:
        (video,) = container.streams.video
        if (video.frames, video.average_rate, video.duration * video.time_base) != (
            8928,
            24,
            372,
        ):
            raise ValueError(f"Unexpected picture clock in {path}")
        digest.update(video.codec_context.extradata)
        digest.update(str(video.time_base).encode())
        for packet in container.demux(video):
            if packet.size:
                digest.update(
                    str((packet.pts, packet.dts, packet.duration, packet.size)).encode()
                )
                digest.update(bytes(packet))
    return digest.hexdigest()


def remux(source, audio, output):
    original = picture(source)
    temp = output.with_suffix(".audio-tmp.mp4")
    ffmpeg(
        "-i",
        source,
        "-i",
        audio,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-map_metadata",
        "0",
        "-map_chapters",
        "0",
        "-c",
        "copy",
        "-metadata:s:a:0",
        "language=eng",
        "-movflags",
        "+faststart",
        temp,
    )
    if picture(temp) != original:
        raise ValueError(f"Picture changed in {temp}")
    temp.replace(output)
    print(output, "unchanged picture", original, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--dialogue",
        type=Path,
        help="Audition a new full-length English WAV/FLAC in work/dub/",
    )
    mode.add_argument(
        "--apply",
        action="store_true",
        help="Update English Blender exports from soundtrack/",
    )
    args = parser.parse_args()
    if args.dialogue:
        folder = WORK / "dub"
        remux(FILM, encode(folder, args.dialogue), folder / FILM.name)
    elif args.apply:
        audio = encode()
        for movie in (FILM, MASTER, PAIR):
            if movie == FILM or movie.exists():
                remux(movie, audio, movie)
    else:
        print(write_mix(), WORK / "score-effects.wav")


if __name__ == "__main__":
    main()
