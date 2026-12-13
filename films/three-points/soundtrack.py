"""Rebuild the English mixes or audition a replacement dialogue stem on a localized picture."""
import argparse
import os
from pathlib import Path
import subprocess
import wave

import numpy as np


ROOT = Path(__file__).resolve().parent
FF = os.environ.get("FFMPEG", "ffmpeg")
RATE = 48000
DURATION = {"widescreen": 280, "short": 117}


def decode(path, seconds):
    raw = subprocess.check_output([
        FF, "-v", "error", "-i", str(path), "-map", "0:a:0", "-ar", str(RATE),
        "-ac", "2", "-f", "s16le", "-",
    ])
    samples = np.frombuffer(raw, "<i2").reshape(-1, 2)
    if len(samples) != seconds * RATE:
        raise ValueError(f"{path} has {len(samples)} frames, expected {seconds * RATE}")
    return samples.astype(np.int32)


def write(path, samples):
    if np.max(np.abs(samples)) >= 32767:
        raise ValueError(f"Clipping in {path.name}. Lower the gain of the input stem.")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as stream:
        stream.setparams((2, 2, RATE, 0, "NONE", "NONE"))
        stream.writeframes(samples.astype("<i2").tobytes())


def mix(cut, dialogue=None):
    stems = ROOT / "soundtrack" / cut
    seconds = DURATION[cut]
    bed = decode(stems / "music.flac", seconds) + decode(stems / "effects.flac", seconds)
    # Keep the new picture cues and the suspense beat independent of each performance.
    bed += decode(stems / "scene-effects.flac", seconds)
    bed += decode(stems / "wait.flac", seconds)
    voices = decode(dialogue or stems / "dialogue-en.flac", seconds)
    if dialogue:
        return bed + voices
    # Keep the existing paths used by master.sh, vertical/finish.sh and the dub renderer.
    work = ROOT / "work"
    prefix = work / "vertical" if cut == "short" else work
    name = "final-" if cut == "short" else ""
    write(prefix / (name + "score-effects.wav"), bed)
    write(prefix / (name + "dialogue.wav"), voices)
    write(prefix / (name + "mix.wav"), bed + voices)
    print(f"{cut} English mix and stems written to {prefix}")


def dub(cut, language, dialogue):
    suffix = "" if language == "en" else "-" + language
    source = ROOT / "watch" / f"{cut}{suffix}.mp4"
    folder = ROOT / "work" / "dubs" / language
    soundtrack = folder / f"{cut}.wav"
    write(soundtrack, mix(cut, dialogue))
    movie = folder / source.name
    # Preserve the localized picture, burned captions and original stream language.
    subprocess.run([
        FF, "-v", "error", "-y", "-i", str(source), "-i", str(soundtrack),
        "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "0", "-map_chapters", "0",
        "-map_metadata:s:v:0", "0:s:v:0", "-map_metadata:s:a:0", "0:s:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "144k", "-movflags", "+faststart", str(movie),
    ], check=True)
    print(movie)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cut", choices=DURATION)
    parser.add_argument("--language", choices=["en", "es", "fr", "it", "pt-br", "ja", "zh", "hi"])
    parser.add_argument("--dialogue", type=Path, help="Timed, full-length dialogue without music or effects")
    args = parser.parse_args()
    if args.dialogue or args.language:
        if not (args.cut and args.language and args.dialogue):
            parser.error("A dub requires --cut, --language and --dialogue")
        dub(args.cut, args.language, args.dialogue)
    else:
        for cut in [args.cut] if args.cut else DURATION:
            mix(cut)
