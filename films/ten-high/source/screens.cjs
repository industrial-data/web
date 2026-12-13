// Display atlas for the original control room. Every chart is a recorded run.
const fs=require('fs'),{createCanvas}=require('@napi-rs/canvas')
require('../work/fonts.cjs')
const {runs}=require('./data.json'), b=runs.at(-1), c=createCanvas(3072,3072),p=c.getContext('2d')
if(process.env.FILM_GRAPHICS)require(process.env.FILM_GRAPHICS).bindText(p,'screens')
function box(x,y,w,h,col){p.fillStyle=col;p.fillRect(x,y,w,h)}
function text(s,x,y,size,color='#c4e7e8'){p.font=size+'px Fuerte';p.fillStyle=color;p.fillText(s,x,y)}
function plot(vals,range,co){
  p.beginPath()
  vals.forEach((v,i)=>{if(v!=null)p.lineTo(39+i*690/(vals.length-1),355-(v-range[0])*260/(range[1]-range[0]))})
  p.lineWidth=3;p.strokeStyle=co;p.stroke()
}
const gold='#ffc575', cyan='#70e1da'
for(let ending of [false,true]){
 for(let i=0;i<16;i++){
   p.save(); p.translate(i%4*768,Math.floor(i/4)*768);p.scale(1,768/432)
   box(0,0,768,432,'#081b29');box(0,0,768,52,'#174252')
   if(i===9){
     box(0,0,768,432,'#d7e8dc')
     box(0,0,768,117,'#0c3546');text('EAST QUAY',32,87,83)
     box(31,157,176,224,'#577589')
     for(let q=0;q<5;q++)box(252,161+q*48,416-q*25,22,'#1f4153')
     box(0,387,768,45,gold)
   }else if(i===10||i===11){
     const gate=i===10
     p.scale(1,gate?3.42:2.24)
     box(0,0,768,255,'#0b2f43')
     box(0,0,17,255,gold)
     text(gate?'EAST QUAY     /     MAIN GATE':'EAST QUAY    /    BATCH DRYER',43,gate?81:117,46,'#ffecbb')
   }else if(i===12||i===13){
     box(0,0,768,432,'#ede4cf');box(0,0,768,82,'#193d4a')
     text('EAST QUAY   /   LAB',133,59,48)
     if(i===12)text('BATCH 71',167,251,103,'#122531')
     else text('RETAIN',215,251,103,'#122531')
     for(let q=0;q<84;q++)box(160+q*5.3,315,1+(q*13%5),72,'#142933')
   }else if(i===14){
     box(0,0,768,432,'#ffedcd');box(0,0,768,67,'#17354a')
     text('SHIFT HANDOVER     /     MAYA ELLIS',38,44,31)
     for(let y=116;y<430;y+=49)box(31,y,711,2,'#bdb7aa')
     if(ending){
       text('Did the cake come in wetter?',59,205,47,'#1c344b')
       text('Check the feed before changing speed.',59,302,35,'#1c344b')
     }
   }else if(i===8){
     box(0,0,768,432,'#ebd9b8')
     text('EAST QUAY',40,78,47,'#17384c')
     text('APPRENTICESHIP',40,170,69,'#17384c')
     text('INDUCTION     /     MONDAY',40,247,42,'#17384c')
     box(40,306,680,7,'#e28e28');text('08.00     /     Main gate',40,382,32,'#17384c')
   }else if(i===3){
     text('EAST QUAY     /     QUALITY CONTROL',25,37,25)
     text('BATCH  71     /     RESIDUAL SOLVENT',41,120,31)
     text(ending?'HOLD':b.solvent.toFixed(2)+' %',35,276,150,gold)
     text(ending?'LAB RELEASE REQUIRED':'FINAL ASSAY     /     HIGH SOLVENT',42,363,33)
     box(41,392,673,4,gold)
   }else if(i%4===2||i===7){
     text('BATCH HISTORY     /     SOLVENT IN SOLIDS',24,36,23)
     runs.slice(-9).forEach(({id,solvent,bounds},j)=>{
      let y=90+36*j;box(18,y-25,730,31,j%2?'#133547':'#14313f')
      text('BATCH   '+id,32,y,20);text(solvent.toFixed(2)+' %',230,y,22,gold)
      box(360,y-17,solvent*45,11,cyan);text(bounds[3]+' min',640,y,21)
     })
   }else{
     let torque=i%4===1,lab=i%4===0
     text(lab?'LAB    /    FINAL SOLVENT    %':torque?'AGITATOR    /    TORQUE    N·m':'DRYER    /    TEMPERATURE    °C',22,37,25)
     for(let j=0;j<=10;j++)box(39+69*j,85,1.3,270,'#2e5062')
     for(let j=0;j<=6;j++)box(39,85+j*45,690,1.3,'#2e5062')
     if(lab)plot(runs.map(r=>r.solvent),[4,5.8],gold)
     else [12,34,71].forEach((id,j)=>plot(runs[id-1][torque?'torque':'temperature'],[0,torque?65:90],[cyan,'#a5bbff',gold][j]))
     text(lab?'BATCHES    01 – 71':'BATCH    12     /     34     /     71          •          RUN PROGRESS',39,404,21)
   }
   p.restore()
 }
 fs.writeFileSync('work/'+(ending?'hold':'history')+'.raw',c.data())
}
