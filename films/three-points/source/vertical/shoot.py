import os,math,sys,json,time,subprocess as sp
os.environ['LP_NUM_THREADS']='8'
import numpy as np,moderngl as gl
from PIL import Image
ctx=gl.create_standalone_context(backend='egl')
W=int(os.environ.get('W',1280));H=round(W*16/9);size=W,H
vs='''#version 330
in vec3 pos,nor,col;in float mat,rig;in vec2 uv;
uniform mat4 vp,ls;uniform vec3 piv[8];uniform float ang[8];
out vec3 N,P,C,S;out vec2 tx;flat out int m;
void main(){
vec3 a=pos,n=nor;
if(rig>0.5){int j=int(rig);float r=ang[j],c=cos(r),s=sin(r);mat2 T=mat2(c,-s,s,c);a.xz=piv[j].xz+T*(a.xz-piv[j].xz);n.xz=T*n.xz;}
gl_Position=vp*vec4(a,1);N=n;P=a;C=col;S=(ls*vec4(a,1)).xyz*.5+.5;tx=uv;m=int(mat);}
'''
fs='''#version 330
in vec3 N,P,C,S;in vec2 tx;flat in int m;
uniform sampler2DShadow sm;
uniform sampler2D atlas,grain;
uniform vec3 eye,sun;
uniform float time,dawn,room,nearset,bias;
out vec4 frag;
void main(){
vec3 n=normalize(N),d=eye-P;float l=length(d);vec3 v=d/l;
vec3 c=C;
if(m>=10){vec3 a=texture(atlas,(vec2((m-10)%4,(m-10)/4)+vec2(tx.x,1.-tx.y))*.25).rgb;
frag=vec4((m==18||m==19?0.65:1.04)*a,1);return;}
if(m==2||m==3){frag=vec4(C*(m==3?1.4+sin(time*4.+P.x):1.55),1);return;}
float sh=1.;
if(all(lessThan(abs(S-.5),vec3(.497)))) sh=texture(sm,S-vec3(0,0,bias));
vec3 r=reflect(-v,n);
float fres=pow(max(0.,1.-max(0.,dot(n,v))),3.);
float a=dot(n,sun);float met=m==1?1.:0.;
vec2 co=P.xz+P.yy;float t=texture(grain,co*(nearset>.5?.79:.17)).r;
vec3 amb=mix(vec3(.16,.29,.45),vec3(.37,.45,.56),dawn)*(.74+n.y*.35);
vec3 key=mix(vec3(.44,.67,.87),vec3(1.,.645,.33),dawn);
float stripe=sin(P.y*.965+2.01);
float gl=pow(max(0.,stripe),4.)*.88+.12;
vec3 amber=vec3(1.,.462,.155),sky=vec3(.37,.77,1.);
vec3 env=amber*(smoothstep(.525,1.,dot(n,normalize(vec3(.58,.42,.68))))*gl*.98+.2*max(0.,-n.y)*gl)+sky*max(0.,n.x*(-.36));
vec3 add=vec3(0);
if(nearset>.5){env=amber*max(0.,dot(n,normalize(vec3(.46,.22,-.67))))*1.35+sky*max(0.,n.z)*.37;}
if(room>.5){amb=vec3(.118,.23,.33)*(.88+.21*n.y);key=vec3(1.,.615,.26);
env=vec3(.2,.72,1.)*max(0.,-n.z)*1.13+vec3(.87,.41,.135)*max(0.,n.x)*.6;env*=.81+.12*sin(2.*time);}
vec3 diffuse=amb+env+key*sh*max(0.,a)*.98;
vec3 refl=mix(vec3(.07,.12,.17),sky*.5,smoothstep(-.23,.7,r.y));
refl+=amber*gl*pow(abs(r.x),12.)+sky*pow(abs(r.z),16.)*.48;
refl+=key*pow(max(0.,dot(r,sun)),61.)*sh*1.48;
vec3 lit=diffuse*c*(1.-.6*met)+refl*(.04+met*.6+fres*.33);
if(m==4){lit*=.56;float lanes=pow(.5+.5*cos((P.x+.35*t)*.94),16.);lit+=mix(amber,sky,step(0.,P.x))*(t*.43+.08)*lanes;}
lit*=.91+.135*t;
float haze=1.-exp(-l*(room>.5?.019:nearset>.5?.024:.0087));
vec3 fog=mix(vec3(.105,.235,.337),vec3(.492,.414,.36),dawn);
float corona=pow(max(0.,dot(-v,sun)),14.);fog+=(.15+dawn*.71)*vec3(1.,.6,.33)*corona;
frag=vec4(mix(lit,fog,haze),1);}
'''
pg=ctx.program(vertex_shader=vs,fragment_shader=fs)
dp=ctx.program(vertex_shader='#version 330\nin vec3 pos;uniform mat4 vp;void main(){gl_Position=vp*vec4(pos,1);}',fragment_shader='#version 330\nvoid main(){}')
quad='''#version 330
out vec2 u;void main(){u=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(2.*u-1.,0,1);}'''
ps=ctx.program(vertex_shader=quad,fragment_shader='''#version 330
in vec2 u;out vec4 color;
uniform sampler2D raw,depth,gr,glow;uniform float tm,tanv,dawn,foc,ap,nn,ratio;
uniform vec3 ray,rt,up,sun;
void main(){
vec2 s=2.*u-1.;vec2 pix=1./vec2(textureSize(raw,0));
float dd=texture(depth,u).r;
float z=nn/max(1.-dd,.000001);
vec3 c=texture(raw,u).rgb;
vec3 rnd=texture(gr,u*vec2(4.,2.)+vec2(tm*5.,tm*7.)).rgb;
if(dd>=1.){
vec3 d=normalize(ray+tanv*(rt*s.x*ratio+up*s.y));float h=clamp(d.y*1.8,0.,1.);
float a=max(0.,dot(d,sun));float g=pow(a,15.);
vec3 sky=mix(vec3(.14,.308,.426),vec3(.016,.052,.11),pow(h,.61));sky+=vec3(.22,.38,.55)*g;
vec3 ds=mix(vec3(.948,.561,.272),vec3(.098,.242,.4),pow(h,.78));ds+=vec3(1.,.81,.49)*(g*.62+1.9*smoothstep(.99967,.99987,a));
vec2 p=d.xz/(abs(d.y)+.08)*.032+tm*.0009;float n=texture(gr,p).g*.5+texture(gr,p*2.).g*.3+texture(gr,p*5.).g*.2;
c=mix(sky,ds,dawn)*(.8+.34*n);
}else{
float blur=min(11.,abs(1.-foc/z)*ap);
float occ=0.;vec3 sm=c;float d1=nn/z;
for(int j=0;j<8;j++){
float a=float(j)*2.39996+rnd.r;vec2 v=vec2(cos(a),sin(a))*pix;
float w=texture(depth,u+v*(2.+float(j)*1.42)).r;
float diff=(dd-w)/d1;
occ+=smoothstep(.003,.06,diff)*(1.-smoothstep(.09,.55,diff));
sm+=texture(raw,u+v*blur*(.42+.08*float(j))).rgb;}
c=mix(c,sm/9.,smoothstep(.04,1.3,blur))*(1.-occ*.073);
}
vec3 glowv=texture(glow,u).rgb;
c+=glowv;
c=max(c-.027,vec3(0.));c=1.36*c/(.84+.53*c);
c=mix(vec3(dot(c,vec3(.22,.69,.09))),c,1.115);
c*=1.-.184*dot(s*vec2(.89,1.),s);
c+=(rnd.r-.5)*.026;
color=vec4(c,1);}
''')
sprite=ctx.program(vertex_shader='''#version 330
in vec3 loc,col;in float scale,m;uniform mat4 vp;uniform float tm,size;out vec3 c;out float d;
void main(){gl_Position=vp*vec4(loc,1);c=col*col*(m==3?.6+.41*sin(4.*tm+loc.x):1.);d=gl_Position.w;gl_PointSize=clamp(7.+size*scale/d,6.,260.);}''',fragment_shader='''#version 330
in vec3 c;in float d;uniform sampler2D depth;uniform vec2 res;uniform float nn;out vec4 frag;
void main(){vec2 v=gl_PointCoord*2.-1.;vec2 u=gl_FragCoord.xy/res;float z=nn/max(.000001,1.-texture(depth,u).r);if(z<d*.983-.1)discard;
float l=length(v);float p=exp(-6.*l)+.34*exp(-abs(v.y)*55.-abs(v.x)*3.2);
frag=vec4(c*p*.82,1.);}''')
def tex(s,comp=4,typ='f1'):
 a=ctx.texture(s,comp,dtype=typ);a.repeat_x=a.repeat_y=False;return a
