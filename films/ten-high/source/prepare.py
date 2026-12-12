"""Combine the original Three Points assets with the new East Quay sets."""
from pathlib import Path
import subprocess as sp
import shutil,json,numpy as np,sys

first = Path('../three-points/source')
work = Path('work')
for d in ['clips','out','review']:
    (work/d).mkdir(parents=True,exist_ok=True)
for f in ['male.json','female.json','es/fonts.cjs']:
    shutil.copy(first/f, work)

def sub(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)

# Retain the desk and characters from the first film. The crew setup adds Maya.
new = sub((first/'set.cjs').read_text(),'texture();desk()', 'desk()')
start = new.index('at(-.68,0,.897')
end = new.index('\n',start)
new = new[:start]+"if(process.argv.includes('crew'))addCrew();else{"+new[start:end]+"}"+new[end:]
new = sub(new,"save(process.argv.includes('end')?", "save(process.argv.includes('crew')?'crew':process.argv.includes('end')?")
(work/'set.cjs').write_text(new+'\n'+Path('source/rig.cjs').read_text()+'\n'+Path('source/scenes.cjs').read_text())
for scene in sys.argv[1:] or ['yard','room','dryer','gate','dispatch','samples','sealed','check','crew','quay','office']:
    sp.run(['node','set.cjs',scene],cwd=work,check=True)
    lamps, centers = json.loads((work/(scene+'.json')).read_text())
    pivots=np.zeros((8,3),'f')
    for j,*xyz in centers:
        if j<8:pivots[j]=xyz
    np.array(lamps,'f').tofile(work/(scene+'.lamps'))
    pivots.tofile(work/(scene+'.piv'))

cpp = (first/'es/render.cpp').read_text()
cpp = sub(cpp,'tmv*3};','tmv*3,act};')
cpp = sub(cpp,'return V{a.x*cs+a.z*sn',
    'if(r==5)return V{a.x,a.y*cs-a.z*sn,a.z*cs+a.y*sn};return V{a.x*cs+a.z*sn')
cpp=sub(cpp,'inline V phong(int i)','vector<Mat> performance;bool dispatchYard;float truck;\n'+Path('source/cake.h').read_text()+'\ninline V phong(int i)')
cpp=sub(cpp,'verts=load<Vtx>', 'if(name=="dryer"){grains=load<C>("cohesive.bin");bonds=load<int>("bridges.bin");}verts=load<Vtx>')
cpp=sub(cpp,' glow();',' drawCake();glow();')
cpp=sub(cpp,' V amb=mix',Path('source/steel.h').read_text()+'\n V amb=mix')
cpp=sub(cpp,'room=(name=="room"', 'dispatchYard=name=="dispatch";room=(name=="crew"||name=="samples"||name=="room"')
cpp=sub(cpp,'closeup=name!="yard";','closeup=name!="yard"&&!dispatchYard;')
cpp=sub(cpp,'for(auto j:tris)raster<true>', 'for(auto j:tris)if(verts[j.a].r<50)raster<true>')
cpp=sub(cpp,' if(m==4){lit*=.56f;', ''' if(m==6){
   float side=max(0.f,dot(n,norm(V{-.75f,.49f,-.5f})));
   lit+=co*V{.38f,.203f,.122f}*(side+.115f);
 }
 if(m==4){lit*=.56f;''')
cpp=sub(cpp,' lit*=.91f+', ''' if(dispatchYard && m==4){
   float x=abs(pos.x-truck-.32f),z=abs(pos.z);
   lit*=.26f+.74f*max(step(6.6f,7.54f,x),step(.99f,1.66f,z));
 }
 lit*=.91f+''')
cpp=sub(cpp,'prepare(argv[1],argv[2]);','prepare(argv[1],argv[2]);if(argc==5)performance=load<Mat>(argv[4]);')
cpp=sub(cpp,' if(r){auto rot=', ''' if(r>=10){
    int fr=int(round(tmv*24));
    const auto &m=performance.at(fr*64+r);
    V moved=simd_mul(m,C{pos.x,pos.y,pos.z,1.f}).xyz;
    if(r%10==5 && r<50){
       const auto &head=performance.at(fr*64+r-5);
       V still=simd_mul(head,C{pos.x,pos.y,pos.z,1.f}).xyz;
       moved=mix(still,moved,v.uv[0]);
    }
    pos=moved;
    n=simd_mul(m,C{n.x,n.y,n.z,0.f}).xyz;
  }else if(r){auto rot=''')
# The depth of each jaw vertex relative to the eyes is recorded as a blend weight.

cpp=sub(cpp,'float act=p[10];','float act=p[10];if(dispatchYard)truck=performance.at(int(round(tmv*24))*64+50).columns[3].x;')
(work/'render.cpp').write_text(cpp)
if not all((work/f).exists() for f in ('cohesive.bin','bridges.bin')):
    sp.run('clang++ -O3 -mcpu=native -std=c++17 ../source/bed.cpp -o bed'.split(),cwd=work,check=True)
    with (work/'cake.tmp').open('wb') as output:
        sp.run(['./bed'],stdout=output,cwd=work,check=True)
    (work/'cake.tmp').replace(work/'cohesive.bin')
sp.run('clang++ -O3 -ffast-math -mcpu=native -std=c++17 -fblocks render.cpp -o render'.split(),cwd=work,check=True)
sp.run(['node','source/screens.cjs'],check=True)
