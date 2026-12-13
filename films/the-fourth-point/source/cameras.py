"""One unique performance, lens move and simulation clock per edit."""
from pathlib import Path
import numpy as np, av, subprocess as sp, sys, os, json
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from scipy.io import wavfile
from shots import plan,L
timeline,shots=plan()
F=24
sr,voices=wavfile.read('work/dialogue.wav',mmap=True)
env=np.sqrt(np.mean((voices.reshape(-1,sr//F*2).astype(float))**2,axis=1))
env=np.convolve(np.clip(env/np.quantile(env,.92),0,1),[.22,.56,.22],'same')
speech={k:np.zeros(len(env)) for k in 'ETAML'}
for t0,t1,k,_,_ in L:
    ii=slice(round(t0*F),round(t1*F))
    speech[k][ii]=env[ii]
perf={}
for (start,k,*_),(end,*_) in zip(timeline,timeline[1:]):
    a,b=round(start*F),round(end*F)
    perf[k]=dict(scene=shots[k][0],frames=b-a,start=start,voices={c:x[a:b].round(5).tolist() for c,x in speech.items()})
Path('work/takes.json').write_text(json.dumps(perf))
sp.run(['node','source/motion.cjs'],check=True)
os.chdir('work')
def render(k):
    scene,a,b,c,e,lens,ap,sun,focus=shots[k]
    camera=[]
    info=perf[k]
    start=info['start']
    reverse=int(k.split('-')[0])%2 and scene not in ['lab','river']
    for i,t in enumerate(np.linspace(0,1,info['frames'])):
        t=.47*t+.53*t*t*(3-2*t)
        if reverse:t=1-t
        eye=np.array(a)*(1-t)+np.array(c)*t
        center=np.array(b)*(1-t)+np.array(e)*t
        dist=np.interp(t,[0,1],focus) if isinstance(focus,list) else focus or np.linalg.norm(eye-center)
        camera.append([*eye,*center,lens,dist,ap,i/F,0])
    phase='early' if start<75.5 else 'plans' if start<144 else 'tests' if start<296 else 'last' if start<308 else 'done'
    cmd=['./render',scene,phase,str(sun),k+'.motion']
    target=Path(f'clips/{k}.mp4')
    if sys.argv[1]=='maps':
        from film_maps import project
        return project(k, cmd, np.array(camera,'f'))
    if sys.argv[1]=='test':
        result=sp.check_output(cmd,input=np.array([camera[j] for j in (0,len(camera)//2,-1)],'f').tobytes(),stderr=sp.DEVNULL)
        frame=Image.frombytes('RGBA',(1536,648*3),result)
        frame.convert('RGB').resize((768,972)).save(f'review/{k}.jpg',quality=94)
        return
    if target.exists() and sys.argv[1]!='replace':return
    print(k,flush=True)
    with sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.PIPE) as proc, av.open(f'clips/{k}.tmp.mp4','w') as dst:
        video=dst.add_stream('libx264',rate=24)
        video.codec_context.width=1536;video.codec_context.height=648;video.codec_context.pix_fmt='yuv420p'
        video.codec_context.options={'preset':'veryfast','crf':'13','threads':'3'}
        proc.stdin.write(np.array(camera,'f').tobytes());proc.stdin.close()
        for i in range(len(camera)):
            frame=av.VideoFrame.from_ndarray(np.frombuffer(proc.stdout.read(1536*648*4),'u1').reshape(648,1536,4),format='rgba')
            dst.mux(video.encode(frame))
        dst.mux(video.encode())
        if proc.wait():raise RuntimeError(k)
    Path(f'clips/{k}.tmp.mp4').replace(target)
keys=list(perf)
if sys.argv[2:]:keys=[k for k in keys if k in sys.argv[2:] or k.split('-')[1] in sys.argv[2:]]
elif sys.argv[1]=='test':
    keys=list({k.split('-')[1]:k for k in keys}.values())
with ThreadPoolExecutor(2) as pool:list(pool.map(render,keys))
