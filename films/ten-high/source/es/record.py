"""Spanish dialogue. Tom, Elena and Ruth use the exact voice functions from Three Points."""
from pathlib import Path
import json,sys,hashlib
from unittest.mock import patch
import numpy as np
from scipy.io import wavfile
import onnxruntime as rt
from parselmouth import Sound
from parselmouth.praat import call
import av
sys.path.insert(0,str(Path('../three-points/source/es').resolve()))
import voice

script=Path('source/es/script.txt').read_text().splitlines()
script=[(float(a),float(b),k,s) for a,b,k,s in [line.split('|') for line in script]]
folder=Path('work/spanish/work')
cache=folder/'takes'
cache.mkdir(parents=True,exist_ok=True)
original=voice.character
def cast(wave,role):
    if role!='A':return original(wave,role)
    sound=Sound(wave,24000)
    f=sound.to_pitch(.01,85,420).selected_array['frequency']
    return call(sound,'Change gender',85,420,1.076,np.median(f[f>0])*1.22,1.22,1.).values[0]
voice.character=cast
voice.NUMBERS={'5,28 %':'cinco coma veintiocho por ciento','150':'ciento cincuenta','71':'setenta y uno','70':'setenta','69':'sesenta y nueve','34':'treinta y cuatro','38':'treinta y ocho','12':'doce','IA':'i a'}
def load_cast():
    rt.set_seed(177)
    c={'T':voice.load('davefx'),'E':voice.load('sharvard')}
    c['M']=c['E']
    # Give the apprentice her own speaker point while retaining the same regional accent.
    load=voice.onnx.load
    def maya_model(path):
        model=load(path)
        v=next(x for x in model.graph.initializer if x.name=='emb_g.weight')
        m,f=voice.numpy_helper.to_array(v)
        m=m+(f-m)*(.955-.535)/(1-.535)
        v.CopyFrom(voice.numpy_helper.from_array(np.stack([m,f]),v.name))
        return model
    with patch.object(voice.onnx,'load',maya_model):
        c['A']=voice.load('sharvard')
    return c
def synth():
    voices=load_cast()
    samples=np.zeros(372*24000,dtype=np.int16)
    lock=[]
    for i,(start,target,role,text) in enumerate(script):
        stop=script[i+1][0] if i+1<len(script) else 339
        available=stop-start-.176
        limit=min(available,target-start+.4)
        goal=min(limit-.035,(target-start)*1.055)
        spoken=text.replace('la causa.', 'la [[kˈawsa.]]')
        key=hashlib.sha256((role+spoken+str(goal)+str(limit)).encode()).hexdigest()[:10]
        file=cache/f'{i}-{key}.wav'
        if file.is_file():
            _,x=wavfile.read(file)
            factor=0
        else:
            factor=1.04
            for j in range(5):
                take=voice.perform(voices[role],role,spoken,factor,.22 if i in (8,9,35,86) else .125)
                d=len(take)/24000
                if d<=limit and (d>=goal*.89 or factor>=1.235):break
                factor=max(.78,min(1.24,factor*goal/d))
            x=np.rint(take*(30000/np.max(abs(take)))).astype('<i2')
            if len(x)/24000<=limit:wavfile.write(file,24000,x)
        print(f'{i:02} {role} {len(x)/24000:.2f} {limit:.2f} {factor:.2f}',('LONG' if len(x)/24000>limit else ''),text,flush=True)
        a=round(start*24000)
        samples[a:a+len(x)]=x
        lock.append([a,len(x)])
    if any((a+d)/24000>script[i+1][0]-.143 for i,(a,d) in enumerate(lock[:-1])):raise ValueError('Retake overlong lines')
    Path('source/es/lengths.json').write_text(json.dumps(lock)+'\n')
    with av.open('source/es/voices.flac','w') as f:
        audio=f.add_stream('flac',rate=24000)
        audio.codec_context.layout='mono'
        for i in range(0,len(samples),4096):
            frame=av.AudioFrame.from_ndarray(samples[None,i:i+4096],format='s16',layout='mono')
            frame.sample_rate=24000
            f.mux(audio.encode(frame))
        f.mux(audio.encode())
if __name__=='__main__':synth()
