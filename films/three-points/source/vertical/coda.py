import os,json,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from scipy.ndimage import gaussian_filter1d
R=48000;D=117;N=int(D*R);rng=np.random.default_rng(9987);PI=np.pi
def tm(s):return np.arange(int(s*R))/R
def sin(t):return np.sin(t*2*PI)
def filt(a,lo=80,hi=4400,k=2):return sosfilt(butter(k,[lo,hi],'band',fs=R,output='sos'),a)
def unit(a):return a/(np.sqrt(np.mean(a*a))+1e-8)
def air(t,lo=220,hi=7300):return unit(filt(rng.normal(size=len(t)),lo,hi))
def env(t,aa=.01,rr=.08):return np.clip(t/aa,0,1)*np.clip((t[-1]-t)/rr,0,1)
def hz(n):return 440*2**((n-69)/12)
def z():return np.zeros((N,2),np.float32)
vo=z();bed=z();score=z();sfx=z()
def put(track,at,a,v=1,pan=0):
 i=int(at*R);x=a[:min(len(a),N-i)];track[i:i+len(x),0]+=v*x*np.sqrt(.5-.5*pan);track[i:i+len(x),1]+=v*x*np.sqrt(.5+.5*pan)
def tone(at,f,v,pan=0,d=.22):
 t=tm(d);put(sfx,at,sin(f*t)*env(t,.008,.03)*np.exp(-2*t),v,pan)
def tic(at,v,pan=0,r=1):
 t=tm(.11);put(sfx,at,(air(t,500,4600)*.58+sin(t*r*726)+sin(t*r*413)*.61)*np.exp(-t*64)*env(t,.001,.025),v,pan)
def wh(at,d,v,pan=0,lo=88,hi=2212):
 t=tm(d);a=air(t,lo,hi)*np.sin(PI*t/d)**2
 put(sfx,at,a,v,pan)
def impact(at,v,d=3.5):
 t=tm(d);a=sin(43.654*t-3.1*np.exp(-25*t))+.39*sin(87.31*t-1.6*np.exp(-41*t))+.26*air(t,50,470)*np.exp(-7*t)
 put(sfx,at,a*np.exp(-6*t/d)*env(t,.003,.5),v)
def steel(at,n,v,pan=0,trail=3):
 t=tm(trail)
 for j,harm in enumerate([1,1.005,2.01,2.986,4.25,7.23]):
  sig=sin(hz(n)*harm*t)*env(t,.004,trail*.25)*np.exp(-(3.4+j*2)*t/trail)
  put(sfx,at+.005*j,sig,v*[.95,.56,.27,.39,.16,.07][j],min(.95,max(-.95,pan+.22*(-1)**j)))
 wh(at,.07,v*.41,pan,345,4809)
def xt(s):
 ms=round(s*1000)
 return '00:%02d:%02d,%03d'%(ms//60000,(ms//1000)%60,ms%1000)
# Score, pulsing synths, bowed harmonics and felt piano
def piano(at,n,v,pan=.1):
 t=tm(3.9);f=hz(n)
 a=sum(k*sin(f*m*t+.006*sin(3*t))*np.exp(-h*t) for m,k,h in [(1,.78,1.29),(1.003,.41,1.41),(2.002,.38,1.9),(3.001,.17,3.1),(4.02,.08,4.6)])
 a*=env(t,.008,.34)
 put(score,at,a,v,pan);put(score,at+.275,a,v*.16,-pan);put(score,at+.587,a,v*.077,pan)
def sustain(at,L,n,v,pan):
 t=tm(L);f=hz(n)
 a=sin(f*t+.037*sin(4.4*t)+.18*sin(.77*t))+.43*sin(1.002*f*t+.4)+.24*sin(2*f*t+.044*sin(4.37*t))+.10*sin(3.002*f*t)+.06*sin(4.014*f*t)
 put(score,at,a*env(t,min(2.45,L*.36),min(2.48,L*.39)),v,pan)
def read(p):
 sr,u=wavfile.read(p)
 assert sr==R
 return u.astype('f')/30474.
def tobus(u):
 return np.arctanh(np.clip(u,-.99,.99))/1.14
# Preserve the original cut and use the exact spoken take and room decay from the widescreen film.
original=read('mix.wav')
origmusic=tobus(read('score-effects.wav'))
a=round(97.415*R)
s=round(266.776*R);n=round(4.44*R)
voice=tobus(read('../dialogue.wav'))[s:s+n]
vo[a:a+n]=voice
bed[:len(origmusic)]=origmusic
for start,L,chord,gain in [(100.67,8,[29,41,53,60,69],.78),(106.06,6.45,[24,43,52,62],.78),(110.55,6.35,[29,41,53,60,69],.86)]:
 for j,n in enumerate(chord):
  sustain(start+.085*j,L,n,gain*[.033,.021,.016,.013,.008][j],[0,.25,-.6,.64,-.1][j])
for at,n,v in [(101.68,65,.045),(103.18,69,.063),(104.02,72,.059),(105.58,77,.052),(107.61,64,.058),(108.73,67,.046),(109.62,72,.046),(110.95,65,.054),(111.53,69,.056),(112.31,72,.053),(113.36,77,.039)]:
 piano(at,n,v,.24 if n%2 else -.24)
steel(107.69,53,.024,-.36,3.8)
wh(106.52,2.1,.009,-.15,117,1270)
for i in [-.9,.9]:
 t=tm(16.0);put(bed,101,(air(t,62,384)*.008+air(t,845,5720)*.0018)*env(t,2.4,2.3),1,i)
mix=np.tanh(1.14*(vo+score+sfx+bed))
mix[:a]=original[:a]
Nf=round(1.47*R);mix[-Nf:]*=np.cos(np.linspace(0,np.pi/2,Nf))[:,None]**2
wavfile.write('final-mix.wav',R,np.rint(mix*30474).astype('int16'))
print('length',len(mix)/R,'tail peak',abs(mix[a:]).max())
# The editorial stems share the time base and fade of the finished cut.
early = read('dialogue.wav')
speech = np.tanh(vo * 1.14)
speech[:a] = early[:a]
instrumental = np.tanh((score + sfx + bed) * 1.14)
instrumental[-Nf:] *= np.cos(np.linspace(0,np.pi/2,Nf))[:,None]**2
for filename, samples in [('final-dialogue.wav',speech),('final-score-effects.wav',instrumental)]:
 wavfile.write(filename,R,np.rint(samples*30474).astype('int16'))
