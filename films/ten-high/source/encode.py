"""Frame-accurate edit with synchronized 48 kHz audio, master and web outputs."""
from pathlib import Path
import subprocess as sp, os, json, sys, math, hashlib
from fractions import Fraction
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile
import av

timeline=json.load(open('source/timeline.json'))
fps=24
frame=lambda t:math.floor(t*fps+.5)
total=frame(timeline[-1][0])
cuts=[frame(a[0]) for a in timeline]
key=lambda i:next(j-1 for j,t in enumerate(cuts) if t>i)
def picture(indices,stills=False):
    """Feed the compositor each moving shot, skipping intervening frames for previews."""
    mode='stills' if stills else 'render'
    cmd=['node','source/edit.cjs',json.dumps(list(indices)),mode]
    with sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.PIPE) as proc:
        clip=None
        last=-1
        for i in indices:
            j=key(i)
            row=timeline[j]
            if j!=last:
                if clip:clip.close()
                clip=av.open('work/clips/'+row[1]+'.mp4')
                video=clip.streams.video[0]
                offset=cuts[j]-frame(row[3] if len(row)>3 else 0)
                assert video.frames>=cuts[j+1]-offset,(row,video.frames,cuts[j+1]-offset)
                frames=clip.decode(video=0)
                last=j
            while offset<=i:
                fr=next(frames)
                offset+=1
            proc.stdin.write(fr.to_ndarray(format='rgba').tobytes())
            proc.stdin.flush()
            if not stills:
                raw=proc.stdout.read(1920*1080*4)
                if len(raw)!=1920*1080*4:raise RuntimeError('No frame at '+str(i))
                yield av.VideoFrame.from_ndarray(np.frombuffer(raw,'u1').reshape(1080,1920,4),format='rgba')
        if clip:clip.close()
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Compositor failed')

# Keep independently rerenderable, lossless-in-time segments. H.264 is copied on final mux.
pieces=Path('work/parts')
pieces.mkdir(exist_ok=True)
profiles=[('master',1920,1080,'16','veryfast'),('web',1280,720,'21','fast')]
def fingerprint(start,end):
    # Replacing a shot, caption or overlay automatically invalidates the dependent parts.
    digest=hashlib.sha256()
    for path in ['source/edit.cjs','source/encode.py','source/timeline.json','source/data.json','work/cues.json']:
        digest.update(Path(path).read_bytes())
    for i in range(key(start),key(end-1)+1):
        info=Path('work/clips/'+timeline[i][1]+'.mp4').stat()
        digest.update(f'{info.st_mtime_ns} {info.st_size}'.encode())
    return digest.hexdigest()
def render(pair):
    start,end=pair
    tag=pieces/f'{start}.sha256'
    signature=fingerprint(start,end)
    if tag.exists() and tag.read_text()==signature and all((pieces/f'{k}-{start}.mp4').exists() for k,*_ in profiles):return
    print('Rendering',start/fps,end/fps,flush=True)
    outs=[]
    for k,w,h,quality,speed in profiles:
        dest=av.open(str(pieces/f'{k}-{start}.tmp.mp4'),'w')
        v=dest.add_stream('libx264',rate=fps)
        v.codec_context.width=w;v.codec_context.height=h
        v.codec_context.pix_fmt='yuv420p'
        v.codec_context.options={'preset':speed,'crf':quality,'threads':'3','bf':'0','g':'96'}
        outs.append((dest,v,w,h))
    for j,f in enumerate(picture(range(start,end))):
        for dest,v,w,h in outs:
            yuv=f.reformat(w,h,'yuv420p',interpolation='BILINEAR' if w==1920 else 'BICUBIC')
            yuv.pts=j
            dest.mux(v.encode(yuv))
    for (k,*_),(dest,v,w,h) in zip(profiles,outs):
        dest.mux(v.encode())
        dest.close()
        (pieces/f'{k}-{start}.tmp.mp4').replace(pieces/f'{k}-{start}.mp4')
    tag.write_text(signature)
def finish(profile,pairs,filename):
    sr,audio=wavfile.read('work/mix.wav',mmap=True)
    assert sr==48000 and len(audio)==total*2000
    out=av.open(filename,'w',options={'movflags':'+faststart'})
    spanish=os.getenv('FILM_LANG')=='es'
    language='spa' if spanish else 'eng'
    out.metadata.update(title='Diez seguidos' if spanish else 'Ten High',artist='IndustrialData.org',
                        comment='East Quay II • Dramatización basada en 71 lotes de un secador' if spanish else
                                'East Quay II • A dramatization based on 71 dryer batches')
    a=out.add_stream('aac',rate=sr)
    a.codec_context.layout='stereo';a.codec_context.bit_rate=192000 if profile=='master' else 128000
    a.metadata['language']=language
    sample=0
    for start,end in pairs:
        with av.open(str(pieces/f'{profile}-{start}.mp4')) as part:
            v=part.streams.video[0]
            assert v.frames==end-start
            if start==0:
                video=out.add_stream_from_template(v)
                video.metadata['language']=language
            for packet in part.demux(v):
                if packet.dts is None:continue
                packet.stream=video
                delta=int(Fraction(start,fps)/packet.time_base)
                packet.pts+=delta;packet.dts+=delta
                until=round(packet.pts*packet.time_base*sr)+2000
                out.mux(packet)
                while sample<until and sample<len(audio):
                    samples=audio[sample:sample+1024]
                    af=av.AudioFrame.from_ndarray(np.ascontiguousarray(samples.T,dtype='float32')/32768,format='fltp',layout='stereo')
                    af.pts=sample;af.sample_rate=sr;af.time_base=Fraction(1,sr)
                    out.mux(a.encode(af));sample+=len(samples)
    assert sample==len(audio)
    out.mux(a.encode())
    out.close()

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='stills':
        indices=sorted(set(frame(float(x)) for x in sys.argv[2:])) or [(a+b)//2 for a,b in zip(cuts,cuts[1:])]
        list(picture(indices,True))
    else:
        pairs=[(i,min(total,i+24*12)) for i in range(0,total,24*12)]
        if mode!='mux':
            with ThreadPoolExecutor(max_workers=2) as pool:
                list(pool.map(render,pairs if mode=='full' else [pairs[int(i)] for i in sys.argv[2:]]))
        if mode in ['full','mux']:
            finish('master',pairs,'work/out/Ten-High.mp4')
            finish('web',pairs,'watch/widescreen.mp4')
