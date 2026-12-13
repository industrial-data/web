// Per-frame sparse map. Each run stores its start, length and the atlas
// coordinates (4 fractional bits) of visible screen pixels in scan order.
vector<uint32_t> words(1);
int last=-2;
size_t count=0;
for(int i=0;i<N;i++){
 const Pixel &s=im[i];
 if(!s.z) continue;
 Tri f=tris[s.index];
 const Vtx &a=verts[f.a],&b=verts[f.b],&c=verts[f.c];
 int m=a.m;
 if(m<10) continue;
 float v=s.w1,w=s.w2,u=1-v-w;
 float x=sat(a.uv[0]*u+b.uv[0]*v+c.uv[0]*w);
 float y=sat(a.uv[1]*u+b.uv[1]*v+c.uv[1]*w);
 auto coord=[](float t){return uint32_t(clamp(t*768-.5f,0.f,3070.f)*16+.5f);};
 if(last+1!=i){
   words.push_back(i);
   count=words.size();
   words.push_back(0);
 }
 last=i;
 ++words[count];
 words.push_back(coord((m-10)%4+x) | (coord((m-10)/4+1-y)<<16));
}
words[0]=words.size()-1;
if(fwrite(words.data(),sizeof(uint32_t),words.size(),stdout)!=words.size())abort();
