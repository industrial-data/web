// Qualitative wet-cake visualization in SI units. Granules are coarse parcels, not a CFD model.
// Position constraints with friction. The full invisible cylinder confines the solids.
#include <simd/simd.h>
#include <vector>
#include <random>
#include <cstdio>
#include <cmath>
#include <algorithm>
using namespace std;
using P=simd_float3;
constexpr float dt=1.f/144, rpm=8.01f, omega=-2*M_PI*rpm/60;
constexpr int parcels=10500, nx=44,ny=21,nz=21;
struct Grain { P p,prev; float r, mass, tack; int next,bond=-1; };
vector<Grain> a(parcels);
int cell[nx*ny*nz];
float co[9],si[9];
inline void constrain(Grain& g,P normal,float distance,P surface={}){
 if(distance>=g.r)return;
 P slip=g.p-g.prev-surface;
 slip-=normal*simd_dot(slip,normal);
 float d=g.r-distance;
 g.p+=d*normal-slip*min(.41f,.42f*d/(simd_length(slip)+1e-6f));
}
inline void box(Grain& g,int j,float dir,P center,P half,float c,float s){
 const float cc=co[j]*dir,ss=si[j]*dir;
 P u={g.p.x-(j-4)*.442f, g.p.y*cc+g.p.z*ss,g.p.z*cc-g.p.y*ss};
 u-=center;
 P v={c*u.x-s*u.z,u.y,s*u.x+c*u.z};
 P r=v-simd_clamp(v,-half,half);
 float d=simd_length_squared(r);
 // A damp layer can briefly follow the steel before its contact releases.
 if(d>=g.r*g.r){
   if(g.tack>.4f && d<(g.r+.004f)*(g.r+.004f)){
     const P drift=g.p-g.prev-P{0,-g.p.z,g.p.y}*(omega*dt);
     g.p-=drift*.109f*g.tack;
   }
   return;
 }
 if(d<1e-12f){
   P h=half-simd_abs(v);
   int k=h.x<h.y&&h.x<h.z?0:h.y<h.z?1:2;
   r=P{};r[k]=copysignf(1,v[k]);d=-h[k];
 }else{d=sqrtf(d);r/=d;}
 float z=-s*r.x+c*r.z;
 constrain(g,P{c*r.x+s*r.z,cc*r.y-ss*z,ss*r.y+cc*z},d,P{0,-g.p.z,g.p.y}*(omega*dt));
}
inline void boundaries(Grain& g){
 P p=g.p;
 constrain(g,P{copysignf(1.f,-p.x),0,0},2.031f-fabsf(p.x));
 P radial={0,p.y,p.z};
 float d=simd_length(radial);
 P n=radial/max(d,.00001f);
 constrain(g,-n,.856f-d);
 int j=clamp(int(roundf(p.x/.442f))+4,0,8);
 constrain(g,n,d-(fabsf(p.x-(j-4)*.442f)<.11?.16f:.115f),P{0,-p.z,p.y}*(omega*dt));
 float dir=copysignf(1.f,p.y*co[j]+p.z*si[j]);
 if(fabsf(p.z*co[j]-p.y*si[j])>.212f)return;
 box(g,j,dir,P{0,.433,0},P{.057,.308,.039},1,0);
 if(d>.655f)box(g,j,dir,P{0,.746,0},P{.184,.034,.107},.975897f,j<4?.21823f:-.21823f);
}
inline int grid(P p){
 return clamp(int((p.x+2.18f)/.104f),1,nx-2)+nx*(clamp(int((p.y+1)/.104f),1,ny-2)+ny*clamp(int((p.z+1)/.104f),1,nz-2));
}
void step(float t){
 for(int i=0;i<9;i++){
   float b=omega*t+i*M_PI/3; co[i]=cosf(b);si[i]=sinf(b);
 }
 fill_n(cell,nx*ny*nz,-1);
 int ix=0;
 for(auto& g:a){
   P old=g.p,v=(old-g.prev)*.994f;
   g.p+=v*min(1.f,.029f/(simd_length(v)+.000001f))+P{0,-9.81f*dt*dt,0};
   g.prev=old;
   boundaries(g);
   int k=grid(g.p);
   g.next=cell[k];cell[k]=ix++;
 }
 for(int pass=0;pass<3;pass++)for(int i=0;i<parcels;i++){
   Grain &g=a[i];
   // One directed liquid bridge per parcel. Bonds remember contact even after
   // separation. Tensile force is limited, and the neck snaps at finite strain.
   if(g.bond>=0){
     Grain &b=a[g.bond];
     P u=b.p-g.p;
     float d=simd_length(u), r=g.r+b.r;
     if(d>r*(1.26f+.66f*g.tack)) g.bond=-1;
     else if(d>r){
       P force=u*(min(.16f*(d-r),.000085f+.00029f*g.tack)/d);
       float w=b.mass/(b.mass+g.mass);
       g.p+=w*force;b.p-=(1-w)*force;
     }
   }
   int k=grid(g.p);
   for(int z=-1;z<=1;z++)for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
     for(int j=cell[k+x+nx*(y+ny*z)];j>i;j=a[j].next){
       Grain& b=a[j];P sep=g.p-b.p;float d=simd_length_squared(sep),r=g.r+b.r;
       if(d>=r*r||d==0)continue;
       d=sqrtf(d);
       P n=sep/d,v=b.prev-g.prev;
       P tangential=v-n*simd_dot(n,v);
       P fix=n*(.448f*(r-d))-tangential*min(.17f,.26f*(r-d)/(simd_length(tangential)+1e-6f));
       float w=b.mass/(b.mass+g.mass);
       g.p+=2*w*fix;b.p-=2*(1-w)*fix;
       if(pass==1 && t>-1.55f){
         if(g.bond<0 && g.tack>.21f && b.bond!=i)g.bond=j;
         else if(b.bond<0 && b.tack>.21f && g.bond!=j)b.bond=i;
       }
     }
   }
   boundaries(g);
 }
}
int main(){
 FILE* links=fopen("bridges.bin","wb");
 mt19937 gen(524);
 uniform_real_distribution<float> rand(0,1);
 for(auto &g:a){
   do{g.p=P{4*(rand(gen)-.5f),1.08f*rand(gen)-.81f,1.63f*(rand(gen)-.5f)};}
   while(g.p.y*g.p.y+g.p.z*g.p.z>.65f);
   g.r=.014f+.036f*rand(gen); g.prev=g.p;
   g.mass=g.r*g.r*g.r; g.tack=rand(gen);
 }
 for(int f=-48;f<216;f++){
   for(int s=0;s<6;s++)step((f+(s-5)/6.f)/24.f);
   if(f<0)continue;
   for(auto &g:a){
     if(!isfinite(g.p.x)||simd_length(g.p.yz)>.86f||abs(g.p.x)>2.04f)return 1;
     float out[]={g.p.x,g.p.y+1.48f,g.p.z,g.r};
     fwrite(out,4,4,stdout);fwrite(&g.bond,4,1,links);
   }
 }
}
