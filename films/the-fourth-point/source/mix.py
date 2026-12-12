import os,json,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from scipy.ndimage import gaussian_filter1d
R=48000;D=392;N=int(D*R);rng=np.random.default_rng(6359);PI=np.pi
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
lines=json.load(open('work/dialog.json'))
names={'E':'Elena Marín','T':'Tom Ellis','M':'Ruth Shaw','A':'Maya Ellis','L':'Leo Grant'}
script=['THE FOURTH POINT    /    EAST QUAY    /    FILM THREE','IndustrialData.org   •   English   •   06:32','',
        'Maya Ellis    /    Operations lead','Leo Grant     /    Incoming process engineer',
        'Elena Marín   /    Senior engineer','Ruth Shaw     /    Plant manager',
        'Tom Ellis     /    Retiring engineer','']
spanish=os.getenv('FILM_LANG')=='es'
if spanish:
    script=['EL CUARTO PUNTO    /    EAST QUAY    /    TERCERA PELÍCULA','IndustrialData.org   •   Español   •   06:32','',
            'Maya Ellis    /    Responsable de operaciones','Leo Grant     /    Nuevo ingeniero de procesos',
            'Elena Marín   /    Ingeniera sénior','Ruth Shaw     /    Directora de planta',
            'Tom Ellis     /    Ingeniero a punto de jubilarse','']
cues=[]
for i,(at,end,k,s,path) in enumerate(lines):
    fs,u=wavfile.read(path)
    assert fs==24000 and abs(len(u)/fs-(end-at))<.002
    u=resample_poly(u,2,1)
    t=np.arange(len(u))/R
    u=unit(filt(u,76 if k=='T' else 91,10700,2))
    radio=i in [5,7,9,14,39,69,75,82,87]
    if radio:
        u=unit(filt(np.tanh(u*.52),285,3750,3)+.052*filt(u,1300,2200))
        tic(at-.137,.066,-.27)
        wh(at-.122,.176,.027,.31,650,5900)
        wh(end-.07,.182,.025,.24,500,5100)
        u=np.tanh(u*.54)+.009*air(t,420,7100)
    else:
        u=np.tanh(.32*(u+.074*filt(u,150,520)-.065*filt(u,5500,8900)))
    pan={'A':.048,'T':-.075,'M':0,'L':-.046,'E':.071}[k]
    u=unit(u)*env(t,.005,.033)
    vol=.166 if radio else .177
    put(vo,at,u,vol,pan)
    for dt,level,rp in [(.024,.039,.54),(.043,.027,-.47),(.061,.018,.75)]:
        put(vo,at+dt,u,vol*level,rp)
    for side in (-1,1):
        m=tm(.36)
        ir=air(m,210,4650)*np.exp(-m*15.3)*env(m,.018,.15)
        put(vo,at+.013,fftconvolve(u,ir/np.sqrt((ir*ir).sum())),vol*(.032 if radio else .06),.85*side)
    until=min((lines[i+1][0]-.135 if i<len(lines)-1 else 365),max(at+1.23,end+.28))
    script.append(xt(at)[:-1]+'    '+names[k].ljust(15)+'    '+s)
    cut=[0,len(s)]
    if len(s)>68:
        j=min((abs(j-len(s)/2)-14*(s[j-1] in '.,?!'),j) for j in range(len(s)) if s[j]==' ' and min(j,len(s)-j)>len(s)*.27)[1]
        cut.insert(1,j)
    for a,b in zip(cut,cut[1:]):
        x=at-.052+(until-at+.052)*a/len(s)
        y=at-.052+(until-at+.052)*b/len(s)
        cues.append([round(x,3),round(y,3),k,s[a:b].strip()])
Path('work/cues.json').write_text(json.dumps(cues))
script+=['','El proyecto y los ensayos son ficticios. Los valores proceden de la función de Rosenbrock.',
         'El estudio parte de nueve puntos. El modelo con tres puntos y el cuarto ensayo se crearon para la película.',
         'Vallerio, del Rio Chanona y Navarro-Brull (2026) • doi.org/10.1016/j.dche.2026.100290'] if spanish else ['','The coating project and pilot trials are fictional. Scores use the Rosenbrock benchmark.',
         'The paper starts with nine points. The three-point fit and fourth trial are a new illustration.',
         'Vallerio, del Rio Chanona & Navarro-Brull (2026) • doi.org/10.1016/j.dche.2026.100290']
Path('captions/Guion-es.txt' if spanish else 'captions/Recording-script.txt').write_text('\n'.join(script)+'\n')
Path('captions/The-Fourth-Point.es.srt' if spanish else 'captions/The-Fourth-Point.en.srt').write_text('\n'.join(f'{i}\n{xt(a)} --> {xt(b)}\n{names[k].split()[0]}: {s}\n' for i,(a,b,k,s) in enumerate(cues,1)))
print(len(lines),'lines',len(cues),'captions',flush=True)
def at(i):return lines[i][0]
# Low fans, river wind, the key, monitor pulses and contactor.
for a in range(0,D-2,14):
    t=tm(min(16,D-a))
    for side in (-.77,.77):
        sound=.006*air(t,61,407)+.002*air(t,625,5380)+.004*sin(49.84*t)
        if a>=322 or a in (14,28,56,126,294):
            sound+=.008*air(t,100,691)+.003*air(t,1156,9206)
        put(bed,a,sound*env(t,1.3,1.8),1,side)
