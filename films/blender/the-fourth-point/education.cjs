// The same horizontal flow and vertical temperature axes persist across designs.
let renderTime=0
function axes(local) {
  const X=j=>625+343*j,Y=j=>476-183*j
  for(let j of [-1,0,1]){
    path([[X(j),261],[X(j),690]],grid,2)
    path([[222,Y(j)],[1028,Y(j)]],grid,2)
    mono(local?['Low','Mid','High'][1+j]:String(2*j),X(j),731,26,dim,'center')
    mono(local?['Low','Mid','High'][1+j]:String(1+2*j),195,Y(j)+8,26,dim,'right')
  }
  middle('FLOW   /   X1',625,780,25,mint,'Mono')
  p.save();p.translate(97,482);p.rotate(-Math.PI/2)
  middle('TEMPERATURE   /   X2',0,0,25,mint,'Mono');p.restore()
  path([[1108,248],[1108,742]],grid,2)
  return [X,Y]
}
function ringPin(x,y,label,c=mint,r=29) {
  dot(x,y,r+3,black);circle(x,y,r,c,3.4)
  middle(label,x,y+10,29,c)
}
function responsePlan(t) {
  panel(.973)
  const n=data.reduced.length, saved=data.design.length-n, available=data.budget
  const keep=t>=101.68
  heading('01    /    DESIGN OF EXPERIMENTS','A two-factor quadratic response surface',keep?n+' RUNS    /    NO REPEATS':'12 RUNS    /    9 SETTINGS')
  const [X,Y]=axes(true),x=1184
  const spread=ease(t,82,83.5)*(1-ease(t,86,86.6))
  for(let j of [-1,1])alpha(spread,()=>{
    path([[X(j),Y(-1)],[X(j),Y(1)]],gold,5,[10,13])
  })
  const budget=ease(t,100.86,101.53)
  data.design.slice(0,8).forEach(([a,b],j)=>{
    const u=ease(t,79.18+j*.44,79.81+j*.44)
    const col=j<4&&spread>.3?gold:mint
    alpha(u,()=>{dot(X(a),Y(b),19,black);circle(X(a),Y(b),20,col,3);dot(X(a),Y(b),10,col)})
  })
  const centre=ease(t,83.17,84.36)
  const check=ease(t,101.18,102.21)
  alpha(check,()=>{
    path([[X(-1)+24,Y(0)],[X(1)-24,Y(0)]],gold,3,[10,13])
    path([[X(0),Y(-1)-24],[X(0),Y(1)+24]],gold,3,[10,13])
  })
  alpha(centre,()=>{
    const k=ease(t,86.55,87.33)*(1-ease(t,93.1,93.65))
    circle(X(0),Y(0),54+k*9+check*6,gold+'66',3)
    ringPin(X(0),Y(0),String(keep?1:1+saved),gold,39)
  })
  mono(keep?'8 OUTER RUNS    +    1 CENTRE RUN':'8 OUTER RUNS    +    4 CENTRE RUNS',625,241,23,dim,'center')
  function section(a,b,fn){alpha(ease(t,a,a+.41)*(1-ease(t,b-.41,b)),fn)}
  section(78.68,86.61,()=>{
    mono('COVER THE RANGE',x,290,27,gold)
    text('4 corners',x,387,57)
    text('4 edge midpoints',x,463,57)
    alpha(centre,()=>text('4 centre runs',x,539,57,gold))
    alpha(spread,()=>{
      text('Does heat have the same',x,638,40,dim,'Normal')
      text('effect at both flows?',x,694,40,dim,'Normal')
    })
  })
  section(86.32,93.49,()=>{
    mono('REPEATABILITY',x,290,27,gold)
    text('Four centre runs',x,378,55)
    for(let i=0;i<4;i++)alpha(ease(t,86.68+i*.37,87.04+i*.37),()=>ringPin(x+46+132*i,456,String(i+1),gold,31))
    text('Hold both settings fixed.',x,564,41,dim,'Normal')
    text('Compare the scores.',x,622,41,dim,'Normal')
    text('Estimate run-to-run scatter.',x,703,38,gold)
  })
  section(93.19,100.99,()=>{
    mono('PILOT SCALE    /    STEADY STATE',x,290,26,gold)
    text('Precise sensors',x,385,55)
    text('Fresh calibration',x,462,55)
    alpha(ease(t,97.1,97.73),()=>{
      text('No disturbances',x,539,55)
      text('Low scatter is assumed.',x,661,38,gold)
    })
  })
  alpha(budget,()=>{
    mono(data.design.length+' PLANNED    −    '+saved+' REPEATS',x,284,27,gold)
    text('Keep one to check curvature.',x,360,41,ink,'Normal')
    path([[x,401],[1810,401]],grid,2)
    ;[[n,'in plan'],[available,'available'],[n-available,'short']].forEach(([n,s],i)=>{
      const y=484+i*111
      alpha(ease(t,102.08+i*1.10,102.56+i*1.10),()=>{
        text(String(n),x,y,64,i===2?gold:ink);text(s,x+88,y-6,43,i===2?gold:dim,'Normal')
        for(let j=0;j<+n;j++){
          const xp=x+328+34*j
          if(i===2){p.strokeStyle=gold;p.lineWidth=3;p.strokeRect(xp,y-36,24,24)}
          else rect(xp,y-36,24,24,i?mint:sky)
        }
      })
    })
  })
}
function triangle(t) {
  panel(.973)
  heading('02    /    ACTIVE LEARNING','Keep the fourth trial in reserve','PILOT    /    FOUR TRIALS')
  const [X,Y]=axes(false)
  const pts=data.points.map(([x,y])=>[X(x/2),Y((y-1)/2)])
  const x=1180
  mono('PLANNED SETTINGS',x,286,26,gold)
  const show=ease(t,117.1,119.12)
  alpha(show,()=>{
    p.beginPath()
    pts.forEach(a=>p.lineTo(...a))
    p.closePath();p.fillStyle='#7fe7da16';p.fill();path([...pts,pts[0]],mint+'ae',3,[11,9])
  })
  pts.forEach(([a,b],j)=>{
    alpha(ease(t,110+j*.76,110.72+j*.76),()=>ringPin(a,b,String(j+1)))
  })
  for(let i=0;i<4;i++){
    const xp=x+64+i*149,yp=383
    alpha(ease(t,110.06+i*.68,110.61+i*.68),()=>{
      if(i)path([[xp-105,yp],[xp-44,yp]],grid,3)
      ringPin(xp,yp,i===3?'?':String(i+1),i===3?gold:mint,38)
    })
  }
  const lines=['Measure three settings.','Fit a rough map.','Choose the next trial.','Measure it and refit.']
  lines.forEach((s,i)=>{
    const at=[112.25,119.35,120.5,121.93][i]
    alpha(ease(t,at,at+.55),()=>text(s,x,511+i*70,43,i===2?gold:ink,'Normal'))
  })
}
// Conditional prediction profiles redrawn from the supplied four-input example.
// Each section varies a single predictor with the other inputs held fixed.
function profile(dt) {
  panel(.967)
  heading('03    /    A REFERENCE FOR CHANCE','What does the network do with noise?','NEURAL NETWORK    /    ILLUSTRATION')
  mono('INPUTS',106,264,25,mint)
  mono('HIDDEN',515,264,25,mint,'center')
  mono('OUTPUT',719,264,25,mint,'center')
  const inputNames=['Pressure change','Flow','Temperature','Random noise']
  const col=[sky,mint,sky,gold]
  const nodes=[inputNames.map((s,i)=>[324,335+i*108]),[0,1,2].map(i=>[515,391+108*i]),[[719,499]]]
  const test=ease(dt,4.35,5.2)
  for(let l=0;l<2;l++)nodes[l].forEach((a,i)=>nodes[l+1].forEach((b,j)=>{
    const c=l===0?col[i]:mint
    const f=(dt*.57+.3*i+.33*j+.45*l)%1
    path([a,b],c+(!l&&i===3?'cc':'67'),!l&&i===3?3.7:2.6)
    dot(lerp(a[0],b[0],f),lerp(a[1],b[1],f),4.6,c)
  }))
  nodes.forEach((layer,l)=>layer.forEach(([x,y],i)=>{
    const c=l===0?col[i]:mint
    dot(x,y,22,black);circle(x,y,22,c,3);dot(x,y,8,c)
    if(!l)text(inputNames[i],x-40,y+9,30,c,'Normal','right')
  }))
  middle('Yield',719,571,33)
  path([[815,238],[815,705]],grid,2)
  mono('PREDICTED YIELD',884,264,26,mint)
  const x0=934,width=194,Y=v=>334+(72-v)*45
  const lines=[
    // Normalised horizontal coordinates sample the supplied traces.
    x=>67.1+3.45438*Math.exp(-(((x-.5)/(x<.5?.143:.263))**2))-.18*(x-.5),
    x=>70.55438-5.3*(x-.5)**2+1.6*(x-.5)**3,
    x=>70.55438-.33*(x-.5)-5.9*(x-.5)**2-7*(x-.5)**3,
    x=>70.55438-.118*(x-.432)**2
  ]
  const ticks=[['−30','0','30'],['200','300','400'],['110','135','160'],['−3','0','3']]
  const shift=ease(dt,4.74,6.12)-2*ease(dt,6.2,7.99)+ease(dt,8.03,9.42)
  const n=.432+.35*shift
  const current=lines[3](n)
  text(current.toFixed(2),1810,270,54,gold,'Fuerte','right')
  for(let j=0;j<4;j++){
    const x=x0+j*(width+34),nx=j===3?n:.5
    if(j===3)alpha(.07+.069*test,()=>rect(x-6,313,width+12,389,gold))
    for(let v of [66,68,70,72]){
      path([[x,Y(v)],[x+width,Y(v)]],grid,1.5)
      if(!j)mono(String(v),919,Y(v)+8,23,dim,'right')
    }
    const px=x+width*nx
    path([[x,Y(current)],[x+width,Y(current)]],red,2,[5,6])
    path([[px,Y(72)],[px,Y(66)]],red,2,[5,6])
    const offset=j===3?0:current-70.55438
    path(Array.from({length:121},(_,i)=>[x+width*i/120,Y(lines[j](i/120)+offset)]),col[j],4.7)
    dot(px,Y(current),7,red)
    ticks[j].forEach((s,i)=>mono(s,x+width*i/2,636,21,dim,i===0?'left':i===1?'center':'right'))
    middle(['Δ pressure','Flow','Temperature','Noise'][j],x+width/2,682,30,col[j])
    mono(['0','300','135',(6*n-3).toFixed(3)][j],x+width/2,726,27,red,'center')
  }
  alpha(1-ease(dt,4.15,4.72),()=>text('Vary one input at a time.',105,754,34,dim,'Normal'))
  alpha(test,()=>text('Here, changing noise barely moves yield.',105,754,34,gold,'Normal'))
}
function editedOverlay(i,mode,t,dt,len) {
  renderTime=t
  const from=j=>t-timeline[j][0]
  if(i>=23&&i<=28)return responsePlan(t)
  if(i>=30&&i<=33)return triangle(t)
  if(i===41||i===42){
    alpha(ease(from(41),0,.41)*(1-ease(from(43),-.42,0)),()=>{
      seal('ONE TRIAL LEFT','BEST   0.80    /    TARGET   0.90',1232,74)
    })
    return
  }
  if(i>=43&&i<=46){
    const which=i===43?'map':i===46?'exploit':'uncertain'
    return surface(which,i===45?from(44):dt,len)
  }
  if(i===47)return screening(dt)
  if(i===49||i===50)return noise(from(49),false)
  if(i===51||i===52)return profile(from(51))
  if(i>=54&&i<=56)return draws(t)
  if(i===58||i===59)return scales(from(58),'scales')
  if(i===60||i===61||i===62){
    scales(i===62?from(61):dt,i===60?'length':'long')
    alpha(ease(from(62),.1,.79),()=>{
      rect(551,355,721,85,'#041520ec')
      text('Check before dropping a factor.',584,411,39,gold)
    })
    return
  }
  if(i===63||i===64)return stopping(t)
  if(i===72||i===73||i===75)return candidates(t,mode)
  if(i===87)return surface(mode,dt,len)
  if(i===100)return handover(dt)
  if(i===101)return research(dt,len)
  if(i===102)return credits(mode)
  return overlay(mode,t,dt,len)
}

