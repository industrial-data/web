"""Render web pictures with translated 3D displays, graphics and dialogue captions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unicodedata

import imageio_ffmpeg
from PIL import Image

from film_maps import ROOT, FILMS, paths

FF = imageio_ffmpeg.get_ffmpeg_exe()
I18N = ROOT/'scripts/i18n'
CODES = {'fr':'fra','it':'ita','pt-br':'por','ja':'jpn','zh':'zho','hi':'hin'}
NAMES = dict(E='Elena', T='Tom', A='Maya', L='Leo', M='Ruth')
RATE = 24000

def stamp(seconds):
    m,s=divmod(round(seconds*1000),60000)
    return f'00:{m:02}:{s//1000:02}.{s%1000:03}'


def write_captions(folder,lang,film,cues,work,terms):
    short=film=='short'
    kind='short' if short else 'widescreen'
    font={'zh':'Hiragino Sans GB','ja':'Hiragino Sans','hi':'Kohinoor Devanagari'}.get(lang,'Arial')
    w,h=(540,960) if short else (960,540)
    size=31 if short else 24
    # The picture has a separate caption band. Centre the speaker and dialogue
    # there so readers can see both lines even in the downloaded MP4.
    ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Line,{font},{size},&H00FAFAFA,&H000000FF,&H00130F08,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,20,20,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    vtt = 'WEBVTT\n\n'
    title=terms[{'short':'Three Points','three-points':'Three Points','ten-high':'Ten High','the-fourth-point':'The Fourth Point'}[film]]
    transcript = [title+' · '+terms['Short film' if short else 'Full film'],'']
    for start,end,role,text in cues:
        who=NAMES.get(role,'')
        line=(who+' · ' if who else '')+text
        # Optional translated subtitles sit above the English picture captions.
        vtt+=f'{stamp(start)} --> {stamp(end)} line:3%\n{line}\n\n'
        transcript.append(f'{stamp(start)[3:8]}   '+(who+'   ' if who else '')+text)
        width=sum(1 if unicodedata.east_asian_width(c) in 'WF' else .54 for c in text)+4
        limit=(4.5 if short else 1.92)*(w-50)
        px=min(size,int(limit/width))
        if short and not role:
            px=min(24,int(3.9*(w-50)/width))
        if lang in ('zh','ja'):
            # libass normally wraps at spaces. Give unspaced text explicit
            # lines and keep closing punctuation with the preceding word.
            capacity = (19 if not role else 15) if short else 37
            if len(text)+4 > capacity:
                parts=[]
                first=capacity-4
                while len(text)>first:
                    split=next((k for k in range(first,first//2,-1)
                                if text[k-1] in '、。！？，,.？'),first)
                    while split>1 and text[split] in '.,%！？、。！？，．％':
                        split-=1
                    parts.append(text[:split])
                    text=text[split:]
                    first=capacity
                parts.append(text)
                text=r'\N'.join(parts)
                px=min(px,(178 if short else 54)//len(parts))
        y=(711 if role else 845) if short else 506
        tag=rf'{{\pos({w//2},{y})\fs{px}}}'
        name=rf'{{\c&HCAECD4&\b1}}{who}{{\c&HFFFFFF&\b0}}'
        line=(name+' · ' if who else '')+text
        ass+=f'Dialogue: 0,{stamp(start)[:-1]},{stamp(end)[:-1]},Line,,0,0,0,,{tag}{line}\n'
    if film in ('ten-high','the-fourth-point'):
        for line in (folder/'captions/Recording-script.txt').read_text().split('\n\n')[-1].splitlines():
            if 'IndustrialData.org/' in line:transcript.append('https://'+line.split()[-1])
            if 'doi.org/' in line:transcript.append(line)
    (work/f'{kind}-{lang}.vtt').write_text(vtt.rstrip('\n')+'\n')
    (work/f'{kind}-{lang}.txt').write_text('\n'.join(transcript)+'\n')
    (work/'captions.ass').write_text(ass)


def textures(folder, film, work, env):
    src = folder/'source'
    (work/'work/review').mkdir(parents=True,exist_ok=True)
    (work/'watch').mkdir(exist_ok=True)
    def run(script,*args,**kw):
        subprocess.run(['node',str(src/script),*args],cwd=work,env=env,check=True,**kw)
    if folder.name=='three-points':
        for name,extra in [('pending',['waiting']),('dials',[])]:
            run('set.cjs','--displays-only',*extra)
            pic = Image.open(work/'dials.png').convert('RGBA')
            (work/'work'/f'{name}.raw').write_bytes(pic.tobytes())
        if film=='short':
            run('vertical/display.cjs')
            for n in ('gauge0','gauge1'):
                pic.paste(Image.open(work/(n+'.png')),(1536,1536))
                (work/'work'/(n+'.raw')).write_bytes(pic.tobytes())
    else:
        run('screens.cjs')


def make_poster(folder, film, plates, work, env, cmd):
    clip,frame = {'short':('home',0), 'three-points':('shiftend',0),
                  'ten-high':('arrival',68), 'the-fourth-point':('92-pier',44)}[film]
    pixels = subprocess.check_output([FF,'-v','error','-threads','1','-ss',str(frame/24),
                                      '-i',str(plates/f'clips/{clip}.mp4'),'-frames:v','1',
                                      '-pix_fmt','rgba','-f','rawvideo','-'])
    result = subprocess.check_output([*cmd,'poster',clip,str(frame)],cwd=work,env=env,input=pixels)
    if folder.name!='three-points':
        subprocess.run(['node',str(folder/'source/poster.cjs')],cwd=work,env=env,input=result,check=True)


def encode_film(film,lang,terms,voice,cues,work,stills=(),posters_only=False):
    folder,plates = paths(film)
    short = film=='short'
    base = 'short' if short else 'widescreen'
    dst = folder/f'watch/{base}-{lang}.mp4'
    work = work.resolve()
    env = dict(os.environ,FILM_LANG=lang,FILM_GRAPHICS=str(ROOT/'scripts/film_text.cjs'),FFMPEG=FF)
    textures(folder,film,work,env)
    cmd = ['node',str(ROOT/'scripts/film_picture.cjs'),film,str(plates),*map(str,stills)]
    if stills:
        subprocess.run(cmd,cwd=work,env=env,check=True)
        return
    make_poster(folder,film,plates,work,env,cmd)
    poster = work/f'watch/{base}.webp'
    if posters_only:
        poster.replace(dst.with_suffix('.webp'))
        return
    write_captions(folder,lang,film,cues,work,terms)
    # The Kokoro mix can be copied without resampling during a picture-only rebuild.
    if voice is None:
        audio = ['-i',str(dst),'-map','1:a:0','-c:a','copy']
    else:
        stem=folder/'work'/('vertical/final-score-effects.wav' if short else 'score-effects.wav')
        voice.tofile(work/'voice.f32')
        audio = ['-i',str(stem),'-f','f32le','-ar',str(RATE),'-ac','1','-i','voice.f32',
                 '-filter_complex','[1:a]volume=0.76[bg];[bg][2:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.94:latency=1[dub]',
                 '-map','[dub]','-c:a','aac','-ac','1','-ar','32000','-b:a','64k']
    ff=[FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','540x960' if short else '960x540',
        '-r','24','-i','-',*audio,'-map','0:v:0','-map_metadata','-1','-map_chapters','-1',
        '-filter_threads','1','-vf','ass=captions.ass','-c:v','libx264','-preset','veryfast','-threads','3',
        '-b:v','390k','-maxrate','850k','-bufsize','1700k','-pix_fmt','yuv420p','-movflags','+faststart',
        '-metadata:s:a:0','language='+CODES[lang],'-metadata:s:v:0','language='+CODES[lang],'video.mp4']
    with subprocess.Popen(cmd,cwd=work,env=env,stdout=subprocess.PIPE) as picture:
        try:
            subprocess.run(ff,cwd=work,stdin=picture.stdout,check=True)
        finally:
            picture.stdout.close()
        if picture.wait():
            raise RuntimeError(f'Picture failed for {film} in {lang}')
    import av
    with av.open(str(work/'video.mp4')) as video:
        expected = json.loads((folder/('source/vertical/cuts.json' if short else 'source/timeline.json')).read_text())[-1][0]
        if video.streams.video[0].frames!=round(expected*24):
            raise ValueError(f'Incomplete video for {film} in {lang}')
    (work/'video.mp4').replace(dst)
    poster.replace(dst.with_suffix('.webp'))
    for ext in ('.vtt','.txt'):
        name = dst.stem+ext
        (work/name).replace(folder/'captions'/name)
    print('Finished',film,lang,flush=True)


def rebuild(film,lang,stills,posters_only):
    folder,plates=paths(film)
    base='short' if film=='short' else 'widescreen'
    terms=json.loads((I18N/f'{lang}.json').read_text())
    rows=json.loads((I18N/'timeline.json').read_text())[film]+json.loads((I18N/'cards.json').read_text())[film]
    vtt=(folder/f'captions/{base}-{lang}.vtt').read_text().strip().split('\n\n')[1:]
    def seconds(stamp):
        h,m,s=stamp.split(':')
        return int(h)*3600+int(m)*60+float(s)
    cues=[]
    for row,block in zip(rows,vtt,strict=True):
        a,b=map(seconds,block.splitlines()[0].split(' line:')[0].split(' --> '))
        cues.append((a,b,row[2] if len(row)==4 else None,terms[row[-1]]))
    with tempfile.TemporaryDirectory(dir=plates) as tmp:
        work=Path(tmp)
        encode_film(film,lang,terms,None,cues,work,stills,posters_only)
        if stills:
            dest=plates/'preview'/lang
            dest.mkdir(exist_ok=True,parents=True)
            for frame in work.glob('frame-*.jpg'):
                frame.replace(dest/frame.name)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--film',choices=FILMS)
    parser.add_argument('--language',choices=CODES,action='append')
    preview=parser.add_mutually_exclusive_group()
    preview.add_argument('--stills',type=float,nargs='+')
    preview.add_argument('--posters-only',action='store_true')
    parser.add_argument('--jobs',type=int,default=2)
    args=parser.parse_args()
    with ThreadPoolExecutor(args.jobs) as pool:
        for film in ([args.film] if args.film else FILMS):
            list(pool.map(lambda lang:rebuild(film,lang,args.stills,args.posters_only),args.language or CODES))
