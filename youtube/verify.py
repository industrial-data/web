"""Audit the local upload kit, including all decoded timestamps and caption tracks."""
from prepare import *
from fractions import Fraction
import numpy as np
import re


def clock(text):
    h,m,s = text.replace(",",".").split(":")
    return int(h)*3600+int(m)*60+float(s)


def subtitles(path, duration):
    blocks=path.read_text(encoding="utf-8-sig").strip().split("\n\n")
    previous = 0
    for i, block in enumerate(blocks,1):
        number,timing,*lines=block.splitlines()
        a,b = map(clock,timing.split(" --> "))
        assert int(number)==i and previous<=a<b<=duration, (path,i,previous,a,b)
        assert lines and all(line.strip() for line in lines), (path,i)
        assert not re.search(r"Three\.js|Kokoro|Piper|line:\d+%",block), (path,i)
        previous=b
    return len(blocks)


def decode(file, duration, portrait):
    with av.open(str(file)) as movie:
        v, = movie.streams.video
        v.codec_context.thread_type = "AUTO"
        n=0
        for n,frame in enumerate(movie.decode(video=0),1):
            assert frame.pts*frame.time_base==Fraction(n-1,24)
            y=frame.planes[0]
            lum=np.frombuffer(y,dtype="uint8").reshape(-1,y.line_size)[:frame.height,:frame.width]
            if not portrait:
                assert lum[971:1050].max()<64, (n,lum[971:1050].max())
            else:
                band=lum[1268:1299,94:124].mean(axis=1)
                assert not any(band[j:j+4].min()>154 and band[j:j+4].mean()>max(band[j-5],band[j+8])+27 for j in range(9,18)), n
        assert n==duration*24
    print(file.name,n,"decoded frames, no embedded dialogue",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--video",action="store_true")
    parser.add_argument("--complete",action="store_true",help="Require every alternate mix")
    args=parser.parse_args()
    # The portrait sequels are built and checked separately by shorts.py.
    assert all((MEDIA/"upload"/f"{cut}.mp4").is_file() for cut in CUTS)
    for cut,duration in CUTS.items():
        name=cut[3:]
        file=MEDIA/"upload"/f"{cut}.mp4"
        if args.video:
            decode(file,duration,cut.startswith("04"))
            continue
        signature(file,duration)
        found=[]
        for lang in ["en",*LANGS]:
            base=HOME/"films"/cut/f"{name}.{lang}"
            count=subtitles(Path(str(base)+".srt"),duration)
            title,desc=Path(str(base)+".txt").read_text().strip().split("\n\n",1)
            assert 0<len(title)<=100 and 0<len(desc)<=5000
            if lang=="en":continue
            track=MEDIA/cut/f"{name}.{lang}.m4a"
            if track.exists():
                signature(track,duration)
                found.append(lang)
        print(cut,len(LANGS)+1,"caption files and descriptions. Alternate mixes:",found)
        if args.complete:assert found==LANGS
