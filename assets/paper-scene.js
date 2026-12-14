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
  const mint = 0x71e6d3, orange = 0xffb378, pale = 0xf1f7ff, subdued = 0xb1cbd9;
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
    if (window.SiteLanguage) {
      value = window.SiteLanguage.label(String(value));
      if (!value.startsWith('DOI') && /^(fr|it|pt|de)/.test(document.documentElement.lang)) {
        value = value.replace(/(\d)\.(\d)/g,'$1,$2');
      }
    } else if (window.Spanish) {
      value = window.Spanish.label(String(value));
      if (!value.startsWith('DOI')) value = value.replace(/(\d)\.(\d)/g,'$1,$2');
    }
    const tile=document.createElement('canvas'), ctx=tile.getContext('2d');
    const font='600 64px system-ui, sans-serif';
    ctx.font=font;tile.width=Math.ceil(ctx.measureText(value).width)+10;tile.height=84;
    ctx.font=font;ctx.textBaseline='middle';ctx.fillStyle='#'+color.toString(16).padStart(6,'0');
    ctx.fillText(value,4,43);
    const texture=new THREE.CanvasTexture(tile);texture.colorSpace=THREE.SRGBColorSpace;
    const sprite=new THREE.Sprite(new THREE.SpriteMaterial({map:texture,depthTest:false}));
    const size = window.SiteLanguage ? height * .88 : height;
    sprite.scale.set(size*tile.width/tile.height,size,1);
    sprite.center.set(align,.5);sprite.position.set(x,y,2);sprite.renderOrder=10;parent.add(sprite);return sprite;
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
    const isNoise=paper==='noise';
    const reference=items.findIndex(([label])=>/noise|random/i.test(label));
    const guide=reference<0?null:rect(scene,left+available*items[reference][1]/max,.04,.021,3.54,orange);
    if(guide)guide.position.z=.13;
    const message=isNoise?(group===1?'Noise sets a reference for this fit':'Shuffled target  ·  Noise outranks both sensors'):
      s.limit?'First component  ·  91.3% versus 57.9%':s.longLabels?'Inspect agitation during heating':'Heating times  ·  43 min and 30 min';
    const insight=text(scene,message,0,s.note?-2.54:-2.06,.345,subdued);
    text(scene,s.axis,-5.34,2.60,.37,subdued,0);legend(s.series);
    if(s.note)text(scene,s.note,0,-2.02,.32,subdued);
    items.forEach(([label],i)=>{
      const center=1.5-(i+.5)*(3.45/items.length)+.28;
      text(scene,shortLabel(label),left-.17,center,.43,pale,1);
      s.series.forEach((v,j)=>{
        const value=v.points[i][1],w=available*value/max,y=center+((group-1)/2-j)*.29;
        rect(scene,left+available/2,y,available,.21,0x214251);
        const noiseReference=group===1 && /noise|random normal/i.test(label);
        const color=noiseReference?orange:seriesColors[j];
        const bar=rect(scene,left,y,1,.21,color);bar.position.z=.09;
        const amount=text(scene,nice(value),5.35,y,.34,color,1);
        rows.push({bar,w,amount,i,j});
      });
    });
    return p=>{
      insight.visible=p>=.56;
      for(const {bar,w,amount,i,j} of rows){
        const delay=i*.042+(isNoise?j*.39:j*.1);
        const f=isNoise && j===0 && group===2 ? 1 : ramp(p,delay-.04,delay+.315);
        bar.scale.x=w*f;bar.position.x=left+w*f/2;
        amount.visible=f>.8;
      }
      if(guide){
        const original=items[reference][1];
        const target=s.series.at(-1).points[reference][1];
        const value=THREE.MathUtils.lerp(original,target,ramp(p,.4,.75));
        guide.position.x=left+available*value/max;
        guide.scale.y=ramp(p,.17,.43);
      }
    };
  }

  // Extruded screen-space segments give the same visible weight on retina and
  // non-retina displays. Do not smooth sharp setpoint changes or phase breaks.
  function pen(parent,points,color,weight=.032) {
    const geometry=new THREE.BufferGeometry();
    const vertices=new THREE.BufferAttribute(new Float32Array((points.length-1)*18),3);
    geometry.setAttribute('position',vertices);
    const path=mesh(parent,geometry,new THREE.MeshBasicMaterial({color,side:THREE.DoubleSide}));
    path.frustumCulled=false;
    function update(coords){
      let k=0;
      for(let j=1;j<coords.length;j++){
        const [x,y,z=.18]=coords[j-1], [X,Y]=coords[j];
        const d=weight*.5/(Math.hypot(X-x,Y-y)||1), dx=(y-Y)*d,dy=(X-x)*d;
        vertices.setXYZ(k++,x+dx,y+dy,z);vertices.setXYZ(k++,x-dx,y-dy,z);vertices.setXYZ(k++,X+dx,Y+dy,z);
        vertices.setXYZ(k++,X+dx,Y+dy,z);vertices.setXYZ(k++,x-dx,y-dy,z);vertices.setXYZ(k++,X-dx,Y-dy,z);
      }
      vertices.needsUpdate=true;
    }
    update(points);
    return {path,update,show:n=>geometry.setDrawRange(0,6*Math.max(0,n-1))};
  }
  function dot(x,y,color,r=.075) {
    return mesh(scene,new THREE.CircleGeometry(r,24),new THREE.MeshBasicMaterial({color}),x,y,.38);
  }
  const ramp=(p,a,b)=>THREE.MathUtils.smoothstep(p,a,b);
  function signal(values,colour,low,high) {
    const data=values.map((v,i)=>[1.04+4.22*i/(values.length-1),-2.28+.5*(v-low)/(high-low),.18]);
    const graph=pen(scene,data,colour,.027);
    const tip=dot(...data[0].slice(0,2),colour,.047);
    return p=>{
      const i=Math.round((values.length-1)*p);
      graph.show(i+1);tip.position.set(...data[i]);
    };
  }
  function trajectory(s) {
    const x0=-4.76,w=9.68,py=t=>-1.42+3*(t-10)/80;
    const elapsed=!s.phases, align=!!s.clock;
    const px=u=>x0+w*u;
    const names=['Break-up','Heating','Cooling'];
    const runs=s.clock || s.series;
    const end=Math.max(...runs.map(r=>r.points.at(-1)[0]));
    text(scene,s.axis,-5.42,2.52,.40,pale,0);
    for(const t of [10,30,50,70,90]){
      line(scene,[[x0,py(t),0],[px(1),py(t),0]],0x385361);
      text(scene,String(t),x0-.17,py(t),.33,subdued,1);
    }
    const ticks=new THREE.Group(),aligned=new THREE.Group();
    scene.add(ticks,aligned);
    if(elapsed||align)for(const t of [0,30,60,90,120,end])text(ticks,String(t),px(t/end),-1.72,.31,subdued);
    for(let i=0;i<4;i++)text(aligned,String(i+1),px(i/3),-1.72,.31,subdued);
    text(ticks,'Elapsed time (min)',.05,-2.14,.36,pale);
    text(aligned,'Progress within each phase',.05,-2.14,.36,pale);
    names.forEach((v,i)=>text(aligned,v,px((i+.5)/3),1.92,.34,subdued));
    if(elapsed)text(ticks,runs.map(run=>run.points.at(-1)[0]).join(' vs ')+' min',5.38,2.52,.37,mint,1);
    const half=text(aligned,align?'Heating midpoint':'Aligned by recipe phase',5.38,2.52,.37,mint,1);
    const changing=text(scene,'Aligning phase boundaries',5.38,2.52,.36,subdued,1);
    const target=elapsed?Math.round((runs[0].transitions[1]+runs[1].transitions[1])/2):0;
    const guide=rect(scene,x0,.08,.019,3.04,0xd4e7ef);
    const data=s.series.map((v,j)=>{
      const colour=seriesColors[j];
      // For the transition, map each resampled point back to its physical
      // minute within the corresponding phase. Adjacent endpoints stay distinct.
      const bounds=align?[0,...runs[j].transitions]:null;
      const coords=v.points.map(([x,t],k)=>{
        const phase=Math.floor(k/31);
        const first=align?bounds[phase]:0;
        const last=align?(phase===2?runs[j].points.at(-1)[0]:bounds[phase+1]-1):0;
        const clock=align?THREE.MathUtils.lerp(first,last,(k%31)/30):x;
        return {minute:clock,position:(x-1)/3,y:py(t)};
      });
      const path=pen(scene,coords.map(c=>[px(c.minute/end),c.y]),colour,.041);
      const mark=dot(x0,0,colour,.085);
      const boundaries=[0,1].map(i=>{
        const bar=rect(scene,0,.08,.014,3.04,elapsed||align?colour:0x507987);
        bar.visible=j===0||elapsed||align;
        return bar;
      });
      const keyX=j===0?-2.8:2.8;
      text(scene,v.name,keyX,-2.62,.37,colour);
      const label=elapsed?names[1+Number(target>=v.transitions[1])]:
        v.points[46][1].toFixed(1)+' °C';
      const compare=text(scene,label,keyX,2.00,.38,colour);
      const vertices=coords.map(c=>[0,c.y]);
      return {coords,path,mark,boundaries,compare,vertices};
    });
    let previousBlend=-1;
    const read=elapsed?text(scene,target+' min',px(target/end),2,.35,pale):null;
    return p=>{
      const blend=elapsed?0:align?ramp(p,.07,.45):1;
      ticks.visible=blend===0;aligned.visible=blend===1;
      changing.visible=blend>0&&blend<1;
      const compare=p>=(elapsed ? .57 : .48) && (elapsed || align);
      const u=elapsed ? target/end*ramp(p,0,.57) : align ? .5 : ramp(p,0,.78);
      guide.visible=elapsed || !align || compare;
      guide.position.x=px(u);
      if(read)read.visible=compare;
      if(align)half.visible=compare;
      data.forEach(({coords,path,mark,boundaries,compare:note,vertices},j)=>{
        boundaries.forEach((bar,i)=>{
          const a=(runs[j].transitions?.[i]??0)/end;
          bar.position.x=px(elapsed||align?THREE.MathUtils.lerp(a,(i+1)/3,blend):(i+1)/3);
        });
        if(align && previousBlend!==blend){
          coords.forEach((c,i)=>vertices[i][0]=px(THREE.MathUtils.lerp(c.minute/end,c.position,blend)));
          path.update(vertices);
        }
        const index=elapsed?Math.min(Math.round(u*end),coords.length-1):Math.round(92*u);
        if(!elapsed&&!align)path.show(index+1);
        mark.visible=guide.visible;
        mark.position.set(px(elapsed?coords[index].minute/end:coords[index].position),coords[index].y,.35);
        note.visible=compare;
        if(align)note.position.y=-2.14;
      });
      previousBlend=blend;
    };
  }

  function scatter(s){
    const points=s.series[0].points, assay=s.section==='2.1';
    const x0=assay?1:0,x1=assay?71:90;
    const x=v=>-4.72+9.56*(v-x0)/(x1-x0),y=v=>-1.82+3.55*(v-4)/1.6;
    text(scene,s.axis,-5.42,2.52,.42,pale,0);
    text(scene,points.length+' finished batches',5.40,2.52,.35,mint,1);
    for(const v of [4,4.4,4.8,5.2,5.6]){
      line(scene,[[x(x0),y(v),0],[x(x1),y(v),0]],0x385361);
      text(scene,v.toFixed(1),x(x0)-.12,y(v),.32,subdued,1);
    }
    for(const v of assay?[1,15,30,45,60,71]:[0,15,30,45,60,75,90]){
      text(scene,String(v),x(v),-2.12,.33,subdued);
    }
    text(scene,s.xlabel,0,-2.58,.38,pale);
    const marks=points.map(([a,b])=>dot(x(a),y(b),mint,.054));
    const band=rect(scene,x(assay?34:15),-.05,assay?.18:x(20)-x(10),3.55,0x2d4b5c);
    const note=text(scene,assay?'Batch 34  ·  '+points.find(r=>r[0]===34)[1].toFixed(2)+'%':'Torque CV  ·  10–20%',0,2.03,.34,orange);
    return p=>{
      band.visible=note.visible=p>.5;
      marks.forEach((mark,i)=>{
        const a=points[i][0], selected=p>.5 && (assay?a===34:a>=10&&a<=20);
        mark.scale.setScalar(ramp(p,.41*i/points.length-.03,.41*i/points.length+.06)*(selected?1.45:1));
        mark.material.color.setHex(selected?orange:mint);
      });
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
        line(scene,[[a.x,a.y,.10],[b.x,b.y,.10]],0x577a8e);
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
        pulse.visible=k===stage && progress<1;
        if(pulse.visible)pulse.position.set(a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,.19);
      }));
      layers.forEach((nodes,k)=>nodes.forEach(({node,color})=>{
        node.material.color.setHex(k<=stage+1?color:0x719184);
        node.scale.setScalar(k===stage+1?1+.29*Math.sin(Math.PI*t):1);
      }));
    };
  }

  function neuralPredictor() {
    text(scene,'Distillation column · one forward pass',-5.42,2.52,.40,subdued,0);
    const run=networkDiagram([3,5,5,1],-2.95,2.74,0,3.35,.15);
    ['FlowC1','Temp1','ΔPressureC1'].forEach((value,i)=>
      text(scene,value,-3.22,(1-i)*3.35/4,.40,pale,1));
    text(scene,'Predicted yield',3.08,0,.40,mint,0);
    text(scene,'Model inputs',-3.68,-2.14,.36,subdued);
    text(scene,'ΔPressureC1 = P(t) − P(t − 1)   ·   consecutive samples',0,-2.64,.315,subdued);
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
    return p=>runs.forEach((run,i)=>run(ramp(p,.02+i*.18,.68+i*.19)));
  }

  function decisionRecap(s) {
    text(scene,'From the analysis to the next decision',-5.42,2.52,.40,subdued,0);
    const markers=s.steps.map(([action,detail],i)=>{
      const y=1.38-i*1.52;
      if(i<2)line(scene,[[-5.42,y-.72,.08],[5.42,y-.72,.08]],0x39584e);
      text(scene,action,-5.04,y+.15,.52,pale,0);
      text(scene,detail,-5.04,y-.36,.36,subdued,0);
      const marker=rect(scene,-5.36,y-.05,.065,.76,mint);
      const points=s.examples[i];
      const values=points.map(a=>a[1]),lo=Math.min(...values),hi=Math.max(...values);
      const x=idx=>2.64+2.55*idx/(points.length-1);
      const coords=values.map((v,k)=>[x(k),y-.42+.81*(v-lo)/(hi-lo)]);
      if(i===1){
        const xs=points.map(a=>a[0]),min=Math.min(...xs),max=Math.max(...xs);
        const dots=points.map(([v],k)=>dot(2.64+2.55*(v-min)/(max-min),coords[k][1],orange,.028));
        return t=>dots.forEach((o,j)=>o.visible=j<dots.length*t);
      }
      const trace=pen(scene,coords,mint,.024);
      return t=>{trace.show(Math.ceil(t*values.length));marker.scale.y=t;};
    });
    return p=>markers.forEach((run,i)=>run(ramp(p,i*.15-.02,i*.15+.29)));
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
      rect(scene,left+1.17,y,2.34,.18,0x214251);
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
      line(scene,[[leftPlot,pos,.11],[leftPlot+width,pos,.11]],0x577a8e);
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
      return {stroke:pen(scene,coords,color,.033), count:coords.length};
    });
    const assay=text(scene,'Separate lab assay   ·   Batch 34   ·   '+s.assay+'% residual solvent',-.18,-2.60,.33,orange);
    return p=>{
      assay.visible=p>=.61;
      for(const [bar,w] of columns){
        const length=w*Math.min(1,.12+p*2.7);bar.scale.x=length;bar.position.x=left+length/2;
      }
      drawings.forEach(({stroke,count})=>stroke.show(Math.ceil(count*ramp(p,.24,.70))));
    };
  }

  function batchTable(s) {
    text(scene,'Phase fingerprints and the lab result',-5.42,2.55,.40,subdued,0);
    const cols=[-4.60,-2.01,.92,3.98], rows=[];
    rect(scene,0,1.52,10.84,1.02,0x214251);
    s.columns.forEach((name,i)=>{
      text(scene,name,cols[i],1.69,(window.Spanish || window.SiteLanguage) ? .35 : .40,pale);
      text(scene,s.units[i],cols[i],1.32,.30,subdued);
    });
    s.rows.forEach((values,row)=>{
      const layer=new THREE.Group(),y=.48-1.08*row;
      scene.add(layer);
      const assay=new THREE.Group();layer.add(assay);rows.push({layer,assay});
      line(layer,[[-5.42,y-.52,.11],[5.42,y-.52,.11]],0x325363);
      values.forEach((value,i)=>text(i===3?assay:layer,value,cols[i],y,.49,i===3?orange:mint));
    });
    return p=>rows.forEach(({layer,assay},i)=>{
      const join=ramp(p,.43+i*.08,.60+i*.08);
      layer.visible=p>=i*.12;
      layer.position.y=(1-ramp(p,i*.12,i*.12+.14))*.15;
      assay.visible=join>0;
      assay.position.x=.66*(1-join);
    });
  }

  function disposeScene(){
    scene.userData.equipmentReflection?.dispose();
    const materials=new Set(), geometries=new Set();
    scene.traverse(o=>{
      if(o.isInstancedMesh)o.dispose();
      if(o.geometry && !o.isSprite)geometries.add(o.geometry);
      if(o.material)materials.add(o.material);
    });
    for(const geometry of geometries)geometry.dispose();
    for(const mat of materials){mat.map?.dispose();mat.dispose();}
  }
  function publicationCover(s) {
    const animate=buildIndustrialEquipment(scene,paper,s.series,{mesh});
    const credit={review:'Reaction Chemistry & Engineering   /   2022',
      noise:'Digital Chemical Engineering   /   2026',batch:'Book chapter   /   2022'};
    text(scene,credit[paper],-5.48,2.41,.335,mint,0);
    line(scene,[[-5.45,2.08,.10],[.46,2.08,.10]],0x577482);
    const review=paper==='review';
    const credits=review?[0,2,4].map(i=>s.authors.slice(i,i+2).join('   ·   ')):s.authors;
    s.titleLines.forEach((v,i)=>{
      const title=text(scene,v,-5.50,1.56-i*(review?.55:.61),i===0?.68:review?.48:.565,pale,0);
      if(title.scale.x>6.05)title.scale.multiplyScalar(6.05/title.scale.x);
    });
    credits.forEach((name,i)=>{
      const author=text(scene,name,-5.48,(review?-.89:-.32)-i*.39,review?.32:.38,subdued,0);
      if(author.scale.x>6.1)author.scale.multiplyScalar(6.1/author.scale.x);
    });
    if(review)text(scene,'DOI  '+s.doi,-5.48,-2.42,.34,mint,0);
    const plate=rect(scene,3.14,.13,4.96,4.00,0x153847);
    plate.position.z=-3;
    for(let i=0;i<11;i++){
      const x=.94+i*.44;
      line(scene,[[x,-1.85,-2.9],[x,2.12,-2.9]],0x204353);
    }
    for(let i=0;i<9;i++){
      const y=-1.69+i*.45;
      line(scene,[[.68,y,-2.9],[5.60,y,-2.9]],0x204353);
    }
    text(scene,paper==='batch'?'Agitated dryer':'Tray column',3.14,2.47,.38,pale);
    let sweep;
    if(review){
      text(scene,'Vapour',1.96,-2.32,.37,orange);
      text(scene,'Liquid',4.24,-2.32,.37,mint);
      rect(scene,1.05,-2.32,.38,.055,orange);
      rect(scene,3.45,-2.32,.38,.055,mint);
    }else{
      const dryer=paper==='batch';
      const values=dryer?s.series[0].points.map(r=>r[1]):s.reference;
      sweep=signal(values,dryer?mint:orange,dryer?0:-3,dryer?100:3);
      text(scene,dryer?'Batch 1   /   Receiver level (%)':'Synthetic input   /   Model only',3.16,-2.62,.32,subdued);
    }
    return p=>{animate(p);sweep?.(p);};
  }
  let animateScene;
  const scene=new THREE.Scene();
  scene.background=new THREE.Color(0x0d2330);
  scene.add(new THREE.HemisphereLight(0xfff4d7,0x526d61,2.2));
  const key=new THREE.DirectionalLight(0xffffff,3.8);key.position.set(-3,6,5);scene.add(key);
  if(s.kind.endsWith('Cover'))animateScene=publicationCover(s);
  else if(s.kind==='lines')animateScene=trajectory(s);
  else if(s.kind==='scatter')animateScene=scatter(s);
  else if(s.kind==='bars')animateScene=bars(s);
  else if(s.kind==='network')animateScene=neuralPredictor();
  else if(paper==='review')animateScene=buildReviewScene(s,scene,{mesh,text,line,rect,networkDiagram,pen,ramp});
  else if(s.kind==='networkPair')animateScene=compareNetworks(s);
  else if(s.kind==='recap')animateScene=decisionRecap(s);
  else if(s.kind==='shapeMonitor')animateScene=shapeMonitor(s);
  else if(s.kind==='table')animateScene=batchTable(s);
  else if(paper==='noise')animateScene=buildNoiseScene(s,scene,{mesh,text,line,rect,ramp});
  else throw Error('Unknown film scene '+s.kind);
  return {scene, animate: animateScene, dispose: disposeScene};
}
