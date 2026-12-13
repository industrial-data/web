// Composite the translated set textures, graphics and camera moves at web resolution.
const fs=require('node:fs'),path=require('node:path')
const {spawn}=require('node:child_process'),{once}=require('node:events')
const {bindText}=require('./film_text.cjs')
const [film,work,...times]=process.argv.slice(2)
const short=film==='short'
const folder=path.join(__dirname,'../films',short?'three-points':film)
const {canvas,context,timeline,draw}=require(path.join(folder,short?'source/vertical/edit.cjs':'source/edit.cjs'))
bindText(context,film)
const bytes=4*(short?900*1600:1536*648)
const raw=new Uint8ClampedArray(bytes), buffer=Buffer.allocUnsafe(bytes*2)
const words=new Uint32Array(buffer.buffer,buffer.byteOffset,buffer.length/4)
const atlases=new Map()
function load(name){
  if(!atlases.has(name)){
    const data=fs.readFileSync('work/'+name+'.raw')
    if(data.length!==3072*3072*4)throw Error('Invalid screen texture '+name)
    atlases.set(name,data)
  }
  return atlases.get(name)
}
function read(fd,size){
  for(let n=0;n<size;){
    const len=fs.readSync(fd,buffer,n,size-n)
    if(!len)throw Error('Incomplete UV map')
    n+=len
  }
}
// Match the camera shader's two display gains and tone curve.
const lut=[1.04,.65].map(gain=>Uint8Array.from({length:256},(_,i)=>{
  const c=Math.max(0,i*gain/255-.027)
  return Math.round(255*Math.min(1,1.36*c/(.84+.53*c)))
}))
function project(fd,texture,frame,skip=false){
  if(fd===null)return
  read(fd,4)
  const length=words[0]
  read(fd,length*4)
  if(skip||!length)return
  const pixels=load(texture==='gauge0'&&frame>=46?'gauge1':texture)
  for(let j=0;j<length;){
    let out=words[j++]*4
    const count=words[j++]
    for(let k=0;k<count;k++){
      const uv=words[j++],u=uv&65535,v=uv>>>16
      const x=u>>4,y=v>>4,a=u&15,b=v&15,src=(y*3072+x)*4
      const tone=lut[y>=1536&&y<2304&&x<1536?1:0]
      for(let channel=0;channel<3;channel++){
        const s=src+channel
        const top=pixels[s]*(16-a)+pixels[s+4]*a
        const bottom=pixels[s+12288]*(16-a)+pixels[s+12292]*a
        raw[out+channel]=tone[(top*(16-b)+bottom*b+128)>>8]
      }
      out+=4
    }
  }
}
function openMap(name,firstFrame){
  const filename=path.join(work,'maps',name+'.uv')
  const map=fs.openSync(filename,'r')
  const length=fs.fstatSync(map).size
  const size=Math.min(length,16)
  fs.readSync(map,buffer,0,size,length-size)
  const texture=buffer.toString('latin1',0,size).match(/(pending|dials|gauge0|history|hold|early|plans|tests|last|done)\n$/)?.[1]
  if(!texture)throw Error('Unknown texture in '+filename)
  const fd=length===texture.length+1?null:map
  for(let i=0;i<firstFrame;i++)project(fd,texture,i,true)
  return {fd,texture,map}
}
function poster(name,frame){
  const {fd,texture,map}=openMap(name,frame)
  const input=fs.readFileSync(0)
  if(input.length!==bytes)throw Error('Missing poster frame')
  raw.set(input)
  project(fd,texture,frame)
  fs.closeSync(map)
  if(film==='ten-high'||film==='the-fourth-point'){
    process.stdout.write(raw)
    return
  }
  const {createCanvas,ImageData}=require('@napi-rs/canvas')
  const plate=createCanvas(short?900:1536,short?1600:648)
  plate.getContext('2d').putImageData(new ImageData(raw,plate.width,plate.height),0,0)
  const cover=createCanvas(short?540:1600,short?960:900), p=cover.getContext('2d')
  p.fillStyle='#010305'
  p.fillRect(0,0,cover.width,cover.height)
  p.drawImage(plate,0,short?0:112.5,cover.width,short?960:675)
  fs.writeFileSync('watch/'+(short?'short':'widescreen')+'.webp',cover.toBuffer('image/webp',90))
}
async function shot(j,start,end,preview){
  const [at,name,,offset=0]=timeline[j]
  const firstFrame=start-Math.round(at*24)+Math.round(offset*24)
  const {fd,texture,map}=openMap(name,firstFrame)
  const proc=spawn(process.env.FFMPEG,['-v','error','-threads','1','-ss',String(firstFrame/24),
    '-i',path.join(work,'clips',name+'.mp4'),'-frames:v',String(end-start),'-filter_threads','1',
    '-threads','1','-pix_fmt','rgba','-f','rawvideo','-'],{stdio:['ignore','pipe','inherit']})
  const done=once(proc,'exit')
  let part=0,i=start
  for await(const chunk of proc.stdout){
    for(let pos=0;pos<chunk.length;){
      const size=Math.min(bytes-part,chunk.length-pos)
      raw.set(chunk.subarray(pos,pos+size),part)
      part+=size;pos+=size
      if(part===bytes){
        project(fd,texture,firstFrame+i-start)
        draw(i,raw,j)
        if(preview)fs.writeFileSync('frame-'+i+'.jpg',canvas.toBuffer('image/jpeg',96))
        else if(!process.stdout.write(canvas.data())) await once(process.stdout,'drain')
        i++;part=0
      }
    }
  }
  fs.closeSync(map)
  if((await done)[0]!==0||i!==end||part)throw Error('Incomplete shot '+[name,i,end])
}
async function render(){
  if(times[0]==='poster')return poster(times[1],Number(times[2]))
  const cuts=timeline.map(row=>Math.round(row[0]*24))
  if(times.length){
    for(const t of times){
      const i=Math.round(Number(t)*24)
      await shot(cuts.findLastIndex(c=>c<=i),i,i+1,true)
    }
  }else{
    for(let j=0;j<cuts.length-1;j++){
      if(j%10===0)console.error(process.env.FILM_LANG,film,cuts[j]/24)
      await shot(j,cuts[j],cuts[j+1],false)
    }
  }
}
render().catch(e=>{console.error(e);process.exit(1)})
