/* Frame compositor. Input from encode.py is a frame index and, for moving cameras,
   one decoded Three.js frame. All graphics use 1920 × 810 scope coordinates. */
const fs=require('fs')
const {createCanvas,ImageData}=require('@napi-rs/canvas')
require('../work/fonts.cjs')
const data=require('./data.json'),runs=data.runs, timeline=require('./timeline.json')
const cues=require('../work/cues.json'),W=1920,H=810,plate=require.main===module?createCanvas(W,1080):createCanvas(W/2,540),p=plate.getContext('2d')
const backing=createCanvas(1536,648),bp=backing.getContext('2d')
const ink='#f8f6ea', mint='#7fe7da', gold='#ffc275', dim='#b3cbd2', red='#ff8975', sky='#9bbdfc',grid='#436070',black='#05131f'
const cap=(x)=>Math.min(1,Math.max(0,x)),lerp=(x,y,k)=>x+(y-x)*k
function ease(t,a=0,b=1){let u=cap((t-a)/(b-a));return u*u*(3-2*u)}
function alpha(a,fn){p.save();p.globalAlpha*=cap(a);fn();p.restore()}
function rect(x,y,w,h,c){p.fillStyle=c;p.fillRect(x,y,w,h)}
function font(size,face='Fuerte'){p.font=size+'px '+face}
function text(s,x,y,size,c=ink,face='Fuerte',align='left',maxW=1850){
  font(size,face);p.fillStyle=c;p.textAlign=align;p.textBaseline='alphabetic'
  const width=p.measureText(s).width*1.0,d=Math.min(width,maxW)
  const left=x-(align==='right'?d:align==='center'?d/2:0)
  if((x!==0&&(left<-1||left+d>W+1))||width>maxW*1.065)throw Error([s,width,maxW,left,x,y].join(' '))
  p.fillText(s,x,y,maxW)
}
function mono(s,x,y,size=26,c=mint,align='left'){text(s,x,y,size,c,'Mono',align)}
function path(points,col,w=2,dash=[]){
  p.beginPath();p.strokeStyle=col;p.lineWidth=w;p.setLineDash(dash);p.lineJoin='round';p.lineCap='round'
  let jump=true
  for(const pt of points){if(!pt){jump=true;continue}if(jump)p.moveTo(...pt);else p.lineTo(...pt);jump=false}
  p.stroke();p.setLineDash([])
}
function dot(x,y,r,c){p.fillStyle=c;p.beginPath();p.arc(x,y,r,0,Math.PI*2);p.fill()}
function gradient(x1,y1,x2,y2,colors){
  const g=p.createLinearGradient(x1,y1,x2,y2);colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));return g
}
function panel(a=.945){
  rect(0,0,W,H,'rgba(3,16,27,'+a+')')
  rect(0,0,W,H,gradient(0,0,W,H,['#10455748','#10354717','#02090f57']))
}
function heading(section,title,right=''){
  mono(section,102,83,27);mono(right,1818,83,26,gold,'right')
  text(title,100,163,55)
  rect(102,195,1714,2,'#34525f')
}
function lower(a,b,right=false){
  const x=right?1810:110,align=right?'right':'left'
  rect(0,402,W,408,gradient(0,402,0,810,['#04101b00','#04101b66','#04101be8']))
  text(a,x,661,60,ink,'Fuerte',align)
  mono(b,x,717,26,mint,align)
}
function axes(x,y,w,h,ticks,yfn){
  for(const v of ticks){
    const Y=yfn(v);path([[x,Y],[x+w,Y]],grid,1.35)
    mono(String(v),x-24,Y+10,27,dim,'right')
  }
}
function assay(t){
  panel();heading('EAST QUAY    /    LABORATORY','Solvent left in the solids','FINAL ASSAY   /   %')
  const X=i=>165+(i-1)*1590/70,Y=y=>655-(y-4)*231
  axes(165,239,1590,416,[4,4.5,5,5.5],Y)
  const n=Math.floor(71*ease(t,75.12,78.61))
  for(let i of [1,10,20,30,40,50,60,71])mono(String(i),X(i),707,27,dim,'center')
  mono('BATCH',960,757,25,dim,'center')
  if(n>61)rect(X(62)-11,221,231,446,'#fcaf4623')
  for(let i=0;i<n;i++){
    const r=runs[i],x=X(r.id),y=Y(r.solvent),col=i>=61?gold:mint
    if(i>0)path([[X(i),Y(runs[i-1].solvent)],[x,y]],col,2.25)
    dot(x,y,6.6,col)
  }
  alpha(ease(t,78,78.75),()=>{
    text('10 in a row',X(61)-42,289,41,gold,'Fuerte','right')
    mono('HIGH SOLVENT',X(61)-42,332,25,ink,'right')
    path([[X(61)-25,301],[X(62),301]],gold,2)
  })
}
const stages=['Break up cake','Heat','Cool'],colors=[mint,gold,sky],examples=[12,71,34].map(i=>runs[i-1])
function temperatures(t,aligned){
  panel();heading('DRYER TEMPERATURE    /    °C',aligned?'Same phase, same point in the cycle':'Seventy-one runs on the clock',aligned?'31 POSITIONS PER PHASE':'ELAPSED TIME   /   MIN')
  const x=186,y=650,w=1550,X=v=>x+w*v,Y=v=>y-4.1*v
  axes(x,240,w,410,[0,20,40,60,80,100],Y)
  if(aligned)stages.forEach((s,j)=>{
    rect(X(j/3),228,w/3,429,colors[j]+'13')
    text(s,X((j+.5)/3),718,32,colors[j],'Fuerte','center')
    if(j)path([[X(j/3),228],[X(j/3),657]],colors[j],2,[7,9])
  })
  else for(let j=0;j<=200;j+=25)mono(String(j),X(j/200),710,27,dim,'center')
  const draw=(r,c,line)=>{
    if(!aligned)path(r.temperature.map((v,i)=>v==null?null:[X(i/200),Y(v)]),c,line)
    else r.alignedTemp.forEach((a,j)=>path(a.map((v,i)=>[X((j+i/30)/3),Y(v)]),c,line))
  }
  let n=aligned?71:Math.ceil(71*ease(t,81.38,84.07))
  runs.slice(0,n).forEach(r=>draw(r,'#81e1e745',1.85))
  examples.forEach((r,j)=>draw(r,[mint,gold,sky][j],4.3))
  if(aligned){
    let x0=X(.5)
    alpha(ease(t,116.2,117.6),()=>{
      path([[x0,240],[x0,651]],ink,2.6,[6,9])
      mono('50%',x0+15,614,27,ink)
    })
    alpha(ease(t,119.35,120.1),()=>mono('ACTUAL DURATIONS RETAINED SEPARATELY',960,777,24,ink,'center'))
  }
}
function clocks(t){
  const align=ease(t,110.95,114.66), time=t<104.5
  panel()
  heading('BATCH RECORDS    /    PHASE EVENTS',time?(t<94.5?'Three batches, three different durations':'Minute 70 falls in three different phases'):'Line up the phase changes',time?'ELAPSED TIME   /   MIN':'AUTOMATION TRIGGERS')
  const X=v=>315+v*1265
  if(align<.5)alpha(1-2*align,()=>{for(let m of [0,25,50,75,100,125,150,175,200]){
    mono(String(m),X(m/200),714,26,dim,'center')
    path([[X(m/200),254],[X(m/200),660]],grid,1.2)
  }})
  if(align>.5)alpha(2*align-1,()=>stages.forEach((s,j)=>text(s,X((j+.5)/3),721,32,colors[j],'Fuerte','center')))
  const stop=ease(t,92.63,95.25),mark=X(stop*70/200)
  examples.forEach((r,i)=>{
    const y=275+i*148,bd=r.bounds
    mono('BATCH '+r.id,108,y+57,29,ink)
    mono(Math.floor(bd[3]/60)+'h '+String(bd[3]%60).padStart(2,'0')+'m',1815,y+57,31,ink,'right')
    for(let j=0;j<3;j++){
      const left=X(lerp(bd[j]/200,j/3,align)),right=X(lerp(bd[j+1]/200,(j+1)/3,align))
      const here=70>=bd[j]&&70<bd[j+1]
      alpha(here||!time?1:1-.77*stop,()=>{
        rect(left+1,y,right-left-2,89,colors[j]+'3d');rect(left+1,y,right-left-2,5,colors[j])
        let label=stages[j]
        if(j===0&&right-left<205)label='Break up'
        if(right-left>97)text(label,(left+right)/2,y+57,29,colors[j],'Fuerte','center')
      })
      if(!time&&j>0)alpha(ease(t,104.9+(j-1)*3.58,106.4+(j-1)*3.58),()=>{
        path([[left,y-16],[left,y+105]],ink,3);dot(left,y-14,6,ink)
      })
    }
  })
  if(time){
    alpha(ease(t,92.6,92.98),()=>{
      for(let y of [275,423,571]){
        path([[mark,y-21],[mark,y+12]],ink,3)
        dot(mark,y+9,6,ink)
        path([[mark,y+78],[mark,y+95]],ink,3)
      }
      mono(Math.round(stop*70)+' min',mark,244,28,ink,'center')
    })
    stages.forEach((s,j)=>{rect(525+j*341,756,24,9,colors[j]);text(s,563+j*341,770,27,colors[j])})
  }else mono('Each phase runs from 0 to 100% of its own duration',960,775,24,dim,'center')
}
// Use the original temperature samples. Alignment is for the preceding overlay only.
// Keep the gap at minutes 4–7 on the plot and omit missing observations from the fit.
const phaseExample=runs.find(r=>r.id===71)
const tempPhases=stages.map((name,j)=>{
  const start=phaseExample.bounds[j]
  const end=j===2?phaseExample.temperature.length:phaseExample.bounds[j+1]
  const values=phaseExample.temperature.slice(start,end)
  const valid=values.filter(Number.isFinite)
  const count=valid.length
  const mean=valid.reduce((sum,v)=>sum+v,0)/count
  const sd=Math.sqrt(valid.reduce((s,v)=>s+(v-mean)**2,0)/(count-1))
  const low=Math.min(...valid), high=Math.max(...valid)
  return {name,start,end:end-1,values,count,rows:[mean,low,high,sd,100*sd/mean]}
})
function stats(t){
  panel(.963)
  const times=[128.38,129.06,129.66,130.37,132.01]
  const names=['Average','Minimum','Maximum','Std. deviation','SD ÷ average']
  const compact=ease(t,127.59,128.39)
  const Wcol=472,x0=398,Y=v=>lerp(730,450,compact)*(1-v/100)+265*v/100
  const reveal=i=>ease(t,times[i],times[i]+.32)
  mono('BATCH 71    /    ORIGINAL READINGS',102,65,27)
  text('Dryer temperature by phase',100,137,56)
  alpha(ease(t,132.2,132.86),()=>{
    text('3 phases   ×   5 statistics   =   15 inputs',1813,126,37,gold,'Fuerte','right')
  })
  rect(102,164,1712,2,'#34525f')
  text('Phase',103,207,31,ink)
  text('Elapsed time',103,244,27,dim,'Normal')
  mono('°C',105,Y(50)+13,49,ink)
  for(const v of [0,20,40,60,80,100]){
    mono(String(v),x0-23,Y(v)+9,24,dim,'right')
    path([[x0,Y(v)],[1814,Y(v)]],grid,1.3)
  }
  tempPhases.forEach(({name,start,end,count,values,rows},j)=>{
    const col=colors[j],left=x0+j*Wcol,mid=left+Wcol/2
    const X=i=>left+23+(Wcol-46)*i/(values.length-1)
    const [mean,,,sd]=rows
    const open=ease(t,125.76+j*.61,126.78+j*.61)
    rect(left+2,166,Wcol-4,604,col+'0d')
    rect(left+2,166,Wcol-4,5,col)
    text(name,mid,207,34,col,'Fuerte','center')
    mono(start+'–'+end+' min  ·  '+count+' readings',mid,242,24,dim,'center')
    if(j)path([[left,173],[left,771]],'#6e8fa7',1.8)
    // The band spans one sample standard deviation on each side of the phase mean.
    alpha(reveal(3),()=>{
      const half=sd*reveal(3)
      rect(X(0),Y(mean+half),Wcol-46,Y(mean-half)-Y(mean+half),col+'32')
      for(const edge of [mean-half,mean+half])path([[X(0),Y(edge)],[X(values.length-1),Y(edge)]],col+'88',1.7)
    })
    alpha(reveal(0),()=>path([[X(0),Y(mean)],[X(values.length-1),Y(mean)]],ink,2.7,[9,7]))
    const pts=values.map((v,i)=>v==null?null:[X(i),Y(v)])
    const n=Math.ceil(values.length*open)
    path(pts.slice(0,n),col,4)
    for(const point of pts.slice(0,n))if(point)dot(...point,3.8,col)
    if(open>0&&open<1&&pts[n-1])dot(...pts[n-1],6.9,ink)
    for(const k of [1,2]){
      const [x,y]=pts[values.indexOf(rows[k])]
      alpha(reveal(k),()=>{
        const r=10+8*(1-ease(t,times[k]+.12,times[k]+.54))
        const direction=k===1?1:-1
        dot(x,y,r,ink);dot(x,y,r-3,black);dot(x,y,r-6,col)
        // The extra marker points in the same direction as the table icon.
        const h=y+direction*(r+4)
        path([[x-6,h],[x,h+direction*6],[x+6,h]],ink,2.5)
      })
    }
    rows.forEach((v,i)=>alpha(reveal(i),()=>{
      const y=514+58*i
      text(i===4?v.toFixed(1)+'%':v.toFixed(2)+' °C',mid,y,39,col,'Fuerte','center')
    }))
  })
  names.forEach((label,i)=>{
    const y=514+58*i
    const active=reveal(i)*(1-ease(t,times[i]+.45,times[i]+1.06))
    const ready=ease(t,128.28+i*.065,128.68+i*.065)
    alpha(Math.max(reveal(i),.42*ready),()=>{
      rect(100,y-42,1714,1.3,'#385566')
      alpha(active,()=>rect(100,y-41,1714,56,'#b1d5e51d'))
      if(i===0)path([[106,y-11],[156,y-11]],ink,2.8,[8,5])
      if(i===1||i===2){
        const d=i===1?1:-1
        path([[131,y-11-d*15],[131,y-11+d*12]],ink,3.2)
        path([[120,y-11+d*2],[131,y-11+d*13],[142,y-11+d*2]],ink,3.2)
      }
      if(i===3){
        rect(106,y-23,50,24,'#95c9d94c')
        for(const y1 of [y-23,y+1])path([[106,y1],[156,y1]],mint,1.8)
        path([[106,y-11],[156,y-11]],ink,2,[7,5])
      }
      if(i===4)mono('%',131,y+1,36,gold,'center')
      text(label,181,y,32,ink)
    })
  })
}
function matrix(t){
  panel();heading('PHASE SUMMARIES    /    MODEL INPUTS','One row for every batch','10 SIGNALS  ×  3 PHASES  ×  5 STATISTICS')
  const X=190,Y=278,h=5.75
  for(let j=0;j<3;j++){
    const x=X+j*451
    text(stages[j],x+217,252,31,colors[j],'Fuerte','center')
    // A structural diagram of the predictor table. No simulated measurements.
    for(let k=0;k<50;k++){
      const n=cap((t-135.64)*.96-(j*50+k)/50)
      for(let i=0;i<71*n;i++)rect(x+8.81*k,Y+h*i,6.85,h-1.6,colors[j]+(k%5===0?'ca':'76'))
    }
  }
  for(const i of [1,20,40,60,71])mono(String(i).padStart(2,'0'),155,Y+h*i,24,dim,'right')
  alpha(ease(t,140.8,142.2),()=>{
    mono('LAB  /  %',1680,252,25,ink,'center')
    runs.forEach((r,i)=>rect(1606,Y+i*h,(r.solvent-4)*113,h-1.5,i<61?mint:gold))
    text('5.28%',1610,741,32,gold)
  })
  mono('71 BATCHES',100,760,26,ink)
  text('150 columns',860,756,40,ink,'Fuerte','center')
}
function forest(t){
  panel();heading('RANDOM FOREST    /    FIRST PASS','Which summaries help predict solvent?','600 TREES')
  let arr=data.initial,m=arr[0][3]
  for(let i=0;i<150;i++){
    const v=arr[i][3]/m,h=(390*v)*ease(t,145.15+3*i/150,145.78+3*i/150)
    rect(110+i*11.37,674-h,8,h,i<6?gold:'#68bcbe')
  }
  mono('1',110,718,26,ink);mono('150',1807,718,26,ink,'right')
  mono('RANK BY MODEL IMPORTANCE    /    LINEAR SCALE',960,760,27,dim,'center')
}
function noise(t){
  panel();heading('SYNTHETIC SENSOR    /    NEGATIVE CONTROL','Give the noise the same test','BATCH 71')
  const r=runs.at(-1)
  stages.forEach((s,j)=>{
    const x=130+558*j,v=r.noise.slice(r.bounds[j],j===2?undefined:r.bounds[j+1])
    rect(x,310,542,283,colors[j]+'12')
    path([[x,452],[x+542,452]],grid)
    text(s,x+271,272,32,colors[j],'Fuerte','center')
    path(v.slice(0,Math.ceil(v.length*ease(t,164.07+j*.78,165.48+j*.78))).map((y,i)=>[x+i*542/(v.length-1),452-y*42]),colors[j],3.7)
  })
  alpha(ease(t,166.4,167.52),()=>text('5 statistics   ×   3 phases   =   15 noise columns',960,708,44,ink,'Fuerte','center'))
}
function rank(t){
  panel()
  heading('RANDOM FOREST    /    WITH NOISE','What beats random numbers?','SHARE OF MODEL IMPORTANCE')
  const x=863,w=46,y=260
  const mark=x+w*data.noise[3]
  const labels=['Torque variation / mean','Mean torque','Speed variation / mean','Mean speed','Torque variation','Speed variation','Strongest noise feature']
  const rows=[...data.rank.slice(0,6),data.noise]
  for(let i of [6,5,4,3,2,1,0]){
    const a=rows[i],Y=y+i*72
    const r=i===6?ease(t,169.5,170.8):ease(t,173.6+(5-i)*.54,174.41+(5-i)*.54)
    const col=i===6?red:i<2?gold:mint
    if(r>0)alpha(cap(r*3),()=>{
      text(labels[i],110,Y+10,33,col)
      text(a[2]==='Heat'?'Heat':'Break up',620,Y+9,29,dim,'Normal')
      rect(x,Y-14,w*a[3]*r,28,col)
      alpha(ease(r,.79,1),()=>mono(a[3].toFixed(2)+'%',x+w*a[3]+23,Y+10,29,col))
    })
  }
  alpha(ease(t,170.68,171.61),()=>path([[mark,y-32],[mark,y+460]],red,2,[7,7]))
  mono('VARIATION = STANDARD DEVIATION    /    150 PROCESS + 15 NOISE FEATURES',100,769,24,dim)
}
function tone(v){
  const k=cap((v-4.1)/1.5)
  return 'rgb('+[96+159*k,174+20*k,255-158*k].map(Math.round).join(',')+')'
}
function trace(t){
  const all=ease(t,203.3,205.56)
  panel(.94);heading('ALIGNED TORQUE    /    N·m',all>.5?'The pattern has exceptions':'Two batches, side by side',all>.5?'71 BATCHES':'PHASE AVERAGES BELOW')
  const X=(j,i)=>170+(j+i/30)*523,Y=v=>595-v*4.5
  axes(170,230,1569,360,[0,20,40,60,80],Y)
  stages.forEach((s,j)=>{
    rect(X(j,0),217,523,380,colors[j]+'0f')
    if(j)path([[X(j,0),216],[X(j,0),595]],dim,2,[7,9])
    text(s,X(j,15),647,32,colors[j],'Fuerte','center')
  })
  function draw(r,col,size){
    r.alignedTorque.forEach((vals,j)=>path(vals.map((v,i)=>[X(j,i),Y(v)]),col,size))
  }
  if(all>0)alpha(.5,()=>runs.slice(0,Math.ceil(all*71)).forEach(r=>draw(r,tone(r.solvent),1.85)))
  const pair=[runs[33],runs[68]]
  alpha(1-all*.68,()=>pair.forEach((r,j)=>draw(r,j?gold:sky,5)))
  if(all<1)alpha(1-all,()=>pair.forEach((r,j)=>{
    const y=701+j*49,col=j?gold:sky
    mono('BATCH '+r.id,101,y,26,col)
    mono(r.early.toFixed(1),X(0,15),y,29,col,'center')
    mono(r.heatStats[0].toFixed(1),X(1,15),y,29,col,'center')
    mono('FINAL SOLVENT   '+r.solvent.toFixed(2)+'%',1756,y,29,col,'right')
  }))
  if(all>0)alpha(all,()=>{
    mono('FINAL SOLVENT',405,740,26,ink)
    rect(845,718,565,18,gradient(845,0,1410,0,[tone(4.12),tone(5.53)]))
    mono('4.12%',814,740,26,sky,'right');mono('5.53%',1441,740,26,gold)
  })
}
function scatter(t){
  panel();heading('HEATING    /    71 BATCHES','Mean torque alone misses the relationship','PEARSON CORRELATION')
  const X=v=>175+(v-5)*35,Y=v=>651-(v-4)*231
  axes(175,235,1050,416,[4,4.5,5,5.5],Y)
  for(const a of [5,10,15,20,25,30,35])mono(String(a),X(a),704,26,dim,'center')
  mono('MEAN TORQUE   /   N·m',702,759,27,ink,'center')
  mono('FINAL SOLVENT   /   %',174,246,24,dim)
  const avg=a=>a.reduce((s,v)=>s+v,0)/a.length,xs=runs.map(r=>r.heatStats[0]),ys=runs.map(r=>r.solvent)
  const mx=avg(xs),my=avg(ys),slope=avg(xs.map((x,i)=>(x-mx)*(ys[i]-my)))/avg(xs.map(x=>(x-mx)**2))
  for(let i=0;i<71*ease(t,208,209.6);i++)dot(X(xs[i]),Y(ys[i]),7.5,tone(ys[i]))
  alpha(ease(t,209.45,210.4),()=>{
    path([5,35].map(x=>[X(x),Y(my+slope*(x-mx))]),ink,3)
    text('r = '+data.heatMeanR.toFixed(3),1518,446,70,gold,'Fuerte','center')
    text('Almost no linear trend',1518,517,32,dim,'Normal','center')
  })
}
function loop(t){
  panel();heading('CLOSED-LOOP CONTROL    /    ILLUSTRATION','Which came first?','TEMPERATURE CONTROL')
  const boxes=[[110,260,457,'Cake cools','Below target'],[731,260,457,'Controller','Calls for more heat'],[1352,260,457,'Jacket','Supplies heat']]
  for(const [j,[x,y,w,s,e]] of boxes.entries()){
    const k=ease(t,240.4+j*1.35,241.18+j*1.35)
    alpha(.28+.72*k,()=>{
      rect(x,y,w,164,'#143043');rect(x,y,w,5,colors[j])
      text(s,x+w/2,y+71,41,ink,'Fuerte','center');text(e,x+w/2,y+126,32,colors[j],'Normal','center')
    })
    if(j<2){
      const x0=x+w
      path([[x0,342],[x0+154,342]],dim,3);path([[x0+135,330],[x0+154,342],[x0+135,354]],dim,3)
      dot(x0+154*cap(((t-240.4)/1.35-j)%3),342,7,gold)
    }
  }
  alpha(ease(t,244.3,245.5),()=>{
    path([[1580,424],[1580,538],[338,538],[338,424]],mint,3)
    path([[325,443],[338,424],[351,443]],mint,3)
    rect(680,504,560,66,'#091c29');mono('MEASURE TEMPERATURE AGAIN',960,548,28,mint,'center')
  })
  alpha(ease(t,246.05,247.1),()=>{
    text(t<253.91?'A cold batch can prompt the controller to add heat.':'The recipe also changes several signals together.',960,705,42,ink,'Fuerte','center')
  })
}
function credits(t,type){
  panel(type==='moral'?.72:.90)
  mono('TEN HIGH    /    EAST QUAY    /    II',110,91,26,gold)
  text('IndustrialData.org',1810,93,35,ink,'Fuerte','right')
  rect(110,133,1700,2,'#829ea789')
  if(type==='moral'){
    text('AI can find a correlation.',109,260,63)
    text('Is it a cause or a consequence?',109,348,63,gold)
    text('Process engineers use first principles to decide what is safe to test.',110,472,43)
    text('Reducing waste saves money. More importantly, it protects the environment.',110,542,43)
    rect(110,626,1700,2,'#829ea789')
    mono('A DRAMATIZATION    /    71 RECORDED BATCHES',110,687,26,mint)
    text('The crew and trial decision are fictional. The dryer cutaway illustrates the process.',110,747,32,dim,'Normal')
  }else if(type==='chapter'){
    mono('01    /    PRINCIPAL REFERENCE    /    ROYAL SOCIETY OF CHEMISTRY',110,209,26)
    text('Industrial Data Science for Batch Reactor',110,286,54)
    text('Monitoring and Fault Detection',110,351,54)
    text('I. Imanol Arzac, Mattia Vallerio, Carlos Perez-Galvan and Francisco J. Navarro-Brull',110,418,34,dim,'Normal')
    text('Machine Learning and Hybrid Modelling for Reaction Engineering   ·   Chapter 15   ·   2023',110,475,34,dim,'Normal')
    mono('10.1039/BK9781837670178-00358',110,532,29,gold)
    mono('02    /    PREPRINT    /    FIGURE 8',110,619,26)
    text('Industrial Data Science for Batch Manufacturing Processes',110,680,43)
    mono('Arzac-Garmendia et al.    /    arXiv:2209.09660    /    2022',110,739,27,gold)
  }else{
    mono('03    /    INDUSTRIAL DRYER DATA    /    SALVADOR GARCÍA-MUÑOZ ET AL.',110,203,26)
    text('Troubleshooting of an Industrial Batch Process Using Multivariate Methods',110,267,40)
    mono('Ind. Eng. Chem. Res.   42   (2003)   3592–3601     /     10.1021/ie0300023',110,320,26,gold)
    mono('04    /    BATCH ALIGNMENT    /    SALVADOR GARCÍA-MUÑOZ ET AL.',110,404,26)
    text('Experiences in batch trajectory alignment for pharmaceutical process',110,463,40)
    text('improvement through multivariate latent variable modelling',110,516,40)
    mono('J. Process Control   21   (2011)   1370–1377     /     10.1016/j.jprocont.2011.07.013',110,574,26,gold)
    rect(110,615,1700,2,'#829ea789')
    text('Dryer records from pyphi via industrial-data/predictor-explainer',110,679,33,ink)
    text('Noise screening   ·   Vallerio, del Rio Chanona and Navarro-Brull   ·   10.1016/j.dche.2026.100290',110,734,30,dim,'Normal')
  }
}
function overlay(mode,t,dt,len){
  const fades=()=>ease(dt,0,.53)*ease(len-dt,0,.41)
  const ids={
    gate:['Maya & Tom Ellis','EAST QUAY    /    MAIN GATE'],
    monday:['Monday','08.00    /    FIRST SHIFT'],
    radio:['Ruth Shaw','PLANT MANAGER    /    RADIO'],
    unit:['Batch dryer','EAST QUAY    /    SOLIDS'],
    loading:['Dispatch','AWAITING LAB RELEASE'],
    engineers:['Tom Ellis','SENIOR PROCESS ENGINEER'],
    elena:['Elena Marín','PROCESS ENGINEER',true],
    maya:['Maya Ellis','FIRST DAY    /    APPRENTICE',true],
    river:['East Quay','END OF SHIFT'],column:['Last week, at the column','THREE POINTS    /    THE NOISE TEST'],
  }
  if(ids[mode])return alpha(fades(),()=>lower(...ids[mode]))
  switch(mode){
  case 'title':
    rect(0,0,W,H,'#03111d85')
    alpha(fades(),()=>{
      p.save();p.translate(960,410);p.scale(1+dt*.007,1+dt*.007)
      mono('EAST QUAY     /     FILM II',0,-169,32,mint,'center')
      p.letterSpacing='15px';text('TEN HIGH',0,35,154,ink,'Titular','center')
      p.letterSpacing='0px';mono('A SEQUEL TO THREE POINTS',0,129,30,gold,'center')
      text('IndustrialData.org',0,241,46,ink,'Fuerte','center')
      p.restore()
    });break
  case 'receiver':case 'cutaway':case 'drive':case 'early':
    rect(0,0,W,178,gradient(0,0,0,178,['#031421ef','#02132000']))
    mono('DRYER    /    ILLUSTRATIVE CUTAWAY',85,68,25,ink)
    if(mode==='receiver')lower('Solvent recovery','VAPOUR    /    CONDENSER    /    RECEIVER',true)
    if(mode==='drive')lower('Agitator torque','TWISTING MOMENT    /    N·m')
    if(mode==='early')lower('Mean torque','01    /    DEAGGLOMERATION')
    break
  case 'process':
    rect(0,515,W,295,gradient(0,515,0,810,['#03121c00','#03121cd4','#03121cf7']))
    ;['Deagglomeration','Heating','Cooling'].forEach((s,j)=>alpha(ease(dt,.36*j,.36*j+.63),()=>{
      text(s,108+j*600,725,45,ink);mono('0'+(j+1),110+j*600,666,25,colors[j])
    }));break
  case 'assays':assay(t);break
  case 'raw':case 'aligned':temperatures(t,mode==='aligned');break
  case 'clock':case 'align':clocks(t);break
  case 'stats':stats(t);break
  case 'matrix':matrix(t);break
  case 'forest':forest(t);break
  case 'noise':noise(t);break
  case 'rank':rank(t);break
  case 'heat':
    rect(0,0,1350,H,gradient(0,0,1350,0,['#061420ff','#061420d3','#06142000']))
    mono('02    /    HEATING',110,265,30,mint);text('Torque variation',106,358,67)
    text('relative to the mean',106,435,67)
    text('Standard deviation ÷ mean',111,535,41,gold);break
  case 'torque':trace(t);break
  case 'scatter':scatter(t);break
  case 'feedback':loop(t);break
  case 'monitor':
    panel();heading('SHIFT HANDOVER    /    PROPOSED MONITOR','Test the warning before relying on it','BATCH 71    /    REPLAY')
    stages.forEach((s,j)=>{
      const x=162+530*j
      rect(x,233,530,391,colors[j]+'15')
      text(s,x+265,692,33,colors[j],'Fuerte','center')
    })
    axes(162,233,1590,391,[0,20,40,60],v=>624-6*v)
    path(runs.at(-1).alignedTorque.flatMap((v,j)=>v.map((q,i)=>[162+530*(j+i/30),624-q*6])).filter(([x])=>x<=162+1590*ease(dt,0,3.69)),gold,5)
    mono('TORQUE   /   N·m     •     LABORATORY RELEASE REQUIRED',960,766,27,ink,'center')
    break
  case 'trial':
    panel(.72);heading('OPERATIONS    /    TRIAL PLAN','One supervised trial','PENDING APPROVAL')
    ;['Stay within the approved operating limits.','Measure residual solvent in the solids.','Track steam and waste per tonne.'].forEach((s,j)=>{
      alpha(ease(dt,j*1.65,j*1.65+.55),()=>{
        mono('0'+(j+1),115,331+j*146,36,gold);text(s,241,331+j*146,50)
      })
    });break
  case 'moral':case 'chapter':case 'studies':credits(t,mode);break
  case '':break
  default:throw Error(mode)
  }
}
function caption(t){
  const cue=cues.find(([a,b])=>t>=a&&t<b)
  if(!cue)return
  const [,,k,s]=cue,names={E:'ELENA',M:'RUTH',T:'TOM',A:'MAYA'}
  const who=names[k],color={E:mint,M:red,T:gold,A:sky}[k]
  font(24,'Mono');const w=p.measureText(who).width
  font(38,'Normal');const d=Math.min(p.measureText(s).width,1625)
  const x=(W-d-w-50)*.5
  mono(who,x,1019,24,color)
  rect(x+w+23,991,2,33,'#70888d')
  text(s,x+w+49,1020,38,'#f8f6f0','Normal','left',1625)
}
function sceneFrame(i,raw){
  const t=i/24,idx=timeline.findLastIndex(([at])=>Math.round(at*24)<=i)
  const [start,,mode]=timeline[idx],len=timeline[idx+1][0]-start,dt=t-start
  rect(0,0,W,1080,'#020507')
  p.save();p.translate(0,135);p.beginPath();p.rect(0,0,W,H);p.clip()
  bp.putImageData(new ImageData(raw,1536,648),0,0)
  p.drawImage(backing,0,0,W,H)
  overlay(mode,t,dt,len)
  p.restore()
  if(require.main===module)caption(t)
  if(t<1||t>370.68)alpha(1-ease(t,0,.94)*ease(372-t,0,1.32),()=>rect(0,0,W,1080,'#000'))
}
function read(buffer){
  let j=0
  while(j<buffer.length){
    const n=fs.readSync(0,buffer,j,buffer.length-j)
    if(!n)throw Error('Missing input frame')
    j+=n
  }
}
function main(){
  const frames=JSON.parse(process.argv[2])
  const raw=new Uint8ClampedArray(1536*648*4)
  for(const i of frames){
    read(raw)
    sceneFrame(i,raw)
    if(process.argv[3]==='stills')fs.writeFileSync('work/review/f'+i+'.jpg',plate.toBuffer('image/jpeg',96))
    else{
      const data=plate.data()
      for(let j=0;j<data.length;)j+=fs.writeSync(1,data,j,data.length-j)
    }
  }
}
if(require.main===module)main()
else {
  p.scale(.5,.5)
  module.exports={canvas:plate,context:p,timeline,draw:sceneFrame}
}
