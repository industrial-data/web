import os,json,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from scipy.ndimage import gaussian_filter1d
R=48000;D=372;N=int(D*R);rng=np.random.default_rng(5229);PI=np.pi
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
# The instruments above are from Three Points. New dialogue, cues and score follow.
from pathlib import Path
spanish=os.getenv('FILM_LANG')=='es'
lines=json.load(open('work/dialog.json'))
names={'E':'Elena Marín','T':'Tom Ellis','M':'Ruth Shaw','A':'Maya Ellis'}
script=['TEN HIGH    /    EAST QUAY    /    FILM TWO','IndustrialData.org   •   English   •   06:12','',
        'Maya Ellis    /    Apprentice','Tom Ellis     /    Senior process engineer',
        'Elena Marín   /    Process engineer','Ruth Shaw     /    Plant manager','']
if spanish:
    script=['DIEZ SEGUIDOS    /    EAST QUAY    /    SEGUNDA PELÍCULA','IndustrialData.org   •   Español   •   06:12','',
            'Maya Ellis    /    Aprendiz','Tom Ellis     /    Ingeniero de procesos sénior',
            'Elena Marín   /    Ingeniera de procesos','Ruth Shaw     /    Directora de planta','']
cues=[]
for i,(at,end,k,s,path) in enumerate(lines):
    fs,u=wavfile.read(path)
    assert fs==24000 and abs(len(u)/fs-(end-at))<.002
    u=resample_poly(u,2,1)
    t=np.arange(len(u))/R
    u=unit(filt(u,76 if k=='T' else 91,10700,2))
    radio=i in [4,6,8,57,74,75]
    if radio:
        u=unit(filt(np.tanh(u*.52),285,3750,3)+.052*filt(u,1300,2200))
        tic(at-.137,.066,-.27)
        wh(at-.122,.176,.027,.31,650,5900)
        wh(end-.07,.182,.025,.24,500,5100)
        u=np.tanh(u*.54)+.009*air(t,420,7100)
    else:
        u=np.tanh(.32*(u+.074*filt(u,150,520)-.065*filt(u,5500,8900)))
    pan={'A':.048,'T':-.075,'M':0,'E':.071}[k]
    u=unit(u)*env(t,.005,.033)
    vol=.166 if radio else .177
    put(vo,at,u,vol,pan)
    for dt,level,rp in [(.024,.039,.54),(.043,.027,-.47),(.061,.018,.75)]:
        put(vo,at+dt,u,vol*level,rp)
    for side in (-1,1):
        m=tm(.36)
        ir=air(m,210,4650)*np.exp(-m*15.3)*env(m,.018,.15)
        put(vo,at+.013,fftconvolve(u,ir/np.sqrt((ir*ir).sum())),vol*(.032 if radio else .06),.85*side)
    until=min((lines[i+1][0]-.135 if i<len(lines)-1 else 339),max(at+1.23,end+.28))
    script.append(xt(at)[:-1]+'    '+names[k].ljust(15)+'    '+s)
    cut=[0,len(s)]
    if len(s)>68:
        j=min((abs(j-len(s)/2)-14*(s[j-1] in '.,?!'),j) for j in range(len(s)) if s[j]==' ' and min(j,len(s)-j)>len(s)*.27)[1]
        if i==9 and not spanish:j=s.index(' solvent')
        cut.insert(1,j)
    for a,b in zip(cut,cut[1:]):
        x=at-.052+(until-at+.052)*a/len(s)
        y=at-.052+(until-at+.052)*b/len(s)
        cues.append([round(x,3),round(y,3),k,s[a:b].strip()])
Path('work/cues.json').write_text(json.dumps(cues))
script+=['','Dramatización. Los personajes, la retención del lote y la propuesta de ensayo son ficticios.',
         'Los resultados y las señales proceden de 71 lotes reales de un secador industrial.',
         'La vista del interior del secador y el ejemplo de regulación son ilustrativos.',
         'Investigación y datos en IndustrialData.org/es/films/ten-high/'] if spanish else [
         '','A dramatization. The crew, the hold and the trial decision are fictional.',
         'The assay results and sensor histories come from 71 recorded dryer batches.',
         'The dryer cutaway and controller example are illustrative.',
         'Research and source data at IndustrialData.org/films/ten-high/']
