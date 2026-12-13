const fs=require('fs'),{createCanvas,ImageData}=require('@napi-rs/canvas'),{spawn}=require('child_process'),{once}=require('events')
const spanish=process.env.FILM_LANG==='es'
const labels=spanish?require('./labels.json'):null
if(spanish)require('../fonts.cjs')
const px=require.main===module?1:.5
const W=1080,H=1920,F=24,cv=createCanvas(W*px,H*px),c=cv.getContext('2d'),cut=process.argv[2]==='frames'
const edl=require('./cuts.json'),cues=require('./cues.json'),data=require('../graph/res.json'),fit=require('../graph/fit.json'),series=require('../graph/series.json'),r0=require('../graph/rank0.json'),r1=require('../graph/rank1.json')
const {round,floor,max,min,abs,cos,sin,PI,pow,exp,log,sqrt}=Math,sat=x=>min(1,max(0,x)),mix=(x,y,p)=>x+(y-x)*p,e=t=>sat(t)**2*(3-2*sat(t)),out=x=>1-(1-sat(x))**3,frac=x=>x-floor(x),rand=i=>frac(35719.217*sin(i*31.7+48.19))
const white='#fbfaf3',gray='#bad3df',amber='#ffba69',ice='#70f3ec',red='#ff8863',slate='#6d9fac',bg0='#020912',cx=503
const save=()=>c.save(),back=()=>c.restore()
let t=0,k=0
function fade(p,fn){if(p<=.001)return;save();c.globalAlpha*=sat(p);fn();back()}
function type(s,x,y,size,fill=white,al='left',font='Inter',b=true,tracking=0,mw=874){
 if(spanish){
   s=labels[s]??String(s).replace(/^VapourPressure$/,'P. vapor').replace(/^PressureC/,'PresiónC').replace(/^FlowC/,'CaudalC')
   if(/^[+−-]?\d/.test(s))s=s.replace(/(\d)\.(\d)/g,'$1,$2').replace(/(\d)%/g,'$1 %')
   font=font==='DM Mono'?'Mono':b?'Fuerte':'Normal'
   if(s==='Rendimiento')mw=310
   if(s==='Cambio de')mw=215
 }
 c.font=(b?'bold ':'')+size+'px "'+font+'"';c.textAlign=al;c.textBaseline='middle'
 c.letterSpacing=tracking+'px';c.fillStyle=fill;c.fillText(s,x,y,mw)}
