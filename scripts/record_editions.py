"""Build the dubbed web cuts and two-minute narrations from the translation catalogs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unicodedata

from render_editions import encode_film, FF, RATE, I18N, ROOT
import numpy as np
from kokoro_onnx import Kokoro
from onnxruntime import InferenceSession, SessionOptions
from scipy.io import wavfile

TIMES = json.loads((I18N / 'timeline.json').read_text())
CARDS = json.loads((I18N / 'cards.json').read_text())
DURATIONS = {'short':117, 'three-points':280, 'ten-high':372, 'the-fourth-point':392}

# The last two columns control pitch and speed within a role, including languages
# with fewer voice profiles than speakers. N is the research narrator.
CAST = {
    'fr': ['ff_siwis'] * 6,
    'it': ['if_sara','im_nicola','if_sara','im_nicola','if_sara','if_sara'],
    'pt-br': ['pf_dora','pm_alex','pf_dora','pm_santa','pf_dora','pf_dora'],
    'ja': ['jf_alpha','jm_kumo','jf_tebukuro','jm_kumo','jf_gongitsune','jf_alpha'],
    'zh': ['zf_xiaobei','zm_yunjian','zf_xiaoyi','zm_yunxi','zf_xiaoxiao','zf_xiaobei'],
    'hi': ['hf_alpha','hm_omega','hf_beta','hm_psi','hf_alpha','hf_beta'],
}


def phonemizer(lang, engine):
    if lang == 'ja':
        from misaki.ja import JAG2P
        converter = JAG2P()
    elif lang == 'zh':
        from misaki.zh import ZHG2P
        converter = ZHG2P()
    else:
        def western(text):
            text = text.replace('’', "'").replace('।','.')
            if lang != 'hi':
                point = {'fr':' virgule ', 'pt-br':' vírgula ', 'it':' virgola '}[lang]
                text = re.sub(r'(?<=\d)[,.](?=\d)',point,text)
            return engine.tokenizer.phonemize(text, 'fr-fr' if lang == 'fr' else lang)
        return western
    def east(text):
        text = unicodedata.normalize('NFKC',text).replace('AI','エーアイ' if lang=='ja' else '人工智能')
        text = text.replace('X3','エックスさん' if lang=='ja' else '艾克斯三')
        if lang=='ja':
            text = text.replace('%','パーセント')
            text = re.sub(r'(?<=\d)\.(?=\d)','点',text)
        return converter(text)[0]
    return east


def synthesize(lang, role, text, convert, engine, cache):
    name = CAST[lang]['ETALMN'.index(role)]
    pitch = dict(E=1, T=.94, A=1.075, L=1.03, M=.935, N=1)[role]
    if lang=='fr' and role in 'TL':
        pitch = .80 if role=='T' else .87
    speed = dict(E=1.05, T=1.03, A=1.04, L=1.07, M=1.04, N=1.02)[role]
    phonemes = convert(text)
    tokens = engine.tokenizer.tokenize(phonemes)
    if not tokens or len(phonemes)>490:
        raise ValueError((text,phonemes))
    key = sha256(f'{name}-{speed}-{phonemes}'.encode()).hexdigest()
    target = cache/(key+'.npy')
    if not target.exists():
        samples, rate = engine.create(phonemes, voice=name, speed=speed, is_phonemes=True)
        if rate!=RATE or not np.isfinite(samples).all():
            raise ValueError(text)
        active = np.flatnonzero(abs(samples)>.002)
        samples = samples[max(0,active[0]-720):active[-1]+1080]
        np.save(target,samples.astype('<f4'))
    return np.load(target),pitch


def fit(samples,pitch,seconds):
    tempo = max(1.,len(samples)/RATE/(seconds-.055))
    # Time stretching preserves pitch. Compensate for the role's pitch shift too.
    speed = tempo/pitch
    filters = [f'asetrate={round(RATE*pitch)}',f'aresample={RATE}']
    while speed>1.8:
        filters.append('atempo=1.5')
        speed /= 1.5
    filters.append(f'atempo={speed:.6f}')
    out = subprocess.run([FF,'-v','error','-f','f32le','-ar',str(RATE),'-ac','1','-i','-',
        '-af',','.join(filters),'-f','f32le','-'],input=samples.tobytes(),stdout=subprocess.PIPE,check=True)
    clip = np.frombuffer(out.stdout,dtype='<f4').copy()
    if not len(clip) or np.max(abs(clip))<.001:
        raise ValueError('Silent cue')
    clip = clip[:int(seconds*RATE)]
    n=min(len(clip)//2,220)
    clip[:n] *= np.linspace(0,1,n)
    clip[-n:] *= np.linspace(1,0,n)
    clip = np.tanh(clip*.16/np.sqrt(np.mean(clip**2)))
    return clip,tempo


def record(lang,film,terms,convert,engine,cache,only):
    lines=TIMES[film]
    duration=DURATIONS.get(film,120)
    voice=np.zeros(duration*RATE,dtype='<f4')
    cues=[]
    for i,(start,end,role,english) in enumerate(lines):
        text=terms[english]
        samples,pitch=synthesize(lang,role,text,convert,engine,cache)
        until=lines[i+1][0] if i+1<len(lines) else duration
        if i==len(lines)-1 and film in CARDS:
            until=CARDS[film][0][0]-.12
        if role=='N':
            start+=.075
            stop=end-.095
        else:
            stop=min(until-.060,end+.85)
        clip,tempo=fit(samples,pitch,stop-start)
        pos=round(RATE*start)
        voice[pos:pos+len(clip)]=clip
        cues.append((max(0,start-.04),min(until-.05, max(end+.15,start+len(clip)/RATE+.14)),role,text))
        print(lang,film,i,round(tempo,2),round(len(clip)/RATE,2),text,flush=True)
    if only:return
    if film in DURATIONS:
        cues.extend((begin,end,None,terms[text]) for begin,end,text in CARDS[film])
        if any(a[1]>b[0] for a,b in zip(cues,cues[1:])):
            raise ValueError(f'Caption overlap in {film} ({lang})')
        with tempfile.TemporaryDirectory(dir=ROOT/'films') as tmp:
            encode_film(film,lang,terms,voice,cues,Path(tmp))
    else:
        dest=ROOT/f'assets/narration/{lang}-{film}.mp3'
        subprocess.run([FF,'-v','error','-y','-f','f32le','-ar',str(RATE),'-ac','1','-i','-',
                        '-c:a','libmp3lame','-b:a','80k',str(dest)],input=voice.tobytes(),check=True)


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('model',type=Path)
    args.add_argument('cache',type=Path)
    args.add_argument('--language',nargs='+',choices=CAST,default=list(CAST))
    args.add_argument('--film',nargs='+',choices=TIMES,default=list(TIMES))
    args.add_argument('--audition',action='store_true',help='Cache takes and report timing without encoding')
    options=args.parse_args()
    options.cache.mkdir(parents=True,exist_ok=True)
    session=SessionOptions()
    session.intra_op_num_threads=4
    model=InferenceSession(str(options.model/'kokoro-v1.0.onnx'),session,providers=['CPUExecutionProvider'])
    engine=Kokoro.from_session(model,str(options.model/'voices-v1.0.bin'))
    for lang in options.language:
        terms=json.loads((I18N/f'{lang}.json').read_text())
        convert=phonemizer(lang,engine)
        for film in options.film:
            record(lang,film,terms,convert,engine,options.cache.resolve(),options.audition)
