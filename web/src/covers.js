// Plastic sheets that stall keepers pull over their goods where it rains. One draw, and none while it is dry.
import * as T from 'three';
// kind of stall: half width, half depth, bottom, top of the sheet
const FIT={fruitcart:[.93,.52,.5,1.02],vegcart:[.93,.52,.5,.98],flowers:[.82,.42,.12,.74],newsstand:[.8,.4,.42,1.12],juice:[1.02,.6,.62,1.52],panipuri:[1.02,.6,.62,1.36],chatpate:[1.02,.6,.62,1.36]};
const TINT=[[.12,.30,.62],[.62,.68,.72],[.62,.68,.72],[.10,.34,.40],[.66,.36,.10]];
export class Covers{
  constructor(G){this.G=G;this.n=G.q.low?16:36;this.k=new Map;this.w=0;
    // a cloth that lies on the goods and hangs down in folds at the sides
    const N=7,P=[],I=[],ring=[];for(let s=0;s<4;s++)for(let i=0;i<N;i++){const t=i/N*2-1;ring.push(s===0?[t,-1]:s===1?[1,t]:s===2?[-t,1]:[-1,-t])}
    const row=(k,y,f)=>ring.forEach(([x,z],i)=>{const o=k*(1+f*(i%2?1:-1)),j=Math.sin(i*2.7)*.03;P.push(x*o,y+(y<.1?Math.abs(Math.sin(i*1.9))*.16:j),z*o)});
    row(1.07,0,.035);row(1.02,.62,.018);row(.93,.93,0);row(.45,1.03,0);const M=ring.length;P.push(0,.97,0);for(let r=0;r<3;r++)for(let i=0;i<M;i++){const a=r*M+i,b=r*M+(i+1)%M;I.push(a,a+M,b,b,a+M,b+M)}for(let i=0;i<M;i++)I.push(3*M+i,4*M,3*M+(i+1)%M);
    const g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);const flat=g.toNonIndexed();flat.computeVertexNormals();
    const m=this.mesh=new T.InstancedMesh(flat,new T.MeshStandardMaterial({color:0xffffff,transparent:true,opacity:.72,roughness:.22,side:T.DoubleSide,forceSinglePass:true}),this.n);for(let i=0;i<this.n;i++)m.setColorAt(i,new T.Color(1,1,1));m.count=0;m.visible=false;m.frustumCulled=false;m.name='stall sheets';m.renderOrder=2;this.d=new T.Object3D;this.c=new T.Color}
  frame(dt,p){this.w-=dt;const W=this.G.weather;if(this.w>0||!W.busy&&!W.rain&&!this.k.size)return;this.w=.5;
    // half a minute after the rain they are folded up again
    const S=this.G.life?.stalls||[],R=this.G.q.low?60:110;for(const s of S){const f=FIT[s.kind];if(!f)continue;const d=Math.abs(s.x-p.x)+Math.abs(s.z-p.z),r=W.rainAt(s.x,s.z),has=this.k.get(s);if(d>R){if(has!==undefined)this.k.delete(s);continue}if(r>.12&&has===undefined){if(Math.random()<.35)this.k.set(s,30)}else if(has!==undefined){if(r>.05)this.k.set(s,30);else if(has<=0)this.k.delete(s);else this.k.set(s,has-.5)}}
    const m=this.mesh,o=this.d;let n=0;for(const s of this.k.keys()){if(n>=this.n)break;const f=FIT[s.kind],h=Math.abs(Math.sin(s.x*12.9898+s.z*78.233)*43758.5)%1;o.position.set(s.x,s.y+f[2],s.z);o.rotation.y=s.h;o.scale.set(f[0],f[3]-f[2],f[1]);o.updateMatrix();m.setMatrixAt(n,o.matrix);m.setColorAt(n++,this.c.setRGB(...TINT[h*5|0]))}
    m.count=n;m.visible=n>0;m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true}
}
