"""Rebuild both Spanish dialogue stems and MP4s using the locked Blender picture."""

import hashlib
import os
import subprocess
from pathlib import Path

import av
import imageio_ffmpeg
import numpy as np

HERE = Path(__file__).resolve().parent
SHARED = HERE.parents[2] / "three-points" / "soundtrack"
FF = os.environ.get("FFMPEG") or imageio_ffmpeg.get_ffmpeg_exe()
RATE = 48000
VOICES = ("elena", "tom", "ruth")
BED = ("music", "effects", "scene-effects", "wait")
CUTS = {"widescreen": ("Blender", 280), "short": ("Short", 117)}


def ffmpeg(*args, **kwargs):
    return subprocess.run(
        [FF, "-nostdin", "-v", "error", "-y", *args], check=True, **kwargs
    )


def stem(path, seconds):
    with av.open(str(path)) as clip:
        (audio,) = clip.streams.audio
        if (
            audio.codec_context.rate != RATE
            or audio.codec_context.channels != 2
            or audio.duration * audio.time_base != seconds
        ):
            raise ValueError(f"{path} must be {seconds} s of 48 kHz stereo")
    raw = ffmpeg("-i", path, "-f", "s16le", "-", stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, "<i2").reshape(seconds * RATE, 2).astype(np.int32)


def picture(path, seconds, language):
    """Check all encoded frames, including timestamps and chapter boundaries."""
    with av.open(str(path)) as clip:
        (v,) = clip.streams.video
        (a,) = clip.streams.audio
        if (v.frames, v.average_rate, v.duration * v.time_base) != (
            seconds * 24,
            24,
            seconds,
        ):
            raise ValueError(f"Incorrect picture timing in {path}")
        if (
            a.codec_context.rate,
            a.codec_context.channels,
            a.metadata.get("language"),
            a.duration * a.time_base,
        ) != (RATE, 2, language, seconds):
            raise ValueError(f"Incorrect audio format or timing in {path}")
        signature = hashlib.sha256(v.codec_context.extradata)
        signature.update(str(v.time_base).encode())
        for packet in clip.demux(v):
            if packet.size:
                signature.update(
                    str((packet.pts, packet.dts, packet.duration, packet.size)).encode()
                )
                signature.update(bytes(packet))
        chapters = [
            (
                c["start"] * c["time_base"],
                c["end"] * c["time_base"],
                c["metadata"]["title"],
            )
            for c in clip.chapters()
        ]
        return signature.hexdigest(), chapters


def encode(samples, *options):
    peak = np.max(np.abs(samples))
    if peak >= 32767:
        raise ValueError(f"Clipping at {peak}. Adjust the voice stems before mixing.")
    ffmpeg(
        "-f",
        "s16le",
        "-ar",
        str(RATE),
        "-ac",
        "2",
        "-i",
        "-",
        *options,
        input=samples.astype("<i2").tobytes(),
    )


def build(cut, label, seconds):
    dest = HERE / f"Tres puntos menos - {label}.mp4"
    # Keep the Spanish captions already present on the delivery picture.
    original = picture(dest, seconds, "spa")
    temp = HERE.parent / "work" / "es" / dest.name
    temp.parent.mkdir(exist_ok=True, parents=True)
    folder = HERE / cut
    dialogue = sum(stem(folder / f"{voice}.flac", seconds) for voice in VOICES)
    encode(
        dialogue, "-c:a", "flac", "-compression_level", "8", folder / "dialogue-es.flac"
    )
    for name in BED:
        dialogue += stem(SHARED / cut / f"{name}.flac", seconds)
    # Stream 0 is the new mix. Stream 1 supplies only the original picture and metadata.
    encode(
        dialogue,
        "-i",
        dest,
        "-map",
        "1:v:0",
        "-map",
        "0:a:0",
        "-map_chapters",
        "1",
        "-map_metadata",
        "1",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-metadata:s:a:0",
        "language=spa",
        "-movflags",
        "+faststart",
        temp,
    )
    if picture(temp, seconds, "spa") != original:
        raise ValueError(f"Picture or chapters changed in {temp}")
    temp.replace(dest)
    print(
        dest.name,
        seconds * 24,
        "frames",
        original[0],
        "peak",
        np.abs(dialogue).max() / 32768,
    )


if __name__ == "__main__":
    for key, (name, duration) in CUTS.items():
        build(key, name, duration)
