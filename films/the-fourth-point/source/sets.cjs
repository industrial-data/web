// Route each line from inside the shell through a flanged sleeve in the floor.
function floorLines(r,H){
  const x=-r-1.6
  tube([[0,H-.1,0],[0,H+2.2,0],[x,H+2.2,0],[x,-.15,0]],.264,al,.69,22)
  cy(0,H+.51*r+.06,0,.37,.135,iron,32)
  cy(x,.119,0,.52,.25,con,24)
  for(let y of [.29,.42,H+.68])cy(x,y,0,.357,.085,iron,24)
  for(let y=2.86;y<H;y+=5.5){
    b((x-r)/2,y,-.04,-x-r+.16,.109,.18,iron)
    cy(x,y,0,.312,.176,steel,28)
  }
  b(x+.06,.117,1.06,1.63,.24,.68,con)
  for(let j of [-1,0,1]){
    let h=H<6?2.16+j*.52:H-4.1+j*.82
    let u=x+.06-j*.49
    tube([[-.59,h,1.06],[u,h,1.06],[u,-.15,1.06]],.119,choose([steel,tin,al]),.323,16)
    for(let y of [.28,.38])cy(u,y,1.06,.169,.064,iron,18)
    for(let a of [.04,.14])rod([-r-a,h,1.06],[-r-a-.065,h,1.06],.176,iron,20)
    for(let y=1;y<h-.37;y+=4.5){
      cy(u,y,1.06,.145,.105,iron,18)
      rod([u,y,1.06],[x,y,0],.052,steel)
    }
  }
}
const stage=process.argv[2]
function team(){
  actor('elena',-.68,.897,pi-.29)
  actor('leo',.71,.908,pi+.35)
  actor('maya',-.045,1.39,pi-.04)
  actor('tom',-1.74,1.11,pi-.61)
}
function archive(){
  b(0,0,0,14,.04,11,coal)
  for(let row of [-1,1]) for(let i=-6;i<=6;i++){
    at(i*.55,0,row*2.35,row<0?0:pi,()=>{
      b(0,1.36,0,.546,2.7,.52,iron)
      for(let j=0;j<8;j++){
        let y=.243+j*.316
        // The middle drawer in the records room opens on the search result.
        if(stage==='scan' && i===0 && row===-1 && j===4){
          pivot(60,0,y,.27)
          for(let side of [-1,1]) b(side*.239,y-.035,.013,.012,.212,.48,iron)
          b(0,y-.132,.014,.48,.015,.48,steel)
          for(let k=0;k<28;k++){
            b(0,y-.02,.222-k*.016,.437,.237,.013,k%4===0?0xc99d46:0xeee1bc)
            b((k%3-1)*.119,y+.109,.222-k*.016,.095,.023,.013,k%6===0?och:0xe9ce95)
          }
        }
        b(0,y,.27,.512,.302,.048,j%3?0x385568:0x3e5863)
        b(0,y+.045,.301,.238,.091,.012,al)
        b(0,y+.045,.309,.218,.072,.012,0xf6e2be)
        b(-.08,y+.045,.316,.044,.069,.004,j==4?och:navy)
        b(0,y-.045,.336,.179,.023,.026,steel)
        for(let a of [-1,1])b(a*.079,y-.045,.313,.02,.026,.046,steel)
        cy(.18,y,.31,.019,.045,al).rotation.x=pi/2
        rig=0
      }
      if(i%2===0)light(0,2.7,.36,i%4?ice:warm,.063)
    })
  }
  for(let s of [-1,1]){
    b(s*3.52,1.74,0,.1,3.55,5,navy)
    for(let i=-3;i<4;i++){b(s*3.445,1.82,i*.6,.02,1.9,.51,0x457085);light(s*3.377,2.6,i*.6,ice,.052)}
  }
}
function key(){
  const brass=[0xfaa929,8]
  at(0,0,0,.24,()=>{
    ring(.026,.003,0,.012,.0026,brass,42)
    rod([-.052,.003,0],[.015,.003,0],.0032,brass,24)
    for(let j=0;j<3;j++)b(-.049+j*.006,.003,.006,.004,.005,[.013,.008,.012][j],brass)
    for(let j=0;j<3;j++)cy(-.024+j*.004,.003,0,.004,.002,brass).rotation.z=pi/2
    ring(.043,.008,0,.01,.0014,brass,30,0)
    cy(.065,.002,0,.021,.003,brass,40)
    cy(.065,.004,0,.019,.002,0x174c83,40)
    for(let j=-1;j<2;j++)b(.066+j*.006,.0053,0,.003,.0009,.019,0xfce6b3)
  })
}
if(stage==='records'||stage==='bench'||stage==='scan'){
  archive()
  b(0,.964,.02,2.5,.07,.718,iron)
  b(0,1,.02,2.51,.005,.72,0x374248)
  if(stage==='records'){
    actor('tom',-.404,-.432,.88)
    actor('leo',.436,-.415,-.91)
  }
  if(stage==='scan'){
    for(let j=0;j<6;j++)b(0,1.004+j*.001,0,.304,.001,.21,0xc0ad8e,.04*Math.sin(j))
    panel3(0,1.011,0,.301,.207,18,0,-pi/2)
    at(.204,1.012,.011,-.97,key)
  }else{
    if(stage==='bench')pivot(60,.025,1.003,.024)
    at(0,1.003,.024,0,key)
    rig=0
  }
  for(let x of [-.47,.495]){
    cy(x,1.086,.1,.049,.166,navy,36)
    cy(x,1.165,.1,.046,.009,black,36)
    ring(x,1.169,.1,.048,.002,al)
    cy(x,1.13,.1,.0495,.014,och,36)
  }
  save(stage)
}
if(stage==='crew')desk()
if(stage==='quay')quay()
if(stage==='lab'){
  b(0,.962,0,3.4,.073,1.38,iron)
  b(0,1,0,3.4,.008,1.39,steel)
  b(0,1.026,0,.42,.043,.144,iron)
  b(0,1.049,0,.42,.007,.145,al)
  for(let i=0;i<4;i++){
    const x=(i-1.5)*.094
    cy(x,1.053,0,.038,.002,black,42)
    ring(x,1.054,0,.039,.001,steel)
    pivot(60+i,x,1.055,0)
    cy(x,1.104,0,.029,.1,[0xa34b15,9],42)
    cy(x,1.161,0,.029,.014,[0xa34b15,9],42,.016)
    cy(x,1.171,0,.016,.009,0x763411)
    cy(x,1.185,0,.022,.021,i===3?och:al,42)
    for(let j=0;j<32;j++)cy(x+.022*cos(tau*j/32),1.185,.022*sin(tau*j/32),.00067,.017,i===3?0xa64c09:iron,6)
    cy(x,1.103,0,.0292,.048,0xe6ddbd,42)
    obj(new THREE.CylinderGeometry(.0295,.0295,.047,36,1,true,-1.34,2.68),x,1.103,0,[0xffffff,22+i])
    for(let y of [1.062,1.144])ring(x,y,0,.029,.0008,steel,38)
    rig=0
  }
  display(0,1.321,-.386,.649,.369,13)
  b(0,1.135,-.408,.09,.235,.058,black)
  for(let i of [-1,1]){
    b(.596*i,1.223,-.214,.435,.436,.379,iron)
    for(let j=0;j<8;j++){
      light(.43*i+.041*i*j,1.168,.002,j%3?ice:hot,.005)
      cy((.39+j*.048)*i,1.94,-.68,.016,2,al)
    }
  }
  archive()
  save(stage)
}
if(stage==='tank'||stage==='hall'){
  b(0,-.126,0,80,.246,66,[0x263640,4])
  vessel(-.87,-2.62,1.64,4.76)
  for(let i of [-1,1]){
    vessel(8*i,-8,2,18)
    frame(i*15,-4,6,6,12)
    lamp(i*3.27,0,-1.14,3.4,i>0?hot:ice)
    block(i*8,-23,14,9,10)
  }
  rack(0,1,-14,44,0,true)
  b(-.87,2.442,-.932,1.47,.666,.048,navy)
  panel3(-.87,2.442,-.906,1.43,.625,21)
  rail(0,0,.55,10)
  if(stage==='hall'){
    for(let x of [-.8,.8])for(let z of [1,1.85])b(x,.64,z,.06,1.28,.06,al)
    for(let y of [.2,1.25])b(0,y,1.425,1.76,.08,.944,steel)
    for(let i=0;i<3;i++){
      const x=-.53+i*.527
      cy(x,1.649,1.4,.165,.71,i===1?[0xa34217,9]:steel,40)
      for(let y of [1.32,1.366,1.934,1.98])cy(x,y,1.4,.176,.027,al,36)
      for(let a=0;a<8;a++)cy(x+.177*sin(a*pi/4),1.65,1.4+.177*cos(a*pi/4),.011,.68,al)
      tube([[x,2,1.4],[x,2.34,1.4],[x,2.34,1.1],[x,1.02,1.1]],.03,al,.093)
      rod([x,1.812,1.55],[x,1.812,1.638],.079,iron,44)
      rod([x,1.812,1.638],[x,1.812,1.649],.069,0xffedcf,44)
      for(let j=-6;j<=6;j++)b(x+.053*sin(j*.347),1.812+.053*cos(j*.347),1.65,.002,.013,.002,black,0,0,-j*.347)
      pivot(60+i,x,1.812,1.652)
      b(x,1.837,1.652,.004,.06,.003,red)
      rig=0
    }
    for(let k=0;k<8;k++)light(-.7+k*.184,1.258,1.904,k%3?led:hot,.012)
    display(.19,.835,1.828,.671,.355,12)
  }
  save(stage)
}
if(stage==='river'){
  b(0,-.15,-100,800,.3,800,[0x173b4c,7])
  for(let i=-12;i<=15;i++){
    at(i*14,0,-111-rand()*12,0,()=>block(0,0,14,4+rand()*9,11))
    if(i%3===0)vessel(i*14,-121,1.73,15+rand()*17,0,false)
    for(let j=0;j<7;j++)light(i*14+j*2,.68+rand()*2,-99,choose([warm,hot,ice]),.115)
  }
  pivot(60,0,0,0)
  at(0,0,0,.26,()=>{
    b(0,.56,0,14,1.23,4.4,navy)
    for(let i of [-1,1]){
      ball(i*6.96,.565,0,1.89,.59,2.2,navy,40)
      b(0,.956,i*2.228,14,.134,.05,och)
    }
    for(let j=0;j<2;j++){
      b(-j,1.24+j*2.065,0,14.4-j*2.35,.2,4.56,0xf9eac5)
      b(-.11,2.182+j*2.38,0,11.86-j*3.77,1.89-j*.7,3.59,0xe6cf9c)
      for(let i=-5+2*j;i<=5-2*j;i++)for(let d of [-1,1]){
        b(i,2.35+2.32*j,1.813*d,.92,.938-j*.23,.041,coal)
        b(i,2.35+2.32*j,1.845*d,.814,.827-j*.23,.024,i%3===0?0x39607a:warm)
      }
      for(let d of [-1,1])rail(-j,1.3+2.066*j,2.2*d,14-j*2.4)
    }
    b(0,5.22,0,8.56,.19,4.03,navy)
    cy(-2,6,0,.055,2.1,al)
    b(-2,6.52,0,1.58,.079,.08,al)
    cy(-5.27,4.89,0,.469,1.45,och)
    cy(-5.27,5.42,0,.48,.41,coal)
    for(let j=0;j<12;j++)ball(-9-j*.86,.011,.13*j,.9+j*.1,.051,.23,0xbaaa89,10)
  })
  rig=0
  save(stage)
}
