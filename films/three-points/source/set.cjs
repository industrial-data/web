const THREE=require('three'),fs=require('fs'),{createCanvas}=require('@napi-rs/canvas');
const {sin,cos,PI:pi}=Math, tau=2*pi,V=(...a)=>new THREE.Vector3(...a);
let seed=123,rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296),choose=a=>a[Math.floor(rand()*a.length)];
let root=new THREE.Group(),g=root,rig=0,lights=[],centers=[];
function at(x,y,z,ry,fn,rx=0,rz=0){let gp=new THREE.Group(),old=g;g.add(gp);gp.position.set(x,y,z);gp.rotation.set(rx,ry,rz,'YXZ');g=gp;fn();g=old;return gp}
function mat(c){return Array.isArray(c)?c:[c,0]}
let steel=[0x89969f,1],al=[0xbac0c1,1],tin=[0xe8e8db,1],iron=[0x414f56,1],coal=0x172229,black=0x080e13,och=0xf5a122,red=0xc43213,navy=0x1d344b,con=0x6e7477,blue=0x2063a7,hot=[0xffb354,2],ice=[0xa1ebff,2],ruby=[0xff4021,3],led=[0x55ffb9,2],warm=[0xffcd6f,2];
const cube=new THREE.BoxGeometry(),cache={};
function obj(geo,x,y,z,c){let m=new THREE.Object3D();m.geo=geo;m.m=mat(c);m.position.set(x,y,z);m.r=rig;g.add(m);return m}
function b(x,y,z,w,h,d,c,ry=0,rx=0,rz=0){let m=obj(cube,x,y,z,c);m.scale.set(w,h,d);m.rotation.set(rx,ry,rz,'YXZ');return m}
function cy(x,y,z,r,h,c,n=16,rt=r){let k=[n,rt/r].join('c'),m=obj(cache[k]??=new THREE.CylinderGeometry(rt/r,1,1,n),x,y,z,c);m.scale.set(r,h,r);return m}
function ball(x,y,z,w,h,d,c,n=16){let m=obj(cache['s'+n]??=new THREE.SphereGeometry(1,n,Math.max(6,n/2)),x,y,z,c);m.scale.set(w,h,d);return m}
function rod(p,q,r,c,n=10,r2=r){let a=V(...p),v=V(...q).sub(a),m=cy(...a.addScaledVector(v,.5).toArray(),r,v.length(),c,n,r2);m.quaternion.setFromUnitVectors(V(0,1,0),v.normalize());return m}
function ring(x,y,z,r,t,c,n=32,rx=pi/2,arc=tau){let m=obj(new THREE.TorusGeometry(r,t,6,n,arc),x,y,z,c);m.rotation.x=rx;return m}
function tube(pts,r,c,round=.2,n=10){let pp=pts.map(p=>V(...p)),path=new THREE.CurvePath();
let s=pp[0];for(let i=1;i<pp.length-1;i++){let p=pp[i],a=pp[i-1],d=pp[i+1],l=Math.min(round,.48*p.distanceTo(a),.48*p.distanceTo(d)),a1=p.clone().lerp(a,l/p.distanceTo(a)),d1=p.clone().lerp(d,l/p.distanceTo(d));path.add(new THREE.LineCurve3(s,a1));path.add(new THREE.QuadraticBezierCurve3(a1,p,d1));s=d1}path.add(new THREE.LineCurve3(s,pp.at(-1)));let vv=[];for(let p of path.curves)vv.push(...p.getPoints(p.isLineCurve3?1:5).slice(0,-1));vv.push(pp.at(-1));let curve=new THREE.CatmullRomCurve3(vv,false,'centripetal');curve.getPointAt=t=>curve.getPoint(t);curve.getTangentAt=t=>curve.getTangent(t);obj(new THREE.TubeGeometry(curve,vv.length-1,r,n,false),0,0,0,c)}
function light(x,y,z,c,size=.1){let l=ball(x,y,z,size,size*.78,size,c,8);lights.push([l,size])}
function save(name){root.updateMatrixWorld(true);let n=0,f=0;root.traverse(m=>{if(m.geo){n+=m.geo.attributes.position.count;f+=m.geo.index.count}});let a=new Float32Array(n*13),ix=new Uint32Array(f);let j=0,k=0,p=V(),u=V();root.traverse(m=>{if(!m.geo)return;let {position:P,normal:N,uv:U}=m.geo.attributes,M=m.matrixWorld,R=new THREE.Matrix3().getNormalMatrix(M),[c,h]=m.m,co=[c>>16,(c>>8)&255,c&255].map(v=>v/255),offset=j/13;for(let i=0;i<P.count;i++){p.fromBufferAttribute(P,i).applyMatrix4(M);u.fromBufferAttribute(N,i).applyNormalMatrix(R);a.set([p.x,p.y,p.z,u.x,u.y,u.z,...co,h,U?U.getX(i):0,U?U.getY(i):0,m.r],j);j+=13}for(let t of m.geo.index.array)ix[k++]=t+offset});
fs.writeFileSync(name+'.vert',Buffer.from(a.buffer));fs.writeFileSync(name+'.idx',Buffer.from(ix.buffer));fs.writeFileSync(name+'.json',JSON.stringify([lights.map(([l,s])=>[...l.getWorldPosition(V()).toArray(),s,...[16,8,0].map(x=>(l.m[0]>>x&255)/255),l.m[1]]),centers]));console.log(name,n,f/3,lights.length);root=g=new THREE.Group();lights=[];centers=[]}
function lamp(x,y,z,height=3,c=hot){cy(x,y+height/2,z,.043,height,iron,8);cy(x,y+height,z,.21,.15,iron,10,.11);light(x,y+height-.12,z,c,.145)}
function rail(x,y,z,L,dir=0){at(x,y,z,dir,()=>{for(let h of [.55,1.08])rod([-L/2,h,0],[L/2,h,0],.028,och,6);b(0,.1,0,L,.14,.035,och);let n=Math.ceil(L/1.65);for(let i=0;i<=n;i++)cy(-L/2+L*i/n,.54,0,.03,1.08,och,6)})}
function vessel(x,z,r,H,base=0,fine=true){at(x,base,z,0,()=>{
let n=fine?48:20;
cy(0,H/2,0,r,H,steel,n);ball(0,H,0,r,.51*r,r,al,n);
for(let y=.4;y<H;y+=fine?1.32:2.5)cy(0,y,0,r+.025,.067,al,n);
cy(0,1,0,r+.035,2,iron,n);cy(0,.24,0,r+.24,.48,con,n);
for(let y=4;y<H;y+=fine?6.5:9){
let l=r+1.04;cy(0,y-.12,0,l,.24,iron,n);cy(0,y+.045,0,l+.012,.1,och,n);
for(let h of [.59,1.1])ring(0,y+h,0,l-.05,.033,och,n);
for(let i=0;i<(fine?14:8);i++){let a=tau*i/(fine?14:8),q=l-.05;cy(sin(a)*q,y+.55,cos(a)*q,.031,1.1,och,6);if(fine&&!(i%2))rod([sin(a)*r,y-1.1,cos(a)*r],[sin(a)*q,y-.18,cos(a)*q],.065,iron,6)}
for(let i=0;i<(fine?3:1);i++)lamp(sin(i*2.15+.46)*(l-.22),y,cos(i*2.15+.46)*(l-.22),2.72,i==1?ice:hot)
if(fine)for(let a of [-.7,.7,1.6])at(0,y,0,a,()=>{let t=a<0?.33:.14;rod([0,1.23,r-.2],[0,1.23,r+.46],t,al,18);rod([0,1.23,r+.33],[0,1.23,r+.43],t*1.35,iron,18);if(a>0){b(0,1.23,r+.54,.31,.29,.26,blue);b(0,1.23,r+.679,.16,.069,.02,led)}})
}
let l=r+1.32;for(let t of [-.3,.3])cy(l,H/2,t,.046,H,iron,6);
for(let y=.45;y<H;y+=fine?.315:.65)rod([l,y,-.3],[l,y,.3],.03,al,6);
for(let y=2;y<H;y+=1.4)ring(l+.28,y,0,.441,.025,iron,10);
for(let t of [-.33,.33])cy(l+.568,H/2,t,.023,H,steel,6);
tube([[0,H,0],[0,H+2.3,0],[-r-1.65,H+2.3,0],[-r-1.65,3,0],[-r-4.1,3,0]],.315,al,.8,14);
for(let j of [-1,0,1]){let h=H-2.6-Math.abs(j)*4;let X=-r-1.48-j*.35;tube([[-.5,h,.5],[X,h,.82],[X,1.15+j*.42,.82],[X,1.15+j*.42,4.6]],.129,choose([steel,tin,iron]),.38,8);
for(let y=2;y<h;y+=5.5)cy(X,y,.82,.18,.12,iron,8)}
if(fine){for(let j=0;j<4;j++){let v=1.27+j*.15;at(0,0,0,v,()=>{cy(0,H/2,r+.25,.055,H,al,8);for(let y=2;y<H;y+=5)cy(0,y,r+.25,.094,.1,iron,8)})}
for(let j=0;j<7;j++)at(0,0,0,j*tau/7,()=>b(0,H/2,r,.022,H,.009,iron))}
cy(0,H+1,0,.065,1.8,coal);light(0,H+1.96,0,ruby,.15)
})}
function rack(x,y,z,L,rot=0,fine=false){at(x,y,z,rot,()=>{
for(let j=0;j<9;j++){let c=choose([al,iron,tin,steel,steel]);let h=y+(j%2?0:1.04),t=(j>>1)*.84-1.67,r=[.195,.132,.308,.21,.25][j%5];rod([-L/2,h,t],[L/2,h,t],r,c,12);
for(let k=-L/2+1;k<L/2;k+=fine?4:9){rod([k,h,t],[k+.122,h,t],r*1.21,iron,12);if(fine)rod([k+.13,h,t],[k+.18,h,t],r*1.2,al,12)}
if(fine){let k=j*2-8;rod([k,h,t],[k+.28,h,t],r+.005,choose([och,red,blue,navy]),12)}}
for(let k=-L/2+1;k<L/2;k+=5.25){for(let d of [-2.11,2.11]){b(k,y*.5+.5,d,.24,y+1.4,.22,iron);b(k,.32,d,.58,.64,.58,con);rod([k,y-1.75,d],[k,y-.3,d*.42],.105,steel,6);if(fine||rand()<.4)light(k,y-.59,d,hot,.108)}
for(let h of [y-.36,y+.68])b(k,h,0,.25,.225,4.78,iron)}
})}
function block(x,z,w,h,d){b(x,h*.5,z,w,h,d,choose([iron,con,navy,coal]));b(x,h,z,w+.32,.42,d+.32,coal);for(let t=2.8;t<h;t+=3.8){b(x,t,z+d*.5,w-.7,1.2,.2,black);for(let i=-w/2+1.3;i<w/2-.6;i+=2.4)if(rand()<.72)b(x+i,t,z+d*.5+.1,1.97,.78,.08,choose([warm,ice,[0x417588,2]]))}}
function frame(x,z,w,d,h){at(x,0,z,0,()=>{
for(let p of [d/2,-d/2])for(let q of [-w/2,0,w/2]){b(q,h/2,p,.26,h,.22,iron);b(q+.14,h/2,p,.07,h,.36,steel);b(q-.14,h/2,p,.07,h,.36,steel)}
for(let y=4;y<=h;y+=4){b(0,y-.22,0,w,.38,d,iron);rail(0,y,d/2,w);rail(w/2,y,0,d,pi/2);for(let s of [-1,1]){rod([s*w*.49,y-3.85,d/2],[0,y-.24,d/2],.109,steel,6);light(s*w*.35,y-.56,d/2,.5+rand()>.9?hot:ice,.16)}
for(let p of [-2,1.5]){rod([-w*.44,y+1.41,p],[w*.44,y+1.41,p],.82,steel,16);for(let s of [-1,1]){ball(s*w*.44,y+1.41,p,.3,.82,.82,al);b(s*w*.24,y+.39,p,.44,.78,1.25,con)}}
}
})}
function site(){
b(0,-.16,0,600,.28,600,[0x263640,4]);
for(let x of [-7,7]){b(x,0,0,2,.19,180,con);b(x*.878,.101,0,.12,.02,180,och);for(let z=-70;z<80;z+=12)lamp(x,.1,z,5.75,rand()>.7?ice:hot)}
for(let z=9;z<70;z+=5)b(0,0,z,.17,.01,2.3,0xb6b8a4);
vessel(0,0,2.16,39);for(let x of [-2,-1,0,1,2]){cy(x,0.53,3.8,.093,1.05,och);for(let y of [.37,.76])cy(x,y,3.8,.095,.16,black)};vessel(9,-7,1.45,25);vessel(-8,-11,1.79,31);
frame(16,3,9,7,16);frame(-16,0,10,7,12);frame(-9,-25,8,6,16);
rack(0,6,-5,62);rack(-11,5,4,58,pi/2,true);rack(11,5,9,60,pi/2,true);rack(0,6.6,16,42,0,true);
for(let x of [-1,1])for(let i=0;i<5;i++){let u=x*(3.28+i*.54);tube([[x,3.8+i*2.3,-.25],[u,3.8+i*2.3,-.25],[u,1+i*.7,6],[x*11,1+i*.7,6]],.176,choose([steel,tin,al]),.5)}
for(let j=0;j<12;j++){let x=choose([-1,1])*(22+rand()*43),z=rand()*65-47;vessel(x,z,rand()*1.28+1.2,12+rand()*32,0,false)}
for(let j=0;j<6;j++)vessel((j-2.5)*11,-39-rand()*12,1.61,18+rand()*22,0,false)
for(let i=0;i<42;i++){let x=(i%2?1:-1)*(29+rand()*85),z=rand()*130-100;if(i%3)block(x,z,8+rand()*17,5+rand()*13,10);else{cy(x,5,z,6,10,al,22);cy(x,10.03,z,6.19,.25,iron,22);cy(x,10.45,z,6,.68,con,22,.55);light(x,10.91,z,hot,.21)}}
for(let i=-5;i<=5;i++){block(i*21,-85,20,4+rand()*12,12);cy(i*21,15,-97,.92,30+rand()*7,steel);light(i*21,33,-97,ruby,.31)}
for(let i=0;i<170;i++)light(rand()*300-150,1+rand()*10,-104-rand()*45,choose([hot,ice,warm]),.14+rand()*.28)
save('yard')}
if(process.argv.includes('yard'))site();
function texture(){
if(process.argv.includes('--es'))return require('./screens.cjs')(rand,choose)
const cv=createCanvas(3072,3072),p=cv.getContext('2d');
if(process.env.FILM_GRAPHICS)require(process.env.FILM_GRAPHICS).bindText(p,'screens')
for(let h=0;h<16;h++){
p.save();p.translate(h%4*768,Math.floor(h/4)*768);p.scale(1,768/432);p.beginPath();p.rect(0,0,768,432);p.clip();
function rect(x,y,w,d,c){p.fillStyle=c;p.fillRect(x,y,w,d)}
function txt(a,x,y,f=18,c='#b7d8df',wh='bold'){p.font=wh+' '+f+'px DejaVu Sans';p.fillStyle=c;p.fillText(a,x,y)}
function ln(pts,c='#658e99',w=2){p.beginPath();p.lineWidth=w;p.strokeStyle=c;pts.forEach(([x,y])=>p.lineTo(x,y));p.stroke()}
let cy='#66ebea',ora='#ffb85b',gr='#97fba8';
rect(0,0,768,432,'#081826');rect(0,0,768,41,'#164054');
txt(['UNIT  07     /     DISTILLATION','TREND     /     7D','UNIT  07     /     UTILITIES','EAST QUAY    /    LABORATORY','CONSOLE  04     /     CONTROL','TREND     /     24 H','HISTORIAN    /    SAMPLES','SHIFT    /    STATUS','EAST QUAY','OPERATIONS','PT     701','TRIAL    /    RELEASE'][h]||'OPERATIONS     /     UNIT 07',18,28,21);
if(h===8||h===9){
rect(0,0,768,432,h==8?'#d9cab0':'#143349');txt(h==8?'EAST QUAY':'OPERATIONS',36,79,48,h==8?'#10283a':'#d7e4ea');
txt(h==8?'APPRENTICESHIP':'PROCESS  /  07',39,165,65,h==8?'#163352':ora);txt(h==8?'INDUCTION     /     MONDAY':'NIGHT SHIFT',39,248,44,h==8?'#203656':'#e6ebeb');rect(41,310,670,8,'#ec822c');txt(h==8?'08.00     /     Main gate':'EAST QUAY',40,380,34,h==8?'#163352':cy);
}else if(h==10){rect(0,0,768,432,'#173c41');txt('PT   701',50,97,66);txt('100.00',35,300,169,cy);txt('RELATIVE    /   %',38,385,38)}
else if(h==3&&process.argv.includes('waiting')){txt('FRIDAY    /   FINAL SAMPLE',40,109,26);txt('PENDING',35,244,117,ora);txt('AWAITING LAB RELEASE',42,336,31);rect(46,386,685,4,ora)}else if(h==3||h==11){txt(h==3?'YIELD    /   SAMPLE 029':'TRIAL MEAN   /   3 SHIFTS',42,113,26);txt(h==3?'67.14 %':'70.40 %',34,255,124,h==3?ora:gr);txt(h==3?'COST THRESHOLD     70.00 %':'PRODUCT PURITY     IN SPEC',44,336,31);rect(46,386,685,4,h==3?ora:gr)}
else if(h%4==0){for(let j of [0,1,2]){let x=96+j*221,y=101+Math.floor(rand()*56);ln([[x-40,334],[x+40,334],[x+40,75],[x+140,75],[x+140,261],[x+211,261]],'#80b4b8',4);rect(x,y,70,181,'#548c98');rect(x+5,y+5,60,171,'#14364a');for(let i=1;i<=8;i++)rect(x+5,y+20*i,60,3,cy);rect(x+95,150,90,35,'#132f3f');txt('T'+(700+j),x+101,176,19,ora);for(let t of [0,1,2]){rect(x+101,218+t*32,71,22,'#1a4d5b');txt((21+rand()*74).toFixed(2),x+106,236+32*t,17,gr)}}}
else if(h%4==1){for(let i=0;i<20;i++)rect(29+i*38,58,1,338,'#275166');for(let i=0;i<10;i++)rect(29,60+36*i,712,1,'#275166');for(let j=0;j<4;j++){ln(Array.from({length:240},(_,i)=>[29+i*3,98+j*71+18*sin(i*.067+j*.56)+13*rand()+12*cos(i*.13+j)+(i>180?-16:0)]),[cy,ora,gr,'#e294d1'][j],2.65)}}
else {for(let j=0;j<14;j++){rect(22,59+j*25,721,23,j%2?'#153349':'#183d51');txt('EQ  /  '+(700+j),30,77+j*25,15,cy);txt(choose(['COLUMN','FEED','TRANSFER','REFLUX','STEAM','PRODUCT'])+'    '+(j+1),164,77+j*25,15);txt((rand()*89+8).toFixed(3),398,77+j*25,16);rect(493,66+j*25,rand()*100+44,7,j%3?gr:ora);txt('AUTO',663,77+j*25,17)}}
p.restore()}
fs.writeFileSync('dials.png',cv.toBuffer('image/png'))}
function pivot(id,x,y,z){g.updateWorldMatrix(true,false);centers.push([id,...V(x,y,z).applyMatrix4(g.matrixWorld).toArray()]);rig=id}
function suit(female,helm,comm,ang=0){
let h=female?1.574:1.715;let skin=female?0xcf865e:0xc58565,hair=female?0x221912:0x3c2b21,cloth=female?0x193b55:0x233141,hi=0xe6e2b9;
let sh=female?.175:.20,body=female?.163:.188;
at(0,h,-.086,0,()=>{
cy(0,-.109,0,.064,.136,skin,24);
let rings=[[-.9,.8,.099],[-.81,1,.13],[-.76,1.055,.128],[-.71,.98,.12],[-.693,1.02,.12],[-.652,.962,.115],[-.567,.925,.126],[-.53,.975,.123],[-.49,.95,.128],[-.355,1,.142],[-.24,1.012,.118],[-.218,.957,.102],[-.178,.55,.079]];
function band([y,s,r],[Y,S,R],c){let m=cy(0,.5*(y+Y),0,s*body,Y-y,c,28,S*body);m.scale.z=.5*(r+R)}
for(let j=0;j<rings.length-1;j++)band(rings[j],rings[j+1],j==5?black:cloth);
for(let y of [-.492,-.55])band([y,1.017,.14],[y+.033,1.03,.14],hi);
cy(0,-.177,0,.112,.084,cloth,32,.093);cy(0,-.136,0,.095,.005,iron,32);
for(let j of [-1,1]){
b(.083*j,-.321,.125,.116,.118,.026,cloth,0,0,.018*j);b(.083*j,-.286,.143,.12,.038,.007,0x243b4c);ball(.083*j,-.296,.148,.005,.005,.004,al);
for(let u of [-1,1]){b(j*.117,-.305,u*.105,.042,.25,.016,hi,0,-u*.216,.036*j)}
let x=j*.09;cy(x,-.95,0,.094,.55,cloth,20,.102);cy(x,-1.23,.012,.084,.09,cloth);cy(x,(-h+.126-1.225)/2,.01,.075,h-.126-1.225,cloth,20,.088);cy(x,-h+.177,0,.083,.045,hi);ball(x,-h+.073,.042,.086,.084,.16,black);
let A=[j*sh,-.26,0],B=[j*(sh+.054),-.559,.065],C=comm&&j==1?[.155,-.157,.217]:helm?[j*(sh+.027),-.79,.19]:[j*(sh-.036),-.562,.35];
if(comm&&j===1)B=[.266,-.395,.235];
ball(...A,.079,.077,.089,cloth);rod(A,B,.077,cloth,20,.065);ball(...B,.069,.069,.074,cloth);
let pt=(a,b,t)=>a.map((v,k)=>v*(1-t)+b[k]*t);
for(let t of [.235,.4])rod(pt(A,B,t),pt(A,B,t+.103),.078,hi,18);
rod(B,C,.067,cloth,20,.045);rod(pt(B,C,.9),C,.048,navy,14);let D=comm&&j==1?[.136,-.092,.213]:[C[0],C[1]-(helm?.056:.016),C[2]+(helm?.036:.057)];
ball(...D,.046,.048,.066,helm?coal:skin);
for(let u=0;u<4;u++)ball(D[0]+j*(u-1.5)*.016,D[1]-.015,D[2]+.044,.0095,.016,.047-u*.003,helm?black:skin,10);
if(comm&&j==1){b(.123,-.079,.208,.068,.168,.05,black,-.34,0,-.17);cy(.133,.06,.215,.005,.122,coal);for(let u=0;u<7;u++)b(.12,-.008-u*.006,.235,.044,.002,.003,iron);light(.12,-.021,.239,ruby,.003)}}
b(0,-.404,.135,.012,.405,.009,black);b(.067,-.362,.154,.091,.052,.006,[0xffffff,19]);
pivot(female?1:2,0,0,0);
at(0,0,0,ang,()=>{
let hum=require(female?'./female.json':'./male.json'),[ex,ey,ez]=hum.joints['joint-l-eye'];let verts=hum.vertices.map(([x,y,z])=>[x*.105,(y-ey)*.105,(z-ez)*.105+.086]);
let geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(verts.flat(),3));geo.setIndex(hum.faces.filter(f=>f.every(i=>verts[i][1]>-.15)).flat());geo.computeVertexNormals();let ff=Array.from(geo.index.array),main=[],cap=[];
for(let i=0;i<ff.length;i+=3){let f=ff.slice(i,i+3);let [x,y,z]=verts[f[0]];((y>.061||z<-.031&&y>-.054||y>.026&&z<.053)?cap:main).push(...f)}
geo.setIndex(main);obj(geo,0,0,0,skin);let cg=geo.clone();cg.setIndex(cap);obj(cg,0,0,0,hair);
for(let j of [-1,1]){
let x=j*ex*.105;
ball(x,0,.086,.012,.012,.012,0xbfb8a5);ball(x,0,.0975,.006,.006,.002,0x28190e);ball(x,0,.0985,.003,.003,.002,black);
tube([[x*.52,.021,.113],[x,.024,.111],[x*1.65,.018,.098]],.0033,hair,.016,8);
tube([[j*.003,.011,.133],[j*.057,.011,.115],[j*.082,.011,.074],[j*.084,.012,.006],[j*.08,-.016,-.025]],.0033,coal,.01,8);
tube([[j*.009,.01,.133],[j*.021,-.023,.131],[j*.056,-.021,.114],[j*.079,.01,.08]],.00155,al,.012,6);
b(j*.083,.012,.046,.006,.009,.048,black);
ball(j*.066,.017,-.011,.012,.068,.056,hair)
}
ball(0,.022,-.015,.082,.102,.083,hair,32);ball(0,-.013,-.041,.072,.062,.047,hair,32);ball(0,.068,.01,.081,.059,.085,hair,28);
if(female){ball(0,-.042,-.041,.076,.089,.056,hair,24);ball(0,-.101,-.099,.054,.057,.061,hair,24);cy(0,-.12,-.098,.041,.018,black);ball(0,-.182,-.104,.043,.071,.036,hair,20)}
else{for(let j of [-1,1])ball(j*.07,-.002,-.007,.009,.047,.044,hair)}
if(helm){
let white=0xe4eeed;
let capShell=obj(new THREE.SphereGeometry(1,40,18,0,tau,0,pi/2),0,.046,.006,white);capShell.scale.set(.103,.108,.13);let m=cy(0,.041,.023,.114,.009,white,48,.107);m.scale.z=.153;
let h=cy(0,.062,.007,.105,.017,0x265873,48,.103);h.scale.z=.131;
for(let j of [-1,0,1]){ball(j*.032,.101,.005,.013,.055-Math.abs(j)*.007,.095,white,18);if(j)b(j*.101,.057,-.012,.016,.022,.066,white)}
}
});rig=0
})}
function display(x,y,z,w,h,m,ang=0){at(x,y,z,ang,()=>{b(0,0,0,w+.037,h+.038,.054,black);obj(new THREE.PlaneGeometry(w,h),0,0,.029,[0xffffff,m]);b(.45*w,-h/2-.01,.028,.009,.004,.004,led)})}
function desk(){
b(0,-.025,0,18,.048,16,[0x233442,4]);b(0,3.54,0,14,.075,12,coal)
for(let x of [-6.31,6.31]){
b(x,1.76,0,.09,3.55,12,iron);
for(let z=-5;z<=5;z++)at(x*.953,0,z,x>0?-pi/2:pi/2,()=>{b(0,1.4,0,.96,2.77,.27,coal);for(let y=.4;y<2.61;y+=.18){b(0,y,.145,.92,.16,.08,iron);b(0,y,.19,.85,.121,.023,black);for(let k=0;k<6;k++)b(k*.037-.378,y,.212,.021,.013,.008,choose([ice,warm,led,navy]))}light(.316,2.59,.224,hot,.021)})}
for(let j=-5;j<=5;j++){b(j*1.05,3.49,0,.041,.054,11,iron);for(let s of [-1,1]){b(j*1.05,3.459,s*2.7,.67,.025,.166,j%2?ice:warm);light(j*1.05,3.39,s*2.7,j%2?ice:hot,.072)}}
for(let x=-5;x<=5;x++)for(let j of [-1,1]){b(x,1.75,5.25*j,1.015,3.5,.06,0x142535);b(x+.5,1.75,5.25*j,.05,3.5,.11,iron);if(j==-1)for(let y of [.98,2.18])display(x*1.08,y+.47,-5.1,1.052,.73,10+Math.abs(x)%3)}
for(let s of [-1,1])for(let x=-4;x<=4;x+=2)at(x,0,3.44*s,s>0?pi:0,()=>{b(0,.98,0,2,.073,.95,iron);for(let j of [-1,1]){display(j*.46,1.32,0,.855,.54,choose([10,11,12,14,15,16,17]));b(j*.46,.74,0,.44,1,.28,coal)}b(0,.48,-.35,1.7,.89,.06,navy)})
b(0,1.075,0,7.44,.092,1.067,iron);b(0,1.13,0,7.46,.022,1.07,0x303f46);b(0,.566,-.35,7,.98,.06,coal);b(0,1.074,.523,7.45,.025,.04,al);
for(let j=-4;j<=4;j++){let x=j*.78;
b(x,1.573,-.18,.065,.93,.062,coal);b(x,1.16,-.18,.32,.022,.271,coal);
display(x,1.43,-.046,.727,.418,[12,11,10,14,process.argv.includes("end")?21:13,11,12,15,16][j+4]);display(x,1.915,-.066,.727,.418,[11,14,15,12,10,17,16,11,12][j+4]);
if(j!=0){b(x,1.155,.313,.44,.026,.162,black);
for(let u=0;u<5;u++)for(let i=-8;i<=8;i++){b(x+i*.024,1.174,.268+u*.026,.022,.017,.023,u==0&&i>4?red:coal);b(x+i*.024,1.183,.268+u*.026,.006,.0007,.002,al)}
ball(x+.287,1.168,.352,.031,.023,.061,black);
}for(let i=0;i<3;i++)b(x-.263,1.156,.22+i*.035,.024,.017,.024,i===0?led:och)}
for(let x of [-1.23,.425,1.25]){cy(x,1.216,.304,.041,.151,navy,32,.047);ring(x,1.292,.304,.045,.003,al);cy(x,1.29,.304,.043,.003,black,32);cy(x,1.221,.304,.046,.009,och,32)}
at(.155,1.148,.347,-.088,()=>{b(0,0,0,.211,.012,.144,0xb6b8bf);let m=obj(new THREE.PlaneGeometry(.207,.142),0,.007,0,[0xffffff,18]);m.rotation.x=-pi/2;rod([-.122,.014,-.058],[-.123,.013,.076],.006,black)});
at(-.68,0,.897,pi-.16,()=>suit(true,false,false));at(.71,0,.908,pi+.135,()=>suit(false,false,false));
for(let x of [-1.73,1.65,2.55]){at(x,1.167,.188,0,()=>{cy(0,.035,0,.104,.026,0xe7eeed);ball(0,.042,0,.091,.098,.112,0xedf3ee);cy(0,.059,0,.097,.012,navy)})}
save(process.argv.includes('end')?'result':'room')}
if(process.argv.includes('room')){texture();desk()}
function sensor(){
let k=.094;rod([0,0,-.57],[0,0,.03],.064,al,24);
for(let z of [-.235,-.18])rod([0,0,z],[0,0,z+.032],.123,steel,28)
for(let i=0;i<8;i++){let x=.098*cos(i*pi/4),y=.098*sin(i*pi/4);rod([x,y,-.248],[x,y,-.13],.013,iron,6);rod([x,y,-.15],[x,y,-.128],.018,al,6)}
cy(0,.122,0,.035,.23,iron,16);b(0,.178,0,.122,.061,.092,al);cy(0,.218,0,.04,.05,iron,8);
for(let x of [-.043,.043])cy(x,.2,0,.014,.049,iron,6);
for(let x of [-.13,.13]){rod([x,.32,0],[0,.32,0],.035,blue,16);rod([x,.32,0],[x*1.14,.32,0],.022,steel,8)}
rod([0,.32,-.087],[0,.32,.053],k,blue,32);rod([0,.32,.052],[0,.32,.063],.089,iron,36);ring(0,.32,.061,.082,.008,al,40,0);
obj(new THREE.PlaneGeometry(.138,.083),0,.32,.0636,[0xffffff,20]);b(0,.381,.064,.043,.01,.004,al);
for(let i of [-1,0,1])ball(i*.028,.265,.064,.007,.007,.003,iron,10);tube([[-.145,.32,0],[-.215,.32,0],[-.215,-.26,0],[-.27,-.26,-.32],[-.27,-1.23,-.32]],.011,black,.058,8);
rod([0,0,0],[0,0,.097],.028,iron,12);ring(0,0,.114,.069,.009,red,20,0);for(let i=0;i<3;i++){let x=.069*cos(i*tau/3),y=.069*sin(i*tau/3);rod([0,0,.106],[x,y,.11],.007,red,8)}}
function deck(end){
b(0,-.099,0,6,.177,4.2,iron);for(let z=-2;z<2;z+=.041)b(0,0,z,6,.024,.016,steel);for(let i of [-1,1]){rail(0,0,i*1.95,6);rail(i*2.97,0,0,4,pi/2)}
at(-2.66,-13,-.36,0,()=>{cy(0,16,0,1.722,33,al,72);for(let i=0;i<32;i++)cy(0,i,0,1.741,.044,steel,64);
for(let j=0;j<20;j++)at(0,0,0,j*tau/20,()=>{b(0,16,1.724,.018,33,.014,steel);for(let y=13;y<=15;y+=.25)ball(0,y,1.738,.007,.007,.005,iron,8)})});
for(let i=0;i<4;i++){let x=-1.52+i*.36,z=-1.064-i*.16;cy(x,1,z,.144,20,al,24);for(let y=0;y<4;y+=.92){cy(x,y+.046,z,.164,.052,iron,24);cy(x,y-.018,z,.159,.044,iron,24);cy(x,y+.244,z,.147,.097,i%2?och:blue,24)}}
for(let j=0;j<3;j++)at(-.63,1.055+j*.66,.14,pi*.292,()=>sensor());
for(let j=0;j<3;j++){cy(-.57,1,1.4+j*.139,.042,15,al);cy(-.57,1.23,1.4+j*.139,.049,.12,och)}
at(.28,0,.06,end?pi:-.66,()=>suit(true,true,!end,-.06));
if(end)at(1.05,0,-.289,pi+.22,()=>suit(false,true,false,.08))
lamp(2.84,0,-1.89,2.88,hot);
for(let x of [-9,9,23])vessel(x,-19+rand()*2,1.54,16+rand()*10,-12,false);
vessel(6,16,2.1,29,-12,false);if(!end)frame(3,-9,9,5,12);else{vessel(2.2,-28,1.58,18,-13,false);vessel(18,-22,2.4,23,-14,false);rack(0,-3.5,-6,32,0);};rack(14,3,-4,36,pi/2);
for(let j=0;j<5;j++)at(0,-15,0,0,()=>block(j*13-18,-43,12,10+rand()*6,13));
for(let i=0;i<178;i++)light(rand()*68-31,rand()*7-5,(rand()>.21?-1:1)*(9+rand()*19),choose([ice,warm,hot]),.039+rand()*.125)
save(end?'home':'deck')}
if(process.argv.includes('deck')){deck(false);deck(true)}

if(process.argv.includes('--displays-only'))texture()
