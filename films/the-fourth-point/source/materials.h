// The passenger ferry crosses the specular path of the setting sun.
if(m==7){
 float a=noise(pos.x*.6f+tmv*.46f,pos.z*3.1f+tmv*.7f);
 float b=noise(pos.x*1.6f-tmv*.4f,pos.z*7.9f-tmv*.53f);
 float c=noise(pos.x*.2f+tmv*.13f,pos.z*.8f);
 float sparkle=(a*.54f+b*.28f+c*.18f)-.5f;
 V mirror=norm(r+V{sparkle*.38f,sparkle*.62f,0});
 float q=max(0.f,dot(mirror,sun));
 float flare=p16(q)*p16(q);
 V water=mix(V{.018,.085,.139},V{.35,.26,.23},sat(.5f+sparkle*1.89f));
 return water+V{.87,.36,.13}*flare*(.41f+1.6f*step(.095,.27,sparkle))+V{1,.79,.43}*step(.998f,.9998f,q)*1.8f;
}
if(m==8 || m==9){
 V hue=m==8?V{.94,.52,.11}:V{.84,.29,.03};
 float stripe=p16(max(0.f,cosf(9.4f*r.x+.1f)));
 float gleam=p16(max(0.f,dot(r,norm(V{.4,.74,.5}))));
 return hue*(.18f+.36f*nd+.2f*n.y+.37f*fres+.33f*stripe)+V{1,.83,.5}*(gleam+stripe*.3f)+V{.032,.04,.063};
}
