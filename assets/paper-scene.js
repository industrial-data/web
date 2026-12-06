// The film player and the written guides draw the same data in the same scene.
function paperSceneCamera() {
  const camera = new THREE.OrthographicCamera(-6, 6, 3, -3, .1, 80);
  camera.position.z = 12;
  return camera;
}

function fitPaperCamera(camera, width, height) {
  const aspect = width / height;
  const halfHeight = Math.max(3, 6 / aspect);
  camera.top = halfHeight;
  camera.bottom = -halfHeight;
  camera.right = halfHeight * aspect;
  camera.left = -camera.right;
  camera.updateProjectionMatrix();
}

function createPaperScene(paper, s) {
  const mint = 0x94e5b3, orange = 0xffaa70, pale = 0xf1f6e5, subdued = 0xa2b9ae;
  const seriesColors = [mint, orange];

  function mesh(parent, geometry, material, x=0, y=0, z=0) {
    const object = new THREE.Mesh(geometry,material);
    object.position.set(x,y,z);parent.add(object);return object;
  }
  function line(parent, points, color, opacity=1) {
    const geometry = new THREE.BufferGeometry().setFromPoints(points.map(p=>new THREE.Vector3(...p)));
    const object = new THREE.Line(geometry,new THREE.LineBasicMaterial({color,transparent:opacity<1,opacity}));
    parent.add(object);return object;
  }
  function text(parent, value, x, y, height=.32, color=pale, align=.5) {
    const tile=document.createElement('canvas'), ctx=tile.getContext('2d');
    const font='600 64px system-ui, sans-serif';
    ctx.font=font;tile.width=Math.ceil(ctx.measureText(value).width)+10;tile.height=84;
    ctx.font=font;ctx.textBaseline='middle';ctx.fillStyle='#'+color.toString(16).padStart(6,'0');
    ctx.fillText(value,4,43);
    const texture=new THREE.CanvasTexture(tile);texture.colorSpace=THREE.SRGBColorSpace;
    const sprite=new THREE.Sprite(new THREE.SpriteMaterial({map:texture,depthTest:false}));
    sprite.scale.set(height*tile.width/tile.height,height,1);
    sprite.center.set(align,.5);sprite.position.set(x,y,2);sprite.renderOrder=10;parent.add(sprite);
  }
  function rect(parent,x,y,w,h,color) {
    return mesh(parent,new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color}),x,y,.04);
  }

  function legend(series){
    const labels=series.map(s=>s.name);
    if(labels.length===1){text(scene,labels[0],5.34,2.60,.35,mint,1);return;}
    labels.forEach((s,i)=>text(scene,s,i===0?-2.65:2.65,-2.64,.37,seriesColors[i]));
  }
  function nice(value){
    return Number(value.toPrecision(3)).toString();
  }
  const shortLabel = name => ({
    'Random Normal Noise':'Random noise','Random Normal':'Random noise',
    'Oil fraction [%]':'Oil fraction','Density [kg/m^3]':'Density',
    'X3 (non-informative)':'X3 · dummy','Difference[PressureC1]':'Pressure change',
  })[name] || name;

  function bars(s) {
    const items=s.series[0].points;
    const max=s.limit || Math.max(...s.series.flatMap(v=>v.points.map(p=>p[1])));
    const left=s.longLabels ? -1.12 : -2.2, available=4.25-left, group=s.series.length;
    const rows=[];
    text(scene,s.axis,-5.34,2.60,.37,subdued,0);legend(s.series);
    if(s.note)text(scene,s.note,0,-2.02,.32,subdued);
    items.forEach(([label],i)=>{
      const center=1.5-(i+.5)*(3.45/items.length)+.28;
      text(scene,shortLabel(label),left-.17,center,.43,pale,1);
      s.series.forEach((v,j)=>{
        const value=v.points[i][1],w=available*value/max,y=center+((group-1)/2-j)*.29;
        rect(scene,left+available/2,y,available,.21,0x29443a);
        const noiseReference=group===1 && /noise|random normal/i.test(label);
        const color=noiseReference?orange:seriesColors[j];
        const bar=rect(scene,left,y,1,.21,color);bar.position.z=.09;
        text(scene,nice(value),5.35,y,.34,color,1);
        rows.push({bar,w});
      });
    });
    return p=>{const f=1-(1-Math.min(1,p/.42))**3;for(const {bar,w} of rows){bar.scale.x=w*f;bar.position.x=left+w*f/2;}};
  }

  function plot(s) {
    const X=-4.25,Y=-1.50,W=9.25,H=3.12;
    const points=s.series.flatMap(v=>v.points);
    const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);
    const xmin=Math.min(...xs),xmax=Math.max(...xs),ymin=Math.min(...ys),ymax=Math.max(...ys);
    const px=x=>X+W*(x-xmin)/(xmax-xmin||1), py=y=>Y+H*(y-ymin)/(ymax-ymin||1);
    text(scene,s.axis,-5.34,2.60,.38,subdued,0);legend(s.series);
    for(let j=0;j<=2;j++){
      const y=Y+H*j/2;
      line(scene,[[X,y,0],[X+W,y,0]],0x466056);
      text(scene,nice(ymin+(ymax-ymin)*j/2),X-.18,y,.34,subdued,1);
    }
    for(const b of s.boundaries||[])line(scene,[[px(b),Y,0],[px(b),Y+H,0]],orange,.65);
    if(s.phases) s.phases.forEach((phase,i)=>text(scene,phase,px(i+1.5),Y+H+.29,.31,subdued));
    text(scene,nice(xmin),X,Y-.33,.34,subdued);
    text(scene,nice(xmax),X+W,Y-.33,.34,subdued);
    text(scene,s.xlabel,X+W/2,Y-.42,.40,pale);
    const drawings=s.series.map((v,j)=>{
      const coords=v.points.map(([x,y])=>new THREE.Vector3(px(x),py(y),.1+j*.03));
      const geo=new THREE.BufferGeometry().setFromPoints(coords);
      const color=seriesColors[j];
      const obj=s.kind==='scatter'
        ?new THREE.Points(geo,new THREE.PointsMaterial({color,size:.079,sizeAttenuation:true}))
        :new THREE.Line(geo,new THREE.LineBasicMaterial({color}));
      scene.add(obj);return {geo,count:coords.length,obj};
    });
    return (p,width)=>{
      for(const {geo,count,obj} of drawings){
        const progress = .02 + p / .75;
        geo.setDrawRange(0, Math.ceil(THREE.MathUtils.clamp(progress, 0, 1) * count));
        // Orthographic point size is in CSS pixels.
        if(obj.isPoints)obj.material.size=width<450?3:4;
      }
    };
  }
  // Edges show connectivity. The moving pulses illustrate a forward pass, without
  // assigning invented weights or sensor values to the fitted networks.
  function networkDiagram(layerSizes, left, right, centerY, height, radius, noiseInput = false) {
    const layers = layerSizes.map((count, i) => {
      const x = left + (right-left)*i/(layerSizes.length-1);
      const spacing = height / (Math.max(...layerSizes)-1);
      return Array.from({length:count}, (_,j) => {
        const y = centerY + ((count-1)/2-j)*spacing;
        const color = noiseInput && i===0 && j===count-1 ? orange : mint;
        const node = mesh(scene,new THREE.CircleGeometry(radius,24),
          new THREE.MeshBasicMaterial({color}),x,y,.25);
        return {x,y,color,node};
      });
    });
    const passes = [];
    for (let i=1; i<layers.length; i++) {
      const signals = [];
      for (const a of layers[i-1]) for (const b of layers[i]) {
        line(scene,[[a.x,a.y,.10],[b.x,b.y,.10]],0x557268);
        const pulse=mesh(scene,new THREE.CircleGeometry(radius*.40,12),
          new THREE.MeshBasicMaterial({color:a.color}),a.x,a.y,.19);
        signals.push({a,b,pulse});
      }
      passes.push(signals);
    }
    return progress => {
      const elapsed=Math.min(1,progress)*passes.length;
      const stage=Math.min(passes.length-1,Math.floor(elapsed)), t=elapsed-stage;
      passes.forEach((signals,k)=>signals.forEach(({a,b,pulse})=>{
        pulse.visible=k===stage;
        if(pulse.visible)pulse.position.set(a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,.19);
      }));
      layers.forEach((nodes,k)=>nodes.forEach(({node,color})=>{
        node.material.color.setHex(k<=stage+1?color:0x719184);
        node.scale.setScalar(k===stage+1?1+.42*t:1);
      }));
    };
  }

  function neuralPredictor() {
    text(scene,'Distillation column · one forward pass',-5.42,2.52,.40,subdued,0);
    const run=networkDiagram([3,5,5,1],-2.95,2.74,0,3.35,.15);
    ['FlowC1','Temp1','ΔPressureC1'].forEach((value,i)=>
      text(scene,value,-3.22,(1-i)*3.35/4,.40,pale,1));
    text(scene,'Predicted yield',3.08,0,.40,mint,0);
    text(scene,'Sensor readings',-3.68,-2.14,.36,subdued);
    text(scene,'Two hidden layers',-.12,-2.14,.36,subdued);
    text(scene,'Output',3.26,-2.14,.36,subdued);
    return p=>run(Math.min(1,p/.88));
  }

  function compareNetworks(s) {
    text(scene,'Same column records · same four inputs',-5.42,2.52,.39,subdued,0);
    line(scene,[[0,-2.06,.08],[0,2.05,.08]],0x486454);
    const runs=[[5,5],[3]].map((hidden,i)=>{
      const cx=i===0?-2.84:2.84;
      text(scene,i===0?'Larger network':'Compact network',cx,1.73,.54,pale);
      const run=networkDiagram([4,...hidden,1],cx-1.92,cx+1.68,.04,1.83,.095,true);
      text(scene,i===0?'5 + 5 hidden neurons':'3 hidden neurons',cx,-1.34,.38,pale);
      text(scene,'Noise span  '+nice(s.spans[i])+' pp',cx,-1.89,.38,orange);
      return run;
    });
    text(scene,'Orange input = synthetic noise     ·     pp = percentage points of predicted yield',0,-2.53,.29,subdued);
    return p=>runs.forEach(run=>run(Math.min(1,p/.88)));
  }

  function decisionRecap(s) {
    text(scene,'From the analysis to the next decision',-5.42,2.52,.40,subdued,0);
    const markers=s.steps.map(([action,detail],i)=>{
      const y=1.38-i*1.52;
      if(i<2)line(scene,[[-5.42,y-.72,.08],[5.42,y-.72,.08]],0x39584e);
      text(scene,action,-5.04,y+.15,.52,pale,0);
      text(scene,detail,-5.04,y-.36,.36,subdued,0);
      return rect(scene,-5.36,y-.05,.065,.76,mint);
    });
    return p=>markers.forEach((marker,i)=>marker.material.color.setHex(i<=p*3?mint:0x486454));
  }

  function shapeMonitor(s) {
    text(scene,'Monitor aligned batch trajectories',-5.43,2.52,.39,subdued,0);
    text(scene,'Shape score distance',-5.43,1.76,.49,pale,0);
    text(scene,'Hotelling T² · temperature and tank level',-5.43,1.26,.28,subdued,0);
    text(scene,'Inspect the curves',.36,1.76,.49,pale,0);
    text(scene,'Dryer temperature (°C)',.36,1.26,.31,subdued,0);
    const scores=s.series[0].points.slice(0,4), left=-3.63;
    const columns=scores.map(([batch,score],i)=>{
      const y=.53-.63*i, color=i===0?orange:mint;
      text(scene,'Batch '+batch,-5.43,y,.36,pale,0);
      rect(scene,left+1.17,y,2.34,.18,0x2b483c);
      const bar=rect(scene,left,y,1,.18,color);
      bar.position.z=.09;
      text(scene,nice(score),-.52,y,.33,color,1);
      return [bar,score/scores[0][1]*2.34];
    });
    const traces=s.series.slice(1);
    const leftPlot=.90, bottom=-1.24, width=4.42, height=2.12;
    const all=traces.flatMap(v=>v.points.map(([,y])=>y));
    const lo=Math.floor(Math.min(...all)/10)*10,hi=Math.ceil(Math.max(...all)/10)*10;
    for(const y of [lo,hi]){
      const pos=bottom+height*(y-lo)/(hi-lo);
      line(scene,[[leftPlot,pos,.11],[leftPlot+width,pos,.11]],0x557268);
      text(scene,String(y),leftPlot-.13,pos,.28,subdued,1);
    }
    for(const [i,name] of ['Break-up','Heat','Cool'].entries()){
      const x=leftPlot+width*(i+.5)/3;
      text(scene,name,x,bottom-.25,.29,subdued);
      if(i)line(scene,[[leftPlot+width*i/3,bottom,.11],[leftPlot+width*i/3,bottom+height,.11]],0x486454);
    }
    const drawings=traces.map(({name,points},i)=>{
      const color=i===0?mint:orange;
      const coords=points.map(([x,y])=>[leftPlot+(Math.floor(x/31)+(x%31)/30)*width/3,
        bottom+(y-lo)*height/(hi-lo),.17+i*.01]);
      text(scene,name,leftPlot+width*(i+.5)/2,-2.14,.36,color);
      return line(scene,coords,color).geometry;
    });
    return p=>{
      for(const [bar,w] of columns){
        const length=w*Math.min(1,.12+p*2.7);bar.scale.x=length;bar.position.x=left+length/2;
      }
      drawings.forEach(geo=>geo.setDrawRange(0,Math.ceil(geo.attributes.position.count*Math.min(1,.08+p*1.35))));
    };
  }

  function batchTable(s) {
    text(scene,'Phase fingerprints and the lab result',-5.42,2.55,.40,subdued,0);
    const cols=[-4.60,-2.01,.92,3.98], rows=[];
    rect(scene,0,1.52,10.84,1.02,0x2b483c);
    s.columns.forEach((name,i)=>{
      text(scene,name,cols[i],1.69,.40,pale);
      text(scene,s.units[i],cols[i],1.32,.30,subdued);
    });
    s.rows.forEach((values,row)=>{
      const layer=new THREE.Group(),y=.48-1.08*row;
      scene.add(layer);rows.push(layer);
      line(layer,[[-5.42,y-.52,.11],[5.42,y-.52,.11]],0x3e5a50);
      values.forEach((value,i)=>text(layer,value,cols[i],y,.49,i===3?orange:mint));
    });
    return p=>rows.forEach((row,i)=>{row.visible=p>=i*.13;});
  }

  function disposeScene(){
    scene.userData.equipmentReflection?.dispose();
    const materials=new Set();
    scene.traverse(o=>{if(o.isInstancedMesh)o.dispose();o.geometry?.dispose();if(o.material)materials.add(o.material);});
    for(const mat of materials){mat.map?.dispose();mat.dispose();}
  }
  function publicationCover(s) {
    const animate=buildIndustrialEquipment(scene,paper,s.series,{mesh,text,line,rect},'cover');
    const ink=0x1d383d;
    const credit=paper==='noise'?'Digital Chemical Engineering   /   2026':'Book chapter   /   2022';
    text(scene,credit,-5.42,2.40,.38,0x366257,0);
    line(scene,[[-5.38,2.07,.10],[.88,2.07,.10]],0x83a59a);
    s.titleLines.forEach((v,i)=>text(scene,v,-5.43,1.56-i*.64,.68,ink,0));
    s.authors.forEach((name,i)=>text(scene,name,-5.42,-.34-i*.37,.39,ink,0));
    return animate;
  }
  let animateScene;
  const scene=new THREE.Scene();
  scene.background=new THREE.Color(0x13271f);
  scene.add(new THREE.HemisphereLight(0xfff4d7,0x526d61,2.2));
  const key=new THREE.DirectionalLight(0xffffff,3.8);key.position.set(-3,6,5);scene.add(key);
  if(s.kind==='plant'){
    animateScene=buildIndustrialEquipment(scene, paper, s.series, {mesh, text, line, rect});
  }
  else if(s.kind==='batchCover'||s.kind==='noiseCover')animateScene=publicationCover(s);
  else if(s.kind==='bars')animateScene=bars(s);
  else if(s.kind==='network')animateScene=neuralPredictor();
  else if(paper==='review')animateScene=buildReviewScene(s,scene,{mesh,text,line,rect,networkDiagram});
  else if(s.kind==='networkPair')animateScene=compareNetworks(s);
  else if(s.kind==='recap')animateScene=decisionRecap(s);
  else if(s.kind==='shapeMonitor')animateScene=shapeMonitor(s);
  else if(s.kind==='table')animateScene=batchTable(s);
  else if(paper==='noise')animateScene=buildNoiseScene(s,scene,{mesh,text,line,rect});
  else animateScene=plot(s);
  return {scene, animate: animateScene, dispose: disposeScene};
}
