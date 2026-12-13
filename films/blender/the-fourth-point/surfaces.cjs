// The companion notebook scales the loss before taking log10.
function objective(x,y) {
  const f=(1-x)**2+100*(y-x*x)**2
  return 1/(1+Math.log10(1+f/100))
}
function colour(k,haze) {
  k=cap(k)
  const c=k<.67?[20+34*k,65+184*k,92+134*k]:[43+617*(k-.67),188+61*(k-.67),181-324*(k-.67)]
  return 'rgb('+c.map(a=>Math.round(lerp(a,235,haze))).join(',')+')'
}
// Orthographic camera on a sampled 3D surface. Paint from far to near and
// show measured points as vertical pins distinct from the estimated surface.
function surface(mode,dt,len){
  const u=dt/len,update=mode==='update',uncertain=mode==='uncertain'
  const truth=mode==='end',show=mode==='exploit'
  panel(.936)
  const title=truth?'The coating trials':update?'Refit with the fourth result':show?'Exploit the best forecast available':uncertain?'Where the model is least certain':'Three measurements, one rough map'
  heading(truth?'EAST QUAY    /    AFTER THE TRIAL':'PILOT    /    FILM SIMULATION',title,truth?'COATING SCORE    /    SIMULATION':'GAUSSIAN PROCESS    /    ESTIMATE')
  const amount=update?ease(dt,.25,1.94):0
  const theta=(truth||update) ? .382+.123*Math.sin(u*2.03) : .382+.123*Math.sin((renderTime-timeline[43][0])*.20)
  const C=Math.cos(theta),S=Math.sin(theta)
  const project=(x,y,h)=>[730+224*(x*C+(y-1)*S),586+51*(x*S-(y-1)*C)-h]
  const z=objective
  const height=v=>truth?(v-.35)*223:(v-.54)*407
  const map=(i,j)=>{
    let idx=i+j*41
    const [v,s]=data.prior[idx]
    return [lerp(v,data.updated[idx][0],amount),lerp(s,data.updated[idx][1],amount)]
  }
  const tone=(v,s)=>{
    const k=cap((v-(truth?.38:.57))/(truth?.62:.315))
    const haze=truth||update?0:ease(s,.45,.99)*.87*(1-ease(renderTime,timeline[46][0],timeline[46][0]+1.2))
    return colour(k,haze)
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
  middle('TEMPERATURE  /  X2',B[0]+64,B[1]+78,22,mint,'Mono')
  let points=data.points.slice()
  if(update||truth)points.push([...data.candidates[data.chosen].slice(0,2),data.score])
  points.forEach(([x,y,v],j)=>{
    let [a,b]=project(x,y,height(v)),c=j===3?gold:ink
    let prog=update&&j===3?amount:mode==='map'?ease(dt,.2*j,.7+.2*j):1
    alpha(prog,()=>{
      
      let top=b-(j===3?54:51)*prog,tx=a+(j===3?24:0)
      path([[a,b],[tx,top]],black,9);path([[a,b],[tx,top]],c,4);dot(a,b,8,c)
      dot(tx,top,22,black);circle(tx,top,21,c,3);middle(String(j+1),tx,top+9,26,c)
    })
  })
  const x=1388
  if(truth){
    mono('SAMPLE 04',x,306,25,gold)
    text('0.93 measured',x,391,50)
    text('Goal met',x,460,43,mint)
    ;['Repeat the trial.','Check nearby settings.','Keep the tank empty.'].forEach((s,j)=>text(s,x,565+j*51,40,dim,'Normal'))
  }else if(uncertain){
    mono('PALE AREAS',x,340,29,gold)
    text('Greater',x,427,53)
    text('uncertainty',x,488,53)
    text('Far from a pin',x,592,36,dim,'Normal')
    alpha(ease(renderTime,163,163.6),()=>mono('EXPLORE HERE',x,695,27,mint))
  }else if(show){
    const c=data.candidates[data.chosen],a=ease(dt,.62,1.9)
    alpha(a,()=>{
      const [xx,yy]=project(c[0],c[1],height(c[2]))
      circle(xx,yy,21+4*Math.sin(dt*4),black,8)
      circle(xx,yy,21+4*Math.sin(dt*4),gold,4)
      path([[xx,yy-21],[xx,yy-89],[xx-40,yy-89]],gold,4)
      ringPin(xx-60,yy-89,'4?',gold,31)
    })
    mono('TRIAL 4    /    PROPOSED',x,298,25,gold)
    text('One trial left',x,385,51)
    alpha(a,()=>{
      text('Highest mean',x,476,44)
      text('of three options',x,531,39,dim,'Normal')
      text(c[2].toFixed(2),x,645,86,gold)
      mono('FORECAST ONLY',x,708,25,dim)
    })
  }else{
    mono('MEASURED SCORE',x,305,27,gold)
    points.forEach((v,j)=>{
      const y=390+78*j,c=j===3||(!update&&j===1)?gold:ink
      alpha(j===3?amount:1,()=>{mono('0'+(j+1),x,y,34,c);text(v[2].toFixed(2),x+117,y+1,49,c)})
    })
    if(update){
      alpha(amount,()=>{mono('TARGET MET    /    0.90',x,708,24,mint);mono('4 OF 4 TRIALS USED',x,754,24,mint)})
    }else{
      mono('X1   FLOW',x,688,24,mint);mono('X2   TEMPERATURE',x,732,24,mint)
    }
  }
}
function candidates(t,mode) {
  panel(1)
  const chosen=data.chosen, fourth=data.candidates[chosen],confirm=mode==='forecast'
  if(confirm){
    heading('PILOT    /    SAMPLE 04','The forecast falls short','MODEL ESTIMATE    /    PENDING TRIAL')
    ;[['Forecast',fourth[2],gold],['Best measured',data.points[1][2],mint],['Target',.90,ink]].forEach(([name,val,c],j)=>{
      const y=341+j*157
      text(name,110,y,48,c);rect(606,y-38,987,38,grid);rect(606,y-38,val*987,38,c)
      text(val.toFixed(2),1810,y,52,c,'Fuerte','right')
    })
    mono('ONLY A MEASURED RESULT COUNTS',110,755,26,dim)
    return
  }
  heading('PILOT    /    TRIAL 4','Three options at one temperature','GAUSSIAN PROCESS    /    MEAN FORECAST')
  const [X,Y]=axes(false)
  const pt=([a,b])=>[X(a/2),Y((b-1)/2)]
  const pts=data.points.map(pt)
  const sec=t-timeline[72][0],show=ease(sec,.69,1.81)
  path([...pts,pts[0]],mint+'77',3,[9,8])
  path([[X(-1),pt(fourth)[1]],[X(1),pt(fourth)[1]]],gold+'88',2,[9,9])
  alpha(ease(t,279.43,280.63),()=>path([pts[1],pt(fourth)],gold,4,[8,10]))
  pts.forEach((a,i)=>ringPin(...a,String(i+1),mint,24))
  mono('FLOW',1285,287,26,mint);mono('FORECAST',1805,287,26,mint,'right')
  data.candidates.forEach((row,i)=>{
    const y=390+i*110,c=i===chosen?gold:ink
    const name=String.fromCharCode(65+i)
    const [x0,y0]=pt(row)
    alpha(ease(sec,.05+i*.17,.49+i*.17),()=>{
      ringPin(x0,y0,name,c,28);ringPin(1210,y-18,name,c,28)
      text((row[0]>0?'+':'−')+Math.abs(row[0]).toFixed(2),1285,y,43,c,'Normal')
      text(row[2].toFixed(2),1805,y,49,c,'Fuerte','right')
    })
    if(i===chosen)alpha(show,()=>circle(x0,y0,45,gold,3))
  })
  mono('TEMPERATURE    +0.67',1184,687,27,mint)
  alpha(show,()=>text('B has the highest forecast.',1184,755,39,gold))
}
