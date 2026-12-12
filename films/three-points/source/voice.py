import os,json,hashlib
import numpy as np
from scipy.io import wavfile
from kokoro_onnx import Kokoro
import onnxruntime as rt
opt=rt.SessionOptions()
opt.intra_op_num_threads=3;opt.inter_op_num_threads=1
model=Kokoro.from_session(rt.InferenceSession("kokoro-v1.0.onnx",opt,providers=['CPUExecutionProvider']),"voices-v1.0.bin")
v=model.get_voice_style
cast={'E':.66*v('af_heart')+.34*v('af_bella'),'T':.72*v('am_michael')+.28*v('am_fenrir'),'M':.72*v('bf_emma')+.28*v('bf_alice')}
os.makedirs('takes',exist_ok=True)
data=[]
clock=1.5
sync=json.load(open('lock.json')) if os.path.exists('lock.json') else None
for i,line in enumerate(open('story.txt')):
 if sync:clock=sync[i][0]
 k,s,pause=line.strip().split('|')
 txt=s.replace("A I","AI").replace("sixty-seven","sixty seven").replace("fifty-three","fifty three").replace("twenty-three","twenty three").replace("sixty-six","sixty six").replace("seventy-six","seventy six")
 speed=({'E':.985,'T':.994,'M':.972}[k]+.012*np.sin(i*3.4)) if len(s)>20 else .945
 if i==69:speed=1.185
 key=hashlib.sha256((txt+k+str(speed)).encode()).hexdigest()[:9]
 name=f'takes/{i:02}-{key}.wav'
 if not os.path.exists(name):
  wave,sr=model.create(txt,voice=cast[k],speed=float(speed),lang="en-gb" if k=='M' else 'en-us')
  ix=np.flatnonzero(abs(wave)>.001);wave=wave[max(0,ix[0]-1440):ix[-1]+2100]
  if key=='f1ddb3790':
   # Tighten the two breaths to fit the same take before the Short's credits.
   for start,stop in [(2.978,3.151),(1.76,1.914)]:
    a,b=round(start*sr),round(stop*sr)
    ramp=np.linspace(0,1,192)
    wave=np.concatenate([wave[:a],wave[a:a+192]*(1-ramp)+wave[b:b+192]*ramp,wave[b+192:]])
   wave=wave[400:-720]
  wavfile.write(name,sr,wave.astype('float32'))
 else:sr,wave=wavfile.read(name)
 L=len(wave)/sr
 s=s.replace('A I','AI').replace("'",'’')
 print(f'{i:2}  {clock:6.2f} {L:5.2f}  {k}  {s}',flush=True)
 data.append([round(clock,3),round(clock+L,3),k,s,name])
 clock+=L+float(pause)
json.dump(data,open('dialog.json','w'));print('Duration',clock)
