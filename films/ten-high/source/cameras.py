"""Generate moving cameras for the same Three.js sets and the sectioned dryer."""
from pathlib import Path
import numpy as np, av, subprocess as sp, sys, os, runpy, json
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
shots = runpy.run_path('../three-points/source/shots.py')['shots']
shots.update({
 'entry':['yard',9,[-41,22,72],[0,20,1],[-29,19,63],[0,21,0],29,0,.45,.32],
 'towers':['yard',10,[-7,2.4,14],[1,17,0],[-1.2,3.8,11],[1,25,0],54,0,.5,.18],
 'day':['yard',10,[28,39,47],[0,20,0],[19,31,44],[0,19,0],32,0,.51,.73],
 'plant':['yard',12,[-27,24,46],[0,18,0],[-45,32,63],[0,20,0],30,0,.38,.95],
 'inside':['dryer',9,[-2.8,2.29,5.45],[-1.05,1.56,0],[.9,1.95,5.71],[.18,1.6,0],29,0,1.44,.22],
 'flow':['dryer',9,[-.68,2.9,7.77],[.19,2.10,0],[2.5,2.88,6.32],[1.44,2.08,0],33,0,.66,.29],
 'load':['dryer',9,[-3.61,1.89,3.14],[-2.24,1.56,0],[-1.97,1.72,2.86],[-1.25,1.48,0],30,0,1.93,.36],
 'blade':['dryer',8,[1.14,1.79,1.86],[.38,1.342,0],[-.59,1.92,2.38],[-.22,1.30,0],31,1.68,6.52,.42],
 'hold':['room',8,[.27,1.563,1.36],[0,1.46,0],[.026,1.46,.86],[0,1.427,0],28,0,1.4,0],
})
from takes import add_takes,plans
performance=add_takes(shots)
keys=list(dict.fromkeys(x[1].removesuffix('-final') for x in json.load(open('source/timeline.json'))[:-1]))
os.chdir('work')
def render(k):
    scene,d,a,b,c,e,fov,focus,ap,sun,*extra=shots[k]
    camera=[]
    for t in np.linspace(0,1,round(d*24)):
        if k in plans:t=.47*t+.53*t*t*(3-2*t)
        eye=np.array(a)*(1-t)+np.array(c)*t
        center=np.array(b)*(1-t)+np.array(e)*t
        dist=np.interp(t,[0,1],focus) if isinstance(focus,list) else focus or np.linalg.norm(eye-center)
        act=np.interp(t,[.2,.51,.86],[0,1,.96])*(extra[0] if extra else 0)
        if scene=='dryer':
            act=-len(camera)/24*2*np.pi*8.01/60  # Illustrative spin at batch 1's initial recorded rpm.
        camera.append([*eye,*center,fov,dist,ap,len(camera)/24,act])
    cmd=['./render',scene,'hold' if k in ('hold','handover','order') else 'history',str(sun)]
    if k in performance:cmd.append(k+'.motion')
    clip=k+'-final' if scene=='dryer' and k not in plans else k
    target=Path(f'clips/{clip}.mp4')
    if sys.argv[1]=='maps':
        from film_maps import project
        return project(clip, cmd, np.array(camera,'f'))
    if sys.argv[1]=='test':
        result=sp.check_output(cmd,input=np.array([camera[j] for j in (0,len(camera)//2,-1)],'f').tobytes())
        frame=Image.frombytes('RGBA',(1536,648*3),result)
        frame.convert('RGB').resize((768,972)).save(f'review/{k}.jpg',quality=94)
        return
    if target.exists():return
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
with ThreadPoolExecutor(2) as pool:
    list(pool.map(render,sys.argv[2:] or keys))

if sys.argv[1]=='full' and (not sys.argv[2:] or 'arrival' in sys.argv[2:]):
    with av.open('clips/arrival.mp4') as f:
        poster=next(im for im in f.decode(video=0) if im.time>=2.83).to_ndarray(format='rgba')
    sp.run(['node','source/poster.cjs'],cwd='..',input=poster.tobytes(),check=True)
