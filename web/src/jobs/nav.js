// Ways through the square for jobs: only roads you can really get through, on the left side, wide roads first for big vehicles.
import {Heap} from '../graph.js';
// The two halves of the highway are two one-way roads in the data (each drawn 14 or 20 m wide, really 12 and 8.5 m).
export const oneway=e=>e.c==='trunk'&&e.w>=14,wide=e=>oneway(e)?e.w>16?8.5:12:e.w,lane=e=>oneway(e)?1.9:e.w>=7?1.7:e.w>=5?1:.45;
// size of a vehicle: 0 two wheels or on foot, 1 car, 2 bus
export const sizeOf=k=>k==='bus'||k==='truck'?2:k==='car'||k==='van'||k==='auto'?1:0;
// everyday speeds (m/s) and seconds lost at each corner; used for time limits, checked with tools/jobs_test.mjs
const PACE={walk:[3.6,0],cycle:[6.6,.5],moto:[11,1.5],auto:[8.2,1.4],car:[11,2],van:[10,2.4],bus:[9,3.6],truck:[9,3.6]};
export const key=e=>[...e.pts[0],...e.pts[e.pts.length-1]].map(v=>Math.round(v)).join();
const seg=(p,ax,az,bx,bz)=>{const dx=bx-ax,dz=bz-az,t=Math.max(0,Math.min(1,((p[0]-ax)*dx+(p[1]-az)*dz)/(dx*dx+dz*dz||1)));return Math.hypot(p[0]-ax-dx*t,p[1]-az-dz*t)};
// takes out knots: points almost on top of each other and little steps backwards
export const smooth=p=>{const o=[p[0]];for(let i=1;i<p.length;i++){const l=o[o.length-1],q=p[i],last=i===p.length-1;if(Math.hypot(q[0]-l[0],q[1]-l[1])<(last?.3:2.4)){if(last)o[o.length-1]=q;continue}const n=p[i+1];if(n&&o.length>0&&(q[0]-l[0])*(n[0]-q[0])+(q[1]-l[1])*(n[1]-q[1])<0&&Math.hypot(n[0]-q[0],n[1]-q[1])<4)continue;o.push(q)}return o};
export class Nav{
  constructor(g,W){this.g=g;this.W=W;const b=W.bounds;this.fx=b.x0+6;this.fz=b.z0+6;this.fw=(b.x1-b.x0)*2-24;this.fh=(b.z1-b.z0)*2-24;this.line={};this.all=g.edges.filter(e=>e.main&&e.pts.every(p=>W.within(p[0],p[1],18)));for(const e of this.all)if(e.x0===undefined)g.box2(e);this.pinch([])}
  // tight = [[x,z,size]..]: vehicles of that size and bigger cannot pass there
  pinch(tight){this.ok=[0,1,2].map(c=>{const bad=new Set;for(const t of tight)if(t[2]<=c)for(const e of this.all)for(let i=1;i<e.pts.length;i++)if(seg(t,...e.pts[i-1],...e.pts[i])<1)bad.add(e.id);
    const E=this.all.filter(e=>!bad.has(e.id)&&(c<2||e.w>=5)),at=new Map;for(const e of E)for(const n of[e.a,e.b])(at.get(n)||at.set(n,[]).get(n)).push(e);
    // keep the biggest connected piece
    const seen=new Set;let best=[],bl=0;for(const e0 of E){if(seen.has(e0))continue;const got=[],st=[e0];seen.add(e0);let l=0;while(st.length){const e=st.pop();got.push(e);l+=e.len;for(const n of[e.a,e.b])for(const o of at.get(n))if(!seen.has(o)){seen.add(o);st.push(o)}}if(l>bl){bl=l;best=got}}
    const S=new Set(best);return{E:best,S,at:new Map([...at].map(([k,v])=>[k,v.filter(e=>S.has(e))]))}})}
  near(x,z,c=0){let best=1e9,o=null;for(const e of this.ok[c].E){if(x<e.x0-best||x>e.x1+best||z<e.z0-best||z>e.z1+best)continue;for(let i=1;i<e.pts.length;i++){const a=e.pts[i-1],b=e.pts[i],dx=b[0]-a[0],dz=b[1]-a[1],t=Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1))),d=Math.hypot(x-a[0]-dx*t,z-a[1]-dz*t);if(d<best){best=d;o=o||{};o.e=e;o.s=e.at[i-1]+t*(e.at[i]-e.at[i-1]);o.d=d;o.h=Math.atan2(dx,dz)}}}return o}
  // how far left of the middle to go there: the measured line round parked things, else the plain lane
  off(e,s,dir){const U=e.jl??=[this.line[key(e)+'+'],this.line[key(e)+'-']],u=U[dir>0?0:1];if(!u)return lane(e);const f=Math.max(0,Math.min(u.length-1.001,s/e.len*(u.length-1))),i=f|0;return(u[i]+(u[i+1]-u[i])*(f-i))/10*dir}
  // point s metres from the a end, going in direction dir, on the left side
  P(e,s,dir,off=this.off(e,s,dir)){return this.g.at(e,dir>0?s:e.len-s,dir,off)}
  // a: {x,z,h?} b: {x,z,dir?}. gives {pts,metres,end:{x,z,h,e,s,dir}}; h = which way the vehicle faces now
  // rough = without the way round parked things, which costs the most; finish() puts it in for the one that is taken
  finish(r){if(r?.rough){r.pts=this.clear(r.pts);r.rough=false}return r}
  route(a,b,c=0,rough=false){const N=this.ok[c],A=this.near(a.x,a.z,c),B=b.e&&N.S.has(b.e)?b:this.near(b.x,b.z,c);if(!A||!B)return null;const rate=(e,dir)=>(c===2?(e.w<7?4:1):c===1?(e.w<5?2.2:1):1)*(dir<0&&oneway(e)?9:1),cost=(e,n)=>e.len*rate(e,e.a===n?1:-1),turn=dir=>a.h===undefined||Math.cos(a.h-A.h)*dir>-.2?0:/* a car cannot turn round in a narrow lane: rather on and round the block */c&&A.e.w<6?150:12,into=dir=>b.dir&&b.dir!==dir?14:0;
    const legs=[];let total=0;
    if(A.e===B.e&&!(oneway(A.e)&&B.s<A.s-3)){const dir=B.s>=A.s?1:-1;legs.push([A.e,A.s,B.s,dir]);total=Math.abs(A.s-B.s)}
    else{const D=new Map([[A.e.b,(A.e.len-A.s)*rate(A.e,1)+turn(1)]]),from=new Map,done=new Set;{const v=A.s*rate(A.e,-1)+turn(-1);if(v<(D.get(A.e.a)??1e9))D.set(A.e.a,v)}
      const Q=new Heap;for(const[k,v]of D)Q.put(k,v);for(;;){const n=Q.take(),m=Q.d;if(n<0||done.has(B.e.a)&&done.has(B.e.b))break;if(done.has(n))continue;done.add(n);for(const e of N.at.get(n)||[]){const o=e.a===n?e.b:e.a,v=m+cost(e,n);if(v<(D.get(o)??1e9)){D.set(o,v);from.set(o,e);Q.put(o,v)}}}
      const da=(D.get(B.e.a)??1e9)+B.s*rate(B.e,1)+into(1),db=(D.get(B.e.b)??1e9)+(B.e.len-B.s)*rate(B.e,-1)+into(-1);if(Math.min(da,db)>=1e9)return null;let n=da<=db?B.e.a:B.e.b;legs.push(da<=db?[B.e,0,B.s,1]:[B.e,B.e.len,B.s,-1]);while(from.has(n)){const e=from.get(n),o=e.a===n?e.b:e.a;legs.unshift(e.b===n?[e,0,e.len,1]:[e,e.len,0,-1]);n=o}
      legs.unshift(n===A.e.b?[A.e,A.s,A.e.len,1]:[A.e,A.s,0,-1]);for(const l of legs)total+=Math.abs(l[1]-l[2])}
    const pts=[];legs.forEach(([e,s0,s1,dir],i)=>{const off=lane(e),own=(dir>0?this.line[key(e)+'+']:this.line[key(e)+'-']),L=Math.abs(s1-s0),cut=Math.min(off+1.5,L*.3),f=s0+(i?cut:0)*dir,t=s1-(i<legs.length-1?cut:0)*dir,ss=[f];for(const d of dir>0?e.at:[...e.at].reverse())if((d-f)*dir>.8&&(t-d)*dir>.8)ss.push(d);ss.push(t);if(own){for(let d=f+3*dir;(t-d)*dir>1.5;d+=3*dir)ss.push(d);ss.sort((a,b)=>(a-b)*dir)}for(const s of ss){const q=this.P(e,s,dir);pts.push([q.x,q.z])}});
    const l=legs[legs.length-1],q=this.P(l[0],l[2],l[3]);return{wrong:legs.reduce((m,l)=>m+(l[3]<0&&oneway(l[0])?Math.abs(l[1]-l[2]):0),0),rough,pts:rough?smooth(pts):this.clear(smooth(pts)),metres:total,wide:legs.reduce((m,l)=>Math.min(m,wide(l[0])),99),end:{x:q.x,z:q.z,h:q.h,e:l[0],s:l[2],dir:l[3],w:wide(l[0])}}}
  // somewhere d0..d1 metres of road away. ok(point) can refuse. gives a route() answer
  away(a,d0,d1,c=0,ok){const N=this.ok[c].E.filter(e=>e.len>=14&&a.x>e.x0-d1&&a.x<e.x1+d1&&a.z>e.z0-d1&&a.z<e.z1+d1&&e.pts.some((p,i)=>seg([a.x,a.z],...(e.pts[i-1]||p),...p)<d1));if(!N.length)return null;let best=null,bad=1e9;for(let k=0,n=0;k<240&&n<30;k++){const e=N[Math.random()*N.length|0];const s=6+Math.random()*(e.len-12),q=this.g.at(e,s),far=Math.hypot(q.x-a.x,q.z-a.z);if(far>d1||far<d0*.45||!this.W.within(q.x,q.z,32))continue;n++;const r=this.route(a,{x:q.x,z:q.z,e,s},c,true);if(!r||r.wrong>12||ok&&!ok(r.end))continue;const o=r.metres<d0?d0-r.metres:r.metres>d1?r.metres-d1:0;if(!o)return this.finish(r);if(o<bad){bad=o;best=r}}return this.finish(best)}
  // ---- round what stands in the way, with the picture of free ground (data/free.bin, a bit per half metre)
  free(i,j){const W=this.fw,k=j*W+i;return i>0&&j>0&&i<W&&j<this.fh&&this.bits[k>>3]>>(k&7)&1}
  clear(pts){if(!this.bits||pts.length<2)return pts;const O=[this.fx,this.fz],c=(v,o)=>Math.round((v-O[o])*2),L=[];for(let i=1;i<pts.length;i++){const[a,b]=pts[i-1],[x,z]=pts[i],l=Math.hypot(x-a,z-b),n=Math.max(1,Math.ceil(l*2));for(let k=i>1?1:0;k<=n;k++)L.push([a+(x-a)*k/n,b+(z-b)*k/n,k===n||k===0&&i===1])}
    const ok=L.map(p=>this.free(c(p[0],0),c(p[1],1)));if(ok.every(v=>v))return pts;const out=[];let i=0;while(i<L.length){if(ok[i]){if(L[i][2])out.push([L[i][0],L[i][1]]);i++;continue}let a=Math.max(0,i-7),b=i;while(b<L.length&&!(ok[b]&&(ok[b+1]??1)&&(ok[b+2]??1)))b++;b=Math.min(L.length-1,b+6);while(a>0&&!ok[a])a--;while(b<L.length-1&&!ok[b])b++;
      const w=ok[a]&&ok[b]?this.round(c(L[a][0],0),c(L[a][1],1),c(L[b][0],0),c(L[b][1],1)):null;if(w){while(out.length&&Math.hypot(out[out.length-1][0]-L[a][0],out[out.length-1][1]-L[a][1])<.4+(i-a)*.5&&out.length>1)out.pop();for(const p of w)out.push(p)}else for(let k=i;k<=b;k++)if(L[k][2])out.push([L[k][0],L[k][1]]);i=b+1}
    const e=pts[pts.length-1];if(Math.hypot(out[out.length-1][0]-e[0],out[out.length-1][1]-e[1])>.6)out.push(e);return out}
  // shortest free way over a few metres (towards the goal first: this is the dearest part of a route on a phone), then pulled straight
  round(x0,z0,x1,z1){const M=16,ax=Math.min(x0,x1)-M,az=Math.min(z0,z1)-M,W=Math.abs(x0-x1)+2*M+1,H=Math.abs(z0-z1)+2*M+1;if(W*H>40000)return null;const D=new Float32Array(W*H).fill(1e9),F=new Int32Array(W*H).fill(-1),B=[],at=(i,j)=>(j-az)*W+i-ax,end=at(x1,z1),seen=new Uint8Array(W*H),left=(i,j)=>{const a=Math.abs(i-x1),b=Math.abs(j-z1);return a>b?a+.41*b:b+.41*a};let b=0;const put=(k,d)=>{(B[Math.max(b,d*2|0)]??=[]).push(k)};D[at(x0,z0)]=0;put(at(x0,z0),left(x0,z0));
    const tight=(i,j)=>!this.free(i+1,j)||!this.free(i-1,j)||!this.free(i,j+1)||!this.free(i,j-1);for(;b<B.length;b++)for(let q=0;q<(B[b]?.length||0);q++){const k=B[b][q],d=D[k];if(seen[k])continue;seen[k]=1;if(k===end){b=1e9;break}const i=k%W+ax,j=(k/W|0)+az;for(let m=0;m<8;m++){const di=[1,-1,0,0,1,1,-1,-1][m],dj=[0,0,1,-1,1,-1,1,-1][m],I=i+di,J=j+dj;if(I<ax||J<az||I>=ax+W||J>=az+H||!this.free(I,J))continue;const e=at(I,J),v=d+(m>3?1.41:1)+(tight(I,J)?2.6:0);if(v<D[e]){D[e]=v;F[e]=k;put(e,v+left(I,J))}}}
    if(D[end]>=1e9)return null;const P=[];for(let k=end;k>=0;k=F[k])P.unshift([k%W+ax,(k/W|0)+az]);const T=[0];for(const p of P)T.push(T[T.length-1]+(tight(p[0],p[1])?1:0));
    // straight on only if it does not brush past more corners than the found way does
    const see=(i,k)=>{const a=P[i],b=P[k],n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])*1.5);let t=0;for(let m=1;m<n;m++){const x=Math.round(a[0]+(b[0]-a[0])*m/n),y=Math.round(a[1]+(b[1]-a[1])*m/n);if(!this.free(x,y))return false;if(tight(x,y))t+=.67}return t<=T[k+1]-T[i]+.1},O=[P[0]];let i=0;while(i<P.length-1){let k=P.length-1;while(k>i+1&&!see(i,k))k--;O.push(P[k]);i=k}return O.map(p=>[p[0]/2+this.fx,p[1]/2+this.fz])}
  corners(pts){let n=0,h=null,back=0;for(let i=1;i<pts.length;i++){const dx=pts[i][0]-pts[i-1][0],dz=pts[i][1]-pts[i-1][1],l=Math.hypot(dx,dz);if(l<.6)continue;const a=Math.atan2(dx,dz);if(h!==null){const d=Math.abs(((a-h+Math.PI)%6.28319+6.28319)%6.28319-Math.PI);back+=d;if(back>.6){n++;back=0}else back*=Math.exp(-l/14)}h=a}return n}
  // seconds a calm driver needs
  secs(r,kind){const[v,t]=PACE[kind]||PACE.moto;return r.metres/v+this.corners(r.pts)*t+2}
}
// top of the roof over a point
export function roof(W,x,z,y){for(const t of W.near(x,z))for(const b of t.polys)if(x>b.x0&&x<b.x1&&z>b.z0&&z<b.z1&&b.y+b.h>y&&W.inside(x,b.y+b.h*.5,z))y=Math.max(y,b.y+b.h);return y}
