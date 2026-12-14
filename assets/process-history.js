// Both time plots share a date cursor. Batch selection links the final assay
// to one charge and a complete set of phase histories.
(() => {
  const es = document.documentElement.lang === 'es';
  const tr = window.SiteLanguage?.label ?? (text => text);
  const locale = window.SiteLanguage ? document.documentElement.lang : es ? 'es-ES' : 'en-GB';
  const fixed = n => /^(fr|it|pt|es|de)/.test(locale) ? n.toFixed(2).replace('.', ',') : n.toFixed(2);
  const batchName = es ? 'Lote ' : tr('Batch')+' ';
  const {vector} = ArticlePlots;
  const panel = document.querySelector('.pathfinder');
  const amber = '#ffb16d', mint = '#76e3d3';
  const lowX = 32, highX = 324, top = 10, bottom = 97;
  const scale = (lo,hi,a,b) => x => a + (x-lo)*(b-a)/(hi-lo);
  const number = x => +x.toFixed(2);
  const linear = n => Array.from({length:n},(_,i)=>i);
  const read = node => JSON.parse(node.querySelector('.history').textContent);

  function axes(node, label, domain, ticks, xticks, bands=false, height=bottom) {
    const svg = vector('svg',{viewBox:'0 0 334 '+(height+25),role:'img','aria-label':label});
    const x = scale(...domain,lowX,highX), y = scale(ticks[0],ticks.at(-1),height,top);
    if(bands) {
      ['#134147','#43382f','#183d53'].forEach((fill,i)=>{
        svg.append(vector('rect',{x:x(i),y:top,width:x(1)-lowX,height:bottom-top,fill}));
      });
    }
    for(const v of ticks){
      svg.append(vector('path',{d:'M'+lowX+' '+y(v)+'H'+highX,stroke:'#365463'}),
        vector('text',{x:lowX-5,y:y(v)+4,'text-anchor':'end'},number(v).toLocaleString(locale,{useGrouping:false})));
    }
    for(const [v,caption] of xticks){
      const anchor=v===domain[0]?'start':v===domain[1]?'end':'middle';
      svg.append(vector('text',{x:x(v),y:height+18,'text-anchor':anchor},caption));
    }
    node.replaceChildren(svg);
    return {svg,x,y,height};
  }

  function trace(chart, points, colour, {dots=false, dashed=false, maxGap=Infinity}={}) {
    const {svg,x,y}=chart;
    let d='';
    points.forEach(([a,b],i)=>{
      const px=number(x(a)), py=number(y(b));
      d+=(i && a-points[i-1][0]<=maxGap?'L':'M')+px+' '+py;
      if(dots)svg.append(vector('circle',{cx:px,cy:py,r:dots,fill:colour}));
    });
    svg.append(vector('path',{d,stroke:colour,fill:'none','stroke-width':dots?1.45:2.4,
      'stroke-linejoin':'round','stroke-dasharray':dashed?'5 3':'none',opacity:dots ? .86 : 1}));
  }

  function cursor(chart, xs, values, colour) {
    const {svg,x,y}=chart;
    const guide=vector('line',{y1:top,y2:chart.height,stroke:'#e6f4f4','stroke-dasharray':'3 3'});
    const mark=vector('circle',{r:4.7,fill:colour,stroke:'#0b2330','stroke-width':1.8});
    svg.append(guide,mark);
    return (i,description)=>{
      guide.setAttribute('x1',x(xs[i]));guide.setAttribute('x2',x(xs[i]));
      mark.setAttribute('cx',x(xs[i]));mark.setAttribute('cy',y(values[i]));
      svg.setAttribute('aria-valuenow',i+1);
      svg.setAttribute('aria-valuetext',description);
    };
  }

  function inspect(chart, xs, getIndex, choose, hover=false) {
    const {svg,x}=chart;
    for(const [key,value] of Object.entries({role:'slider',tabindex:'0','aria-valuemin':1,'aria-valuemax':xs.length})){
      svg.setAttribute(key,value);
    }
    function point(event){
      const px=new DOMPoint(event.clientX,event.clientY).matrixTransform(svg.getScreenCTM().inverse()).x;
      let nearest=0;
      xs.forEach((v,i)=>{if(Math.abs(x(v)-px)<Math.abs(x(xs[nearest])-px))nearest=i;});
      choose(nearest);
    }
    svg.addEventListener('pointerdown',point);
    svg.addEventListener('pointermove',e=>{if(e.buttons || (hover && e.pointerType==='mouse'))point(e);});
    svg.addEventListener('keydown',event=>{
      const i=getIndex();
      const next={ArrowLeft:i-1,ArrowRight:i+1,ArrowDown:i-1,ArrowUp:i+1,Home:0,End:xs.length-1}[event.key];
      if(next===undefined)return;
      event.preventDefault();
      choose(Math.max(0,Math.min(xs.length-1,next)));
    });
  }

  function continuous(container) {
    const one = q => container.querySelector(q);
    const {dates,tags,target}=read(container);
    const days=dates.map(d=>Date.parse(d)/86400000);
    const domain=[days[0],days.at(-1)];
    const timeTicks=[[days[0],'Aug 2016'],[Date.parse('2017-11-01')/86400000,'Nov 2017'],[days.at(-1),'Feb 2019']];
    const select=one('select'), sensor=one('[data-value=sensor]'), value=one('[data-value=yield]');
    const time=one('time'), correlation=one('[data-correlation]');
    const format=new Intl.DateTimeFormat(locale,{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
    let current=105, tag, markSensor;
    const chart=axes(one('[data-trend=yield]'),'Inspect constructed yield by date',domain,[65,68,71,74],timeTicks);
    function history(chart,values,colour){
      trace(chart,days.map((x,i)=>[x,values[i]]),colour,{dots:1.55,maxGap:30});
      inspect(chart,days,()=>current,selectDate,true);
      return cursor(chart,days,values,colour);
    }
    const markYield=history(chart,target,amber);
    function selectDate(i){
      current=i;
      value.textContent=fixed(target[i])+'%';
      sensor.textContent=fixed(tag.values[i])+' '+tag.unit;
      time.dateTime=dates[i];
      time.textContent=format.format(new Date(dates[i]));
      const description=time.textContent+(es?', rendimiento ':', '+tr('yield')+' ')+value.textContent+', '+select.value+' '+sensor.textContent;
      markYield(i,description);
      markSensor(i,description);
    }
    function selectTag(){
      tag=tags[select.value];
      const lo=Math.min(...tag.values),hi=Math.max(...tag.values);
      const step=[.5,1,2,5,10,20,25,50,100,150,200].find(n=>(Math.ceil(hi/n)-Math.floor(lo/n))<=4);
      const start=Math.floor(lo/step), end=Math.ceil(hi/step);
      const ticks=linear(end-start+1).map(i=>(start+i)*step);
      const graph=axes(one('[data-trend=sensor]'),(es?'Examinar '+select.value+' por fecha':tr('Inspect')+' '+select.value+' '+tr('by date')),domain,ticks,timeTicks);
      markSensor=history(graph,tag.values,mint);
      correlation.textContent=(es?'r de Pearson = ':'Pearson r = ')+fixed(tag.r).replace('-','−');
      one('[data-rank]').textContent=es
        ? `${select.value} · Puesto ${tag.rank} de 23 · Importancia del ${fixed(tag.importance)} %`
        : window.SiteLanguage ? select.value+' · '+tr('Rank')+' '+tag.rank+'/23 · '+tr('importance')+' '+fixed(tag.importance)+'%'
        : select.value+'  ·  Rank '+tag.rank+' of 23  ·  '+fixed(tag.importance)+'% importance';
      container.querySelectorAll('[data-tag]').forEach(g=>g.classList.toggle('active',g.dataset.tag===select.value));
      selectDate(current);
    }
    select.addEventListener('change',selectTag);
    one('.instrumented').addEventListener('click',event=>{
      const probe=event.target.closest('[data-tag]');
      if(probe){select.value=probe.dataset.tag;selectTag();}
    });
    selectTag();
    // Replay the archive without moving a selection made by the reader.
    for(const output of [sensor,value])output.setAttribute('aria-live','off');
    const reduce=matchMedia('(prefers-reduced-motion: reduce)');
    const plots=one('.history-grid');
    setInterval(()=>{
      if(!reduce.matches && !container.hidden && !document.hidden && !panel.classList.contains('offscreen')
          && !plots.matches(':focus-within, :hover')){
        selectDate((current+1)%dates.length);
      }
    },1000);
  }

  // Match the chapter's 31-point interpolation within each recorded phase.
  function temperatures(run,aligned){
    if(!aligned)return run.phases.flat();
    return run.phases.flatMap((points,k)=>{
      let j=1;
      return linear(31).map(i=>{
        const t=points[0][0]+i*(points.at(-1)[0]-points[0][0])/30;
        while(points[j][0]<t && j<points.length-1)j++;
        const [a,u]=points[j-1], [b,v]=points[j];
        return [k+i/30,u+(v-u)*(t-a)/(b-a)];
      });
    });
  }

  function batch(container){
    const one=q=>container.querySelector(q);
    const {runs}=read(container);
    const ids=runs.map(r=>r.id), solvent=runs.map(r=>r.solvent);
    const select=one('select'), scales=container.querySelectorAll('.scale button');
    const chart=axes(one('[data-trend=solvent]'),'Choose a batch by final solvent assay',
      [ids[0],ids.at(-1)],[4,4.5,5,5.5,6],[[1,'Batch 1'],[36,'36'],[71,'71']]);
    trace(chart,ids.map((x,i)=>[x,solvent[i]]),amber,{dots:2.55});
    const mark=cursor(chart,ids,solvent,amber);
    const charges=runs.map(r=>r.charge);
    const mass=axes(one('[data-trend=charge]'),'Choose a batch by initial cake charge in kilograms',
      [ids[0],ids.at(-1)],[4000,6000,8000],[[1,'Batch 1'],[36,'36'],[71,'71']],false,67);
    trace(mass,ids.map((x,i)=>[x,charges[i]]),mint,{dots:1.75});
    const markMass=cursor(mass,ids,charges,mint);
    let aligned=true;
    function draw(){
      const i=Number(select.value), run=runs[i], reference=runs[i===0?11:0];
      one('[data-value=solvent]').textContent=fixed(run.solvent)+'%';
      one('[data-charge]').textContent=run.charge.toLocaleString(locale);
      one('[data-duration]').textContent=run.minutes+' min';
      mark(i,batchName+run.id+(es?', disolvente final ':', '+tr('final solvent')+' ')+run.solvent+'%');
      markMass(i,batchName+run.id+(es?', carga de torta húmeda ':', '+tr('wet cake charge')+' ')+run.charge+' kg');
      const end=Math.ceil(Math.max(run.minutes,reference.minutes)/10)*10;
      const ticks=aligned?[[.5,'Break-up'],[1.5,'Heating'],[2.5,'Cooling']]:[[0,'0 min'],[end/2,end/2],[end,end+' min']];
      const plot=axes(one('[data-trend=dryer]'),es
        ? `Temperatura del secador para los lotes ${reference.id} y ${run.id} ${aligned?'por fases alineadas':'en minutos'}`
        : tr('Dryer temperature for batches')+' '+reference.id+' '+tr('and')+' '+run.id+' '+
        (tr(aligned?'by aligned phase':'in elapsed minutes')),[0,aligned?3:end],[0,30,60,90],ticks,aligned);
      trace(plot,temperatures(reference,aligned),'#c4d6ff',{dashed:true});
      trace(plot,temperatures(run,aligned),mint);
      one('.reference').textContent=batchName+reference.id+' · '+fixed(reference.solvent)+'%';
      one('.chosen').textContent=batchName+run.id+' · '+fixed(run.solvent)+'%';
    }
    for(const plot of [chart,mass])inspect(plot,ids,()=>Number(select.value),i=>{select.value=i;draw();});
    select.addEventListener('change',draw);
    scales.forEach((button,k)=>button.addEventListener('click',()=>{
      aligned=k===1;
      scales.forEach((b,j)=>b.setAttribute('aria-pressed',j===k));
      draw();
    }));
    draw();
  }
  continuous(panel.querySelector('[data-topic-panel=review]'));
  batch(panel.querySelector('[data-topic-panel=batch]'));
})();
