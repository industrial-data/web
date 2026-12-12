"""Write a static, textured copy of each set. Film lighting and rigs live in shoot.py."""
from pathlib import Path
import numpy as np,json,struct
from PIL import Image
from io import BytesIO
def export(key,title):
 v=np.fromfile(key+'.vert','<f4').reshape(-1,13);f=np.fromfile(key+'.idx','<u4').reshape(-1,3)
 groups=v[f[:,0],9].astype(int)
 G={'asset':{'version':'2.0','generator':'Three Points / Unit 07'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':title}],'meshes':[{'name':title,'primitives':[]}],'materials':[],'bufferViews':[],'accessors':[]}
 d=bytearray()
 def view(data,target=None):
  idx=len(G['bufferViews']);r=dict(buffer=0,byteOffset=len(d),byteLength=len(data))
  if target:r['target']=target
  G['bufferViews'].append(r);d.extend(data);d.extend(b'\x00'*(-len(d)%4))
  return idx
 def acc(a,kind,index=False,bounds=False):
  i=len(G['accessors']);r=dict(bufferView=view(a.tobytes(),34963 if index else 34962),componentType=5125 if index else 5126,count=len(a),type=kind)
  if bounds:r.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  G['accessors'].append(r);return i
 labels=['Coatings','Stainless steel','Lamp','Beacon','Pavement']
 for k in sorted(set(groups)):
  a,ii=np.unique(f[groups==k].ravel(),return_inverse=True)
  sub=v[a];n=sub[:,3:6].copy();L=np.linalg.norm(n,axis=1);n[L<.0001]=[0,1,0];n/=np.linalg.norm(n,axis=1)[:,None]
  attrs={'POSITION':acc(sub[:,:3].copy(),'VEC3',bounds=True),'NORMAL':acc(n,'VEC3')}
  pbr=dict(metallicFactor=.69 if k==1 else .018,roughnessFactor=.35 if k in [1,4] else .63)
  mat={'name':labels[k] if k<5 else 'Station '+str(k),'pbrMetallicRoughness':pbr}
  if k>=10:
   uc=sub[:,10:12].copy();uc[:,1]=1-uc[:,1];attrs['TEXCOORD_0']=acc(uc,'VEC2')
   x=(k-10)%4*768;y=(k-10)//4*768
   p=BytesIO();Image.open('dials.png').crop((x,y,x+768,y+768)).resize((768,432),Image.Resampling.LANCZOS).save(p,format='PNG')
   j=len(G.setdefault('images',[]));G['images'].append(dict(mimeType='image/png',bufferView=view(p.getvalue())));G.setdefault('textures',[]).append({'source':j})
   pbr['baseColorTexture']={'index':j}
   if k not in [18,19]:mat.update(emissiveFactor=[.71]*3,emissiveTexture={'index':j})
  else:
   attrs['COLOR_0']=acc((sub[:,6:9]**2.2).astype('<f4'),'VEC3')
   if k in [2,3]:mat.update(emissiveFactor=[.98,.5,.195] if k==2 else [.95,.023,.002])
  G['meshes'][0]['primitives'].append({'attributes':attrs,'indices':acc(ii.astype('<u4').ravel(),'SCALAR',True),'material':len(G['materials'])})
  G['materials'].append(mat)
 G['buffers']=[{'byteLength':len(d)}];js=json.dumps(G,separators=(',',':'),allow_nan=False).encode();js+=b' '*(-len(js)%4)
 path=Path('scenes')/(title+'.glb')
 path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(d),len(js),0x4e4f534a)+js+struct.pack('<II',len(d),0x004e4942)+d)
 print(path,len(f),len(d))
for k,title in [('yard','East-Quay'),('room','Control-Room'),('deck','Column-Deck'),('home','Morning-Shift')]:export(k,title)
