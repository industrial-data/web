// The pilot and the separate, larger study use different data.
function screening(dt) {
  panel(1)
  heading('03    /    RESPONSE SURFACE DESIGN','Which factors earn their place?','SCREENING    /    A SEPARATE STUDY')
  const X=[315,742,1169,1596]
  X.forEach((x,i)=>{
    const c=i===3?gold:mint
    alpha(ease(dt,.05+i*.23,.6+i*.23),()=>{
      circle(x,443,89,c,3);dot(x,443,79,black)
      if(i===3){
        const trace=[0,5,-11,28,-32,7,-24,14,-4,30,-10,8,2,-19,13,-4,0]
        path(trace.map((v,j)=>[x-56+j*7,443+v]),c,4)
      }else middle('X'+(i+1),x,465,63,c)
      middle(['Flow','Temperature','Irrelevant factor','Random noise'][i],x,631,42,c)
    })
  })
  mono('COMPARE EACH FACTOR WITH A RANDOM REFERENCE',960,749,26,dim,'center')
}
// Fixed study rows, with example draws kept separate from the archived rankings.
const refits = null /*REFITS_DATA*/
function refitTable(d) {
  heading('SEPARATE STUDY    /    RESPONSE SURFACE DESIGN','One fresh random column per fit','1,000 RANDOM FOREST FITS')
  const x = [167,392,689,1036,1320,1638]
  const labels = ['Run','Flow','Temperature','Irrelevant factor','Score','Random noise']
  const col = [dim,sky,mint,ink,ink,gold]
  mono('SAME 16 RUNS    /    FIXED SETTINGS AND SCORES',110,261,27,mint)
  rect(106,288,1336,3,mint)
  rect(1463,210,351,501,'#ffc27510')
  rect(1463,288,351,3,gold)
  // The random column is redrawn as a unit. Keep the table in place across cuts.
  const windows=[[1,0,2.18],[2,2.18,4.48],[3,4.48,6.51],[1000,6.51,9.3]]
  const rows=refits.fixed.slice(4,9)
  labels.forEach((v,j)=>{
    middle(v,x[j],371,35,col[j])
    if(j>0 && j<4) mono('X'+j,x[j],327,23,col[j],'center')
  })
  rows.forEach((row,i)=>{
    const y=447+i*60
    path([[108,y-43],[1813,y-43]],grid,1.3)
    const v=[String(5+i).padStart(2,'0'),...row.slice(0,3).map(k=>['−1','0','+1'][k+1]),row[3].toFixed(3)]
    v.forEach((s,j)=>mono(s,x[j],y,j===0?29:36,col[j],'center'))
  })
  for(const [fit,a,b] of windows){
    const show = (a===0?1:ease(d,a-.03,a+.21))*(1-ease(d,b-.20,b-.03))
    if(show<=0)continue
    const flash = a===0?0:1-ease(d,a+.14,a+.74)
    alpha(show*flash,()=>rect(1463,404,351,300,'#ffc27521'))
    alpha(show,()=>{
      mono('FIT  '+fit.toLocaleString('en-US')+'  /  1,000',x[5],261,27,gold,'center')
      rows.forEach((_,i)=>{
        const v=refits.illustrativeNoise[fit][i+4]
        mono((v<0?'−':'+')+Math.abs(v).toFixed(2),x[5],447+i*60,38,gold,'center')
      })
    })
  }
  path([[108,704],[1813,704]],grid,1.5)
  mono('RUNS 5–9 OF 16    /    CODED LEVELS',110,765,24,dim)
  mono('16 NEW RANDOM VALUES PER FIT    /    EXAMPLE DRAWS',1815,765,24,gold,'right')
}
function draws(t) {
  panel(.982)
  const d=t-timeline[54][0]
  if(t<207.20)return refitTable(d)
  heading('THREE-FACTOR RSM    /    SIMULATION','How often does noise outrank a factor?','1,000 FITS    /    SAME 16 RUNS')
  const X=v=>485+9.30*v
  for(let v=0;v<=100;v+=20){
    path([[X(v),266],[X(v),684]],grid,1.4)
    mono(v+'%',X(v),719,24,dim,'center')
  }
  mono('SHARE OF FOREST IMPORTANCE',948,775,25,dim,'center')
  mono('NOISE WINS',1673,264,24,gold,'center')
  const u=ease(t,207.20,207.95), focus=ease(t,210.7,211.26)
  alpha(focus,()=>{
    rect(96,249,337,108,'#9bbdfc17')
    mono('CLOSE CALL',226,289,23,sky)
  })
  for(const [j,key] of [1,0,2,3].entries()){
    const y=347+j*110,row=rsm.distributions[key]
    const c=[sky,mint,ink,gold][j],max=Math.max(...row.bins)
    mono(['X1','X2','X3','REFERENCE'][j],109,y-58,23,c)
    text(['Flow','Temperature','Irrelevant factor','Random noise'][j],109,y-11,39,c)
    path([[X(0),y],[X(100),y]],grid,1.5)
    row.bins.forEach((count,b)=>{
      if(count===0)return
      const h=count/max*83*u
      rect(X(2*b),y-h,19.5,h,c+'c7')
    })
    alpha(u,()=>{const x=X(row.median);path([[x,y-87],[x,y+3]],c,3);dot(x,y,5,c)})
    if(j<3){
      const on=[210.49,207.61,208.22][j]
      alpha(ease(t,on,on+.47),()=>{
        text(data.noiseWins[j].toLocaleString('en-US')+' / 1,000',1810,y-18,44,j===0?sky:j===1?gold:ink,'Fuerte','right')
      })
    }else mono('REFERENCE',1673,y-17,24,gold,'center')
  }
  mono('PEAKS SCALED PER ROW',1815,775,21,dim,'right')
}
function stopping(t) {
  panel(.952)
  heading('PILOT    /    ACTIVE LEARNING','When do we stop?','3 OF 4 TRIALS COMPLETE')
  const k=ease(t,247.39,248.6)
  ;[['Goal','0.80','best so far','0.90','target'],['Budget','3','trials used','4','available']].forEach(([name,a,s,b,u],i)=>{
    const y=333+151*i
    text(name,113,y,52)
    const n=+a/+b
    rect(427,y-46,695,40,grid);rect(427,y-46,695*n*ease(t,244.68+i*.27,247.21+i*.28),40,mint)
    text(a,1187,y,48,mint);text(b,1540,y,48,gold)
    mono(s,1187,y+44,24,dim);mono(u,1540,y+44,24,dim)
  })
  path([[110,594],[1806,594]],grid,2)
  alpha(k,()=>{
    mono('LENGTH SCALES',110,663,27,gold)
    text('Pause and review factors that track noise.',469,663,44)
    text('The study started with nine points. Four are too few here.',469,727,36,dim,'Normal')
  })
}
