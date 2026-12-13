"""Cache visible display pixels from each camera so six dubs share one geometry pass."""
from pathlib import Path
import argparse
import os
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parents[1]
FILMS = ('short','three-points','ten-high','the-fourth-point')


def paths(film):
    folder = ROOT/'films'/('three-points' if film=='short' else film)
    work = folder/'work'
    if folder.name=='three-points':
        work /= 'spanish'
        if film=='short':
            work /= 'short'
    return folder, work


def project(name, cmd, camera):
    # The renderers use one texture per shot, except for the gauge replay.
    target = Path('maps')/(name+'.uv')
    print(name,cmd[1],cmd[2],flush=True)
    with target.with_suffix('.tmp').open('wb') as out:
        if cmd[1] not in ('yard','dryer','river','bench','dispatch'):
            sp.run(['./maps/project',*cmd[1:]],input=camera.tobytes(),stdout=out,check=True)
        out.write((cmd[2]+'\n').encode())
    target.with_suffix('.tmp').replace(target)


def prepare(film):
    folder, work = paths(film)
    short = film=='short'
    target = work/'maps'
    target.mkdir(exist_ok=True)
    # Use the same episode-specific clipping, rig, camera, depth test and UVs.
    # Only the pass after rasterization changes. Untextured surfaces keep their
    # original lighting, animation, grain and focus from the clean camera clips.
    source = (work/'render.cpp').read_text()
    start = source.index(' dispatch_apply(H/8', source.index('void frame(float* p)'))
    end = source.index(' buf.resize(nv)',start)
    source = source[:start]+'\n#include "film_uv.h"\n'+source[end:]
    write = 'if(fwrite(out.data(),4,N,stdout)!=N) return 1;'
    assert source.count(write)==1
    (target/'project.cpp').write_text(source.replace(write,''))
    sp.run(['clang++','-O3','-ffast-math','-mcpu=native','-std=c++17','-fblocks',
            '-I',str(ROOT/'scripts'),'-I',str(work),*(['-DPORTRAIT'] if short else []),
            'maps/project.cpp','-o','maps/project'],cwd=work,check=True)
    env = dict(os.environ,PYTHONPATH=os.pathsep.join([str(ROOT/'scripts'),str(work),os.getenv('PYTHONPATH','')]))
    if folder.name=='three-points':
        sp.run([sys.executable,'-B',str(folder/'source/es/clips.py'),*(['--short'] if short else []),'maps'],
               cwd=work,env=env,check=True)
    else:
        sp.run([sys.executable,'-B','source/cameras.py','maps'],cwd=folder,env=env,check=True)


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('films',nargs='*')
    for item in args.parse_args().films or FILMS:
        if item not in FILMS:
            args.error(item)
        prepare(item)
