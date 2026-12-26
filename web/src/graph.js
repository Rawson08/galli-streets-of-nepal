import{crossings}from'./lanes.js';
// Road network: lanes to drive on, the nearest road, and the shortest way between two places.
// the nearest open place comes out first
export class Heap{
  constructor(){this.k=[];this.v=[]}
  put(v,k){const V=this.v,K=this.k;let i=V.length;while(i){const p=i-1>>1;if(K[p]<=k)break;K[i]=K[p];V[i]=V[p];i=p}K[i]=k;V[i]=v}
  // takes the first one out: its number, with its distance in .d; -1 when empty
  take(){const V=this.v,K=this.k,n=V.length-1;if(n<0)return-1;const o=V[0];this.d=K[0];const v=V.pop(),k=K.pop();if(n){let i=0;for(;;){let c=2*i+1;if(c>=n)break;if(c+1<n&&K[c+1]<K[c])c++;if(K[c]>=k)break;K[i]=K[c];V[i]=V[c];i=c}K[i]=k;V[i]=v}return o}
}
export class Graph{
  constructor(roads){this.nodes=[];this.edges=[];const S=6,cell=new Map(),segs=[];
    // roads that stop just short of another road are joined to it
    const R=roads.map(r=>{const p=[];for(let i=0;i<r.p.length;i+=2)p.push([r.p[i],r.p[i+1]]);return{c:r.c,w:r.w,p,o1:r.o1}});
    for(const r of R)this.box(r);for(const r of R)for(const e of[0,1]){const P=e?r.p[r.p.length-1]:r.p[0];let best=S,to=null;for(const o of R){if(o===r||P[0]<o.x0-S||P[0]>o.x1+S||P[1]<o.z0-S||P[1]>o.z1+S)continue;for(let i=0;i+1<o.p.length;i++){const a=o.p[i],b=o.p[i+1],dx=b[0]-a[0],dz=b[1]-a[1],t=Math.max(0,Math.min(1,((P[0]-a[0])*dx+(P[1]-a[1])*dz)/(dx*dx+dz*dz||1))),q=[a[0]+dx*t,a[1]+dz*t],d=Math.hypot(P[0]-q[0],P[1]-q[1]);if(d<best){best=d;to=[o,i,t,q]}}}
      if(to){const[o,i,t,q]=to;if(t>.001&&t<.999&&!o.p.some(k=>Math.hypot(k[0]-q[0],k[1]-q[1])<.4))o.p.splice(i+1,0,q);if(best>.4)e?r.p.push(q):r.p.unshift(q);this.box(r);this.box(o)}}
    crossings(R); // traffic: a junction where roads cross at the same level
    const node=(x,z)=>{const X=Math.round(x),Z=Math.round(z),k=X*65536+Z;for(let a=-1;a<2;a++)for(let b=-1;b<2;b++){const n=cell.get((X+a)*65536+Z+b);if(n!==undefined&&Math.hypot(this.nodes[n].x-x,this.nodes[n].z-z)<.8)return n}const i=this.nodes.length;this.nodes.push({id:i,x,z,e:[]});cell.set(k,i);return i};
    const use=new Map();for(const r of R){r.n=r.p.map(p=>node(...p));r.n.forEach((n,i)=>use.set(n,(use.get(n)||0)+(i&&i<r.n.length-1?1:1)))}
    for(const r of R){let s=0;for(let i=1;i<r.n.length;i++)if(i===r.n.length-1||use.get(r.n[i])>1){const pts=r.p.slice(s,i+1),a=r.n[s],b=r.n[i];s=i;let L=0;const at=[0];for(let k=1;k<pts.length;k++)at.push(L+=Math.hypot(pts[k][0]-pts[k-1][0],pts[k][1]-pts[k-1][1]));if(L<.5)continue;const e={id:this.edges.length,a,b,pts,at,len:L,w:r.w,c:r.c,o1:r.o1/* one way, beside an island: only from the first point to the last */};this.edges.push(e);this.nodes[a].e.push(e);this.nodes[b].e.push(e)}}
    // biggest connected piece = "main"; anything else is a cut-off stub
    const seen=new Array(this.nodes.length).fill(-1);let id=0,big=[0,0];for(let i=0;i<seen.length;i++){if(seen[i]>=0||!this.nodes[i].e.length)continue;let n=0,st=[i];seen[i]=id;while(st.length){const k=st.pop();for(const e of this.nodes[k].e){n+=e.len;const o=e.a===k?e.b:e.a;if(seen[o]<0){seen[o]=id;st.push(o)}}}if(n>big[1])big=[id,n];id++}
    for(const e of this.edges)e.main=seen[e.a]===big[0]}
  box(r){r.x0=r.z0=1e9;r.x1=r.z1=-1e9;for(const[x,z]of r.p){if(x<r.x0)r.x0=x;if(x>r.x1)r.x1=x;if(z<r.z0)r.z0=z;if(z>r.z1)r.z1=z}}
  box2(e){const b={p:e.pts};this.box(b);e.x0=b.x0;e.x1=b.x1;e.z0=b.z0;e.z1=b.z1}
  // point and heading s metres along an edge; dir +1 = a to b; off = metres to the LEFT of travel (Nepal drives on the left)
  at(e,s,dir=1,off=0,out={}){let d=dir>0?s:e.len-s;d=Math.max(0,Math.min(e.len,d));/* most callers go along a road: begin where the last one was */let i=e.hint||1;if(e.at[i-1]>=d&&i>1)i=1;while(i<e.at.length-1&&e.at[i]<d)i++;e.hint=i;const a=e.pts[i-1],b=e.pts[i],l=e.at[i]-e.at[i-1]||1,t=(d-e.at[i-1])/l,dx=(b[0]-a[0])/l*dir,dz=(b[1]-a[1])/l*dir;out.x=a[0]+(b[0]-a[0])*t+dz*off;out.z=a[1]+(b[1]-a[1])*t-dx*off;/* the heading of each piece is worked out once */const H=e.hd??=new Float64Array(e.pts.length).fill(9);let h=H[i];if(h===9)h=H[i]=Math.atan2(b[0]-a[0],b[1]-a[1]);out.h=dir>0?h:h>0?h-Math.PI:h+Math.PI;return out}
  nearest(x,z,main=true){let best=1e9,o=null;for(const e of this.edges){if(main&&!e.main)continue;if(e.x0===undefined)this.box2(e);if(x<e.x0-best||x>e.x1+best||z<e.z0-best||z>e.z1+best)continue;for(let i=1;i<e.pts.length;i++){const a=e.pts[i-1],b=e.pts[i],dx=b[0]-a[0],dz=b[1]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1))),X=a[0]+dx*t,Z=a[1]+dz*t,d=Math.hypot(x-X,z-Z);if(d<best){best=d;o={e,s:e.at[i-1]+t*(e.at[i]-e.at[i-1]),x:X,z:Z,d,h:Math.atan2(dx,dz)}}}}return o}
  // shortest way as a list of [x,z]; null if there is none. .length2 = metres
  route(ax,az,bx,bz){const A=this.nearest(ax,az),B=this.nearest(bx,bz);if(!A||!B)return null;const seg=(e,s,t)=>{const o=[],r=s>t;const[lo,hi]=r?[t,s]:[s,t];const q=this.at(e,lo);o.push([q.x,q.z]);e.at.forEach((d,i)=>{if(d>lo+.01&&d<hi-.01)o.push(e.pts[i])});const w=this.at(e,hi);o.push([w.x,w.z]);return r?o.reverse():o};
    if(A.e===B.e){const p=seg(A.e,A.s,B.s);p.metres=Math.abs(A.s-B.s);return p}
    const D=new Map([[A.e.a,A.s],[A.e.b,A.e.len-A.s]]),from=new Map(),done=new Set(),Q=new Heap;for(const[k,v]of D)Q.put(k,v);for(;;){const n=Q.take(),m=Q.d;if(n<0)return null;if(done.has(n))continue;done.add(n);if(done.has(B.e.a)&&done.has(B.e.b))break;for(const e of this.nodes[n].e){if(e.o1&&e.b===n)continue;const o=e.a===n?e.b:e.a,v=m+e.len;if(v<(D.get(o)??1e9)){D.set(o,v);from.set(o,e);Q.put(o,v)}}}
    const da=D.get(B.e.a)+B.s,db=D.get(B.e.b)+B.e.len-B.s;let n=da<db?B.e.a:B.e.b;let p=seg(B.e,da<db?0:B.e.len,B.s);while(from.has(n)){const e=from.get(n),o=e.a===n?e.b:e.a;p=(e.a===o?e.pts:[...e.pts].reverse()).concat(p.slice(1));n=o}p=seg(A.e,A.s,n===A.e.a?0:A.e.len).concat(p.slice(1));p.metres=Math.min(da,db);return p}
}
