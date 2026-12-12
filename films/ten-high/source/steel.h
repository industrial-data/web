// Mixed practical lighting for the interior of the dryer. Both the steel and
// the damp cake pick up the warm strip above the drum and the cool rim.
if(!grains.empty()){
  V L=norm(V{-.37f,.76f,.41f}), R=norm(V{.74f,.43f,-.5f});
  float top=max(0.f,dot(n,L)),rim=max(0.f,dot(n,R));
  float falloff=.32f+.68f*step(.43f,1.85f,pos.y);
  float nearDrum=1-step(2.03f,2.38f,abs(pos.x));
  V tint={.97f,.61f,.31f},edge={.34f,.65f,.91f};
  V base=co*(V{.11,.16,.22}+edge*(rim*.34f+.15f)+tint*top*.36f);
  if(m==1){
    // Wide amber lights and long narrow cool reflections in brushed stainless.
    float brush=noise(pos.x*32.f,(pos.y+pos.z*.36f)*456.f);
    float pits=noise((pos.x+pos.z*.3f)*420.f,(pos.y+.14f*pos.x)*351.f);
    float high=r.y+.069f*r.x-.058f*pos.x+.045f*(t-.5f)+.024f*(brush-.5f);
    float broad=step(.24f,.89f,high);
    float key=step(.52f,.68f,high)*(1-step(.72f,.91f,high));
    float bounce=step(.54f,.69f,-high)*(1-step(.73f,.80f,-high));
    float slit=1-step(.016f,.085f,abs(high-.16f));
    float lum=.61f+.26f*brush+.13f*t+.10f*pits;
    V refl=V{.026,.041,.061}+edge*(.23f+.29f*rim+.34f*broad+slit*.69f)*(.52f-.48f*r.x)
           +tint*(key*1.17f+.41f*broad+.28f*bounce)*(.65f+.35f*r.x)
           +V{.78,.91,1}*p16(max(0.f,dot(r,R)))*1.71f
           +V{1,.78,.45}*p16(max(0.f,dot(r,L)))*1.46f;
    base=lum*(.68f*base+refl*(.71f+.33f*fres));
    // Darken the recessed wall. The shaft and moving blades catch direct light.
    float interior=nearDrum*(1-step(-.66f,-.02f,pos.z))*(1-step(2.26f,2.55f,pos.y));
    base*=1-.72f*interior;
    if(a.r==5){
      base+=.045f*edge+(.21f*top+.067f)*tint;
      base*=.87f+.22f*brush+.071f*pits;
    }
  }
  return mix(base*falloff,V{.085f,.168f,.217f},.12f*step(1.7f,8,l));
}
