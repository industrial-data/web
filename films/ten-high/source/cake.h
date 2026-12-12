// Alternate full-size clumps and variable-radius capillary necks in the steel depth buffer.
// Local depth differences give the soft contact shadows inside the granular material.
vector<C> grains;
vector<int> bonds;
static unsigned char mask[N];
inline void flecks(C g,int j,float factor=1){
 V point=g.xyz;
 if(point.z>.535f+g.w)return;
 factor*=1-step(.535f-g.w,.535f+g.w,point.z);
 if(factor<.002f)return;
 V pp=project(point,cam);
 if(pp.z<.15f)return;
 V px=screen(pp);
 float radius=g.w*cam.fl*px.z*factor;
 float xrad=radius*(.89f+.3f*randf(j+120));
 float yrad=radius*(.83f+.29f*randf(j+3));
 if(px.x+xrad<0||px.x-xrad>=W||px.y+yrad<0||px.y-yrad>=H)return;
 float lit=.68f+.22f*randf(1342+j);
 // Stagger the shadows from the shaft, bridge supports and moving paddles.
 float dx=point.x+.33f*(2.2f-point.y);
 float bay=.78f-.22f*cosf(4.5f*dx);
 float shade=.56f+.44f*step(-.4f,.33f,point.z);
 lit*=bay*shade;
 float surface=step(.73f,1.52f,point.y);
 V color=mix(V{.19,.145,.105},V{.96,.734,.493},surface);
 V rim=V{.145,.248,.353}*(1-step(-.64f,.38f,point.z));
 int x0=max(0,int(px.x-xrad)),x1=min(W-1,int(px.x+xrad));
 // Keep noise coordinates in material space as the camera travels.
 for(int y=max(0,int(px.y-yrad));y<=min(H-1,int(px.y+yrad));y++){
   float ny=(px.y-y)/yrad;
   for(int x=x0;x<=x1;x++){
     int i=y*W+x;
     float nx=(x-px.x)/xrad,d=1-nx*nx-ny*ny;
     if(d<=0)continue;
     float seedA=nx*2.35f+j%31,seedB=ny*2.68f+j%53;
     float lump=noise(seedA,seedB)-.5f;
     float chip=noise(seedA*3.1f,seedB*3.1f)-.5f;
     d+=.76f*lump+.33f*chip-.3f;
     if(d<=0)continue;
     float nz=sqrtf(d);
     float seedX=nx*9.5f+j%72,seedY=ny*9.3f+j%83;
     float f=noise(seedX,seedY)-.5f;
     float z=1.f/(pp.z-g.w*(.59f*nz+.44f*f+.36f*chip));
     if(z<im[i].z)continue;
     im[i].z=z;mask[i]=1;
     float fleck=noise(3.2f*seedX,3.8f*seedY)-.5f;
     float l=.76f+.29f*ny+.25f*nz-.18f*nx+.41f*f+.45f*fleck+.36f*chip+.27f*lump;
     float glint=step(.41,.78,chip+fleck)*(.19f+.32f*nz)*(.51f+.49f*ny);
     glint+=.39f*step(.61f,.915f,lump-f)*step(.02f,.77f,ny-nx)*surface;
     rgb[i]=lit*color*l+V{.027,.049,.075}+rim*max(.07f,.45f+ny+.24f*chip)+V{1,.94,.81}*glint;
   }
 }
}
void drawCake(){
 if(grains.empty())return;
 memset(mask,0,N);
 const int n=10500, start=n*clamp(int(round(tmv*24)),0,215);
 assert(grains.size()==216*n && bonds.size()==grains.size());
 for(int j=0;j<n;j++){
   C g=grains[start+j];
   flecks(g,j,1.46f);
   int k=bonds[start+j];
   if(k<0)continue;
   C b=grains[start+k];
   float stretch=simd_length(b.xyz-g.xyz)/(g.w+b.w);
   if(stretch<1.035f||stretch>1.95f)continue;
   float r=min(g.w,b.w)*.53f/(stretch*stretch);
   int steps=clamp(int((g.w+b.w)*(stretch-.87f)/r*2)+2,4,36);
   for(int s=1;s<steps;s++){
     float u=float(s)/steps, f=(g.w+(u-.5f)*(g.w+b.w)*(stretch-.8f))/((g.w+b.w)*stretch);
     C q=g+(b-g)*f;
     q.y-=.003f*(1-sq(2*u-1));q.w=r*(1+1.5f*sq(2*u-1));
     flecks(q,j,1.3f);
   }
 }
 dispatch_apply(H/8,DISPATCH_APPLY_AUTO,^(size_t row){
   for(int i=row*8*W;i<(row+1)*8*W;i++){
     if(!mask[i] && (im[i].z==0||verts[tris[im[i].index].a].r!=5))continue;
     float ao=0,z=im[i].z;
     for(int s: {3,8,16,31})for(int off:{-W-1,-W+1,1,-1,-W,W}){
       int b=clamp(i+s*off,0,N-1);
       float diff=(im[b].z-z)/(z*z);
       ao+=step(.002f,.021f,diff)*(1-step(.12f,.4f,diff));
     }
     rgb[i]*=max(.36f,1-.037f*ao);
   }
 });
}
