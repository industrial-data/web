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
  function ring(g, material, x,y,z, r, thickness) {
    const shape = new THREE.TorusGeometry(r, thickness, 7, 48);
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
  function tower(g,x,z,h=4.05,r=.43,cutaway=false) {
    const t=group(g,x,0,z), base=.60, top=h-.16;
    barrel(t,frame,0,.33,0,r*.98,.66);
    barrel(t,seams,0,.06,0,r*1.17,.09);
    if (cutaway) {
      const low=1.48, high=3.12;
      for (const [a,b] of [[base,low],[high,top]]) barrel(t,shell,0,(a+b)/2,0,r,b-a);
      for (const y of [base,top]) oval(t,shell,0,y,0,r,r*.48,r);
      mesh(t,new THREE.CylinderGeometry(r,r,high-low,48,1,true,1.21,tau-2.40),shell,0,(low+high)/2,0);
      // Alternate the downcomer gap between adjacent trays in the exposed window.
      const trayRadius=r*.96, angle=.68;
      const shape=new THREE.Shape();
      shape.absarc(0,0,trayRadius,angle,tau-angle,false);
      shape.closePath();
      const plate=new THREE.ExtrudeGeometry(shape,{depth:.027,bevelEnabled:false,curveSegments:26});
      plate.rotateX(-Math.PI/2);
      for (let i=0;i<5;i++) {
        const tray=group(t,0,low+.20+i*.32,0);
        tray.rotation.y=i%2*Math.PI;
        mesh(tray,plate,teal);
        box(tray,seams,trayRadius*Math.cos(angle),-.105,0,.026,.30,2*trayRadius*Math.sin(angle));
        // A liquid layer crosses each tray, spilling on alternating sides.
        mesh(tray,plate,pipes.liquid,0,.032,0);
        const drop=oval(tray,pipes.liquid,.40,0,0,.046,.066,.046);
        const bubbles=[-.19,.015,.19].map(x=>oval(tray,pipes.gas,x,0,.09,.032,.032,.032));
        motion.push(t=>{
          drop.position.y=.045-.29*((t*.91+.5*i)%1);
          bubbles.forEach((b,j)=>b.position.y=.08+.21*((t*1.32+j/3+i*.33)%1));
        });
      }
    } else {
      vessel(t,0,(base+top)/2,0,r,top-base);
    }
    for(let y=base+.38; y<top-.12;y+=.38) {
      if (!cutaway || y<1.48 || y>3.12) ring(t,seams,0,y,0,r+.002,.011);
    }
    for(const height of [base+.36, cutaway ? top-.45 : top-.92]) {
      rod(t,shell,[0,height,0],[0,height,r+.12],.16);
      flange(t,0,height,r+.13,.20);
    }
    for(const height of [top*.29,top*.84]) {
      // Annular maintenance walkways leave the tower shell visible in the centre.
      const walk=mesh(t,new THREE.RingGeometry(r,r+.22,48),deck,0,height,0);
      walk.rotation.x=-Math.PI/2;
      for(const lift of [0,.16,.31])ring(t,lift===0?frame:gold,0,height+lift,0,r+.22,.018);
      for(let i=0;i<10;i++) {
        const a=tau*i/10, xx=(r+.22)*Math.cos(a), zz=(r+.22)*Math.sin(a);
        rod(t,gold,[xx,height,zz],[xx,height+.31,zz],.015);
      }
    }
    ladder(t,-r-.10,.25,.06,top*.84+.30);
    return t;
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
    foundation(model,7.9,2.25);
    shadow(model,-1.2,.1,.76,.62); shadow(model,1.55,0,1.18,.52);
    tower(model,-1.1,0,4.05,.48,true);
    supports(model,1.62,0,1.47,.85,2.69);
    exchanger(model,1.62,2.98,0,1.40,.23);
    vessel(model,1.63,1.62,0,.30,1.24,true);
    for(const xx of [1.17,2.1])box(model,frame,xx,1.18,0,.10,.55,.42);
    box(model,frame,1.63,.93,0,1.60,.11,.60);
    pump(model,1.60,.26,.18);
    supports(model,-2.83,.19,.72,.44,.62);
    exchanger(model,-2.83,.88,.19,.99,.22);
    // Overhead vapour → total condenser → drum → pump → reflux / distillate.
    stream(pipe(model,[[-1.10,4.0,0],[-1.10,4.53,0],[.60,4.53,0],[.60,2.98,0],[.91,2.98,0]],.064,pipes.gas),true,1.35,.094);
    stream(pipe(model,[[2.34,2.98,0],[2.65,2.98,0],[2.65,2.16,0],[1.68,2.16,0],[1.68,1.91,0]],.05,pipes.liquid));
    stream(pipe(model,[[1.65,1.34,0],[1.65,.83,0],[1.28,.83,0],[1.28,.26,.18],[1.60,.26,.18]],.05,pipes.liquid));
    pipe(model,[[1.60,.42,.18],[1.60,.59,.65]],.05,pipes.liquid);
    stream(pipe(model,[[1.60,.59,.65],[.03,.59,.65],[.03,3.22,.65],[-1.10,3.22,.65],[-1.10,3.22,.33]],.05,pipes.liquid));
    stream(pipe(model,[[1.60,.59,.65],[3.85,.59,.65]],.049,pipes.liquid));
    stream(pipe(model,[[-3.97,1.90,0],[-1.50,1.90,0]],.058,seams),false,.90,.079,0xeaf8ff);
    // Sump draw to a partial reboiler. Bottoms leave on the liquid side.
    stream(pipe(model,[[-1.1,.49,0],[-1.1,.31,0],[-2.08,.31,0],[-2.08,.88,.19],[-2.32,.88,.19]],.05,pipes.liquid));
    stream(pipe(model,[[-2.83,1.09,.19],[-2.83,1.37,.19],[-1.48,1.37,.19]],.056,pipes.gas),true);
    stream(pipe(model,[[-3.30,.88,.19],[-3.57,.88,.19],[-3.57,.31,0],[-3.93,.31,0]],.05,pipes.liquid));
    instrument(model,-3.18,1.95,0);
    for(const h of [2.77,3.54]){
      rod(model,seams,[-1.10,h,0],[-1.68,h,0],.042);
      instrument(model,-1.68,h,0);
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
    rod(g,seams,[x,y,z],[x,y+.22,z],.032);
    rod(g,teal,[x,y+.26,z-.07],[x,y+.26,z+.04],.097);
    rod(g,shell,[x,y+.26,z+.037],[x,y+.26,z+.05],.067);
  }
  if(paper==='batch')dryer();
  else distillation();
  // Batch repeated rigid parts (rails, motors, legs and bolts) into instanced draws.
  // Animated parts are single meshes or children of the moving paddle shaft.
  const fixed=[];
  model.traverse(o=>{if(o.isMesh && o.geometry===unitCylinder && o.parent!==model && o.material!==cake)fixed.push(o);});
  const byParent=new Map();
  for(const item of fixed) {
    if(!byParent.has(item.parent))byParent.set(item.parent,new Map());
    const materials=byParent.get(item.parent);
    if(!materials.has(item.material))materials.set(item.material,[]);
    materials.get(item.material).push(item);
  }
  for(const [parent,materials] of byParent) for(const [material,items] of materials){
    if(items.length<4)continue;
    const instances=new THREE.InstancedMesh(unitCylinder,material,items.length);
    items.forEach((item,i)=>{item.updateMatrix();instances.setMatrixAt(i,item.matrix);parent.remove(item);});
    parent.add(instances);
  }
  return progress=>{
    const swing=Math.sin((progress-.5)*Math.PI);
    model.rotation.y=-.24 + swing*(paper==='noise'?-.25:.19);
    model.rotation.x=.18+.035*Math.cos(progress*Math.PI);
    motion.forEach(run=>run(10*progress));
  };
}