for a in [1.01,at(91)+1.52,at(93)+2.22]:
    for j in range(3):steel(a+.12*j,86-j*7,.04/(1+j),.24,.39)
    impact(a,.065,.37)
for i in [3,20,23,25,32,40,41,42,45,49,53,57,63,71,73,76,81,84,86,90]:
    a=at(i)-.23
    for j in range(4 if i in (3,23,53,57,71) else 1):
        tic(a+.117*j,.041,-.34,.71+.055*j)
    if i in [40,41,42,84,86]:tone(a,880 if i<84 else 1108,.032,.18,.17)
for a,d in [(45,3.8),(134,5.6),(297,8)]:
    t=tm(d)
    motor=.016*sin(t*49.91)+.008*sin(t*99.82+.14*sin(.7*t))+.003*sin(t*399.28)
    put(bed,a,(motor+.01*air(t,80,440))*env(t,.55,1.4),1,-.38)
    wh(a+.3,1.4,.022,.47,466,5472)
for a in (338,363.73,382):
    for j,n in enumerate([45,52,55]):
        t=tm(4.5)
        f=hz(n)*t-.37*np.exp(-3.2*t)+.06*sin(.6*t)
        put(sfx,a+j*.04,(sin(f)+.17*sin(2*f)+.09*sin(3*f))*env(t,.45,2.4),.024/(j+1),-.42+j*.23)
# Four notes, the last delayed until the fourth vial. Drop the pulse during the wait.
chords=[[26,45,53,64],[22,41,50,57],[29,41,52,60],[24,43,50,64],[33,45,55,62],[26,38,45,58],[22,41,53,57],[29,41,57,64],[24,43,52,62],[29,41,53,60,69]]
for j,start in enumerate(range(0,D-2,7)):
    if 295<start<308:continue
    q=([0,5,4,0,1,6,8,0,2,7,3,5,1,6,8,4][j%16] if start<308 else [2,6,8,9,6,7,2,9,7,8,9,9][j-44])
    for h,n in enumerate(chords[q]):
        sustain(start+h*.12,9.25,n,[.026,.018,.014,.011,.008][h],[0,.27,-.63,.67,-.15][h])
    if start in (14,28,105,135,168,252,273,294,308,336,364):impact(start,.132)
    if j%2==0:steel(start+.18,50 if start<308 else 53,.024,-.36,4)
    if j%3!=1 or start>=308:
        notes=([69,65,64] if j%2 else [74,69,65]) if start<308 else [65,69,72,77]
        for k,n in enumerate(notes):piano(start+.33+[0,.72,1.53,3.24][k],n,.054 if start<308 else .067,(-1)**k*.37)
for a,b,dt in [(16,58,.68),(74,104,.55),(114,150,.52),(165,214,.56),(226,251,.51),(252,296,.42),(315,329,.7)]:
    for j,m in enumerate(np.arange(a,b,dt)):
        t=tm(.51);pitch=38+[0,7,12,0,0,5,12,0][j%8]
        level=[.044,.021,.027,.014,.042,.016,.028,.027][j%8]
        sig=sin(t*hz(pitch))+.49*sin(t*2*hz(pitch))+.25*sin(t*4*hz(pitch))
        put(score,m,sig*env(t,.023,.12)*np.exp(-t*8),level)
        if j%4==0:impact(m,.051,1.05)
        if j%2==1:tic(m+.5*dt,.014,(-1)**(j//2)*.55,.47)
gain=[(0,.27),(13,.66),(28,.87),(31,1.56),(35,.8),(103,.88),(105,.07),(111,.66),(135,1),(148,.9),
      (151,.18),(157,.83),(172,.92),(175,.18),(180,.61),(243,.88),(253,1.25),(262,.4),(271,1.03),(294,1.2),
      (297,.023),(307,.012),(309,.84),(316,1.26),(327,.65),(337,.56),(355,.6),(359,.28),(364,1.22),(387,1),(391.8,0)]
g=np.interp(np.arange(N)/R,*zip(*gain)).astype('f')
envvo=np.repeat(np.clip(gaussian_filter1d(np.max(abs(vo.reshape(-1,960)),axis=1),10)*2.8,0,1),480)
sound=score*(g*(1-envvo*.31))[:,None]+sfx*(1-envvo*.24)[:,None]+bed
sound[-R*2:]*=np.linspace(1,0,R*2)[:,None]
for name,x in [('dialogue',vo),('score-effects',sound),('mix',vo+sound)]:
    wavfile.write('work/'+name+'.wav',R,(np.tanh(x*1.14)*30474).astype('int16'))
