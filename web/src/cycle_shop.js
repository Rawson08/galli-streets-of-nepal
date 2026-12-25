// The front of the bicycle shop: bicycles that can be taken, tyres and a frame on the wall, one bicycle upside down in repair with a man at it.
const at={x:-2.0,z:.35,a:-.151};   // middle of the wall, direction out of it
const C=Math.cos(at.a),S=Math.sin(at.a),P=(u,o)=>[at.x+S*u+C*o,at.z-C*u+S*o];   // u metres along the wall, o out of it
const BIKE=115,ROW=[[-3.35,1.05,.10],[-2.75,1.1,-.06],[-2.15,1.05,.04],[3.3,1.05,-.08]];
// in the worker: the bicycles become things that stand on the map
export function bikes(out,key,yb){const[a,b]=key.split('_').map(Number),ox=(a+.5)*128,oz=(b+.5)*128,I=out.inst,H=out.height,L=[];if(!I)return;for(const[u,o,t]of ROW){const[x,z]=P(u,o);if(Math.floor(x/128)===a&&Math.floor(z/128)===b)L.push([x-ox,z-oz,-at.a+Math.PI+t])}if(!L.length)return;
  const n=I.n,g=(A,k)=>{const o=new A.constructor((n+L.length)*k);o.set(A.subarray(0,n*k));return o},K=g(I.kind,1),Q=g(I.pos,3),Y=g(I.yaw,1),Z=g(I.scale,1);
  L.forEach(([x,z,r],i)=>{K[n+i]=BIKE;Q.set([x*200,H[Math.round(z+64)*129+Math.round(x+64)]*4,z*200],(n+i)*3);Y[n+i]=((r/6.283185)%1+1)%1*65536;Z[n+i]=100});Object.assign(I,{n:n+L.length,kind:K,pos:Q,yaw:Y,scale:Z})}
// in the game: the things on the wall and on the ground
export function front(life,L,put,mark,inT,W){const[x,z]=P(-.55,0);if(!inT(x,z))return;const y=W.height(...P(-.55,.8));if(y===null)return;put('cyclefix',x,y,z,at.a);mark(...P(-.55,.9),1.5,.8,at.a);const[vx,vz]=P(-.75,.42),[sx,sz]=P(-.75,1.3);L.stalls.push({x:sx,z:sz,y,h:Math.PI/2-at.a,kind:'cyclefix',vx,vz})}
const TYRE={col:0x222225,rough:.95},IRON={col:0xb9bdc1,rough:.3,kind:90};
// a wheel seen from the front (turned by t round the upright axis); spokes only when it is a whole wheel
const ring=(b,x,y,z,r,t=0,spokes=false,w=.045)=>{const n=14,c=Math.cos(t),s=Math.sin(t),p=(a,R,d)=>[x+Math.sin(a)*R*c+d*s,y+Math.cos(a)*R,z-Math.sin(a)*R*s+d*c];for(let i=0;i<n;i++){const a=i/n*6.28318,e=(i+1)/n*6.28318,h=w/2,q=r-w;b.quad(p(a,q,h),p(e,q,h),p(e,r,h),p(a,r,h),TYRE);b.quad(p(e,q,-h),p(a,q,-h),p(a,r,-h),p(e,r,-h),TYRE);b.quad(p(a,r,h),p(e,r,h),p(e,r,-h),p(a,r,-h),TYRE);b.quad(p(e,q,h),p(a,q,h),p(a,q,-h),p(e,q,-h),TYRE)}
  if(spokes)for(let i=0;i<7;i++){const a=i*.4488;b.tube(p(a,r-w,0),p(a+Math.PI,r-w,0),.005,IRON,3)}};
// frame: axles A (back) and F (front) and the way up (1 or -1), in a plane parallel to the wall
const frame=(b,x,y,z,up,col)=>{const o={col,rough:.35},p=(u,v)=>[x+u,y+v*up,z],crank=p(-.08,-.04),seat=p(-.2,.5),head=p(.36,.52),neck=p(.39,.4),back=p(-.5,0),fork=p(.53,0);b.tube(crank,seat,.017,o,5);b.tube(crank,neck,.019,o,5);b.tube(seat,head,.016,o,5);b.tube(back,crank,.011,o,4);b.tube(back,seat,.01,o,4);b.tube(neck,fork,.014,o,4);b.tube(neck,head,.02,o,5);return{seat,head,crank}};
export const CYCLEFIX=[1,null,b=>{
  // a bar on the wall with tyres, two pairs of tubes and a frame
  b.tube([-1.5,2.12,.12],[.75,2.12,.12],.018,IRON,5);for(const x of[-1.45,-.4,.7])b.tube([x,2.12,0],[x,2.12,.13],.014,IRON,4);[-1.28,-1.02,-.74,-.5].forEach((x,i)=>ring(b,x,2.12-.29,.15+i%2*.05,.31,.12*(i%2?1:-1)));frame(b,.2,1.5,.13,1,0xb3261e);
  // the one in repair, wheels up
  const f=frame(b,-.15,.92,1.0,-1,0x1f6f8b);ring(b,-.65,.92,1.0,.33,0,true);ring(b,.38,.92,1.0,.33,.25,true);b.box(f.seat[0]-.14,0,.93,.26,.1,.14,{col:0x2b2420,rough:.7},null,'fklrt');b.tube([f.head[0]+.02,.02,.72],[f.head[0]+.02,.02,1.28],.014,IRON,5);b.tube([f.head[0]+.02,.02,1.0],[f.head[0],.42,1.0],.013,IRON,5);
  // basin of water to find the hole, box of tools, pump, tyres on the ground
  b.lathe(-1.25,0,1.15,[[.17,0],[.25,.13],[.24,.13],[.2,.09]],12,{col:0x7c8a94,rough:.4});b.lathe(-1.25,.1,1.15,[[.21,0]],12,{col:0x59707a,rough:.08},true);b.box(.75,0,.75,.42,.17,.24,{col:0x8b2a22,rough:.5});b.tube([.79,.17,.87],[1.13,.17,.87],.02,IRON,4);b.tube([.95,.17,1.25],[.95,.68,1.25],.022,{col:0x2458a6,rough:.4},6);b.tube([.82,.7,1.25],[1.08,.7,1.25],.015,{col:0x2b2420},4);b.box(.86,0,1.17,.18,.03,.16,IRON);
  for(let k=0;k<4;k++)b.lathe(1.05+(k%2)*.03,k*.055,.3,[[.26,.005],[.31,0],[.325,.026],[.31,.052],[.26,.05]],13,TYRE,false)}];
