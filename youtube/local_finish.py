"""Conform the timed caption cards to the picture and preserve the original AAC."""
import json
import sys
import subprocess as sp
import av
from PIL import Image
from prepare import MEDIA, HOME, FF, signature

DURATIONS=[280,372,392,117,128,139]
ISO=dict(es='spa',de='deu',fr='fra',it='ita',ja='jpn',zh='zho',hi='hin')
ISO['pt-br']='por'

def finish(cut,lang):
    name=sorted((HOME/'films').glob('0*-*'))[cut-1].name
    audio=MEDIA/name/f'{name[3:]}.{lang}.m4a'
    title=(HOME/'films'/name/f'{name[3:]}.{lang}.txt').read_text().splitlines()[0]
    folder=MEDIA/'localized'/lang
    edit=folder/'edit'/name
    final=folder/f'{name}.{lang}.mp4'
    duration=DURATIONS[cut-1]
    expected=signature(audio,duration)
    tmp=edit/'mux.mp4'
    cues=json.loads((edit/'cues.json').read_text())
    width,height=(1080,1920) if cut>3 else (1920,1080)
    y=min(c['y'] for c in cues)
    size=width,max(c['y'] for c in cues)-y+(292 if cut>3 else 128)
    blank=Image.new('RGBA',size)
    blank.save(edit/'gap.png')
    lst=['ffconcat version 1.0']
    def interval(file,frames):
        assert frames>=0
        if frames:
            lst.extend([f"file '{file}'",'option framerate 24',f'duration {frames/24:.9f}'])
    prev=0
    for cue in cues:
        interval('gap.png',cue['a']-prev)
        pic=cue['file']
        if cut==4:
            card=blank.copy()
            card.paste(Image.open(edit/pic),(0,cue['y']-y))
            pic='pad'+pic
            card.save(edit/pic,compress_level=1)
        interval(pic,cue['b']-cue['a'])
        prev=cue['b']
    interval('gap.png',24*duration-prev+1)
    lst.extend(["file 'gap.png'",'option framerate 24'])
    concat=edit/'cards.ffconcat'
    concat.write_text('\n'.join(lst)+'\n')
    if not final.exists() and (edit/'burned.json').exists():
        assert json.loads((edit/'burned.json').read_text())==cues
        sp.run([FF,'-v','error','-y','-i',edit/'picture.mp4','-i',audio,
                '-map','0:v','-map','1:a','-c','copy','-map_metadata','-1','-map_chapters','-1',
                '-movie_timescale','24000','-movflags','+faststart','-metadata','title='+title,
                '-metadata:s:a:0','language='+ISO[lang],tmp],check=True)
    elif not final.exists():
        sp.run([FF,'-v','error','-y','-threads','2','-i',edit/'picture.mp4','-i',audio,
                '-f','concat','-safe','0','-i',concat,'-filter_complex_threads','2',
                '-filter_complex',f'[2:v]fps=24,format=yuva420p[cc];[0:v][cc]overlay=x=0:y={y}:shortest=1:format=yuv420[out]',
                '-t',str(duration),'-map','[out]','-map','1:a','-c:a','copy','-map_metadata','-1','-map_chapters','-1',
                '-c:v','libx264','-preset','veryfast','-threads','3','-crf','16','-g','48',
                '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                '-movie_timescale','24000','-movflags','+faststart','-metadata','title='+title,
                '-metadata:s:a:0','language='+ISO[lang],tmp],check=True)
    file=final if final.exists() else tmp
    assert signature(file,duration)==expected,file
    with av.open(str(file)) as clip:
        v,=clip.streams.video
        assert (v.frames,v.average_rate,v.codec_context.width,v.codec_context.height,v.duration*v.time_base)==(duration*24,24,width,height,duration),file
    if file==tmp:tmp.replace(final)
    print(final,len(cues),'captions',expected.hex(),flush=True)

if __name__=='__main__':finish(int(sys.argv[1]),sys.argv[2])
