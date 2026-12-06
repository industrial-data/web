// Three.js scenes for the review. The tree and the observed yield map share
// one coordinate system, so a change of scene never exchanges flow and temperature.
function buildReviewScene(s, scene, {mesh, text, line, rect, networkDiagram}) {
  const ink=0x1d383d, pale=0xf1f6e5, sage=0xaac7b7, mint=0x94e5b3, amber=0xffaa70, grid=0x456253;
  const label=(value,x,y,size=.36,color=pale,align=0)=>text(scene,value,x,y,size,color,align);
  const rule=(x1,y1,x2,y2,color=grid,z=.09)=>line(scene,[[x1,y1,z],[x2,y2,z]],color);
  const heading=value=>label(value,-5.42,2.50,.40,sage);
  const clamp=x=>Math.min(1,Math.max(0,x));
  const draw=(geometry,fraction)=>geometry.setDrawRange(0,Math.ceil(geometry.attributes.position.count*clamp(fraction)));
  function dot(x,y,r,color,parent=scene) {
    return mesh(parent,new THREE.CircleGeometry(r,20),new THREE.MeshBasicMaterial({color}),x,y,.25);
  }

  function cover() {
    const animate=buildIndustrialEquipment(scene,'review',[],{mesh,text,line,rect},'cover');
    label('Reaction Chemistry & Engineering   /   2022',-5.42,2.40,.35,0x366257);
    rule(-5.38,2.08,.88,2.08,0x83a59a);
    s.titleLines.forEach((v,i)=>label(v,-5.44,1.52-i*.54,i===0?.73:.53,ink));
    s.authors.forEach((_,i)=>{
      if(i%2===0)label(s.authors.slice(i,i+2).join('   ·   '),-5.41,-.89-(i/2)*.40,.345,ink);
    });
    label('DOI  '+s.doi,-5.42,-2.36,.40,0x246552);
    return animate;
  }

  function triangle() {
    heading('Learning from data in chemical engineering');
    const a=[-2.9,1.98], b=[-5.38,-2.22], c=[-.42,-2.22];
    const mid=(p,q)=>p.map((x,i)=>(x+q[i])/2);
    const ab=mid(a,b),ac=mid(a,c),bc=mid(b,c);
    const items=[
      [[a,ab,ac],0xf3b480,'Regress'],[[ab,b,bc],0x87cebf,'Monitor'],
      [[ac,bc,c],0xadd39b,'Trial'],[[ab,bc,ac],0x29453b,'Learn']
    ];
    items.forEach(([pts,color,name],i)=>{
      const shape=new THREE.Shape(pts.map(([x,y])=>new THREE.Vector2(x,y)));
      mesh(scene,new THREE.ShapeGeometry(shape),new THREE.MeshBasicMaterial({color,side:THREE.DoubleSide}));
      const center=pts.reduce(([x,y],v)=>[x+v[0]/3,y+v[1]/3],[0,0]);
      label(name,...center,.44,i===3?pale:ink,.5);
    });
    const blocks=[
      ['Regression','Supervised learning','Fit a heat-transfer correlation.'],
      ['Monitoring','Unsupervised learning','Detect a shift from normal operation.'],
      ['Trial and error','Active learning','Choose the next experiment.']
    ];
    const markers=blocks.map(([name,mode,example],i)=>{
      const y=1.44-i*1.52;
      label(name,.18,y,.54);label(mode,.18,y-.42,.35,items[i][1]);label(example,.18,y-.80,.34,sage);
      return rect(scene,-.03,y-.23,.052,.96,items[i][1]);
    });
    return p=>markers.forEach((m,i)=>m.scale.y=.5+.5*clamp(p*3-i+.3));
  }

  function yieldTrend() {
    heading('Constructed yield (%)');
    const x0=-4.76,x1=2.92,y0=-1.60,y1=1.83;
    label('253 samples  ·  gaps over 30 days shown as breaks',5.39,2.50,.32,sage,1);
    const records=s.samples.map(([d,y])=>[Date.parse(d+'T00:00:00Z'),y]);
    const start=records[0][0], end=records.at(-1)[0];
    const px=d=>x0+(x1-x0)*(d-start)/(end-start), py=y=>y0+(y1-y0)*(y-65)/9;
    for(const y of [65,68,71,74]){
      rule(x0,py(y),x1,py(y));label(String(y),x0-.12,py(y),.33,sage,1);
    }
    for(const [d,title] of [['2016-08-21','Aug 2016'],['2017-08-01','Aug 2017'],['2018-08-01','Aug 2018'],['2019-02-04','Feb 2019']]){
      const x=px(Date.parse(d+'T00:00:00Z'));rule(x,y0,x,y0-.09);label(title,x,y0-.31,.32,sage,.5);
    }
    label('Sampling date',(x0+x1)/2,-2.39,.40,pale,.5);
    const segments=[];
    records.forEach(([date,value],i)=>{
      if(!i || date-records[i-1][0]>30*86400000) segments.push({start:i,points:[]});
      segments.at(-1).points.push([px(date),py(value),.18]);
    });
    for(const segment of segments)segment.geometry=line(scene,segment.points,mint).geometry;
    const bins=Array.from({length:18},()=>0);
    const indexes=records.map(([,y])=>Math.floor((y-65)*2));
    indexes.forEach(i=>bins[i]++);
    const max=Math.max(...bins), left=3.54, width=1.63;
    label('Count',left+width/2,2.20,.36,sage,.5);
    rule(left,y0,left,y1);
    label('0',left,y0-.31,.30,sage,.5);label(String(max),left+width,y0-.31,.30,sage,.5);
    const bars=bins.map((_,i)=>rect(scene,left,py(65+(i+.5)/2),1,.164,0x82c9b4));
    let lastCount=-1;
    return p=>{
      const n=Math.min(records.length,Math.max(1,Math.ceil((.08+p*1.55)*records.length)));
      if(n===lastCount)return;
      lastCount=n;
      for(const segment of segments)segment.geometry.setDrawRange(0,Math.max(0,Math.min(segment.points.length,n-segment.start)));
      const counts=bins.map(()=>0);
      for(let j=0;j<n;j++)counts[indexes[j]]++;
      bars.forEach((bar,i)=>{const w=counts[i]*width/max;bar.scale.x=w;bar.position.x=left+w/2;});
    };
  }

  function forestScreen() {
    heading('Random forest regression');
    const centers=[-3.68,0,3.68];
    const groups=centers.map((x,i)=>{
      const group=new THREE.Group();scene.add(group);
      text(group,'Bootstrap sample '+(i+1),x,1.88,.37,sage);
      const pts=[[x,1.14],[x-.74,.40],[x+.74,.40],[x-.98,-.23],[x-.50,-.23],[x+.50,-.23],[x+.98,-.23]];
      const edges=[[0,1],[0,2]];
      if(i!==2)edges.push([1,3],[1,4]);
      if(i!==0)edges.push([2,5],[2,6]);
      text(group,['FlowC1','Temp1','TempC9'][i],x+.23,1.25,.33,pale,0);
      edges.forEach(([a,b])=>
        line(group,[[...pts[a],.11],[...pts[b],.11]],0x81a998));
      const parents=new Set(edges.map(([from])=>from));
      new Set(edges.flat()).forEach(j=>{
        const [xx,yy]=pts[j];dot(xx,yy,parents.has(j)?.13:.10,parents.has(j)?mint:amber,group);
      });
      text(group,'Tree estimate',x,-.66,.35,pale);
      line(group,[[x,-.91,.11],[x,-1.23,.11],[0,-1.23,.11],[0,-1.50,.11]],0x719080);
      return group;
    });
    rect(scene,0,-1.85,4.0,.62,0x365a49);
    label('Mean predicted yield',0,-1.85,.45,pale,.5);
    label('Illustrative trees',5.38,2.50,.32,sage,1);
    return p=>groups.forEach((g,i)=>g.visible=p>=i*.13);
  }

  function cutoff() {
    heading('Selected tags · forest contribution (%)');
    const x0=-1.72,width=6.04,scale=width/21, reference=s.ranking.find(([k])=>k==='Random normal noise')[1];
    const bars=s.ranking.map(([name,value],i)=>{
      const y=1.68-i*.57;
      const color=value===reference?amber:value>reference?mint:0x92a69a;
      label(name,x0-.20,y,.38,color,1);
      rect(scene,x0+width/2,y,width,.18,0x29443a);
      const bar=rect(scene,x0,y,1,.18,color);bar.position.z=.12;
      label(value.toFixed(2),5.28,y,.37,color,1);
      return [bar,value*scale];
    });
    const mark=x0+reference*scale;
    rule(mark,-1.60,mark,1.96,amber,.22);
    label('Noise reference  ·  2.27%',mark,-2.12,.39,amber,.5);
    return p=>bars.forEach(([bar,width])=>{const w=width*clamp(.06+2.3*p);bar.scale.x=w;bar.position.x=x0+w/2;});
  }

  function tree() {
    heading('If–then rules for column yield');
    label('Mean yield   /   records',5.40,2.47,.36,sage,1);
    const [temperature,low,high]=s.splits;
    const tests=[
      'Temp1 ≥ '+temperature.toFixed(2)+' °F?',
      'FlowC1 < '+low.toFixed(2)+' MSCFD?',
      'FlowC1 < '+high.toFixed(2)+' MSCFD?'
    ];
    const steps=tests.map((test,i)=>{
      const g=new THREE.Group();scene.add(g);
      const y=1.66-i*1.15, x=-3.95+i*1.04;
      rect(g,x,y,i===0?2.99:3.34,.64,0x345244);
      text(g,test,x,y,.35,pale);
      line(g,[[x+(i===0?1.50:1.67),y,.12],[2.46,y,.12]],0x789888);
      text(g,'Yes',1.80,y+.20,.32,mint);
      const leaf=s.leaves[i];text(g,leaf.value.toFixed(2)+'%   /   '+leaf.count,4.02,y,.45,mint);
      line(g,[[x,y-.33,.12],[x,y-.78,.12],[x+1.04,y-.78,.12],[x+1.04,y-.85,.12]],0x789888);
      text(g,'No',x-.15,y-.56,.30,amber,1);
      return g;
    });
    const last=new THREE.Group();scene.add(last);
    const leaf=s.leaves[3];
    line(last,[[-.83,-1.49,.12],[-.83,-1.82,.12],[2.46,-1.82,.12]],0x789888);
    text(last,leaf.value.toFixed(2)+'%   /   '+leaf.count,4.02,-1.82,.45,mint);
    label('Thresholds shown rounded',-5.41,-2.55,.30,sage);
    return p=>{steps.forEach((g,i)=>g.visible=p>=i*.21);last.visible=p>=.58;};
  }

  // Positions span a fixed physical domain. Hexagonal binning takes place in
  // this common plotting space, independent of the screen size or panel size.
  const mapWidth=8.24,mapHeight=3.35,radius=.32,root3=Math.sqrt(3);
  const uFlow=f=>(f-150)/380*mapWidth, vTemp=t=>(t-103)/73*mapHeight;
  const stops=[0x7854a8,0x4266a7,0x238990,0x49ad81,0xa0ce66,0xfae65b];
  function yieldColor(y){
    const t=clamp((y-65)/7)*(stops.length-1), k=Math.min(stops.length-2,Math.floor(t));
    return new THREE.Color(stops[k]).lerp(new THREE.Color(stops[k+1]),t-k).getHex();
  }
  function hexBins(records) {
    const bins=new Map();
    for(const [f,t,y] of records) {
      const u=uFlow(f),v=vTemp(t);
      const q=(root3*u-v)/(3*radius), r=2*v/(3*radius);
      // Round the three cube coordinates together to select the nearest hex.
      let a=Math.round(q),b=Math.round(r);const c=Math.round(-q-r);
      const da=Math.abs(a-q),db=Math.abs(b-r),dc=Math.abs(c+q+r);
      if(da>db && da>dc)a=-b-c;else if(db>dc)b=-a-c;
      const key=a+','+b;
      if(!bins.has(key))bins.set(key,{u:radius*root3*(a+b/2),v:radius*1.5*b,n:0,total:0});
      const bin=bins.get(key);bin.n++;bin.total+=y;
    }
    return [...bins.values()];
  }
  function mapAxes(left,bottom,w,h){
    const x=f=>left+w*uFlow(f)/mapWidth,y=t=>bottom+h*vTemp(t)/mapHeight;
    rule(left,bottom,left+w,bottom);rule(left,bottom,left,bottom+h);
    for(const f of [200,300,400,500]){
      rule(x(f),bottom,x(f),bottom-.09);
      label(String(f),x(f),bottom-.28,.32,sage,.5);
    }
    for(const t of [110,130,150,170]){
      rule(left-.08,y(t),left+w,y(t));label(String(t),left-.13,y(t),.32,sage,1);
    }
    return {x,y,left,bottom,w,h};
  }
  function cells(bins,axis) {
    const hex=new THREE.CircleGeometry(1,6,Math.PI/2);
    return bins.map(b=>{
      const v=b.total/b.n;
      const tile=mesh(scene,hex,new THREE.MeshBasicMaterial({color:yieldColor(v)}),
        axis.left+b.u*axis.w/mapWidth,axis.bottom+b.v*axis.h/mapHeight,.15);
      tile.scale.set(radius*.97*axis.w/mapWidth,radius*.97*axis.h/mapHeight,1);
      return tile;
    });
  }
  function columnMap() {
    const isTree=s.kind==='partitions';
    heading('Temp1 (°F)');
    label(isTree?'Tree prediction for each record':'Average recorded yield per hexagon',5.40,2.50,.38,pale,1);
    const ax=mapAxes(-4.75,-1.51,mapWidth,mapHeight);
    label('FlowC1 (MSCFD)',-.63,-2.37,.38,pale,.5);
    // The compact legend sits outside the plotted domain.
    const hues=21, x=4.18, h=2.60;
    label('Yield (%)',4.56,1.89,.34,sage,.5);
    for(let i=0;i<hues;i++)rect(scene,x,.0-h/2+h*(i+.5)/hues,.26,h/hues+.005,yieldColor(65+7*(i+.5)/hues));
    for(const v of [65,68.5,72])label(String(v),x+.28,-h/2+h*(v-65)/7,.34,sage);
    if(!isTree){
      const tiles=cells(hexBins(s.rows),ax);
      return p=>tiles.forEach((o,i)=>o.visible=i<(tiles.length*(.12+1.7*p)));
    }
    const [temp,lo,hi]=s.splits;
    for(const [f,t] of s.rows) {
      const k=t>=temp?0:f<lo?1:f<hi?2:3;
      dot(ax.x(f),ax.y(t),.058,yieldColor(s.leaves[k].value));
    }
    const limits=[rect(scene,ax.left+ax.w/2,ax.y(temp),ax.w,.030,amber),
      ...[lo,hi].map(f=>rect(scene,ax.x(f),(ax.bottom+ax.y(temp))/2,.030,ax.y(temp)-ax.bottom,amber))];
    limits.forEach(l=>l.position.z=.35);
    return p=>limits.forEach((l,i)=>l.visible=p>=.08+i*.18);
  }

  function curveFits() {
    heading('Constructed yield (%)');label('Cooler training records · flow only',5.41,2.50,.36,sage,1);
    const left=-4.70,bottom=-1.34,width=9.30,height=3.10;
    const x=f=>left+(f-150)*width/380,y=v=>bottom+(v-65)*height/9;
    for(const v of [65,68,71,74]){rule(left,y(v),left+width,y(v));label(String(v),left-.14,y(v),.32,sage,1);}
    for(const f of [200,300,400,500])label(String(f),x(f),bottom-.29,.32,sage,.5);
    label('FlowC1 (MSCFD)',0,-1.95,.32,sage,.5);
    for(const [f,v] of s.samples)dot(x(f),y(v),.035,0x738a7b);
    const colors=[0xe8ecdf,0xe89c70,0x8cdfae];
    const curves=s.curves.map((values,i)=>{
      const pts=values.map((v,j)=>new THREE.Vector3(x(s.grid[j]),y(v),.31+i*.014));
      const tube=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),80,.018,5,false);
      return mesh(scene,tube,new THREE.MeshBasicMaterial({color:colors[i]}));
    });
    ['Straight line','One tanh unit','Two tanh units'].forEach((name,i)=>{
      const xx=-4.48+i*3.13;rule(xx,-2.48,xx+.43,-2.48,colors[i]);label(name,xx+.55,-2.48,.35,colors[i]);
    });
    return p=>curves.forEach((curve,i)=>curve.visible=p>=[0,.43,.65][i]);
  }

  function noiseResponse() {
    heading('Only the synthetic noise input varies');
    const left=-.82, width=5.02, upper=.08;
    label('Network',-5.39,1.77,.42,pale);
    label('Span of average predicted yield',left,1.77,.42,pale);
    const runs=[[5,5],[3]].map((hidden,i)=>{
      const y=.80-i*1.52;
      label(i===0?'Larger':'Compact',-5.39,y+.16,.44,pale);
      label(hidden.join(' + ')+' neurons',-5.39,y-.32,.32,sage);
      const pass=networkDiagram([4,...hidden,1],-3.63,-1.47,y,1.02,.070,true);
      const length=width*s.spans[i]/upper;
      rect(scene,left+width/2,y,width,.18,0x29443a);
      const bar=rect(scene,left,y,1,.18,amber);bar.position.z=.13;
      label(s.spans[i].toFixed(3),5.38,y,.40,pale,1);
      return p=>{
        pass(clamp(p*1.4));
        const w=length*clamp(.05+p*1.8);
        bar.scale.x=w;bar.position.x=left+w/2;
      };
    });
    rule(left,-1.54,left+width,-1.54);
    for(const tick of [0,.02,.04,.06,.08]){
      const x=left+width*tick/upper;
      rule(x,-1.54,x,-1.64);
      label(tick.toFixed(2),x,-1.87,.32,sage,.5);
    }
    label('Percentage points',left+width/2,-2.35,.37,sage,.5);
    dot(-5.28,-2.33,.072,amber);
    label('Fake sensor',-5.03,-2.33,.35,sage);
    return p=>runs.forEach(run=>run(p));
  }

  function applications() {
    heading('More applications in the review');
    const rows=[
      ['Condition monitoring','Has reactor pressure shifted?', [0]],
      ['Uncertainty','How much does fitted mean yield vary?', [1,2]],
      ['System identification','Can a dynamic model track temperature?', [3,4]]
    ];
    const graphs=[];
    rows.forEach(([name,question,indices],i)=>{
      const y=1.72-i*1.58;
      label(name,-5.40,y,.49);label(question,-5.40,y-.49,.33,sage);
      if(i<2)rule(-5.40,y-.88,5.40,y-.88);
      const values=indices.flatMap(j=>s.series[j].points.map(p=>p[1]));
      const lo=Math.min(...values),hi=Math.max(...values);
      const x=k=>1.35+3.89*k,py=v=>y-.50+.82*(v-lo)/(hi-lo);
      indices.forEach((j,k)=>{
        const pts=s.series[j].points;
        const coords=pts.map(([t,v])=>[x((t-pts[0][0])/(pts.at(-1)[0]-pts[0][0])),py(v),.16+k*.02]);
        graphs.push(line(scene,coords,k?amber:mint).geometry);
      });
      const foot=['Reactor pressure','5th and 95th bootstrap percentiles','Measured and one-step estimate'][i];
      label(foot,3.30,y-.70,.26,sage,.5);
    });
    return p=>graphs.forEach(g=>draw(g,.15+2*p));
  }

  return {reviewCover:cover,triangle,yieldTrend,forestScreen,noiseCutoff:cutoff,tree,
    partitions:columnMap,yieldHex:columnMap,curveFits,noiseResponse,applications}[s.kind]();
}
