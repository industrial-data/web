// Document-native charts. Geometry is measured in CSS pixels so labels keep their
// reading size when an article reflows or a homepage topic becomes visible.
const ArticlePlots = (() => {
  const colors = ['#315d42','#a65028','#366d86','#80648a'];
  const format = new Intl.NumberFormat('en', {maximumSignificantDigits:4});
  const fmt = n => typeof n === 'number' ? format.format(n) : n;
  function element(tag, value, cls) {
    const node = document.createElement(tag);
    if (value !== undefined) node.textContent = value;
    if (cls) node.className = cls;
    return node;
  }
  function vector(tag, attrs, value) {
    const node = document.createElementNS('http://www.w3.org/2000/svg',tag);
    for (const [k,v] of Object.entries(attrs)) node.setAttribute(k,v);
    if (value !== undefined) node.textContent = value;
    return node;
  }
  function legend(parent, entries) {
    const list = element('ul',undefined,'plot-key');
    for (const [name,color] of entries) {
      const item = element('li',name);
      item.style.setProperty('--swatch',color);
      list.append(item);
    }
    parent.append(list);
  }
  function bars(parent, series, unit, {limit,reference}={}) {
    parent.append(element('p',unit,'plot-unit'));
    const max = limit || Math.max(...series.flatMap(s=>s.points.map(p=>p[1]))) || 1;
    const table = element('div',undefined,'article-bars');
    table.style.setProperty('--bar-series',series.length);
    for (const [k, label] of series[0].points.map(row=>row[0]).entries()) {
      const row = element('div',undefined,'article-bar-row');
      row.append(element('span',label,'bar-name'));
      for (const [i,s] of series.entries()) {
        const val = s.points[k][1];
        const meter = element('div',undefined,'bar-meter');
        const fill = element('i');
        fill.style.width = 100*val/max+'%';
        fill.style.backgroundColor = s.color || (series.length===1 && /noise|random/i.test(label) ? colors[1] : colors[i]);
        meter.append(fill);
        if (reference !== undefined) {
          const cutoff = element('b');
          cutoff.style.left = 100*reference/max+'%';
          meter.append(cutoff);
        }
        const value = element('span',fmt(val),'bar-number');
        value.setAttribute('aria-label',s.name+' · '+label+' · '+fmt(val));
        row.append(meter,value);
      }
      table.append(row);
    }
    parent.append(table);
    if(series.length>1) legend(parent,series.map((s,i)=>[s.name,s.color || colors[i]]));
    if(reference !== undefined) parent.append(element('p','Vertical mark = noise contribution · '+fmt(reference)+'%','plot-note'));
  }
  function extent(values) {
    let a=Math.min(...values), b=Math.max(...values);
    if(a===b){a-=.5;b+=.5;}
    return [a,b];
  }
  function plot(parent, spec) {
    const {series, xLabel, yLabel} = spec;
    const W = Math.max(160,Math.floor(parent.getBoundingClientRect().width));
    const L = W<400 ? 41 : 54, R=16, T=13, B=28;
    const H = spec.plotRatio ? Math.round((W-L-R)/spec.plotRatio)+T+B : W>500 ? 224 : 195;
    const points=series.flatMap(s=>s.points);
    const [xmin,xmax]=spec.xDomain || extent(points.map(p=>p[0]));
    const [ymin,ymax]=spec.yDomain || extent(points.map(p=>p[1]));
    const x=v=>L+(W-L-R)*(v-xmin)/(xmax-xmin);
    const y=v=>H-B-(H-B-T)*(v-ymin)/(ymax-ymin);
    const svg=vector('svg',{viewBox:'0 0 '+W+' '+H,width:'100%',height:H,role:'img',tabindex:'0','aria-label':yLabel+' by '+xLabel+'. Select a plotted value, or use the left and right arrow keys.'});
    parent.append(element('p',yLabel,'plot-unit'),svg);
    const date=v=>new Date(v).toISOString().slice(0,10);
    const formatX=spec.date ? date : fmt;
    const stepEstimate=(ymax-ymin)/4;
    const power=10**Math.floor(Math.log10(stepEstimate));
    const step=[1,2,2.5,5,10].find(v=>v*power>=stepEstimate)*power;
    const yTicks=spec.yTicks || Array.from({length:Math.floor(ymax/step)-Math.ceil(ymin/step)+1},(_,i)=>(i+Math.ceil(ymin/step))*step);
    for(const n of yTicks){
      svg.append(vector('line',{x1:L,x2:W-R,y1:y(n),y2:y(n),class:'p-grid'}),vector('text',{x:L-6,y:y(n)+4,'text-anchor':'end'},fmt(n)));
    }
    const ticks=spec.ticks || [xmin,(xmin+xmax)/2,xmax];
    ticks.forEach((v,i)=>svg.append(vector('text',{x:x(v),y:H-6,'text-anchor':i===0?'start':i===ticks.length-1?'end':'middle'},formatX(v))));
    if(spec.lines) for(const [x1,y1,x2,y2] of spec.lines){
      svg.append(vector('line',{x1:x(x1),y1:y(y1),x2:x(x2),y2:y(y2),class:'p-rule'}));
    }
    const hits=[];
    for (const [i,s] of series.entries()) {
      const color=s.color || colors[i%colors.length];
      if (!s.kind || s.kind==='line') {
        let path='';
        s.points.forEach(([a,b],j)=>{
          const gap=spec.date && j>0 && a-s.points[j-1][0]>30*86400000;
          path+=(j && !gap?'L':'M')+x(a).toFixed(2)+' '+y(b).toFixed(2);
        });
        svg.append(vector('path',{d:path,stroke:color,fill:'none','stroke-width':2.3}));
      }
      for(const row of s.points){
        const [a,b]=row, px=x(a),py=y(b), fill=s.paint ? s.paint(row) : color;
        if(s.kind==='dots') svg.append(vector('circle',{cx:px,cy:py,r:s.radius || 3.2,fill,opacity:.83}));
        if(s.kind==='bins') {
          const half=(x(a+s.binWidth)-px)/2;
          svg.append(vector('rect',{x:px-half+.5,y:py,width:Math.max(.5,2*half-1),height:Math.max(0,y(0)-py),fill}));
        }
        if(s.kind==='hex') {
          const coords=Array.from({length:6},(_,j)=>{
            const a=(30+j*60)*Math.PI/180;
            return (px+s.rx*(W-L-R)*Math.cos(a))+','+(py+s.ry*(H-T-B)*Math.sin(a));
          });
          svg.append(vector('polygon',{points:coords.join(' '),fill,stroke:'var(--paper)','stroke-width':.8}));
        }
        if(s.kind==='site'){
          svg.append(vector('circle',{cx:px,cy:py,r:8+row[2]*1.3,fill,stroke:'var(--paper)'}),vector('text',{x:px,y:py+4,'text-anchor':'middle',class:'site-value'},row[2]));
        }
        hits.push({px,py,row,s});
      }
    }
    const marker=vector('circle',{r:5.7,fill:'none',stroke:'#182c22','stroke-width':2.1,'pointer-events':'none'});
    svg.append(marker);
    parent.append(element('p',xLabel,'plot-x'));
    if(series.length>1) legend(parent,series.map((s,i)=>[s.name,s.color || colors[i%colors.length]]));
    const readout=element('output',undefined,'plot-readout');
    readout.setAttribute('aria-live','off');
    parent.append(readout,element('p','Select a mark to read its values.','plot-instruction'));
    const initial=spec.selected ?? 0;
    let selected=initial;
    function inspect(index){
      selected=index;
      const {px,py,row,s}=hits[index];
      marker.setAttribute('cx',px);marker.setAttribute('cy',py);
      readout.textContent=spec.describe ? spec.describe(row,s) :
        [s.name, xLabel+' '+formatX(row[0]),yLabel+' '+fmt(row[1]),row[2]].filter(v=>v!==undefined && v!=='').join(' · ');
    }
    inspect(initial);
    svg.addEventListener('pointerdown',e=>{
      const r=svg.getBoundingClientRect(), a=(e.clientX-r.left)*W/r.width, b=(e.clientY-r.top)*H/r.height;
      let best=0,dist=Infinity;
      hits.forEach(({px,py},i)=>{const d=(px-a)**2+(py-b)**2;if(d<dist){dist=d;best=i;}});
      inspect(best);
    });
    svg.addEventListener('keydown',e=>{
      if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;
      e.preventDefault();
      readout.setAttribute('aria-live','polite');
      const to=e.key==='Home'?0:e.key==='End'?hits.length-1:selected+(e.key==='ArrowRight'?1:-1);
      inspect(Math.max(0,Math.min(hits.length-1,to)));
    });
  }
  function table(parent, headers, rows) {
    const t=element('table',undefined,'article-table'),head=t.createTHead().insertRow();
    headers.forEach(v=>{const th=element('th',v);th.scope='col';head.append(th);});
    const body=t.createTBody();
    for(const row of rows){const tr=body.insertRow();row.forEach(v=>tr.insertCell().textContent=v);}
    parent.append(t);
  }
  return {element,vector,plot,bars,legend,table,colors,fmt};
})();
