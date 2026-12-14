"""Decode every localized release and compare rendered glyphs, timing and AAC."""
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import json
import av
import numpy as np
from PIL import Image
from prepare import MEDIA, HOME, LANGS, signature
from verify import clock, subtitles
from local_finish import DURATIONS, ISO


def check(job):
    cut, folder, code = job
    duration = DURATIONS[cut-1]
    name = folder.name
    base = MEDIA/'localized'/code
    movie = base / f'{name}.{code}.mp4'
    cards = base/'edit'/name
    stem = f'{name[3:]}.{code}'
    cues = json.loads((cards/'cues.json').read_text())
    source = folder/(stem+'.srt')
    assert len(cues) == subtitles(source,duration)
    for cue, block in zip(cues,source.read_text().strip().split('\n\n')):
        _, timing, *lines = block.splitlines()
        assert cue['message'] == ' '.join(lines)
        assert [cue['a'],cue['b']] == [int(clock(t)*24+.5) for t in timing.split(' --> ')]
    audio = signature(movie,duration)
    assert audio == signature(MEDIA/name/(stem+'.m4a'),duration)
    cover = HOME/'thumbnails'/code/(name+'.jpg')
    dims = (1080,1920) if cut>3 else (1920,1080)
    assert Image.open(cover).size == tuple(2*x for x in dims)
    assert cover.stat().st_size < 2*1024**2
    title = (folder/(stem+'.txt')).read_text().splitlines()[0]
    assert len(title)<=100
    with av.open(str(movie)) as clip:
        v, = clip.streams.video
        a, = clip.streams.audio
        assert clip.metadata['title']==title and a.metadata['language']==ISO[code]
        assert (v.codec_context.width,v.codec_context.height)==dims
        assert v.average_rate==24 and v.frames==duration*24
        v.codec_context.thread_count=3
        v.codec_context.thread_type='AUTO'
        j=0
        lowest=255
        for n,f in enumerate(clip.decode(video=0)):
            assert f.pts*f.time_base==Fraction(n,24), (movie,n)
            if j>=len(cues):continue
            cue=cues[j]
            if n==cue['a']:
                ref=np.asarray(Image.open(cards/cue['file']).convert('RGBA'))
                y,x=np.where((ref[:,:,0]>230)&(ref[:,:,3]>235))
                assert len(y)>25
                y+=cue['y']
                mask=(y[::7],x[::7])
            if n>=cue['a']:
                plane=f.planes[0]
                lum=np.frombuffer(plane,dtype=np.uint8).reshape(-1,plane.line_size)
                ink=lum[mask].mean()
                lowest=min(lowest,ink)
                assert ink>170, (movie,n,j,ink)
                if n+1==cue['b']:j+=1
        assert j==len(cues) and n+1==duration*24
    print(movie.name,n+1,j,round(lowest),audio.hex(),flush=True)
    return n+1,j


if __name__=='__main__':
    jobs = [(i,f,l) for i,f in enumerate(sorted((HOME/'films').glob('0*-*')),1) for l in LANGS]
    assert len(jobs)==48
    with ThreadPoolExecutor(2) as pool:
        results=[pool.submit(check,j) for j in jobs]
    failed=[(j,r.exception()) for j,r in zip(jobs,results) if r.exception()]
    if failed:raise AssertionError(failed)
    print('Frames, captions:',np.sum([r.result() for r in results],axis=0))