Path('captions/Guion-es.txt' if spanish else 'captions/Recording-script.txt').write_text('\n'.join(script)+'\n')
Path('captions/Ten-High.es.srt' if spanish else 'captions/Ten-High.en.srt').write_text('\n'.join(f'{i}\n{xt(a)} --> {xt(b)}\n{names[k].split()[0]}: {s}\n' for i,(a,b,k,s) in enumerate(cues,1)))
print(len(lines),'lines',len(cues),'captions',flush=True)
# Factory air, gearbox rhythm and granular swishes against stainless steel.
for start in range(0,D-2,14):
    t=tm(min(16,D-start))
    for side in [-.84,.84]:
        a=air(t,60,370)*.007+air(t,740,5400)*.0019+sin(49.82*t)*.0037+sin(98*t)*.0031
        if start<16 or start>310 or start in (210,280):
            a+=.0046*air(t,1320,8400)+.0065*air(t,61,163)+.0031*sin(t*147.55+.45*sin(t*.4))
        put(bed,start,a*env(t,1.1 if start else .1,2.4)*(1+.18*sin(t*.21+.4*side)),1,side)
for at,d in [(18,5),(60,14),(179,6),(262,12),(294,6)]:
    t=tm(d)
    motor=.016*sin(t*49.91)+.009*sin(t*99.82+.14*sin(.7*t))+.004*sin(t*399.28)
    put(bed,at,(motor+.009*air(t,80,440))*env(t,.55,1.4),1,-.38)
    for j,u in enumerate(np.arange(at,at+d-1,60/8.01/6)):
        wh(u,1.05,.014,(-1)**j*.66,250,2750)
        wh(u+.16,.82,.005,.3,1800,8000)
for at in [1.01,1.56,5.88,6.45,14,14.75,15.49,317,317.73,318.35,319.05,331.1,331.8,332.5,333.25]:
    steel(at,45,.023,.29,.34);impact(at,.035,.43);wh(at-.07,.21,.014,-.53,485,6400)
for at in [1.4,19.5,25.17,33,73.43,92.6,95.35,110.85,114.66,145.19,169.7,178.3,203.5,241.01,276.8,281,307.57]:
    tone(at,740 if at<40 or at>270 else 1174.66,.028,.29,.097);tic(at-.033,.024,-.18,.56)
for at in [51,79.8,83.8,92.5,104,108.65,120.48,125.85,135.88,145.25,149,164.44,169.28,172.8,189.71,194.65,203.2,209.7,251.43,276.1,290.55]:
    for j in range(9):tic(at+j*.091+rng.uniform(-.03,.03),rng.uniform(.011,.037),rng.uniform(-.66,.7),rng.uniform(.32,.98))
# Gate, truck engine departing, then a sustained silence at the empty gate.
for start,d in [(37,5.45),(213,4.35),(283.85,5.5)]:
    t=tm(d)
    f=t*(39.5+(.7*t if start>280 else 0))+.35*sin(t*.53)
    put(sfx,start,(sin(f)+.38*sin(2*f)+.46*air(t,60,178))*env(t,.56,1.94),.034,.41)
    wh(start+.6,1.1,.017,-.36,445,3860)
# The descending four-note family motif returns as a major chord at the river.
chords=[[26,38,53,64],[22,41,50,57],[29,41,52,60],[24,43,50,64],[33,45,55,62],
        [26,38,45,58],[22,41,53,57],[29,41,57,64],[24,43,52,62],[29,41,53,60,69]]
