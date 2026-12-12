import os,json,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from scipy.ndimage import gaussian_filter1d
R=48000;D=103.5;N=int(D*R);rng=np.random.default_rng(9987);PI=np.pi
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
lines=json.load(open('dialog.json'));cues=[];st=[]
for i,(at,end,k,s,name) in enumerate(lines):
 fs,u=wavfile.read(name);u=resample_poly(u,2,1);t=np.arange(len(u))/R;L=t[-1]
 u=unit(filt(u,76 if k=='T' else 91,10700,2))
 u=u+.075*filt(u,150,520)-.061*filt(u,5500,8900)
 if i<3:
  u=unit(filt(np.tanh(u*.52),310,3480,3)+.052*filt(u,1350,2170))
  tic(at-.137,.086,-.27)
  wh(at-.122,.176,.041,.31,650,5900);wh(at+L-.07,.182,.039,.24,500,5100)
  u=np.tanh(u*.62)+.013*air(t,420,7100)
 else:u=np.tanh(u*.316)
 u=unit(u)*env(t,.005,.033)
 pan={'E':-.095,'T':.086,'M':0}[k]
 vol=.179 if i<3 else .187
 put(vo,at,u,vol,pan)
 for dt,level,rp in [(.024,.039,.54),(.043,.027,-.47),(.061,.018,.75)]:put(vo,at+dt,u,vol*level,rp)
 impulse=tm(.36)
 for side in (-1,1):
  ir=air(impulse,210,4650)*np.exp(-impulse*15.3)*env(impulse,.018,.15)
  put(vo,at+.013,fftconvolve(u,ir/np.sqrt((ir*ir).sum())),vol*(.034 if i<3 else .06),.85*side)
for start in [0,10,20,30,40,50,60,70,80,90,100]:
 t=tm(min(12,D-start))
 for side in [-.94,.94]:
  wet=start in (0,50,60,80,90,100)
  a=air(t,60,350)*.008+air(t,715,5471)*.0019+sin(49.82*t)*.0037+sin(98*t)*.0031
  if wet:a+=.0045*air(t,1320,8400)+.0065*air(t,61,163)+.0031*sin(t*147.55+.45*sin(t*.4))
  put(bed,start,a*env(t,1.1 if start else .015,2.4)*(1+.18*sin(t*.21+.4*side)),1,side)
for at in [0.09,3.35,5.63,10.06,22.17,29.88,37.99,46.17,50.75,55.06,59.42,63.96,69.55,75.61,78.68,80.64]:
 tone(at,740 if at<22 or at==59.42 else 1174.66,.038,.29,.097);tic(at-.033,.024,-.18,.56)
for at in [0,1.52,3.37,5.67,8.65,10,13.2,15,17.4,22.23,25.9,29.94,32.62,35.9,38.14,40.46,42.38,46.22,48.68,50.76,53.42,55.05,57.5,59.43,60.9,63.98,66.68,69.57,72.05,74.29,75.68,80.66,83.8,87.6,92.01,97.3,100.72]:
 impact(at,.147 if at in (0,5.67,25.9,46.22,50.76,59.43,69.57,75.68,80.66,100.72) else .083,1.87 if at<70 else 2.71)
 if at>1:wh(at-.713,1.234,.014,-.34,76,1660)
for at in [0,4.52,14.23,24.75,37.06,45.68,54.85,56.82,58.53,66,73.75,80.23,83.46,90.68,96.39,99.81]:
 wh(at,2.5,.015,.52,950,4800);wh(at+.44,1.87,.008,-.53,690,2400)
for at in [10.26,16.09,17.64,22.38,26.31,29.35,32.75,35.47,37.62,39.14,41.72,47.02,52.46,55.26,59.72,61.76,63.87,67.22,72.36,74.84]:
 for j in range(9):tic(at+j*.091+rng.uniform(-.03,.03),rng.uniform(.011,.043),rng.uniform(-.66,.7),rng.uniform(.32,.98))
for at in [36.35,37.42]:
 wh(at,.235,.034,-.22,1700,7800)
for at in (78.74,79.31,79.88,80.46):
 impact(at,.066,.36);tic(at,.024,.33,.31)
