"""Rebuild Diez seguidos in isolation, using the same sets, edit and score as Ten High."""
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
    first=stage.parent/'three-points'
    if not first.exists():
        first.symlink_to(Path('../three-points').resolve(),target_is_directory=True)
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
        code=path.read_text()
        # The input phase key is in the recorded dataset, distinct from its caption.
        code=code.replace("==='Heat'",'==="Heat"')
        code=re.sub(r"'([^'\n]*)'",translate,code)
        if name=='screens':
            code=code.replace('p.fillText(s,x,y)', "p.fillText(String(s).replace('.',','),x,y,735-x)")
        if name=='edit':
            code=code.replace('  font(size,face);p.fillStyle',r"""  if(!/arxiv|10\.\d{4}\//i.test(s))s=String(s).replace(/(\d)\.(\d)/g,'$1,$2')
  font(size,face);p.fillStyle""")
        path.write_text(code)
    if labels.keys()-used:
        raise ValueError(f'Update stale Spanish labels: {labels.keys()-used}')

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

def cameras():
    # Reuse the language-independent particle simulation and silent exterior plates.
    for name in ('bridges.bin','cohesive.bin'):
        if (Path('work')/name).exists():
            shutil.copy2(Path('work')/name,stage/'work'/name)
    for shot in ('entry towers plant day rails shift drum sun closing inside-final flow-final blade-final '
                 'load-final shear drumclose feedbed waiting driver away clear').split():
        clip=Path('work/clips')/(shot+'.mp4')
        if clip.exists():shutil.copy2(clip,stage/clip)
    run('source/prepare.py')
    run('source/cameras.py','full')

def deliver():
    run('source/verify.py')
    for src,dst in [('work/out/Ten-High.mp4','work/out/Diez-seguidos.mp4'),
                    ('watch/widescreen.mp4','watch/widescreen-es.mp4'),
                    ('watch/widescreen.webp','watch/widescreen-es.webp'),
                    ('captions/Guion-es.txt','captions/Guion-es.txt'),
                    ('captions/Ten-High.es.srt','captions/Ten-High.es.srt')]:
        Path(dst).parent.mkdir(exist_ok=True,parents=True)
        shutil.copy2(stage/src,dst)

if __name__=='__main__':
    prepare()
    for step in (sys.argv[1:] or ['audio','cameras','stills','edit','verify']):
        if step=='audio':dialogue()
        elif step=='cameras':cameras()
        elif step=='stills':run('source/encode.py','stills')
        elif step=='edit':run('source/encode.py','full')
        elif step=='verify':deliver()
        else:raise ValueError(step)