const mono=(s,x,y,sz=32,col=gray,al='left',space=1,mw=840)=>type(s,x,y,sz,col,al,'DM Mono',false,space,mw)
const cap=(s,x,y,sz=31,col=white,al='left',space=3,mw=835)=>type(s,x,y,sz,col,al,'Inter',true,space,mw)
const disp=(s,x,y,sz=79,col=white,al='left',mw=846)=>type(s,x,y,sz,col,al,'Space Grotesk',true,-1.7,mw)
const big=(s,x,y,sz=154,col=white,al='left',mw=860)=>type(s,x,y,sz,col,al,'Barlow Condensed',true,0,mw)
function rect(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function dot(x,y,r,col,stroke=0){if(r<.01)return;c.beginPath();c.arc(x,y,r,0,PI*2);if(stroke){c.lineWidth=stroke;c.strokeStyle=col;c.stroke()}else{c.fillStyle=col;c.fill()}}
function path(a,col,w=2){if(a.length<2)return;c.beginPath();c.moveTo(...a[0]);for(let i=1;i<a.length;i++)c.lineTo(...a[i]);c.lineWidth=w;c.strokeStyle=col;c.lineCap='round';c.lineJoin='round';c.stroke()}
function line(x,y,x1,y1,col,w=2){path([[x,y],[x1,y1]],col,w)}
function glow(x,y,r,col,opacity=.4,squash=1){if(opacity<=0)return;save();c.translate(x,y);c.scale(1,squash);c.globalAlpha*=sat(opacity);let g=c.createRadialGradient(0,0,0,0,0,r);g.addColorStop(0,col);g.addColorStop(.33,col+'70');g.addColorStop(1,col+'00');rect(-r,-r,r*2,r*2,g);back()}
function point(x,y,col,r=6){glow(x,y,r*6,col,.65);dot(x,y,r+3,'#051719');dot(x,y,r,col);dot(x,y,r*.54,white)}
function ramp(y,ey,col1,col2){let g=c.createLinearGradient(0,y,0,ey);g.addColorStop(0,col1);g.addColorStop(1,col2);rect(0,0,W,H,g)}
function zone(x,y,w,h,fn){if(w<=0||h<=0)return;save();c.beginPath();c.rect(x,y,w,h);c.clip();fn();back()}
const ease=(x,L,d=.22)=>e(x/d)*e((L-x)/d)
function stage(op=.894){rect(0,0,W,H,'rgba(1,12,22,'+op+')');glow(cx,710,715,'#035568',.25,1.26)
 for(let i=0;i<78;i++)dot(frac(rand(i)+t*(.004+.007*rand(i+624)))*W,frac(rand(i+31)-.012*t)*H,rand(i+812)*2.1+.6,'#a2cfda55')}
function head(sm,txt,cl=ice){
 rect(88,261,53,6,cl);cap(sm,164,261,30,cl,'left',3.65,754)
 disp(txt,82,373,80,white,'left',850)
 line(86,458,938,458,'#a7d6e65c',2)
}
function top(tag,bigtext,subtitle,co=amber){
 ramp(134,869,'#010710f1','#01081500')
 cap(tag,83,261,32,co);big(bigtext,78,402,145);if(subtitle)mono(subtitle,86,541,38,white)
}
function hook(x){
 ramp(165,789,'#020711e9','#01081100')
 cap('DISTILLATION   /   UNIT 07',86,234,32,amber)
 big('YIELD DOWN',77,359,146)
 big('3 POINTS',74,529,187,red)
 let q=[[86,676],[263,676],[356,680],[386,671],[499,678],[586,831],[636,826],[693,837],[923,837]]
 let p=out(x/1.53)*8,i=floor(p)
 let v=q.slice(0,i+1);if(i<8)v.push([mix(q[i][0],q[i+1][0],frac(p)),mix(q[i][1],q[i+1][1],frac(p))])
 path(v,'#0c161b99',14);path(v,red,6);point(...v.at(-1),red,10)
}
function tags(x){
 stage(.67);head('PLANT HISTORIAN','23 sensors')
 for(let [i,[name,tag]] of Object.entries(series.tags).entries()){
 let y=512+i*29,a=tag.values,q=floor(x*14),s=a.slice(q,q+92),lo=min(...s),hi=max(...s)
 let p=out((x-.027*i)/.65)
 mono(name,91,y,22,white)
 let vs=s.map((v,j)=>[367+6.04*j,y-(v-lo)/(hi-lo+.0000001)*23+12])
 line(359,y,924,y,'#b3d5eb1c')
 path(vs.slice(0,round(p*92)),i%6==0?amber:ice,1.86)
 }
}
function regression(x){
 stage(.95);let b=e((x-2.27)/1.53)
 head('LINEAR REGRESSION',x<2.11?'One straight line':'The missed peak')
 const X=v=>181+(v-200)*1.792,Y=v=>1094-(v-65.4)*64.1
 mono('YIELD',92,526,27,ice);mono('FLOW  /  std m³/h',898,1193,28,gray,'right',1)
 for(let j=66;j<=73;j+=2){mono(j+'%',153,Y(j),27,gray,'right');line(176,Y(j),907,Y(j),'#acdaed41',1.8)}
 for(let j=200;j<=600;j+=100){mono(String(j),X(j),1132,26,gray,'center');line(X(j),Y(65.5),X(j),Y(73.65),'#acd7ed22',1.45)}
 fit.samples.forEach(([a,y],i)=>{let p=out((x-rand(i)*.45)/.63);dot(X(a),Y(y)+18*(1-p),p*5.8,'#c2e9edf0')})
 const stroke=(j,p,co,w)=>{let v=fit.grid.map((a,i)=>[X(a),Y(fit.curves[j][i])]).slice(0,1+floor((fit.grid.length-1)*p));path(v,co,w);if(p>.001&&p<1)point(...v.at(-1),co,9)}
 fade(1-b*.45,()=>stroke(0,out((x-.19)/1.36),amber,6))
 stroke(2,b,ice,7.6)
 fade(b,()=>{point(X(426),Y(70.8),ice,10);path([[X(426),Y(70.8)-20],[679,597],[751,597]],ice,3);mono('PEAK',766,595,31,ice)})
}
function forest(x){
 stage(.916);head('MACHINE LEARNING','Random forest')
 let z=e((x-1.11)/1.36)
 zone(12,462,1042,650,()=>{
 for(let j=4;j>=0;j--)for(let h=-2;h<=2;h++){
 let idx=(j+2)*13+h,core=j==0&&h==0,alpha=core?1:e((x-.94-.19*j-.15*abs(h))/.74)
 if(alpha<.001)continue
 let a=h*397*z,d=j*257*z,s=1-z*.565,tw=.255*sin(.7*x+idx)
 let proj=(px,py)=>{let v=(a+px*s*cos(tw)),q=px*s*sin(tw)+d,w=1100/(1100+q);return[cx+v*w-21*sin(.72*x)*q/193,764+z*131+py*w*s-q*.255,w]}
 fade(alpha*(core?1:.73-j*.068),()=>{
 let ns=[[0,-205,368,0,1]],co=core?amber:ice
 for(let [u,v,w,level,bright] of ns){
 let p=out((x-level*.17)/.44);if(p<=0)continue
 let [a,b,scale]=proj(u,v)
 if(level<3)for(let f of [-1,1]){
 let m=u+f*w/2,n=v+142,[i,y]=proj(m,n),live=bright&&f===(rand(idx+level*5)>.5?1:-1)
 let t=out((x-level*.17-.08)/.55)
 line(a,b,mix(a,i,t),mix(b,y,t),live?white:co,live?4:2.4)
 if(live){let r=frac(x*1.1);dot(mix(a,i,r),mix(b,y,r),scale*5,white)}
 ns.push([m,n,w*.49,level+1,live])
 }
 let r=scale*s*(level?12:18)*p
 if(core)glow(a,b,4*r,co,.46);dot(a,b,r+3,'#061823');dot(a,b,r,bright?white:co)
 }
 })
 }
 })
 fade(e((x-1.31)/.5),()=>{disp('400 decision trees',cx,1150,62,amber,'center')})
}
function rank(x,withNoise){
 stage(.94)
 let chosen=withNoise?r1:r0,q=withNoise?e((x-1.61)/.64):0
 head('SENSOR IMPORTANCE',withNoise?(x>1.91?'Two clear leaders':'Beat the noise'):'Where do we stop?',withNoise?ice:amber)
 if(!withNoise){
 for(let [i,[name,v]] of chosen.entries()){
 let y=502+i*30,w=460*(v/25.18)*out((x-.02*i)/.86)
 mono(name,92,y,23,gray);rect(358,y-7,w,14,ice);if(w>12)mono(v.toFixed(1),375+w,y,21,white)
 }}
 else{
 const X=v=>348+v*18.6
 for(let [i,[name,v]] of chosen.slice(0,11).entries()){
 let y=534+i*59,w=v*18.6*out((x-.026*i)/.77),co=i==10?red:i<2?amber:ice,p=i>1&&i<10?1-.56*q:1
 fade(p,()=>{
 let label=i==0?'Temperature':i==1?'Flow':i==10?'Noise':name
 type(label,86,y,i<2||i==10?34:29,i<2||i==10?co:gray,'left','Inter',i<2||i==10,0,243)
 rect(348,y-11,w,22,co);if(w>=3)mono(v.toFixed(i==10?2:1)+'%',360+w,y,25,co,'left',0)
 })
 }
 fade(e((x-.65)/.49),()=>{
 c.setLineDash([6,7]);line(X(2.12),484,X(2.12),1154,red,2.4);c.setLineDash([]);point(X(2.12),1124,red,6)
 mono('SYNTHETIC NOISE',X(2.12)+29,1192,27,red,'left',2)})
 }
}
function synthetic(x){
 stage(.92);head('SIGNAL  24','A fake sensor',amber)
 mono('RANDOM NUMBERS',97,593,30,amber)
 let n=series.noise,pts=n.slice(0,99).map((v,i)=>[98+8.29*i,843-86*v]),p=out(x/1.83)
 line(95,843,919,843,'#a2cadf73',2)
 let v=pts.slice(0,max(1,round(99*p)));path(v,amber,3.8);point(...v.at(-1),amber,9)
 for(let i=0;i<5;i++){let q=n[i+floor(x*13)];mono((q>=0?'+':'')+q.toFixed(2),90+172*i,1133,33,gray)}
}
function scene(fx,x,L){
 switch(fx){
 case'hook':hook(x);break
 case'call':fade(ease(x,L,.16),()=>{ramp(110,736,'#020a11be','#02091100');cap('EAST QUAY   /   NIGHT SHIFT',83,277,28,ice);mono('23:48',86,356,57,white)});break
 case'lab':fade(ease(x,L,.18),()=>{ramp(179,745,'#02121cfe','#01091300');cap('LAB CONFIRMED',86,355,36,amber)});break
 case'deadline':fade(ease(x,L,.23),()=>{
 ramp(191,1154,'#010a12f8','#02091911')
 cap('FRIDAY DEADLINE',86,291,36,amber)
 big('70%',78,526,275);mono('BREAK-EVEN YIELD',88,750,39,white,'left',3)
 fade(e((x-1.95)/.4),()=>{rect(88,879,786,5,red);big('OR SHUTDOWN',84,1005,115,red)})
 });break
 case'card':break
 case'tags':fade(ease(x,L,.15),()=>tags(x));break
 case'reg':fade(ease(x,L,.14),()=>regression(x));break
 case'forest':fade(ease(x,L,.19),()=>forest(x));break
 case'rank':case'rank2':fade(ease(x,L,.16),()=>rank(x,fx=='rank2'));break
 case'clock':fade(ease(x,L,.15),()=>{ramp(90,663,'#07111ce8','#07111c00');mono('02:00',86,332,68,amber)});break
 case'noise':fade(ease(x,L,.16),()=>synthetic(x));break
 default:finish(fx,x,L)
 }
}
function caption(){
 let cue=cues.find(([s,u])=>t>=s&&t<u)
 if(!cue)return
 let [a,b,n,lines]=cue
 let who=({E:'ELENA',M:'RUTH',T:'TOM'})[n],co=({E:ice,T:amber,M:'#ffc5ab'})[n]
 let easeY=6*(1-out((t-a)/.145)),loc=1280+easeY
 let alt=(t<5.64&&n=='E'||t<5.64&&n=='T')?'   /   RADIO':n=='M'&&t<10?'   /   PLANT MANAGER':''
 save()
 c.shadowColor='#000916ce';c.shadowBlur=6;c.shadowOffsetY=3
 rect(88,loc-3,42,6,co)
 cap(who+alt,153,loc,30,co,'left',3.3,747)
 let size=61
 c.font='bold '+size+'px "'+(spanish?'Fuerte':'Inter')+'"';c.letterSpacing='-1.45px'
 let ratio=max(...lines.map(v=>c.measureText(v).width))/823
 size/=max(1,ratio)
 for(let i=0;i<lines.length;i++)type(lines[i],82,loc+83+i*75,size,white,'left','Inter',true,-1.45,830)
 back()
}
function draw(time,pic,j){
 t=time;k=round(t*24);let [at,id,fx]=edl[j],next=edl[j+1][0],x=t-at,L=next-at
 save();rect(0,0,W,H,bg0)
 c.imageSmoothingEnabled=true;c.imageSmoothingQuality='low'
 c.drawImage(pic,0,0,W,H)
 ramp(1082,1620,'#00061100','#000811ec')
 ramp(100,491,'#0007115f','#00071100')
 scene(fx,x,L)
 if(require.main===module)caption()
 if(t>116.43)rect(0,0,W,H,'rgba(0,0,0,'+e((t-116.43)/.53)+')')
 back()
}
function decision(x){
 stage(.94);head('ONE DECISION TREE','The sweet spot')
 let T=e(x/.66),P=e((x-.48)/.7),B=e((x-1.11)/.66),u=e((x-1.87)/.7)
 fade(T,()=>{cap('TEMPERATURE',cx,544,29,gray,'center',3.3);disp('Below 66.5 °C',cx,624,65,white,'center')})
 fade(P,()=>{line(cx,677,cx,745,ice,3.8);point(cx,742,ice,8);cap('FLOW   /   std m³/h',cx,798,30,ice,'center',2.55)})
 fade(B,()=>{
 for(let j=0;j<3;j++){
 let a=207+j*296,co=j==1?amber:gray
 path([[cx,844],[cx,877],[a,877],[a,930]],j===1?amber:slate,3.2)
 point(a,930,co,j===1?9:5.7)
 mono(['< 372','372–507','> 507'][j],a,999,36,co,'center',0)
 fade(u,()=>{
 if(j==1)glow(a,1084,156,amber,.32,.82)
 disp(['69.03%','70.65%','69.43%'][j],a,1087,j==1?64:49,co,'center',260)
 })
 }
 })
 fade(u,()=>{rect(372,1146,262,5,amber);mono('AVERAGE YIELD',cx,1205,27,white,'center',3)})
}
function exception(x){
 stage(.944);head('SAME LOW-FLOW BRANCH','Why the gap?',amber)
 for(let i=0;i<2;i++){
 let X=i?744:279,co=i?amber:ice
 mono(i?'09 DEC 2016':'12 MAR 2017',X,547,31,co,'center',1)
 ;[i?'49.82 °C':'49.34 °C',i?'356.2':'358.5',i?'67.14%':'70.15%'].forEach((a,j)=>fade(e((x-.15-.92*j)/.57),()=>{disp(a,X,703+182*j,j==2?76:57,j==2?co:white,'center',379)}))
 }
 for(let j=0;j<3;j++){
 fade(e((x-.15-.92*j)/.57),()=>{
 let y=627+182*j
 mono(['TEMPERATURE','FLOW   /   std m³/h','YIELD'][j],cx,y,26,gray,'center',2)
 if(j<2)line(94,y+126,925,y+126,'#9cc3d74f',1.7)
 })
 }
 fade(e((x-2.65)/.4),()=>{path([[279,1130],[279,1158],[744,1158],[744,1130]],red,3);mono('3.01  POINTS',cx,1208,32,red,'center',3)})
}
function neural(x){
 stage(.933);head('NEURAL NETWORK','One more input')
 let w=e((x-.5)/.83)
 let A=[['Temperature',604,ice],['Flow',832,ice],['Pressure change',1060,amber]],B=[536,681,826,971,1116]
 B.forEach((y,j)=>{
 A.forEach(([s,a,cl],i)=>{
 fade(i===2?w:1,()=>{
 let r=frac(x*.87+j*.08+i*.18)
 line(345,a,588,y,cl+'89',3.2)
 dot(mix(345,588,r),mix(a,y,r),6.2,cl)
 })
 })
 let r=frac(x*.87+j*.18+.45)
 line(588,y,837,836,'#b3e4eea0',2.8)
 dot(mix(588,837,r),mix(y,836,r),6.1,white)
 })
 A.forEach(([s,a,co],i)=>fade(i==2?max(.22,w):1,()=>{
 point(345,a,co,19)
 if(i==2){disp('Pressure',92,a-22,43,co);disp('change',92,a+26,43,co)}
 else disp(s,89,a,42,white,'left',222)
 }))
 B.forEach((y,i)=>point(588,y,ice,14.4+sin(i+5*x)*3.3))
 point(837,836,amber,23);disp('Yield',838,935,46,white,'center')
 fade(w,()=>mono('INPUT   | P(now) − P(previous) |',cx,1195,30,amber,'center'))
}
function comparison(x){
 stage(.9);head('76 HELD-OUT SAMPLES','Prediction error')
 let a=e((x-.14)/.4),v=e((x-.46)/.6),p=e((x-1.18)/.55)
 for(let i=0;i<2;i++){
 let y=562+198*i,m=i?v:a,c=i?ice:amber
 cap(i?'WITH PRESSURE CHANGE':'TEMPERATURE + FLOW',90,y,29,c)
 rect(90,y+52,620*m*(i?.647:1),44,c)
 fade(m,()=>disp(i?'0.623':'0.962',921,y+67,57,c,'right'))
 }
 mono('RMSE  /  YIELD POINTS',94,965,29,gray,'left',1)
 fade(p,()=>{big('35.3% LOWER',84,1118,120,white)})
}
function finish(fx,x,L){
 switch(fx){
 case'explain':fade(ease(x,L,.28),()=>{
 ramp(59,658,'#030913f0','#02132100')
 cap('SHIFT BRIEFING',86,257,31,amber)
 disp('400 trees?',81,372,89,white)
 });break
 case'tree':fade(ease(x,L,.18),()=>decision(x));break
 case'pair':fade(ease(x,L,.19),()=>exception(x));break
 case'steady':fade(ease(x,L,.2),()=>{
 ramp(104,711,'#02101ae3','#010a1300')
 cap('ONE ASSUMPTION',87,298,31,ice)
 disp('Steady state?',82,406,83)
 });break
 case'pressure':fade(ease(x,L,.18),()=>{
 ramp(131,644,'#02101af8','#010a1300')
 cap('PRESSURE   /   REPLAY',86,256,32,ice)
 if(x<1.91)disp('Previous sample',80,365,75)
 else{glow(251,406,301,red,.28);big('−8.02%',83,421,158,red)}
 });break
 case'nn':fade(ease(x,L,.18),()=>neural(x));break
 case'test':fade(ease(x,L,.17),()=>comparison(x));break
 case'predict':fade(ease(x,L,.21),()=>top('MODEL FORECAST','70.7%','STABLE PRESSURE',ice));break
 case'trial':fade(ease(x,L,.14),()=>{
 ramp(103,717,'#000812ed','#01091600');cap('FRIDAY   /   TRIAL RESULTS',86,312,35,amber)
 });break
 case'result':fade(ease(x,L,.22),()=>{
 ramp(51,681,'#000915de','#02091500')
 cap('TRIAL YIELD',86,272,32,ice)
 disp('Above target',83,380,83)
 });break
 case'cancel':fade(ease(x,L,.49),()=>{
 ramp(60,694,'#000812ee','#00081400')
 cap('EAST QUAY   /   FRIDAY',87,255,31,ice)
 disp('Shutdown cancelled',80,378,81,white,'left',863)
 });break
 case'optimize':fade(ease(x,L,.5),()=>{
 ramp(0,979,'#000c18da','#00061500');cap('PROCESS ENGINEERING',85,266,31,white);big('+ INDUSTRIAL AI',80,394,112,amber)
 });break
 case'end':ending(x,L);break
 }
}
function ending(x,L){
 let change=e((x-5.73)/.69)
 rect(0,0,W,H,'rgba(2,12,22,'+(.46+.41*change)+')')
 ramp(250,1422,'#0009153b','#00091362')
 fade(e(x/.48)*(1-e((x-5.66)/.43)),()=>{
 cap('AN INDUSTRIAL AI FILM',87,343,32,ice,'left',5)
 big('THREE POINTS',79,505,142,white)
 rect(88,654,174,6,amber)
 cap('IndustrialData.org',298,657,50,amber,'left',1,620)
 let lines=['Industrial AI gives','process engineers a','faster way to trace','problems, protect','people and cut waste.']
 for(let [i,s] of lines.entries())disp(s,84,790+i*95,76,white,'left',830)
 mono('FICTIONAL PLANT AND TRIAL',89,1340,31,amber,'left',2)
 })
 fade(e((x-6.02)/.46),()=>{
 cap('THREE POINTS',84,237,29,ice,'left',5)
 cap('IndustrialData.org',914,237,36,white,'right',.5,403)
 disp('The research',81,344,86,white)
 line(86,430,913,430,'#a2c2d584',2)
 function ref(y,by,ttl,journal,doi){
 type(by,86,y,37,amber,'left','Inter',true,0,822)
 for(let [i,s] of ttl.entries())type(s,84,y+82+57*i,49,white,'left','Space Grotesk',true,-.55,834)
 let base=y+102+57*ttl.length
 type(journal,86,base,34,gray,'left','Inter',false,0,831)
 mono('DOI  '+doi,86,base+62,36,ice,'left',.3,834)
 }
 ref(506,'Mowbray et al.  (2022)',
 ['Industrial data science – a review','of machine learning applications','for chemical and process industries'],
 'Reaction Chemistry & Engineering  7, 1471–1509','10.1039/D1RE00541C')
 line(86,931,913,931,'#a2c2d584',2)
 ref(1010,'Vallerio, del Rio Chanona & Navarro-Brull  (2026)',
 ['All you need is noise — from','feature selection to explainable','industrial AI'],
 'Digital Chemical Engineering  18, 100290','10.1016/j.dche.2026.100290')
 })
}
const srcX=900,srcY=1600,bytes=srcX*srcY*4
const bg=createCanvas(srcX,srcY),bgc=bg.getContext('2d')
async function run(){
 const st=Date.now(),a=Number(process.argv[2]||0),b1=Number(process.argv[3]||edl.length-1)
 const enc=cut?null:spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','24','-i','-','-filter_threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-threads','3','-crf','16','-g','48','-an','parts/p'+a+'.mp4'],{stdio:['pipe','ignore','inherit']})
 let places=cut?process.argv.slice(3).map(Number):Array.from({length:b1-a},(_,j)=>j+a)
 let pixels=new Uint8ClampedArray(bytes),arr=new ImageData(pixels,srcX,srcY)
 for(let v of places){
 let j=cut?edl.findLastIndex(([u])=>v>=u):v
 let [start,name,fx,off=0]=edl[j],k0=cut?round(v*F):round(start*F),end=cut?k0+1:round(edl[j+1][0]*F)
 let k=k0,idx=0
 let cmd=['-nostats','-loglevel','error','-threads','1','-ss',String(off+(cut?v-start:0)),'-i','clips/'+name+'.mp4','-frames:v',String(end-k0),'-filter_threads','1','-threads','1','-pix_fmt','rgba','-f','rawvideo','pipe:1']
 let dec=spawn('ffmpeg',cmd,{stdio:['ignore','pipe','inherit']})
 for await(let block of dec.stdout){let i=0
 while(i<block.length){
 let n=min(bytes-idx,block.length-i)
 arr.data.set(block.subarray(i,i+n),idx);i+=n;idx+=n;
 if(idx===bytes){idx=0;bgc.putImageData(arr,0,0);draw(k/F,bg,j)
 if(cut)fs.writeFileSync('still/'+v+'.jpg',cv.toBuffer('image/jpeg',96))
 else{let buff=cv.data();if(!enc.stdin.write(buff))await once(enc.stdin,'drain')}
 k++
 }
 }}
 if(k!=end)throw new Error('incomplete '+[j,name,k,end])
 if(!cut)console.log('cut',j,name,k,round((Date.now()-st)/1000))
 }
 if(enc){enc.stdin.end();let [code]=await once(enc,'exit');if(code!==0)throw new Error('ffmpeg failed '+code);console.log('done',code,round((Date.now()-st)/100)/10)}
}
if(require.main===module)run().catch(e=>{console.error(e);process.exit(1)})
else {
 c.scale(px,px)
 module.exports={canvas:cv,context:c,timeline:edl,draw(i,raw,j){
   bgc.putImageData(new ImageData(raw,srcX,srcY),0,0)
   draw(i/F,bg,j)
 }}
}
