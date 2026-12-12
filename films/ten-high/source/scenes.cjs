// Three.js additions to the first East Quay set. Local +Z is the actor's forward axis.
// The original suit, facial topology, eyeglasses and hard hats all come from Three Points.
const cast={
  elena:{id:10,h:1.574,band:0x267d99},
  tom:{id:20,h:1.715,band:0x265873},
  maya:{id:30,h:1.574,band:0xff9d20},
  ruth:{id:40,h:1.574,band:0xbc4322}
}
function panel3(x,y,z,w,h,m,ry=0,rx=0){
  const face=obj(new THREE.PlaneGeometry(w,h),x,y,z,[0xffffff,m])
  face.rotation.set(rx,ry,0,'YXZ')
  return face
}
function actor(name,x,z,azimuth,helmet=false,radio=false,pose='stand'){
  let {id,h,band}=cast[name]
  const female=name!=='tom',isMaya=name==='maya'
  const high=isMaya?0xffba39:0xe6e2b9
  const body=isMaya?0x204e6a:name==='ruth'?0x452a39:0
  at(x,0,z,azimuth,()=>{
    const slot=centers.length
    const model=at(0,0,0,0,()=>suit(female,helmet,radio))
    centers.splice(slot)
    // Preserve the topology. Split the old rigid body at the head, shoulders and boots.
    model.updateWorldMatrix(true,true)
    const worldToSuit=model.matrixWorld.clone().invert()
    model.traverse(o=>{
      if(!o.geo)return
      const color=o.m[0],local=o.getWorldPosition(V()).applyMatrix4(worldToSuit)
      if(body && (color===0x193b55||color===0x233141))o.m=[body,0]
      if(color===0xe6e2b9)o.m=[high,0]
      if(color===0xc58565||color===0xcf865e)o.m=[color,6]
      if(color===0x265873)o.m=[band,0]
      if(color===0x221912 && isMaya)o.m=[0x743921,0]
      if(color===0x221912 && name==='ruth')o.m=[0x8e8279,0]
      if(color===0xcf865e && isMaya)o.m=[0xe8a27e,6]
      if(o.r){
        o.r=id
        if(isMaya && local.z<-.17 && local.y<h-.08)o.visible=false
        if(!o.visible){o.geo=null;return}
        // Select the face itself for small spoken jaw movements.
        if(o.geo.attributes.position.count>1000&&[0xcf865e,0xc58565].includes(color)){
          o.r=id+5
          const v=o.geo.attributes.position,blend=new THREE.BufferAttribute(new Float32Array(2*v.count),2)
          for(let i=0;i<v.count;i++){
            // Taper the base of the original neck mesh into the uniform collar.
            const x=v.getX(i), y=v.getY(i), z=v.getZ(i)
            const taper=THREE.MathUtils.smoothstep(-y,.1,.144)
            const f=1-taper*Math.max(0,1-.054/Math.max(.001,Math.hypot(x,z)))
            v.setXYZ(i,x*f,y,z*f)
            const weight=THREE.MathUtils.smoothstep(-y,.055,.076)*THREE.MathUtils.smoothstep(z,.024,.09)
            blend.setX(i,weight)
          }
          o.geo.setAttribute('uv',blend)
        }
      }else if(local.y<h-.855)o.r=0
      else o.r=id+1
    })
    const anchor=(j,a,b,c)=>{pivot(id+j,a,b,c);rig=0}
    anchor(0,0,h-.054,-.086)
    anchor(1,0,h-.775,-.086)
    anchor(5,0,h-.067,.002)
    // The upper eyelids rotate on the axis through the two eye centres.
    anchor(6,0,h,0)
    const eyeX=require(female?'./female.json':'./male.json').joints['joint-l-eye'][0]*.105
    rig=id+6
    for(let side of [-1,1]){
      const lid=new THREE.SphereGeometry(.0141,20,13,.44,pi-.88,.04,pi/2-.04)
      obj(lid,side*eyeX,h,0,[isMaya?0xe8a27e:female?0xcf865e:0xc58565,6])
    }
    rig=0
    if(isMaya){
      rig=id
      ball(0,h-.025,-.185,.069,.061,.071,0x743921,26)
      for(let j=0;j<7;j++)ball(.036*sin(j*.91),h-.022+.036*cos(j*.91),-.212,.031,.034,.039,0x632d1e,18)
      ball(0,h-.023,-.163,.057,.051,.041,0xe99825)
      for(let j of [-1,1]){
        for(let i=0;i<8;i++){
          const a=.1+i*.141
          let bun=ball(j*(.014+.058*sin(a)),h+.073-.027*a,-.024-.056*(1-cos(a)),.015,.026,.031,0x743921,16)
          bun.rotation.z=-j*(a+.22)
        }
      }
      rig=id+1
      b(-.08,h-.352,.064,.074,.022,.005,band)
      if(pose==='book'){
        // A pocket notebook resting on both hands.
        const tilt=-1.24
        at(0,h-.536,.273,0,()=>{
          b(0,0,0,.259,.188,.023,navy)
          b(0,0,.014,.249,.178,.012,0xf6e9c2)
          panel3(0,0,.021,.244,.173,24)
          for(let j=-5;j<=5;j++)ring(-.123,j*.014,.008,.015,.0018,steel,12,pi/2)
          rod([.115,-.069,.026],[.115,.072,.026],.0045,och)
        },tilt)
      }
    }
    rig=0
  })
}
function addCrew(){
  actor('elena',-.68,.897,pi-.16)
  actor('tom',.71,.908,pi+.135)
  actor('maya',-.045,1.39,pi-.11,false,false,'book')
}
function quay(){
  b(0,-.17,-.87,26,.318,3.9,[0x273b4a,4])
  for(let i=0;i<33;i++){
    b(0,.002,2.4-i*.106,14,.01,.084,iron)
    if(i%6===0)b(0,.009,2.4-i*.106,14,.014,.012,steel)
  }
  rail(0,0,-.94,15)
  for(let s of [-1,1]){
    for(let i=0;i<3;i++){
      const x=s*(2.85+i*.34)
      cy(x,1.6,-.36,.138,6,al,24)
      for(let y of [.5,1.1,2.73]){
        cy(x,y,-.36,.152,.04,steel,24)
        cy(x,y+.068,-.36,.147,.072,i%2?blue:och)
      }
    }
    lamp(s*4.65,0,-.6,2.68,hot)
  }
  // Horizon and plant are the same silhouettes seen from the deck of film one.
  for(let [x,z,r,h] of [[-8,-11,2,22],[2.5,-19,1.53,18],[12,-28,1.68,28],[-17,-29,1.49,31],[29,-20,2,23]]){
    vessel(x,z,r,h,-14,false)
  }
  rack(0,-5,-9,34)
  for(let i=0;i<9;i++)at(0,-13,0,0,()=>block(i*12-42,-58+rand()*12,11,9+rand()*7,11))
  for(let j=0;j<180;j++)light(-44+rand()*88,rand()*4-4,-11-rand()*27,choose([ice,warm,hot]),.037+rand()*.096)
  actor('tom',-.422,-.28,pi-.39,true)
  actor('maya',.46,-.25,pi+.38,true)
  save('quay')
}
function gate(){
  b(0,-.11,0,86,.2,74,[0x243b49,4])
  for(let x of [-4,3.8]){
    b(x,.007,0,.1,.014,55,och)
    for(let i=0;i<7;i++)lamp(x,0,-1-6*i,4,hot)
  }
  for(let x of [-3.6,3.4])rail(x,0,-6,16,pi/2)
  rail(0,0,-3.3,6.8)
  for(let j=0;j<6;j++){
    const x=-2.56+j*1.04
    cy(x,.51,-1.7,.071,1.02,och)
    for(let y of [.37,.76])cy(x,y,-1.7,.072,.16,black)
  }
  for(let z of [-5,-16])rack(0,4,z,32,0,false)
  vessel(-4.2,-11,1.65,26,0,false)
  vessel(7.7,-8,1.25,22,0,false)
  frame(-12,-7,7,9,16)
  for(let i=0;i<6;i++)block(-24+i*9,-34,8,7+rand()*9,11)
  for(let j=0;j<80;j++)light(rand()*30-15,rand()*4+.9,-6-rand()*12,choose([hot,ice,warm]),.025+rand()*.08)
  // Access reader and covered entrance in the pedestrian lane.
  for(let s of [-1,1]){
    b(s*1.72,1.7,-.39,.17,3.4,.15,iron)
    b(s*1.72,3.34,.1,.18,.17,3.3,al)
    b(s*1.3,3.29,-.06,.27,.059,2.23,ice)
    b(s*1.65,.71,-.25,.214,1.43,.27,och)
  }
  b(0,3.5,0,3.85,.13,3.52,navy)
  b(0,2.51,-.5,3.24,.582,.19,navy)
  panel3(0,2.51,-.403,3.17,.54,20)
  actor('tom',-.445,.055,1.14,true)
  actor('maya',.44,0,-1.155,true)
  save('gate')
}
function inspection(){
  actor('elena',-2.27,2.12,pi+.22,true)
  actor('tom',-1.42,2.18,pi+.33,true)
}
function dispatch(){
  b(0,-.151,0,185,.3,116,[0x263640,4])
  for(let x of [23,34,48,53]){
    vessel(x,-12-rand()*12,1+rand()*1.32,22+rand()*11,0,false)
    block(x,-31,10,7+rand()*6,9)
  }
  for(let lane of [-2.4,2.4])b(0,.007,lane,140,.01,.118,0xf9dc90)
  for(let x=-32;x<30;x+=4){
    b(x,.006,3.4,1.67,.01,.111,con)
    if(x%8===0)lamp(x,0,-3.2,5.3,x%16?hot:ice)
  }
  for(let side of [-1,1]){
    rail(10*side,0,-3.35,19.5)
    frame(side*21,-11,8,7,12)
    vessel(side*12,-21,1.9,27,0,false)
  }
  rack(0,4.24,-7,43)
  block(5.1,-15,11,5.7,6)
  block(-3.7,-13,5.1,4.8,5)
  for(let i=-6;i<=6;i++)vessel(i*7.7,-36-rand()*9,1.1+rand()*.8,17+rand()*15,0,false)
  for(let j=0;j<120;j++)light(rand()*70-35,rand()*7+1,-14-rand()*18,choose([hot,ice,warm]),.025+rand()*.14)
  // A road freight tractor and a sealed box trailer. Travel is toward -X.
  const cream=0xc9d1c9,glass=[0x0e2d40,1]
  pivot(50,0,0,0)
  b(.3,.78,0,13.4,.35,1.67,coal)
  b(2.12,2.57,0,10.07,2.79,2.46,0xb7bfbb)
  for(let s of [-1,1]){
    b(2.12,1.43,1.24*s,10.12,.32,.052,navy)
    b(2.12,1.664,1.24*s,10.12,.062,.047,och)
    for(let x=-2.8;x<7.2;x+=.342){
      b(x,2.849,s*1.239,.02,2.17,.02,steel)
      b(x,1.26,s*1.27,.064,.176,.04,iron)
    }
    for(let y of [1.18,3.96])b(2.13,y,s*1.24,10.15,.077,.064,al)
    for(let x of [-2.92,7.18])b(x,2.57,s*1.229,.115,2.81,.08,steel)
    b(1.41,.7,s*1.11,3.76,.31,.06,steel)
    for(let x=0;x<3;x++)b(x,.707,s*1.15,.18,.068,.017,warm)
    b(-1.61,.71,s*.89,1.44,.45,.43,steel)
    b(-4.966,2.035,1.159*s,2.58,2.465,.093,cream)
    b(-5.41,2.559,1.219*s,1.451,.911,.053,glass)
    b(-5.38,1.898,1.229*s,1.73,.252,.04,navy)
    b(-5.58,1.702,1.233*s,1.37,.043,.041,och)
    b(-4.868,1.92,1.253*s,.205,.048,.03,black)
    b(-6.02,2.548,s*1.412,.186,.585,.188,coal)
    for(let y of [2.26,2.78])rod([-6.08,y,1.17*s],[-6.02,y,s*1.41],.027,black)
    for(let y of [.36,.54,.73])b(-6.03,y,s*1.085,.417,.044,.338,al)
    for(let x of [-5.12,-2.43,4.39,5.61,6.83])b(x,1.117,s*1.004,1.1,.089,.415,coal)
    for(let x of [4.364,5.542,6.736,-5.074,-2.436])b(x,1.234,s*1.29,.129,.036,.036,warm)
    b(7.19,.828,s*.94,.108,.174,.452,ruby)
  }
  b(-5,1.94,0,2.66,2.04,2.368,cream)
  b(-5,3.12,0,2.645,.302,2.406,cream)
  b(-4.744,3.45,0,1.96,.406,2.32,cream,0,0,.121)
  b(-6.342,2.546,0,.074,1.055,2.272,glass,0,0,-.078)
  for(let s of [-1,1]){
    b(-6.437,2.151,s*.505,.031,.04,1.044,black,0,s*.089)
    b(-6.343,.849,s*.913,.099,.206,.465,ice)
    b(-6.383,1.09,s*.932,.065,.082,.36,warm)
    b(-6.311,3.216,s*.985,.084,.064,.14,warm)
  }
  b(-6.29,.56,0,.23,.269,2.47,iron)
  b(-6.337,1.47,0,.11,.874,1.886,black)
  for(let j=0;j<8;j++)b(-6.401,1.109+j*.102,0,.044,.044,1.872,iron)
  b(-6.436,1.848,0,.028,.052,1.881,al)
  // Recessed windows, wind deflectors, headlamp lens divisions and access steps.
  for(let s of [-1,1]){
    b(-6.302,2.573,1.125*s,.225,1.058,.084,cream,0,0,-.06)
    b(-6.42,1.511,.993*s,.12,.756,.103,navy)
    b(-6.43,.816,.934*s,.113,.029,.55,iron)
    b(-6.439,.871,1.063*s,.091,.212,.012,iron)
    b(-4.543,2.572,s*1.217,.073,.976,.096,navy)
    b(-5.964,1.336,1.21*s,.414,.42,.071,iron)
    for(let i=0;i<7;i++)b(-5.964,1.17+.05*i,1.26*s,.375,.017,.041,steel)
    for(let j=0;j<4;j++)b(-4.01,2.863+j*.046,s*1.23,.366,.024,.044,iron)
    for(let x of [-4.3,-4.194])cy(x,1.56,1.214*s,.016,.69,al)
    b(-5.855,3.346,s*1.176,.449,.212,.04,cream,0,0,.13)
  }
  b(-6.391,3.117,0,.181,.099,2.36,iron)
  b(-6.223,3.19,0,.311,.069,2.414,cream)
  b(-6.377,2.579,0,.016,.947,.044,iron,0,0,-.077)
  b(-6.408,.718,0,.02,.133,.583,cream)
  b(7.187,2.56,0,.1,2.67,2.38,navy)
  b(7.288,.53,0,.126,.174,2.411,steel)
  for(let z of [-1,-.38,.38,1]){
    cy(7.297,2.51,z,.034,2.37,al)
    b(7.332,1.68,z,.068,.145,.16,al)
  }
  const wheels=[-5.1,-2.44,4.38,5.59,6.79]
  wheels.forEach((x,j)=>{
    pivot(51+j,x,.533,0)
    for(let s of [-1,1]){
      const axle=(a,z,r,m,n=40)=>rod([x,.533,a*s],[x,.533,z*s],r,m,n)
      axle(.777,1.204,.53,black)
      for(let z of [1.18,1.21])ring(x,.533,z*s,.405,.071,0x1e2526,40,0)
      axle(1.2,1.241,.324,al)
      axle(1.237,1.269,.229,iron)
      axle(1.265,1.319,.123,steel)
      for(let q=0;q<10;q++){
        let dx=x+.171*sin(q*tau/10),y=.533+.171*cos(q*tau/10)
        rod([dx,y,1.257*s],[dx,y,1.293*s],.026,al,6)
      }
    }
  })
  rig=0
  save('dispatch')
}
function casing(){
  // Pressure boundary closed in every scene with people on the floor.
  rod([-2.055,1.48,0],[2.055,1.48,0],.931,steel,96)
  for(let x of [-1.84,-1.53,-.98,0,1.04,1.64,1.87])
    rod([x-.022,1.48,0],[x+.022,1.48,0],.947,al,80)
  for(let x of [-1.325,1.282]){
    for(let [z,r] of [[.965,.317],[1.032,.28],[1.080,.177]])
      rod([x,1.48,z-.10],[x,1.48,z],r,z>.99?iron:steel,48)
    ring(x,1.48,1.085,.176,.022,al,42,0)
    for(let i=0;i<12;i++){
      let u=x+.265*sin(tau*i/12),v=1.48+.265*cos(tau*i/12)
      rod([u,v,1.001],[u,v,1.072],.019,al,6)
    }
    tube([[x,2.38,0],[x,2.77,0],[x,2.77,-2],[x,4.7,-2]],.063,steel)
    cy(x,2.62,0,.097,.097,blue)
  }
  b(0,1.507,.954,1.29,.35,.032,coal)
  panel3(0,1.51,.973,1.26,.322,21)
  for(let s of [-1,1]){
    for(let j=0;j<4;j++){
      const x=s*(4.81+j*.35)
      cy(x,2.51,-1.72,.143,5.1,al,20)
      for(let y of [.66,1.89,3.54]){
        cy(x,y,-1.72,.168,.044,iron)
        cy(x,y+.135,-1.72,.145,.131,j%2?och:blue)
      }
    }
    for(let j=0;j<4;j++){
      const x=s*(3.46+j*.21)
      tube([[x,.23,-.52],[x,3.96,-.52],[x,3.96,-3.56]],.069,al)
    }
  }
  for(let j=-4;j<=4;j++){
    const x=j*2
    b(x,4.83,0,.13,.21,12,al)
    b(x,4.62,1.42,.51,.041,1.4,ice)
    light(x,4.54,1.56,ice,.07)
  }
  for(let z of [1.32,2.89])b(0,.004,z,18,.008,.063,och)
  rail(0,0,1.275,11.5)
  if(process.argv.includes('check'))inspection()
}
function samples(){
  b(0,.939,0,3.6,.118,1.29,iron)
  b(0,1.001,0,3.6,.014,1.28,0x899aa1)
  b(0,1.83,-1.7,6,3.8,.05,navy)
  for(let i=-5;i<=5;i++){
    b(.515*i,1.84,-1.6,.49,1.52,.118,steel)
    b(.515*i,1.19,-1.53,.39,.032,.033,ice)
    light(i*.41,1.35,-1.51,i%3?ice:hot,.034)
    for(let j=0;j<4;j++)b(.51*i,2.48+j*.022,-1.536,.4,.011,.033,iron)
  }
  display(.041,1.297,-.414,.639,.351,13)
  b(.041,1.124,-.45,.111,.227,.077,black)
  b(.041,1.025,-.45,.364,.038,.29,black)
  b(-.56,1.25,-.248,.352,.49,.43,0xced3d7)
  b(-.56,1.321,-.027,.325,.206,.014,black)
  panel3(-.562,1.32,-.019,.271,.13,12)
  for(let j=0;j<8;j++)light(-.7+j*.039,1.143,-.019,j===4?led:ice,.006)
  // Sealed vials in a sample rack. Only the known batch number is on the label.
  b(.011,1.026,.146,.535,.035,.224,navy)
  for(let i=-3;i<=3;i++)for(let row=0;row<3;row++){
    const x=.011+i*.071,z=.22-.072*row
    const hero=i===0&&row===0
    cy(x,1.083,z,.028,.11,hero?0x7d4523:0x49332b,32)
    cy(x,1.138,z,.028,.016,0x794725,32,.016)
    cy(x,1.149,z,.016,.012,0x544238)
    cy(x,1.158,z,.021,.022,hero?och:steel,32)
    for(let j=0;j<24;j++)cy(x+.02093*cos(tau*j/24),1.158,z+.02093*sin(tau*j/24),.00073,.018,hero?0xb37727:iron,5)
    cy(x,1.086,z,.02836,.051,0xddd8c5,36)
    const wrap=new THREE.CylinderGeometry(.02863,.02863,.046,36,1,true,-1.36,2.72)
    obj(wrap,x,1.086,z,[0xffffff,hero?22:23])
    for(let j=0;j<2;j++)cy(x,1.044+j*.088,z,.02831,.002,steel,32)
    rod([x-.019,1.115,z+.0209],[x-.019,1.13,z+.0209],.00095,al)
  }
  for(let j=0;j<3;j++){
    b(.731,1.159+.246*j,-.199,.566,.241,.5,iron)
    b(.731,1.166+.246*j,.059,.543,.194,.018,steel)
    for(let k=0;k<8;k++)b(.645+k*.029,1.238+.246*j,.07,.013,.008,.009,k===2?warm:led)
  }
  save('samples')
}
if(process.argv.includes('crew'))desk()
if(process.argv.includes('gate'))gate()
if(process.argv.includes('dispatch'))dispatch()
if(process.argv.includes('quay'))quay()
if(process.argv.includes('samples'))samples()
if(process.argv.includes('sealed')||process.argv.includes('check'))dryer()
if(process.argv.includes('office')){
  actor('ruth',.55,1.04,pi+.72,true,true)
  b(0,-.055,0,45,.11,24,[0x263640,4])
  rail(0,0,-.18,13)
  for(let i=0;i<5;i++){
    let x=-1.87+i*.24
    cy(x,1,1,.086,8,al,24)
    cy(x,1.55,1,.09,.19,i%2?och:blue,24)
    cy(x,1.973,1,.108,.073,iron,24)
  }
  for(let j=0;j<46;j++)light(-9+rand()*19,rand()*3.2,-4-rand()*12,choose([warm,ice,hot]),.022+rand()*.05)
  lamp(3,0,-.6,3.8,ice)
  frame(11,2,6,6,12)
  for(let i=0;i<45;i++)light(6+rand()*5,rand()*3.8,rand()*15-4,choose([warm,ice,hot]),.013+rand()*.044)
  vessel(8,7,1.37,11,0,false)
  vessel(4,6,1.26,16,0,false)
  frame(2,-13,13,7,12)
  rack(0,3,-7,31)
  vessel(-4,-14,2,24,0,false)
  save('office')
}
