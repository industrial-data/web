import os,json,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from scipy.ndimage import gaussian_filter1d
R=48000;D=280;N=int(D*R);rng=np.random.default_rng(9987);PI=np.pi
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
picture=json.load(open('lock.json'))
names={'E':'Elena Marín','T':'Tom Ellis','M':'Ruth Shaw'}
script=['THREE POINTS    /    The Friday decision','','ENGLISH RECORDING SCRIPT     •     04:40','Elena Marín   /   Process engineer','Tom Ellis   /   Senior process engineer','Ruth Shaw   /   Plant manager','']
for i,(at,end,k,s,name) in enumerate(lines):
 fs,u=wavfile.read(name);u=resample_poly(u,2,1);t=np.arange(len(u))/R;L=t[-1]
 u=unit(filt(u,76 if k=='T' else 91,10700,2))
 u=u+.075*filt(u,150,520)-.061*filt(u,5500,8900)
 if i<7:
  u=unit(filt(np.tanh(u*.52),310,3480,3)+.052*filt(u,1350,2170))
  tic(at-.137,.086,-.27)
  wh(at-.122,.176,.041,.31,650,5900);wh(at+L-.07,.182,.039,.24,500,5100)
  u=np.tanh(u*.62)+.013*air(t,420,7100)
 else:u=np.tanh(u*.316)
 u=unit(u)*env(t,.005,.033)
 pan={'E':-.095,'T':.086,'M':0}[k]
 vol=.17 if i<7 else .188
 put(vo,at,u,vol,pan)
 for dt,level,rp in [(.024,.039,.54),(.043,.027,-.47),(.061,.018,.75)]:put(vo,at+dt,u,vol*level,rp)
 impulse=tm(.36)
 for side in (-1,1):
  ir=air(impulse,210,4650)*np.exp(-impulse*15.3)*env(impulse,.018,.15)
  put(vo,at+.013,fftconvolve(u,ir/np.sqrt((ir*ir).sum())),vol*(.034 if i<7 else .06),.85*side)
 until=min((lines[i+1][0]-.112 if i<len(lines)-1 else 271),at+max(1.05,picture[i][1]-at+.228))
 script.append(xt(at)[:-1]+'   '+names[k].ljust(15)+'    '+s)
 cuts=[0,len(s)]
 if len(s)>68:
  j=min([abs(j-len(s)/2)-14*(s[j-1] in '.,?!'),j] for j in range(len(s)) if s[j]==' ' and min(j,len(s)-j)>len(s)*.27)[1]
  cuts.insert(1,j)
 for a,b in zip(cuts,cuts[1:]):
  phrase=s[a:b].strip()
  x=at-.061+(until-at+.061)*a/len(s)
  y=at-.061+(until-at+.061)*b/len(s)
  cues.append([x,y,k,phrase])
# Preserve edited sentence breaks and timings when the spoken lines still match.
locked=json.load(open('cues.json'))
def matches_script():
 cursor=0
 for at,_,speaker,text,_ in lines:
  if cursor>=len(locked) or abs(locked[cursor][0]-(at-.061))>=.001:return False
  words=[]
  while cursor<len(locked) and locked[cursor][2]==speaker:
   words.append(locked[cursor][3])
   cursor+=1
   if ' '.join(words)==text:break
  else:return False
 return cursor==len(locked)
if matches_script():
 cues=locked
st=[f'{i}\n{xt(x)} --> {xt(y)}\n{phrase}\n' for i,(x,y,k,phrase) in enumerate(cues,1)]
json.dump(cues,open('cues.json','w'));open('out/Three-Points-3D.en.srt','w').write('\n'.join(st))
open('out/Recording-script.txt','w').write('\n'.join(script))
for start in np.arange(0,275,14):
 t=tm(min(16,D-start));ext=start<17 or 161<=start<180 or 219<start<239 or start>=250
 for side in [-.84,.84]:
  a=air(t,60,370)*.007+air(t,740,5400)*.0019+sin(49.82*t)*.0037+sin(98*t)*.0031
  if ext:a+=.0046*air(t,1320,8400)+.0065*air(t,61,163)+.0031*sin(t*147.55+.45*sin(t*.4))
  put(bed,start,a*env(t,1.1 if start else .1,2.4)*(1+.18*sin(t*.21+.4*side)),1,side)
for at in [0.42,4.27,9.3,15.28,27.08,61.92,76.37,111,125.42,148.01,172.91,199.72,227,231.54,237.14,240.76]:
 tone(at,740 if at<32 else 1174.66,.034,.29,.097);tic(at-.033,.033,-.18,.56)
for at in [18.36,18.96,19.5,20.01,22.58,225.9,226.41,226.99,229.9,230.45]:
 steel(at,45,.038,.29,.44);impact(at,.038,.46);wh(at-.07,.22,.018,-.53,485,6400)
for at in [0,4.4,9.21,15.64,22.86,29.3,34.38,37.19,40.31,46.84,52.13,61.78,71.72,79.8,87.84,92.4,106.81,115.9,125.52,134.84,144.76,151.26,160.41,168.12,174.41,178.79,184.72,194.64,200.46,208.65,214.36,226.42,229.61,237.09,240.62,249.36,253.29,262.26,271.59]:
 impact(at,.158 if at in (15.64,34.38,151.26,178.79,229.61,249.36,271.59) else .083)
 if at>1:wh(at-1.11,1.47,.013,-.44,75,1370)
