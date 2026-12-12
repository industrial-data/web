// Appended in work/ to the original Three.js scene helpers by prepare.py.
// A longitudinal cutaway, with X along the shaft. Sizes illustrate the process.
function dryer(){
 const axis=(a,b,y,z,r,m,n=48)=>rod([a,y,z],[b,y,z],r,m,n)
 const flange=(x,y,z,r,count=16)=>{
   axis(x-.046,x+.046,y,z,r,steel,88)
   for(let j=0;j<count;j++){
     let u=y+.9*r*sin(tau*j/count),v=z+.9*r*cos(tau*j/count)
     axis(x-.071,x+.071,u,v,.017,iron,6)
   }
 }
 const y=1.48
 // Section the front 125 degrees of the shell. Place the outer rails behind it.
 b(0,-.08,0,20,.14,18,0x1d3039)
 b(0,3,-4.5,26,10,.12,0x12212b)
 for(let x=-8;x<=8;x+=2){
    b(x,3,-4.34,.12,8,.12,iron)
    light(x,4.35,-4.25,x%4?ice:warm,.06)
 }
 rail(0,0,-2.45,14)
 for(let j=0;j<4;j++)axis(-10,10,2.52+j*.27,-3.3,.085,steel)
 for(let x of [-1.52,1.52]){
   b(x,.09,0,.49,.18,1.41,con)
   b(x,.36,0,.32,.50,1.30,iron)
   b(x,.18,0,.43,.075,1.50,steel)
   for(let z of [-.67,.67])cy(x,.23,z,.04,.08,iron,6)
 }
 // Jacket and internal stainless liner. Amber faces indicate the section plane.
 const start=1.07, span=tau-2*start, R=.92
 at(0,y,0,0,()=>{
   for (let [r,m] of [[R,steel],[.862,al]]){
     const shell=new THREE.CylinderGeometry(r,r,4.08,100,1,true,start,span)
     const inside=shell.clone()
     let ix=inside.index.array
     for(let i=0;i<ix.length;i+=3)[ix[i],ix[i+1]]=[ix[i+1],ix[i]]
     inside.computeVertexNormals()
     obj(shell,0,0,0,m);obj(inside,0,0,0,m)
   }
   for(let a of [start,-start]) b(.89*sin(a),0,.89*cos(a),.060,4.08,.019,och,pi/2+a)
 },0,-pi/2)
 for(let s of [-1,1]){
   flange(s*2.08,y,0,1.011,32)
   axis(2.12*s,2.23*s,y,0,.89,al,80)
   flange(2.245*s,y,0,.31,12)
   axis(2.25*s,2.39*s,y,0,.21,iron)
 }
 // Rotation belongs only to the internal shaft, hubs and staggered paddles.
 pivot(5,0,y,0)
 axis(-2.16,2.16,y,0,.113,al)
 for(let i=0;i<9;i++){
   let x=(i-4)*.442
   axis(x-.102,x+.102,y,0,.159,iron)
   for(let s of [0,pi])at(x,y,0,0,()=>{
     b(0,.433,0,.114,.615,.078,steel)
     b(0,.746,0,.368,.067,.213,tin,.22*(i<4?1:-1))
     for(let z of [-.061,.061])cy(0,.78,z,.022,.021,iron,6)
   },s+i*pi/3)
 }
 rig=0
 // Guard, gearbox, transmission and closed motor cover.
 axis(-2.93,-2.36,y,0,.251,steel)
 for(let x of [-2.895,-2.4])axis(x-.025,x+.025,y,0,.268,och)
 b(-3.17,y,0,.63,.79,.78,navy)
 b(-3.19,.54,0,.88,1.08,.94,con)
 axis(-4.64,-3.48,y,0,.39,0x1b4777)
 for(let j=0;j<44;j++)at(-4.03,y,0,0,()=>b(0,.409,0,.87,.054,.018,0x326096),tau*j/44)
 axis(-4.67,-4.54,y,0,.407,navy)
 b(-4.08,.54,0,.7,1.08,.69,con)
 // Vapour line, condenser on a frame, gravity discharge to separate receiver.
 cy(-1.33,2.49,0,.17,.42,steel,40)
 cy(-1.33,2.65,0,.23,.09,iron,40)
 tube([[-1.33,2.66,0],[-1.33,3.55,0],[1.68,3.55,0]],.138,al,.38,26)
 axis(1.63,3.94,3.55,0,.376,steel,60)
 for(let x of [1.71,3.84]) flange(x,3.55,0,.421)
 for(let x of [2.12,3.54]){
   for(let z of [-.41,.41])b(x,1.61,z,.076,3.22,.076,iron)
   b(x,3.16,0,.145,.16,.99,steel)
 }
 tube([[3.08,3.24,0],[3.08,2.3,0]],.074,al,.2,16)
 cy(3.08,1.47,0,.391,1.48,al,44)
 for(let v of [.73,2.21]){
    ball(3.08,v,0,.39,.188,.39,steel,32);cy(3.08,v,0,.424,.064,iron,42)
 }
 for(let x of [2.82,3.34])b(x,.369,0,.072,.75,.21,iron)
 tube([[3.08,.61,0],[3.08,.26,0],[3.08,.26,-3]],.06,steel)
 for(let h of [1,1.93]) rod([3.35,h,0],[3.7,h,0],.024,steel)
 cy(3.7,1.46,0,.044,.956,blue)
 b(3.70,1.49,.08,.19,.18,.11,blue)
 if(process.argv.includes('dryer'))save('dryer')
 else{casing();save(process.argv.includes('check')?'check':'sealed')}
}
if(process.argv.includes('dryer'))dryer()
