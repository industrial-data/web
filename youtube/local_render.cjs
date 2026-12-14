// Repaint the Blender editors' graphics at full resolution and typeset SRT
// cards for the sequencer. Every card has its own transparency and time range.
const {camera,cache} = require('./local_picture.cjs')
const {createCanvas} = require('@napi-rs/canvas')
const fs=require('node:fs'),path=require('node:path')
const {spawn}=require('node:child_process'), {once}=require('node:events')
const {languages,labels}=require('./graphics.json')
const [num,lang,mode]=process.argv.slice(2)
const cut=Number(num), index=languages.indexOf(lang), short=cut>3
if(index<0) throw Error(lang)
const frames=require(path.join(cache,num+'.json'))
const name=fs.readdirSync(path.join(__dirname,'films')).find(n=>n.startsWith('0'+num+'-'))
const key=name+'.'+lang, folder=path.join(cache,'..',lang)
const cards=path.join(folder,'edit',name)
fs.mkdirSync(cards,{recursive:true})
const [w,h]=short?[1080,1920]:[1920,1080]
const face={ja:'Hiragino Sans',zh:'Hiragino Sans GB',hi:'Kohinoor Devanagari'}[lang]
const font=size=>face?'600 '+size+'px "'+face+'", "Titular"':size+'px "Fuerte"'
const comma=['es','fr','it','pt-br','de'].includes(lang)
const clean=s=>String(s).trim().replace(/\s+/g,' ')
function translate(raw) {
  let s=clean(raw)
  if (s==='A N I N D U S T R I A L A I F I L M') s='AN INDUSTRIAL AI FILM'
  if (s==='E A S T Q U A Y / F I L M I I I') s='EAST QUAY / FILM III'
  if (labels[s])return labels[s][index]
  if(/^\d+,\d{3}$/.test(s)) return Number(s.replace(',','')).toLocaleString(lang)
  if(s==='17.50')return '17:50'
  if(/^([+-−]?\d|r = )/.test(s)&&!s.includes('/10.')&&!s.startsWith('10.'))return comma?s.replace(/(\d)\.(?=\d)/g,'$1,'):s
  if(/^10\.\d+%?$/.test(s))return comma?s.replace('.',','):s
  if (/^(?:East Quay|IndustrialData\.org|Elena Marín|Ruth Shaw|Tom Ellis|Maya Ellis|Maya & Tom Ellis|Leo Grant|Maya Ellis • Leo Grant .+|Mowbray et al\..+|Vallerio, del Rio Chanona .+|Reaction Chemistry & Engineering .+|Digital Chemical Engineering .+|DOI .+|doi\.org\/.+|10\.\d+\/.+|Ind\. Eng\. Chem\. Res\..+|J\. Process Control .+|Arzac-Garmendia et al\..+|(?:OC|TempC?|FlowC|PressureC|T|EQ \/ |PT )\d+|VapourPressure|(?:FlowC1|Temp1) \(.+\)|Δ PressureC1|std m³\/h)$/i.test(s))return s
  if (/[A-Za-z]{2}/.test(s))throw Error('Missing translation: '+s)
  return s
}

