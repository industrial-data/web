"""Build the episode's original sets around the shared East Quay meshes and rasterizer."""
from pathlib import Path
import subprocess as sp
import shutil,json,numpy as np,sys
first=Path('../three-points/source')
second=Path('../ten-high/source')
work=Path('work')
for d in ['clips','out','review']:
    (work/d).mkdir(parents=True,exist_ok=True)
for f in ['male.json','female.json','es/fonts.cjs']:
    shutil.copy(first/f,work)
def sub(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)
s=(first/'set.cjs').read_text()
# The short production vessel and its neighbours share a floor manifold.
i=s.index('tube([[0,H,0]')
j=s.index('if(fine){for(let j=0;j<4;j++)',i)
s=s[:i]+"if(['tank','hall'].includes(process.argv[2])) floorLines(r,H);else{"+s[i:j]+"}\n"+s[j:]
s=sub(s,"if(fine)for(let a of [-.7,.7,1.6])","if(fine && (H>y+1.23 || !['tank','hall'].includes(process.argv[2])))for(let a of [-.7,.7,1.6])")
i=s.index('at(-.68,0,.897')
s=s[:i]+'team()'+s[s.index('\n',i):]
s=sub(s,"save(process.argv.includes('end')?'result':'room')","save(stage)")
# Joint labels let Leo use the male topology, with his own skin, face, hair and workwear.
actors=(second/'scenes.cjs').read_text()
s+='\n'+actors[:actors.index('function addCrew()')]
s=sub(s,"const cast={","const cast={leo:{id:50,h:1.715,band:0x42c7a6},")
s=sub(s,"female=name!=='tom'","female=!['tom','leo'].includes(name)")
s=sub(s,'if(body &&',"""if(name==='tom'&&color===0x3c2b21)o.m=[0x625e56,0]
      if(name==='leo'){
        if(color===0x233141)o.m=[0x104746,0]
        if(color===0x3c2b21)o.m=[0x1d1512,0]
        if(color===0xe6e2b9)o.m=[0x79d9af,0]
      }
      if(body &&""")
s=sub(s,'o.m=[color,6]',"o.m=[name==='leo'?0x9a5437:color,6]")
s=sub(s,'[isMaya?0xe8a27e:',"[name==='leo'?0x9a5437:isMaya?0xe8a27e:")
s=sub(s,'    if(isMaya){',"""    if(name==='leo'){
      rig=id
      for(let j=0;j<52;j++){
        const a=2.4*j, r=Math.sqrt(j/52)
        ball(.069*r*cos(a),h+.112-.044*r*r,-.074+r*.083*sin(a),.024,.027,.027,j%4?0x1c1513:0x2d1f1b,12)
      }
    }
    if(isMaya){""")
s=sub(s,"const weight=THREE.MathUtils.smoothstep(-y,.055,.076)*THREE.MathUtils.smoothstep(z,.024,.09)", """const lip=female?.06425:.075
            const around=Math.exp(-Math.pow(x/.025,4)-Math.pow((y+lip)/.013,2))*THREE.MathUtils.smoothstep(z,.082,.106)
            const weight=THREE.MathUtils.lerp(THREE.MathUtils.smoothstep(-y,.054,.09),THREE.MathUtils.smoothstep(-y,lip-.0015,lip+.0015),around)*THREE.MathUtils.smoothstep(z,.025,.089)
            blend.setY(i,Math.exp(-Math.pow((Math.abs(x)-.024)/.014,2)-Math.pow((y+lip)/.018,2))*THREE.MathUtils.smoothstep(z,.071,.092))""")
s+='\n'+actors[actors.index("if(process.argv.includes('office'))"):]+'\n'
s+=actors[actors.index('function quay()'):actors.index('function gate()')]
s=sub(s,"save('quay')","save('quay')")
s+='\n'+Path('source/sets.cjs').read_text()
(work/'set.cjs').write_text(s)
for scene in sys.argv[1:] or ['yard','office','quay','records','crew','bench','tank','river','scan','lab','hall']:
    sp.run(['node','set.cjs',scene],cwd=work,check=True)
    lamps,centers=json.loads((work/(scene+'.json')).read_text())
    pivots=np.zeros((8,3),'f')
    for j,*xyz in centers:
        if j<8:pivots[j]=xyz
    np.array(lamps,'f').tofile(work/(scene+'.lamps'))
    pivots.tofile(work/(scene+'.piv'))
cpp=(first/'es/render.cpp').read_text()
cpp=sub(cpp,'inline V phong(int i)','vector<Mat> performance;\ninline V phong(int i)')
cpp=sub(cpp,'room=(name=="room"', 'room=(name=="crew"||name=="records"||name=="lab"||name=="scan"||name=="bench"||name=="room"')
cpp=sub(cpp,'closeup=name!="yard";','closeup=name!="yard"&&name!="river";')
cpp=sub(cpp,'for(auto j:tris)raster<true>', 'for(auto j:tris)if(verts[j.a].r<60)raster<true>')
cpp=sub(cpp,'prepare(argv[1],argv[2]);','prepare(argv[1],argv[2]);if(argc==5)performance=load<Mat>(argv[4]);')
cpp=sub(cpp,' if(r){auto rot=', ''' if(r>=10){
    int fr=int(round(tmv*24));
    const auto &m=performance.at(fr*64+r);
    V moved=simd_mul(m,C{pos.x,pos.y,pos.z,1.f}).xyz;
    if(r%10==5 && r<59){
       const auto &head=performance.at(fr*64+r-5);
       V still=simd_mul(head,C{pos.x,pos.y,pos.z,1.f}).xyz;
       moved=mix(still,moved,v.uv[0]);
       moved.y+=v.uv[1]*performance.at(fr*64+r+2).columns[3].y;
    }
    pos=moved;
    n=simd_mul(m,C{n.x,n.y,n.z,0.f}).xyz;
  }else if(r){auto rot=''')
cpp=sub(cpp,' V amb=mix',Path('source/materials.h').read_text()+'\n V amb=mix')
cpp=sub(cpp,' if(m==4){lit*=.56f;', ''' if(m==6){
   float side=max(0.f,dot(n,norm(V{-.75f,.49f,-.5f})));
   lit+=co*V{.38f,.203f,.122f}*(side+.115f);
 }
 if(m==4){lit*=.56f;''')
(work/'render.cpp').write_text(cpp)
sp.run('clang++ -O3 -ffast-math -mcpu=native -std=c++17 -fblocks render.cpp -o render'.split(),cwd=work,check=True)
sp.run(['node','source/screens.cjs'],check=True)
