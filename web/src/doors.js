// The driver's door swings open when he gets in or out of a car. The models are one piece, so the door is cut out of the body while it is open (a few tenths of a second)
// and the untouched body is put back afterwards: nothing is added to the scene the rest of the time.
import * as THREE from 'three';
const v=new THREE.Vector3,M=new THREE.Matrix4,ease=k=>k<=0?0:k>=1?1:k*k*(3-2*k);
export class Doors{
  constructor(G){this.G=G;this.d=null;this.want=null;G.on('enter',()=>{const V=G.player.veh;this.ask(V,.10,.42)});G.on('exit',()=>{const K=G.player.kept;if(K)this.ask(K.v,.0,.62)});G.on('mode',()=>{if(this.d)this.shut()})}
  ask(V,wait,T){if(this.G.camera?.view==='first'||!V?.toS||!V.ready)return;this.want={V,wait,T,n:0}}
  tick(dt){const W=this.want;if(W){const S=this.G.moves?.ride?.sh;if(!W.side&&S?.d)W.side=(S.d[0]>0)===S.on?1:-1;if(W.side||++W.n>3){this.want=null;try{this.open(W.V,W.side||-1,W.T)}catch(e){console.warn('door',e)}}}
    const d=this.d;if(!d)return;d.t+=dt;const k=ease(d.t/.13)*(1-ease((d.t-d.T)/.2));for(const g of d.turn)g.rotation.y=-d.side*1.0*k;if(d.t>d.T+.2)this.shut()}
  open(V,side,T){this.shut();const s=this.G.player.specs[V.type],w=V.sideBox;if(!w||s.two)return;V.body.updateWorldMatrix(true,true);const inv=M.copy(V.body.matrixWorld).invert().premultiply(V.toS).clone(),W=s.wid/2,y0=w.x1>s.base/2-.15?.84:.24,ys=w.y0-.01,yt=w.y1+.035,xa=w.x0-.045,xb=w.x1+.035;
    // two parts: the metal below the window, and the frame round it with a slanting front. A plane keeps what has a*ahead+b*up+c*out >= d
    const slope=(xb-w.top)/Math.max(.1,yt-ys),low=[[1,0,0,xa],[-1,0,0,-xb],[0,1,0,y0],[0,-1,0,-ys],[0,0,1,W-.21]],up=[[1,0,0,xa],[-1,-slope,0,-xb-slope*ys],[0,1,0,ys],[0,-1,0,-yt],[0,.30,1,W-.21+.30*ys]],D={V,side,t:0,T,cut:[],add:[],turn:[]},L=[];V.body.traverse(o=>{if(o.isMesh&&!o.isInstancedMesh&&o.visible&&o.geometry.index)L.push(o)});
    for(const o of L){const m=inv.clone().multiply(o.matrixWorld),g=o.geometry,I=g.index.array,P=g.attributes.position,n=P.count,Q=new Float32Array(n*3);for(let i=0;i<n;i++){v.fromBufferAttribute(P,i).applyMatrix4(m);Q[i*3]=v.z;Q[i*3+1]=v.y;Q[i*3+2]=v.x*side}
      const N=[],A=Object.entries(g.attributes),keep=[],size=A.reduce((a,[,q])=>a+q.itemSize,0)+3,at=i=>{const p=[Q[i*3],Q[i*3+1],Q[i*3+2]];for(const[,q]of A)for(let c=0;c<q.itemSize;c++)p.push(q.getComponent(i,c));return p},door=[],rest=[];
      const split=(poly,pl)=>{const a=[],b=[],f=p=>pl[0]*p[0]+pl[1]*p[1]+pl[2]*p[2]-pl[3];for(let i=0;i<poly.length;i++){const p=poly[i],q=poly[(i+1)%poly.length],x=f(p),y=f(q);(x>=0?a:b).push(p);if(x>=0!==y>=0){const t=x/(x-y),r=p.map((u,k)=>u+(q[k]-u)*t);a.push(r);b.push(r)}}return[a,b]},fan=(to,p)=>{for(let i=2;i<p.length;i++)to.push(p[0],p[i-1],p[i])};
      for(let i=0;i<I.length;i+=3){const a=I[i]*3,b=I[i+1]*3,c=I[i+2]*3;const x0=Math.min(Q[a],Q[b],Q[c]),x1=Math.max(Q[a],Q[b],Q[c]),h0=Math.min(Q[a+1],Q[b+1],Q[c+1]),h1=Math.max(Q[a+1],Q[b+1],Q[c+1]),z1=Math.max(Q[a+2],Q[b+2],Q[c+2]);if(x1<=xa||x0>=xb||h1<=y0||h0>=yt||z1<W-.36){keep.push(I[i],I[i+1],I[i+2]);continue}
        let left=[[at(I[i]),at(I[i+1]),at(I[i+2])]],hit=false;const out=[];for(const box of[low,up]){const next=[];for(let q of left){const off=[];for(const pl of box){const[u,w]=split(q,pl);if(w.length>2)off.push(w);q=u;if(q.length<3)break}if(q.length>2){hit=true;fan(door,q);next.push(...off)}else next.push(...off.length?off:[])}left=next}
        if(!hit)keep.push(I[i],I[i+1],I[i+2]);else for(const q of left)fan(rest,q)}
      if(!door.length)continue;const make=(T,both)=>{const h=new THREE.BufferGeometry;let k=3;for(const[name,q]of A){const F=new Float32Array(T.length*q.itemSize);for(let i=0;i<T.length;i++)for(let c=0;c<q.itemSize;c++)F[i*q.itemSize+c]=T[i][k+c];h.setAttribute(name,new THREE.BufferAttribute(F,q.itemSize));k+=q.itemSize}const J=[];for(let i=0;i<T.length;i+=3){J.push(i,i+1,i+2);if(both)J.push(i,i+2,i+1)}h.setIndex(J);const e=new THREE.Mesh(h,o.material);e.castShadow=o.castShadow;e.receiveShadow=o.receiveShadow;e.renderOrder=o.renderOrder;return e};
      const cut=new THREE.BufferAttribute(new(n>65535?Uint32Array:Uint16Array)(keep),1);D.cut.push([g,g.index,cut]);g.setIndex(cut);
      // hinge: a frame at the front edge of the door
      const back=V.toS.clone().invert(),hin=new THREE.Group,turn=new THREE.Group,e=make(door,true);hin.applyMatrix4(back.multiply(new THREE.Matrix4().makeTranslation(side*(W-.05),0,xb)));e.applyMatrix4(new THREE.Matrix4().makeTranslation(-side*(W-.05),0,-xb).multiply(m));turn.add(e);hin.add(turn);V.body.add(hin);D.turn.push(turn);D.add.push([hin,e]);if(rest.length){const r=make(rest,false),h=new THREE.Group;h.applyMatrix4(V.toS.clone().invert());r.applyMatrix4(m);h.add(r);V.body.add(h);D.add.push([h,r])}}
    if(D.cut.length){this.d=D;this.count=(this.count|0)+1}}
  shut(){const d=this.d;if(!d)return;this.d=null;for(const[g,full,cut]of d.cut){if(g.index===cut)g.setIndex(full)}for(const[h,e]of d.add){h.removeFromParent();e.geometry.dispose()}}
}
