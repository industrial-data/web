const fs=require('fs'),{createCanvas}=require('@napi-rs/canvas')
require('../work/fonts.cjs')
const c=createCanvas(3072,3072),p=c.getContext('2d')
if(process.env.FILM_GRAPHICS)require(process.env.FILM_GRAPHICS).bindText(p,'screens')
function box(x,y,w,h,col){p.fillStyle=col;p.fillRect(x,y,w,h)}
function text(s,x,y,size,color='#c4e7e8',face='Fuerte'){p.font=size+'px '+face;p.fillStyle=color;p.fillText(s,x,y)}
const gold='#ffc575',mint='#70e1da',navy='#102c3c'
for(let phase of ['early','plans','tests','last','done']){
 for(let i=0;i<16;i++){
   p.save(); p.translate(i%4*768,Math.floor(i/4)*768);p.scale(1,768/432)
   box(0,0,768,432,'#081b29');box(0,0,768,52,'#174252')
   text('EAST QUAY    /    PROCESS DEVELOPMENT',29,37,26)
   if(i===9||i===11){
     box(0,0,768,432,navy)
     text(i===9?'EAST QUAY':'T–04    /    40 000 L',52,191,74,'#ffecbb')
     box(52,237,651,7,gold)
     text(i===9?'Operations':'COATING    /    PRODUCTION',53,321,42)
   }else if(i>=12){
     box(0,0,768,432,'#ecdcb8');box(0,0,768,82,navy)
     text('EAST QUAY    /    LAB',157,61,44)
     text('0'+(i-11),277,279,198,navy)
     for(let q=0;q<74;q++)box(193+q*5.3,315,1+(q*13%5),72,'#142933')
   }else if(i===8){
     box(0,0,768,432,'#e8deca')
     text('EAST QUAY      /      DEVELOPMENT',52,62,23,navy)
     text('Pilot review',51,134,49,navy)
     box(52,160,657,4,navy)
     text('A measured score of 0.90 or higher',53,229,37,navy)
     text('is required for validation trials.',53,280,37,navy)
     text('COATINGS     /     REV 04      •      APPROVED',54,385,22,navy)
     for(let j=0;j<68;j++){
       p.beginPath();p.strokeStyle='rgba(137,65,21,0.07)';p.lineWidth=1+(j*13%7)
       p.ellipse(174+3*Math.sin(j),207,105+j%12,117+j%9,.36,.33,5.92+j%3*.2);p.stroke()
     }
   }else if(i===3){
     const result={early:'NO DATA',plans:'04 TRIALS',tests:'0.80',last:'PENDING',done:'0.93'}
     text(phase==='done'||phase==='last'?'LAB    /    SAMPLE 04':'COATING    /    PILOT',40,120,31)
     text(result[phase],36,276,138,phase==='done'?mint:gold)
     text(({early:'NO PRIOR RUNS',plans:'MATERIAL AVAILABLE',tests:'BEST OF THREE',last:'AWAITING LAB RESULT',done:'LAB CONFIRMED    /    PILOT ONLY'})[phase],43,361,30)
     box(41,392,673,4,gold)
   }else if(i%3===2){
     text('PRODUCTION    /    T–04',35,126,37)
     text('HOLD',35,284,141,gold)
     text('40 000 L     /     EMPTY',35,376,35)
   }else if(i%3===1){
     text('PILOT    /    EXPERIMENTS',36,112,29)
     let numbers=phase==='done'?['0.63','0.80','0.63','0.93']:['tests','last'].includes(phase)?['0.63','0.80','0.63']: []
     for(let j=0;j<4;j++){box(33,138+j*70,690,59,navy);text('0'+(j+1)+'      SAMPLE',47,178+j*70,30);text(numbers[j]||'—',565,179+j*70,35,mint)}
   }else{
     text('DIMENSIONS    /    FLOW     ×     TEMPERATURE',32,96,23,mint)
     for(let j=0;j<10;j++)box(38,128+27*j,682,1,'#335565')
     for(let j=0;j<22;j++)box(38+32*j,128,1,243,'#335565')
     for(let j of [-1,0,1])for(let k of [-1,0,1])box(364+290*j,235+89*k,22,22,k||j?mint:gold)
   }
   p.restore()
 }
 fs.writeFileSync('work/'+phase+'.raw',c.data())
}