marks=[0,7,14,20,27,33,38,46,54,62,70,78,86,94,104,111,118,124,132,140,146,154,164,172,178,184,192,198,204,213,218,222,230,240,247,254,262,269,277,286,294,301,308,316,323,331,340,349,358,366,372]
changes=[0,4,5,1,0,6,4,0,2,8,3,5,4,0,6,7,8,0,6,8,4,2,3,4,0,5,1,6,4,0,1,4,5,0,8,1,0,4,1,5,8,4,6,2,7,9,6,7,8,9]
for idx,(at,stop,q) in enumerate(zip(marks,marks[1:],changes)):
    for j,n in enumerate(chords[q]):
        sustain(at+j*.107,stop-at+2.35,n,[.033,.022,.017,.013,.008][j],[0,.27,-.63,.67,-.15][j])
    if at not in (222,286):
        impact(at,.145 if at in (14,27,94,111,178,213,277,308,340) else .067)
        if at>1:wh(at-1.11,1.47,.012,-.44,75,1370)
    if idx%2==0 and at!=222:
        steel(at+.24,50 if at<308 else 53,.029,-.34,4.22)
for start,stop,beat,note in [(14,26,.76,38),(27,54,.63,38),(62,94,.5,38),(104,153,.5,38),(164,178,.46,38),
                             (178,222,.49,38),(240,277,.52,33),(290,308,.5,38),(309,331,.69,41),(341,364,.66,41)]:
    for j,at in enumerate(np.arange(start,stop,beat)):
        t=tm(.558);pitch=note+[0,7,12,0,0,5,12,0][j%8]
        level=[.044,.021,.027,.014,.042,.016,.028,.027][j%8]
        sig=sin(t*hz(pitch))+.49*sin(t*2*hz(pitch))+.25*sin(t*4*hz(pitch))
        put(score,at,sig*env(t,.023,.12)*np.exp(-t*8),level)
        if j%4==0:impact(at,.048,1.05)
        if j%2==1:tic(at+.5*beat,.013,(-1)**(j//2)*.55,.47)
for i,at in enumerate([.67,7.44,20,27.12,38.17,47.2,55,62,69,75.2,85,96,109,115.5,131,145,155,164.3,177.94,192,203,212.45,231.7,240,253,262.61,273.3,287,294,301,308.1,316,323,331.5,340.27,348.6,357.26,365]):
    ns=[[65,64,62],[62,69,65],[74,69,65],[58,60,62],[65,69,72],[69,65,64],[57,60,65]][i%7] if at<308 else [[65,69,72],[74,69,65],[64,67,72],[65,64,62],[62,65,69],[65,69,72],[77,72,65],[65,69,72,77]][i-30]
    for j,n in enumerate(ns):piano(at+j*[.77,.76,1.05,1.11][j],n,.054 if at<308 else .074,(-1)**j*.28)
gain=[(0,.27),(5,.62),(14,.9),(24,.77),(26,.08),(27,1.36),(32,1.46),(33,.74),(46,.92),(54,.58),
      (65,.85),(92,1.08),(94,.18),(101,.2),(105,.89),(114,1.15),(119,.72),(147,1),(154,.41),
      (163,.33),(164,.72),(178,1.27),(183,.87),(213,1.12),(221,1.25),(222,.008),(231,.018),(234,.54),
      (240,.84),(262,1.02),(276,1.08),(281,.48),(283,.05),(287,.025),(291,.94),(307,1.23),(312,.7),
      (320,.82),(330,1.05),(336,.28),(338,.52),(341,1.31),(362,1.12),(367,.94),(371.93,0)]
g=np.interp(np.arange(N)/R,*zip(*gain)).astype('f')
envvo=np.repeat(np.clip(gaussian_filter1d(np.max(abs(vo.reshape(-1,960)),axis=1),10)*2.8,0,1),480)
sound=score*(g*(1-envvo*.31))[:,None]+sfx*(1-envvo*.24)[:,None]+bed
sound[-R*2:]*=np.linspace(1,0,R*2)[:,None]
for name,x in [('dialogue',vo),('score-effects',sound),('mix',vo+sound)]:
    wavfile.write('work/'+name+'.wav',R,(np.tanh(x*1.14)*30474).astype('int16'))
