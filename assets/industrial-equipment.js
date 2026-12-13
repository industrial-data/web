// Original Three.js schematics. Dimensions and layouts are illustrative.
function buildIndustrialEquipment(scene, paper, inputs, {mesh}) {
  const tau = 2 * Math.PI;
  const up = new THREE.Vector3(0, 1, 0);
  const model = new THREE.Group();
  scene.add(model);
  model.rotation.set(.19, -.26, 0);
  model.scale.setScalar(.60);
  model.position.set(3.12, paper==='batch' ? -1.13 : -1.32, 0);
  const liquidColour=0x5fffe3, vapourColour=0xffb358;
  const motion=[];

  scene.add(new THREE.HemisphereLight(0xfffaf0, 0x7b9294, 1.65));
  const sun = new THREE.DirectionalLight(0xfff0dc, 2.45);
  sun.position.set(-5, 7, 5);
  const rim = new THREE.DirectionalLight(0xb9e8ff, 1.25);
  rim.position.set(5, 3, -4);
  scene.add(sun, rim);

  const enamel = (color, shine = 35) => new THREE.MeshPhongMaterial({
    color, specular: 0x949c9a, shininess: shine, side: THREE.DoubleSide
  });
  const shell = enamel(0xb0bec0, 75), seams = enamel(0x677a7c, 55);
  const frame = enamel(0x394d51), deck = enamel(0x879a98);
  const blue = enamel(0x255879), teal = enamel(0x307b79), gold = enamel(0xd38c24);
  const copper = enamel(0xad6742), dark = enamel(0x293d41), cake = enamel(0xbe915e, 10);
  // A soft sky and ground reflection keeps the metal readable on both sides.
  const reflectionFace = document.createElement('canvas');
  reflectionFace.width = reflectionFace.height = 96;
  const brush = reflectionFace.getContext('2d');
  const sky = brush.createLinearGradient(0,0,0,96);
  for (const [stop,color] of [[0,'#e3eff5'],[.40,'#b9c9cf'],[.53,'#fcfff9'],[.57,'#879b9b'],[.74,'#40565b'],[1,'#93a29b']]) {
    sky.addColorStop(stop,color);
  }
  brush.fillStyle=sky; brush.fillRect(0,0,96,96);
  const reflection = new THREE.CubeTexture(Array(6).fill(reflectionFace));
  reflection.colorSpace=THREE.SRGBColorSpace; reflection.needsUpdate=true;
  for (const material of [shell,seams]) {
    material.envMap=reflection; material.combine=THREE.MixOperation; material.reflectivity=.28;
  }
  scene.userData.equipmentReflection=reflection;
  const pipes={liquid:enamel(0x219e97),gas:enamel(0xe9923e)};
  const unitBox = new THREE.BoxGeometry(), unitCylinder = new THREE.CylinderGeometry(1, 1, 1, 36);
  const unitBall = new THREE.SphereGeometry(1, 28, 16);
  const vec = a => new THREE.Vector3(...a);
  const group = (parent, x, y, z) => {
    const g = new THREE.Group();
    g.position.set(x,y,z);
    parent.add(g);
    return g;
  };
  function box(g, material, x,y,z, w,h,d) {
    const item = mesh(g, unitBox, material, x,y,z);
    item.scale.set(w,h,d);
    return item;
  }
  function barrel(g, material, x,y,z, r,h) {
    const item = mesh(g, unitCylinder, material, x,y,z);
    item.scale.set(r,h,r);
    return item;
  }
  function oval(g, material, x,y,z, rx,ry,rz) {
    const item = mesh(g, unitBall, material, x,y,z);
    item.scale.set(rx,ry,rz);
    return item;
  }
  function rod(g, material, a, b, radius) {
    const delta = vec(b).sub(vec(a));
    const item = barrel(g, material, ...vec(a).addScaledVector(delta,.5).toArray(), radius, delta.length());
    item.quaternion.setFromUnitVectors(up, delta.normalize());
    return item;
  }
  const rings=new Map();
  function ring(g, material, x,y,z, r, thickness) {
    const key=r+':'+thickness;
    if(!rings.has(key))rings.set(key,new THREE.TorusGeometry(r, thickness, 7, 48));
    const shape = rings.get(key);
    const item = mesh(g, shape, material, x,y,z);
    item.rotation.x = Math.PI / 2;
    return item;
  }
  // Round the corners of orthogonal process piping without cutting through vessels.
  function pipe(g, coordinates, radius = .052, material = shell) {
    const points = coordinates.map(vec);
    const path = new THREE.CurvePath();
    let start = points[0];
    points.slice(1,-1).forEach((corner, index) => {
      const before = points[index], after = points[index+2];
      const bend = Math.min(2.2 * radius, corner.distanceTo(before)/3, corner.distanceTo(after)/3);
      const entry = corner.clone().addScaledVector(before.clone().sub(corner).normalize(), bend);
      const exit = corner.clone().addScaledVector(after.clone().sub(corner).normalize(), bend);
      path.add(new THREE.LineCurve3(start, entry));
      path.add(new THREE.QuadraticBezierCurve3(entry, corner, exit));
      start = exit;
    });
    path.add(new THREE.LineCurve3(start, points.at(-1)));
    mesh(g, new THREE.TubeGeometry(path, points.length*14, radius, 10, false), material);
    return path;
  }
  // Arc-length sampling gives a constant speed through both straight runs and elbows.
  // Distances are schematic. Neither marker count nor speed represents a measured rate.
  function stream(path, gas=false, speed=.95, radius=.077, colour=gas?vapourColour:liquidColour) {
    const length=path.getLength(), n=Math.max(1,Math.round(length/1.48));
    const material=new THREE.MeshBasicMaterial({color:colour});
    const marks=Array.from({length:n},()=>mesh(model,unitBall,material));
    motion.push(seconds=>{
      marks.forEach((mark,i)=>{
        const u=(i/n+seconds*speed/length)%1;
        mark.position.copy(path.getPointAt(u));
        mark.quaternion.setFromUnitVectors(up,path.getTangentAt(u));
        mark.scale.set(radius,radius*1.65,radius).multiplyScalar(Math.min(1,u*22,(1-u)*22));
      });
    });
  }
  function vessel(g, x,y,z, radius, length, horizontal = false) {
    const body = group(g, x,y,z);
    if (horizontal) body.rotation.z = Math.PI / 2;
    barrel(body, shell, 0,0,0, radius,length);
    for (const sign of [-1,1]) {
      oval(body, shell, 0,sign*length/2,0, radius,radius*.48,radius);
      ring(body, seams, 0,sign*length/2,0, radius,.018);
    }
    return body;
  }
  function ladder(g,x,z,bottom,top) {
    for (const xx of [x-.11,x+.11]) rod(g,seams,[xx,bottom,z],[xx,top+.15,z],.024);
    for (let h=bottom+.08;h<top;h+=.20) rod(g,frame,[x-.11,h,z],[x+.11,h,z],.018);
  }
  function supports(g, x, z, width, depth, height) {
    for(const xx of [x-width/2,x+width/2]) for(const zz of [z-depth/2,z+depth/2]) {
      box(g,frame,xx,height/2,zz,.075,height,.085);
      box(g,seams,xx,.035,zz,.21,.07,.19);
    }
    for(const zz of [z-depth/2,z+depth/2]) {
      rod(g,frame,[x-width/2,.12,zz],[x+width/2,height-.1,zz],.028);
      box(g,frame,x,height,zz,width+.15,.11,.08);
    }
  }
  function flange(g,x,y,z,r,axis='z') {
    const part=group(g,x,y,z);
    if(axis==='z')part.rotation.x=Math.PI/2;
    if(axis==='x')part.rotation.z=Math.PI/2;
    barrel(part,seams,0,0,0,r,.067);
    for(let i=0;i<8;i++){
      const angle=i*tau/8;
      barrel(part,dark,Math.cos(angle)*r*.8,.045,Math.sin(angle)*r*.8,r*.09,.035);
    }
    return part;
  }
  // The cutaway faces the camera throughout the small orbit. Dark steel inside
  // keeps rising bubbles distinct from the liquid and the polished outer skin.
  function trayColumn(g,x,z) {
    const t=group(g,x,0,z), r=.665, base=.60, top=4.72, low=1.38, high=3.96;
    const steel=enamel(0x688594,58);
    const lining=new THREE.MeshLambertMaterial({color:0x102632,side:THREE.DoubleSide});
    const edge=enamel(0xa6c8cf,48), grating=enamel(0x344c58);
    const water=new THREE.MeshPhongMaterial({color:0x10615e,specular:0x317979,shininess:45});
    const rail=enamel(0xdc9126);
    barrel(t,frame,0,.33,0,r*.98,.66);
    barrel(t,seams,0,.06,0,r*1.14,.095);
    for(let i=0;i<16;i++){
      const a=i*tau/16, xx=Math.cos(a), zz=Math.sin(a);
      barrel(t,dark,xx*r*1.06,.132,zz*r*1.06,.031,.067);
      if(i%2===0)box(t,steel,xx*r,.22,zz*r,.07,.29,.12).rotation.y=Math.PI/2-a;
    }
    for (const [a,b] of [[base,low],[high,top]]) barrel(t,steel,0,(a+b)/2,0,r,b-a);
    for (const y of [base,top]) oval(t,steel,0,y,0,r,r*.49,r);
    for (const y of [base,low,high,top]) {
      ring(t,frame,0,y,0,r+.01,.029);
      ring(t,edge,0,y+.024,0,r+.025,.011);
    }
    const opening=1.45;
    mesh(t,new THREE.CylinderGeometry(r,r,high-low,64,1,true,opening,tau-2*opening),
      lining,0,(low+high)/2,0);
    for(const sign of [-1,1]) {
      const xx=sign*Math.sin(opening)*r, zz=Math.cos(opening)*r;
      box(t,steel,xx,(low+high)/2,zz,.059,high-low,.085);
      box(t,edge,xx,(low+high)/2,zz+.05,.025,high-low,.016);
    }

    // Liquid crosses each perforated deck, overflows a weir and drains to
    // the next tray on alternating sides. The top tray receives reflux at right.
    const stages=6, pitch=.401, first=1.565, trayRadius=r-.045, angle=.78;
    const weir=trayRadius*Math.cos(angle), span=2*trayRadius*Math.sin(angle);
    const profile=new THREE.Shape();
    profile.absarc(0,0,trayRadius,angle,tau-angle,false);
    profile.closePath();
    const plate=new THREE.ExtrudeGeometry(profile,{depth:.032,bevelEnabled:false,curveSegments:20});
    plate.rotateX(-Math.PI/2);
    const moving=new THREE.Object3D();
    function particles(count,color) {
      const batch=new THREE.InstancedMesh(new THREE.SphereGeometry(1,10,7),
        new THREE.MeshBasicMaterial({color}),count);
      batch.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      batch.frustumCulled=false;
      t.add(batch);
      return batch;
    }
    function marker(batch,i,x,y,z,w,h,d) {
      moving.position.set(x,y,z);
      moving.scale.set(w,h,d);
      moving.updateMatrix();
      batch.setMatrixAt(i,moving.matrix);
    }
    const bubbles=particles(stages*9,vapourColour), current=particles(stages*4,liquidColour);
    for(let i=0;i<stages;i++){
      const y=first+i*pitch, side=i%2?-1:1;
      const tray=group(t,0,y,0);
      tray.rotation.y=i%2*Math.PI;
      mesh(tray,plate,steel);
      mesh(tray,plate,water,0,.034,0);
      box(tray,edge,weir,-.111,0,.03,.36,span*.74);
      box(tray,water,weir+.064,-.096,0,.084,.324,span*.57);
      rod(tray,edge,[weir,.068,-span/2],[weir,.068,span/2],.013);
      // The hole pattern is visible at the front of the liquid surface.
      for(let j=-2;j<=2;j++){
        barrel(t,lining,j*.145,y+.067,.36,.043,.005);
        barrel(t,lining,j*.145,y+.067,-.12,.043,.005);
      }
      box(t,steel,-side*.54,y-.036,.07,.17,.052,.25);
    }
    motion.push(seconds=>{
      for(let i=0;i<stages;i++){
        const side=i%2?-1:1, level=first+i*pitch;
        for(let j=0;j<9;j++){
          const u=(seconds*(.89+.08*(j%4))+j*.38197+i*.27)%1;
          const radius=(.023+.012*(j%3))*Math.min(1,u*7,(1-u)*7);
          const x=((j%5)-2)*.145+.028*Math.sin(6*u+j);
          marker(bubbles,i*9+j,x,level+.072+u*(pitch-.075),j<5?.31:-.1,radius,radius*1.17,radius);
        }
        // Downward speed increases after the liquid clears the lip.
        for(let j=0;j<4;j++){
          const u=(seconds*.51+j*.25+i*.12)%1, fall=Math.max(0,(u-.72)/.28);
          const xx=side*(u<.72 ? -.49+.93*u/.72 : .44+.095*Math.sin(fall*Math.PI/2));
          marker(current,i*4+j,xx,level+.087-pitch*fall*fall,.263,
            .071-.039*fall,.021+.043*fall,.032);
        }
      }
      bubbles.instanceMatrix.needsUpdate=true;
      current.instanceMatrix.needsUpdate=true;
    });

    // Recessed access covers, service platforms and the ladder cage stay
    // outside the exposed tray section.
    for(const y of [.803,4.418]){
      rod(t,steel,[0,y,r-.06],[0,y,r+.09],.165);
      flange(t,0,y,r+.1,.194);
      rod(t,dark,[0,y,r+.135],[0,y,r+.15],.121);
      rod(t,steel,[0,y,r+.15],[0,y,r+.162],.092);
    }
    const outer=r+.24;
    for(const height of [.979,4.017]){
      const walk=mesh(t,new THREE.RingGeometry(r,outer,56),grating,0,height,0);
      walk.rotation.x=-Math.PI/2;
      for(const lift of [0,.16,.32])ring(t,lift===0?frame:rail,0,height+lift,0,outer,lift===0?.032:.014);
      for(let i=0;i<14;i++){
        const a=tau*i/14, xx=Math.cos(a), zz=Math.sin(a);
        rod(t,rail,[xx*outer,height,zz*outer],[xx*outer,height+.32,zz*outer],.012);
        if(i%2===0)rod(t,frame,[xx*r,height-.18,zz*r],[xx*outer,height,zz*outer],.022);
      }
    }
    const lx=-outer-.032;
    ladder(t,lx,.04,.06,4.18);
    for(let i=0;i<6;i++) {
      const y=1.47+.465*i;
      ring(t,seams,lx,y,.04,.17,.012);
      rod(t,frame,[lx,y,.04],[-r,y,.04],.019);
    }
    for(const offset of [-.17,.17])rod(t,seams,[lx,1.47,.04+offset],[lx,3.80,.04+offset],.011);
  }
  function exchanger(g,x,y,z,length=1.35,r=.22) {
    const body=vessel(g,x,y,z,r,length,true);
    for(const sign of [-1,1]) {
      barrel(body,seams,0,sign*(length/2-.08),0,r*1.12,.08);
      barrel(body,teal,0,sign*(length*.27),r*.1,r*.97,.045);
      rod(g,teal,[x+sign*length*.28,y+.06,z],[x+sign*length*.28,y+r+.17,z],.052);
      flange(g,x+sign*length*.28,y+r+.17,z,.085,'y');
    }
    return body;
  }
  function motor(g,x,y,z,length,r) {
    rod(g,blue,[x-length/2,y,z],[x+length/2,y,z],r);
    for(let xx=x-length*.35;xx<=x+length*.35;xx+=length*.12) {
      rod(g,blue,[xx-.015,y,z],[xx+.015,y,z],r*1.1);
    }
    box(g,blue,x,y+r,z,length*.33,.12,r*1.2);
  }
  function pump(g,x,y,z) {
    box(g,frame,x+.20,y-.17,z,.9,.09,.43);
    oval(g,teal,x,y,z,.22,.21,.17);
    motor(g,x+.44,y,z,.45,.12);
    rod(g,shell,[x+.1,y,z],[x+.29,y,z],.075);
  }
  function foundation(g, w, d) {
    box(g,deck,0,-.10,0,w,.19,d);
    for(const z of [-d/2+.1,d/2-.1])box(g,frame,0,-.19,z,w-.22,.09,.12);
  }
  function shadow(g,x,z,rx,rz) {
    const tile=document.createElement('canvas');
    tile.width=tile.height=64;
    const ctx=tile.getContext('2d');
    const shade=ctx.createRadialGradient(32,32,1,32,32,32);
    shade.addColorStop(0,'rgba(22,39,40,.55)');
    shade.addColorStop(.6,'rgba(22,39,40,.32)');
    shade.addColorStop(1,'rgba(22,39,40,0)');
    ctx.fillStyle=shade; ctx.fillRect(0,0,64,64);
    const material=new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(tile),transparent:true,depthWrite:false});
    const o=mesh(g,new THREE.PlaneGeometry(rx*2.7,rz*2.7),material,x,.014,z);
    o.rotation.x=-Math.PI/2;
  }
  function distillation() {
    foundation(model,7.85,2.25);
    shadow(model,-1.05,.1,1.04,.84); shadow(model,1.75,0,1.18,.52);
    trayColumn(model,-1.05,0);

    // Keep the front of the receiver clear. The braces sit behind its level glass.
    const rack=group(model,1.76,0,0);
    for(const x of [-.89,.89]){
      for(const z of [-.5,.5]){
        box(rack,frame,x,1.74,z,.077,3.48,.085);
        box(rack,seams,x,.046,z,.21,.092,.21);
      }
      rod(rack,frame,[x,.14,-.5],[x,1.14,.5],.028);
      rod(rack,frame,[x,2.46,.5],[x,3.39,-.5],.028);
    }
    for(const h of [1.14,3.43]) {
      box(rack,frame,0,h,0,1.97,.108,1.12);
      box(rack,seams,0,h+.062,0,2.01,.026,1.16);
      for(const sign of [-1,1])rod(rack,frame,[sign*.89,h-.34,.5],[sign*.57,h,.5],.029);
    }
    for(const sign of [-1,1]) {
      rod(rack,seams,[sign*.89,1.19,-.5],[-sign*.89,3.39,-.5],.027);
      box(rack,frame,sign*.50,1.43,0,.115,.45,.6);
      box(rack,frame,sign*.50,3.58,0,.115,.18,.38);
    }
    exchanger(rack,0,3.89,0,1.5,.273);
    const drum=vessel(rack,0,1.92,0,.372,1.34,true);
    for(const sign of [-1,1])barrel(drum,seams,0,sign*.50,0,.388,.046);
    box(rack,frame,.26,1.92,.379,.135,.58,.055);
    box(rack,shell,.26,1.92,.41,.062,.5,.018);
    box(rack,pipes.liquid,.26,1.81,.427,.068,.28,.015);
    for(let i=0;i<5;i++)box(rack,seams,.37,1.74+.09*i,.406,.055,.015,.022);
    pump(model,1.60,.26,.18);
    supports(model,-2.93,.19,.72,.44,.62);
    exchanger(model,-2.93,.92,.19,1.05,.23);

    // Overhead vapour → total condenser → drum → pump → reflux / distillate.
    const gas=pipes.gas, liquid=pipes.liquid;
    stream(pipe(model,[[-1.05,4.98,0],[-1.05,5.35,0],[.46,5.35,0],[.46,3.89,0],[1.02,3.89,0]],.069,gas),true,1.35,.098);
    stream(pipe(model,[[2.50,3.89,0],[3.1,3.89,0],[3.1,2.74,0],[1.78,2.74,0],[1.78,2.26,0]],.054,liquid));
    stream(pipe(model,[[1.76,1.55,0],[1.76,.83,0],[1.21,.83,0],[1.21,.26,.18],[1.60,.26,.18]],.05,liquid));
    pipe(model,[[1.60,.42,.18],[1.60,.61,.65]],.05,liquid);
    stream(pipe(model,[[1.60,.61,.65],[.24,.61,.65],[.24,3.82,.65],[.24,3.82,0],[-.44,3.82,0]],.05,liquid));
    stream(pipe(model,[[1.60,.61,.65],[3.83,.61,.65]],.049,liquid));
    stream(pipe(model,[[-3.9,2.54,0],[-1.64,2.54,0]],.061,seams),false,.90,.082,0xeaf8ff);

    // Sump draw to a partial reboiler. Bottoms leave on the liquid side.
    stream(pipe(model,[[-1.05,.49,0],[-1.05,.31,0],[-2.2,.31,0],[-2.2,.92,.19],[-2.4,.92,.19]],.05,liquid));
    stream(pipe(model,[[-2.93,1.14,.19],[-2.93,1.46,.19],[-1.64,1.46,.19]],.058,gas),true);
    stream(pipe(model,[[-3.45,.92,.19],[-3.71,.92,.19],[-3.71,.31,0],[-3.9,.31,0]],.05,liquid));

    // Couplings, gauges and valve stems use the same local pipe axes as the lines.
    for(const [x,y,z,axis] of [[-1.05,5.11,0,'y'],[.46,4.47,0,'y'],[.8,3.89,0,'x'],
      [2.78,3.89,0,'x'],[3.1,3.16,0,'y'],[1.78,2.45,0,'y'],[-.18,3.82,0,'x'],
      [-2.4,2.54,0,'x'],[-2.4,1.46,.19,'x'],[3.6,.61,.65,'x']]){
      flange(model,x,y,z,.105,axis);
    }
    for(const [x,y,z] of [[-3.23,2.54,0],[3.17,.61,.65],[.24,1.76,.65]]){
      const valve=group(model,x,y,z);
      if(x===.24)valve.rotation.z=-Math.PI/2;
      for(const sign of [-1,1]){
        const cone=mesh(valve,new THREE.CylinderGeometry(.113,.049,.135,16),seams,sign*.067,0,0);
        cone.rotation.z=-sign*Math.PI/2;
      }
      barrel(valve,frame,0,.154,0,.027,.26);
      barrel(valve,blue,0,.115,0,.07,.07);
      ring(valve,copper,0,.285,0,.141,.024);
      for(const [a,b] of [[.14,0],[0,.14]])rod(valve,copper,[-a,.285,-b],[a,.285,b],.013);
    }
    instrument(model,-2.76,2.54,0);
    instrument(rack,-.2,2.25,0);
    for(const h of [1.86,3.43,4.52]){
      rod(model,seams,[-1.66,h,0],[-2.36,h,0],.035);
      instrument(model,-2.36,h,0);
    }
  }
  function dryer() {
    foundation(model,8,2.4);
    shadow(model,-1.2,.1,1.9,.77); shadow(model,2.4,.15,.83,.62);
    const cx=-1.05, cy=1.48, radius=.87, length=2.53;
    const drum=group(model,cx,cy,0);
    // Expose the shaft and wet bed through the near quarter of the heating jacket.
    for(const [r,mat] of [[radius+.095,teal],[radius,shell]]) {
      const wall=mesh(drum,new THREE.CylinderGeometry(r,r,length,64,1,true,.63,4.08),mat);
      wall.rotation.z=-Math.PI/2;
    }
    for(const angle of [.63,4.71]) {
      const y=-Math.sin(angle)*(radius+.048), z=Math.cos(angle)*(radius+.048);
      box(drum,copper,0,y,z,length,.075,.075);
    }
    for(const sign of [-1,1]) {
      const xx=sign*length/2;
      oval(drum,shell,xx,0,0,.20,radius,radius);
      flange(drum,xx,0,0,radius+.09,'x');
      box(model,frame,cx+sign*.88,.37,0,.23,.74,1.10);
    }
    const bedRadius=radius-.035, bedHeight=-.37;
    const bedAngle=Math.asin(-bedHeight/bedRadius);
    const bed=new THREE.Shape();
    bed.absarc(0,0,bedRadius,Math.PI+bedAngle,tau-bedAngle,false);
    bed.closePath();
    const solids=new THREE.ExtrudeGeometry(bed,{depth:length-.10,bevelEnabled:false,curveSegments:26});
    solids.translate(0,0,-(length-.10)/2);
    solids.rotateY(Math.PI/2);
    mesh(drum,solids,cake);
    const shaft=group(drum,0,0,0);
    rod(shaft,seams,[-1.28,0,0],[1.28,0,0],.073);
    for(let i=0;i<5;i++) {
      const xx=-.96+i*.48, paddle=group(shaft,xx,0,0);
      paddle.rotation.x=i*Math.PI/3;
      rod(paddle,seams,[0,-.55,0],[0,.55,0],.045);
      for(const sign of [-1,1]) {
        const blade=box(paddle,shell,0,sign*.59,0,.36,.15,.19);
        blade.rotation.y=sign*.47;
      }
    }
    box(model,frame,-2.97,.59,0,1.48,.11,.62);
    for(const xx of [-3.43,-2.62])box(model,frame,xx,.32,0,.12,.58,.46);
    box(model,blue,-2.62,cy,0,.47,.47,.47);
    rod(model,seams,[-2.65,cy,0],[-2.28,cy,0],.10);
    motor(model,-3.22,cy,0,.73,.226);
    for(const xx of [-3.40,-3.05,-2.62])box(model,frame,xx,.95,0,.13,.61,.27);
    // Charge hatch and the vapour nozzle are on intact sections of the head.
    const hatch=barrel(model,shell,-2.13,2.33,-.18,.19,.26);
    hatch.rotation.z=.12;
    flange(model,-2.13,2.47,-.18,.226,'y');
    stream(pipe(model,[[.13,2.25,0],[.13,3.38,0],[1.10,3.38,0],[1.10,2.88,0],[1.44,2.88,0]],.065,pipes.gas),true,1.0,.091);
    supports(model,2.08,-.04,1.22,.78,2.60);
    exchanger(model,2.08,2.88,-.04,1.27,.22);
    stream(pipe(model,[[2.73,2.88,-.04],[3.02,2.88,-.04],[3.02,2.22,0],[2.25,2.22,0],[2.25,1.77,0]],.056,pipes.liquid));
    vessel(model,2.25,1.08,0,.51,1.07);
    for(const x of [1.90,2.60])box(model,frame,x,.26,0,.09,.52,.52);
    pipe(model,[[2.25,.34,0],[2.25,.17,0],[3.37,.17,0]],.052);
    // A sight glass displays the archived tank-level readings for batch 1.
    const sight=group(model,2.40,.56,.52);
    box(sight,frame,0,.51,0,.21,1.11,.065);
    const liquid=box(sight,new THREE.MeshBasicMaterial({color:liquidColour}),0,.01,.045,.15,1,.04);
    for(const yy of [0,1.02])box(sight,seams,0,yy,-.05,.17,.08,.23);
    pipe(model,[[-1.78,.74,-.45],[-1.78,.48,-.56],[-3.70,.48,-.56]],.046,teal);
    pipe(model,[[-1.95,2.12,-.60],[-1.95,2.50,-.60],[-3.70,2.50,-.60]],.046,teal);
    // A small number of illustrative cake fragments follow the blades up out
    // of the bed and fall back under gravity. Keep paths inside the cutaway.
    const fragments=Array.from({length:24},(_,j)=>{
      const x=-1.05+2.10*((j*7)%24)/23;
      return oval(drum,cake,x,-.36,0,.052,.044,.035);
    });
    const levels=inputs[0].points;
    motion.push(seconds=>{
      const t=seconds/10;
      shaft.rotation.x=-tau*2.7*t;
      fragments.forEach((piece,j)=>{
        const u=(5.4*t+j*.377)%1;
        piece.position.y=-.40+(.28+(j%4)*.06)*4*u*(1-u);
        piece.position.z=.42-.59*u;
      });
      const k=t*(levels.length-1), i=Math.floor(k);
      const fraction=THREE.MathUtils.lerp(levels[i][1],levels[Math.min(i+1,levels.length-1)][1],k-i)/100;
      liquid.scale.y=Math.max(.006,fraction);
      liquid.position.y=fraction/2;
    });
  }
  function instrument(g,x,y,z) {
    const dial=group(g,x,y+.267,z);
    barrel(dial,seams,0,-.17,0,.031,.20);
    rod(dial,teal,[0,0,-.076],[0,0,.057],.133);
    rod(dial,frame,[0,0,.055],[0,0,.073],.116);
    rod(dial,shell,[0,0,.071],[0,0,.079],.098);
    rod(dial,dark,[0,-.024,.083],[.051,.055,.083],.014);
  }
  if(paper==='batch')dryer();
  else distillation();
  // The column turns as one rigid assembly, so its repeated fittings share
  // draws across subgroups. The dryer shaft still rotates independently.
  const batches=new Map();
  model.traverse(item=>{
    if(!item.isMesh || item.isInstancedMesh || item.geometry===unitBall)return;
    const dryer=paper==='batch';
    if(dryer && (item.geometry!==unitCylinder || item.parent===model))return;
    const parent=dryer ? item.parent : model;
    const key=[parent.id,item.geometry.id,item.material.id].join('/');
    if(!batches.has(key))batches.set(key,{parent,items:[]});
    batches.get(key).items.push(item);
  });
  model.updateMatrixWorld(true);
  for(const {parent,items} of batches.values()){
    if(items.length<4)continue;
    const instances=new THREE.InstancedMesh(items[0].geometry,items[0].material,items.length);
    const inverse=parent.matrixWorld.clone().invert();
    const local=new THREE.Matrix4();
    items.forEach((item,i)=>{
      instances.setMatrixAt(i,item.parent===parent?item.matrix:local.multiplyMatrices(inverse,item.matrixWorld));
      item.removeFromParent();
    });
    parent.add(instances);
  }
  return progress=>{
    const swing=Math.sin((progress-.5)*Math.PI);
    model.rotation.y=-.24 + swing*(paper==='noise'?-.25:.19);
    model.rotation.x=.18+.035*Math.cos(progress*Math.PI);
    motion.forEach(run=>run(10*progress));
  };
}
