// The release editors supply all original charts, transitions and animations.
// Paint translated labels at the final text calls, before caption compositing.
const fs = require('node:fs')
const path = require('node:path')
const { createCanvas, ImageData } = require('@napi-rs/canvas')
const base = path.resolve(__dirname, '../films/blender')
const cache = path.join(__dirname,'media/localized/cache')
require('../films/three-points/source/es/fonts.cjs')

function camera(cut, frames, audit, lang) {
  let inserts, localized
  if (lang) {
    inserts=require(path.join(cache,cut+'.'+lang+'.json'))
    localized=fs.openSync(path.join(cache,cut+'.'+lang+'.rgba'),'r')
    for (const [n, data] of Object.entries(inserts)) frames[n].splice(1,3,...data)
  }
  const fd = fs.openSync(path.join(cache,cut+'.rgba'),'r')
  const buffers = new Map()
  function pixels(n) {
    const [,offset,w,h] = frames[n]
    const size = w*h*4
    if (!buffers.has(size)) buffers.set(size,new Uint8ClampedArray(size))
    const bytes = buffers.get(size)
    if (!audit) {
      let j=0
      while(j<size) {
        const got=fs.readSync(inserts?.[n]?localized:fd,bytes,j,size-j,offset+j)
        if (!got) throw Error('Missing exposure at '+n)
        j+=got
      }
    }
    return bytes
  }
  function plate(n,reuse) {
    const [,,w,h] = frames[n]
    const c = reuse?.width===w && reuse.height===h ? reuse : createCanvas(w,h)
    c.getContext('2d').putImageData(new ImageData(pixels(n),w,h),0,0)
    return c
  }
  if (cut===1 || cut===4) {
    if (cut===4) process.argv.push('--portrait')
    const {cv,draw,edl} = require('../films/blender/three-points/edit.cjs')
    const transition = require('../films/blender/three-points/transitions.cjs')
    let shot=-1,mix,prev,next,current
    return {cv,draw(n) {
      const [i] = frames[n]
      if (i!==shot) {
        const a=Math.round(edl[i][0]*24), b=Math.round(edl[i+1][0]*24)
        prev=a ? plate(a-1) : null
        next=b<frames.length ? plate(b) : null
        mix=transition(createCanvas,cut===4,i,a,b)
        shot=i
      }
      current=plate(n,current)
      draw(n/24, mix(n,current,prev,next),i)
    }}
  }
  if (cut<4) {
    const file = path.join(base,cut===2?'work/reference/films/ten-high':'the-fourth-point/work/editor/films/the-fourth-point','source/edit.cjs')
    const source = fs.readFileSync(file,'utf8').replace('require.main===module?createCanvas(W,1080):createCanvas(W/2,540)','createCanvas(W,1080)').split('function read(buffer)')[0]
    const {plate:cv,sceneFrame} = new Function('require','module',source+'\nreturn {plate,sceneFrame}')(require('node:module').createRequire(file),{})
    if(cv.width!==1920) throw Error('Unexpected compositor size')
    return {cv,draw(n){sceneFrame(n,pixels(n))}}
  }
  const cv=createCanvas(1080,1920), c=cv.getContext('2d')
  return {cv,draw(n) {
    plate(n,cv)
    for (const [x,y,msg,px,fill,weight,anchor,width,outline,stroke] of frames[n][4]) {
      c.textBaseline='alphabetic'
      c.textAlign={l:'left',m:'center',r:'right'}[anchor[0]]
      c.font=px+'px '+(weight==='Medium'?'Normal':'Fuerte')
      c.fillStyle=fill
      c.lineWidth=stroke||0
      if(outline)c.strokeStyle=outline
      c.fillText(msg,x,y,width,outline)
    }
    if(n>=frames.length-14) {
      c.fillStyle='rgba(0,0,0,'+(1-(frames.length-n)/14)+')'
      c.fillRect(0,0,1080,1920)
    }
  }}
}
module.exports={camera,cache}
if(require.main===module){
  const cut=Number(process.argv[2]), frames=require(path.join(cache,cut+'.json'))
  const {cv,draw}=camera(cut,frames,true)
  const c=cv.getContext('2d'), keys=new Set()
  c.fillText=s=>keys.add(String(s).trim().replace(/\s+/g,' '))
  c.scale(.015,.015)
  if (cut>4) for(const row of frames)for(const label of row[4])c.fillText(label[2])
  else for(let n=0;n<frames.length;n+=3)draw(n)
  fs.writeFileSync(path.join(cache,cut+'.keys.json'),JSON.stringify([...keys]))
}