function bind(ctx) {
  const paint=ctx.fillText.bind(ctx)
  ctx.fillText=(raw,x,y,limit=w,outline)=>{
    const text=translate(raw)
    const source=ctx.font, size=parseFloat(source.match(/([\d.]+)px/)[1])
    const original=ctx.measureText(String(raw)).width
    ctx.save()
    ctx.font=face?font(size):size+'px '+(/Mono/.test(source)?'Mono':/Normal/.test(source)?'Normal':'Fuerte')
    ctx.letterSpacing='0px'
    const align=ctx.textAlign
    if(x>0) limit=Math.min(limit,(align==='right'?x:align==='center'?2*Math.min(x,w-x):w-x)-16)
    if(cut<5&&x!==0)limit=Math.min(limit,Math.max(108,original*1.18+18))
    if(cut>=5 && size>55 && ctx.measureText(text).width>limit)
      ctx.font=font(Math.max(size*.73,size*limit/ctx.measureText(text).width))
    if(outline)ctx.strokeText(text,x,y,limit)
    paint(text,x,y,Math.max(1,limit))
    ctx.restore()
  }
}
function time(s){
  const [hr,min,sec]=s.replace(',','.').split(':').map(Number)
  return Math.round((hr*3600+min*60+sec)*24)
}
function caption(message,n,frame) {
  const cv=createCanvas(w,short?292:128), c=cv.getContext('2d')
  const max=short?856:1750, mid=short?509:960
  const seg=new Intl.Segmenter(lang,{granularity:'grapheme'})
  const chars=/^(ja|zh)$/.test(lang)
  const words=chars?[...seg.segment(message)].map(x=>x.segment):message.split(' ')
  const lines=[]
  let size=short?55:44
  for(;size>=25;size--){
    c.font=font(size)
    lines.length=0
    let row=''
    for(const word of words){
      const next=row+(chars||!row?'':' ')+word
      if(row&&c.measureText(next).width>max&&!/^[、。，！？：」）》]/.test(word)) {
        lines.push(row)
        row=word
      }else row=next
    }
    if(row)lines.push(row)
    if(lines.length<=(short?3:2) && lines.every(s=>c.measureText(s).width<=max+10))break
  }
  if(size<25)throw Error('Long cue '+message)
  const step=Math.round(size*(lang==='hi'?1.35:1.23))
  const height=lines.length*step
  const widest=Math.ceil(Math.max(...lines.map(s=>c.measureText(s).width)))
  const center=short?146:61
  if(short){
    c.fillStyle='rgba(2,12,23,.9)'
    c.beginPath()
    c.roundRect(mid-widest/2-26,center-height/2-15,widest+52,height+30,17)
    c.fill()
  }
  c.fillStyle='#fffaf0'
  c.textAlign='center'
  c.textBaseline='middle'
  lines.forEach((s,j)=>c.fillText(s,mid,center+(j-(lines.length-1)/2)*step,max))
  const file=String(n).padStart(3,'0')+'.png'
  fs.writeFileSync(path.join(cards,file),cv.toBuffer('image/png'))
  // Short I finishes with a research card extending below the usual safe band.
  const y=!short?952:cut===4&&frame<101.5*24?1320:cut===4?1550:1480
  return {file,message,y,size}
}
const srt=path.join(__dirname,'films',name,name.slice(3)+'.'+lang+'.srt')
const cues=fs.readFileSync(srt,'utf8').trim().split(/\r?\n\r?\n/).map((text,j)=>{
  const [id,clock,...lines]=text.split(/\r?\n/)
  const [a,b]=clock.split(' --> ').map(time)
  if(+id!==j+1||a>=b||b>frames.length)throw Error(text)
  return {a,b,...caption(lines.join(' '),j+1,a)}
})
fs.writeFileSync(path.join(cards,'cues.json'),JSON.stringify(cues))
console.log(key,cues.length,'cues, min size',Math.min(...cues.map(c=>c.size)))
async function render(){
  const {cv,draw}=camera(cut,frames,false,lang)
  bind(cv.getContext('2d'))
  const target=path.join(cards,'picture.mp4')
  if(mode==='proof'){
    const {loadImage}=require('@napi-rs/canvas')
    const shots=[...new Set(frames.map(f=>f[0]))]
    const cols=short?7:5, width=short?200:330, height=Math.round(width*h/w)
    const sheet=createCanvas(cols*width,Math.ceil(shots.length/cols)*height)
    const p=sheet.getContext('2d')
    for(const [j,shot] of shots.entries()){
      const n=Math.floor(.38*frames.findIndex(f=>f[0]===shot)+.62*frames.findLastIndex(f=>f[0]===shot))
      draw(n)
      const cue=cues.find(({a,b})=>n>=a&&n<b)
      if(cue)cv.getContext('2d').drawImage(await loadImage(path.join(cards,cue.file)),0,cue.y)
      p.drawImage(cv,j%cols*width,Math.floor(j/cols)*height,width,height)
    }
    fs.writeFileSync(path.join(cards,'proof.jpg'),sheet.toBuffer('image/jpeg',91))
    return
  }
  const {loadImage}=require('@napi-rs/canvas')
  const ctx=cv.getContext('2d')
  let j=0, card, previous
  const tmp=path.join(cards,'partial.mp4')
  const encoder=process.env.METAL_ENCODE
    ? ['-c:v','h264_videotoolbox','-b:v','10M','-profile:v','high']
    : ['-c:v','libx264','-preset','veryfast','-threads','3','-crf','16']
  const ff=spawn(process.env.FFMPEG||'ffmpeg',['-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',w+'x'+h,'-r','24','-i','-','-filter_threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an',...encoder,'-g','48','-movie_timescale','24000',tmp],{stdio:['pipe','ignore','inherit']})
  const done=once(ff,'close')
  try {
    for(let n=0;n<frames.length;n++){
      draw(n)
      while(j<cues.length && n>=cues[j].b)j++
      const cue=cues[j]
      if(cue && n>=cue.a){
        if(previous!==cue){
          card=await loadImage(path.join(cards,cue.file))
          previous=cue
        }
        ctx.save()
        ctx.resetTransform()
        ctx.globalAlpha=1
        ctx.globalCompositeOperation='source-over'
        ctx.drawImage(card,0,cue.y)
        ctx.restore()
      }
      if(!ff.stdin.write(cv.data()))await once(ff.stdin,'drain')
      if(n%600===0)console.log(key,n,new Date().toISOString())
    }
  }finally{ff.stdin.end()}
  if((await done)[0]) throw Error(key)
  fs.writeFileSync(path.join(cards,'burned.json'),JSON.stringify(cues))
  fs.renameSync(tmp,target)
  console.log(key,'ready',new Date().toISOString())
}
if(mode!=='cards')render().catch(e=>{console.error(e);process.exitCode=1})
