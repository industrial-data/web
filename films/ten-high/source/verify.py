"""Decode the two deliveries. Check every frame, caption window and dialogue interval."""
from pathlib import Path
import json, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile
import av
from PIL import Image

# Compare the middle of every cut with its Three.js review frame. Both
# deliveries must match the current edit, even when reusing rendered segments.
timeline=json.load(open('source/timeline.json'))
review={}
for row,after in zip(timeline,timeline[1:]):
    clip=Path('work/clips')/(row[1]+'.mp4')
    assert clip.is_file(),clip
    begin,end=round(row[0]*24),round(after[0]*24)
    mid=(begin+end)//2
    with av.open(str(clip)) as scene:
        v=scene.streams.video[0]
        offset=round(row[3]*24) if len(row)>3 else 0
        assert v.average_rate==24 and v.frames>=end-begin+offset
    photo=Path(f'work/review/f{mid}.jpg')
    if not photo.is_file():
        raise FileNotFoundError('Run bash build.sh stills to generate review frames')
    with Image.open(photo) as proof:
        review[mid]=np.asarray(proof.resize((320,180)),dtype=float)


D,F=372,24
sr,reference=wavfile.read('work/mix.wav',mmap=True)
assert sr==48000
cues=json.load(open('work/cues.json'))
lines=json.load(open('work/dialog.json'))
assert all(a[1]<=b[0] for a,b in zip(cues,cues[1:]))
assert ' '.join(s for _,_,_,s in cues)==' '.join(s for _,_,_,s,_ in lines)
spanish=os.getenv('FILM_LANG')=='es'
for extension in (('es.srt',) if spanish else ('en.srt','es.vtt')):
    assert Path('captions/Ten-High.'+extension).read_text().count('-->')==len(cues)
def check(test):
    path,w,h=test
    with av.open(path) as f:
        v,=f.streams.video
        a,=f.streams.audio
        assert v.metadata['language']==a.metadata['language']==('spa' if spanish else 'eng')
        assert v.codec_context.name=='h264' and a.codec_context.name=='aac'
        assert (v.codec_context.width,v.codec_context.height)==(w,h)
        assert v.frames==D*F and v.duration*v.time_base==D and v.average_rate==F
        assert a.codec_context.channels==2 and a.codec_context.sample_rate==sr
        assert abs(a.duration*a.time_base-D)<.001
        v.codec_context.thread_type='AUTO'
        differences=[]
        errors=[]
        for i,fr in enumerate(f.decode(v)):
            assert fr.pts*fr.time_base==i/F or float(fr.pts*fr.time_base)==i/F
            if i in review:
                current=np.asarray(fr.to_image().resize((320,180)),dtype=float)
                error=np.abs(current-review[i])[23:157].mean()
                assert error<5.0,(path,i,'Review frame mismatch',error)
                errors.append(error)
            plane=fr.planes[0]
            y=np.frombuffer(plane,dtype='u1').reshape(-1,plane.line_size)[:h,:w]
            present=y[round(h*.898):round(h*.972)].max()>85
            expected=any(start<=i/F<stop for start,stop,*_ in cues)
            if present!=expected:differences.append(i)
            if F<=i<(D-1)*F:
                assert y[h//8:7*h//8:8,::8].max()>62,('dark',i)
        assert i+1==D*F and not differences, differences[:10]
    with av.open(path) as f:
        sound=np.concatenate([a.to_ndarray() for a in f.decode(audio=0)],axis=1).T
    assert len(sound)>=len(reference)
    scores=[]
    for a,b,*_ in lines:
        window=slice(round(a*sr),round(b*sr))
        scores.append(np.corrcoef(reference[window].mean(axis=1),sound[window].mean(axis=1))[0,1])
    assert len(errors)==len(review)
    print(path, w,h, D*F, 'frames,',len(cues),'captions,',len(errors),'shot matches. Max pixel error',round(max(errors),3),'Lowest audio correlation', min(scores), flush=True)
    assert min(scores)>.98
with ThreadPoolExecutor(2) as pool:
    list(pool.map(check,[('work/out/Ten-High.mp4',1920,1080),('watch/widescreen.mp4',1280,720)]))