function handover(dt) {
  rect(0,0,W,H,gradient(0,0,W,0,['#031421eb','#051524c9','#06142165']))
  const x=111
  mono('THE FOURTH POINT    /    EAST QUAY    /    III',x,101,28,gold)
  text('IndustrialData.org',1813,102,36,ink,'Fuerte','right')
  path([[x,147],[1812,147]],'#9bbdc480',1.8)
  text('“I’d still like to check.”',x-6,295,96)
  mono('LEO GRANT    /    INCOMING PROCESS ENGINEER',x,363,28,mint)
  text('With industrial AI to guide new trials and check plant documentation,',x,511,52)
  text('engineers can design manufacturing processes that are',x,584,52)
  text('safe, reliable, and optimized to cut waste and costs.',x,657,52,gold)
}
function research(dt,len) {
  panel(.87)
  const x=108
  mono('RESEARCH    /    DIGITAL CHEMICAL ENGINEERING    18    (2026)    100290',x,101,28,gold)
  path([[x,147],[1812,147]],grid,1.8)
  text('All you need is noise',x,257,73)
  text('From feature selection to explainable industrial AI',x,329,40)
  text('Mattia Vallerio, Antonio del Rio Chanona',x,424,40,mint,'Normal')
  text('and Francisco J. Navarro-Brull',x,477,40,mint,'Normal')
  mono('doi.org/10.1016/j.dche.2026.100290',x,564,32,ink)
  p.save()
  p.translate(1062,79)
  p.scale(.55,.55)
  surface('end',dt,len)
  p.restore()
  const best = Math.max(...data.fixedScores.map(r=>r[2]))
  mono('COATING SIMULATION',1812,101,28,mint,'right')
  rect(1127,540,15,15,mint)
  mono('RSM GRID    BEST '+best.toFixed(2),1159,559,24,mint)
  mono('TRIAL 4   '+data.score.toFixed(2),1805,559,24,gold,'right')
  path([[x,615],[1812,615]],grid,2)
  text('Data adapted from the companion repository under CC BY 4.0.',x,685,36,dim,'Normal')
  text('The setting, review threshold and characters are fictional.',x,738,36,dim,'Normal')
}
