// The road graph as the drivers see it: a row every 2 m along each road with the free width to the left and right of the middle,
// measured in the loaded world (kerbs, fences, walls, parked things), which ways are one-way, and where each kind of vehicle may turn.
import {inBays} from './bays.js';
const RANK={trunk:4,trunk_link:2.4,primary:4,secondary:3,tertiary:2.5,unclassified:2,residential:2,service:1};
const wrap=a=>a-Math.PI*2*Math.round(a/(Math.PI*2));
export class Lanes{
  constructor(G){this.G=G;this.w=G.world;const g=this.g=G.graph;
    for(const e of g.edges){const n=e.rows=Math.max(2,Math.round(e.len/2)+1),o={};e.step=e.len/(n-1);e.X=new Float32Array(n);e.Z=new Float32Array(n);e.TX=new Float32Array(n);e.TZ=new Float32Array(n);e.Y=new Float32Array(n).fill(NaN);e.L=new Float32Array(n).fill(NaN);e.R=new Float32Array(n).fill(NaN);e.L0=new Float32Array(n);e.R0=new Float32Array(n);let i=1;
      for(let k=0;k<n;k++){g.at(e,k*e.step,1,0,o);e.X[k]=o.x;e.Z[k]=o.z;e.TX[k]=Math.sin(o.h);e.TZ[k]=Math.cos(o.h)}
      e.one=!!e.o1||e.c==='trunk'&&e.w>=14;e.rank=RANK[e.c]??1;if(e.w<4)e.rank=Math.min(e.rank,1);e.ring=false;e.todo=n}
    // small one-way circles are roundabouts
    for(const e of g.edges)if(e.one&&e.len<60&&!e.ring){let f=e,L=0;const seen=[];while(f&&L<170&&!seen.includes(f)){seen.push(f);L+=f.len;const a=Math.atan2(f.TX[f.rows-1],f.TZ[f.rows-1]);let best=null,b=-9;for(const x of g.nodes[f.b].e)if(x.one&&x.a===f.b){const t=-wrap(Math.atan2(x.TX[0],x.TZ[0])-a);if(t>b){b=t;best=x}}f=best}if(f===e)for(const x of seen){x.ring=true;x.rank=5}}
    // where a divided road becomes an ordinary one, stay left of the middle
    for(const e of g.edges)if(e.o1)e.oA=g.nodes[e.a].e.some(x=>x!==e&&x.o1);
    for(const e of g.edges)if(e.one&&!e.o1){const two=n=>g.nodes[n].e.some(x=>!x.one&&x.c==='trunk');e.tA=two(e.a);e.tB=two(e.b)}
    // way = edge + direction, number 2*id (a to b) or 2*id+1 (b to a). kinds of vehicle: 0 small, 1 car, 2 big
    const N=g.edges.length*2;this.next=new Array(N);this.good=[0,1,2].map(()=>new Uint8Array(N));
    const yard=e=>{let n=0;for(let k=0;k<e.rows;k++)if(inBays(e.X[k],e.Z[k]))n++;return n>12||n>e.rows*.6},fits=(e,k)=>e.main&&!(e.yard=yard(e))&&(k===0||e.w>=(k===1?4.5:6)&&!(k===2&&e.c==='trunk_link'));
    for(let i=0;i<N;i++){const e=g.edges[i>>1],d=i&1?-1:1;if(d<0&&e.one||!e.main)continue;for(let k=0;k<3;k++)this.good[k][i]=+fits(e,k);const nd=d>0?e.b:e.a,h=this.dirAt(e,d,true),o=this.next[i]=[];
      for(const f of g.nodes[nd].e){if(f===e||!f.main)continue;for(const fd of f.a===f.b?[1,-1]:[f.a===nd?1:-1]){if(fd<0&&f.one)continue;const a=wrap(this.dirAt(f,fd,false)-h);if(Math.abs(a)>2.3)continue;o.push({i:f.id*2+(fd<0?1:0),e:f,d:fd,a,node:nd})}}}
    this.prune();
    this.live=g.edges.filter(e=>this.good[0][e.id*2]||this.good[0][e.id*2+1]);
    this.rowsIn=[];for(const e of this.live)for(let k=0;k<e.rows;k++)if(this.w.within(e.X[k],e.Z[k],4))this.rowsIn.push(e.id,k);this.cur=0;this.P=[];this.O=[];this.K=[];this.X=[];this.moved=new Map;this.nMoved=this.nGone=0;this.iv=[0,0];
    // rows by place, 8 m squares
    this.grid=new Map;for(let i=0;i<this.rowsIn.length;i+=2){const e=g.edges[this.rowsIn[i]],k=this.rowsIn[i+1],q=(e.X[k]>>3)+','+(e.Z[k]>>3);let l=this.grid.get(q);if(!l)this.grid.set(q,l=[]);l.push(e,k)}}
  prune(){
    // drop ways that lead nowhere (unless they leave the map)
    // beside the mouth of a main road nobody turns off the roundabout into a side street: that would cut across everybody coming in
    const g=this.g;for(let i=0;i<this.next.length;i++){const e=g.edges[i>>1];if(!e.ring||!this.next[i])continue;this.next[i]=this.next[i].filter(o=>{const f=o.e;if(f.ring||f.one)return true;const n=g.nodes[o.i&1?f.b:f.a];return!g.edges.some(m=>m.one&&!m.ring&&Math.hypot(g.nodes[m.b].x-n.x,g.nodes[m.b].z-n.z)<9&&g.edges.some(q=>q.ring&&(q.a===m.b||q.b===m.b)))})}
    for(let k=0;k<3;k++)for(let ch=true;ch;){ch=false;for(let i=0;i<this.next.length;i++)if(this.good[k][i]){const e=this.g.edges[i>>1],n=this.g.nodes[i&1?e.a:e.b];if(!this.w.within(n.x,n.z,8))continue;if(!this.next[i].some(o=>this.good[k][o.i])){this.good[k][i]=0;ch=true}}}}
  // heading near the start or end of an edge, over some metres so that tiny bends do not matter
  dirAt(e,d,end){const n=e.rows,m=Math.min(n-1,3),a=(d>0)===end?n-1:0,b=(d>0)===end?n-1-m:m;return end?Math.atan2(e.X[a]-e.X[b],e.Z[a]-e.Z[b]):Math.atan2(e.X[b]-e.X[a],e.Z[b]-e.Z[a])}
  forget(x,z,R){this.quiet=0;this.nCut=(this.nCut|0)+1;for(const e of this.live)for(let k=0;k<e.rows;k++)if(Math.abs(e.X[k]-x)<R&&Math.abs(e.Z[k]-z)<R)e.L[k]=e.R[k]=NaN}
  // the same for one small place
  look(x,z,R){this.quiet=0;for(let a=x-R>>3;a<=x+R>>3;a++)for(let b=z-R>>3;b<=z+R>>3;b++){const l=this.grid.get(a+','+b);if(l)for(let i=0;i<l.length;i+=2)l[i].L[l[i+1]]=l[i].R[l[i+1]]=NaN}}
  // measure up to n rows that are still unknown near x,z. true when a whole round found nothing to do
  // the rows in the squares round a place, so that a bigger town costs no more
  rowsNear(x,z,R){const C=96,I=this.rowsIn,ed=this.g.edges;if(!this.sq){this.sq=new Map;for(let i=0;i<I.length;i+=2){const e=ed[I[i]],q=Math.floor(e.X[I[i+1]]/C)*4096+Math.floor(e.Z[I[i+1]]/C);let l=this.sq.get(q);if(!l)this.sq.set(q,l=[]);l.push(I[i],I[i+1])}}
    const o=[];for(let a=Math.floor((x-R)/C);a<=Math.floor((x+R)/C);a++)for(let b=Math.floor((z-R)/C);b<=Math.floor((z+R)/C);b++){const l=this.sq.get(a*4096+b);if(l)for(const v of l)o.push(v)}return o}
  measure(x,z,n,reach){if(this.mx===undefined||Math.hypot(this.mx-x,this.mz-z)>12){this.mx=x;this.mz=z;this.quiet=0;this.cur=0;this.mine=this.rowsNear(x,z,reach)}else{x=this.mx;z=this.mz}const I=this.mine,ed=this.g.edges;let looked=0;const all=I.length/2;while(n>0&&looked<2500&&this.quiet<all){if(this.cur>=I.length)this.cur=0;const e=ed[I[this.cur]],k=I[this.cur+1];this.cur+=2;looked++;this.quiet++;if(e.L[k]===e.L[k])continue;const dx=e.X[k]-x,dz=e.Z[k]-z;if(dx*dx+dz*dz>reach*reach)continue;if(this.row(e,k)){n--;this.quiet=0}else n-=.2}return this.quiet>=all}
  // walls, poles and parked things around a place
  gather(x,z,y){const w=this.w,P=this.P,O=this.O;P.length=O.length=0;const T=w.w.tile,r=11,a0=Math.floor((x-r)/T),a1=Math.floor((x+r)/T),b0=Math.floor((z-r)/T),b1=Math.floor((z+r)/T);
    const V=this.K;V.length=0;for(let a=a0;a<=a1;a++)for(let b=b0;b<=b1;b++){const t=w.tiles.get(a+'_'+b);if(!t)continue;for(const p of t.polys)if(p.x0<x+r&&p.x1>x-r&&p.z0<z+r&&p.z1>z-r&&p.y+p.h>y+.2&&p.y<y+3)P.push(p);for(const o of t.obj){const q=w.obj[o.k],h=q.half;if(h&&Math.abs(o.x-x)<r+5&&Math.abs(o.z-z)<r+5&&Math.abs(o.y-y)<3&&!w.taken.has(o.id))(q.name==='pole'||q.tall?O:V).push(o)}}return V}
  row(e,k){const w=this.w,x=e.X[k],z=e.Z[k],top=w.height(x,z);if(top===null)return false;/* at the rim of a square whose neighbour is not there yet the road would look half as wide for ever: measured later */{const T=w.w.tile,q=e.w/2+1;for(let i=0;i<4;i++){const n=Math.floor((x+(i&1?q:-q))/T)+'_'+Math.floor((z+(i&2?q:-q))/T);if(w.w.tiles[n]&&!w.tiles.has(n))return false}}let y=top;const low=w.height(x,z,-500);
    if(low!==null&&low<top-1){const p=k>0&&e.Y[k-1]===e.Y[k-1]?e.Y[k-1]:k<e.rows-1&&e.Y[k+1]===e.Y[k+1]?e.Y[k+1]:NaN;if(p===p)y=w.height(x,z,p+.4);else if(e.rank<3.4&&k>0&&k<e.rows-1)return false}e.Y[k]=y;
    const V=this.gather(x,z,y);
    const lim=e.w/2+(e.w<9?.3:-.1),tx=e.TX[k],tz=e.TZ[k];this.flat=e.w/2-.1;
    let l=this.side(x,z,y,tz,-tx,lim),r2=this.side(x,z,y,-tz,tx,lim);if(e.tA&&k*e.step<28||e.tB&&(e.rows-1-k)*e.step<28)r2=Math.min(r2,.1);this.squeeze(x,z,tz,-tx,e.step*.5+.1,-r2,l,e.w<4?1.7:2.6);r2=-this.sq0;l=this.sq1;/* a gap in the divider does not make the road wider */if(e.one&&!e.ring&&!e.o1){const c=this.twin(e,k);if(r2>c+1)r2=c}e.L0[k]=l;e.R0[k]=r2;
    // parked things standing in the way are put at the side of the road
    const need=Math.min(l+r2-.05,this.room(e,k));for(let n=0;n<8;n++){this.free(e,k,V);if(this.iv[1]-this.iv[0]>=need)break;let o=null,m=0;for(const q of V){const c=this.over(e,k,q);if(c>m){m=c;o=q}}if(!o)break;const i=V.indexOf(o);if(this.settle(o,e,k)){if(this.over(e,k,o)>=m-.02)V.splice(i,1)}else{w.taken.add(o.id);V.splice(i,1);this.nGone++}w.dirty=true}
    this.apply(e,k,V);
    // too narrow for some: they must not come this way
    this.free(e,k,V);const W=this.iv[1]-this.iv[0],m=W<1.2?0:W<2.1?1:W<2.9?2:3;if(m<3&&k>0&&k<e.rows-1&&e.min===undefined||m<e.min){e.min=m;for(let q=m;q<3;q++)this.good[q][e.id*2]=this.good[q][e.id*2+1]=0;this.prune()}return true}
  // room to the right up to the middle strip of a divided road, reckoned from the carriageway the other way
  twin(e,k){const x=e.X[k],z=e.Z[k],tx=e.TX[k],tz=e.TZ[k];let m=99,c=99;for(let a=x-24>>3;a<=x+24>>3;a++)for(let b=z-24>>3;b<=z+24>>3;b++){const l=this.grid.get(a+','+b);if(l)for(let i=0;i<l.length;i+=2){const f=l[i],j=l[i+1];if(f===e||!f.one||f.ring||f.TX[j]*tx+f.TZ[j]*tz>-.9)continue;const dx=f.X[j]-x,dz=f.Z[j]-z,al=Math.abs(dx*tx+dz*tz),r=dz*tx-dx*tz;if(r>5&&r<24&&al<14&&al<m){m=al;c=r/2-1.7}}}return c}
  // how much of the road parked things must leave free: near a junction two cars have to pass each other, or the queues from both sides lock
  room(e,k){if(e.w<4)return 1.7;if(e.w>=9)return 6;if(e.w<5||e.one)return 3.1;const s=k*e.step,N=this.g.nodes;return s<15&&N[e.a].e.length>2||e.len-s<15&&N[e.b].e.length>2?4.4:3.1}
  // length and width of a parked thing; where a longer kind may take its place later (world.js, k1) that one counts
  H(o){const O=this.w.obj,a=O[o.k].half,b=o.k1===undefined?null:O[o.k1].half;return a&&b&&b[0]>a[0]?b:a}
  // the strip [from,to] (metres left of the middle) that o covers at a row; false if it does not reach this row
  strip(e,k,o,pad=.12){const h=o.half||this.H(o),s=o.s||1,dx=o.x-e.X[k],dz=o.z-e.Z[k],tx=e.TX[k],tz=e.TZ[k],al=dx*tx+dz*tz,la=dx*tz-dz*tx,c=Math.abs(o.c*tx-o.n*tz),q=Math.abs(o.c*tz+o.n*tx);if(Math.abs(al)>(h[0]*c+h[1]*q)*s+e.step*.5+.15)return false;const w=(h[0]*q+h[1]*c)*s+pad;this.s0=la-w;this.s1=la+w;return true}
  over(e,k,o){if(!this.strip(e,k,o))return 0;return Math.max(0,Math.min(this.s1,e.L0[k])-Math.max(this.s0,-e.R0[k]))}
  // the widest strip of road left free by the things in V (and one more, z)
  free(e,k,V,z=null){let a=-e.R0[k],b=e.L0[k];for(let i=0;i<=V.length;i++){const o=i<V.length?V[i]:z;if(!o||o===this.skip||!this.strip(e,k,o)||this.s1<=a||this.s0>=b)continue;if(this.s0-a>b-this.s1)b=Math.max(a,this.s0);else a=Math.min(b,this.s1)}this.iv[0]=a;this.iv[1]=b}
  // free width of a row with parked things and vehicles left by the player taken away
  apply(e,k,V){let on=this.fit(e,k,V),a=this.iv[0],b=this.iv[1];
    // too tight for a car beside a left thing: the verge counts too, two wheels up on it
    if(on&&b-a<2.3&&e.vL&&e.vL[k]+e.vR[k]>.1){const l=e.L0[k],r=e.R0[k];e.L0[k]=l+e.vL[k];e.R0[k]=r+e.vR[k];this.fit(e,k,V);e.L0[k]=l;e.R0[k]=r;if(this.iv[1]-this.iv[0]>b-a+.1){a=this.iv[0];b=this.iv[1]}}e.L[k]=b;e.R[k]=-a}
  fit(e,k,V){this.free(e,k,V);let a=this.iv[0],b=this.iv[1],on=false;for(const o of this.X){if(!this.strip(e,k,o)||this.s1<=a||this.s0>=b)continue;on=true;const l=this.sideOf(e,k,o,V);this.strip(e,k,o);const a1=l?Math.max(a,this.s1):a,b1=l?b:Math.min(b,this.s0);if(b1-a1>1.1){a=a1;b=b1}}this.iv[0]=a;this.iv[1]=b;return on}
  // how far one could get beyond the edge of the road with two wheels: over a low kerb, not into walls, poles or ditches
  verge(e,k){const x=e.X[k],z=e.Z[k],y=e.Y[k],go=(nx,nz,s0)=>{let py=this.w.height(x+nx*s0,z+nz*s0,y+.4),ok=0;if(py===null)return 0;for(let s=.2;s<1.25;s+=.2){const X=x+nx*(s0+s),Z=z+nz*(s0+s),h=this.w.height(X,Z,py+.4);if(this.hit(X,Z)||h===null||Math.abs(h-py)>.2||Math.abs(h-y)>.28)break;ok=s;py=h}return Math.max(0,ok-.1)};
    if(!e.vL){e.vL=new Float32Array(e.rows);e.vR=new Float32Array(e.rows)}this.gather(x,z,y);e.vL[k]=go(e.TZ[k],-e.TX[k],e.L0[k]);e.vR[k]=go(-e.TZ[k],e.TX[k],e.R0[k])}
  // something was left on the road or taken away: look at the rows around it again
  // on which side of a thing in the road is there more room? decided once for the whole thing, or the rows would send people to different sides
  sideOf(e,k,o,V){const M=this.sd??=new Map,key=e.id;let m=M.get(o);if(!m||m.x!==o.x||m.z!==o.z){M.set(o,m={x:o.x,z:o.z,e:new Map});if(M.size>40)M.delete(M.keys().next().value)}let v=m.e.get(key);if(v===undefined){let l=99,r=99,lv=99,rv=99;for(let j=Math.max(0,k-6);j<=Math.min(e.rows-1,k+6);j++){if(!this.strip(e,j,o))continue;const s0=this.s0,s1=this.s1;this.free(e,j,V);const p=this.iv[1]-Math.max(s1,this.iv[0]),q=Math.min(s0,this.iv[1])-this.iv[0];l=Math.min(l,p);r=Math.min(r,q);lv=Math.min(lv,p+(e.vL?.[j]||0));rv=Math.min(rv,q+(e.vR?.[j]||0))}m.e.set(key,v=Math.max(l,r)<2.3?lv>=rv:l>=r)}return v}
  touch(x,z,R=9){for(const o of this.X)if(Math.abs(o.x-x)+Math.abs(o.z-z)<1){for(let a=x-R>>3;a<=x+R>>3;a++)for(let b=z-R>>3;b<=z+R>>3;b++){const l=this.grid.get(a+','+b);if(l)for(let i=0;i<l.length;i+=2){const e=l[i],k=l[i+1];if(e.w<9&&e.L[k]===e.L[k]&&this.strip(e,k,o,.6))this.verge(e,k)}}this.sd?.delete(o)}
    for(let a=x-R>>3;a<=x+R>>3;a++)for(let b=z-R>>3;b<=z+R>>3;b++){const l=this.grid.get(a+','+b);if(l)for(let i=0;i<l.length;i+=2){const e=l[i],k=l[i+1];if(e.L[k]!==e.L[k])continue;const V=this.K;V.length=0;for(const t of this.w.near(e.X[k],e.Z[k]))for(const o of t.obj){const q=this.w.obj[o.k];if(q.half&&q.name!=='pole'&&!q.tall&&Math.abs(o.x-e.X[k])<14&&Math.abs(o.z-e.Z[k])<14&&Math.abs(o.y-e.Y[k])<3&&!this.w.taken.has(o.id))V.push(o)}this.apply(e,k,V)}}}
  // find the nearest place at the side of the road for a parked vehicle, as people park: along the road, or bikes nose to the wall
  // nobody parks in the mouth of a junction if there is another place
  mouth(e,x,z,hx){for(const i of[e.a,e.b]){const n=this.g.nodes[i];if(n.e.length>2&&Math.hypot(n.x-x,n.z-z)<e.w/2+hx+2.5)return true}return false}
  settle(o,e,k){const w=this.w,q=w.obj[o.k],h=this.H(o),s=o.s||1,hx=h[0]*s,hz=h[1]*s,two=hz<.5,X=o.x,Z=o.z,R0=o.r,road=Math.atan2(-e.TZ[k],e.TX[k]),near=w.near(X,Z),Q=[];for(const t of near)for(const p of t.obj){const n=w.obj[p.k];if(p!==o&&n.half&&Math.abs(p.x-X)<26&&Math.abs(p.z-Z)<26&&!w.taken.has(p.id))Q.push(p)}for(const p of w.extra)Q.push(p);
    const PP=[];for(const t of near)for(const p of t.polys)if(p.x0<X+24&&p.x1>X-24&&p.z0<Z+24&&p.z1>Z-24&&p.y+p.h>o.y+.25&&p.y<o.y+2.5)PP.push(p);
    const along=wrap(R0-road),r1=Math.abs(along)>Math.PI/2?road+Math.PI:road,wob=((o.x*7.3+o.z*3.1)%1)*.08-.04,dirs=two?[R0,r1+wob]:[r1+wob,road+Math.PI/2],my=(X-e.X[k])*e.TZ[k]-(Z-e.Z[k])*e.TX[k]>=0?1:-1;let best=null,bc=1e9;this.skip=o;const O={k:o.k,s,x:0,y:o.y,z:0,r:0,c:1,n:0};
    for(let a=0;a<=(two?9:22);a+=1)for(const as of a?[1,-1]:[1]){if(a*.9>bc)break;const j=k+Math.round(a*as/e.step);if(j<1||j>e.rows-2)continue;const tx=e.TX[j],tz=e.TZ[j],y0=e.Y[j]===e.Y[j]?e.Y[j]:o.y;for(const sd of[my,-my])for(let d=0;d<dirs.length;d++){const r=dirs[d]+(d===0&&two?0:0),c=Math.cos(r),n=Math.sin(r),rq=Math.abs(c*tz+n*tx),rc=Math.abs(c*tx-n*tz),half=hx*rq+hz*rc;
      for(let m=0;m<13;m++){const la=e.w/2-half-.05+m*.35,x=e.X[j]+tz*la*sd,z=e.Z[j]-tx*la*sd,cost=Math.hypot(x-X,z-Z)+(sd!==my?3:0)+(d&&!two?4:0)+(this.mouth(e,x,z,hx)?7:0);if(cost>=bc)continue;O.x=x;O.z=z;O.r=r;O.c=c;O.n=n;const pen=this.fits(O,hx,hz,y0,Q,PP,e);if(pen<0||cost+pen>=bc)continue;bc=cost+pen;best={x,z,r,c,n,y:this.fy}}}}
    this.skip=null;if(!best)return false;Object.assign(o,best);this.moved.set(o.id,best);this.nMoved++;return true}
  // may something this size stand here? -1 no, otherwise how little one likes it there
  fits(O,hx,hz,y0,Q,PP,e){const w=this.w,x=O.x,z=O.z,c=O.c,n=O.n;let y=w.height(x,z,y0+.6);if(y===null||Math.abs(y-y0)>.45)return-1;this.fy=y;let pen=0,grass=0;
    for(let i=-1;i<=1;i+=(hx>.9?.5:1))for(let j=-1;j<=1;j++){const a=i*(hx+.12),b=j*(hz+.12),px=x+a*c+b*n,pz=z-a*n+b*c,g=w.height(px,pz,y+.6);if(g===null||Math.abs(g-y)>.12+Math.abs(a)*.09)return-1;for(const p of PP){if(px<p.x0-.1||px>p.x1+.1||pz<p.z0-.1||pz>p.z1+.1)continue;if(this.within(p,px,pz))return-1}if(!w.isPaved(px,pz))grass++;else if(g>y0+.07)pen+=.35}
    for(const p of PP){const v=p.v;if(p.x0>x+hx+hz||p.x1<x-hx-hz||p.z0>z+hx+hz||p.z1<z-hx-hz)continue;for(let i=0;i<v.length;i+=2){const dx=v[i]-x,dz=v[i+1]-z;if(Math.abs(dx*c-dz*n)<hx+.1&&Math.abs(dx*n+dz*c)<hz+.1)return-1}}
    for(const p of Q){const h=this.H(p),s=p.s||1,g=w.obj[p.k].tall?.3:0;if(sat(x,z,c,n,hx,hz,p.x,p.z,p.c,p.n,g||h[0]*s,g||h[1]*s)<.12)return-1}
    // every road here must stay passable
    const R=hx+3;for(let a=x-R>>3;a<=x+R>>3;a++)for(let b=z-R>>3;b<=z+R>>3;b++){const l=this.grid.get(a+','+b);if(l)for(let i=0;i<l.length;i+=2){const f=l[i],k=l[i+1];if(!this.strip(f,k,O,.05))continue;const F=f.w/2,a0=Math.max(this.s0,-F),b0=Math.min(this.s1,F);if(b0<=a0)continue;pen+=.12;const known=f.L[k]===f.L[k],lo=known?-f.R0[k]:-F,hi=known?f.L0[k]:F;let u=lo,v=hi;for(let q=-1;q<Q.length;q++){const o=q<0?O:Q[q];if(q>=0&&(w.obj[o.k].tall||w.obj[o.k].name==='pole'))continue;if(!this.strip(f,k,o)||this.s1<=u||this.s0>=v)continue;if(this.s0-u>v-this.s1)v=Math.max(u,this.s0);else u=Math.min(v,this.s1)}if(v-u<Math.min(hi-lo-.05,this.room(f,k)))return-1}}
    return pen}
  within(p,x,z){const v=p.v;let c=false;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2)if((v[i+1]>z)!==(v[j+1]>z)&&x<(v[j]-v[i])*(z-v[i+1])/(v[j+1]-v[i+1])+v[i])c=!c;return c}
  // a tile that was loaded again has its parked things where they were at first
  again(){for(const t of this.w.tiles.values()){if(t.settled)continue;t.settled=true;if(this.moved.size)for(const o of t.obj){const m=this.moved.get(o.id);if(m){Object.assign(o,m);this.w.dirty=true}}}}
  side(x,z,y,nx,nz,lim){const w=this.w;let ok=0,py=y,bad=0;if(this.hit(x,z))return 0;for(let s=.3;s<=lim+.01;s+=.35){const X=x+nx*s,Z=z+nz*s;if(this.hit(X,Z))return ok;const h=w.height(X,Z,py+.4);if(h===null||Math.abs(h-py)>.09)return ok;if(!w.isPaved(X,Z)&&s>this.flat){if(++bad>1)return ok}else{bad=0;ok=s+.05}py=h}return ok}
  // pillars, poles and house corners that stand between two rows: the free strip a..b (metres along n) without them, never less than keep of what it was
  squeeze(x,z,nx,nz,hb,a,b,keep){const a0=a,b0=b,put=(m,M)=>{if(M<=a||m>=b)return;if(m>.3)b=Math.min(b,m-.12);else if(M<-.3)a=Math.max(a,M+.12)};
    for(const p of this.P){const v=p.v;let m=1e9,M=-1e9;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2){let ax=v[j]-x,az=v[j+1]-z,bx=v[i]-x,bz=v[i+1]-z,s=ax*nz-az*nx,t=bx*nz-bz*nx,la=ax*nx+az*nz,lb=bx*nx+bz*nz;if(Math.max(s,t)<-hb||Math.min(s,t)>hb)continue;const d=t-s,k0=Math.abs(d)<1e-6?0:Math.max(0,Math.min((-hb-s)/d,(hb-s)/d)),k1=Math.abs(d)<1e-6?1:Math.min(1,Math.max((-hb-s)/d,(hb-s)/d)),u=la+(lb-la)*k0,w=la+(lb-la)*k1;m=Math.min(m,u,w);M=Math.max(M,u,w)}if(M>=m)put(m,M)}
    for(const o of this.O){const h=this.w.obj[o.k].half,g=Math.max(h[0],h[1])*(o.s||1),dx=o.x-x,dz=o.z-z,q=dx*nx+dz*nz;if(g<.6&&Math.abs(dx*nz-dz*nx)<hb+g)put(q-g,q+g)}
    const need=Math.min(b0-a0,keep)-(b-a),give=b0-b+a-a0;if(need>0&&give>0){const f=Math.min(1,need/give);b+=(b0-b)*f;a-=(a-a0)*f}this.sq0=a;this.sq1=b}
  // free width to the left (nx,nz) and right of any place, not only of the middle of a road
  beside(x,z,y,nx,nz,lim){const V=this.gather(x,z,y);this.flat=99;let b=0,a=0;if(this.hit(x,z)){/* the place itself is inside a wall: the free strip beside it, whichever is nearer */let f=0;for(let q=.35;q<4.5&&!f;q+=.35)f=!this.hit(x+nx*q,z+nz*q)?q:!this.hit(x-nx*q,z-nz*q)?-q:0;if(!f)return[0,0];const X=x+nx*f,Z=z+nz*f,d=Math.sign(f),w=this.side(X,Z,this.w.height(X,Z,y+.4)??y,nx*d,nz*d,lim);if(f>0){a=f;b=f+w}else{b=f;a=f-w}}else{b=this.side(x,z,y,nx,nz,lim);a=-this.side(x,z,y,-nx,-nz,lim)}if(b>a){this.squeeze(x,z,nx,nz,1,a,b,2);a=this.sq0;b=this.sq1}for(const o of V){const h=o.half||this.H(o),s=o.s||1,dx=o.x-x,dz=o.z-z,la=dx*nx+dz*nz,q=Math.abs(o.c*nx-o.n*nz),c=Math.sqrt(Math.max(0,1-q*q));if(Math.abs(dx*nz-dz*nx)>(h[0]*c+h[1]*q)*s+.9)continue;const w=(h[0]*q+h[1]*c)*s+.12,s0=la-w,s1=la+w;if(s1<=a||s0>=b)continue;if(s0-a>b-s1)b=Math.max(a,s0);else a=Math.min(b,s1)}return[b,-a]}
  hit(x,z){for(const p of this.P){if(x<p.x0-.15||x>p.x1+.15||z<p.z0-.15||z>p.z1+.15)continue;const v=p.v;let c=false;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2)if((v[i+1]>z)!==(v[j+1]>z)&&x<(v[j]-v[i])*(z-v[i+1])/(v[j+1]-v[i+1])+v[i])c=!c;if(c)return true;if(p.x1-p.x0<.5||p.z1-p.z0<.5||p.h<1.5)for(let i=0,j=v.length-2;i<v.length;j=i,i+=2){const ex=v[i]-v[j],ez=v[i+1]-v[j+1],t=Math.max(0,Math.min(1,((x-v[j])*ex+(z-v[j+1])*ez)/(ex*ex+ez*ez||1)));if((v[j]+ex*t-x)**2+(v[j+1]+ez*t-z)**2<.05)return true}}
    for(const o of this.O){const h=this.w.obj[o.k].half,dx=x-o.x,dz=z-o.z;if(Math.abs(dx*o.c-dz*o.n)<h[0]*o.s+.1&&Math.abs(dx*o.n+dz*o.c)<h[1]*o.s+.1)return true}return false}
}
// distance between two turned boxes (negative: they overlap). c,n = cos and sin of the turn, h = half length and half width
export function sat(x,z,c,n,a,b,X,Z,C,N,A,B){const dx=X-x,dz=Z-z,p=Math.abs(c*C+n*N),q=Math.abs(c*N-n*C);return Math.max(Math.abs(dx*c-dz*n)-a-A*p-B*q,Math.abs(dx*n+dz*c)-b-A*q-B*p,Math.abs(dx*C-dz*N)-A-a*p-b*q,Math.abs(dx*N+dz*C)-B-a*q-b*p)}
export {wrap};
// roads that cross at the same level get a junction there (the two-lane highway runs over the others on bridges)
export function crossings(R){
    const over=r=>r.c==='trunk'&&r.w<14,cut=new Map(),bx=R.map(r=>{let a=1e9,b=-1e9,c=1e9,d=-1e9;for(const[x,z]of r.p){a=Math.min(a,x);b=Math.max(b,x);c=Math.min(c,z);d=Math.max(d,z)}return[a,b,c,d]});R.forEach((r,m)=>{for(let n=m+1;n<R.length;n++){const o=R[n];{const a=bx[m],b=bx[n];if(a[0]>b[1]||b[0]>a[1]||a[2]>b[3]||b[2]>a[3])continue}if(over(r)||over(o))continue;for(let i=1;i<r.p.length;i++){const A=r.p[i-1],B=r.p[i],x0=Math.min(A[0],B[0]),x1=Math.max(A[0],B[0]),z0=Math.min(A[1],B[1]),z1=Math.max(A[1],B[1]);for(let j=1;j<o.p.length;j++){const C=o.p[j-1],D=o.p[j];if(Math.max(C[0],D[0])<x0||Math.min(C[0],D[0])>x1||Math.max(C[1],D[1])<z0||Math.min(C[1],D[1])>z1)continue;const rx=B[0]-A[0],rz=B[1]-A[1],sx=D[0]-C[0],sz=D[1]-C[1],k=rx*sz-rz*sx;if(Math.abs(k)<1e-6)continue;const t=((C[0]-A[0])*sz-(C[1]-A[1])*sx)/k,u=((C[0]-A[0])*rz-(C[1]-A[1])*rx)/k;if(t<=.001||t>=.999||u<=.001||u>=.999)continue;const q=[A[0]+rx*t,A[1]+rz*t];for(const[w,s,v]of[[r,i,t],[o,j,u]]){if(!cut.has(w))cut.set(w,[]);cut.get(w).push([s,v,q])}}}}});
    for(const[r,l]of cut){l.sort((a,b)=>b[0]-a[0]||b[1]-a[1]);for(const[i,,q]of l)if(!r.p.some(k=>Math.hypot(k[0]-q[0],k[1]-q[1])<.4))r.p.splice(i,0,q)}
}
