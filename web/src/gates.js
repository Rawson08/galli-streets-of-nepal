// Gates in yard walls: a leaf turns on its hinge when the player asks. All leaves near the player are one draw.
// A gate: [x, y, z of the hinge, turn, width, height, style 0 plain sheet 1 bars 2 sheet below and bars above, colour, 1 = stays shut (a wall stands right behind)]. G.gates.add(list) takes more of them.
import * as THREE from 'three';
import N from './lanes_data.json';
const MAX=48,OPEN=1.6,Q=new THREE.Quaternion,Y=new THREE.Vector3(0,1,0),A=new THREE.Vector3,S=new THREE.Vector3,M=new THREE.Matrix4,C=new THREE.Color;
// a leaf of size 1 x 1; every piece knows the styles it belongs to (as bits), the others fold away in the shader
function leaf(){const P=[],V=[],K=[],B=[];const box=(x0,y0,x1,y1,z,bits,gold=0)=>{const g=new THREE.BoxGeometry(x1-x0,y1-y0,z*2).toNonIndexed(),p=g.attributes.position,n=g.attributes.normal;for(let i=0;i<p.count;i++){P.push(p.getX(i)+(x0+x1)/2,p.getY(i)+(y0+y1)/2,p.getZ(i));V.push(n.getX(i),n.getY(i),n.getZ(i));K.push(gold);B.push(bits)}};
  for(const[a,b,c,d]of[[0,0,.05,1],[.95,0,1,1],[.05,0,.95,.035],[.05,.965,.95,1]])box(a,b,c,d,.028,7);
  box(.05,.035,.95,.965,.01,1);for(let i=1;i<5;i++)box(.05,i*.2-.012,.95,i*.2+.012,.022,1);
  for(let i=1;i<9;i++)box(i/9-.011,.035,i/9+.011,.965,.011,2);box(.05,.5,.95,.53,.018,2);
  box(.05,.035,.95,.56,.01,4);box(.05,.56,.95,.59,.024,4);for(let i=1;i<9;i++)box(i/9-.011,.59,i/9+.011,.965,.011,4);box(.05,.29,.95,.31,.02,4);
  for(const x of[.28,.72])box(x-.055,.27,x+.055,.33,.034,4,1);for(let i=0;i<8;i++)box((i+.5)/9+.035,.985,(i+.5)/9+.075,1.045,.014,6,1);   // gilded tips and rosettes
  box(.86,.46,.93,.485,.05,7,.4);const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(V,3));g.setAttribute('gold',new THREE.Float32BufferAttribute(K,1));g.setAttribute('bits',new THREE.Float32BufferAttribute(B,1));return g}
const FOLD='float gb=mod(floor(bits/sty+.01),2.);vec3 transformed=position*step(.5,gb);';
export class Gates{
  constructor(G){this.G=G;this.list=[];this.t=0;this.near=null;this.shown=[];this.add(N.gates||[])}
  add(L){for(const[x,y,z,h,w,t,s,c,fix=0]of L)this.list.push({x,y,z,h,w,t,s,c,fix,a:0,to:0,mx:x+Math.cos(h)*w/2,mz:z-Math.sin(h)*w/2,box:{x:0,y,z:0,c:1,n:0,hx:w/2,hz:.05,hy:t/2,gate:1}});this.t=0}
  async load(){const g=leaf();this.sty=new THREE.InstancedBufferAttribute(new Float32Array(MAX).fill(1),1);g.setAttribute('sty',this.sty);const m=new THREE.MeshStandardMaterial({roughness:.55,metalness:.25});
    m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float gold,bits,sty;varying float vG;').replace('#include <begin_vertex>',FOLD+'vG=gold;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vG;').replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.42,.10),vG);')};
    const d=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking});d.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float bits,sty;').replace('#include <begin_vertex>',FOLD)};
    const q=this.mesh=new THREE.InstancedMesh(g,m,MAX);q.setColorAt(0,C.set(0xffffff));q.count=0;q.frustumCulled=false;q.castShadow=!this.G.q.low;q.receiveShadow=true;q.customDepthMaterial=d;q.visible=false;await this.G.world.warm(q);this.G.scene.add(q)}
  put(g){const h=g.h+g.a*OPEN,c=Math.cos(h),n=Math.sin(h),b=g.box;b.c=c;b.n=n;b.x=g.x+c*g.w/2;b.z=g.z-n*g.w/2}
  // the gates close by: what is drawn and what is solid
  sort(){const p=this.G.camera?.focus||this.G.player.pos,W=this.G.world,far=this.G.q.low?75:140,L=[];for(const g of this.list){g.d=Math.hypot(g.mx-p.x,g.mz-p.z);if(g.d<far)L.push(g)}if(L.length>MAX){L.sort((a,b)=>a.d-b.d);L.length=MAX}for(const g of this.shown)if(!L.includes(g))W.movers.delete(g.box);for(const g of L){this.put(g);g.d<40?W.movers.add(g.box):W.movers.delete(g.box)}this.shown=L;this.draw=true}
  turn(g){g.to=g.to?0:1;this.G.emit('gate',{x:g.mx,z:g.mz,open:!!g.to,style:g.s,w:g.w,h:g.t,time:1/1.5});this.offer(g)}
  offer(g){this.G.ui?.action?.('gate',g?g.to?'Close the gate':'Open the gate':null,g?()=>this.turn(g):null,'gate')}
  tick(dt){if((this.t-=dt)<0){this.t=.3;this.sort();const P=this.G.player,on=P.mode==='walk'&&!P.air&&!P.swim;let b=null,d=2.1;if(on)for(const g of this.shown){if(g.fix)continue;const q=Math.hypot(g.mx-P.pos.x,g.mz-P.pos.z);if(q<d&&Math.abs(g.y-P.pos.y)<1.6){d=q;b=g}}if(b||this.near)this.offer(this.near=b)}
    for(const g of this.shown)if(g.a!==g.to){const s=dt*1.5;g.a=g.a<g.to?Math.min(g.to,g.a+s):Math.max(g.to,g.a-s);this.put(g);this.draw=true}}
  frame(){const q=this.mesh;if(!q||!this.draw)return;this.draw=false;const L=this.shown;q.count=L.length;q.visible=L.length>0;L.forEach((g,i)=>{const e=g.a*g.a*(3-2*g.a);M.compose(A.set(g.x,g.y,g.z),Q.setFromAxisAngle(Y,g.h+e*OPEN),S.set(g.w,g.t,1));q.setMatrixAt(i,M);q.setColorAt(i,C.setHex(g.c));this.sty.array[i]=1<<g.s});q.instanceMatrix.needsUpdate=q.instanceColor.needsUpdate=this.sty.needsUpdate=true}
}
