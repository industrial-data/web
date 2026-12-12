// Data-backed Three.js scenes for the noise paper.
function buildNoiseScene(s, scene, {mesh, text, line, rect, ramp}) {
  const pale=0xf1f7ff, sage=0xb1cbd9, grid=0x456675, mint=0x71e6d3, blue=0x86bedf, amber=0xffb378;
  const colors=[mint,blue,amber];
  const label=(v,x,y,h=.36,c=pale,align=0)=>text(scene,v,x,y,h,c,align);
  const rule=(x,y,X,Y,c=grid,z=.09)=>line(scene,[[x,y,z],[X,Y,z]],c);
  const clamp=v=>Math.max(0,Math.min(1,v));
  const scale=(value,lo,hi,left,right)=>left+(right-left)*(value-lo)/(hi-lo);
  function dot(x,y,r,c) {
    return mesh(scene,new THREE.CircleGeometry(r,20),new THREE.MeshBasicMaterial({color:c}),x,y,.23);
  }
  // A thin ribbon stays legible when the canvas is downscaled for the stills.
  function trace(values,px,py,color) {
    const vertices=[];
    for(let i=1;i<values.length;i++){
      const x=px(i-1),y=py(values[i-1]),X=px(i),Y=py(values[i]);
      const length=Math.hypot(X-x,Y-y),dx=-(Y-y)*.014/length,dy=(X-x)*.014/length;
      vertices.push(x+dx,y+dy,.20,x-dx,y-dy,.20,X+dx,Y+dy,.20,
                    X+dx,Y+dy,.20,x-dx,y-dy,.20,X-dx,Y-dy,.20);
    }
    const geometry=new THREE.BufferGeometry();
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));
    mesh(scene,geometry,new THREE.MeshBasicMaterial({color,side:THREE.DoubleSide}));
    return geometry;
  }
  function reveal(geometry,n){
    geometry.setDrawRange(0,Math.min(Math.max(0,n-1)*6,geometry.attributes.position.count));
  }
  function prunedTree() {
    const cutoff=s.splits.findIndex(([feature])=>feature===s.noiseFeature);
    label('Full yield tree',-5.36,2.52,.51);
    label('Pruned yield tree',.57,2.52,.51);
    label(s.splits.length+' splits',-5.35,1.97,.39,sage);
    label(cutoff+' splits',.58,1.97,.39,mint);
    rule(0,-2.61,0,2.58);

    // The full and stopped diagrams walk the same fitted tree in split order.
    // Each missing child or split beyond the cutoff becomes a terminal leaf.
    function draw(count,left,width,levelHeight) {
      let leaf=0;
      function layout(id,depth) {
        const y=1.40-depth*levelHeight;
        if(id<0 || id>=count) return {x:left+width*leaf++/count,y,id:-1};
        const [feature,l,r]=s.splits[id];
        const children=[layout(l,depth+1),layout(r,depth+1)];
        return {id,feature,children,y,x:(children[0].x+children[1].x)/2};
      }
      const kept=count===cutoff, marks=[], laterEdges=[], branchesBySplit=[];
      function branches(node) {
        const {id,feature,x,y,children}=node;
        if(id<0){
          const leaf=dot(x,y,kept ? .047 : .031,sage);
          if(kept)branchesBySplit.push([leaf,node.parent]);
          return;
        }
        for(const child of children){
          const middle=(y+child.y)/2;
          const edge=line(scene,[[x,y,.11],[x,middle,.11],[child.x,middle,.11],[child.x,child.y,.11]],
            kept?0x7fae98:0x728c7f);
          if(id>=cutoff)laterEdges.push(edge);
          if(kept)branchesBySplit.push([edge,id]);
          child.parent=id;
          branches(child);
        }
        const isNoise=feature===s.noiseFeature;
        let mark;
        if(isNoise){
          mark=rect(scene,x,y,.106,.106,amber);mark.rotation.z=Math.PI/4;mark.position.z=.25;
        }else{
          mark=dot(x,y,kept ? .085 : .051,mint);
        }
        if(kept && id===0)label('Temp1',x+.19,y,.29,sage);
        marks.push({id,isNoise,mark});
      }
      branches(layout(0,0));
      return {marks,laterEdges,branchesBySplit};
    }
    const full=draw(s.splits.length,-5.35,4.92,.237);
    const kept=draw(cutoff,.65,4.61,.50);
    const first=full.marks.find(node=>node.id===cutoff).mark.position;
    const ring=mesh(scene,new THREE.RingGeometry(.113,.145,36),
      new THREE.MeshBasicMaterial({color:amber}),first.x,first.y,.29);
    const key=rect(scene,-5.20,-2.13,.14,.14,amber);key.rotation.z=Math.PI/4;
    label('Split on noise',-4.95,-2.13,.37,amber);
    label('Ring marks its first use at split '+(cutoff+1),-5.35,-2.59,.31,sage);
    label('Only process signals remain',.58,-2.13,.39,mint);
    label('Temp1  ·  FlowC1  ·  ΔPressureC1',.58,-2.59,.31,sage);
    return p=>{
      ring.scale.setScalar(1+.36*Math.sin(Math.PI*clamp((p-.12)/.40)));
      // When the narration says to stop, dim the growth added beyond the cutoff.
      for(const {id,isNoise,mark} of full.marks){
        if(id>=cutoff && !isNoise)mark.material.color.setHex(p>=.50?0x82a397:mint);
      }
      for(const edge of full.laterEdges)edge.material.color.setHex(p>=.50?0x577366:0x728c7f);
      const size=Math.ceil(cutoff*ramp(p,.4,.76));
      for(const [object,id] of kept.branchesBySplit)object.visible=id<size;
      for(const {id,mark} of kept.marks){
        mark.visible=id<size;
        mark.scale.setScalar(id===size-1&&size<cutoff?1.33:1);
      }
    };
  }

  function responseProfiles() {
    label('Predicted yield (%)',-5.40,2.53,.44);
    const modelColors=[amber,mint];
    ['Larger · 5 + 5 neurons','Compact · 3 neurons'].forEach((name,i)=>{
      const x=-.82+i*3.23;
      rect(scene,x,2.52,.29,.052,modelColors[i]);
      label(name,x+.23,2.52,.33,modelColors[i]);
    });
    label('Process inputs',-5.40,1.74,.44);
    label('Noise',.97,1.74,.44);
    label('Enlarged yield scale',5.39,1.72,.29,sage,1);
    rule(.32,-2.0,.32,1.96);
    const bottom=-1.24,top=1.23;
    const names=['ΔₜP (bar)','FlowC1','Temp1 (°C)','Random normal noise'];
    const moving=[];
    let guide;
    s.domains.forEach(([low,high],j)=>{
      const onNoise=j===3;
      const left=onNoise?1.27:-5.00+j*1.72;
      const width=onNoise?4.05:1.46;
      const ticks=onNoise?[70,71,72]:[66,69,72];
      const y=value=>scale(value,ticks[0],72,bottom,top);
      const n=s.profiles[0][j].length, x=i=>scale(i,0,n-1,left,left+width);
      for(const tick of ticks){
        rule(left,y(tick),left+width,y(tick));
        if(j===0||onNoise)label(String(tick),left-.10,y(tick),.29,sage,1);
      }
      label(String(+low.toFixed(1)),left,-1.52,.29,sage);
      label(String(+high.toFixed(1)),left+width,-1.52,.29,sage,1);
      label(names[j],left+width/2,-1.91,.34,pale,.5);
      for(const [i,profiles] of s.profiles.entries()){
        const values=profiles[j];
        trace(values,x,y,modelColors[i]);
        if(onNoise)moving.push({values,x,y,mark:dot(left,y(values[0]),.071,modelColors[i])});
      }
      if(onNoise){
        guide=rect(scene,left,(bottom+top)/2,.017,top-bottom,0x829b8c);
        guide.position.z=.16;
      }
    });
    label('Fixed for sweep   ·   354 std m³/h   /   57.2 °C   /   ΔₜP = 0 bar',0,-2.57,.34,sage,.5);
    return p=>{
      const n=moving[0].values.length, index=ramp(p,.07,.78)*(n-1);
      guide.position.x=moving[0].x(index);
      for(const {values,x,y,mark} of moving){
        const lo=Math.floor(index),fraction=index-lo;
        const value=values[lo]+fraction*(values[Math.min(lo+1,n-1)]-values[lo]);
        mark.position.set(x(index),y(value),.25);
      }
    };
  }
  function mixture() {
    label('51 samples in collection order',-5.45,2.50,.40,sage);
    label('Density and oil fraction',.62,2.50,.42,pale);
    const n=s.samples.length, left=-5.14, right=-.80, px=i=>scale(i,0,n-1,left,right);
    const traces=[],marks=[];
    const channels=[['Oil fraction (%)',13,22],['Density (kg/m³)',2500,3150],['Random normal',-3,3]];
    channels.forEach(([name,lo,hi],j)=>{
      const top=1.60-j*1.35, py=v=>scale(v,lo,hi,top-.86,top);
      label(name,left,top+.31,.35,colors[j]);label(lo+' to '+hi,right,top+.31,.28,sage,1);
      const values=s.samples.map(row=>row[j]);
      const avg=values.reduce((sum,v)=>sum+v,0)/n;
      rule(left,py(avg),right,py(avg));
      traces.push(trace(values,px,py,colors[j]));
      for(const index of [35,50])marks.push([index,dot(px(index),py(values[index]),.062,pale),j]);
    });
    label('1',left,-2.36,.30,sage,.5);label('Sample',-2.95,-2.36,.36,sage,.5);label('51',right,-2.36,.30,sage,.5);
    const x=v=>scale(v,2500,3150,.81,5.25), y=v=>scale(v,13,22,-1.62,1.56);
    label('Oil fraction (%)',.80,1.94,.34,sage);
    for(const v of [14,17,20]){rule(.80,y(v),5.24,y(v));label(String(v),.65,y(v),.29,sage,1);}
    for(const v of [2600,2850,3100])label(String(v),x(v),-1.94,.29,sage,.5);
    label('Density (kg/m³)',3.01,-2.38,.36,sage,.5);
    const points=s.samples.map(([oil,dens],i)=>dot(x(dens),y(oil),i===35||i===50?.088:.057,i===35||i===50?amber:mint));
    const focus=mesh(scene,new THREE.RingGeometry(.094,.116,28),new THREE.MeshBasicMaterial({color:pale}));
    const cursor=rect(scene,left,-.17,.017,3.55,0x597789);
    const annotations=[35,50].map(i=>{
      const g=new THREE.Group();scene.add(g);
      text(g,String(i+1),points[i].position.x+.14,points[i].position.y+.09,.30,amber,0);
      return [i,g];
    });
    return p=>{
      const count=Math.ceil(n*clamp(.05+1.55*p));
      traces.forEach((g,j)=>reveal(g,j===2?Math.ceil(n*ramp(p,.42,.78)):count));
      cursor.position.x=px(count-1);
      focus.position.copy(points[count-1].position);focus.position.z=.29;
      focus.visible=cursor.visible=count<n;
      points.forEach((v,i)=>v.visible=i<count);
      [...marks,...annotations].forEach(([i,v,j])=>v.visible=i<(j===2?Math.ceil(n*ramp(p,.42,.78)):count));
    };
  }

  function pcaResult() {
    label('Absolute PCA loading',-3.04,2.40,.43);
    label('Variance explained',3.65,2.40,.40,pale,.5);
    const left=-3.0,w=4.25, vLeft=2.31, vWidth=2.59, bars=[];
    for(const [i,name] of ['Oil fraction','Density','Noise'].entries()){
      const x=-5.10+i*2.50;dot(x,-2.55,.085,colors[i]);label(name,x+.17,-2.55,.34,colors[i]);
    }
    const add=(start,y,width,height,color)=>{
      const bar=rect(scene,start,y,1,height,color);bar.position.z=.14;bars.push({start,width,bar});
    };
    s.series.forEach((pc,i)=>{
      const y=1.53-i*1.22;
      label(pc.name,-5.30,y+.06,.52);
      label(['Keep','Noise leads','Beyond cutoff'][i],-5.30,y-.33,.32,i===0?mint:i===1?amber:sage);
      pc.points.forEach(([,value],j)=>add(left,y+(1-j)*.205,w*value,.146,colors[j]));
      rect(scene,vLeft+vWidth/2,y,vWidth,.24,0x214251);
      add(vLeft,y,vWidth*s.variance[i]/100,.24,0x87b2b0);
      label(s.variance[i].toFixed(1)+'%',5.43,y+.32,.37,sage,1);
    });
    for(const v of [0,.5,1]){const x=left+v*w;rule(x,-1.63,x,-1.72);label(String(v),x,-1.96,.29,sage,.5);}
    rule(left,-1.63,left+w,-1.63);
    rule(-5.30,.92,5.34,.92,0x799586);
    const noise=s.series[1].points[2][1];
    const value=text(scene,noise.toFixed(3),left+w+.08,.105,.28,amber,0);
    return p=>bars.forEach(({start,width,bar},i)=>{
      const offset=[-.03,.32,.49][Math.floor(i/4)];
      const w=width*ramp(p,offset,offset+.28);
      value.visible=p>.59;bar.scale.x=w;bar.position.x=start+w/2;
    });
  }

  const palette=[0x554080,0x47558b,0x3e668d,0x337c91,0x2f9190,0x3aa385,0x66b879,0x93c96c,0xc0d760,0xf2e263];
  function responseGrid(sites) {
    // Match the source notebook's linear interpolation on the complete 3 × 3 grid.
    const z=new Map(sites.map(([x,y,,value])=>[x+','+y,value]));
    function response(x,y){
      x=THREE.MathUtils.clamp(x,-3,3);
      y=THREE.MathUtils.clamp(y,-2,2);
      const x0=x<0?-3:0,y0=y<0?-2:0,dx=(x-x0)/3,dy=(y-y0)/2;
      const low=(1-dx)*z.get(x0+','+y0)+dx*z.get((x0+3)+','+y0);
      const high=(1-dx)*z.get(x0+','+(y0+2))+dx*z.get((x0+3)+','+(y0+2));
      return (1-dy)*low+dy*high;
    }
    const width=240,height=160,bytes=new Uint8Array(width*height*4);
    for(let j=0;j<height;j++)for(let i=0;i<width;i++){
      const v=response(6*(i+.5)/width-3,4*(j+.5)/height-2);
      const color=palette[Math.min(9,Math.floor(10*v))];
      bytes.set([color>>16,(color>>8)&255,color&255,255],4*(j*width+i));
    }
    const texture=new THREE.DataTexture(bytes,width,height);
    texture.colorSpace=THREE.SRGBColorSpace;texture.needsUpdate=true;
    return {texture,response};
  }
  function designAxes(left){
    const x=v=>scale(v,-3,3,left,left+3.68),y=v=>scale(v,-2,2,-1.07,1.32);
    for(const v of [-3,0,3]){rule(x(v),y(-2),x(v),y(2));label(String(v),x(v),-1.43,.31,sage,.5);}
    for(const v of [-2,0,2]){rule(left,y(v),left+3.68,y(v));label(String(v),left-.36,y(v),.31,sage,1);}
    label('X1',left-.42,1.66,.31,sage);label('X2',left+1.84,-1.78,.34,sage,.5);
    return {x,y};
  }
  function rsmPlan(){
    label('I-optimal response-surface design  ·  16 trials',-5.40,2.55,.39,sage);
    label('Trials per location',-4.72,1.96,.43);label('Interpolated response',1.09,1.96,.43);
    const plan=designAxes(-4.81),surface=designAxes(.96);
    const sites=[];
    for(const [x,y,count] of s.sites){
      const g=new THREE.Group();scene.add(g);
      const marker=rect(g,plan.x(x),plan.y(y),.45,.40,count===4?0xf1d66d:count===2?0xa4c5ab:0x516f65);
      marker.position.z=.14;
      text(g,String(count),plan.x(x),plan.y(y),.39,count===1?pale:0x16362d);
      sites.push(g);
    }
    // Lift the same bilinear interpolation into 3D, then return to the
    // orthographic plan. White dots are the only sampled factor locations.
    const {texture,response}=responseGrid(s.sites);
    const geometry=new THREE.PlaneGeometry(3.68,2.39,48,32);
    const pos=geometry.attributes.position;
    for(let i=0;i<pos.count;i++){
      pos.setZ(i,response(6*pos.getX(i)/3.68,4*pos.getY(i)/2.39));
    }
    const field=mesh(scene,geometry,new THREE.MeshBasicMaterial({map:texture,side:THREE.DoubleSide}),
      surface.x(0),surface.y(0),1.85);
    const samples=s.sites.map(([x,y,,z])=>({
      marker:dot(surface.x(x),surface.y(y),.052,pale),
      point:new THREE.Vector3(surface.x(x)-surface.x(0),surface.y(y)-surface.y(0),z)
    }));
    label('Numbers count projected trials',-3.0,-2.50,.32,sage,.5);
    palette.forEach((c,i)=>rect(scene,1.83+i*.22,-2.35,.224,.16,c));
    label('0',1.50,-2.35,.29,sage);label('1',4.04,-2.35,.29,sage);
    label('Scaled Rosenbrock response',2.92,-2.66,.29,sage,.5);
    return p=>{
      sites.forEach((g,i)=>g.visible=i<(.15+2.75*p)*sites.length);
      const tilt=ramp(p,.24,.45)*(1-ramp(p,.56,.79));
      field.visible=p>.19;
      field.rotation.x=-.94*tilt;
      field.scale.z=.001+1.27*tilt;
      field.updateMatrixWorld(true);
      for(const {marker,point} of samples){
        marker.visible=field.visible;
        marker.position.copy(point).applyMatrix4(field.matrixWorld);
        marker.position.z+=.08;
      }
    };
  }

  function rsmRefits(){
    label('One RSM design  ·  1,000 fresh noise draws',-5.40,2.50,.40,sage);
    label('X2 beats noise in '+(100*s.wins/s.refits).toFixed(0)+'% of refits',5.38,1.98,.40,mint,1);
    const left=-2.83,w=7.65,rows=[];
    s.distributions.forEach(({name,bins,median},i)=>{
      const y=1.28-i*.84,c=i===3?amber:i===2?blue:mint;
      label(['X2','X1','X3 · dummy','Random noise'][i],left-.28,y,.40,c,1);
      rule(left,y,left+w,y);
      const group=new THREE.Group();scene.add(group);
      const max=Math.max(...bins);
      bins.forEach((freq,j)=>{
        if(freq){
          const h=.55*freq/max;
          const bar=rect(group,left+w*(j+.5)/bins.length,y,w/bins.length,Math.max(h,.026),c);bar.position.z=.14;
        }
      });
      const marker=rect(group,left+w*median/100,y,.025,.59,pale);marker.position.z=.20;
      rows.push(group);
    });
    for(const tick of [0,25,50,75,100])label(String(tick),left+w*tick/100,-1.88,.31,sage,.5);
    label('Forest contribution (%)',.94,-2.23,.37,pale,.5);
    label('Each row scaled to its peak  ·  white marks the median',.94,-2.62,.29,sage,.5);
    const comparison=rect(scene,left+w*.5,1.28,w,.72,0x1b4052);
    comparison.position.z=.01;
    return p=>{
      rows.forEach((g,i)=>{
        const scale=ramp(p,.095*i-.03,.095*i+.27);
        g.position.y=(1.28-i*.84)*(1-scale);
        g.scale.y=scale;
      });
      comparison.visible=p>=.54;
    };
  }

  const runFraction=p=>p<.24?(.01+.08*clamp(p/.24)):.09+.91*clamp((p-.24)/.54);
  function bayesSearch(){
    label('Probability of improvement  ·  one simulated search',-5.4,2.52,.40,sage);
    label('Tested settings',1.0,1.93,.44);
    const rows=s.records,n=rows.length,left=-4.53,right=-.33,px=i=>scale(i,0,n-1,left,right);
    const lanes=[
      ['Response',.6,1,[4],[mint]],['X1 and X2',-2,3,[1,2],[mint,blue]],['Dummy X3',-3,3,[3],[amber]]
    ];
    const graphs=[];
    for(const [j,[name,lo,hi,cols,inks]] of lanes.entries()){
      const top=1.48-j*1.31,py=v=>scale(v,lo,hi,top-.70,top);
      if(j===1){label('X1',left,top+.29,.35,mint);label('X2',left+.57,top+.29,.35,blue);}
      else label(name,left,top+.29,.35,pale);
      label(lo+' to '+hi,right,top+.29,.29,sage,1);
      rect(scene,(left+px(8))/2,top-.35,px(8)-left,.70,0x214251);
      rule(left,top-.70,right,top-.70);
      cols.forEach((col,k)=>graphs.push(trace(rows.map(r=>r[col]),px,py,inks[k])));
    }
    label('1',left,-2.14,.28,sage,.5);label('Trial',-2.4,-2.18,.34,sage,.5);label('100',right,-2.14,.28,sage,.5);
    label('Shaded = 9 initial trials',-2.4,-2.59,.30,sage,.5);
    const x=v=>scale(v,-2,2,1.05,5.13),y=v=>scale(v,-1,3,-1.32,1.44);
    for(const v of [-2,0,2]){rule(x(v),y(-1),x(v),y(3));label(String(v),x(v),-1.60,.28,sage,.5);}
    for(const v of [-1,1,3]){rule(x(-2),y(v),x(2),y(v));label(String(v),.90,y(v),.28,sage,1);}
    label('X2',.58,1.75,.28,blue);label('X1',3.10,-1.90,.32,mint,.5);
    const early=new THREE.Color(0x688ed0),late=new THREE.Color(0xffdb63);
    const shade=f=>early.clone().lerp(late,f).getHex();
    const points=rows.map((r,i)=>dot(x(r[1]),y(r[2]),.072,shade(i/(n-1))));
    const best=mesh(scene,new THREE.RingGeometry(.117,.147,32),new THREE.MeshBasicMaterial({color:pale}),0,0,.33);
    const latest=mesh(scene,new THREE.RingGeometry(.086,.109,24),new THREE.MeshBasicMaterial({color:amber}));
    const guides=lanes.map((_,j)=>rect(scene,left,1.48-j*1.31-.35,.018,.70,sage));
    label('Early',.94,-2.33,.29,sage);
    for(let i=0;i<16;i++)rect(scene,1.88+i*.105,-2.33,.108,.13,shade(i/15));
    label('Late',3.58,-2.33,.29,sage);
    label('Ring = best response so far',3.0,-2.69,.29,sage,.5);
    return p=>{
      const count=Math.min(n,Math.max(1,Math.ceil(n*runFraction(p))));
      let bestIndex=0;
      points.forEach((pt,i)=>{pt.visible=i<count;if(pt.visible&&rows[i][4]>rows[bestIndex][4])bestIndex=i;});
      latest.position.copy(points[count-1].position);latest.position.z=.34;
      latest.visible=count<n && count-1!==bestIndex;
      best.position.set(points[bestIndex].position.x,points[bestIndex].position.y,.33);
      guides.forEach(g=>g.position.x=px(count-1));graphs.forEach(g=>reveal(g,count));
    };
  }

  function bayesLengths(){
    label('Same search  ·  100 trials',-5.40,2.50,.40,sage);
    const left=-4.70,right=5.13,rows=s.records,n=rows.length,px=i=>scale(i,0,n-1,left,right);
    label('Tested value of the dummy input (X3)',left,1.96,.40,pale);
    const topY=v=>scale(v,-3,3,.56,1.50);
    rule(left,topY(0),right,topY(0));
    for(const v of [-3,3])label(String(v),left-.17,topY(v),.28,sage,1);
    const graphs=[trace(rows.map(r=>r[1]),px,topY,amber)];
    label('GP length scale  ·  log axis',left,.10,.41,pale);
    [['X1',mint],['X2',blue],['X3 · dummy',amber]].forEach(([v,c],i)=>label(v,.70+1.32*i,.12,.34,c));
    const logY=v=>scale(Math.log10(v),-1,1,-1.82,-.37);
    for(const tick of [.1,1,10]){
      rule(left,logY(tick),right,logY(tick));label(String(tick),left-.16,logY(tick),.30,sage,1);
    }
    for(let j=0;j<3;j++)graphs.push(trace(rows.map(r=>r[j+2]),px,logY,colors[j]));
    for(const trial of [1,25,50,75,100])label(String(trial),px(trial-1),-2.16,.31,sage,.5);
    label('Trial',0,-2.55,.36,sage,.5);
    const cursor=rect(scene,left,-.16,.016,3.35,0x608390);
    const stable=1+rows.findLastIndex(r=>r[4]<10);
    const mark=dot(px(stable),logY(10),.073,amber), note=new THREE.Group();scene.add(note);
    text(note,'X3 stays at the upper bound from trial '+rows[stable][0],px(stable)+.19,logY(10)-.23,.31,amber,0);
    return p=>{
      const count=Math.ceil(n*clamp(.05+1.25*p));
      cursor.position.x=px(count-1);cursor.visible=count<n;
      graphs.forEach(g=>reveal(g,count));mark.visible=note.visible=count>stable;
    };
  }
  return {prunedTree,responseProfiles,mixture,pcaResult,rsmPlan,rsmRefits,bayesSearch,bayesLengths}[s.kind]();
}
