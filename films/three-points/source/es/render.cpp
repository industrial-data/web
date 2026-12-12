#include <simd/simd.h>
#include <dispatch/dispatch.h>
#include <cstdio>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <algorithm>
#include <cassert>
#include <fstream>
#include <chrono>
using namespace std;
using V=simd_float3;
using U=simd_float2;
using C=simd_float4;
using B=simd_uchar4;
using Mat=simd_float4x4;
inline V norm(V x){return simd_normalize(x);}
inline float dot(V x,V y){return simd_dot(x,y);}
inline V mix(V x,V y,float a){return x+(y-x)*a;}
inline float sat(float x){return clamp(x,0.f,1.f);}
inline float step(float a,float b,float x){float u=sat((x-a)/(b-a));return u*u*(3-2*u);}
inline float sq(float x){return x*x;}
inline float p4(float x){return sq(sq(x));}
inline float p8(float x){return sq(p4(x));}
inline float p16(float x){return sq(p8(x));}
inline V vec(const float* p){return V{p[0],p[1],p[2]};}
template<class T>vector<T> load(string fn){
 ifstream f(fn,ios::binary|ios::ate);assert(f.good());size_t sz=f.tellg();vector<T> v(sz/sizeof(T));assert(sz==v.size()*sizeof(T));f.seekg(0);f.read((char*)v.data(),sz);return v;
}
struct Vtx{float p[3],n[3],c[3],m,uv[2],r;};
struct Lamp{float p[3],size,c[3],m;};
struct Tri{int a,b,c;};
struct Vert{V pos,n;};
struct Pixel{float z,w1,w2;int index;};
struct Cam{V eye,right,up,dir;float fl,near;};
#ifdef PORTRAIT
constexpr int W=900,H=1600;
#else
constexpr int W=1536,H=648;
#endif
constexpr int SW=3072,N=W*H;
vector<Vtx> verts;vector<Lamp> lamps;vector<Tri> tris;vector<B> atlas;
vector<Vert> buf;vector<V> scr;vector<Pixel> im(N);vector<V> rgb(N),bloom(N);vector<float>shadow(SW*SW);
vector<B> out(N);
V piv[8];bool room,closeup;float dawn,tmv,ap,focus;Cam cam,lightCam;V sun;
inline V project(V a,const Cam&cam){
 V p=a-cam.eye;
 return V{dot(p,cam.right)*cam.fl,-dot(p,cam.up)*cam.fl,dot(p,cam.dir)};
}
inline V screen(V p){float q=1/p.z;return V{p.x*q+W*.5f-.5f,p.y*q+H*.5f-.5f,q};}
inline V light(V p){p=project(p,lightCam);return V{p.x+SW*.5f-.5f,p.y+SW*.5f-.5f,p.z};}
inline Cam look(V a,V b,float fl,float near=0){
 V d=norm(b-a),r=norm(simd_cross(d,V{0,1,0}));return {a,r,simd_cross(r,d),d,fl,near};
}
template<bool sh>inline void raster(V a,V b,V c,int index){
 constexpr int width=sh?SW:W,height=sh?SW:H;
 float x1=b.x-a.x,y1=b.y-a.y,x2=c.x-a.x,y2=c.y-a.y;
 float det=x1*y2-x2*y1;
 if((!sh&&det>=-0.00001f)||fabsf(det)<0.00001f)return;
 int x0=max(0,(int)ceilf(min(a.x,min(b.x,c.x)))),xe=min(width-1,(int)floorf(max(a.x,max(b.x,c.x))));
 int y0=max(0,(int)ceilf(min(a.y,min(b.y,c.y)))),ye=min(height-1,(int)floorf(max(a.y,max(b.y,c.y))));
 if(x0>xe||y0>ye)return;
 float inv=1/det;
 float dx1=y2*inv,dy1=-x2*inv,dx2=-y1*inv,dy2=x1*inv;
 for(int y=y0;y<=ye;++y){
  float start1=(x0-a.x)*dx1+(y-a.y)*dy1,start2=(x0-a.x)*dx2+(y-a.y)*dy2;
  for(int x=x0;x<=xe;++x){
   float u=start1+(x-x0)*dx1,v=start2+(x-x0)*dx2,w=1-u-v;
   if(min(w,min(u,v)) < -0.000002f)continue;
   float z=w*a.z+u*b.z+v*c.z;int ix=y*width+x;
   if(sh){shadow[ix]=min(shadow[ix],z);}
   else if(z>im[ix].z) im[ix]={z,u*b.z/z,v*c.z/z,index};
  }
 }
}
inline float shade(V pos){
 V s=light(pos);int x=(int)s.x,y=(int)s.y;if(x<1||x>=SW-2||y<1||y>=SW-2)return 1;
 float* p=&shadow[y*SW+x];float z=s.z-(closeup?.0154f:.099f),u=s.x-x,v=s.y-y;
 return (1-v)*((1-u)*(p[0]>=z)+u*(p[1]>=z))+v*((1-u)*(p[SW]>=z)+u*(p[SW+1]>=z));
}
inline float randf(unsigned n){n^=n>>16;n*=0x7feb352du;n^=n>>15;n*=0x846ca68bu;n^=n>>16;return (n&0xffff)*.000015259f;}
inline float noise(float x,float y){
 int a=floorf(x),b=floorf(y);float u=x-a,v=y-b;
 unsigned h=((unsigned)a+2311u*(unsigned)b);
 return (1-v)*((1-u)*randf(h)+u*randf(h+1))+v*((1-u)*randf(h+2311)+u*randf(h+2312));
}
inline V tex(float x,float y){
 int a=clamp(int(x),0,3070),b=clamp(int(y),0,3070);float u=x-a,v=y-b;
 B*p=&atlas[b*3072+a];
 auto color=[](B p){return __builtin_convertvector(p.xyz,V)*(1.f/255.f);};
 return mix(mix(color(p[0]),color(p[1]),u),mix(color(p[3072]),color(p[3073]),u),v);
}
inline V skycolor(int i){
 V d=norm(cam.dir+((i%W+.5f-W*.5f)*cam.right-(i/W+.5f-H*.5f)*cam.up)/cam.fl);
 float h=sat(d.y*1.8f),a=max(0.f,dot(d,sun)),g=p8(a)*p4(a)*sq(a)*a;
 V sky=mix(V{.14,.308,.426},V{.016,.052,.11},powf(h,.61f))+V{.22,.38,.55}*g;
 V ds=mix(V{.948,.561,.272},V{.098,.242,.4},powf(h,.78f))+V{1,.81,.49}*(g*.62f+1.9f*step(.99967f,.99987f,a));
 U p=d.xz*(8.192f/(fabsf(d.y)+.08f))+tmv*.2304f;
 float t=noise(p.x,p.y)*.5f+noise(p.x*2,p.y*2)*.3f+noise(p.x*5,p.y*5)*.2f;
 return mix(sky,ds,dawn)*(.8f+.34f*t);
}
inline V phong(int i){
 Pixel s=im[i];if(!s.z)return skycolor(i);
 Tri f=tris[s.index];const Vtx &a=verts[f.a],&b=verts[f.b],&c=verts[f.c];
 float v=s.w1,w=s.w2,u=1-v-w;int m=a.m;
 if(m>=10){
  float x=(a.uv[0]*u+b.uv[0]*v+c.uv[0]*w),y=(a.uv[1]*u+b.uv[1]*v+c.uv[1]*w);
  return tex(((m-10)%4+sat(x))*768-.5f,((m-10)/4+1-sat(y))*768-.5f)*(m==18||m==19?.65f:1.04f);
 }
 V pos=buf[f.a].pos*u+buf[f.b].pos*v+buf[f.c].pos*w;
 V co=vec(a.c);if(m==2||m==3)return co*(m==3?1.4f+sinf(tmv*4+pos.x):1.55f);
 V n=norm(buf[f.a].n*u+buf[f.b].n*v+buf[f.c].n*w);
 V d=cam.eye-pos;float l=simd_length(d);V eye=d/l;float dp=dot(n,eye);
 V r=n*(2*dp)-eye;float fres=sat(1-dp);fres=fres*fres*fres;
 float nd=max(0.f,dot(n,sun)),sh=shade(pos);
 float t=noise((pos.x+pos.y)*(closeup?202.24f:43.52f),(pos.z+pos.y)*(closeup?202.24f:43.52f));
 V amb=mix(V{.16,.29,.45},V{.37,.45,.56},dawn)*(.74f+n.y*.35f);
 V key=mix(V{.44,.67,.87},V{1,.645,.33},dawn);
 V amber={1,.462,.155},sky={.37,.77,1},env;
 if(room){amb=V{.118,.23,.33}*(.88f+.21f*n.y);key=V{1,.615,.26};env=(V{.2,.72,1}*max(0.f,-n.z)*1.13f+V{.87,.41,.135}*max(0.f,n.x)*.6f)*(.81f+.12f*sinf(2*tmv));}
 else if(closeup){env=amber*max(0.f,dot(n,norm(V{.46,.22,-.67})))*1.35f+sky*max(0.f,n.z)*.37f;}
 else{float stripe=p4(max(0.f,sinf(pos.y*.965f+2.01f)))*.88f+.12f;env=amber*((step(.525f,1,dot(n,norm(V{.58,.42,.68})))*.98f+.2f*max(0.f,-n.y))*stripe)+sky*max(0.f,-n.x*.36f);}
 V diffuse=amb+env+key*sh*nd*.98f;
 V refl=mix(V{.07,.12,.17},sky*.5f,step(-.23f,.7f,r.y))+amber*p8(r.x)*p4(r.x)+sky*p16(r.z)*.48f;
 float q=max(0.f,dot(r,sun));refl+=key*sq(p16(q))*p16(q)*p8(q)*p4(q)*q*sh*1.48f;
 V lit=diffuse*co*(m==1?.4f:1.f)+refl*((m==1?.64f:.04f)+fres*.33f);
 if(m==4){lit*=.56f;lit+=(pos.x<0?amber:sky)*((t*.43f+.08f)*p16(.5f+.5f*cosf((pos.x+.35f*t)*.94f)));}
 lit*=.91f+.135f*t;
 float haze=1-expf(-l*(room?.019f:closeup?.024f:.0087f));
 V fog=mix(V{.105,.235,.337},V{.492,.414,.36},dawn);
 float h=max(0.f,dot(-eye,sun));fog+=(.15f+dawn*.71f)*V{1,.6,.33}*(p8(h)*p4(h)*sq(h));
 return mix(lit,fog,haze);
}
inline void glow(){
 fill(bloom.begin(),bloom.end(),V{});
 for(auto &l:lamps){
  V a=project(vec(l.p),cam);if(a.z<cam.near)continue;V p=screen(a);
  float r=clamp(7+cam.fl*6.6f*l.size/a.z,6.f,260.f);
  if(p.x<0||p.x>W||p.y<0||p.y>H)continue;
  V co=vec(l.c);co=co*co*(l.m==3?.6f+.41f*sinf(4*tmv+l.p[0]):1.f);
  for(int y=max(0,int(p.y-r));y<min(H,int(p.y+r+1));y++)
   for(int x=max(0,int(p.x-r));x<min(W,int(p.x+r+1));x++){
    int i=y*W+x;if(im[i].z*(a.z*.983f-.1f)>1)continue;
    float dx=fabsf(x-p.x)/r,dy=fabsf(y-p.y)/r;
    bloom[i]+=co*(.82f*(expf(-6*sqrtf(dx*dx+dy*dy))+.34f*expf(-55*dy-dx*3.2f)));
   }
 }
}
inline void post(int i){
 V c=rgb[i];float z=im[i].z;
 float rnd=randf(i+unsigned(tmv*12739));int x=i%W,y=i/W;
 if(z>0){
  float blur=min(11.f,fabsf(1-focus*z)*ap);V sm=c;float occ=0;
  float cs=cosf(rnd),sn=sinf(rnd);
  for(int j=0;j<8;j++){
   float h=2+j*1.42f;
   int t=clamp(y+int(roundf(sn*h)),0,H-1)*W+clamp(x+int(roundf(cs*h)),0,W-1);
   float diff=(im[t].z-z)/z;occ+=step(.003,.06,diff)*(1-step(.09,.55,diff));
   if(blur>.32f){float q=(.42f+.08f*j)*blur;float xx=clamp(x+cs*q,0.f,W-1.001f),yy=clamp(y+sn*q,0.f,H-1.001f);V*a=&rgb[int(yy)*W+int(xx)];float u=xx-int(xx);sm+=mix(mix(a[0],a[1],u),mix(a[W],a[W+1],u),yy-int(yy));}
   float cc=-.737369f*cs-.67549f*sn;sn=.67549f*cs-.737369f*sn;cs=cc;
  }
  if(blur>.32f)c=mix(c,sm*(1.f/9),step(.04,1.3,blur));c*=1-occ*.073f;
 }
 c=simd_max(c+bloom[i]-.027f,V{});c=1.36f*c/(.84f+.53f*c);
 c=1.115f*c-.115f*dot(c,V{.22,.69,.09});
 c*=1-.184f*(sq((2.f*x/W-1)*.89f)+sq(2.f*y/H-1));
 c+=(rnd-.5f)*.026f;
 out[i]=__builtin_convertvector(simd_clamp((C{c.x,c.y,c.z,1})*255+.5f,0.f,255.f),B);
}
void prepare(string name,string texture){
 verts=load<Vtx>(name+".vert");tris=load<Tri>(name+".idx");lamps=load<Lamp>(name+".lamps");atlas=load<B>(texture+".raw");
 auto p=load<float>(name+".piv");for(int i=0;i<8;i++)piv[i]=vec(&p[3*i]);
 buf.resize(verts.size());scr.resize(verts.size());
 room=(name=="room"||name=="result");closeup=name!="yard";
 sun=norm(room?V{-.8,.6,-.52}:V{.56,.54f-.446f*dawn,-.8});
 V target=closeup?V{0,1,0}:V{0,14,0};lightCam=look(target+100*sun,target,SW/(closeup?14.f:92.f));
 fill(shadow.begin(),shadow.end(),1e5f);
 for(int i=0;i<verts.size();i++)scr[i]=light(vec(verts[i].p));
 for(auto j:tris)raster<true>(scr[j.a],scr[j.b],scr[j.c],0);
}
struct Clip {V p;V bary;};
void clipped(int k){
 Tri t=tris[k];int ix[3]={t.a,t.b,t.c};
 Clip a[3],q[5];int n=0;for(int j=0;j<3;j++){V e={};e[j]=1;a[j]={project(buf[ix[j]].pos,cam),e};}
 for(int j=0;j<3;j++){
  Clip l=a[j],r=a[(j+1)%3];if(l.p.z>=cam.near)q[n++]=l;
  if((l.p.z>=cam.near)!=(r.p.z>=cam.near)){
   float s=(cam.near-l.p.z)/(r.p.z-l.p.z);q[n++]={mix(l.p,r.p,s),mix(l.bary,r.bary,s)};
  }
 }
 for(int j=1;j<n-1;j++){
  int count=buf.size();for(int idx:{0,j,j+1}){
   V b=q[idx].bary;buf.push_back({buf[t.a].pos*b.x+buf[t.b].pos*b.y+buf[t.c].pos*b.z,buf[t.a].n*b.x+buf[t.b].n*b.y+buf[t.c].n*b.z});
   Vtx v=verts[t.a];for(int d=0;d<2;d++)v.uv[d]=verts[t.a].uv[d]*b.x+verts[t.b].uv[d]*b.y+verts[t.c].uv[d]*b.z;verts.push_back(v);
  }
  int id=tris.size();tris.push_back({count,count+1,count+2});raster<false>(screen(q[0].p),screen(q[j].p),screen(q[j+1].p),id);
 }
}
void frame(float* p){
 cam=look(vec(p),vec(p+3),H*.5f/tanf(p[6]*float(M_PI)/360),closeup?.026f:.31f);focus=p[7];ap=p[8];tmv=p[9];float act=p[10];
 float angle[8]={0,.082f*sinf(tmv*1.8f)+act*.53f,.061f*sinf(tmv*2.15f)-act*.4f,.16f*tmv,tmv*3};
 U trig[8];for(int i=0;i<8;i++)trig[i]={cosf(angle[i]),sinf(angle[i])};
 int nv=verts.size(),nt=tris.size();memset(im.data(),0,sizeof(Pixel)*N);
 for(int i=0;i<nv;i++){
  Vtx&v=verts[i];V pos=vec(v.p),n=vec(v.n);int r=v.r;
  if(r){auto rot=[&](V a){float cs=trig[r].x,sn=trig[r].y;return V{a.x*cs+a.z*sn,a.y,a.z*cs-a.x*sn};};pos=rot(pos-piv[r])+piv[r];n=rot(n);}
  buf[i]={pos,n};V a=project(pos,cam);scr[i]=a.z<cam.near?V{0,0,-1}:screen(a);
 }
 for(int k=0;k<nt;k++){
  auto tr=tris[k];V a=scr[tr.a],b=scr[tr.b],c=scr[tr.c];
  if(a.z<0||b.z<0||c.z<0){if(a.z>0||b.z>0||c.z>0)clipped(k);continue;}
  if(max(a.x,max(b.x,c.x))<0||min(a.x,min(b.x,c.x))>=W||max(a.y,max(b.y,c.y))<0||min(a.y,min(b.y,c.y))>=H)continue;
  raster<false>(a,b,c,k);
 }
 dispatch_apply(H/8,DISPATCH_APPLY_AUTO,^(size_t k){for(int i=k*8*W;i<(k+1)*8*W;i++)rgb[i]=phong(i);});
 glow();
 dispatch_apply(H/8,DISPATCH_APPLY_AUTO,^(size_t k){for(int i=k*8*W;i<(k+1)*8*W;i++)post(i);});
 buf.resize(nv);verts.resize(nv);tris.resize(nt);
}
int main(int argc,char**argv){
 auto start=chrono::steady_clock::now();dawn=atof(argv[3]);prepare(argv[1],argv[2]);float p[11];int i=0;
 while(fread(p,sizeof(float),11,stdin)==11){
  if(i==46 && string(argv[2])=="gauge0")atlas=load<B>("gauge1.raw");
  frame(p);if(fwrite(out.data(),4,N,stdout)!=N) return 1;i++;}
 fprintf(stderr,"%d frames, %.3f s\n",i,chrono::duration<double>(chrono::steady_clock::now()-start).count());
}
