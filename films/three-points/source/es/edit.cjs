require('./fonts.cjs')
const fs=require('fs'),{createCanvas,loadImage,ImageData}=require('@napi-rs/canvas'),{spawn}=require('child_process'),{once}=require('events')
const W=1920,H=810,CX=960,CY=405,full=1080,F=24,dur=280,px=+(process.env.PX||1),cut=process.argv[2]==='frames'
const cv=createCanvas(W*px,1080*px),ctx=cv.getContext('2d');let c=ctx
const cues=require('./cues.json'),data=require("./graph/res.json"),series=require("./graph/series.json"),fit=require("./graph/fit.json")
const {round,floor,max,min,abs,cos,sin,PI,pow,exp,log,sqrt}=Math,sat=x=>min(1,max(0,x)),mix=(x,y,p)=>x+(y-x)*p,e=t=>sat(t)**2*(3-2*sat(t)),out=x=>1-(1-sat(x))**3,frac=x=>x-floor(x),rand=i=>frac(35719.217*sin(i*31.7+48.19))
const white='#fbf4df',gray='#bad0d4',gold='#ffc078',ice='#80edec',brick='#ff7e5d',steel='#8eafbe',dark='#041218',wine='#9e341b',ink='#132c42',subInk='#223d53'
const mainFont='Normal',cond='Barlow Condensed',head='Fuerte',code='Mono',hand='Caveat',classic='Cormorant Garamond'
const save=()=>c.save(),back=()=>c.restore()
function fade(p,fn){if(p<=.001)return;save();c.globalAlpha*=sat(p);fn();back()}
function color(s,x,y,size,fill=white,al='left',font=mainFont,b=false,tracking=0,mw=2000){
 if(b&&font===mainFont)font='Fuerte'
 s=String(s).replace(/(\d)\.(\d)/g,'$1,$2').replace(/(\d)%/g,'$1 %').replace('VapourPressure','P. vapor').replace('PressureC','PresiónC').replace('FlowC','CaudalC').replace(/^Noise$/,'Ruido')
 c.font=(b?'bold ':'')+size+'px "'+font+'"';c.textAlign=al;c.textBaseline='middle'
 c.letterSpacing=tracking+'px';c.fillStyle=fill;c.fillText(s,x,y,mw)}
