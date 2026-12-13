const {createCanvas}=require('@napi-rs/canvas'),fs=require('fs')
const spanish=process.argv.includes('--es')
if(spanish)require('../fonts.cjs')
const font=spanish?'Fuerte':'DejaVu Sans'
let canvas=createCanvas(768,768),c=canvas.getContext('2d')
if(process.env.FILM_GRAPHICS)require(process.env.FILM_GRAPHICS).bindText(c,'screens')
c.scale(1,768/432)
c.fillStyle='#153740';c.fillRect(0,0,768,432);
for(let i=0;i<2;i++){
 c.fillStyle='#153740';c.fillRect(0,0,768,432);
 c.font='bold 54px '+font;c.fillStyle='#d3e2e8';c.fillText(spanish?'PT  701    /    HISTÓRICO':'PT  701    /    REPLAY',45,90)
 c.font='bold 159px '+font;c.fillStyle=i?'#ffab60':'#6bf5e9';c.fillText(spanish?(i?'91,98':'100,00'):(i?'91.98':'100.00'),i?113:39,290)
 c.font='bold 41px '+font;c.fillStyle='#ccdbe2';c.fillText(spanish?'PRESIÓN RELATIVA     %':'RELATIVE PRESSURE     %',62,379)
 fs.writeFileSync('gauge'+i+'.png',canvas.toBuffer('image/png'))
}