chords=[[26,38,53,64],[22,41,50,57],[29,41,52,60],[24,43,50,64],[33,45,55,62],[26,38,45,58],[22,41,53,57],[29,41,57,64],[24,43,52,62],[29,41,53,60,69]]
times=[0,5.5,10,14.9,20.47,25.9,30.18,35.85,40.64,46.23,50.79,54.88,59.41,63.97,69.54,74.25,80.64,85.45,91.78,97.31,100.66,103.5]
for at,stop,q in zip(times,times[1:],[0,5,1,6,8,2,1,5,4,0,5,1,8,2,0,1,7,8,6,9,9]):
 for j,n in enumerate(chords[q]):sustain(at+j*.1,stop-at+1.81,n,[.035,.023,.018,.014,.009][j],[0,.27,-.63,.67,-.15][j])
for start,stop,beat,note in [(0,9.79,.477,38),(13.2,32.44,.452,38),(35.97,50.7,.45,38),(53.6,69.44,.459,38),(72.12,78.33,.551,33),(81,97.65,.568,41)]:
 for j,at in enumerate(np.arange(start,stop,beat)):
  t=tm(.558);note1=note+[0,7,12,0,0,5,12,0][j%8]
  vv=[.049,.022,.030,.018,.048,.016,.028,.027][j%8]
  sig=sin(t*hz(note1))+.49*sin(t*2*hz(note1))+.25*sin(t*4*hz(note1))
  put(score,at,sig*env(t,.023,.12)*np.exp(-t*8),vv)
  if j%4==0:impact(at,.071,.82)
  if j%2==1:tic(at+.5*beat,.014,(-1)**(j//2)*.55,.47)
for i,(at,ns) in enumerate([(1.48,[65,64]),(5.71,[62,69,65]),(10.16,[65,69,72]),(13.54,[62,65]),(19.2,[65,64]),(25.97,[69,65,64]),(31,[58,60,62]),(36.36,[62,65]),(42,[69,64]),(46.22,[65,69,72]),(51.24,[57,58]),(55.16,[62,65]),(59.43,[64,67,72]),(65.93,[65,69]),(70.46,[62]),(74.34,[58,62]),(80.75,[65,69,72]),(83.94,[74,69,65]),(87.72,[64,67,72]),(92.15,[62,65,69]),(97.29,[65,69,72]),(100.72,[77,72])]):
 for j,n in enumerate(ns):piano(at+.654*j,n,.056 if at<79 else .074,(-1)**j*.28)
for at in [0,3.34,5.66,10.16,15,26.46,35.96,38.21,46.18,50.87,59.38,63.98,69.61,74.26,75.68,80.6,87.74,92.16,100.68]:
 steel(at,50 if at<80 else 53,.04,-.34,2.8)
g=np.interp(np.arange(N)/R,[0,3.38,5.55,8.86,10,12.58,15.46,21,24,26,30,32.71,33.44,35.7,36.57,41,46.14,49.8,50.77,51,53.5,59.32,61.09,64.12,68.61,69.64,69.94,72.13,74.25,76,78.4,78.75,80.68,81.29,84.31,91,97.34,100.7,102.74,103.49],[.36,.71,1,.76,1.13,.97,1.22,.93,.62,1.26,.94,.71,.12,.02,1.07,1.13,1.12,1.38,1.3,0,.68,1.15,1.28,1.23,1.12,.84,.27,.12,1.15,1.3,1.08,.06,0,1.28,1.42,1.14,.91,1.56,1.07,0]).astype('f')
envvo=np.repeat(np.clip(gaussian_filter1d(np.max(abs(vo.reshape(-1,960)),axis=1),8)*3,0,1),480)
sound=score*(g*(1-envvo*.29))[:,None]+sfx*(1-envvo*.24)[:,None]+bed
sound[-R:]*=np.linspace(1,0,R)[:,None]
for name,x in [('dialogue',vo),('score-effects',sound),('mix',vo+sound)]:
 wavfile.write(name+'.wav',R,(np.tanh(x*1.14)*30474).astype('int16'))