const mono=(s,x,y,sz=27,col=gray,al='left',space=1,mw=1900)=>color(s,x,y,sz,col,al,code,false,space,mw)
const cap=(s,x,y,sz=28,col=white,al='left',space=3,mw=1840)=>color(s,x,y,sz,col,al,mainFont,true,space,mw)
const handwrite=(s,x,y,sz=46,col=ink,al='left',mw=1500)=>color(s,x,y,sz,col,al,hand,true,0,mw)
function rect(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function dot(x,y,r,col,stroke=0){if(r<.01)return;c.beginPath();c.arc(x,y,r,0,PI*2);if(stroke){c.lineWidth=stroke;c.strokeStyle=col;c.stroke()}else{c.fillStyle=col;c.fill()}}
function path(a,col,w=2){if(a.length<2)return;c.beginPath();c.moveTo(...a[0]);for(let i=1;i<a.length;i++)c.lineTo(...a[i]);c.lineWidth=w;c.strokeStyle=col;c.lineCap='round';c.lineJoin='round';c.stroke()}
function line(x,y,x1,y1,col,w=2){path([[x,y],[x1,y1]],col,w)}
function glow(x,y,r,col,opacity=.4,squash=1){if(opacity<=0)return;save();c.translate(x,y);c.scale(1,squash);c.globalAlpha*=sat(opacity);let g=c.createRadialGradient(0,0,0,0,0,r);g.addColorStop(0,col);g.addColorStop(.33,col+'70');g.addColorStop(1,col+'00');rect(-r,-r,r*2,r*2,g);back()}
function point(x,y,col,r=6){glow(x,y,r*6,col,.68);dot(x,y,r+3,'#051719');dot(x,y,r,col);dot(x,y,r*.58,white)}
function ramp(x,y,ex,ey,col1,col2){let g=c.createLinearGradient(x,y,ex,ey);g.addColorStop(0,col1);g.addColorStop(1,col2);rect(0,0,W,H,g)}
function zone(x,y,w,h,fn){if(w<=0||h<=0)return;save();c.beginPath();c.rect(x,y,w,h);c.clip();fn();back()}
const THREE=require('three'),edl=require('./timeline.json'),rk0=require('./graph/rank0.json'),rk1=require('./graph/rank1.json')
let t=0,k=0
const ice2='#41b4bc',smoke='#92acb9',amber='#ffad57',sun='#ffe0a6'
const display=(s,x,y,sz=60,co=white,a='left',mw=1740)=>color(s,x,y,sz,co,a,head,true,-1,mw)
const ft=(p,a,b,d=.48)=>e((p-a)/d)*e((b-p)/d)
function shadows(f=1){ramp(0,0,0,H,'#03102108','#00061456')}
function space(alpha=.9){
 rect(0,0,W,H,'rgba(1,11,19,'+alpha+')')
 glow(1150,400,962,'#0e6479',.23,.7)
 for(let i=0;i<200;i++){let x=frac(rand(i)+t*(.001+.001*rand(i+800))),y=frac(rand(i+43)-.006*t);dot(W*x,H*y,.42+rand(i+148)*1.32,'#b3dbeb37')}
}
function header(chapter,msg,extra=''){
 cap(chapter,120,87,24,ice,'left',5);display(msg,116,158,56,white,'left',1680)
 if(extra)mono(extra,1800,90,25,gold,'right',1)
 line(120,213,1800,213,'#8dc1cb62',1.5)
}
function label(title,role,align=false){
 let x=align?1790:119;let a=align?'right':'left'
 ramp(0,310,0,810,'#00050800','#030711dd')
 rect(align?x-79:x,529,79,5,gold)
 display(title,x,601,61,white,a);cap(role,x,667,23,ice,a,3)
}
function opening(x){
 space(.81);header('EAST QUAY    /    UNIDAD 07','El rendimiento ya no cubre los costes','ÚLTIMOS 7 DÍAS')
 const y=a=>630-((a-65)*56)
 for(let j=65;j<=71;j+=1){mono(j+'%',197,y(j),24,j==70?gold:smoke,'right');line(218,y(j),1380,y(j),j===70?gold:'#37505b',j==70?2.3:1.2)}
 let P=[]
 for(let i=0;i<=124;i++){
 let g=e((i-61)/41),val=mix(68.84+sin(i*.28)*1.19+cos(i*.18)*.68+(rand(i)*2-1)*1.32,67.14+(rand(i*19)-.5)*.24,g)
 P.push([218+i/124*1162,y(i==124?67.14:val)])}
 let z=P.slice(0,1+floor(124*out(x/4.5)));path(z,ice,4.7);point(...z.at(-1),ice,7)
 mono('70,00 %',1450,y(70),38,gold);mono('UMBRAL DE RENTABILIDAD',1450,y(70)+46,21,gold,'left',1,395)
 fade(e((x-2.94)/.86),()=>{display('67,14 %',1448,y(67.14),71,white);mono('ÚLTIMA MUESTRA',1450,y(67.14)+65,23,ice)})
 mono('LUN',219,695,24);mono('DOM',1380,695,24,gray,'right')
}
function history(x){
 space(.80);header('DATOS    /    HISTÓRICO DE PLANTA','Cada análisis se vincula a los datos del proceso','253 MUESTRAS     ×     23 SEÑALES')
 let tags=Object.entries(series.tags)
 for(let i=0;i<12;i++){
 let [name,tag]=tags[i],p=tag.values,mid=p.reduce((a,b)=>a+b)/p.length,sd=sqrt(p.reduce((a,b)=>a+(b-mid)**2,0)/p.length)
 let y=255+i*41
 let pts=p.map((v,j)=>[390+1387*j/252,y-max(-2,min(2,(v-mid)/sd))*8.6])
 mono(name,132,y,21,smoke,'left',1,236)
 line(388,y,1780,y,'#38708077',1)
 path(pts.slice(0,2+round(out((x-i*.1)/3.17)*252)),i==5||i==6?gold:ice,1.9)
 }
 const v=390+1387*(.14+.655*e(x/5.45))
 line(v,228,v,730,white,2.2);point(v,460,white,5)
}
function tagShot(x){
 ramp(1000,0,1920,0,'#00071300','#02101af8')
 cap('UNIDAD  07   /   SEÑALES DE PROCESO',1224,151,23,gold)
 let list=[['Composición de entrada','OC1'],['Caudal','FlowC1'],['Temperatura','Temp1'],['Presión','PressureC1']]
 list.forEach(([s,name],i)=>fade(e((x-i*.43)/.59),()=>{let h=258+i*116
 color(s,1225,h,27,white,'left',mainFont,true,0,290)
 let vals=series.tags[name].values;let a=min(...vals),r=max(...vals)-a
 let pts=vals.slice(floor(15*x),floor(15*x)+55).map((u,j)=>[1533+j*5.28,h+32-64*(u-a)/r])
 path(pts,ice,2.7);point(...pts.at(-1),gold,4)
 line(1224,h+56,1821,h+56,'#bde7ea60',1.35)
 }))
}
function polar(px,py,pz,angle,tilt,focal=1480,cx=960,cy=403){
 let a=px*cos(angle)-pz*sin(angle),z=px*sin(angle)+pz*cos(angle),b=py*cos(tilt)-z*sin(tilt),w=focal/(focal+z*cos(tilt)+py*sin(tilt));return [cx+w*a,cy+b*w,w]
}
function linear(){
 space(.9);let bend=e((t-72.39)/2.93),l=sat((t-65.82)/14)
 header('REGRESIÓN    /    MUESTRAS A BAJA TEMPERATURA',t<72.45?'Una recta no capta el máximo':'Al subir el caudal, el rendimiento primero sube y luego baja','RENDIMIENTO  (%)')
 const trans=(x,y,z=0)=>polar((x-402)*3.76,(69.5-y)*51,z,-.052+.11*l,.059-.08*l,2590,1007,468).slice(0,2)
 for(let j=66;j<=73;j++){let [x,y]=trans(200,j);mono(j+'%',x-24,y,23,gray,'right');path([trans(200,j),trans(600,j)],'#badfee36',1.1)}
 for(let j=200;j<=600;j+=100){let [x,y]=trans(j,65.53);mono(String(j),x,y+12,24,gray,'center');path([trans(j,66),trans(j,73)],'#badfee1c',1)}
 for(let [i,[x,y]] of fit.samples.entries()){let p=out((t-65.83-rand(i)*.67)/.88);if(!p)continue;let [a,b]=trans(x,y,(1-p)*720);dot(a,b,5.6*p,'#adf0f3cb')}
 let curve=(i,p,co,w)=>{let v=fit.grid.map((x,j)=>trans(x,fit.curves[i][j])).slice(0,1+floor((fit.grid.length-1)*p));path(v,co,w);if(p>.001&&p<1)point(...v.at(-1),co,9)}
 fade(1-bend*.38,()=>curve(0,out((t-66.53)/2.84),gold,5));curve(2,bend,ice,6.6)
 mono('CAUDAL   /   m³/h EN CONDICIONES ESTÁNDAR',1000,746,23,gray,'center',2)
 if(t<72.48)mono('AJUSTE LINEAL',1674,346,23,gold,'right')
 else{mono('AJUSTE LINEAL',1684,344,22,gold,'right');fade(bend,()=>{mono('AJUSTE NO LINEAL',1171,308,22,ice,'center');point(...trans(440,70.8),ice,7)})}
}
function forecast(small,title,sub,fg,x=118,y=524){ramp(0,0,1410,0,'#000715ee','#020a1200');cap(small,x,y-124,25,fg,'left',4);display(title,x-4,y-15,105,white);color(sub,x,y+87,36,gray,'left',mainFont,false,0,1550)}
function scene(fx,x,L){
 if(!fx)return
 switch(fx){
 case 'quay':fade(ft(x,0,L),()=>{label('East Quay','DESTILACIÓN   /   DOMINGO   23:48')});break
 case 'elena':fade(ft(x,0,L),()=>label('Elena Marín','INGENIERA DE PROCESOS'));break
 case 'title':rect(0,0,W,H,'#01081380');fade(ft(x,0,L,.77),()=>{
 color('TRES PUNTOS MENOS',960,378,130,white,'center',head,true,8+1.5*x,1720)
 cap('UNA PELÍCULA SOBRE IA INDUSTRIAL',960,519,27,gold,'center',6)
 cap('IndustrialData.org',960,622,42,white,'center',1)
 });break
 case 'ruth':fade(ft(x,0,L,.39),()=>label('Ruth Shaw','DIRECTORA DE PLANTA   /   FUERA DE CAMPO'));break
 case 'tom':fade(ft(x,0,L),()=>label('Tom Ellis','INGENIERO SÉNIOR DE PROCESOS',true));break
 case 'opening':fade(ft(x,0,L,.39),()=>opening(x));break
 case 'cost':fade(ft(x,0,L),()=>{forecast('VIERNES    /    DECISIÓN SOBRE EL CIERRE','70,00 %','Rendimiento mínimo para cubrir costes',gold);fade(e((x-3.1)/.55),()=>{line(118,680,716,680,'#b87543',2);cap('SOLO QUEDA UNA PRUEBA',118,722,24,amber)})});break
 case 'tags':tagShot(x);break
 case 'history':fade(ft(x,0,L,.36),()=>history(x));break
 case 'linearintro':fade(ft(x,0,L),()=>label('El primer ajuste','REGRESIÓN LINEAL'));break
 case 'lin':fade(ft(t,65.86,78.67,.35),linear);break
 default:more(fx,x,L)
 }
}
function draw(time,pic,seg){
 t=time;k=round(t*24)
 let [at,id,fx]=edl[seg],next=edl[seg+1][0],x=t-at,L=next-at
 save();rect(0,0,W,1080,'#010305')
 save();c.translate(0,135);zone(0,0,W,H,()=>{
 c.imageSmoothingEnabled=true;c.imageSmoothingQuality='low';if(pic)c.drawImage(pic,0,0,W,H)
 if(t<.65)rect(0,0,W,H,'rgba(0,0,0,'+(1-e(t/.65))+')')
 scene(fx,x,L)
 if(t>278.65)rect(0,0,W,H,'rgba(0,0,0,'+e((t-278.65)/1.31)+')')
 });back()
 let cue=cues.find(([a,b])=>t>=a&&t<b)
 if(cue&&!process.env.NOCC){let [a,b,s,msg]=cue;let co=({E:ice,T:gold,M:'#f4d0b6'})[s]
 let name=({E:'ELENA',T:'TOM',M:'RUTH'})[s];let sz=39;c.font='500 '+sz+'px "Normal"';c.letterSpacing='0px'
 let len=min(1590,c.measureText(msg).width)
 let X=(W-len-159)/2
 cap(name,X+110,1010,23,co,'right',2);rect(X+133,996,2,28,co)
 color(msg,X+159,1010,sz,'#f3f5f2','left',mainFont,false,0,1594)}
 back()
}
function forest(){
 let s=t-92.76,zoom=e((s-2.85)/4.59),drift=.24*sin(s*.27)-.22
 space(.908)
 header('APRENDIZAJE AUTOMÁTICO    /    BOSQUE ALEATORIO',s<5.55?'Cada árbol usa una muestra distinta':'Detectar rectas, curvas e interacciones','400 ÁRBOLES')
 let X=1140,Y=470
 zone(0,218,1920,564,()=>{
 for(let z=4;z>=0;z--)for(let h=-4;h<=4;h++){
 let idx=(z+2)*6+h,pop=h==0&&z==0?1:e((s-2.63-.43*z-.12*abs(h)-rand(idx))/.92);if(pop<.001)continue
 let Z=z*427*zoom,X=h*408*zoom,rot=.39*zoom*sin(.61*s+idx)
 let sz=1.28-.69*zoom,main=h==0&&z==0
 let cat=main?gold:ice,tw=s*.8
 const pr=(a,b,c)=>polar(a*sz*cos(rot)+X,b*sz,c+Z-a*sz*sin(rot),drift,.226*zoom,1430,960-70*zoom,485+122*zoom)
 fade(pop*(main?1:.75/(1+.24*z)),()=>{
 let start=pr(0,-153,0)
 let nodes=[{w:415,y:-153,x:0,s:start,d:0,id:0,bright:true}]
 for(let v of nodes){
 let [x,y,a]=v.s,go=out((s-v.d*.43)/.66)
 if(!go)continue
 if(v.d<3)for(let k of [-1,1]){
 let x2=v.x+v.w*k*.5,y2=v.y+99+rand(v.id+idx)*12,p=pr(x2,y2,0),b=v.bright&&k==(rand(19*idx+v.d+floor(t*.56))>.5?1:-1)
 let u=out((s-(v.d+.3)*.43)/.8)
 if(u>0){line(x,y,mix(x,p[0],u),mix(y,p[1],u),b?white:cat,b?3.5:1.55)
 if(b)dot(mix(x,p[0],frac(tw)),mix(y,p[1],frac(tw)),4*a,white)}
 nodes.push({w:v.w*.5,y:y2,x:x2,s:p,d:v.d+1,id:2*v.id+(k===1?2:1),bright:b})
 }
 let r=a*go*sz*(v.d?7:10);if(main||!v.d)glow(x,y,5*r,cat,.42);dot(x,y,r+2,'#04121a');dot(x,y,r,v.bright?white:cat)
 }
 })
 }
 })
}
function ranking(noise){
 const s=noise?t-121.7:t-106.57,p=noise?rk1:rk0
 space(.937)
 header('BOSQUE ALEATORIO    /    IMPORTANCIA DE LAS VARIABLES',!noise?'Cada sensor recibe una puntuación':s<3.86?'¿Qué puesto ocupa el sensor ficticio?':'Dos señales destacan',noise?'23 REALES   +   1 FICTICIO':'23 SENSORES')
 const y0=657,w=69.7,sc=14.75
 for(let j=0;j<26;j+=5){let y=y0-j*sc;line(164,y,1810,y,'#b2d8e830',1);mono(j+'%',149,y,22,smoke,'right')}
 for(let [i,[name,v]] of p.entries()){
 let x=193+w*i,m=noise&&name=='Noise',sel=noise&&i<2&&s>3.32,co=m?brick:sel?gold:ice2
 let u=out((s-.023*i)/1.62),h=v*u*sc
 let d=(!noise||sel||m)?1:1-.51*e((s-3.23)/.61)
 fade(d,()=>{rect(x,y0-h,43,h,co);line(x,y0-h,x+42,y0-h,white,2)
 if(i<2&&s>1.31)mono(v.toFixed(1),x+21,y0-h-21,23,co,'center',0)
 save();c.translate(x+21,y0+16);c.rotate(-.73);mono(name,0,0,name.length>10?17:19,sel||m?co:gray,'right',0);back()})
 }
 if(noise){let x=193+w*10+21,y=y0-2.12*sc;fade(e((s-1.11)/.66),()=>{
 c.setLineDash([11,9]);line(184,y,1825,y,brick,2.4);c.setLineDash([])
 path([[x,y],[x,y-197],[x+61,y-243]],brick,2.6);point(x,y,brick,7)
 mono('RUIDO SINTÉTICO',x+76,y-254,26,brick)
 display('2,12 %',x+73,y-190,62)
 })
 fade(e((s-3.54)/.54),()=>{path([[310,324],[395,272],[444,272]],gold,2.2);display('Temperatura y caudal',458,276,43,gold)})}
 else{fade(e((s-2.15)/.45),()=>display('¿Dónde ponemos el corte?',1161,383,51,white))}
}
function noise(){
 let s=t-116.14
 space(.911);header('CONTROL NEGATIVO','Un sensor que no mide nada','RUIDO SINTÉTICO')
 let trace=(tag,arr,x,y,co,alpha)=>{
 fade(alpha,()=>{mono(tag,x,y-1,29,co)
 let mid=arr.reduce((a,b)=>a+b)/arr.length,sd=sqrt(arr.reduce((a,b)=>a+(b-mid)**2,0)/arr.length)
 let P=arr.map((v,i)=>[x+300+1340*i/(arr.length-1),y-(v-mid)/sd*20])
 line(x+295,y,x+1640,y,'#9ccdd448',1.7)
 let Z=P.slice(0,1+floor(alpha*(arr.length-1)))
 path(Z,co,2.25);point(...Z.at(-1),co,6)})}
 trace('TEMP.  01',data.t,145,332,ice,1);trace('CAUDAL  01',data.f,145,475,ice,1)
 trace('FICTICIO',series.noise,145,626,gold,out((s-.38)/3.08))
 fade(e((s-2.58)/.72),()=>mono('253 NÚMEROS ALEATORIOS',1788,747,22,gold,'right',3))
}
function branch(){
 let s=t-134.84
 space(.923);header('UN ÁRBOL DE DECISIÓN','¿Cuándo rindió más la columna?','MEDIAS HISTÓRICAS')
 let cc=ice,ghost='#8baabd'
 function arm(x,y,X,Y,p,col){fade(e(p),()=>{let m=(y+Y)/2;path([[x,y],[x,m],[X,m],[X,Y]],col,2.9);dot(X,Y,5,white)})}
 function label1(x,y,tag,val,co,p,sz=47){fade(e(p),()=>{mono(tag,x,y,23,co,'center',1);display(val,x,y+55,sz,white,'center')})}
 label1(960,254,'TEMPERATURA','66,5 °C',gold,s/.54,51)
 arm(960,357,735,411,s-1,cc);arm(960,357,1514,411,s-1.4,ghost)
 label1(735,447,'MENOS DE 66,5 °C','Ver caudal',cc,s-1.2)
 label1(1514,447,'66,5 °C O MÁS','67,37 %',ghost,s-1.67)
 for(let [i,x] of [300,735,1170].entries()){
 let q=(s-3.71-i*.22)/.86,col=i==1?gold:ghost
 arm(735,548,x,607,q,col)
 if(i==1)fade(e((s-6.02)/1.11),()=>glow(x,676,253,gold,.24,.45))
 label1(x,644,['< 372','372 – 507','> 507'][i]+'  m³/h est.',['69,03 %','70,65 %','69,43 %'][i],col,q-.25,i==1?64:49)
 }
 fade(e((s-6.29)/.74),()=>{line(605,752,865,752,gold,5);mono('MEJOR INTERVALO',1412,689,24,gold);path([[1393,684],[1332,684],[1332,769],[735,769]],gold,1.8)})
}
function pair(){
 let s=t-154.2;space(.922)
 header('LA EXCEPCIÓN','La misma rama, tres puntos de diferencia','INTERVALO DE CAUDAL BAJO')
 let col=[134,903,1521]
 for(let i=0;i<2;i++){
 let x=col[i+1],co=i?gold:ice;mono(i?'09 DIC 2016':'12 MAR 2017',x,281,28,co,'center',2)
 }
 for(let i=0;i<3;i++){let y=379+i*104;let p=e((s-.18-i*(i==2?2.54:1.85))/.71)
 fade(p,()=>{mono(['Temperatura','Caudal','Rendimiento'][i],col[0],y,32,gray)
 for(let j=0;j<2;j++)display([['49,34 °C','49,82 °C'],['358,5 m³/h est.','356,2 m³/h est.'],['70,15 %','67,14 %']][i][j],col[j+1],y,i<2?50:64,i==2?[ice,gold][j]:white,'center')
 if(i<2)line(132,y+54,1790,y+54,'#72929c69',1.5)})}
 fade(e((s-6.22)/.45),()=>{path([[905,645],[905,676],[1521,676],[1521,645]],gold,1.9);mono('3,01 PUNTOS DE RENDIMIENTO',1213,730,26,gold,'center',3)})
}
function more(fx,x,L){
 switch(fx){
 case 'ml':fade(ft(x,0,L),()=>forecast('CIENCIA DE DATOS    /    APRENDIZAJE AUTOMÁTICO','Bosque aleatorio','400 árboles de decisión',ice));break
 case 'forest':fade(ft(t,92.76,106.57),forest);break
 case 'rank':fade(ft(x,0,L,.32),()=>ranking(false));break
 case 'noise':fade(ft(x,0,L),noise);break
 case 'rnoise':fade(ft(x,0,L,.29),()=>ranking(true));break
 case 'tree':fade(ft(t,134.84,147.91),branch);break
 case 'pair':fade(ft(t,154.2,163.08),pair);break
 default:finish(fx,x,L)
 }
}
function pressure(){
 let s=t-174.39
 space(.933);header('HISTÓRICO DE PRESIÓN    /    DOS LECTURAS','¿Qué cambió antes de tomar la muestra?','LECTURA ANTERIOR  =  100 %')
 for(let j=0;j<2;j++){
 let a=169+855*j,b=a+627,y=361,z=j?591:361.28,co=j?gold:ice
 let p=out((s-.33-2.22*j)/1.52)
 mono(j?'09 DIC 2016   /   RENDIMIENTO DEL 67,14 %':'12 MAR 2017   /   RENDIMIENTO DEL 70,15 %',a,273,25,co,'left',1.8)
 for(let i=0;i<4;i++){let h=361+76.5*i;line(a,h,b,h,'#8eb6ce4d',1.55)}
 c.setLineDash([12,10]);line(a,y,mix(a,b,p),mix(y,z,p),co,3.8);c.setLineDash([])
 point(a,y,co,7)
 fade(p,()=>{point(mix(a,b,p),mix(y,z,p),co,7);display(j?'−8,02 %':'−0,01 %',a+46,j?530:486,73,co)})
 mono(j?'02 DIC':'10 MAR',a,645,23,gray);mono(j?'09 DIC':'12 MAR',b,645,23,gray,'right')
 }
 fade(e((s-5.3)/.61),()=>{rect(169,701,13,13,gold);mono('NUEVA VARIABLE     •     CAMBIO DE PRESIÓN     | P(actual) − P(anterior) |',204,711,27,white,'left',1)})
}
function network(){
 let s=t-184.72;space(.936)
 header('RED NEURONAL    /    MODELO DE RENDIMIENTO',s<5.73?'Añadimos la magnitud del cambio de presión':'Comparamos con el modelo de temperatura y caudal','5 NEURONAS OCULTAS')
 let cam=new THREE.PerspectiveCamera(39,1920/810,.1,10e3)
 cam.position.set(213*sin(s*.35),-24+86*cos(s*.39),1289-47*sin(s*.27));cam.lookAt(0,0,0);cam.updateMatrixWorld()
 function pr(x,y,z){let v=new THREE.Vector3(x,y,z).project(cam);return [960+960*v.x,490-405*v.y,1290/v.z]}
 let w=e((s-1.11)/1.05)*(1-e((s-5.62)/1.14))+.11
 let A=[pr(-488,165,11),pr(-488,0,-12),pr(-488,-165,13)],B=Array.from({length:5},(_,i)=>pr(6,(2-i)*116,cos(i*1.72+s*.52)*123)),C=pr(488,0,0)
 let linePulse=(a,b,co,start,u=1)=>{fade(u,()=>{line(a[0],a[1],b[0],b[1],co+'86',2.45);let p=frac(s*.761+start);let u=mix(a[0],b[0],p),v=mix(a[1],b[1],p);glow(u,v,24,co,.5);dot(u,v,4.6,white)})}
 B.forEach((v,j)=>{A.forEach((a,i)=>linePulse(a,v,i===2?gold:ice,.2*j+.1*i,i==2?w:1));linePulse(v,C,ice,.5+.18*j)})
 const orb=(a,b,r,co)=>{glow(a,b,78,co,.29);dot(a,b,r+2.6,co);dot(a,b,r,'#021622');dot(a,b,r*.44,co);dot(a-2,b-2,2.1,white)}
 A.forEach(([a,b],i)=>fade(i==2?max(.27,w):1,()=>{orb(a,b,18,i===2?gold:ice);display(['Temperatura','Caudal','|Δ presión|'][i],a-53,b,41,i===2?gold:white,'right',300)}))
 B.forEach(([x,y],j)=>orb(x,y,15+2*sin(4*s+j),ice))
 orb(...C.slice(0,2),24,gold);display('Rendimiento',C[0]+56,C[1],41,white,'left',295)
}
function test(){
 let s=t-194.75
 space(.937)
 header('VALIDACIÓN TEMPORAL    /    176 MUESTRAS DE ENTRENAMIENTO','¿Con qué precisión predicen el rendimiento?','76 MUESTRAS POSTERIORES')
 let w=e((s-2.94)/.81)
 let y=v=>697-(v-64)*45
 const p=j=>157+j*13.8
 for(let v=64;v<=72;v+=2){line(165,y(v),1190,y(v),'#8fb8c83d');mono(v+'%',144,y(v),22,smoke,'right')}
 let m=floor(75*out((s-.1)/3.15))+1
 let ref=data.test.slice(0,m).map((v,i)=>[p(i),y(v)])
 path(ref,'#f3f5efc2',2.1)
 for(let [a,b] of ref)dot(a,b,4.33,white)
 let pred=data.pred[2].slice(0,m).map((v,i)=>[p(i),y(mix(v,data.pred[3][i],w))])
 path(pred,w>.5?ice:gold,4)
 let key=(x,msg,co)=>{line(x,278,x+51,278,co,4.5);mono(msg,x+68,279,22,co)}
 key(182,'LAB',white);key(374,w>.5?'CON EL CAMBIO DE PRESIÓN':'TEMPERATURA Y CAUDAL',w>.5?ice:gold)
 mono('MUESTRAS EN ORDEN CRONOLÓGICO',676,751,22,gray,'center',3)
 cap('ERROR DE PREDICCIÓN',1304,292,24,white);mono('RMSE  /  PUNTOS DE RENDIMIENTO',1304,337,21,gray,'left',0,493)
 mono('2 VARIABLES',1304,430,23,gold);display('0,962',1770,430,62,gold,'right')
 fade(w,()=>{mono('3 VARIABLES',1304,536,23,ice);display('0,623',1770,536,62,ice,'right')})
 fade(e((s-5.12)/.86),()=>{line(1304,599,1774,599,gray);display('Un 35,3 % menos',1300,672,58,white,'left',478)})
}
function finish(fx,x,L){
 switch(fx){
 case 'steady':fade(ft(x,0,L),()=>{label('¿Estaba la columna en régimen estacionario?','MIÉRCOLES    /    02:37')});break
 case 'pressure':fade(ft(t,174.39,184.72,.39),pressure);break
 case 'network':fade(ft(t,184.72,194.75,.41),network);break
 case 'test':fade(ft(t,194.75,203.41,.4),test);break
 case 'target':fade(ft(x,0,L),()=>{forecast('PREDICCIÓN   /   PRESIÓN ESTABLE','70,7 %','53 °C     /     420 m³/h en condiciones estándar',ice);mono('UMBRAL DE RENTABILIDAD    70,0 %',119,686,25,gold)});break
 case 'trial':fade(ft(t,214.36,226.35,.46),()=>{
 ramp(0,0,1460,0,'#000915fa','#00102000')
 cap('JUEVES   /   REVISIÓN DE LA PRUEBA',128,157,24,ice)
 display('Una prueba supervisada',124,248,78)
 ;['Revisar las oscilaciones de presión con el turno','Respetar los límites de operación autorizados','Comprobar la pureza del producto','Medir la alimentación y el vapor por tonelada'].forEach((a,i)=>fade(e((t-214.5-i*2.15)/.65),()=>{
 let y=369+i*89;mono('0'+(i+1),136,y,26,gold);color(a,212,y,36,white,'left',mainFont,false)}))
 });break
 case 'friday':fade(ft(x,2.54,L,.46),()=>{ramp(0,200,0,H,'#03142200','#000811b3');color('VIERNES',960,450,127,white,'center',head,true,15);cap('EAST QUAY    /    06:12',960,574,27,gold,'center',4)});break
 case 'yield':fade(ft(x,0,L),()=>forecast('RESULTADO DE LA PRUEBA    /    TRES TURNOS','70,4 %','Pureza conforme. Menos alimentación y vapor por tonelada.',gold));break
 case 'end':fade(ft(x,0,L,.81),()=>{
 ramp(0,0,1794,0,'#020a11f7','#00071774')
 cap('TRES PUNTOS MENOS',118,144,25,gold,'left',6)
 cap('IndustrialData.org',1803,144,36,white,'right',1)
 display('Con la IA industrial, los ingenieros de procesos',115,273,68)
 display('pueden diagnosticar fallos más rápido,',115,366,68)
 display('proteger a las personas y reducir las pérdidas.',115,459,68)
 line(120,554,1803,554,'#b1dae060',1.4)
 mono('DRAMATIZACIÓN    /    LA PLANTA Y LA PRUEBA SON FICTICIAS',120,606,24,gold,'left',2)
 color('Basada en los trabajos de Mowbray et al. (2022) y Vallerio et al. (2026).',120,667,32,gray)
 color('Datos de la columna de destilación  ·  Kevin Dunn  ·  OpenMV.net',120,725,32,gray)
 });break
 }
}
const srcX=1536,srcY=648,bytes=srcX*srcY*4
const bg=createCanvas(srcX,srcY),bgc=bg.getContext('2d')
async function run(){
 const st=Date.now(),a=Number(process.argv[2]||0),b1=Number(process.argv[3]||edl.length-1)
 const enc=cut?null:spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','24','-i','-','-filter_threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-threads','3','-crf','16','-g','48','-an','art/p'+a+'.mp4'],{stdio:['pipe','ignore','inherit']})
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
 if(cut)fs.writeFileSync('review/'+v+'.jpg',cv.toBuffer('image/jpeg',96))
 else{let buff=cv.data();if(!enc.stdin.write(buff))await once(enc.stdin,'drain')}
 k++
 }
 }}
 if(k!=end)throw new Error('incomplete '+[j,name,k,end])
 if(!cut)console.log('cut',j,name,k,round((Date.now()-st)/1000))
 }
 if(enc){enc.stdin.end();let [code]=await once(enc,'exit');if(code!==0)throw new Error('ffmpeg failed '+code);console.log('done',code,round((Date.now()-st)/100)/10)}
}
run().catch(e=>{console.error(e);process.exit(1)})
