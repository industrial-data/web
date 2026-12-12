import os,json,hashlib
import numpy as np
from scipy.io import wavfile
from kokoro_onnx import Kokoro
import onnxruntime as rt
opt=rt.SessionOptions()
opt.intra_op_num_threads=4;opt.inter_op_num_threads=1
model=Kokoro.from_session(rt.InferenceSession("../kokoro-v1.0.onnx",opt,providers=['CPUExecutionProvider']),"../voices-v1.0.bin")
v=model.get_voice_style
cast={'E':.66*v('af_heart')+.34*v('af_bella'),'T':.72*v('am_michael')+.28*v('am_fenrir'),'M':.72*v('bf_emma')+.28*v('bf_alice')}
orig=json.load(open('../dialog.json'));data=[];clock=.23
for i,line in enumerate(open('script.txt')):
 parts=line.strip().split('|')
 if len(parts)==2:
  j,pause=parts
  a,b,k,s,key=orig[int(j)]
  name='../'+key
  sr,wave=wavfile.read(name)
 else:
  k,s,pause=parts
  speed={'E':1.037,'T':1.044,'M':1.02}[k]+.014*np.cos(i*3.4)
  txt=s.replace('Twenty-three','Twenty three')
  name='takes/'+hashlib.sha256((txt+k+str(speed)).encode()).hexdigest()[:10]+'.wav'
  if not os.path.exists(name):
   wave,sr=model.create(txt,voice=cast[k],speed=float(speed),lang="en-gb" if k=='M' else 'en-us')
   ix=np.flatnonzero(abs(wave)>.001);wave=wave[max(0,ix[0]-960):ix[-1]+1380]
   wavfile.write(name,sr,wave.astype('float32'))
  else:sr,wave=wavfile.read(name)
 L=len(wave)/sr
 s=s.replace("'",'’')
 print(f'{i:2}  {clock:6.2f} {L:5.2f}  {k}  {s}',flush=True)
 data.append([round(clock,3),round(clock+L,3),k,s,name])
 clock+=L+float(pause)
json.dump(data,open('dialog.json','w'));print('Duration',clock)
