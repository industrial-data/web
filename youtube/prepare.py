"""Build exactly four English pictures and matching audio assets for YouTube."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess as sp
import shutil
import av
import imageio_ffmpeg

HOME = Path(__file__).resolve().parent
FILMS = HOME.parent / "films"
MEDIA = HOME / "media"
FF = os.environ.get("FFMPEG") or imageio_ffmpeg.get_ffmpeg_exe()
CUTS = {"01-three-points":280, "02-ten-high":372, "03-the-fourth-point":392, "04-three-points-short":117}
LANGS = ["es","fr","it","pt-br","ja","zh","hi","de"]


def ff(*args):
    sp.run([FF,"-v","error","-nostdin","-y",*args],check=True)


def signature(path, duration):
    with av.open(str(path)) as clip:
        a, = clip.streams.audio
        assert (a.duration*a.time_base,a.codec_context.sample_rate,a.codec_context.channels)==(duration,48000,2), path
        return hashlib.sha256(b"".join(bytes(p) for p in clip.demux(a))).digest()


def prepare(cut, duration, audio_only):
    name = cut[3:]
    short = name.endswith("-short")
    slug = name.removesuffix("-short")
    first = slug=="three-points"
    base = FILMS/"blender"/slug
    label = "Short" if short else "Blender"
    screening = base / f"{slug.title().replace('-', ' ')} - {label}.mp4"
    out = MEDIA / cut
    out.mkdir(exist_ok=True,parents=True)
    for folder in ("upload","dialogue"):
        (MEDIA/folder).mkdir(exist_ok=True)
    edition = "short" if short else "widescreen"
    stems = FILMS/slug/"soundtrack"/edition if first else base/"soundtrack"
    # Isolated dialogue keeps the music, ambience and timed effects out of the translator.
    source = MEDIA/"dialogue"/f"{cut}.en.mp3"
    ff("-i",stems/"dialogue-en.flac","-ac","1","-ar","48000","-b:a","192k",source)
    if first:
        spanish = base/"es"/f"Tres puntos menos - {label}.mp4"
        dub = out/f"{name}.es.m4a"
        ff("-i",spanish,"-map","0:a:0","-c","copy","-map_chapters","-1",dub)
        assert signature(spanish,duration)==signature(dub,duration)
        shutil.copyfile(base/"es"/edition/"subtitulos.es.srt",HOME/"films"/cut/f"{name}.es.srt")
    if audio_only:
        return
    target = MEDIA/"upload"/f"{cut}.mp4"
    tmp = out/"encoding.mp4"
    if short:
        # This text-free layer has no Spanish caption or speaker label. The art is English.
        picture = base/"es/short/imagen.mp4"
        options = ["-c:v","copy"]
    else:
        picture = base/"work"/screening.name.replace("Blender","master")
        if not picture.exists():
            picture = screening
        assert signature(picture,duration)==signature(screening,duration)
        # Compositors clip the entire film to rows 135..944. Restore the empty lower matte.
        options = ["-vf","drawbox=x=0:y=952:w=iw:h=128:color=0x020507:t=fill",
                   "-c:v","libx264","-threads","6","-crf","15","-preset","fast","-pix_fmt","yuv420p","-g","48"]
    ff("-i",picture,"-i",screening,"-map","0:v:0","-map","1:a:0","-map_chapters","1","-map_metadata","1",
       *options,"-c:a","copy","-metadata:s:a:0","language=eng","-movflags","+faststart",tmp)
    assert signature(tmp,duration)==signature(screening,duration)
    with av.open(str(tmp)) as clip:
        v, = clip.streams.video
        assert (v.frames,v.average_rate,v.duration*v.time_base)==(duration*24,24,duration)
        assert (v.codec_context.width,v.codec_context.height)==((1080,1920) if short else (1920,1080))
    tmp.replace(target)
    print(target,duration,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio-only",action="store_true")
    parser.add_argument("--cut", choices=CUTS)
    args=parser.parse_args()
    for cut,duration in reversed(CUTS.items()):
        if args.cut in (None,cut):
            prepare(cut,duration,args.audio_only)
