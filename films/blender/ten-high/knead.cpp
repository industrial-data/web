// Illustrative viscoelastic wet cake. SI, source axes (X, height, forward).
// Start from the original settled population. Keep the 144 Hz integration clock.
// Persistent, yielding neighbour springs and viscous velocity exchange follow
// Clavet, Beaudoin and Poulin (SCA 2005). Contacts use the actual swept profile.
#include <simd/simd.h>
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <array>
using namespace std;
using P=simd_float3;
struct Section{float r,a,lo,hi;};
#include "section.h"
constexpr float dt=1.f/144, omega=-2*M_PI*rpm/60;
constexpr int countP=10500, nx=39, ny=19, nz=19, NB=6;
struct Spring{int id;float L;};
struct Parcel{
    P p,prev,vel;
    float r,m,tack;
    int next,n;
    Spring bond[NB];
};
Parcel a[countP];
int cells[nx*ny*nz];
float co[9],si[9];
long formed=0,broken=0,stretch=0,relaxed=0;
float peak=0;
inline float length3(P p){return sqrtf(simd_dot(p,p));}
inline int cell(P p){
    return clamp(int((p.x+2.25f)/.118f),1,nx-2)+nx*(clamp(int((p.y+1.08f)/.118f),1,ny-2)+ny*clamp(int((p.z+1.08f)/.118f),1,nz-2));
}
inline void contact(Parcel& g,P n,float d,P travel={},bool rotor=false){
    float depth=g.r-d;
    if(depth>0){
        P v=g.p-g.prev-travel;
        P slip=v-n*simd_dot(v,n);
        g.p+=n*depth-slip*min(.49f,.52f*depth/(length3(slip)+1.e-6f));
    }else if(rotor && depth>-.013f){
        // A damp layer clings briefly to a receding paddle. Larger peel
        // distances break the contact. No point is rigidly attached to the shaft.
        float gain=(1+depth/.013f)*g.tack;
        g.p+=(travel-g.p+g.prev)*(.105f*gain)-n*min(.00023f,-depth*.10f)*gain;
    }
}
inline void bounds(Parcel& g){
    P p=g.p;
    float rad=sqrtf(p.y*p.y+p.z*p.z);
    P radial={0,p.y/rad,p.z/rad},tangent={0,radial.z,-radial.y};
    P motion=tangent*(-omega*dt*rad);
    int j=clamp(int(roundf(p.x/pitch))+4,0,8);
    float dx=p.x-(j-4)*pitch;
    contact(g,radial,rad-(fabsf(dx)<.145f?hub:shaft),motion,true);
    if(rad>.164f){
        int l=j,u=j;
        if(dx<-.168f && l>0)--l;
        if(dx>.168f && u<8)++u;
        for(int k=l;k<=u;k++){
            float x=p.x-(k-4)*pitch;
            float dot=p.y*co[k]+p.z*si[k];
            float cross=(p.y*si[k]-p.z*co[k])*copysignf(1,dot);
            if(fabsf(cross)>.382f*rad+.198f)continue;
            float skew=k<4?rake:-rake;
            float phi=atan2f(cross,fabsf(dot))-x*skew;
            // Keep the tip clearance open. None of the source parcels has a
            // diameter small enough to pass underneath the scraper land.
            int t=1;
            while(t+1<int(size(shape)) && shape[t].r<rad)++t;
            auto b=shape[t-1],e=shape[t];
            float s=1/(e.r-b.r),h=clamp(rad-b.r,0.f,e.r-b.r);
            float dw=(e.a-b.a)*s;
            float d=fabsf(x)-b.a-h*dw;
            if(d>g.r+.019f)continue;
            P n=P{copysignf(1.f,x),0,0}-radial*dw;
            float z=1/length3(n);
            n*=z;d*=z;
            for(int dir:{-1,1}){
                float w=dir>0?b.hi:b.lo, slope=((dir>0?e.hi:e.lo)-w)*s;
                float gap=dir*(rad*phi-w-h*slope);
                if(gap<0&&d>0)continue;
                P normal=dir*(tangent+P{-rad*skew,0,0}+radial*(phi-slope));
                float inv=1/length3(normal);
                if(gap*inv>d){d=gap*inv;n=normal*inv;}
            }
            contact(g,n,d,motion,true);
        }
    }
    p=g.p;
    contact(g,P{copysignf(1.f,-p.x),0,0},2.031f-fabsf(p.x));
    P wall=P{0,g.p.y,g.p.z};float d=length3(wall);
    contact(g,-wall/d,liner-d);
}
inline void link(Parcel &g,Parcel &b,int j,float d){
    if(g.n>=NB)return;
    for(int k=0;k<g.n;k++)if(g.bond[k].id==j)return;
    g.bond[g.n++]={j,d};
    ++formed;
}
void step(float time){
    for(int j=0;j<9;j++){float phi=j*M_PI/3+time*omega;co[j]=cosf(phi);si[j]=sinf(phi);}
    fill_n(cells,nx*ny*nz,-1);
    for(int i=0;i<countP;i++){
        auto &g=a[i];
        g.vel=(g.p-g.prev)*.9975f;
        g.prev=g.p;
        int idx=cell(g.p);g.next=cells[idx];cells[idx]=i;
    }
    for(int i=0;i<countP;i++){
        auto &g=a[i];
        for(int k=0;k<g.n;){
            auto &spring=g.bond[k];
            auto &b=a[spring.id];
            P u=b.p-g.p;
            float d=length3(u),r=b.r+g.r;
            float tack=.5f*(b.tack+g.tack);
            float tenacity=clamp((tack-.864f)*9.f,0.f,1.f);
            if(d>r*(1.49f+.48f*tack+.86f*tenacity)||d>spring.L*(1.72f+.47f*tenacity)){
                spring=g.bond[--g.n];++broken;continue;
            }
            ++k;
            // Stored strain produces recoil. Relaxation and post-yield flow
            // change the stress-free length on separate time scales.
            float eps=d-spring.L;
            float excess=max(0.f,fabsf(eps)-.12f*spring.L);
            float creep=dt*(3.2f*eps+copysignf(8.f*excess,eps));
            spring.L=clamp(spring.L+creep,r*.988f,r*(1.47f+.25f*tenacity));
            float w=b.m/(b.m+g.m);
            P normal=u/max(1.e-7f,d);
            P rel=b.vel-g.vel;
            float extension=d-spring.L;
            float tension=clamp(extension*(.059f+.047f*tack),-.0011f,.00048f);
            P impulse=normal*(tension+.18f*simd_dot(rel,normal))+.065f*rel;
            g.vel+=w*impulse;
            b.vel-=(1-w)*impulse;
            if(eps>.18f*r)++stretch;
            if(excess>0)++relaxed;
            peak=max(peak,d/r);
        }
    }
    for(auto &g:a){
        g.p+=g.vel*min(1.f,.029f/(length3(g.vel)+.000001f))+P{0,-9.81f*dt*dt,0};
        bounds(g);
    }
    for(int pass=0;pass<3;pass++)for(int i=0;i<countP;i++){
        auto &g=a[i];int idx=cell(g.prev);
        for(int z=-1;z<=1;z++)for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
            for(int j=cells[idx+x+nx*(y+ny*z)];j>i;j=a[j].next){
                auto &b=a[j];
                P q=g.p-b.p;
                float r=g.r+b.r,d2=simd_dot(q,q);
                if(d2>=r*r*1.12f||d2<1.e-12f)continue;
                float d=sqrtf(d2);
                if(pass==1&&time>-1.73f)link(g,b,j,max(r,d));
                if(d>=r)continue;
                P n=q/d;float w=b.m/(b.m+g.m);
                P v=(g.p-g.prev)-(b.p-b.prev);
                P slip=v-n*simd_dot(n,v);
                P fix=n*(.862f*(r-d))-slip*min(.242f,.30f*(r-d)/(length3(slip)+1.e-6f));
                g.p+=w*fix;b.p-=(1-w)*fix;
            }
        }
        bounds(g);
    }
}
int main(){
    FILE* seed=fopen("cohesive.bin","rb");
    FILE* ties=fopen("ties.bin","wb");
    if(!seed||!ties)return 2;
    float src[4];int id=0;
    for(auto &g:a){
        if(fread(src,4,4,seed)!=4)return 3;
        // Start from the existing population, allow two seconds of settling
        // with the replacement rotor before exporting state zero.
        g.p=g.prev=P{src[0],src[1]-axis,src[2]};
        g.r=src[3];g.m=g.r*g.r*g.r;
        g.tack=.53f+.47f*((id++*2719)%10501)/10501.f;
    }
    fclose(seed);
    for(int frame=-48;frame<348;++frame){
        for(int stepID=0;stepID<6;stepID++)step((frame+(stepID-5)/6.f)/24.f);
        if(frame<0)continue;
        int links=0,lifted=0;
        for(auto &g:a){
            if(!isfinite(g.p.x+g.p.y+g.p.z)||fabs(g.p.x)>2.04f||length3(P{0,g.p.y,g.p.z})>.857f)return 4;
            if(g.p.y>.24f)++lifted;
            links+=g.n;
            float out[]={g.p.x,g.p.y+axis,g.p.z,g.r};
            fwrite(out,4,4,stdout);
            for(int k=0;k<g.n;k++){
                auto &joint=g.bond[k];
                auto &b=a[joint.id];
                float dist=length3(b.p-g.p);
                if(dist<1.36f*(g.r+b.r)||dist<joint.L*1.08f)continue;
                int link[] = {frame,int(&g-a),joint.id};
                fwrite(link,4,3,ties);
            }
        }
        if(frame%16==0||frame==347)fprintf(stderr,"frame %d, links %d, lifted %d, formed %ld, ruptured %ld, extended %ld, yielded %ld, peak %.3f\n",frame,links,lifted,formed,broken,stretch,relaxed,peak);
    }
    fclose(ties);
}