for at in [0,11.86,46.3,79.9,115.32,161.52,171.23,177.62,213.38,224.37,229.2,252.21,266.4]:
 wh(at,3.8,.021,.55,1150,5513);wh(at+.65,3,.009,-.61,550,2470)
for at in [25.32,49.34,53.42,56.99,60.89,65,68.21,76.46,86.84,90.23,95.26,103.92,116.3,120.9,123.67,135.02,136.82,150.24,157.02,169.7,172.84,181.6,187.32,197.39,205.51,218.67,237.8]:
 for j in range(10):tic(at+j*.091+rng.uniform(-.03,.03),rng.uniform(.011,.043),rng.uniform(-.66,.7),rng.uniform(.32,.98))
chords=[[26,38,53,64],[22,41,50,57],[29,41,52,60],[24,43,50,64],[33,45,55,62],[26,38,45,58],[22,41,53,57],[29,41,57,64],[24,43,52,62],[29,41,53,60,69]]
times=[0,8.9,15.64,23,29.3,37.18,45.92,54.32,62,70,78,87.57,95.53,103.52,115.39,123.41,131.42,139.46,147.44,154.53,162.51,170.54,178.57,186.5,194.52,202.49,210.44,218.49,226.49,237.08,249.3,257.24,265.32,271.45,280]
for at,stop,q in zip(times,times[1:],[0,4,5,0,1,6,2,3,0,6,8,2,1,5,4,0,8,2,3,5,1,8,0,1,2,3,0,5,4,1,7,8,6,9]):
 for j,n in enumerate(chords[q]):sustain(at+j*.107,stop-at+2.35,n,[.035,.023,.018,.014,.009][j],[0,.27,-.63,.67,-.15][j])
for start,stop,beat,note in [(15.65,37,.752,38),(46.12,78,.5,38),(87.53,106.18,.5,38),(116.24,150.55,.5,38),(161.42,200.17,.493,38),(203.26,231.4,.51,33),(250,271,.66,41)]:
 for j,at in enumerate(np.arange(start,stop,beat)):
  t=tm(.558);note1=note+[0,7,12,0,0,5,12,0][j%8]
  vv=[.048,.022,.030,.018,.048,.016,.028,.027][j%8]
  sig=sin(t*hz(note1))+.49*sin(t*2*hz(note1))+.25*sin(t*4*hz(note1))
  put(score,at,sig*env(t,.023,.12)*np.exp(-t*8),vv)
  if j%4==0:impact(at,.065,1.05)
  if j%2==1:tic(at+.5*beat,.014,(-1)**(j//2)*.55,.47)
for i,at in enumerate([2.31,9.78,15.76,30.17,40.25,44.1,52.19,63.26,71.55,87.89,98.01,106.61,115.93,124.91,134.76,144.61,154.23,162.22,170.07,178.76,193.95,200.37,211.98,227.87,237.85,249.4,253.81,259.27,263.95,267.89,271.4,275.08]):
 ns=[[65,64],[62,69,65],[74,69,65],[58,60,62],[65,69,72],[69,65,64],[57,60,65]][i%7] if at<249 else [[65,69,72],[74,69,65],[64,67,72],[65,69],[62,65,69],[65,69,72],[77,72,65]][i-25]
 for j,n in enumerate(ns):piano(at+j*[.77,.76,1.05,1.11][j],n,.062 if at<249 else .08,(-1)**j*.28)
for at in [1,9.6,15.64,34.28,40.21,52,87.72,114.96,125.41,144.76,151.38,160.41,174.22,185.37,200.42,229.4,237.22,249.28,259,271.41]:
 steel(at,50 if at<249 else 53,.041,-.34,4.22)
g=np.interp(np.arange(N)/R,[0,3,9,15,16,19,21,32,38,41,46,48,70,84,98,107,110,111,115,116,130,148,151.31,151.63,154.6,157,175,195,204,208.61,209,211.6,216,225,230,232,236.6,237.2,243,245.5,246,249.1,249.85,252,268,271.37,272,277,279.9],[.16,.63,.77,.31,1.51,1.26,.51,.73,1.13,.91,1.1,1.19,.86,.73,.96,1.1,.58,.04,.021,.81,.97,1.27,1.36,.018,.06,.75,1,1.07,1.03,1.19,.06,.13,.86,1.33,1.47,.15,.02,.69,1.1,1.19,0,0,1.3,1.42,.97,1.14,1.64,1.34,0]).astype('f')
envvo=np.repeat(np.clip(gaussian_filter1d(np.max(abs(vo.reshape(-1,960)),axis=1),10)*2.8,0,1),480)
sound=score*(g*(1-envvo*.31))[:,None]+sfx*(1-envvo*.24)[:,None]+bed
sound[-R*2:]*=np.linspace(1,0,R*2)[:,None]
for name,x in [('dialogue',vo),('score-effects',sound),('mix',vo+sound)]:
 wavfile.write(name+'.wav',R,(np.tanh(x*1.14)*30474).astype('int16'))
