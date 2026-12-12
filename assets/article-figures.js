// Controls change the engineering question, input or model being examined.
(() => {
  const {element,vector,plot,bars,legend,table,colors,fmt} = ArticlePlots;
  const [green,rust,blue] = colors;
  const note=(parent,text)=>parent.append(element('p',text,'plot-note'));
  const series=(name,points,kind,color)=>({name,points,kind,color});
  const xy=(name,x,y)=>series(name,x.map((v,i)=>[v,y[i]]));
  const models=['Larger network','Compact network'];
  const phases=['Cake break-up','Heating','Cooling'];
  function drawing(parent,label,height=190) {
    const w=Math.max(160,Math.floor(parent.getBoundingClientRect().width));
    const svg=vector('svg',{viewBox:'0 0 '+w+' '+height,role:'img','aria-label':label,class:'concept-drawing',height,width:'100%'});
    parent.append(svg);
    return {svg,w};
  }
  function edge(svg,x1,y1,x2,y2,stroke='#acbbaa'){
    svg.append(vector('line',{x1,y1,x2,y2,stroke,'stroke-width':1.5}));
  }
  function dot(svg,x,y,r,fill){
    svg.append(vector('circle',{cx:x,cy:y,r,fill,stroke:'var(--paper)','stroke-width':1.2}));
  }
  function network(parent,layers,highlightNoise=false,focusLayer){
    const {w,svg}=drawing(parent,'Neural network with '+layers.join(', ')+' units in successive layers',165);
    const positions=layers.map((n,k)=>Array.from({length:n},(_,j)=>[
      15+(w-30)*k/(layers.length-1), 81+(j-(n-1)/2)*28
    ]));
    positions.slice(1).forEach((col,k)=>{
      for(const a of positions[k])for(const b of col){
        edge(svg,...a,...b,'#b3c9cf');
        const pulse=vector('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],pathLength:1,
          class:'pulse',stroke:k===0&&highlightNoise&&a===positions[0].at(-1)?rust:blue});
        pulse.style.setProperty('--stage',k);
        svg.append(pulse);
      }
    });
    positions.forEach((col,k)=>col.forEach(([x,y],j)=>dot(svg,x,y,6,
      focusLayer!==undefined && focusLayer!==(k===0?0:k===layers.length-1?2:1) ? '#c1cbbf' :
        k===0 && highlightNoise && j===col.length-1 ? rust : k===layers.length-1?blue:green)));
    legend(parent,[['Inputs · '+layers[0],green],['Hidden units · '+layers.slice(1,-1).join(' + '),green],['Yield estimate',blue]]);
  }
  function fittedTree(parent,s,limit){
    const {svg,w}=drawing(parent,'Fitted tree with '+limit+' splits. Rust nodes split on synthetic noise.',210);
    let leaf=0,depth=0;
    function layout(id,level){
      depth=Math.max(depth,level);
      if(id<0 || id>=limit)return {index:leaf++,level};
      const [feature,left,right]=s.splits[id],children=[layout(left,level+1),layout(right,level+1)];
      return {id,feature,children,index:(children[0].index+children[1].index)/2,level};
    }
    const root=layout(0,0), first=s.splits.findIndex(a=>a[0]===s.noiseFeature);
    const x=n=>8+(w-16)*n.index/(leaf-1),y=n=>10+190*n.level/depth;
    function branch(n){
      for(const child of n.children || []){
        svg.append(vector('path',{d:'M'+x(n)+' '+y(n)+'V'+(y(n)+y(child))/2+'H'+x(child)+'V'+y(child),fill:'none',stroke:'#9caf9e','stroke-width':1.5}));
        branch(child);
      }
      dot(svg,x(n),y(n),n.children?Math.min(4.3,w/leaf*.45):2.4,n.children?(n.feature===s.noiseFeature?rust:green):'#869990');
      if(n.children){
        svg.lastChild.classList.add('tree-split');
        svg.lastChild.style.animationDelay=(n.id*.024)+'s';
      }
      if(n.id===first)svg.append(vector('circle',{cx:x(n),cy:y(n),r:7,fill:'none',stroke:rust,'stroke-width':1.8}));
    }
    branch(root);
    legend(parent,[['Process split',green],['Noise split',rust],['Terminal group','#869990']]);
    note(parent,limit===s.splits.length?'First noise split at '+(first+1)+' · '+limit+' splits in the full fit.':limit+' retained splits · '+leaf+' terminal groups · zero noise splits.');
  }
  const options=(label,names,draw,initial=0)=>({label,names,draw,initial});
  const single=draw=>options('',[],draw);
  const title=(parent,value)=>parent.append(element('p',value,'plot-unit'));
  function exchanger(){
    const names=['Regression','Monitoring','Experiment design'];
    return options('Engineering task',names,(p,i)=>{
      const {svg,w}=drawing(p,'Countercurrent exchanger. A hot stream in the tube flows right. The cold annular stream flows left.',188);
      const left=w*.18,right=w*.82;
      const caption=(x,y,msg,colour='#163c49')=>{
        const label=vector('text',{x,y,'text-anchor':'middle'},msg);
        label.style.fill=colour;
        svg.append(label);
      };
      const path=(d,stroke,thickness,flow=false)=>{
        svg.append(vector('path',{d,stroke,'stroke-width':thickness,fill:'none','stroke-linejoin':'round',
          class:flow?'exchanger-flow':''}));
      };
      svg.append(vector('rect',{x:left,y:47,width:right-left,height:81,rx:10,fill:'#c4e7ef',stroke:blue,'stroke-width':1.7}));
      const cold='M'+(right-13)+' 27V64H'+(left+13)+'V27';
      const hot='M10 90H'+(w-10);
      path(cold,blue,5);path(hot,rust,18);
      path(cold,'#e1faff',2,true);path(hot,'#ffdea3',3,true);
      path('M'+(left+7)+' 37l6-10 6 10',blue,3);
      path('M'+(w-23)+' 84l10 6-10 6','#fff4e2',2);
      caption(left+13,17,'Cold out',blue);caption(right-13,17,'Cold in',blue);
      caption(24,118,'Hot in',rust);caption(w-26,118,'Hot out',rust);
      caption(w/2,153,['Q = U A ΔTₗₘ','Q measured − Q predicted','Flow setting → measured duty'][i]);
      caption(w/2,176,'Countercurrent flow');
      note(p,[
        'At steady state with negligible heat loss, estimate the overall coefficient U from heat duty Q, area A and the log mean temperature difference ΔTₗₘ.',
        'Compare heat duty with its expected value at similar flows and inlet temperatures. A persistent shift in the residual warrants investigation.',
        'Use observations from completed trials to select the next flow setting within the experimental limits.'
      ][i]);
    });
  }
  function forest(){
    return options('Follow a forest prediction',['Sample records','Split on sensors','Average trees'],(p,i)=>{
      const {w,svg}=drawing(p,'Three illustrative bootstrap trees contribute to one mean yield prediction',150);
      [0,1,2].forEach(k=>{
        const cx=w*(k+.5)/3, spread=w/24;
        edge(svg,cx,20,cx-spread,56);edge(svg,cx,20,cx+spread,56);
        if(k!==1){edge(svg,cx-spread,56,cx-1.6*spread,76);edge(svg,cx-spread,56,cx-.4*spread,76);
          for(const d of [1.6,.4])dot(svg,cx-d*spread,76,3.8,blue);}
        if(k!==0){edge(svg,cx+spread,56,cx+.4*spread,76);edge(svg,cx+spread,56,cx+1.6*spread,76);
          for(const d of [1.6,.4])dot(svg,cx+d*spread,76,3.8,blue);}
        dot(svg,cx,20,6,i===0?rust:green);
        for(const v of [-1,1]) dot(svg,cx+spread*v,56,4.6,i===1?rust:green);
        svg.append(vector('text',{x:cx,y:100,'text-anchor':'middle'},'Tree '+(k+1)));
        edge(svg,cx,106,w/2,132,i===2?rust:'#c7d2c7');
      });
      dot(svg,w/2,133,6,i===2?rust:green);
      note(p,[
        'Each tree receives a bootstrap sample of the column records. A record can appear more than once in a sample.',
        'A tree chooses among candidate sensor splits to separate groups with different mean yields.',
        'Average the trees’ yield estimates for a new record. The published split contributions also let engineers screen sensors.'
      ][i]);
    });
  }
  function yieldTrend(s){
    const pts=s.samples.map(([d,v])=>[Date.parse(d+'T00:00:00Z'),v]);
    const counts=Array(18).fill(0);
    pts.forEach(([,v])=>counts[Math.floor((v-65)*2)]++);
    return options('View of the same samples',['Sample history','Yield distribution'],(p,i)=>{
      if(!i)plot(p,{series:[series('Column sample',pts)],date:true,xLabel:'Sampling date',yLabel:'Constructed yield (%)'});
      else plot(p,{series:[{name:'Samples',kind:'bins',binWidth:.5,points:counts.map((n,j)=>[65.25+.5*j,n])}],xLabel:'Constructed yield (%)',yLabel:'Sample count',xDomain:[65,74],yDomain:[0,Math.max(...counts)],describe:([x,n])=>fmt(x-.25)+'–'+fmt(x+.25)+'% yield · '+n+' samples'});
    });
  }
  function rules(s){
    const [t,l,h]=s.splits;
    const names=['High temperature','Cooler · low flow','Cooler · middle flow','Cooler · high flow'];
    return options('Operating group',names,(p,i)=>{
      const rows=[['Temp1',i===0?'≥ '+t+' °F':'< '+t+' °F']];
      if(i) rows.push(['FlowC1',[null,'< '+l,l+' to < '+h,'≥ '+h][i]+' MSCFD']);
      rows.push(['Samples in group',s.leaves[i].count],['Mean yield',s.leaves[i].value.toFixed(2)+'%']);
      table(p,['Tree rule','Selected group'],rows);
    },2);
  }
  function yieldShade(v){
    const stops=[[120,84,168],[66,102,167],[35,137,144],[73,173,129],[160,206,102],[250,230,91]];
    const t=Math.max(0,Math.min(4.999,(v-65)*5/9)),k=Math.floor(t);
    return 'rgb('+stops[k].map((c,j)=>Math.round(c+(t-k)*(stops[k+1][j]-c))).join(',')+')';
  }
  function columnMap(s){
    const domain={xLabel:'FlowC1 (MSCFD)',yLabel:'Temp1 (°F)',xDomain:[150,530],yDomain:[103,176],ticks:[200,300,400,500],yTicks:[110,130,150,170],plotRatio:8.24/3.35};
    if(s.kind==='partitions'){
      const [t,l,h]=s.splits,group=([x,y])=>y>=t?0:x<l?1:x<h?2:3;
      const leaves=s.leaves.map((leaf,i)=>s.rows.filter(r=>group(r)===i));
      return options('Locate an operating group',['Hot','Cool · low flow','Cool · middle flow','Cool · high flow'],(p,i)=>{
        const example=leaves[i][Math.floor(leaves[i].length/2)];
        plot(p,{...domain,series:[{kind:'dots',name:'Column record',points:s.rows,paint:r=>yieldShade(s.leaves[group(r)].value)}],
          selected:s.rows.indexOf(example),lines:[[150,t,530,t],[l,103,l,t],[h,103,h,t]],
          describe:r=>'Flow '+fmt(r[0])+' MSCFD · '+fmt(r[1])+' °F · recorded yield '+fmt(r[2])+'% · tree mean '+fmt(s.leaves[group(r)].value)+'%'});
        legend(p,s.leaves.map((v,k)=>[['Hot','Low flow','Middle flow','High flow'][k]+' · '+v.value.toFixed(2)+'%',yieldShade(v.value)]));
      },2);
    }
    // Fixed bins in physical coordinates. Resizing cannot change the bin membership.
    const bins=new Map(),root3=Math.sqrt(3),rad=.32;
    for(const [flow,temp,v] of s.rows){
      const u=(flow-150)*8.24/380, vv=(temp-103)*3.35/73;
      const q=(root3*u-vv)/(3*rad),r=2*vv/(3*rad);
      let a=Math.round(q),b=Math.round(r);const c=Math.round(-q-r);
      const da=Math.abs(a-q),db=Math.abs(b-r),dc=Math.abs(c+q+r);
      if(da>db && da>dc)a=-b-c;else if(db>dc)b=-a-c;
      const key=a+','+b;
      if(!bins.has(key))bins.set(key,[150+380*rad*root3*(a+b/2)/8.24,103+73*1.5*rad*b/3.35,0,0]);
      const cell=bins.get(key);cell[2]+=v;cell[3]++;
    }
    const pts=[...bins.values()].map(([x,y,total,n])=>[x,y,total/n,n]);
    return single(p=>{
      plot(p,{...domain,series:[{kind:'hex',name:'Populated bin',points:pts,rx:rad/8.24,ry:rad/3.35,paint:r=>yieldShade(r[2])}],
        describe:([x,y,v,n])=>'Bin near '+fmt(x)+' MSCFD and '+fmt(y)+' °F · '+n+(n===1?' sample':' samples')+' · mean yield '+fmt(v)+'%'});
      legend(p,[65,69.5,74].map(v=>[v+'% yield',yieldShade(v)]));
    });
  }
  function applications(s){
    return options('Engineering application',['Monitoring','Uncertainty','System identification'],(p,i)=>{
      const v=[[0],[1,2],[3,4]][i].map(j=>s.series[j]);
      plot(p,{series:v,band:i===1?v.map(t=>t.points):null,xLabel:['Workbook row','Held-out observation','Elapsed time (min)'][i],yLabel:['Reactor pressure (workbook units)','Predicted yield (%)','Dryer temperature (°C)'][i]});
    });
  }
  function batchLines(s){
    if(!s.phases)return options('Show recipe phases for',s.series.map(v=>v.name),(p,i)=>{
      const run=s.series[i],times=[0,...run.transitions,run.points.at(-1)[0]];
      const bands=['Break-up','Heat','Cool'].map((name,k)=>[times[k],times[k+1],name]);
      plot(p,{series:s.series,xLabel:s.xlabel,yLabel:s.axis,bands,selected:85,integerX:true});
      note(p,'Shading follows '+run.name+'. At 85 min, batch 1 is heating and batch 12 is cooling.');
    });
    return options('Compare recipe phases',['Whole batch',...phases],(p,i)=>{
      const start=i || 1, end=i ? i+1 : 4;
      // Adjacent phases share a boundary index but have separate endpoint measurements.
      const traces=s.series.map(v=>{
        const perPhase=v.points.length/s.phases.length;
        return {...v,points:i?v.points.slice((i-1)*perPhase,i*perPhase):v.points};
      });
      const all=s.series.flatMap(v=>v.points.map(r=>r[1])), lo=Math.min(...all),hi=Math.max(...all);
      const middle=start+.5;
      const index=traces[0].points.findIndex(r=>Math.abs(r[0]-middle)<.00001);
      plot(p,{series:traces,yLabel:s.axis,xLabel:s.xlabel,xDomain:[start,end],yDomain:[lo,hi],
        bands:i?[]:[[1,2,'Break-up'],[2,3,'Heat'],[3,4,'Cool']],
        ticks:i?[start,middle,end]:[1,2,3,4], lines:i?[]:[[2,lo,2,hi],[3,lo,3,hi]],selected:Math.max(index,0)});
      if(i){
        const values=traces.map(v=>v.name+' · '+fmt(v.points.find(r=>Math.abs(r[0]-middle)<.00001)[1])+' °C');
        note(p,phases[i-1]+' midpoint. '+values.join('   /   '));
      }else note(p,'1–2  Cake break-up    ·    2–3  Heating    ·    3–4  Cooling');
    });
  }
  function batchScores(s){
    return options('Follow batch 34',['Score distance','Dryer trajectory'],(p,i)=>{
      if(!i){
        const pts=s.series[0].points.map(([batch,v])=>['Batch '+batch,v]);
        bars(p,[series('Combined score distance',pts)],'Hotelling T² · temperature and tank level');
      }else{
        const traces=s.series.slice(1).map(v=>({...v,points:v.points.map(([k,t])=>[1+Math.floor(k/31)+(k%31)/30,t])}));
        const ts=traces.flatMap(v=>v.points.map(r=>r[1])),lo=Math.min(...ts),hi=Math.max(...ts);
        plot(p,{series:traces,xLabel:'Aligned phase index',yLabel:'Dryer temperature (°C)',ticks:[1,2,3,4],lines:[[2,lo,2,hi],[3,lo,3,hi]]});
      }
    });
  }
  function profiles(s){
    const labels=['Random normal noise','Pressure change (bar)','FlowC1 (MSCFD)','Temp1 (°F)'];
    return options('Vary one model input',labels,(p,i)=>{
      const j=[3,0,1,2][i],[low,high]=s.domains[j];
      const traces=s.profiles.map((v,k)=>series(models[k],v[j].map((y,n)=>[low+(high-low)*n/(v[j].length-1),y]),'line',k===0?rust:green));
      plot(p,{series:traces,xLabel:labels[i],yLabel:'Predicted yield (%)',yDomain:i?[66,72.5]:[70,72],
        describe:([x],v)=>{
          const idx=v.points.findIndex(r=>r[0]===x);
          return labels[i]+' '+fmt(x)+' · larger '+traces[0].points[idx][1].toFixed(2)+'% yield · compact '+traces[1].points[idx][1].toFixed(2)+'% yield';
        }});
    });
  }
  function mixture(s){
    const names=['Oil and density','Oil fraction','Density','Random reference'];
    return options('Inspect the mixture samples',names,(p,i)=>{
      const units=['Oil fraction (%)','Density (kg/m³)','Standard normal reference'];
      const pts=s.samples.map((r,j)=>i?[j+1,r[i-1]]:[r[1],r[0],'Sample '+(j+1)]);
      plot(p,{series:[series('Mixture sample',pts,i?'line':'dots')],yLabel:units[i?i-1:0],xLabel:i?'Sample in collection order':units[1]});
    });
  }
  function design(s){
    const shades=['#687a9c','#4f8294','#3a857f','#397447'];
    return single(p=>{
      plot(p,{series:[{kind:'site',name:'Design location',points:s.sites,paint:r=>shades[Math.min(3,Math.floor(r[3]*4))]}],
        xLabel:'X2 · coded factor',yLabel:'X1 · coded factor',xDomain:[-3.5,3.5],yDomain:[-2.5,2.5],ticks:[-3,0,3],
        selected:s.sites.findIndex(r=>r[2]===4),
        describe:([x,y,n,v])=>'X2 '+fmt(x)+' · X1 '+fmt(y)+' · '+n+(n===1?' trial':' trials')+' · scaled response '+fmt(v)});
      legend(p,shades.map((c,i)=>[i*.25+'–'+(i+1)*.25,c]));
      note(p,'Numbers count trials at each location. Colour shows the scaled Rosenbrock response.');
    });
  }
  function refits(s){
    const reference=s.distributions.at(-1), active=s.distributions.slice(0,-1);
    return options('Compare with fresh noise',active.map(d=>d.name),(p,i)=>{
      const rows=[active[i],reference].map((d,j)=>series(d.name,d.bins.map((n,k)=>[(k+.5)*100/d.bins.length,n]),'line',j?rust:green));
      plot(p,{series:rows,xLabel:'Forest contribution (%) · 2-point bins',yLabel:'Number of refits',xDomain:[0,100],ticks:[0,25,50,75,100]});
      note(p,'Median contribution across '+s.refits.toLocaleString('en')+' refits · '+active[i].name+' '+fmt(active[i].median)+'% · random reference '+fmt(reference.median)+'%.');
    });
  }
  function search(s){
    const cutoffs=[9,20,50,s.records.length];
    return options('Trials completed',cutoffs.map(n=>String(n)),(p,i)=>{
      const runs=s.records.slice(0,cutoffs[i]);
      const best=runs.reduce((a,b)=>a[4]>b[4]?a:b);
      const pts=runs.map(r=>[r[1],r[2],r[0],r[4]]);
      plot(p,{series:[{kind:'dots',name:'Tested setting',points:pts,paint:r=>r[2]<=9?blue:green,radius:4}],
        xLabel:'X1 · tested setting',yLabel:'X2 · tested setting',xDomain:[-2.4,2.4],yDomain:[-1.6,3],selected:runs.indexOf(best),
        describe:([x,y,k,v])=>'Trial '+k+' · X1 '+fmt(x)+' · X2 '+fmt(y)+' · response '+fmt(v)});
      legend(p,[['Initial design',blue],['Probability of improvement',green]]);
      note(p,'Best response through trial '+runs.length+' was '+fmt(best[4])+' at trial '+best[0]+'.');
    });
  }
  function recipe(s){
    switch(s.kind){
      case 'triangle': return exchanger();
      case 'forestScreen': return forest();
      case 'yieldTrend': return yieldTrend(s);
      case 'noiseCutoff': {
        const ref=s.ranking.find(([k])=>k.includes('noise'))[1];
        return options('Sensor screening',['All selected tags','Above noise'],(p,i)=>
          bars(p,[series('Published forest',s.ranking.filter(row=>!i || row[1]>ref))],'Forest contribution (%)',{reference:ref}));
      }
      case 'tree': return rules(s);
      case 'partitions': case 'yieldHex': return columnMap(s);
      case 'network': return options('Follow a yield prediction',['Input readings','Hidden layers','Output'],(p,i)=>{
        network(p,[3,5,5,1],false,i);
        note(p,[
          'The three inputs are FlowC1, Temp1 and the change in PressureC1 between samples.',
          'Each hidden unit combines weighted inputs and applies a nonlinear activation. A second layer combines the first layer’s outputs.',
          'The output combines the last hidden activations into one estimate of constructed yield.'
        ][i]);
      });
      case 'curveFits': {
        const names=['Straight line','One hidden unit','Two hidden units'];
        return options('Fit to the cooler records',names,(p,i)=>plot(p,{series:[
          series('Training samples',s.samples,'dots','#8b9c8c'),xy(names[i],s.grid,s.curves[i])
        ],xLabel:'FlowC1 (MSCFD)',yLabel:'Constructed yield (%)'}),2);
      }
      case 'noiseResponse': return single(p=>bars(p,[series('Average prediction span',models.map((m,i)=>[m,s.spans[i]]))],'Yield response to noise (percentage points)'));
      case 'applications':return applications(s);
      case 'bars': {
        if(s.series.length>1){
          const max=s.limit || Math.max(...s.series.flatMap(v=>v.points.map(r=>r[1])));
          return options('Compare measurements',['Both',...s.series.map(v=>v.name)],(p,i)=>bars(p,i?[s.series[i-1]]:s.series,s.axis,{limit:max}));
        }
        const points=s.series[0].points;
        const noise=points.find(([name])=>/noise|random/i.test(name));
        if(noise) return options('Compare with the random input',['Selected variables','Above noise'],(p,i)=>{
          const rows=i?points.filter(r=>r[1]>noise[1]):points;
          bars(p,[series(s.series[0].name,rows)],s.axis,{limit:Math.max(...points.map(r=>r[1])),reference:noise[1]});
          if(s.note)note(p,s.note);
        });
        return single(p=>bars(p,s.series,s.axis));
      }
      case 'lines':return batchLines(s);
      case 'scatter':return single(p=>plot(p,{series:s.series.map(v=>({...v,kind:'dots'})),xLabel:s.xlabel,yLabel:s.axis}));
      case 'table':return single(p=>table(p,s.columns.map((h,i)=>i?h+' · '+s.units[i]:h),s.rows));
      case 'recap':return single(p=>table(p,['Engineering task','Use of the dryer records'],s.steps));
      case 'shapeMonitor':return batchScores(s);
      case 'prunedTree': {
        const cutoff=s.splits.findIndex(row=>row[0]===s.noiseFeature);
        return options('Tree complexity',['Full tree','Stop before noise'],(p,i)=>fittedTree(p,s,i?cutoff:s.splits.length));
      }
      case 'networkPair':return options('Hidden layers',models,(p,i)=>{
        title(p,'Pressure change, flow, temperature and noise → yield');
        network(p,i?[4,3,1]:[4,5,5,1],true);
        note(p,'The rust-coloured input is synthetic noise. Across the repository refit its sweep spans '+fmt(s.spans[i])+' percentage points of average predicted yield.');
      });
      case 'responseProfiles':return profiles(s);
      case 'mixture':return mixture(s);
      case 'pcaResult':return options('Principal component',s.series.map(v=>v.name),(p,i)=>{
        bars(p,[s.series[i]],'Absolute loading',{limit:1});
        note(p,s.series[i].name+' explains '+fmt(s.variance[i])+'% of the variance across the three standardized variables.');
      });
      case 'rsmPlan':return design(s);
      case 'rsmRefits':return refits(s);
      case 'bayesSearch':return search(s);
      case 'bayesLengths':return options('Track the same search',['Length scales','Tested dummy input'],(p,i)=>{
        const traces=i?[series('X3',s.records.map(r=>[r[0],r[1]]))]:['X1','X2','X3 · dummy'].map((name,k)=>series(name,s.records.map(r=>[r[0],r[k+2]])));
        plot(p,{series:traces,xLabel:'Trial number',yLabel:i?'Tested X3 setting':'Gaussian-process length scale (log scale)',
          ticks:[1,25,50,75,100],logY:!i,yDomain:i?[-3,3]:[.1,10],yTicks:i?[-3,0,3]:[.1,1,10]});
      });
      default:throw new Error('Unsupported article figure '+s.kind);
    }
  }

  const filmData=document.querySelector('[data-film] script[type="application/json"]');
  const filmScenes=filmData && JSON.parse(filmData.textContent);
  const renders=new Map();
  const resize=new ResizeObserver(entries=>{
    for(const entry of entries)renders.get(entry.target)();
  });
  for(const graphic of document.querySelectorAll('.article-graphic')){
    const embedded=graphic.querySelector('script[type="application/json"]');
    const scene=embedded?JSON.parse(embedded.textContent):filmScenes[Number(graphic.dataset.study)-1];
    const config=recipe(scene);
    let selected=config.initial || 0, lastWidth=0;
    const body=element('div',undefined,'article-plot');
    const controls=[];
    function draw(force=false){
      const width=Math.floor(body.getBoundingClientRect().width);
      if(!width || (!force && width===lastWidth))return;
      lastWidth=width;
      body.replaceChildren();
      config.draw(body,selected);
    }
    function choose(i){
      selected=i;
      controls.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
      draw(true);
    }
    if(config.names.length){
      const field=element('fieldset',undefined,'figure-choices');
      field.append(element('legend',config.label));
      config.names.forEach((name,i)=>{
        const b=element('button',name);
        b.type='button';
        b.setAttribute('aria-pressed',String(i===selected));
        b.addEventListener('click',()=>choose(i));
        controls.push(b);field.append(b);
      });
      graphic.append(field);
    }
    graphic.append(body);
    renders.set(body,()=>draw());
    resize.observe(body);
    draw();
  }
})();