raw=tex(size,4,'f2');ztex=ctx.depth_texture(size);ztex.compare_func='';ztex.filter=gl.NEAREST,gl.NEAREST
base=ctx.framebuffer([raw],ztex);out=ctx.simple_framebuffer(size,components=4)
glow=tex((W//2,H//2),4,'f2');gf=ctx.framebuffer([glow]);q=ctx.vertex_array(ps,[])
sm=ctx.depth_texture((3072,3072));sm.repeat_x=sm.repeat_y=False;sm.compare_func='<=';sf=ctx.framebuffer(depth_attachment=sm)
noise=ctx.texture((256,256),3,np.random.default_rng(42).integers(0,256,(256,256,3),'u1').tobytes());noise.build_mipmaps()
def norm(x):return x/np.linalg.norm(x)
def view(a,b):
 d=norm(b-a);r=norm(np.cross(d,[0,1,0]));u=np.cross(r,d);M=np.eye(4);M[:3,:3]=np.array([r,u,-d]);M[:3,3]=-M[:3,:3]@a;return M,d,r,u
def mat(p,k,m):p[k].write(m.T.astype('f').tobytes())
def uni(p,**args):
 for k,v in args.items():p[k].value=tuple(v) if isinstance(v,np.ndarray) else v
def load(name):
 global va,vd,ls,sv,room,near,la,pivs,atlas
 room=float(name in ['room','result']);near=float(name!='yard')
 vert=ctx.buffer(open(name+'.vert','rb').read());idx=ctx.buffer(open(name+'.idx','rb').read());va=ctx.vertex_array(pg,[(vert,'3f 3f 3f f 2f f','pos','nor','col','mat','uv','rig')],idx)
 vd=ctx.vertex_array(dp,[(vert,'3f 40x','pos')],idx)
 lights,centers=json.load(open(name+'.json'));la=ctx.vertex_array(sprite,[(ctx.buffer(np.array(lights,dtype='f').tobytes()),'3f f 3f f','loc','scale','col','m')])
 pivs=np.zeros((8,3),'f')
 for i,x,y,z in centers:pivs[i]=x,y,z
 pg['piv'].write(pivs.tobytes())
 img=Image.open("pending.png" if k=="wait" else "dials.png").convert('RGB') if os.path.exists('dials.png') else Image.new('RGB',(16,16))
 atlas=ctx.texture(img.size,3,img.tobytes());atlas.build_mipmaps();sv=None
def frame(a,b,fov,foc,ap,dawn,tm,act=0):
 global ls,sv
 sun=norm(np.array([.56,.54-.446*dawn,-.8]) if not room else np.array([-.8,.6,-.52]))
 if sv!=dawn:
  ctr=np.array([0,14,0] if not near else [0,1,0]);l=view(ctr+sun*100,ctr)[0];r=46 if not near else 7
  ls=np.diag([1/r,1/r,-1/110,1]);ls[2,3]=-100/110;ls=ls@l
  sf.use();sf.clear(depth=1);ctx.enable_only(gl.DEPTH_TEST);mat(dp,'vp',ls);vd.render();sv=dawn
 v,d,rt,up=view(np.array(a),np.array(b));tanv=math.tan(fov*math.pi/360);n=.026 if near else .31;ra=W/H
 vp=np.array([[1/(tanv*ra),0,0,0],[0,1/tanv,0,0],[0,0,-1,-2*n],[0,0,-1,0]])@v
 base.use();base.clear();ctx.enable_only(gl.DEPTH_TEST|gl.CULL_FACE)
 mat(pg,'vp',vp);mat(pg,'ls',ls)
 sm.use(0);noise.use(1);atlas.use(2)
 uni(pg,eye=a,sun=sun,sm=0,atlas=2,grain=1,time=tm,dawn=dawn,room=room,nearset=near,bias=.00007 if near else .00045)
 aa=np.zeros(8,'f');aa[1]=.082*np.sin(tm*1.8)+act*.53;aa[2]=.061*np.sin(tm*2.15)-act*.4;aa[3]=.16*tm;aa[4]=tm*3
 pg['ang'].write(aa.tobytes());va.render()
 gf.use();gf.clear();ctx.enable_only(gl.PROGRAM_POINT_SIZE|gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE;ztex.use(3);mat(sprite,'vp',vp);uni(sprite,tm=tm,size=H*3.65/tanv,res=(W//2,H//2),nn=n,depth=3);la.render(gl.POINTS)
 out.use();ctx.enable_only(0);raw.use(0);glow.use(2)
 uni(ps,raw=0,gr=1,glow=2,depth=3,tm=tm,tanv=tanv,dawn=dawn,foc=foc,ap=ap,nn=n,ratio=ra,ray=d,rt=rt,up=up,sun=sun);q.render(vertices=3)
 return out.read(components=3,alignment=1)
def take(k,spec,prev=0):
 name,L,a,b,c,d,fo,fd,ap,mood,*extra=spec
 fps=int(os.getenv('FPS',16));N=round(L*fps);begin=time.time()
 if not prev:proc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-vf','vflip','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-threads','3','-crf','13','-g',str(fps),'clips/'+k+'.mp4'],stdin=sp.PIPE)
 for i in range(prev or N):
  x=i/(N-1) if not prev else i/max(1,prev-1)
  interp=lambda a,b:np.array(a)*(1-x)+np.array(b)*x
  A=interp(a,c);B=interp(b,d);F=np.linalg.norm(A-B) if not fd else np.interp(x,[0,1],fd) if isinstance(fd,list) else fd;act=np.interp(x,[.22,.55,.88],[0,1,.97])*(extra[0] if extra else 0.)
  if k=="press" and (i==0 or i==int(1.95*fps) or prev):
   alt=Image.open("gauge"+str(int(i>0))+".png").convert("RGB");atlas.write(alt.tobytes(),viewport=(1536,1536,768,768));atlas.build_mipmaps()
  raw=frame(A,B,fo,F,ap,mood,x*L,act)
  if prev:Image.frombytes('RGB',size,raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save('clips/'+k+str(i)+'.jpg',quality=94)
  else:proc.stdin.write(raw)
 if not prev:
  proc.stdin.close()
  if proc.wait(): raise RuntimeError('ffmpeg failed for '+k)
 print(k,round((time.time()-begin)/(prev or N),4),flush=True)
if __name__=='__main__':
 from shots import shots
 last=None
 for k in sys.argv[2:]:
  s=shots[k]
  if last!=s[0] or k=="wait":load(s[0]);last=s[0]
  take(k,s,int(sys.argv[1]))
