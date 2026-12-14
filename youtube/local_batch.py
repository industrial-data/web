"""Resumable release queue. Wait for requested Cycles inserts, then edit each cut."""
import argparse
import concurrent.futures
import json
import os
import subprocess as sp
import sys
import time
from pathlib import Path
from prepare import MEDIA, HOME, FF

root=MEDIA/'localized'
codes=['es','fr','de','it','pt-br','ja','zh','hi']
paths=sorted((HOME/'films').glob('0*-*'))
needs={1:[2,9,12,49,50,52],2:[0,5,7,10,17,59,65],3:[9,10,21,35,69,70,81,86],
       4:[2,4,26,27,28],5:[5,17,59],6:[9,10,21,81,86]}

def run(job):
    cut,code=job
    name=paths[cut-1].name
    folder=root/code/'edit'/name
    folder.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,FFMPEG=FF)
    with (folder/'render.log').open('a') as log:
        def process(*args):
            sp.run(args,env=env,stdout=log,stderr=sp.STDOUT,check=True)
        if not (folder/'picture.mp4').is_file():
            process(sys.executable,'-B',HOME/'local_inserts.py',str(cut),code)
            for phase in ('proof','video'):
                process('node',HOME/'local_render.cjs',str(cut),code,phase)
            for suffix in ['rgba','json']:
                (root/'cache'/f'{cut}.{code}.{suffix}').unlink()
        if args.finish:
            process(sys.executable,'-B',HOME/'local_finish.py',str(cut),code)
    print('Finished',job,flush=True)

def ready(job):
    cut,code=job
    sets=root/code/'sets'/str((cut-1)%3+1)
    return all((sets/f'{"short" if cut==4 else "wide"}-{shot}.jpg').exists() for shot in needs[cut])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cuts',nargs='+',type=int)
    parser.add_argument('--languages',nargs='+',default=codes,choices=codes)
    parser.add_argument('--jobs',type=int,default=3)
    parser.add_argument('--finish',action='store_true')
    parser.add_argument('--skip',nargs='*',default=[])
    args=parser.parse_args()
    jobs=[(i,l) for l in args.languages for i in args.cuts if f'{i}{l}' not in args.skip]
    fail=[]
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        running={}
        while jobs or running:
            for task in list(running):
                if task.done():
                    job=running.pop(task)
                    if task.exception():
                        fail.append(job)
                        print('Error',job,task.exception(),flush=True)
            for job in jobs[:]:
                if len(running)>=args.jobs:break
                if ready(job):
                    print('Starting',job,flush=True)
                    jobs.remove(job)
                    running[pool.submit(run,job)]=job
            time.sleep(2)
    if fail:raise RuntimeError(fail)
