"""Rebuild El cuarto punto in isolation, using the same sets, edit and score as The Fourth Point."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import av
import numpy as np
from scipy.io import wavfile

base=Path(__file__).resolve().parents[2]
os.chdir(base)
stage=Path('work/spanish')
es=Path('source/es')
for d in ('source','captions','watch','work/takes','work/clips','work/out','work/review'):
    (stage/d).mkdir(parents=True,exist_ok=True)
os.environ['FILM_LANG']='es'

def run(*args):
    subprocess.run([sys.executable,'-B',*args],cwd=stage,check=True)

def prepare():
    # Keep paths relative to the project root for all shared production scripts.
    for sibling in ['three-points','ten-high']:
        path=stage.parent/sibling
        if not path.exists():
            path.symlink_to((Path('..')/sibling).resolve(),target_is_directory=True)
    data=Path('scripts/figure_data/noise-film.json')
    (stage.parent/data.parent).mkdir(parents=True,exist_ok=True)
    shutil.copy2(Path('../..')/data,stage.parent/data)
    if Path('work/fonts').is_dir():
        shutil.copytree('work/fonts',stage/'work/fonts',dirs_exist_ok=True)
    for path in Path('source').iterdir():
        if path.is_file() and path.suffix in {'.py','.cpp','.h','.cjs','.json'}:
            shutil.copy2(path,stage/path)
    labels=json.loads((es/'screens.json').read_text())
    labels.update(json.loads((es/'graphics.json').read_text()))
    used=set()
    def translate(match):
        if match[1] not in labels:
            return match[0]
        used.add(match[1])
        return json.dumps(labels[match[1]],ensure_ascii=False)

    for name in ['screens','poster','edit']:
        path=stage/f'source/{name}.cjs'
        code=path.read_text().replace('../../scripts/figure_data/', '../scripts/figure_data/')
        code=re.sub(r"'([^'\n]*)'",translate,code)
        if name=='screens':
            code=code.replace('p.fillText(s,x,y)', "p.fillText(String(s).replace(/(\\d)\\.(\\d)/g,'$1,$2'),x,y,735-x)")
        if name=='edit':
            code=code.replace("'en-US'","'es-ES'")
            code=code.replace('["bajo","medio","alto"][1+y/2]','["baja","media","alta"][1+y/2]')
            code=code.replace('  font(size,face);p.fillStyle',r"""  if(!/CC BY|10\.\d{4}\//i.test(s))s=String(s).replace(/(\d)\.(\d)/g,'$1,$2')
  font(size,face);p.fillStyle""")
        path.write_text(code)
    if labels.keys()-used:
        raise ValueError(f'Update stale Spanish labels: {labels.keys()-used}')

    for filename in ['encode.py','verify.py']:
        path=stage/'source'/filename
        code=path.read_text().replace('../../scripts/figure_data/', '../scripts/figure_data/').replace("'eng'","'spa'").replace('Point.en.srt','Point.es.srt')
        code=code.replace('The Fourth Point','El cuarto punto').replace('English • Active learning in process development','Español • Aprendizaje activo en desarrollo de procesos')
        path.write_text(code)

def subtitles():
    # The optional Spanish track follows the cut of the English soundtrack.
    blocks=['WEBVTT']
    def stamp(t):
        ms=round(1000*t)
        return '00:%02d:%02d.%03d'%(ms//60000,ms//1000%60,ms%1000)
    lines=[s.split('|') for s in (es/'script.txt').read_text().splitlines()]
    for i,(start,end,_,text) in enumerate(lines):
        a,b=float(start),float(end)
        finish=min(float(lines[i+1][0])-.135 if i+1<len(lines) else 365,max(a+1.23,b+.28))
        a-=.052
        edges=[0,len(text)]
        if len(text)>62:
            edges.insert(1,min((abs(j-len(text)/2)-9*(text[j-1] in '.,?!'),j) for j,ch in enumerate(text) if ch==' ' and min(j,len(text)-j)>len(text)*.27)[1])
        for j,k in zip(edges,edges[1:]):
            x=stamp(a+(finish-a)*j/len(text))
            y=stamp(a+(finish-a)*k/len(text))
            blocks.append(f'{x} --> {y} line:3% position:50% align:center\n{text[j:k].strip()}')
    Path('captions/The-Fourth-Point.es.vtt').write_text('\n\n'.join(blocks)+'\n')

def dialogue():
    script=[s.split('|') for s in (es/'script.txt').read_text().splitlines()]
    lengths=json.loads((es/'lengths.json').read_text())
    with av.open(str(es/'voices.flac')) as f:
        assert f.streams.audio[0].codec_context.sample_rate==24000
        samples=np.concatenate([frame.to_ndarray().ravel() for frame in f.decode(audio=0)])
    lines=[]
    for i,((start,_,role,text),(a,n)) in enumerate(zip(script,lengths,strict=True)):
        assert a==round(float(start)*24000) and (not i or lines[-1][1]<a/24000)
        file=Path(f'work/takes/line-{i}.wav')
        wavfile.write(stage/file,24000,samples[a:a+n].astype('f')/32768)
        lines.append([a/24000,(a+n)/24000,role,text,str(file)])
    (stage/'work/dialog.json').write_text(json.dumps(lines,ensure_ascii=False))
    run('source/mix.py')
    subtitles()

def cameras():
    # Only exterior and prop shots without dialogue animation or text are reusable.
    for clip in Path('work/clips').glob('*.mp4'):
        if clip.stem.split('-')[-1] in {'plants','tower','yard','water','wake','key','files'}:
            shutil.copy2(clip,stage/clip)
    run('source/prepare.py')
    run('source/cameras.py','full')
    run('source/poster.py')

def deliver():
    run('source/verify.py')
    for src,dst in [('work/out/The-Fourth-Point.mp4','work/out/El-cuarto-punto.mp4'),
                    ('watch/widescreen.mp4','watch/widescreen-es.mp4'),
                    ('watch/widescreen.webp','watch/widescreen-es.webp'),
                    ('captions/Guion-es.txt','captions/Guion-es.txt'),
                    ('captions/The-Fourth-Point.es.srt','captions/The-Fourth-Point.es.srt')]:
        Path(dst).parent.mkdir(exist_ok=True,parents=True)
        shutil.copy2(stage/src,dst)

if __name__=='__main__':
    prepare()
    for step in (sys.argv[1:] or ['audio','cameras','stills','edit','verify']):
        if step=='stage':continue
        elif step=='audio':dialogue()
        elif step=='cameras':cameras()
        elif step=='stills':run('source/encode.py','stills')
        elif step=='edit':run('source/encode.py','full')
        elif step=='verify':deliver()
        else:raise ValueError(step)
