// Bake each take's direction and performance with Three.js matrices.
// Numbers are joint IDs in scenes.cjs. Three.js Euler angles are in radians.
const T=require('three'),fs=require('fs')
const shots=require('../work/takes.json')
const actors={10:'E',20:'T',30:'A',40:'M'}
const radians=Math.PI/180
const pauses={
  arrival:{20:[1.36,5.72],30:[.68,4.4]},call:{40:[1.71]},rule:{20:[1.01]},
  steam:{10:[2.51]},induction:{30:[.65,3.98]},compare:{30:[.54]},stop:{30:[.55]},
  curves:{30:[1.43]},dad:{30:[.61]},listen:{20:[.71]},wetter:{30:[1.45]},
  symptom:{20:[.73]},weight:{10:[1.13]},causes:{30:[1.76]},checkfeed:{10:[1.27]},
  tell:{40:[1.79]},order:{30:[.59,3.92],20:[1.3,4.08]},promise:{20:[3.92,7.61],30:[.59,6.94]}
}
const tracks={
  // time within the shot, then pan and tilt relative to the body
  arrival:{20:[[0,-10,21],[1,-10,21],[2,11,7],[5.3,11,7],[6.5,15,12]],30:[[0,15,8],[.9,-12,-6],[5,-12,-6],[6.2,-6,-12]]},
  call:{40:[[0,1,7],[1.2,3,4],[2.5,-5,9],[4.2,-14,6]]},
  rule:{20:[[0,12,8],[1,24,2],[3,31,-1],[3.75,28,2]],30:[[0,0,6],[1.1,-43,-8]]},
  steam:{10:[[0,-5,6],[.86,-31,-2],[2.4,-30,-2],[3.9,-1,6]]},
  induction:{30:[[0,-7,11],[1,-48,-6],[2,-48,-6],[2.35,-48,1],[2.67,-48,-7],[4.31,-34,-2]],20:[[0,42,6],[2,45,5]]},
  compare:{30:[[0,-1,3],[.95,39,-4],[2.5,37,-3],[3.2,34,-2]]},
  stop:{30:[[0,11,9],[1,-32,-3],[3, -44,-6]]},
  joke:{10:[[0,-14,0],[.65,-40,-3],[4,-34,-2],[5.7,-9,4]],20:[[0,2,4],[1.47,44,2],[4,43,4],[5.73,37,8]],30:[[0,8,6],[1.4,32,1],[2.5,-43,-6],[5,-42,-6],[5.6,-40,-13]]},
  curves:{30:[[0,32,-1],[.75,20,1],[1.6,1,7],[3.6,4,9]]},
  speed:{20:[[0,5,8],[1.6,5,6],[2.6,34,-2],[4.25,32,-1]],30:[[0,1,10],[2,-29,-6],[3.8,-49,-8]]},
  dad:{30:[[0,-13,8],[.53,-17,9],[1.13,-48,-9],[2.6,-48,-9]],20:[[0,31,-2],[1.57,32,-2],[2.35,55,7]]},
  listen:{20:[[0,55,7],[.58,58,8],[.91,58,13],[1.38,58,6]],30:[[0,-48,-9]]},
  wetter:{20:[[0,58,6],[3.9,57,9]],30:[[0,-48,-9],[1.09,-32,7],[2.47,-47,-8],[4.23,-48,-9]]},
  weight:{10:[[0,-8,6],[1,-38,0],[2.7,-42,-2],[3.43,-39,-3]]},
  symptom:{20:[[0,45,6],[1.73,11,13],[2.56,6,6],[3.23,7,7]]},
  causes:{30:[[0,23,3],[1.57,1,7],[2.48,2,5],[3.9,-43,-6]]},
  checkfeed:{10:[[0,-6,9],[.97,-34,-2],[2.9,-35,1],[3.53,-27,4]]},
  tell:{40:[[0,-23,3],[1,-14,6],[2.43,-12,10],[3,-7,9]]},
  inspect:{10:[[0,4,8],[1.86,8,10],[2.9,-21,6],[4.54,8,7]],20:[[0,7,7],[1.16,25,11],[4.12,26,10],[5.49,3,6]]},
  order:{30:[[0,-2,15],[.65,-31,-2],[1.32,-49,-8],[4.5,-41,-3]],20:[[0,9,7],[1.51,54,9],[4.2,50,6]]},
  saving:{20:[[0,4,2],[1.28,-2,2],[2.13,42,9],[4.98,39,7]],30:[[0,-45,-6],[2.6,-43,-7],[4.94,1,2]]},
  promise:{20:[[0,0,0],[1.79,4,1],[3.08,43,6],[6.56,44,8],[8.83,6,0]],30:[[0,4,2],[.97,-46,-6],[6.21,-48,-6],[7,-45,1],[7.34,-41,-6],[8.8,-8,0]]}
}
function keyframes(points,t){
  if(!points)return [0,5]
  const hi=points.findIndex(([when])=>when>t)
  if(hi<0)return points.at(-1).slice(1)
  if(!hi)return points[0].slice(1)
  const a=points[hi-1],b=points[hi],v=(t-a[0])/(b[0]-a[0]),mix=v*v*(3-2*v)
  return [a[1]+(b[1]-a[1])*mix,a[2]+(b[2]-a[2])*mix]
}
const offset=(x,y,z)=>new T.Matrix4().makeTranslation(x,y,z)
function joint(pivot,rx,ry,rz,az=0){
  const [x,y,z]=pivot
  return offset(x,y,z).multiply(new T.Matrix4().makeRotationY(az))
    .multiply(new T.Matrix4().makeRotationFromEuler(new T.Euler(rx,ry,rz,'YXZ')))
    .multiply(new T.Matrix4().makeRotationY(-az)).multiply(offset(-x,-y,-z))
}
for(const [name,{scene,frames,voices}] of Object.entries(shots)){
  const [,centers]=JSON.parse(fs.readFileSync('work/'+scene+'.json'))
  const piv=Object.fromEntries(centers.map(([id,...v])=>[id,v]))
  const all=new Float32Array(frames*64*16)
  for(let f=0;f<frames;f++){
    const t=f/24
    const put=(id,m)=>m.toArray(all,(64*f+id)*16)
    for(const [id] of centers)put(id,new T.Matrix4())
    for(const [code,who] of Object.entries(actors)){
      let id=+code
      if(!piv[id])continue
      const az=({gate:{20:1.14,30:-1.155},office:{40:Math.PI+.72},quay:{20:Math.PI-.39,30:Math.PI+.38},
        check:{10:Math.PI+.22,20:Math.PI+.33},crew:{10:Math.PI-.16,20:Math.PI+.135,30:Math.PI-.11}})[scene][id]
      const speech=voices[who][f]
      const [yaw,pitch]=keyframes(tracks[name]?.[id],t)
      const breath=.005*Math.sin(t*1.63+id*.43)
      const turn=(scene==='quay'?-yaw:yaw)*radians
      const towardsMaya=(scene==='crew'&&id===20&&['dad','listen','wetter','order'].includes(name))
          ?.64*T.MathUtils.smoothstep(yaw,30,54):0
      const body=offset(0,breath,0).multiply(joint(piv[id+1],.005+.007*Math.cos(t*1.4+id),
        turn*.047+towardsMaya,.009*Math.sin(t*1.71+id*.47),az))
      const face=body.clone().multiply(joint(piv[id],pitch*radians+.019*Math.cos(2.84*t+id)+.024*speech,
        turn+.022*Math.sin(t*1.96+id),.023*Math.cos(t*2.15+id),az))
      put(id+1,body);put(id,face)
      put(id+5,face.clone().multiply(offset(0,-.0079*speech,0)))
      let blink=0
      for(const beat of pauses[name]?.[id]||[]){
        const d=(t-beat)/(t<beat?.081:.129)
        blink=Math.max(blink,1-T.MathUtils.smoothstep(Math.abs(d),.1,1))
      }
      put(id+6,face.clone().multiply(joint(piv[id+6],(-61+94*blink)*radians,0,0,az)))
    }
    if(scene==='dispatch'){
      const d=name==='away'?1.26*t+.52*t*t:name==='clear'?20+4.9*t:0
      put(50,offset(-d,0,0))
      for(let j=51;j<=55;j++)put(j,offset(-d,0,0).multiply(joint(piv[j],0,0,d/.53)))
    }
  }
  fs.writeFileSync('work/'+name+'.motion',Buffer.from(all.buffer))
}
