// Things you bolt on: a marigold garland, mud flaps, a big horn and crash bars. Each does one small thing. One draw for all of it; on two-wheelers the garland's corners turn with the handlebar.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
// [id, name, what it does, price]
export const FIT=[['garland','Marigold garland','Round the front. Passengers start in a better mood.',150],['flaps','Mud flaps','Dust and mud stick half as fast.',200],['horn','Big horn','Louder. Cows and walkers in front make room.',350],['bars','Crash bars','Knocks do a third less damage.',600]];
const V=THREE.Vector3,C=new THREE.Color,put=(g,c)=>{g=g.index?g.toNonIndexed():g;g.deleteAttribute('uv');C.set(c);const n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++)C.toArray(a,i*3);g.setAttribute('color',new THREE.BufferAttribute(a,3));return g};
const tube=(pts,r,c,closed)=>put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>new V(...p)),!!closed,'catmullrom',.18),pts.length*4,r,6,!!closed),c),box=(x,y,z,a,b,c,col)=>put(new THREE.BoxGeometry(a,b,c).translate(x,y,z),col);
const PETAL=['#ff8a00','#ffb300','#ff8a00','#ffc928','#f26a00'];
export class Fit{
  constructor(J){this.J=J;const G=this.G=J.G;this.job=null;this.turn=new THREE.Matrix4;this.mat=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.6,metalness:.1});this.mat.onBeforeCompile=s=>{s.uniforms.uTurn={value:this.turn};s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float turn;uniform mat4 uTurn;').replace('#include <begin_vertex>','vec3 transformed=turn>.5?(uTurn*vec4(position,1.)).xyz:position;')};G.on('horn',v=>{if((!v||v===G.player)&&this.has('horn'))this.room()})}
  own(id){return this.J.save.d.gear.includes(id)}
  // bought, bolted on, and of any use on what he rides now
  has(id){const s=this.G.player?.spec;return!!s&&this.own(id)&&this.J.save.d.wear['x_'+id]!=='off'&&(s.kind!=='cycle'||id==='garland')}
  set(id,on){this.J.save.d.wear['x_'+id]=on?'on':'off';this.J.save.put()}
  // everybody in front steps aside
  room(){const G=this.G,p=G.player,s=Math.sin(p.h),c=Math.cos(p.h);if(!p.spec)return;const ahead=(o,far,w)=>{const dx=o.x-p.pos.x,dz=o.z-p.pos.z,a=dx*s+dz*c,l=dx*c-dz*s;return a>0&&a<far&&Math.abs(l)<w?[dx-s*a,dz-c*a,l]:null};
    const A=G.life?.animals;for(const a of A?.live||[]){const q=!(a.alarm>0)&&ahead(a,16,2.6);if(q)A.flee(a,s,c,q[0],q[1])}
    const W=G.crowd;for(const o of W?.list||[]){if(o.state!=='walk'&&o.state!=='cross'||Math.abs(o.y-p.pos.y)>2)continue;const q=ahead(o,12,1.7);if(q)W.flee(o,s,c,-(q[0]*c-q[1]*s)||q[2],true)}}
  // before the picture: how far the handlebar is turned, in the numbers of the body
  bar(v){v.body.updateWorldMatrix(true,false);v.steer.updateWorldMatrix(true,false);this.turn.copy(v.body.matrixWorld).invert().multiply(v.steer.matrixWorld).multiply(v.bar0)}
  tick(){const v=this.G.player?.veh;if(this.job){if(this.jv!==v||this.job.next().done)this.job=null;return}if(!v?.ready)return;const k=FIT.map(f=>f[0]!=='horn'&&this.has(f[0])?f[0]:'').join();if(v.fit===k||!v.fit&&k===',,,')return;this.jv=v;this.job=this.make(v,k)}
  // how far ahead the body is at some places [up, right]: once through its triangles, a few hundred in one step of the game
  *scan(v,L,pts){const best=new Float32Array(pts.length).fill(-99),M=new THREE.Matrix4,inv=new THREE.Matrix4,p=[new V,new V,new V],lim=v.L-1.1;let n=0;
    for(const o of L){const g=o.geometry,A=g.attributes.position,I=g.index,N=I?I.count:A.count;v.body.updateWorldMatrix(true,true);M.multiplyMatrices(inv.copy(v.body.matrixWorld).invert(),o.matrixWorld);
      for(let i=0;i+2<N;i+=3){if(++n%400===0)yield;for(let k=0;k<3;k++)p[k].fromBufferAttribute(A,I?I.getX(i+k):i+k).applyMatrix4(M);const[a,b,c]=p;if(a.x<lim&&b.x<lim&&c.x<lim)continue;const d=(b.y-a.y)*(c.z-a.z)-(c.y-a.y)*(b.z-a.z);if(Math.abs(d)<1e-9)continue;const y0=Math.min(a.y,b.y,c.y),y1=Math.max(a.y,b.y,c.y),z0=Math.min(a.z,b.z,c.z),z1=Math.max(a.z,b.z,c.z);
        for(let k=0;k<pts.length;k++){const y=pts[k][0],z=pts[k][1];if(y<y0||y>y1||z<z0||z>z1)continue;const u=((y-a.y)*(c.z-a.z)-(c.y-a.y)*(z-a.z))/d,w=((b.y-a.y)*(z-a.z)-(y-a.y)*(b.z-a.z))/d;if(u<0||w<0||u+w>1)continue;const x=a.x+u*(b.x-a.x)+w*(c.x-a.x);if(x>best[k])best[k]=x}}}return best}
  *make(v,key){const s=this.G.player.spec,two=s.two,h=s.len/2,on=k=>key.includes(k),S=[],G=[];v.L=h;const L=[],mine=v.mine||[];v.body.traverse(o=>{if(o.isMesh&&!o.isInstancedMesh&&o.parent!==v.hold&&!mine.includes(o))L.push(o)});if(!L.length)return;
    // the places to look at: along the garland, each at five heights, and behind the crash bars. Kept: the body does not change
    const zm=two?.17:s.wid*.36,y0=two?.98:s.len>6?1.45:Math.min(.95,s.hgt*.55),sag=two?.2:.17,n=two?7:9,bz=s.wid*(s.kind==='auto'?.26:.33),by=s.len>6?[.5,.78]:[.42,.64],pts=[];for(let i=0;i<n;i++){const u=i/(n-1)*2-1;for(let t=0;t<5;t++)pts.push([y0-sag*(1-u*u)-t*.09,u*zm])}for(const y of by)for(const z of[0,bz])pts.push([y,z]);
    const X=v.nose??=yield*this.scan(v,L,pts),see=i=>X[i]<-9?null:X[i];yield;
    if(on('garland')){const P=[];for(let i=0;i<n;i++){const u=i/(n-1)*2-1;let y=y0-sag*(1-u*u),x=null;for(let t=0;t<5;t++){x=see(i*5+t);if(x!==null&&x>h-(two?.75:.62)||two)break;y-=.09}P.push([x===null||x<h-.9?null:x,y,u*zm])}
      const known=P.filter(p=>p[0]!==null),top=known.length?Math.max(...known.map(p=>p[0])):h-.2;for(const p of P)if(p[0]===null)p[0]=top-(two?.1+.12*Math.abs(p[2])/zm:.12);
      const c=new THREE.CatmullRomCurve3(P.map(p=>new V(p[0]+.035,p[1],p[2]))),N=Math.round(c.getLength()/.05);for(let i=0;i<=N;i++){const q=c.getPointAt(i/N);G.push(put(new THREE.IcosahedronGeometry(two?.03:.037,0).rotateX(i*1.7).rotateY(i*.9).translate(q.x,q.y,q.z),PETAL[i%5]))}
      // three hanging ends
      for(const u of two?[-1,1]:[-1,0,1]){const q=c.getPointAt((u+1)/2);for(let k=1;k<4;k++)G.push(put(new THREE.IcosahedronGeometry((two?.026:.033)*(1-k*.12),0).rotateX(k).translate(q.x+.01,q.y-k*.05,q.z),PETAL[(k+1)%5]))}yield}
    if(on('bars')){const st='#c3c6ca';if(two)for(const m of[1,-1])S.push(tube([[.3,.62,m*.1],[.36,.58,m*.27],[.33,.36,m*.31],[.16,.3,m*.27],[.12,.32,m*.1]],.013,st));
      else{const z=bz,y=by;let x=h;for(let k=0;k<4;k++)x=Math.max(x,see(n*5+k)??0);x=Math.min(x,h+.12)+.07;S.push(tube([[x-.14,y[1],-z-.09],[x,y[1],-z],[x,y[1],z],[x-.14,y[1],z+.09]],.022,st),tube([[x-.14,y[0],-z-.09],[x,y[0],-z],[x,y[0],z],[x-.14,y[0],z+.09]],.022,st));for(const m of[-.55,.55])S.push(tube([[x-.1,y[0]-.1,m*z],[x+.012,y[0]-.04,m*z],[x+.012,y[1]+.08,m*z]],.02,st))}yield}
    if(on('flaps')){const k='#17181a',r='#d0202c';if(two){const x=-s.base/2-.33;S.push(box(x,.31,0,.012,.24,.15,k),box(x-.008,.27,0,.006,.05,.07,r))}else{const R=s.len>6?.48:.31,x=-s.base/2-R-.07,z=s.wid*.38;for(const m of[1,-1])S.push(box(x,R*.75,m*z,.014,R*.95,s.len>6?.42:.23,k),box(x-.009,R*.62,m*z,.006,.05,.09,r))}}
    for(const m of mine){m.removeFromParent();m.geometry.dispose()}v.mine=[];const flag=(L,q)=>{for(const g of L)g.setAttribute('turn',new THREE.BufferAttribute(new Float32Array(g.attributes.position.count).fill(q),1));return L},bar=two&&v.steer,all=[...flag(S,0),...flag(G,bar?1:0)];this.turn.identity();
    if(all.length){const g=mergeGeometries(all),m=new THREE.Mesh(g,this.mat);m.name='fit';m.frustumCulled=false;m.castShadow=!this.G.q.low;m.receiveShadow=true;
      if(bar){/* the bar as it stands straight */const q=v.steer.quaternion.clone();v.steer.quaternion.identity();v.body.updateWorldMatrix(true,true);v.bar0=v.steer.matrixWorld.clone().invert().multiply(v.body.matrixWorld);v.steer.quaternion.copy(q);v.steer.updateWorldMatrix(false,true);m.onBeforeRender=()=>this.bar(v)}
      v.body.add(m);v.mine.push(m)}v.fit=key}
}
