// Controls change a modelling decision, experimental condition or physical quantity.
// All scenario values come from the pinned data embedded in the lesson.
(() => {
  const {label} = ArticlePlots;
  const es = window.Spanish;
  const format = new Intl.NumberFormat(document.documentElement.lang, { maximumSignificantDigits: 4 });
  const fmt = n => typeof n === 'number' ? format.format(n) : n;
  const last = a => a[a.length - 1];
  const largest = points => points.reduce((a,b) => a[1] >= b[1] ? a : b);
  const mean = values => values.reduce((a,b) => a+b,0)/values.length;
  const parts = view => view.name.split(' · ');
  function html(tag, text, cls) {
    const node=document.createElement(tag);
    if (text !== undefined) node.textContent=label(text);
    if (cls) node.className=cls;
    return node;
  }

  // Match a comparison at the same conditions except for one explicit dimension.
  function companion(key, view, views) {
    const v=parts(view);
    const matching = (i,value) => views.find(other => parts(other).every((part,j) => part===(j===i?value:v[j])));
    const otherBatch = v[0]==='Batch 1'?'Batch 34':'Batch 1';
    switch(key) {
      case 'align': case 'tracking': case 'tank': case 'temperature':
        return matching(0,otherBatch);
      case 'identify': return matching(1,v[1]==='Observations'?'One-step prediction':'Observations');
      case 'soft':
        if(view.name==='Observed minus predicted') return null;
        return matching(0,view.name==='Observed yield'?'Linear prediction':'Observed yield');
      case 'discrepancy': case 'compare': case 'projection':
        return matching(0,parts(views.find(other=>parts(other)[0]!==v[0]))[0]);
      case 'thermal':
        return v[1]==='Residual'?null:matching(1,v[1]==='Observed change'?'Predicted temperature change':'Observed change');
      case 'iteration':
        return matching(2,v[2]==='Previous setting'?'Candidate next setting':'Previous setting');
      case 'warp':
        return {name:'Equal-time match',kind:'line',points:[[0,0],[60,60]]};
      case 'inventory': case 'response': case 'bellman': case 'planning': case 'learned-mpc':
        return matching(0,v[0]===parts(views[0])[0]?parts(last(views))[0]:parts(views[0])[0]);
      case 'active': {
        let best=-Infinity;
        return {name:'Best response so far',kind:'line',points:view.points.map(([x,y])=>[x,best=Math.max(best,y)])};
      }
      case 'uncertain':
        return matching(0,view.name==='95th percentile'?'5th percentile':'95th percentile');
      default: return null;
    }
  }

  // Translations are keyed by the complete English observation, including its values.
  // A changed dataset therefore cannot display an out-of-date numerical result.
  const sourceFormat = new Intl.NumberFormat('en', { maximumSignificantDigits: 4 });
  const sourceValue = value => typeof value === 'number' ? sourceFormat.format(value) : value;
  function interpretation(key, view, views, fmt) {
    const p=view.points, start=p[0], end=last(p), peak=largest(p);
    const low=p.reduce((a,b)=>a[1]<=b[1]?a:b);
    const span=peak[1]-low[1];
    const extreme=p.reduce((a,b)=>Math.abs(a[1])>=Math.abs(b[1])?a:b);
    const v=parts(view), cell=name=>p.find(row=>row[0]===name)?.[1];
    if (es) return es.interpretation({key,view,views,p,start,end,peak,low,extreme,v,cell,mean,fmt});
    switch(key) {
      case 'importance': {
        const floor=Math.max(cell('Random Normal Noise'),cell('Random Uniform Noise'));
        const above=p.filter(([name,y])=>!name.includes('Noise') && y>floor).map(([name])=>name);
        return (above.length?above.join(', ')+' exceed':'No displayed process tag exceeds')+' the higher of the two random-input importances ('+fmt(floor)+'%) for this model and target.';
      }
      case 'density-load': case 'tep-load':
        return peak[0]==='Random Normal'?'Random noise has the largest absolute loading ('+fmt(peak[1])+'). The study stops before the first component with this pattern.':
          peak[0]+' has the largest displayed loading ('+fmt(peak[1])+'). The random input has a loading of '+fmt(cell('Random Normal'))+'.';
      case 'penalty':
        return 'Changing only the random input spans '+fmt(cell('Random Normal Noise'))+' yield percentage points in this fit. Compare that span across network sizes.';
      case 'tep-gain': case 'screen':
        return peak[0]+' leads this subset with '+fmt(peak[1])+'% of total model importance. The percentages refer to the full fit.';
      case 'fpca':
        return 'The first shape accounts for '+fmt(start[1])+'% of the variation in '+view.name.toLowerCase()+'. The first three together account for '+fmt(p.reduce((a,row)=>a+row[1],0))+'%.';
      case 'temperature': case 'tank':
        return view.name+' reaches its highest recorded '+(key==='tank'?'tank level':'temperature')+' at '+fmt(peak[0])+' min, during '+peak[2]+'.';
      case 'align':
        return v[1]==='aligned'?'Both runs now allocate 31 positions to each recipe phase. A separation that remains is a difference in the measured trajectories at comparable phase progress.':
          'The selected run spans '+fmt(end[0])+' min. Switch to aligned phases to compare the same stages of the two runs.';
      case 'duration':return 'Batch '+peak[0]+' has the longest recorded '+view.name.toLowerCase()+' phase ('+fmt(peak[1])+' min). Its '+peak[2].toLowerCase()+'.';
      case 'finger':return 'During '+v[1]+', the peak is '+fmt(cell('Maximum'))+' °C and the phase finishes at '+fmt(cell('Final'))+' °C. Its mean is '+fmt(cell('Mean'))+' °C.';
      case 'tracking':return 'The largest absolute tracking error for '+view.name+' occurs at '+extreme[0]+' min during '+extreme[2]+'. Setpoint minus measurement is '+fmt(extreme[1])+' °C.';
      case 'events':return 'From '+start[2].split(' · ')[0]+' to '+end[2].split(' · ')[0]+', these tag readings belong to '+v[0]+'. They share one assay: '+start[2].split(' · ').pop()+'.';
      case 'warp':return 'The largest displacement on this path is '+Math.max(...p.map(([x,y])=>Math.abs(x-y)))+' sample positions. Departures from the diagonal pair measurements taken at different relative times.';
      case 'monitor':case 'batch-scores':return 'Batch '+peak[0]+' has the highest displayed '+view.y+' ('+fmt(peak[1])+'). Changing the diagnostic changes the kind of departure being measured.';
      case 'shape':
        return v[2]==='Residual'?'The largest absolute reconstruction error is '+fmt(Math.abs(extreme[1]))+' °C during '+extreme[2]+'. Compare it after changing the number of shapes.':
          'The reconstructed peak is '+fmt(peak[1])+' °C during '+peak[2]+'. Select Residual to see the variation left outside the retained shapes.';
      case 'active':return 'The best response in these 40 runs is '+fmt(peak[1])+', first reached on run '+peak[0]+'. The best-so-far line stays level when a new trial performs worse.';
      case 'length':return 'The inert factor’s fitted length scale finishes at '+fmt(end[1])+' on run '+end[0]+'. '+(end[1]>=9.999?'It has reached the configured upper bound of 10.':'The upper bound in this campaign is 10.');
      case 'inert':return 'The chosen X3 setting ranges from '+fmt(low[1])+' to '+fmt(peak[1])+' over these runs, even though X3 is absent from the response equation.';
      case 'design-points':return 'This design contains '+p.length+' plotted runs. Their log responses span '+fmt(low[1])+' to '+fmt(peak[1])+'. The data table shows the other two coordinates for each run.';
      case 'schedule':return start[0]+' finishes first at '+fmt(start[1])+' min. '+end[0]+' finishes last at '+fmt(end[1])+' min. Reordering changes individual completion times while the total processing time stays fixed.';
      case 'inventory': {
        const shortage=p.find(row=>Number(row[2].split('unfilled demand ')[1])>0);
        const arrival=p.find(row=>!row[2].startsWith('Received 0,'));
        return 'The order arrives on day '+arrival[0]+'. '+(shortage?'The first unfilled demand occurs on day '+shortage[0]+'.':'Demand is filled throughout the displayed period.');
      }
      case 'policy':return v[1]==='return'?'The largest terminal product on this control grid is '+fmt(peak[1])+' at U1 = '+peak[0]+'.':'The slope ranges from '+fmt(low[1])+' to '+fmt(peak[1])+'. A positive slope favours a small increase in U1 at that setting.';
      case 'response':case 'compare':case 'planning':case 'learned-mpc':
        return view.y+' finishes at '+fmt(end[1])+' for '+view.name+'. Compare the same quantity under another control setting.';
      case 'bellman':return 'With one interval remaining this first action gives '+fmt(start[1])+' additional y2 per unit of current y1. With 20 intervals and optimised later actions it gives '+fmt(end[1])+'.';
      case 'explain':return 'The larger absolute contribution comes from '+extreme[2]+', shifting the prediction by '+fmt(extreme[1])+' percentage points relative to the training mean.';
      case 'identify':case 'thermal':case 'iteration':
        return (v.includes('Residual')?'The largest absolute residual is '+fmt(Math.abs(extreme[1]))+' at '+fmt(extreme[0])+' min.':view.name+' spans '+fmt(low[1])+' to '+fmt(peak[1])+' °C'+(key==='thermal'?' per sample':'')+'.')+' Compare like quantities for the same batch.';
      case 'discrepancy':return 'The mean absolute held-out error is '+fmt(mean(p.map(row=>Math.abs(row[1]))))+' yield percentage points for this fit.';
      case 'soft': {
        const errors=views.find(other=>other.name==='Observed minus predicted').points.filter(row=>row[2].includes('held out'));
        return 'Across '+errors.length+' held-out observations, the mean absolute prediction error is '+fmt(mean(errors.map(row=>Math.abs(row[1]))))+' yield percentage points. The residual is observed minus predicted yield.';
      }
      case 'uncertain':return 'For the first held-out date ('+start[2]+'), the '+view.name+' fitted mean is '+fmt(start[1])+'% yield. These percentiles describe sensitivity to the training sample.';
      case 'effect':case 'support':return 'The highest '+v[1]+' among the eight observed groups is '+fmt(peak[1])+'%. That group contains '+peak[2]+'.';
      case 'projection':return 'The highlighted '+view.name+' period contributes '+p.length+' plotted records. Compare its spread with the other period on the same component axes.';
      case 'tep-trace':return 'The displayed '+view.name+' values span '+fmt(low[1])+' to '+fmt(peak[1])+'. Use the historic/current labels in the table to place the changes in the operating history.';
      case 'quality':case 'tower':case 'noise-tower':case 'density': {
        const mx=mean(p.map(row=>row[0])), my=mean(p.map(row=>row[1]));
        let xx=0,yy=0,xy=0;
        for(const [x,y] of p){xx+=(x-mx)**2;yy+=(y-my)**2;xy+=(x-mx)*(y-my);}
        const r=xy/Math.sqrt(xx*yy);
        return 'Across '+p.length+' paired records, the linear correlation is '+fmt(r)+'. A curved relationship can still have a small correlation.';
      }
      default:throw Error('Missing interpretation for '+key);
    }
  }

  function bar(label, value, max, cls='') {
    const row=html('div',undefined,'data-bar '+cls);
    const track=html('span',undefined,'track'),fill=html('i');
    fill.style.width=(100*value/(max||1))+'%';
    track.append(fill);row.append(html('span',label),track,html('b',fmt(value)));
    return row;
  }

  function schedule(plot, view) {
    // All jobs occupy the same vessel. The x positions are cumulative
    // completion times, while block widths show the time spent in the unit.
    const end=last(view.points)[1];
    const axis=html('div',undefined,'schedule');
    const colours={'Batch 1':'#086c69','Batch 12':'#a34a24','Batch 34':'#315575'};
    let start=0;
    for(const [name,finish] of view.points){
      const block=html('span');
      block.style.width=(100*(finish-start)/end)+'%';
      block.style.backgroundColor=colours[name];
      block.append(html('b',name),html('span',fmt(finish-start)+' min'));
      block.setAttribute('aria-label',es ? `${label(name)} de ${start} a ${finish} minutos` : label(name)+' · '+start+'–'+finish+' min');
      axis.append(block);
      start=finish;
    }
    const times=html('div',undefined,'schedule-times');
    for(const t of [0,...view.points.map(p=>p[1])]){
      const tick=html('span',fmt(t));
      tick.style.left=100*t/end+'%';
      times.append(tick);
    }
    plot.append(axis,times);
  }

  const units=name=>name.replace('Dryer Temp PV [degC]','Dryer temperature (°C)')
    .replace('Dryer Temp SP [degC]','Temperature setpoint (°C)').replace('Tank level [%]','Tank level (%)')
    .replace('1 sensor(s)','Temperature').replace('2 sensor(s)','Temperature and level');

  function drawSeries(plot, view, views, reference, key) {
    const {plot:chart, colors}=ArticlePlots;
    const all=views.filter(v=>v.x===view.x && v.y===view.y).flatMap(v=>v.points);
    if(reference)all.push(...reference.points);
    const domain=i=>{
      const values=all.map(p=>p[i]);
      return [Math.min(...values),Math.max(...values)];
    };
    const bands=[];
    const points=view.points;
    if(['align','temperature','tracking','tank','shape','events','thermal','iteration'].includes(key)){
      const phase=r=>key==='events'?r[2].split(' · ')[1]:r[2];
      const starts=points.filter((p,i)=>!i || phase(p)!==phase(points[i-1]));
      starts.forEach((p,i)=>{
        const title={Deagglomerate:'Break-up',Heat:'Heat',Cooldown:'Cool'}[phase(p)];
        bands.push([p[0],starts[i+1]?.[0]??last(points)[0],title]);
      });
    }else if(key==='soft'||key==='tep-trace'){
      const change=points.find(p=>p[2]?.endsWith(key==='soft'?'held out':'current'));
      if(change)bands.push([change[0],last(points)[0],key==='soft'?'Test':'Current']);
    }
    const band=key==='uncertain'?[views[0].points,views.at(-1).points]:null;
    const series=[view,reference].filter(Boolean).map((v,i)=>({
      ...v, name:units(v.name),color:colors[i],secondary:i===1,
      kind:v.kind==='scatter'?'dots':'line',
      step:v.y==='Chosen U1'||v.y?.startsWith('Chosen setpoint')||v.name==='Best response so far'
    }));
    const xDomain=domain(0);
    const aligned=view.x.startsWith('Phase coordinate')||view.x==='Aligned sample';
    const ticks=aligned?[0,31,62,92]:key==='explain'?[1,2]:undefined;
    chart(plot,{series,xDomain,yDomain:domain(1),bands,band,ticks,
      xLabel:units(view.x),yLabel:units(view.y),integerX:points.every(p=>Number.isInteger(p[0])),
      describe:([x,y,context],s)=>[s.name,fmt(x)+' → '+fmt(y),context].filter(Boolean).join(' · ')
    });
    if(bands.length===3&&reference)plot.append(html('p','Phase shading follows '+parts(view)[0]+'.','plot-note'));
    if(band)plot.append(html('p','Shading spans the 5th to 95th percentiles of the fitted mean.','plot-note'));
  }
  for(const figure of document.querySelectorAll('[data-explorer]')){
    const key=figure.dataset.explorer;
    const views=JSON.parse(figure.querySelector('script[type="application/json"]').textContent);
    const plot=figure.querySelector('.evidence-plot');
    const caption=figure.querySelector('.axis-caption');
    plot.classList.add('article-plot');
    const takeaway=figure.querySelector('.interpretation');
    const details=figure.querySelector('details');
    let table;
    function populateTable(){
      if(!details.open)return;
      const tr=html('tr');
      for(const col of table.headers)tr.append(html('th',col));
      details.querySelector('thead').replaceChildren(tr);
      const rows=table.rows.map(point=>{
        const row=html('tr');
        for(const value of point)row.append(html('td',fmt(value)));
        return row;
      });
      details.querySelector('tbody').replaceChildren(...rows);
    }
    function drawDesign(factor){
      caption.textContent=label('Mean model contribution (%)');
      const max=Math.max(...views.flatMap(v=>v.points.map(p=>p[1])));
      const comparisons=views.map(v=>{
        const value=v.points.find(p=>p[0]===factor)[1];
        const noise=v.points.find(p=>p[0]==='Random Normal')[1];
        const group=html('div',undefined,'paired-design');
        group.append(html('h3',v.name),bar(factor,value,max),bar('Random reference',noise,max,'reference-bar'));
        plot.append(group);
        return [v.name,value,noise];
      });
      const above=comparisons.filter(([,a,b])=>a>b).map(row=>row[0]);
      const name=factor.split(' ')[0];
      const result=above.length===3?'exceeds the random reference in all three designs.':
        above.length===0?'falls at or below the random reference in every design.':'exceeds the random reference in '+above.join(' and ')+'.';
      takeaway.textContent=window.SiteLanguage ? window.SiteLanguage.design(name,above) : es ? es.design(name,above) : name+' '+result+' '+(name==='X3'?'X3 is absent from the benchmark equation. Any importance it receives illustrates the credit a fitted model can assign to an inert factor.':'The benchmark response depends on '+name+'. Its measured importance depends on where the design samples that response.');
      table={headers:['Design',factor+' (%)','Random reference (%)'],rows:comparisons};
      details.querySelector('summary').textContent=label('Compare exact contributions');
    }
    function draw(){
      const settings=[...figure.querySelectorAll('fieldset input:checked')].map(input=>input.value);
      plot.replaceChildren();
      if(key==='design'){
        drawDesign(settings[0]);
      }else{
        const view=views.find(v=>v.name===settings.join(' · '));
        const reference=companion(key,view,views);
        caption.textContent=es ? label(view.y)+' según '+label(view.x) : window.SiteLanguage ? label(view.y)+' / '+label(view.x) : view.y+' by '+view.x;
        if(key==='schedule'){
          caption.textContent=label('Dryer occupancy and completion times (min)');
          schedule(plot,view);
        }else if(view.kind==='bar'){
          const max=Math.max(...views.filter(v=>v.y===view.y).flatMap(v=>v.points.map(p=>p[1])));
          for(const [name,y] of view.points)plot.append(bar(name,y,max,/noise|random/i.test(name)?'reference-bar':''));
        }else{
          drawSeries(plot,view,views,reference,key);
          caption.textContent='';
        }
        takeaway.textContent=label(interpretation(key,view,views,window.SiteLanguage ? sourceValue : fmt));
        const headers=[view.x,view.y];
        if(view.points[0].length>2)headers.push('Record context');
        table={headers,rows:view.points};
        details.querySelector('summary').textContent=es ? `Datos de ${label(view.name)} (${view.points.length} registros)` : window.SiteLanguage ? label(view.name)+' · '+view.points.length+' '+label('records') : 'Data for '+view.name+' ('+view.points.length+' records)';
      }
      populateTable();
    }
    details.addEventListener('toggle',populateTable);
    figure.querySelector('.scenario-controls').addEventListener('change',draw);
    figure.querySelector('.data-controls').hidden=false;
    let width=plot.clientWidth;
    draw();
    new ResizeObserver(() => {
      if(plot.clientWidth===width)return;
      width=plot.clientWidth;
      draw();
    }).observe(plot);
  }
})();
