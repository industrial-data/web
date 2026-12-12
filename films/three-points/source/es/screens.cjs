// The Spanish edition keeps the scene geometry and localizes the control-room displays.
require('./fonts.cjs')
const fs = require('fs')
const { createCanvas } = require('@napi-rs/canvas')
const { sin, cos } = Math

module.exports = function texture(rand, choose){
const cv=createCanvas(3072,3072),p=cv.getContext('2d');
for(let h=0;h<16;h++){
p.save();p.translate(h%4*768,Math.floor(h/4)*768);p.scale(1,768/432);p.beginPath();p.rect(0,0,768,432);p.clip();
function rect(x,y,w,d,c){p.fillStyle=c;p.fillRect(x,y,w,d)}
function txt(a,x,y,f=18,c='#b7d8df',wh='bold'){p.font=wh+' '+f+'px Fuerte';p.fillStyle=c;p.fillText(String(a).replace(/(\d)\.(\d)/g,'$1,$2'),x,y,Math.min(729-x,f===15?213:730))}
function ln(pts,c='#658e99',w=2){p.beginPath();p.lineWidth=w;p.strokeStyle=c;pts.forEach(([x,y])=>p.lineTo(x,y));p.stroke()}
let cy='#66ebea',ora='#ffb85b',gr='#97fba8';
rect(0,0,768,432,'#081826');rect(0,0,768,41,'#164054');
txt(['UNIDAD  07     /     DESTILACIÓN','TENDENCIA     /     7 DÍAS','UNIDAD  07     /     SERVICIOS AUXILIARES','EAST QUAY    /    LABORATORIO','CONSOLA  04     /     CONTROL','TENDENCIA     /     24 H','HISTÓRICO    /    MUESTRAS','TURNO    /    ESTADO','EAST QUAY','OPERACIONES','PT     701','PRUEBA    /    RESULTADOS'][h]||'OPERACIONES     /     UNIDAD 07',18,28,21);
if(h===8||h===9){
rect(0,0,768,432,h==8?'#d9cab0':'#143349');txt(h==8?'EAST QUAY':'OPERACIONES',36,79,48,h==8?'#10283a':'#d7e4ea');
txt(h==8?'FORMACIÓN DUAL':'PROCESO  /  07',39,165,65,h==8?'#163352':ora);txt(h==8?'ACOGIDA     /     LUNES':'TURNO DE NOCHE',39,248,44,h==8?'#203656':'#e6ebeb');rect(41,310,670,8,'#ec822c');txt(h==8?'08:00     /     Entrada principal':'EAST QUAY',40,380,34,h==8?'#163352':cy);
}else if(h==10){rect(0,0,768,432,'#173c41');txt('PT   701',50,97,66);txt('100,00',35,300,169,cy);txt('RELATIVA    /   %',38,385,38)}
else if(h==3&&process.argv.includes('waiting')){txt('VIERNES    /   ÚLTIMA MUESTRA',40,109,26);txt('PENDIENTE',35,244,117,ora);txt('A LA ESPERA DEL LABORATORIO',42,336,31);rect(46,386,685,4,ora)}else if(h==3||h==11){txt(h==3?'RENDIMIENTO    /   MUESTRA 029':'MEDIA DE LA PRUEBA   /   3 TURNOS',42,113,26);txt(h==3?'67,14 %':'70,40 %',34,255,124,h==3?ora:gr);txt(h==3?'UMBRAL DE RENTABILIDAD     70,00 %':'PUREZA DENTRO DE ESPECIFICACIÓN',44,336,31);rect(46,386,685,4,h==3?ora:gr)}
else if(h%4==0){for(let j of [0,1,2]){let x=96+j*221,y=101+Math.floor(rand()*56);ln([[x-40,334],[x+40,334],[x+40,75],[x+140,75],[x+140,261],[x+211,261]],'#80b4b8',4);rect(x,y,70,181,'#548c98');rect(x+5,y+5,60,171,'#14364a');for(let i=1;i<=8;i++)rect(x+5,y+20*i,60,3,cy);rect(x+95,150,90,35,'#132f3f');txt('T'+(700+j),x+101,176,19,ora);for(let t of [0,1,2]){rect(x+101,218+t*32,71,22,'#1a4d5b');txt((21+rand()*74).toFixed(2),x+106,236+32*t,17,gr)}}}
else if(h%4==1){for(let i=0;i<20;i++)rect(29+i*38,58,1,338,'#275166');for(let i=0;i<10;i++)rect(29,60+36*i,712,1,'#275166');for(let j=0;j<4;j++){ln(Array.from({length:240},(_,i)=>[29+i*3,98+j*71+18*sin(i*.067+j*.56)+13*rand()+12*cos(i*.13+j)+(i>180?-16:0)]),[cy,ora,gr,'#e294d1'][j],2.65)}}
else {for(let j=0;j<14;j++){rect(22,59+j*25,721,23,j%2?'#153349':'#183d51');txt('EQ  /  '+(700+j),30,77+j*25,15,cy);txt(choose(['COLUMNA','ALIMENTACIÓN','TRASIEGO','REFLUJO','VAPOR','PRODUCTO'])+'    '+(j+1),164,77+j*25,15);txt((rand()*89+8).toFixed(3),398,77+j*25,16);rect(493,66+j*25,rand()*100+44,7,j%3?gr:ora);txt('AUTO',663,77+j*25,17)}}
p.restore()}
fs.writeFileSync('dials.png',cv.toBuffer('image/png'))}
