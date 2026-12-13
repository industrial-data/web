"""Align ElevenLabs speaker takes to translated cues and mix against the original score."""
import argparse
import csv
import json
from pathlib import Path
import subprocess as sp
import numpy as np
from prepare import MEDIA,FILMS,CUTS,LANGS,FF,signature

RATE=48000
CODES=dict(es="spa",fr="fra",it="ita",ja="jpn",zh="zho",hi="hin",de="deu")
CODES["pt-br"]="por"


def read(path,channels=1):
    raw=sp.check_output([FF,"-v","error","-i",path,"-ar",str(RATE),"-ac",str(channels),"-f","f32le","-"])
    return np.frombuffer(raw,"<f4").reshape(-1,channels).squeeze()


def pauses(x,db=-38):
    step=240
    power=np.mean(x[:len(x)//step*step].reshape(-1,step)**2,axis=1)
    edges=np.diff(np.r_[0,(power<10**(db/10)).astype(int),0])
    return [(a*step,b*step) for a,b in zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1)) if a>0 and b<len(power)]


def trim(x):
    active=np.flatnonzero(abs(x)>max(0.0025,abs(x).max()*.012))
    if not len(active):raise ValueError("Silent line")
    return x[max(0,active[0]-1200):active[-1]+2200]


def split(job):
    key=job["key"]
    x=read(MEDIA/"takes"/(key+".mp3"))
    # The Spanish Roger takes have low levels and a continuous room noise floor.
    quiet = key.startswith("es-Tom-")
    if not quiet:
        x=trim(x*(.75/abs(x).max()))
    rows=job["rows"]
    tagged=job.get("model")=="eleven_v4"
    for threshold in ([-50] if quiet else [-38] if tagged else [-48,-42,-38,-34,-30]):
        gaps=sorted(pauses(x,threshold),key=lambda p:p[0]-p[1])
        selected=gaps[:len(rows)-1]
        if len(selected)==len(rows)-1 and all(b-a>RATE*(.80 if tagged else 1.23) for a,b in selected):
            break
    else:
        raise ValueError(f"{key} expected {len(rows)-1} breaks, detected {[round((b-a)/RATE,2) for a,b in gaps[:len(rows)]]}")
    cuts=[0]+sorted((a+b)//2 for a,b in selected)+[len(x)]
    if quiet:
        x = np.frombuffer(sp.check_output([FF,"-v","error","-f","f32le","-ar",str(RATE),"-ac","1","-i","-",
            "-af","highpass=f=90,afftdn=nf=-52:nr=14,volume=18","-f","f32le","-"],input=x.tobytes()),"<f4")
        # Take a short safety margin at either end of the detected SSML pauses.
        bounds = [0]+[max(0,b-11000) for a,b in sorted(selected)]
        ends = [a+11000 for a,b in sorted(selected)]+[len(x)]
        return [(row,trim(x[a:b])) for row,a,b in zip(rows,bounds,ends)]
    return [(row,trim(x[a:b])) for row,a,b in zip(rows,cuts,cuts[1:])]


def adjust(x,seconds,radio):
    # Remove excess pauses before changing tempo. Never cut the end of a word.
    excess=max(0,len(x)-int(seconds*RATE))
    for a,b in reversed(pauses(x,-42)):
        shorten=min(excess,b-a-7200)
        if shorten>0:
            at=(a+b-shorten)//2
            x=np.r_[x[:at],x[at+shorten:]]
            excess-=shorten
    speed=max(.91,len(x)/(RATE*seconds))
    filters=["highpass=f=280,lowpass=f=4200" if radio else "highpass=f=78"]
    if abs(speed-1)>.01:filters.append(f"atempo={speed:.6f}")
    out=sp.check_output([FF,"-v","error","-f","f32le","-ar",str(RATE),"-ac","1","-i","-",
                         "-af",",".join(filters),"-f","f32le","-"],input=x.astype("<f4").tobytes())
    y=np.frombuffer(out,"<f4").copy()
    y[:240]*=np.linspace(0,1,240)
    y[-720:]*=np.linspace(1,0,720)
    rms=lambda z:np.sqrt(np.mean(z**2))
    if not rms(y)>.0001:raise ValueError("Empty performance")
    y=np.tanh(.27*y/rms(y))
    y*=(.115 if radio else .128)/rms(y)
    return y,speed


def mix(cut,lang,rows):
    n=CUTS[cut]*RATE
    slug=cut[3:].removesuffix("-short")
    if slug=="three-points":
        stems=FILMS/slug/"soundtrack"/("short" if cut.startswith("04") else "widescreen")
        radios=[]
    else:
        stems=FILMS/"blender"/slug/"soundtrack"
        with (stems/"dialogue-en.csv").open() as f:
            radios=[(float(r[1]),float(r[2])) for r in csv.reader(f) if "Radio" in r]
    directory=MEDIA/cut
    base=f"{cut[3:]}.{lang}"
    bus=np.zeros((n,2),np.float32)
    rows.sort(key=lambda r:r[0]["start"])
    log=[]
    for i,(row,x) in enumerate(rows):
        a,b,who=row["start"],row["end"],row["role"]
        before=rows[i-1][0]["end"] if i else 0
        after=rows[i+1][0]["start"] if i+1<len(rows) else CUTS[cut]
        start=a-min(.075,max(0,a-before-.10)*.32)
        limit=b+min(.24,max(0,after-b-.10)*.60)
        radio=any(min(b,y)>max(a,z) for z,y in radios) or (cut.startswith("04") and a<5.64) or (cut.startswith("01") and a<17)
        y,speed=adjust(x,limit-start-.045,radio)
        off=round((start+min(.11,max(0,limit-start-len(y)/RATE)*.48))*RATE)
        stop=off+len(y)
        assert stop<=n and (not log or off>=log[-1][1]), (base,i,off,log[-1])
        pan={"Tom":-.056,"Elena":.052,"Ruth":0,"Maya":.039,"Leo":.055}[who]
        bus[off:stop]+=y[:,None]*np.sqrt([1-pan,1+pan])
        for channel,delay in enumerate((912,1272)):
            bus[off+delay:stop+delay,channel]+=y*.035
        log.append([off,stop,who,round(speed,3),row["line"]])
    with (directory/(base+".csv")).open("w") as f:
        writer=csv.writer(f)
        writer.writerow(["start_sample","end_sample","role","tempo","text"])
        writer.writerows(log)
    assert np.isfinite(bus).all()
    bus=np.clip(bus,-.65,.65)
    dialogue=directory/(base+".flac")
    def write(path,options):
        sp.run([FF,"-y","-v","error","-f","f32le","-ar",str(RATE),"-ac","2","-i","-",*options,path],
               input=bus.tobytes(),check=True)
    write(dialogue,["-sample_fmt","s16"])
    for stem in ("music","effects","scene-effects","wait" if slug=="three-points" else "suspense"):
        bus+=read(stems/(stem+".flac"),2)
    peak=np.max(abs(bus))
    if peak>.90:bus*=.90/peak
    track=directory/(base+".m4a")
    write(track,["-c:a","aac","-b:a","224k","-metadata:s:a:0","language="+CODES[lang],"-movflags","+faststart"])
    signature(track,CUTS[cut])
    speeds=[l[3] for l in log]
    print(base,len(rows),"lines, max tempo",max(speeds),"above 1.65",sum(s>1.65 for s in speeds),"peak",round(float(peak),3),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--language",choices=LANGS)
    parser.add_argument("--cut",choices=CUTS)
    args=parser.parse_args()
    jobs=json.loads((MEDIA/"jobs.json").read_text())
    for lang in LANGS:
        if args.language and args.language!=lang:continue
        groups={cut:[] for cut in CUTS}
        for job in jobs:
            if job["lang"]!=lang:continue
            if args.check and not (MEDIA/"takes"/(job["key"]+".mp3")).exists():continue
            try:
                for row,sound in split(job):
                    groups[row["cut"]].append((row,sound))
            except ValueError as e:
                if not args.check:raise
                print(e)
        if args.check:
            print(lang,sum(map(len,groups.values())),"lines found")
            continue
        for cut,rows in groups.items():
            if rows and (not args.cut or args.cut==cut):mix(cut,lang,rows)
