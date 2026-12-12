// Animate all five people and the mechanical rigs in world coordinates at 24 Hz.
const T=require('three'),fs=require('fs')
const shots=require('../work/takes.json')
const actors={10:'E',20:'T',30:'A',40:'M',50:'L'},rad=Math.PI/180
const azimuth={records:{20:.88,50:-.91},office:{40:Math.PI+.72},
  crew:{10:Math.PI-.29,50:Math.PI+.35,30:Math.PI-.04,20:Math.PI-.61},
  quay:{20:Math.PI-.39,30:Math.PI+.38}}
const offset=(x,y,z)=>new T.Matrix4().makeTranslation(x,y,z)
function joint(pivot,rx,ry,rz,az=0){
  const [x,y,z]=pivot
  return offset(x,y,z).multiply(new T.Matrix4().makeRotationY(az))
    .multiply(new T.Matrix4().makeRotationFromEuler(new T.Euler(rx,ry,rz,'YXZ')))
    .multiply(new T.Matrix4().makeRotationY(-az)).multiply(offset(-x,-y,-z))
}
const ease=T.MathUtils.smoothstep
for(const [name,{scene,frames,voices,start}] of Object.entries(shots)){
  const [,centers]=JSON.parse(fs.readFileSync('work/'+scene+'.json'))
  const piv=Object.fromEntries(centers.map(([id,...v])=>[id,v]))
  const all=new Float32Array(frames*64*16),q=parseInt(name)
  for(let f=0;f<frames;f++){
    const t=f/24,g=start+t,progress=f/frames
    const put=(id,m)=>m.toArray(all,(64*f+id)*16)
    for(const [id] of centers)put(id,new T.Matrix4())
    for(const [code,who] of Object.entries(actors)){
      let id=+code
      if(!piv[id])continue
      const az=azimuth[scene][id],voice=voices[who][f]
      const shift=ease(progress,.08,.36)-ease(progress,.72,1.01)
      let yaw=0,tilt=5
      if(scene==='records'){
        yaw=(id===20?1:-1)*(.18+.43*ease(g,3.8,5.5)-.28*ease(g,10.8,11.8)+.22*ease(g,12.3,13.4))
        tilt=3+31*(1-ease(g,3.5,5.2))+3*shift
      }else if(scene==='quay'){
        const turn=ease(g,338,340)-ease(g,348,349)+ease(g,355,356)-ease(g,360,362)
        yaw=(id===20?-1:1)*(.81*turn-.19)
        tilt=(id===20?1:-1)*(2+turn*5)+1.2*shift
      }else if(scene==='office'){
        yaw=-.14+.16*shift;tilt=3+5*Math.sin(g*1.17)
      }else{
        const glance=({20:-.47,30:q%3===0?.68:-.55,10:-.65,50:.59})[id]
        yaw=glance*(.19+.81*shift)
        if(name.endsWith('lead'))yaw=.46-.31*shift
        if(name.endsWith('maya'))yaw=-.48+.38*shift
        if(name.endsWith('decide'))yaw=.036+(q>60?.32:-.24)*ease(progress,.46,.74)
        if(name.endsWith('tom'))yaw=-.24*shift
        if(name.endsWith('senior'))yaw=-.17*shift
        if(name.endsWith('replace'))yaw=.14*shift
        tilt=7-8*shift
      }
      const breath=.0047*Math.sin(g*1.63+id*.43)
      const nod=voice*.021+.024*Math.sin(2.84*g+id)+.034*Math.cos(g*4.77)*shift
      const body=offset(0,breath,0).multiply(joint(piv[id+1],.005+.009*Math.cos(g*1.4+id),
        yaw*.12,.008*Math.sin(g*1.71+id*.47),az))
      const face=body.clone().multiply(joint(piv[id],tilt*rad+nod,yaw+.022*Math.sin(g*1.96+id),
        .028*Math.cos(g*2.15+id),az))
      put(id+1,body);put(id,face)
      put(id+5,face.clone().multiply(offset(0,-.0083*voice,0)))
      // Mouth corners lift gently after the call and on Tom's final close-up.
      put(id+7,offset(0,.002*ease(g,315,318)+.004*ease(g,346,349)+.002*ease(g,359,361),0))
      const beat=(g+id*.217)%(3.78+.007*id)-1.44
      const blink=1-ease(Math.abs(beat/(beat<0?.081:.129)),.05,1)
      put(id+6,face.clone().multiply(joint(piv[id+6],(-61+94*blink)*rad,0,0,az)))
    }
    if(scene==='scan'&&name.endsWith('files'))put(60,offset(0,0,.32*ease(t,1.86,3.54)))
    if(scene==='bench'&&start>300){
      const f=1-Math.pow(1-Math.min(t/.83,1),2)
      put(60,offset(-.135*(1-f)+.026*f,0,-.013*f).multiply(joint(piv[60],0,-.35*(1-f),0)))
    }
    if(scene==='hall')for(let j=60;j<63;j++)put(j,joint(piv[j],0,0,.57*Math.sin(g*1.73+j)+.046*Math.sin(g*13.2)))
    if(scene==='river'){
      const x=start<360?-4+3.1*t:start<380?4+t*2.73:-6+t*2.24
      put(60,offset(x,.076*Math.sin(.82*t),-34-x*.26).multiply(joint(piv[60],.014*Math.sin(t),0,.012*Math.cos(t))))
    }
    if(scene==='lab')for(let j=0;j<4;j++){
      const count=start<138?0:start<141?1:start<144?2:start<300?3:4
      put(60+j,offset(0,j<count?0:-4,0))
    }
  }
  fs.writeFileSync('work/'+name+'.motion',Buffer.from(all.buffer))
}
