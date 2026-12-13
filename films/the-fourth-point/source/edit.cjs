/* Frame compositor. Input from encode.py is a frame index and, for moving cameras,
   one decoded Three.js frame. All graphics use 1920 × 810 scope coordinates. */
const fs=require('fs')
const {createCanvas,ImageData}=require('@napi-rs/canvas')
require('../work/fonts.cjs')
const data=require('./results.json'),timeline=require('./timeline.json')
const {rsm,bayes}=require('../../../scripts/figure_data/noise-film.json')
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
const middle=(s,x,y,px,c=ink,face='Fuerte')=>text(s,x,y,px,c,face,'center')
function circle(x,y,r,c,w=3){p.strokeStyle=c;p.lineWidth=w;p.beginPath();p.arc(x,y,r,0,Math.PI*2);p.stroke()}
function panel(a=.91){
  rect(0,0,W,H,'rgba(3,16,27,'+a+')')
  rect(0,0,W,H,gradient(0,0,W,H,['#10455762','#10354717','#02090f57']))
}
function heading(section,title,right=''){
  mono(section,102,83,27);mono(right,1818,83,26,gold,'right')
  text(title,100,163,55)
  rect(102,195,1714,2,'#34525f')
}
function lower(a,b,right=false,color=mint){
  const x=right?1810:110,align=right?'right':'left'
  rect(0,380,W,430,gradient(0,400,0,810,['#04101b00','#04101b65','#04101bf1']))
  text(a,x,661,59,ink,'Fuerte',align)
  mono(b,x,717,28,color,align)
}
function seal(s,sub,x=126,y=132){
  let w=Math.max(s.length*18.7,sub.length*16.3)+66
  rect(x,y,w,124,'#041520e9');rect(x,y,6,124,gold)
  mono(s,x+35,y+51,31,gold);mono(sub,x+35,y+94,25,ink)
}
function composeTitle(dt,len){
  panel(.55)
  const k=ease(dt,0,1.52)
  middle('E A S T   Q U A Y       /       F I L M   I I I',960,221,31,mint,'Mono')
  middle('THE FOURTH POINT',960,448,143,ink,'Titular')
  path([[960-746*k,516],[960+746*k,516]],gold,3)
  for(let i=0;i<4;i++){dot(900+i*40,516,14,black);circle(900+i*40,516,9,gold);if(i<3)dot(900+i*40,516,8,gold)}
  middle('IndustrialData.org',960,624,38,ink,'Normal')
}
function fixed(mode,dt,len){
  panel()
  const first=mode==='design',last=mode==='curve'
  heading('01    /    DESIGN OF EXPERIMENTS',first?'A plan made in advance':last?'What happens in the middle?':'Why repeat a setting?','I-OPTIMAL    /    16 RUNS')
  const X=x=>700+x*123,Y=y=>458-y*86
  for(let x of [-3,0,3]){path([[X(x),246],[X(x),668]],grid,2);mono(['low','mid','high'][1+x/3],X(x),705,26,dim,'center')}
  for(let y of [-2,0,2]){path([[248,Y(y)],[1151,Y(y)]],grid,2);mono(['low','mid','high'][1+y/2],218,Y(y)+8,26,dim,'right')}
  middle('X1    /    FLOW',700,764,28,mint,'Mono')
  p.save();p.translate(97,461);p.rotate(-Math.PI/2);middle('X2    /    TEMPERATURE',0,0,28,mint,'Mono');p.restore()
  const focus=!first&&!last&&dt>3
  if(focus){
    for(let x of [-3,3])path([[X(x),Y(-2)],[X(x),Y(2)]],gold,5,[9,14])
  }
  if(last){
    const pts=Array.from({length:101},(_,i)=>[X(-3+i*.06),Y(0)-105*(1-(i/50-1)**2)*ease(dt,.1,1.7)])
    path(pts,gold,5)
  }
  let count=0
  rsm.sites.forEach(([x,y,n],i)=>{
    const hi=focus?x*y!==0:last?y===0:n>1
    const a=first?ease(dt,1.67+i*.37,2.13+i*.37):1
    if(a>.45)count+=n
    alpha(a,()=>{
      const c=hi?gold:mint
      dot(X(x),Y(y),32,black);circle(X(x),Y(y),32,c,3)
      if(n>1)circle(X(x),Y(y),41,c+'88',2)
      middle(''+n,X(x),Y(y)+12,34,c)
    })
  })
  const x=1284
  mono(first?'RUNS PLANNED':last?'CURVATURE':focus?'INTERACTION':'RUNS AT ONE LOCATION',x,287,26,gold)
  text(first?String(count).padStart(2,'0'):last?'A bend?':focus?'Corners':'4 at centre',x,403,83)
  const copy=first?['Nine positions in','this two-axis view.','Some overlap.']:last?['Check the centre','against the line','between the ends.']:focus?['Compare the effect','of heat at low','and high flow.']:['Check variation','when a setting','is repeated.']
  copy.forEach((s,j)=>text(s,x,505+j*53,41,dim,'Normal'))
  mono(last?'SCHEMATIC':'NUMBER = RUN COUNT',x,730,25,mint)
}
function three(dt,len,loop){
  panel(.73)
  heading('02    /    ACTIVE LEARNING',loop?'Let the results guide the next trial':'Keep one trial in reserve','PILOT    /    FOUR TRIALS')
  const labels=loop?['Measure','Fit the map','Choose','Repeat']:['Set point 1','Set point 2','Set point 3','Open']
  for(let j=0;j<4;j++){
    const a=ease(dt,.13+j*.33,.56+j*.33)
    const x=309+j*433,c=j===3?gold:mint
    alpha(a,()=>{
      if(j)path([[x-336,432],[x-98,432]],grid,3,[8,11])
      circle(x,432,82,c,4);dot(x,432,72,black)
      middle(j===3&&!loop?'?':String(j+1),x,460,79,c)
      middle(labels[j],x,612,48,ink)
    })
  }
}
function noise(dt,network){
  panel(.87)
  heading('03    /    A REFERENCE FOR CHANCE',network?'Give the network a made-up input':'What does a fake sensor measure?',network?'NEURAL NETWORK    /    SCHEMATIC':'THE COLUMN    /    RECALL')
  const colors=[mint,sky,gold]
  if(!network){
    ;['Flow','Temperature','Random input'].forEach((s,j)=>{
      const y=321+j*165
      text(s,106,y+16,44,colors[j])
      path([[531,y],[1790,y]],grid)
      path(Array.from({length:152},(_,i)=>{
        const k=i+dt*9
        return [530+8.32*i,y+(j===2?54*Math.sin(5.71*i+Math.cos(i*98)*4+dt*1.6):37*Math.sin(k/(10+j*5)+j)+11*Math.cos(k*.33+j)+5*Math.cos(k*1.412))]
      }),colors[j],4)
    })
    mono('ILLUSTRATIVE SIGNALS',1790,762,24,dim,'right')
    return
  }
  const layers=[[571,3],[924,5],[1266,4],[1662,1]]
  const point=(j,k)=>[layers[j][0],483+(k-(layers[j][1]-1)/2)*(j===0?153:100)]
  for(let l=0;l<3;l++)for(let i=0;i<layers[l][1];i++)for(let j=0;j<layers[l+1][1];j++){
    const a=point(l,i),b=point(l+1,j),c=l===0&&i===2?gold:mint
    path([a,b],c+'60',2.6)
    const f=(dt*.76+.234*i+.112*j+.32*l)%1
    dot(lerp(a[0],b[0],f),lerp(a[1],b[1],f),5.5,c)
  }
  layers.forEach(([,n],l)=>{
    for(let i=0;i<n;i++){
      const a=point(l,i),c=l===0&&i===2?gold:mint
      dot(...a,25,black);circle(...a,24,c,3);dot(...a,8+5*Math.sin(i+3*dt+l),c)
      if(!l)text(['Flow','Temperature','Random input'][i],106,a[1]+13,42,c)
    }
  })
  middle('Prediction',1662,584,37)
}
function draws(dt,mode){
  panel(.93)
  const intro=mode==='fits'
  heading('PAPER    /    FIGURE 14',intro?'Refit the same sixteen runs':'How often did noise rank above X2?','RANDOM FOREST    /    I-OPTIMAL')
  const n=intro?Math.floor(1000*ease(dt,.25,4.35)):1000
  if(intro){
    for(let k=0;k<n;k++){
      const x=130+(k%50)*21,y=288+Math.floor(k/50)*21
      dot(x,y,6.65,data.differences[k]<0?gold:mint)
    }
    text(n.toLocaleString('en-US'),1266,415,121)
    mono('FOREST FITS',1273,474,30,mint)
    text('One dot per fit',1273,593,39,dim,'Normal')
    mono('GOLD    /    NOISE BEAT X2',110,761,26,gold)
  }else{
    const X=d=>859+9.2*d
    const heights=new Map(),progress=ease(dt,0,3.8)
    for(let d of data.differences.slice(0,Math.ceil(progress*n))){
      const bin=Math.floor(d/2),j=heights.get(bin)||0
      heights.set(bin,j+1);dot(X(2*bin+1),646-5.77*j,3.12,d<0?gold:mint)
    }
    path([[X(0),272],[X(0),658]],ink,2,[7,9]);path([[105,656],[1620,656]],grid,2)
    for(let x of [-80,-60,-40,-20,0,20,40,60,80])mono((x>0?'+':'')+x,X(x),698,25,dim,'center')
    mono('X2 IMPORTANCE MINUS RANDOM IMPORTANCE    /    PERCENTAGE POINTS',884,764,25,ink,'center')
    text('60',173,389,97,gold);text('940',900,389,97,mint)
    mono('NOISE HIGHER',176,438,27,gold);mono('X2 HIGHER',904,438,27,mint)
  }
}
function scales(dt,mode){
  panel()
  if(mode==='scales'){
    heading('04    /    GAUSSIAN PROCESS','How quickly can the prediction change?','INPUTS ON COMPARABLE SCALES')
    for(let j=0;j<2;j++){
      const y=360+242*j,c=j?gold:mint
      text(j?'Long scale':'Short scale',109,y+12,49,c)
      path([[528,y],[1772,y]],grid,2)
      path(Array.from({length:260},(_,i)=>[529+4.74*i,y-61*Math.sin(i/(j?63:14)+dt*.43)]),c,5)
      const w=j?472:106
      path([[622,y+76],[622,y+87],[622+w,y+87],[622+w,y+76]],ink,3)
    }
    mono('ILLUSTRATION',1812,756,24,dim,'right')
    return
  }
  const frame=mode==='length'?Math.floor(9+15*ease(dt,.07,4.7)):Math.floor(24+26*ease(dt,.05,4))
  heading('PAPER    /    ONE SIMULATION','Length scales as trials accumulate','ROSENBROCK    /    PI     •     9 SEED POINTS')
  const X=i=>207+(i-9)/41*1165,Y=y=>633-182*(1+Math.log10(y))
  for(let v of [.1,1,10]){
    path([[201,Y(v)],[1376,Y(v)]],grid,2)
    mono(''+v,166,Y(v)+10,28,dim,'right')
  }
  for(let i of [9,20,30,40,50])mono(''+i,X(i),696,26,dim,'center')
  mono('EXPERIMENT NUMBER',791,761,26,mint,'center')
  for(let j of [2,1,0]){
    const c=[mint,sky,gold][j],a=bayes.rows.slice(8,frame).map(r=>[X(r[0]),Y(r[5+j])])
    path(a,c,5);dot(...a.at(-1),8.7,c)
    text(['X1','X2','X3  /  dummy'][j],1478,312+j*135,37,c)
    mono(bayes.rows[frame-1][5+j].toFixed(2),1478,364+j*135,36,ink)
  }
  mono('LOG SCALE',1478,754,25,dim)
}
// Orthographic camera on a sampled 3D surface. Paint from far to near and
// show measured points as vertical pins distinct from the estimated surface.
function surface(mode,dt,len){
  const u=dt/len,update=mode==='update',uncertain=mode==='uncertain'
  const truth=mode==='end',show=mode==='exploit'
  panel(.936)
  const title=truth?'The response behind the story':update?'Refit with the fourth result':show?'Search near sample two':uncertain?'Where the model is least certain':'Three measurements, one rough map'
  heading(truth?'EAST QUAY    /    AFTER THE TRIAL':'PILOT    /    FILM SIMULATION',title,truth?'ROSENBROCK    /    BENCHMARK':'GAUSSIAN PROCESS    /    ESTIMATE')
  const amount=update?ease(dt,.25,1.94):0
  const theta=.382+.123*Math.sin(u*2.03+(uncertain?1.83:show?3.5:0))
  const C=Math.cos(theta),S=Math.sin(theta)
  const project=(x,y,h)=>[730+224*(x*C+(y-1)*S),589+53*(x*S-(y-1)*C)-h]
  function z(x,y){return 1/(1+Math.log10(1+((1-x)**2)/100+(y-x*x)**2))}
  const height=v=>truth?(v-.35)*223:(v-.54)*407
  const map=(i,j)=>{
    let idx=i+j*41
    const [v,s]=data.prior[idx]
    return [lerp(v,data.updated[idx][0],amount),lerp(s,data.updated[idx][1],amount)]
  }
  const tone=(v,s)=>{
    const k=cap((v-(truth?.38:.57))/(truth?.62:.315))
    const color=k<.67?[20+34*k,65+184*k,92+134*k]:[43+617*(k-.67),188+61*(k-.67),181-324*(k-.67)]
    return 'rgb('+color.map(a=>Math.round(lerp(a,235,(uncertain||mode==='map')?ease(s,.55,.994)*.87:0))).join(',')+')'
  }
  for(let j=40;j>=0;j-=4){
    path([project(-2,-1+j*.1,0),project(2,-1+j*.1,0)],grid,1.3)
    path([project(-2+j*.1,-1,0),project(-2+j*.1,3,0)],grid,1.3)
  }
  let pts=[]
  for(let j=40;j>=0;j--){
    let row=[]
    for(let i=0;i<41;i++){
      const x=-2+i*.1,y=-1+j*.1
      const [m,s]=truth?[z(x,y),0]:map(i,j)
      const h=height(m)
      row.push([...project(x,y,h),tone(m,s)])
    }
    if(pts.length){
      for(let i=0;i<40;i++){
        const a=[row[i],row[i+1],pts[i+1],pts[i]]
        p.beginPath()
        for(let pt of a)p.lineTo(pt[0],pt[1])
        p.closePath();p.fillStyle=a[0][2];p.fill()
        p.strokeStyle='#07233591';p.lineWidth=1.2;p.stroke()
      }
    }
    pts=row
  }
  const A=project(-.08,-1,0),B=project(2,1.1,0)
  middle('FLOW   /   X1',A[0],A[1]+57,25,mint,'Mono')
  middle('X2',B[0]+86,B[1]+54,25,mint,'Mono')
  let points=data.points.slice()
  if(update||truth)points.push([...data.candidates[data.chosen].slice(0,2),data.score])
  points.forEach(([x,y,v],j)=>{
    let [a,b]=project(x,y,height(v)),c=j===3?gold:ink
    let prog=update&&j===3?amount:mode==='map'?ease(dt,.2*j,.7+.2*j):1
    alpha(prog,()=>{
      if(show&&j===1){circle(a,b,37+11*Math.sin(5*dt),gold,5);circle(a,b,58+14*Math.sin(5*dt),gold+'88',3)}
      let top=b-(j===3?49:43)*prog,tx=a+(j===3?27:0)
      path([[a,b],[tx,top]],black,9);path([[a,b],[tx,top]],c,4);dot(a,b,8,c)
      dot(tx,top,22,black);circle(tx,top,21,c,3);middle(String(j+1),tx,top+9,26,c)
    })
  })
  const x=1396
  if(truth){
    text('Three points',x,320,49)
    text('to start.',x,381,49)
    text('Nine in the study.',x,466,39,mint)
    ;['The coating and','fourth trial were','created for this film.'].forEach((s,j)=>text(s,x,564+j*47,36,dim,'Normal'))
  }else if(uncertain){
    mono('PALE AREAS',x,340,29,gold)
    text('Greater',x,427,53)
    text('uncertainty',x,488,53)
    text('Far from a pin',x,592,36,dim,'Normal')
  }else{
    mono('MEASURED SCORE',x,305,27,gold)
    points.forEach((v,j)=>{
      const y=390+78*j,c=j===3||(!update&&j===1)?gold:ink
      mono('0'+(j+1),x,y,34,c);text(v[2].toFixed(2),x+117,y+1,49,c)
    })
    mono('X1   FLOW',x,688,24,mint);mono('X2   TEMPERATURE',x,732,24,mint)
  }
}
function candidates(dt,mode){
  panel()
  const labels=['Raise temperature','Lower temperature','Increase flow']
  heading('PILOT    /    LOCAL SEARCH',mode==='rank'?'Three possible moves':'Keep flow fixed, raise temperature','MODEL FORECAST    /    TARGET 0.90')
  const k=mode==='choice'?1:ease(dt,.2,1.35)
  data.candidates.forEach((r,j)=>{
    const y=317+j*142,c=j===data.chosen?gold:mint
    text(labels[j],111,y+14,43,c)
    rect(578,y-25,1000,49,'#18394a')
    rect(578,y-25,1000*r[2]*k,49,c)
    text(r[2].toFixed(2),1703,y+17,47,c)
  })
  path([[1478,234],[1478,669]],ink,3,[10,9])
  mono('EACH MOVE IS 0.5 IN CODED UNITS FROM SAMPLE 02',109,752,27,dim)
}
function credits(mode){
  panel(.82)
  const x=113
  if(mode==='paper'){
    mono('RESEARCH    /    DIGITAL CHEMICAL ENGINEERING    18    (2026)    100290',x,117,30,gold)
    text('All you need is noise',x,265,90)
    text('From feature selection to explainable industrial AI',x,351,57)
    text('Mattia Vallerio, Antonio del Rio Chanona and Francisco J. Navarro-Brull',x,466,44,mint,'Normal')
    mono('doi.org/10.1016/j.dche.2026.100290',x,545,33,ink)
    path([[x,603],[1795,603]],grid)
    text('Data adapted from the companion repository under CC BY 4.0.',x,681,37,dim,'Normal')
    text('The setting, review threshold and characters are fictional.',x,736,37,dim,'Normal')
  }else{
    mono('EAST QUAY    /    THE THIRD AND FINAL FILM',x,122,30,mint)
    text('The Fourth Point',x,253,93)
    text('Maya Ellis    •    Leo Grant    •    Elena Marín    •    Ruth Shaw    •    Tom Ellis',x,365,44,ink)
    text('3D animation in Three.js     /     Character meshes adapted from MakeHuman (CC0)',x,479,37,dim,'Normal')
    text('Synthetic English voices by Kokoro     /     Original music and sound design',x,537,37,dim,'Normal')
    path([[x,605],[1795,605]],grid)
    text('IndustrialData.org',x,706,56,gold)
  }
}
const lowerThirds={
  leo:['Leo Grant','INCOMING PROCESS ENGINEER',false],tom:['Tom Ellis','LAST SHIFT    /    38 YEARS AT EAST QUAY',true],
  ruth:['Ruth Shaw','PLANT MANAGER'],maya:['Maya Ellis','OPERATIONS LEAD'],elena:['Elena Marín','SENIOR ENGINEER',true],
  past:['The distillation column','253 RECORDED DATES'],budget:['Four pilot trials','MATERIAL REMAINING    /    NEW COATING'],
  target:['0.90 or higher','PILOT REVIEW    /    18.00',false,gold],seed:['9 starting points in the study','3 IN OUR PILOT EXAMPLE',false,gold],
  ten:['17.50','TEN MINUTES TO REVIEW',false,gold],hold:['Production on hold','NEXT    /    REPEAT AND VALIDATE',true],
  forecast:['0.81 forecast','TARGET    /    0.90',false,gold],win:['0.93 measured','SAMPLE 04    /    PILOT ONLY',true]
}
function overlay(mode,t,dt,len){
  if(!mode)return
  const op=ease(dt,-.06,.31)*ease(len-dt,0,.25)
  alpha(op,()=>{
    if(lowerThirds[mode])return lower(...lowerThirds[mode])
    switch(mode){
      case 'opening':mono('EAST QUAY    /    YEARS LATER',100,86,28,ink);break
      case 'title':composeTitle(dt,len);break
      case 'design':case 'replicate':case 'curve':fixed(mode,dt,len);break
      case 'three':case 'loop':three(dt,len,mode==='loop');break
      case 'first':case 'second':case 'third':{
        const i=['first','second','third'].indexOf(mode)
        seal('SAMPLE 0'+(i+1),'SCORE   '+data.points[i][2].toFixed(2),1463,74)
        break
      }
      case 'noise':case 'network':noise(dt,mode==='network');break
      case 'fits':case 'draws':draws(dt,mode);break
      case 'scales':case 'length':case 'long':scales(dt,mode);break
      case 'map':case 'uncertain':case 'exploit':case 'update':case 'end':surface(mode,dt,len);break
      case 'rank':case 'choice':candidates(dt,mode);break
      case 'search':
        rect(0,0,W,H,gradient(0,0,1530,0,['#031421f0','#021521c6','#02152100']))
        mono('AI SEARCH    /    SCANNED ARCHIVE',112,196,29,mint)
        text('Coating trial brief',107,303,66)
        alpha(ease(dt,.45,1.28),()=>{
          mono('ALIAS MATCH    /    PROJECT TIDE',112,404,28,dim)
          text('Cabinet 04',107,535,78,gold)
          text('Review criteria    /    Revision 04',109,615,43)
        });break
      case 'paper':case 'people':credits(mode);break
      default:throw Error(mode)
    }
  })
}
function caption(t){
  const cue=cues.find(([a,b])=>t>=a&&t<b)
  if(!cue)return
  const [,,k,s]=cue,names={E:'ELENA',M:'RUTH',T:'TOM',A:'MAYA',L:'LEO'}
  const who=names[k],color={E:mint,M:red,T:gold,A:sky,L:'#aad783'}[k]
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
  if(t<1||t>390.68)alpha(1-ease(t,0,.94)*ease(392-t,0,1.32),()=>rect(0,0,W,1080,'#000'))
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
