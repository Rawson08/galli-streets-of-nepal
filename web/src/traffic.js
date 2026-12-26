// Moving vehicles on the roads. Each one follows a smoothed line along the road graph, shifted sideways ("off", metres to the left of the
// middle of the road), looks ahead along its own path for anything in the way, and keeps left like everybody else in Butwal.
import {SPECS} from './specs.js';
import {hour,wheels} from './hours.js';
import {Lanes,wrap,sat} from './lanes.js';
import {TrafficDraw} from './traffic_draw.js';
import {MIX} from './fleet.js';
import {breathe} from './pause.js';
import {look,apart} from './fleetlooks.js';
import {hang,follow,stand,box,lay} from './haul.js';
const N=64,K=63,A=24,clamp=(x,a,b)=>x<a?a:x>b?b:x,rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0];
const KIND={cycle:0,moto:0,auto:0,car:1,van:1,bus:2,truck:2,tractor:1};
// who drives where: highway, main street, side street, narrow lane
const TYPES=Object.keys(MIX).filter(t=>!SPECS[t].car),ROAD=e=>e.one?0:e.rank>=2.4?1:e.w>=4.5?2:3;
const DENS=[1/12,1/22,1/120,1/260],CAP=[12.5,8.5,6.2,4.6],WISH={cycle:4,auto:7,moto:11,car:11.5,van:11,bus:9.5,truck:8.8,tractor:5.6};   // vehicles per metre; top speeds m/s
const RIDE=new Set(['HiAce','TukTuk','ERick','ERick2','ERick3','AutoRickshaw','IndianBus','MidiBus','VanHire','EMicro','Micro2','BusLong']);   // these stop for passengers
const SIDE=[1.5,1.3,1];   // how fast they can move sideways, m/s
let ids=1;
class Vehicle{
  constructor(type){const s=this.spec=SPECS[type];this.id=ids++;this.type=type;this.kind=KIND[s.kind];this.two=!!s.two;this.x=this.y=this.z=this.h=this.v=0;this.riders=s.two?(Math.random()<(type==='bike'?.08:.36)?2:1):1;this.braking=false;this.blink=0;this.skip=false;
    this.hl=s.len/2;this.hw=s.wid/2;this.hx=this.hl;this.hz=this.hw;this.fo=(s.len-s.base)/2;this.nS=this.kind===2?5:this.kind===1?3:2;this.c=0;this.n=0;this.fx=0;this.fz=1;
    for(const k of['rx','rz','sx','sz','lx','lz','hi','lo','rh','rl','vm','sl','na'])this[k]=new Float32Array(N);this.nd=new Int16Array(N);this.ed=new Int16Array(N);this.rk=new Int16Array(N);this.rd=new Int8Array(N);this.near=[];this.fade=1;this.fd=0;this.nw=new Float32Array(N);
    this.ax=new Float32Array(A);this.az=new Float32Array(A);this.ad=new Float32Array(A);this.ai=new Int32Array(A);this.J=0;
    this.occ=Math.random()<.45?3:1;this.temper=rnd(.84,1.2);this.lane=Math.random();this.jit=rnd(-.35,.35);this.size=rnd(.985,1.02);this.pitch=this.roll=this.bob=0;this.dive=0;this.spin=0;this.met(2);this.clear()}
  // where it was met (0 highway .. 3 lane) goes into its number: from that follow plate, paint, age and everything on it
  met(road,all){this.no=apart(this.type,this.id*4+road,this.spec.kind,c=>all?.some(v=>v!==this&&v.type===this.type&&v.suit?.ci===c));const k=this.suit=look(this.type,this.no,this.spec.kind);[this.pr,this.pg,this.pb]=k.paint;if(this.type==='AutoRickshaw')this.pr=-1;if(this.type==='Tractor'&&!this.tr)hang(this)}
  clear(){this.back=0;this.out=0;this.wb=false;this.head=-1;this.u=0;this.off=0;this.offV=0;this.want=0;this.acc=0;this.done=false;this.pass=0;this.passOff=0;this.still=0;this.wait=0;this.go=-1;this.knot=0;this.stuck=0;this.nose=0;this.need=0;this.tt=0;this.blk=false;this.polite=0;this.dq=0;this.held=0;this.hold=false;this.shut=0;this.calm=0;this.wmax=5+Math.random()*3;this.hit=0;this.jolt=0;this.honkT=rnd(2,9);this.stop=0;this.stopT=rnd(8,45);this.node=-1;this.nodeD=99;this.inJ=false;this.gone=false;this.nd.fill(0);this.J=0;this.age=0;this.by=null;this.loose=null;this.lie=this.lift=this.angry=0;this.saw=this.look=null;this.shy=this.shyTo=this.gaze=this.sqT=this.tw=this.tip=this.cau=this.stay=0;this.sx0=1e9;this.sz0=0}
  // left-of-road position at path index u
  at(u,off,o){const i=Math.floor(u),t=u-i,a=i&K,b=i+1&K;o.x=this.sx[a]+(this.sx[b]-this.sx[a])*t+(this.lx[a]+(this.lx[b]-this.lx[a])*t)*off;o.z=this.sz[a]+(this.sz[b]-this.sz[a])*t+(this.lz[a]+(this.lz[b]-this.lz[a])*t)*off;return o}
}
export class Traffic{
  constructor(G){this.G=G;this.list=[];this.spots=[];G.on('crash',o=>this.bang(o));this.specs=SPECS;this.density=1;this.on=false;this.tmp={x:0,z:0};this.nb=[];this.t=0;this.seeded=false;this.max={low:32,mid:44,high:62}[G.tier];this.R={low:140,mid:190,high:240}[G.tier];this.last={x:1e9,z:0};
    this.stats={spawn:0,gone:0,ghost:0};this.me={x:0,y:0,z:0,fx:0,fz:1,v:0,hl:.9,hw:.35,player:true,ax:new Float32Array(A),az:new Float32Array(A),ad:new Float32Array(A),J:0,id:-1};this.pool=[];this.np=0;this.foes=[]}
  async load(){const G=this.G,L=this.L=new Lanes(G);const D=this.draw=new TrafficDraw(G);await breathe(8);await G.world.warm(await D.build(TYPES,SPECS,()=>breathe(8)));
    const rest=()=>new Promise(r=>setTimeout(r,0));for(let i=0;i<400;i++){const f=G.camera.focus,t=performance.now();let ok=false;while(performance.now()-t<7&&!(ok=L.measure(f.x,f.z,20,this.R*1.2)));if(ok)break;await rest()}
    this.on=true;this.seed()}
  // the first picture of the game: at least n vehicles on the move ahead of the player, 14 to 45 m away
  greet(p,n){if(!this.on)return 0;const G=this.G,fx=Math.sin(p.h),fz=Math.cos(p.h),x=p.pos.x,z=p.pos.z,moving=()=>this.list.filter(v=>v.v>1&&(v.x-x)*fx+(v.z-z)*fz>8&&Math.hypot(v.x-x,v.z-z)<45).length,T=[...this.draw.fleet.list].filter(t=>this.draw.sets[t]?.lod.length&&SPECS[t].len<3.6);let k=0;if(!T.length)return 0;
    for(const[a,d]of[[16,1],[27,-1],[38,1],[33,-1],[21,1],[43,-1],[24,-1],[30,1]]){if(moving()>=n)break;const q=G.graph.nearest(x+fx*a,z+fz*a);if(!q)continue;const e=this.L.g.edges[q.e.id]||q.e,m=G.graph.at(q.e,q.s,1,0),dir=(Math.cos(m.h-p.h)>0?1:-1)*d,v=new Vehicle(T[k++%T.length]);v.met(ROAD(q.e),this.list);if(!this.place(v,e,Math.round(q.s/e.step),dir,.9))continue;v.v=Math.max(v.v,3);this.list.push(v);G.world.movers.add(v)}return moving()}
  // ---- what the rest of the game uses
  take(v){const i=this.list.indexOf(v);if(i<0)return null;this.list.splice(i,1);this.G.world.movers.delete(v);if(v.tr)this.G.world.movers.delete(v.tr.box);v.gone=true;return v}
  nearest(x,z,R=4,ok){let b=null,m=R;for(const v of this.list){if(ok&&!ok(v))continue;const dx=x-v.x,dz=z-v.z,a=Math.max(0,Math.abs(dx*v.fx+dz*v.fz)-v.hl),c=Math.max(0,Math.abs(dx*v.fz-dz*v.fx)-v.hw),d=Math.hypot(a,c);if(d<m){m=d;b=v}}return b}
  // ---- roads
  // one more point on a vehicle's path; picks the next road when this one ends
  emit(v){if(v.done)return false;let e=v.ge;if(v.gk>=e.rows){const o=this.choose(v);if(!o){v.done=true;return false}const s=v.head&K;let top=0,wide=0;const es=this.L.g.nodes[o.node].e;for(const f of es)if(f!==v.ge){top=Math.max(top,f.rank);if(f!==o.e||es.length<3)wide=Math.max(wide,f.w)}if(es.length>2||Math.abs(o.a)>.6){v.nd[s]=o.node+1;v.na[s]=o.a;v.nw[s]=es.length>2?(top>v.ge.rank?2:top===v.ge.rank&&!v.ge.ring?1:0):0;}e=v.ge=o.e;v.gd=o.d;v.gk=1}
    const i=++v.head,s=i&K,k=v.gd>0?v.gk:e.rows-1-v.gk;v.gk++;const x=v.rx[s]=e.X[k],z=v.rz[s]=e.Z[k];v.ed[s]=e.id;v.rk[s]=k;v.rd[s]=v.gd;v.nd[s]=0;if(!this.G.world.within(x,z,2))v.done=true;
    let l=v.gd>0?e.L[k]:e.R[k],r=v.gd>0?e.R[k]:e.L[k];if(l!==l){l=r=e.w/2-.3;if(e.one){l=e.w*.45;r=3.4}}v.rh[s]=l;v.rl[s]=-r;
    // smooth the point n rows back over n rows either side
    const n=v.nS,j=i-n;if(j>=0){let X=0,Z=0,m=0,hi=99,lo=-99;for(let q=Math.max(0,j-n);q<=j+n;q++){const a=q&K,w=n+1-Math.abs(q-j);X+=v.rx[a]*w;Z+=v.rz[a]*w;m+=w;if(q>=j-1&&q<=j+1){hi=Math.min(hi,v.rh[a]);lo=Math.max(lo,v.rl[a])}}const a=j&K;v.sx[a]=X/m;v.sz[a]=Z/m;v.hi[a]=hi;v.lo[a]=lo;
      if(j>0){const b=j-1&K,p=Math.max(0,j-2)&K,dx=v.sx[a]-v.sx[p],dz=v.sz[a]-v.sz[p],d=Math.hypot(dx,dz)||1,q=Math.hypot(v.sx[a]-v.sx[b],v.sz[a]-v.sz[b]);v.lx[b]=dz/d;v.lz[b]=-dx/d;v.lx[a]=v.lx[b];v.lz[a]=v.lz[b];{const sh=(v.sx[a]-v.rx[a])*v.lx[b]+(v.sz[a]-v.rz[a])*v.lz[b];v.hi[a]-=sh;v.lo[a]-=sh}v.sl[b]=Math.max(.05,q);
        if(j>2){const c=j-3&K,g=Math.hypot(v.sx[b]-v.sx[p],v.sz[b]-v.sz[p])+.01,co=Math.abs(wrap(Math.atan2(v.sx[a]-v.sx[b],v.sz[a]-v.sz[b])-Math.atan2(v.sx[b]-v.sx[p],v.sz[b]-v.sz[p])))/((g+q)/2);v.vm[b]=Math.sqrt((v.two?2.6:v.kind===2?1.3:2)/Math.max(co,.004))}else v.vm[b]=20}}
    return true}
  // the free width changed somewhere: read it again along the path
  refresh(v){const L=this.L,n=v.nS,i0=Math.max(0,Math.floor(v.u)-3,v.head-K+4);for(let i=i0;i<=v.head;i++){const s=i&K,e=L.g.edges[v.ed[s]],k=v.rk[s],l=v.rd[s]>0?e.L[k]:e.R[k],r=v.rd[s]>0?e.R[k]:e.L[k];if(l===l){v.rh[s]=l;v.rl[s]=-r}}
    for(let j=i0+1;j<=v.head-n;j++){const a=j&K;let hi=99,lo=-99;for(let q=j-1;q<=j+1;q++){hi=Math.min(hi,v.rh[q&K]);lo=Math.max(lo,v.rl[q&K])}const sh=(v.sx[a]-v.rx[a])*v.lx[a]+(v.sz[a]-v.rz[a])*v.lz[a];v.hi[a]=hi-sh;v.lo[a]=lo-sh}}
  // vehicles left standing by the player, and the player when slow, narrow the road, so that everybody moves over in good time
  watch(){const lg=this.G.world.logs,E=lg?.length?[...this.G.world.extra,...lg]:this.G.world.extra,p=this.me,P=this.pb??={half:[0,0],x:0,z:0,c:1,n:0,on:false},on=p.on&&p.v<2.2,rp=this.G.jobs?.fun?.ramps||[],ch=on!==P.on||on&&Math.abs(p.x-P.x)+Math.abs(p.z-P.z)>.6;let h=E.length+rp.length*1000;for(const o of E)h=h*31+Math.round(o.x*10)*7+Math.round(o.z*10)|0;if(h===this.xh&&!ch)return;const L=this.L,X=L.X,O=this.xo??=[];X.length=0;for(const o of E)X.push(o);for(const r of rp)X.push(r.box??={half:[1.95,1.05],x:r.x,z:r.z,c:r.fx,n:-r.fz});if(on){P.x=p.x;P.z=p.z;P.c=p.fx;P.n=-p.fz;P.half[0]=p.hl;P.half[1]=p.hw;X.push(P)}P.on=on;
    if(h!==this.xh){for(const o of O)L.touch(o.x,o.z);O.length=0;for(const o of E){O.push({x:o.x,z:o.z});L.touch(o.x,o.z)}if(this.nr!==rp.length){this.nr=rp.length;for(const r of rp)L.touch(r.x,r.z)}this.xh=h}if(ch){if(this.pz)L.touch(this.pz[0],this.pz[1]);this.pz=on?[p.x,p.z]:null;if(on)L.touch(p.x,p.z)}for(const v of this.list)this.refresh(v)}
  choose(v){const L=this.L,o=L.next[v.ge.id*2+(v.gd<0?1:0)],g=L.good[v.kind];{const h=v.hire?.choose(v,o,g);/* somebody rides along: ride.js */if(h)return h}let T=0,best=null;for(const x of o){if(!g[x.i])continue;const c=ROAD(x.e),st=Math.abs(x.a);let w=v.ge.ring?(x.e.ring?1.1:1.4):ROAD(v.ge)===0?(c===0?(st<.6?9:3):c===1?1.2:c===2?(v.two?.4:.22):.1):c===0?4:st<.5?3:1.5;if(c===3&&v.ge.w>4)w*=.4;if(x.e.shutT>this.t)w*=.04;if(st>1.9)w*=.25;T+=w;if(Math.random()*T<w)best=x}return best}
  // put a vehicle on a road; false if there is no room
  place(v,e,k,d,speed,turn){v.clear();v.ge=e;v.gd=d;const n=v.nS,q=d>0?k:e.rows-1-k;v.gk=Math.max(0,q-2*n-2);const u0=v.u=Math.max(n+1,q-v.gk);let c=0;while(v.head-n-1<u0+22&&c++<60)if(!this.emit(v))break;if(v.head-n-1<u0+8)return false;v.off=v.want=this.base(v,Math.floor(u0),v.nS>3?4:2);const o=v.at(v.u,v.off,this.tmp);const i=Math.floor(v.u)&K;v.fx=-v.lz[i];v.fz=v.lx[i];v.h=Math.atan2(v.fx,v.fz);v.px=o.x;v.pz=o.z;v.bx=o.x-v.fx*v.spec.base;v.bz=o.z-v.fz*v.spec.base;this.sit(v);
    if(turn)return true;if(v.hi[i]-v.lo[i]<v.hw*2+.3)return false;const w=this.G.world,ey=e.Y[k];v.y=ey===ey?ey:w.height(v.x,v.z)??0;if(w.height(v.x,v.z,v.y+.4)===null)return false;v.yf=v.yr=v.y;
    for(const b of this.list){const dx=b.x-v.x,dz=b.z-v.z,D=v.hl+b.hl;if(dx*dx+dz*dz<(D+7)**2&&Math.abs(dx*v.fx+dz*v.fz)<D+5&&Math.abs(dx*v.fz-dz*v.fx)<v.hw+b.hw+.5||dx*dx+dz*dz<400&&Math.abs(b.fx*v.fx+b.fz*v.fz)<.7)return false}
    const p=this.me,dx=p.x-v.x,dz=p.z-v.z;if(dx*dx+dz*dz<(v.hl+7)**2)return false;v.v=speed*Math.min(this.wish(v),v.vm[i]);return true}
  // where across the road this driver likes to be, at path index i
  base(v,i,n){const e=this.L.g.edges[v.ed[i&K]];let hi=99,lo=-99;for(let q=0;q<=n;q++){const a=Math.min(i+q,v.head-v.nS)&K;hi=Math.min(hi,v.hi[a]);lo=Math.max(lo,v.lo[a])}const m=e.one?.3:v.two?.12:.18,a=v.oa=lo+v.hw+m,b=v.ob=hi-v.hw-m;let w;const l=v.lane;
    if(e.o1){const s=v.rk[i&K],q=e.oA?s:e.rows-1-s;w=1.75*Math.max(0,1-q/e.rows*1.7)+v.jit*.3}   // one lane round an island: from the left half of the road it leaves to the middle of the lane
    else if(e.one){const k=v.spec.kind;w=k==='cycle'?4.3+l:k==='auto'?(l<.35?4.2:2)+v.jit*.5:k==='moto'?[-2.5,-1.3,.1,1.5,2.7,3.5][l*6|0]+v.jit:v.kind===2?(l<.75?1.9:-1.8):(l<.55?1.9:-1.75)+v.jit*.5}
    else{const f=Math.min(hi,e.w/2);w=v.spec.kind==='cycle'?f-.55:v.spec.kind==='moto'?f*(.42+.3*l):f*.5;const c=v.hw+.12;if(w<c)w=c}
    v.shut=0;if(v.line!==undefined)return v.line;if(a>b){if(n>1){const q=this.base(v,i,1);v.shut=1;return q}return(hi+lo)/2}return clamp(w,a,b)}
  wish(v){if(v.pace)return v.pace;const e=this.L.g.edges[v.ed[Math.floor(v.u)&K]];return Math.min(WISH[v.spec.kind],e.ring?6.5:CAP[ROAD(e)])*v.temper*(1-.17*(this.G.weather?.rainAt?.(v.x,v.z)||0))}
  sit(v){const b=v.spec.base/2;v.x=v.px-v.fx*b;v.z=v.pz-v.fz*b;v.c=v.fx;v.n=-v.fz;if(v.tr)this.pull(v)}
  // its trolley comes after; put somewhere else at once: straight behind
  pull(v){const t=v.tr,h=Math.atan2(v.fx,v.fz);if((v.x-t.x)**2+(v.z-t.z)**2>30)lay(t,v.x,v.z,h);follow(t,v.x,v.z,h);t.box.y=v.y;box(t,t.box)}
  // ---- the crowd of vehicles near the camera
  // is there a building between the camera and this place?
  behind(x,z,y=1){const w=this.G.world,dx=x-this.cx,dz=z-this.cz,d=Math.hypot(dx,dz),cy=this.cy,n=Math.min(26,d/4|0);for(let i=1;i<n;i++){const t=i/n;if(w.inside(this.cx+dx*t,cy+(y+1.4-cy)*t,this.cz+dz*t))return true}return false}
  hidden(x,z,d){if(d>this.R*.97)return true;const c=this.cf,dx=x-this.cx,dz=z-this.cz;return d>34&&(dx*c.x+dz*c.z)<Math.hypot(dx,dz)*this.cosA-4}
  view(){const G=this.G,e=G.cam.matrixWorld.elements,l=Math.hypot(e[8],e[10])||1;this.cf??={x:0,z:0};this.cf.x=-e[8]/l;this.cf.z=-e[10]/l;this.cx=e[12];this.cy=e[13];this.cz=e[14];const t=Math.tan(G.cam.fov*Math.PI/360)*G.cam.aspect;this.cosA=Math.max(.1,Math.cos(Math.atan(t)+.12)-(l<.75?.5:0))}
  // the pieces of road around the camera, listed again when it has moved
  around(){const f=this.G.camera.focus,A=this.rows??=[];if(Math.hypot(f.x-(this.ax??1e9),f.z-(this.az??0))<15)return A;this.ax=f.x;this.az=f.z;const R=this.R,I=this.L.rowsNear(f.x,f.z,R),ed=this.L.g.edges,C=this.cum??=[];A.length=C.length=0;let S=0,W=0;for(let i=0;i<I.length;i+=2){const e=ed[I[i]],k=I[i+1],dx=e.X[k]-f.x,dz=e.Z[k]-f.z;if(dx*dx+dz*dz<R*R){const a=e.X[k]-232,b=e.Z[k]+22,c=e.X[k]-151,g=e.Z[k]-368,q=1+1.6*Math.exp(-(a*a+b*b)/6000)+.8*Math.exp(-(c*c+g*g)/7000);A.push(I[i],k);S+=DENS[ROAD(e)]*2;W+=DENS[ROAD(e)]*q/(1+(dx*dx+dz*dz)/6000);C.push(W)}}this.room=S;return A}
  one(first){const f=this.G.camera.focus,I=this.around(),C=this.cum,ed=this.L.g.edges,m=C.length;if(!m)return false;let be=null,bk=0;for(let n=0;n<14&&!be;n++){const q=Math.random()*C[m-1];let a=0,b=m-1;while(a<b){const c=a+b>>1;if(C[c]<q)a=c+1;else b=c}const e=ed[I[a*2]],k=I[a*2+1],x=e.X[k],z=e.Z[k],dx=x-f.x,dz=z-f.z,d=Math.sqrt(dx*dx+dz*dz);if(d>this.R*.99||e.L[k]!==e.L[k])continue;
      if(first){if(d<13)continue}else{if(d<34||!this.hidden(x,z,d)&&d<this.R*.8)continue;const to=-(dx*e.TX[k]+dz*e.TZ[k])/(d+1);if(e.one&&Math.random()>(to>.2?1:.14))continue}if(!first){let n=0;for(const v of this.list)if(v.v<2.2&&Math.abs(v.x-x)+Math.abs(v.z-z)<60)n++;if(n>1)continue}be=e;bk=k}
    if(!be)return false;const r=ROAD(be),[edge,river]=this.lie(be,bk);let S=0,type=null,big=0;for(const v of this.list)if(v.kind===2)big++;const mb=Math.max(2,this.max*.1|0);for(const t of this.draw.fleet.list){if(!this.draw.sets[t]?.lod.length||SPECS[t].len>7&&big>=mb)continue;const w=MIX[t][r]*(t==='Tractor'?edge:t==='Tipper'?river:1);S+=w;if(Math.random()*S<w)type=t}
    if(!type)return false;const tw=-((be.X[bk]-f.x)*be.TX[bk]+(be.Z[bk]-f.z)*be.TZ[bk]),d=be.one?1:(Math.random()<(first?.5:.78))===tw>0?1:-1,G=this.L.good[KIND[SPECS[type].kind]];if(!G[be.id*2+(d<0?1:0)])return false;const v=new Vehicle(type);v.met(r,this.list);if(!this.place(v,be,bk,d,first?.75:.9))return false;if(!first){const d=Math.hypot(v.x-f.x,v.z-f.z);if(!this.hidden(v.x,v.z,d)&&!this.behind(v.x,v.z,v.y)){v.fade=0;v.fd=1}}this.list.push(v);this.G.world.movers.add(v);if(v.tr)this.G.world.movers.add(v.tr.box);this.stats.spawn++;return true}
  // how rural a piece of road is (tractors keep to the edges of the town) and how near the river, where the tippers fetch sand and stones
  lie(e,k){const x=e.X[k],z=e.Z[k],d=Math.min(Math.hypot(x-232,z+22),Math.hypot(x-151,z-368)),R=this.G.river;let q=1;if(R?.has)for(const[a,b]of[[70,0],[-70,0],[0,70],[0,-70],[130,0],[-130,0]])if(R.has(x+a,z+b)&&R.depth(x+a,z+b)>.05){q=2.6;break}return[clamp((d-260)/300,.06,1.6),q]}
  // how many vehicles the roads around here should have
  target(){this.around();let q=0;for(const v of this.list)if(v.still>3&&!v.stop||v.wait>4)q++;return Math.round(Math.min(this.max,this.room)*clamp(this.density,0,1)*wheels(hour(this.G))-Math.max(0,q-3)*1.1)}
  seed(){this.view();this.meNow();const n=this.want=this.target();for(let i=0;i<n*5&&this.list.length<n;i++)this.one(true);this.seeded=true;this.t0=this.t;const f=this.G.camera.focus;this.last.x=f.x;this.last.z=f.z}
  drop(v){if(this.take(v))this.stats.gone++}
  // the first minute: vehicles nobody can see change into the kinds whose models have come since
  renew(){const G=this.G,F=this.draw.fleet;if(!G.started)this.t0=this.t;if(this.t-this.t0>80)return;const f=G.camera.focus,late=!F.queue.length&&!F.busy;let n=5;for(const v of this.list){if(v.kept||v.two||v.spec.car||v.loose||v.stop||v.fd||v.wait>1||v.spec.kind==='auto'||G.replay?.holds(v))continue;const d=Math.hypot(v.x-f.x,v.z-f.z);if(d<34)continue;if(!this.hidden(v.x,v.z,d)){if(!n--)return;if(!this.behind(v.x,v.z,v.y))continue}
      const i=Math.floor(v.u)&K,e=this.L.g.edges[v.ed[i]],r=ROAD(e);let S=0,t=null;for(const k of F.list){if(!this.draw.sets[k]?.lod.length||KIND[SPECS[k].kind]!==v.kind||SPECS[k].len>v.spec.len+2.5)continue;const w=MIX[k][r];S+=w;if(Math.random()*S<w)t=k}if(!t||!SPECS[t].car){if(late)v.kept=true;continue}
      const at=this.list.indexOf(v),b=new Vehicle(t);this.list.splice(at,1);b.met(r,this.list);if(this.place(b,e,v.rk[i],v.rd[i],.9)){b.v=Math.min(b.v,v.v+1);this.list.push(b);G.world.movers.delete(v);v.gone=true;G.world.movers.add(b);this.stats.renew=(this.stats.renew||0)+1}else{this.list.splice(at,0,v);if(late)v.kept=true}return}}
  // in view things fade out instead of vanishing
  leave(v,d){if(v.fd<0)return;if(d>14&&v.seen)v.fd=-1;else this.drop(v)}
  manage(){const f=this.G.camera.focus;this.view();if(Math.hypot(f.x-this.last.x,f.z-this.last.z)>70){for(let i=this.list.length;i--;){const v=this.list[i];if(Math.hypot(v.x-f.x,v.z-f.z)>this.R)this.drop(v)}this.seeded=false}this.last.x=f.x;this.last.z=f.z;
    if(!this.seeded){if(this.known||this.density>0&&this.one(true))this.seed();return}
    this.renew();this.want=this.target();for(let i=this.list.length;i--;){const v=this.list[i];if(v.loose||v.hire||this.G.replay?.holds(v))continue;const d=Math.hypot(v.x-f.x,v.z-f.z),hid=this.hidden(v.x,v.z,d);if(d>this.R*1.12||hid&&(d>this.R*.7&&this.list.length>=this.want||this.list.length>this.want||v.still>8))this.drop(v);else if(this.density<=0||d>this.R*.8&&(v.still>14&&v.knot>8||v.still>45&&!v.stop))this.leave(v,d)}this.watch();this.L.again()
    for(let i=0;i<2&&this.list.length<this.want;i++)this.one(false)}
  // ---- the player, walkers and left vehicles, seen as things in the way
  meNow(){const p=this.G.player,m=this.me;m.on=p.mode!=='fall'&&p.mode!=='chute'&&!p.aboard&&!p.aloft;m.x=p.pos.x;m.y=p.pos.y;m.z=p.pos.z;m.fx=Math.sin(p.h);m.fz=Math.cos(p.h);m.v=Math.abs(p.v||0);const s=p.mode==='walk'?null:p.spec||(p.mode==='drive'?SPECS.Swift:SPECS.bike);m.hl=s?s.len/2:.3;m.hw=s?s.wid/2:.3;m.J=10;for(let i=0;i<10;i++){m.ad[i]=i*2;m.ax[i]=m.x+m.fx*i*2;m.az[i]=m.z+m.fz*i*2}}
  others(){const F=this.foes;F.length=0;this.np=0;const p=this.me;if(p.on)F.push(p);const add=(x,y,z,fx,fz,v,hl,hw,walker)=>{const o=this.pool[this.np]??={};this.np++;o.x=x;o.y=y;o.z=z;o.fx=fx;o.fz=fz;o.v=v;o.hl=hl;o.hw=hw;o.walker=walker;F.push(o)};
    const f=this.G.camera.focus,R=this.R;for(const w of this.G.crowd?.list||[]){if(w.on===false||w.x===undefined||Math.abs(w.x-f.x)>R||Math.abs(w.z-f.z)>R)continue;add(w.x,w.y||0,w.z,Math.sin(w.h||0),Math.cos(w.h||0),w.stand?0:w.v??w.sp??0,.3,.3,true)}
    for(const o of this.G.world.extra){const h=this.G.world.obj[o.k]?.half;if(h){const q=o.solid??={v:0,walker:false,still:true};q.x=o.x;q.y=o.y;q.z=o.z;q.fx=o.c;q.fz=-o.n;q.hl=h[0];q.hw=h[1];F.push(q)}}
    // the jump ramps stand in the road too
    for(const r of this.G.jobs?.fun?.ramps||[])if(r.y!==null&&Math.abs(r.x-f.x)<R&&Math.abs(r.z-f.z)<R){const q=r.solid??={v:0,walker:false,still:true,x:r.x,z:r.z,fx:r.fx,fz:r.fz,hl:1.85,hw:.98};q.y=r.y;F.push(q)}
    // knocked over or pushed out of its lane and lying there: a thing to go round, not a queue to wait in
    for(const v of this.list)if(v.loose&&!v.gone){const q=v.lump??={walker:false,still:true};q.x=v.x;q.y=v.y;q.z=v.z;q.fx=v.fx;q.fz=v.fz;q.v=Math.abs(v.loose.vx*v.fx+v.loose.vz*v.fz);q.hl=v.hl;q.hw=v.hw+Math.abs(Math.sin(v.lie||0))*(v.spec.hgt||1.4)*.45;F.push(q)}
    for(const v of this.list)if(v.tr&&!v.gone)F.push(v.tr.box);
    // anything else that moves and is solid (animals, other people's vehicles)
    for(const o of this.G.world.movers)if(!(o instanceof Vehicle)&&!o.skip&&o!==this.G.player){const q=o.solid??={walker:false};q.x=o.x;q.y=o.y;q.z=o.z;q.fx=o.c;q.fz=-o.n;q.v=o.v||0;q.hl=o.hx;q.hw=o.hz;F.push(q)}}
  // ---- crashes: the last few are remembered for a while
  bang(o){if(o.force<.22)return;for(const s of this.spots)if(this.t-s.t<4&&Math.hypot(s.x-o.x,s.z-o.z)<9){s.f=Math.max(s.f,o.force);return}this.spots.push({x:o.x,y:o.y,z:o.z,f:o.force,t:this.t,n:0});if(this.spots.length>4)this.spots.shift()}
  // who comes past brakes, swerves away if it happens right in front, then rolls by slowly to look; now and then one stops for a moment
  gape(v,a,dt){if(v.gaze>0){v.gaze-=dt;return Math.min(a,-3)}const S=this.spots;for(let i=0;i<S.length;i++){const s=S[i],age=this.t-s.t;if(age>7+s.f*14)continue;const dx=s.x-v.x,dz=s.z-v.z,lo=dx*v.fx+dz*v.fz-v.hl,la=dx*v.fz-dz*v.fx,L=Math.abs(la);if(lo<-v.hl-3||lo>24||L>11||Math.abs(s.y-v.y)>4)continue;
      if(v.saw!==s){v.saw=s;if(age<1.5&&v.v>4&&lo>3&&L<3.5){v.shy=1.1;v.shyTo=la>0?-1:1}}
      if(v.shy>0)a=Math.min(a,-3.2);else if(lo<16){const c=2.8+L*.2;if(v.v>c)a=Math.min(a,(c-v.v)*1.1)}
      if(lo<5&&lo>0&&s.n<2&&v.kind!==2&&!v.inJ&&v.look!==s){v.look=s;if(Math.random()<.2+s.f*.2){s.n++;v.gaze=rnd(1.1,2.4)}}}
    if(v.shy>0){v.shy-=dt;const w=clamp(v.off+v.shyTo*.8,v.oa,v.ob);if(Math.abs(w-v.off)>.15&&this.sideClear(v,w>v.off?1:-1,Math.abs(w-v.off)))v.want=w}return a}
  // ---- driving
  // walk along the path with the vehicle drifting to offset w; the first thing in the way -> this.sg gap, sv its speed along the path, so the thing, sl its place across the road, sf 1 if it comes towards us
  scan(v,w,mg,far=1e9){const nb=this.ns,sl=v.v<3?(v.two?1.1:v.kind===1?.85:.72):.5;this.so=null;this.sg=1e9;this.sf=0;for(let j=0;j<v.J&&v.ad[j]<far;j++){const s=v.ai[j]&K,d=v.ad[j],off=v.off+clamp(w-v.off,-Math.max(0,d-.4)*sl,Math.max(0,d-.4)*sl),lx=v.lx[s],lz=v.lz[s],x=v.ax[j]+lx*off,z=v.az[j]+lz*off,st=j+1<v.J?v.ad[j+1]-d:2;
      for(let q=0;q<nb.length;q++){const o=nb[q],dx=o.x-x,dz=o.z-z,lo=dx*-lz+dz*lx;if(lo>8.5||lo<-7)continue;let la=dx*lx+dz*lz;const co=o.fx*-lz+o.fz*lx,cr=o.fx*lx+o.fz*lz;if(o.inJ&&Math.abs(cr)>.5&&o.v>.4){const t=Math.min(2.2,d/Math.max(v.v,3)),n=la+cr*o.v*t;if(la*n<0)la=0;else if(Math.abs(n)<Math.abs(la))la=n}else if(co>.5&&(o.offV||o.out)){const n=la+(o.out&&d>v.v*v.v/5+2?o.out:o.offV*Math.min(1.6,d/Math.max(v.v,3)+.2));if(la*n<0)la=0;else if(Math.abs(n)<Math.abs(la))la=n}
        // somebody beside me who is further back lets me go first
        if(co>.3&&d<4&&o.spec){const q=(o.x-v.x)*(v.fx+o.fx)+(o.z-v.z)*(v.fz+o.fz);if(q<-.3||q<=.3&&v.id<o.id)continue}const si=Math.abs(o.fx*lx+o.fz*lz),c=Math.abs(co),eL=c*o.hl+si*o.hw,eN=si*o.hl+c*o.hw;if(lo-eL>st||lo+eL<0)continue;
        // a long vehicle standing across: look at it piece by piece, its corners are not a wall
        if(si>.2&&o.hl>1.2){const nc=Math.ceil(o.hl/o.hw),h=o.hl-o.hw;let hit=1e9;for(let i=-nc;i<=nc;i++){const b=i/nc*h,L=lo+b*co,S=la+b*cr;if(L-o.hw>st||L+o.hw<0||Math.abs(S)>v.hw+o.hw+(mg>.2?.2:.05))continue;const g=d+L-o.hw-v.fo;if(g<hit)hit=g}if(hit<this.sg){this.sg=hit;this.so=o;this.sv=Math.max(0,o.v*co);this.sf=co<-.4&&o.v>.4?1:0;this.sl=la+off;this.sn=eN}continue}
        if(Math.abs(la)>v.hw+eN+(co<-.5&&o.v>.5?mg*.5:mg))continue;const g=d+lo-eL-v.fo;if(g<this.sg){this.sg=g;this.so=o;this.sv=Math.max(0,o.v*co);this.sf=co<-.4&&o.v>.4?1:0;this.sl=la+off;this.sn=eN}}
      if(this.so)return}}
  // may the vehicle move sideways (dir +1 left) without touching the one beside it?
  sideClear(v,dir,far=0){const pushy=v.boxed,slow=v.v<3,rm=pushy||slow?.2:.75;for(const o of this.nb){const dx=o.x-v.x,dz=o.z-v.z,lo=dx*v.fx+dz*v.fz,la=(dx*v.fz-dz*v.fx)*dir,w=v.hw+o.hw;if(la<0||la>w+Math.max(rm,pushy||slow?0:far+.4))continue;const L=v.hl+o.hl+.3,co=o.fx*v.fx+o.fz*v.fz,cl=Math.max(0,o.v*co-v.v);if(lo>L||co<-.3)continue;if(lo>-L){if(la<w+rm)return false}else if(!pushy&&cl>.3&&lo>-L-cl*1.1-cl*cl/5)return false}return true}
  idm(v,v0,g,lv){const a=v.spec.acc*(v.two?.42:.46),b=2.2,T=v.two?.65:v.kind===2?1.3:.9,s0=(v.two?.7:1.3)+(lv<.2&&this.so&&!this.so.spec?(v.two?.9:2.2):0),f=v.v<v0?1-(v.v/Math.max(v0,.1))**4:Math.max(-3,-(v.v-v0)*1.4/a);if(g>200)return a*f;const s=Math.max(0,s0+v.v*T+v.v*(v.v-lv)/(2*Math.sqrt(a*b)));return a*(f-(s/Math.max(g,.15))**2)}
  think(v,dt){if(v.tt>0){const c=v.near;c.length=0;for(const w of this.list)if(w!==v&&Math.abs(w.x-v.x)+Math.abs(w.z-v.z)<v.hl+w.hl+2)c.push(w);return}
    const L=this.L,nS=v.nS,end=v.head-nS-1,i0=Math.floor(v.u),t0=v.u-i0;v.age+=dt;if(this.tk-(v.drawn||0)>9){const y=this.G.world.height(v.x,v.z,v.y+.6);if(y!==null)v.y=v.yf=v.yr=y}
    // the path ahead
    const need=Math.max(20,v.v*v.v/4+16);let J=0,d=0,vE=99;const o=this.tmp;v.at(v.u,0,o);v.ax[0]=o.x;v.az[0]=o.z;v.ad[0]=0;v.ai[0]=i0;J=1;d=v.sl[i0&K]*(1-t0);for(let i=i0+1;i<end&&J<A;i++){const s=i&K;v.ax[J]=v.sx[s];v.az[J]=v.sz[s];v.ad[J]=d;v.ai[J]=i;J++;const c=Math.sqrt(v.vm[s]**2+2*1.7*Math.max(0,d-1));if(c<vE)vE=c;d+=v.sl[s];if(d>need&&J>8)break}v.J=J;const atEnd=v.done&&end-v.u<3;
    let v0=Math.min(this.wish(v),vE);const nb=this.nb;nb.length=0;const R=v.nodeD<30?Math.max(need+10,58):need+10;
    for(const w of this.list){if(w===v||w.fd<0||w.loose)continue;const dx=w.x-v.x,dz=w.z-v.z;if(dx*dx+dz*dz<R*R&&Math.abs(w.y-v.y)<3)nb.push(w)}for(const w of this.foes){if(w.own===v)continue;const dx=w.x-v.x,dz=w.z-v.z;if(dx*dx+dz*dz<R*R&&Math.abs(w.y-v.y)<3)nb.push(w)}
    const ns=this.ns??=[];ns.length=0;for(const w of nb){if(w.inJ&&w.v>.4){ns.push(w);continue}const D=(v.hw+w.hl+6.5)**2;for(let j=0;j<J;j+=3){const dx=w.x-v.ax[j],dz=w.z-v.az[j];if(dx*dx+dz*dz<D+30){if(w.spec||w.walker||sat(v.x,v.z,v.fx,-v.fz,v.hl,v.hw,w.x,w.z,w.fx,-w.fz,w.hl,w.hw)>-.12)ns.push(w);break}}}
    const cl=v.near;cl.length=0;for(const w of nb){if(w.walker)continue;const dx=w.x-v.x,dz=w.z-v.z,D=v.hl+w.hl+1.2+(v.v+(w.v||0))*.15;if(dx*dx+dz*dz<D*D)cl.push(w)}
    // sideways: my own place, or round something slow
    const e=L.g.edges[v.ed[i0&K]],near0=clamp(Math.ceil(v.v*1.05)+2,2,11);let ahead=near0;
    // a narrow place further on: start moving over in time, the sooner the further I have to go
    for(let j=near0+1;j<J&&j<17;j++){const s=v.ai[j]&K,c=clamp(v.off,v.lo[s]+v.hw+.1,v.hi[s]-v.hw-.1),D=Math.abs(c-v.off);if(D>.2&&v.ad[j]-v.fo<D*2.4+4+v.v)ahead=j}
    let w=this.base(v,i0,ahead);const oa=v.oa,ob=v.ob,sq=v.still>2.5||v.sqT>0,mg=sq?.1:v.two?.24:.34;
    if(v.stop===1||v.stop===2){w=clamp(Math.min(ob-.15,e.one&&!v.hire?6.4:9),oa,ob)}
    if(!e.one&&!v.stop){let m=99;for(const o of nb){const co=o.fx*v.fx+o.fz*v.fz;if(co>-.6||o.v<.3&&o.spec&&!o.by)continue;const dx=o.x-v.x,dz=o.z-v.z,lo=dx*v.fx+dz*v.fz;if(lo>-2&&lo<9+v.v*2.5+o.v*2)m=Math.min(m,lo)}if(m<99)w=Math.max(w,Math.min(ob+.12,Math.max(w,v.hw+.45+(v.two?.2:.1))))}
    if(v.still>2.5&&v.by&&!v.by.spec)v.sqT=5;else if(v.sqT>0)v.sqT-=dt;if(v.sqT>0)v0=Math.min(v0,2.4);   // squeezing past: slowly, and with less room than usual
    v.boxed=v.still>4&&!!v.by&&!v.by.spec&&!v.by.player&&!v.by.walker;if(v.boxed&&v.still>5)v.held=Math.max(v.held,6);let want=w,moving=false;this.scan(v,w,mg);this.near=this.so&&!this.so.spec&&Math.abs(this.sl-v.off)<v.hw+this.sn+.25?this.sg:0;let g=this.sg,lv=this.sv,ob0=this.so,sf=this.sf,sl=this.sl,sn=this.sn;
    // cars stay in the queue; only two-wheelers thread through it
    const queue=ob0&&ob0.spec&&!ob0.stop&&!v.two&&ob0.v<3&&v.still<12&&ob0.fx*v.fx+ob0.fz*v.fz>.5;
    if(ob0&&!v.stop&&!queue&&(lv<v0*.72||sf)&&g<(ob0.spec?9:16)+v.v*2.6&&oa<ob){const m=mg+(v.two?.1:.14),cR=sl-sn-v.hw-m,cL=sl+sn+v.hw+m,first=v.pass&&Math.abs(v.passOff-cL)<Math.abs(v.passOff-cR)?1:v.two&&Math.abs(cL-v.off)<Math.abs(cR-v.off)?1:0;let best=null,bg=v.boxed?g+1.2:g+5+(ob0.hl||0);
      for(let q=0;q<4;q++){if(q>1&&(!v.two||e.one))break;const c=q>1?(q===2?ob:oa):(q===0)===(first===1)?cL:cR;const x=clamp(c,oa,ob);if(Math.abs(x-c)>.12)continue;const over=!e.one&&x<v.hw;if(over&&(v.nodeD<28||e.w<4.5&&!v.two||ob0.spec&&!ob0.stop&&ob0.v<.6&&!(ob0.fx*v.fx+ob0.fz*v.fz<0)))continue;this.scan(v,x,mg);const gg=this.sg;if(gg>bg&&!(over&&this.sf&&gg<(v.still>6?13:32))&&!(over&&gg<g+16+v.v*2)){best=x;break}}
      if(best!==null){want=best;v.pass=1.2;v.passOff=best;this.scan(v,want,mg);g=this.sg;lv=this.sv;ob0=this.so;sf=this.sf}else{this.scan(v,w,mg);g=this.sg}}
    else if(v.pass>0&&!v.stop){v.pass-=dt;want=clamp(v.passOff,oa,ob);this.scan(v,want,mg);const g2=this.sg;if(g2<g-1||this.sf&&g2<24){want=w;v.pass=0;this.scan(v,w,mg)}else{g=g2;lv=this.sv;ob0=this.so;sf=this.sf}}
    const aim=want;if(Math.abs(want-v.off)>.12&&!this.sideClear(v,want>v.off?1:-1,Math.abs(want-v.off))){want=v.off;moving=true;if(w!==v.off){this.scan(v,want,mg);if(this.sg<g){g=this.sg;lv=this.sv;ob0=this.so;sf=this.sf}}}
    v.out=v.boxed&&v.pass>0?clamp(v.passOff-v.off,-1.2,1.2):0;v.want=want;v.moving=moving;v.inJ=v.go>=0&&v.go>v.u-5;if(sf)g=Math.max(.1,g*.5-.3);
    let a=ob0?this.idm(v,v0,Math.max(.05,g),lv):this.idm(v,v0,1e9,0);
    {const D=Math.abs(aim-v.off);v.need=0;if(D>.25){this.scan(v,v.off,mg,30);if(this.so&&this.sg<30&&!this.so.spec&&!this.so.walker){const need=v.need=D/.66+.7;if(moving&&v.still<4){const c=Math.sqrt(3*Math.max(0,this.sg-need));if(v.v>c-.1)a=Math.min(a,(c-v.v)*3-.2);else a=Math.min(a,(c-v.v)*2)}else{const c=Math.max(1.3,this.sv+Math.max(0,this.sg-.3)*SIDE[v.kind]*.8/D);a=Math.min(a,(c-v.v)*2.5)}}}}
    v.jam=false;if(v.shut&&!v.stop&&!e.one){let d1=-99;for(let j=0;j<J&&v.ad[j]<30;j++){const s=v.ai[j]&K;if(v.rh[s]-v.rl[s]<v.hw*2+.24){d1=v.ad[j]-v.fo-2.6;break}}v.jam=d1>-99&&d1<=-1;if(d1>-1.8){a=Math.min(a,this.idm(v,v0,Math.max(.1,d1+1.3),0));const s=v.ai[0]&K;if(v.v>.3||v.off<v.hi[s]-v.hw-.3)v.want=Math.max(v.want,v.hi[s]-v.hw-.15)}}
    if(!e.one&&!v.stop)a=this.meet(v,a,v0,e,i0);
    // junctions: give way to the bigger road and to whoever is there first
    v.blink=0;v.node=-1;v.nodeD=99;let held=false;for(let j=0;j<J&&v.ad[j]<26;j++){const s=v.ai[j]&K;if(!v.nd[s]||v.ai[j]<i0)continue;const node=v.nd[s]-1,D=v.ad[j],turn=v.na[s];if(v.node<0){v.node=node;v.nodeD=D}if(Math.abs(turn)>.5&&D<22&&!v.blink)v.blink=turn>0?-1:1;const wave=e.ring&&this.gate&&this.gate.grp>=0&&this.place1(node)===this.gate.grp;if(!v.nw[s]&&!wave||v.go>=v.ai[j])continue;let hw=2;for(const f of L.g.nodes[node].e)if(f!==e)hw=Math.max(hw,f.one&&!f.ring?5.2:f.w/2);if(e.c==='trunk'&&!e.ring&&L.g.edges[v.ed[v.ai[Math.min(J-1,j+2)]&K]].ring)hw+=3.5;const line=D-hw-.7-v.fo;if(line<-1.2){v.go=v.ai[j];continue}if(line>v.v*v.v/3.2+5)break;
      // those going round wait while a road is waved in
      if(wave){if(line<v.v*v.v/7)continue;held=true;a=Math.min(a,this.idm(v,v0,Math.max(.12,line+(v.two?.7:1.3)),0));break}
      if(this.full(v,j,s,e)||this.busy(v,j,node,e,turn,v.nw[s]===2,hw)&&v.wait<v.wmax){held=true;const q=this.idm(v,v0,Math.max(.12,line+(v.two?.7:1.3)),0);if(q<a)a=q;if(v.v<.6)v.wait+=dt}else{if(line<1.5||v.wait>=v.wmax){v.go=v.ai[j];v.wait=0}else if(v.nw[s]===2){const c=Math.sqrt(9+2*1.8*Math.max(0,line));a=Math.min(a,(c-v.v)*1.6)}}break}
    // stops for passengers
    if(v.hire&&!v.gone)a=v.hire.think(v,a,dt,w);else if(RIDE.has(v.type)&&!v.gone){v.stopT-=dt;if(v.stop===0&&v.stopT<0){if(v.nodeD>24&&(e.one?ob>4.5:v.kind===0&&e.rank<3&&ob>2)&&v.v>2&&!e.ring&&!held)v.stop=1;else v.stopT=2}else if(v.stop===1){v.blink=-1;if(Math.abs(v.off-w)<.35){a=Math.min(a,-Math.min(2.2,v.v*1.1));if(v.v<.25){v.stop=2;v.stopT=rnd(4,9)}}else a=Math.min(a,(3.6-v.v)*.8);if(v.nodeD<14)v.stop=0,v.stopT=5}else if(v.stop===2){a=-3;v.blink=-1;if(v.stopT<0){v.blink=1;const x=this.base(v,i0,ahead);if(this.sideClear(v,-1,v.off-x)||v.stopT<-6){v.stop=0;v.stopT=rnd(25,70)}}}}
    v.stuck=!held&&!v.stop&&v.v<.3&&!!ob0&&!!ob0.spec&&!ob0.stop&&ob0.wait<=0?(v.stuck||0)+dt:v.nose>0?v.stuck:0;if(v.nose>0){v.nose-=dt;if(!held)a=Math.max(a,(1.1-v.v)*2);if(v.nose<=0)v.stuck=0}
    else if(v.stuck>7&&(ob0.fx*v.fx+ob0.fz*v.fz<.85||g<.35)){let ok=true;for(const w of cl)if(w.nose>0)ok=false;if(ok)v.nose=3}
    // somebody on foot steps in front of a car: it stops and honks, and after a moment goes round
    if(!v.two&&this.me.on&&this.G.player.mode==='walk'){const m=this.me,dx=m.x-v.x,dz=m.z-v.z,lo=dx*v.fx+dz*v.fz-v.hl,la=Math.abs(dx*v.fz-dz*v.fx);if(lo>-.5&&lo<4+v.v*v.v/5&&la<v.hw+.6&&v.polite<2.6){v.polite+=v.v<.4?dt:0;a=Math.min(a,-v.v*v.v/(2*Math.max(.3,lo-1.6))-.2);if(v.v<.4&&v.honkT<20){this.G.emit('horn',v);v.honkT=26}}else if(lo<-v.hl*2-6||lo>40)v.polite=0}
    if(this.spots.length&&!v.pace&&!v.line)a=this.gape(v,a,dt);if(v.hit>0){v.hit-=dt;a=-6}
    if(atEnd){const s=v.head-nS-1&K;if(this.G.world.within(v.sx[s],v.sz[s],22)){a=Math.min(a,-2);v.still+=dt}}   // roads that leave the map are simply driven to the end
    v.acc=v.pace&&ob0!==this.me?clamp((v.pace-v.v)*2,-2,2):clamp(a,-v.spec.brake,v.spec.acc*.6);v.gap=g;   /* line and pace: kept to by vehicles that play in a film */
    // patience
    const pl=ob0&&(ob0.player||ob0.walker)&&g<6;if(v.v<.3&&!v.stop&&!held&&v.hit<=0){v.still+=dt;v.by=ob0;v.honkT-=dt;if(pl&&v.still>1.4&&v.honkT<4){this.G.emit('horn',v);v.honkT=rnd(7,14)}else if(!pl&&v.honkT<0&&v.type!=='bike'){this.G.emit('horn',v);v.honkT=rnd(9,26)}
      if(ob0&&ob0.spec&&!ob0.stop&&(v.still>20||v.stay>10||v.still>4&&(ob0.by===v||ob0.fx*v.fx+ob0.fz*v.fz<.3&&ob0.v<.3))){v.knot+=.1;this.stats.ghost++}}else if(v.v>.8){v.still=0;v.knot=0;v.cau=0;if(!held)v.wait=0}
    // stuck close behind something that will not move: back up a little to get room to steer round it, and let the one ahead do so
    const near=Math.max(v.two?3:v.kind===2?6:4.2,v.need+.5);v.wb=v.v<(v.need>0&&ob0&&!ob0.spec?.35:.05)&&!v.stop&&!held&&v.hit<=0&&!!ob0&&(ob0.spec?(ob0.wb&&v.still>1||v.knot>0&&!ob0.wb&&(v.knot>4||v.kind<ob0.kind||v.kind===ob0.kind&&v.id>ob0.id))&&g<2.6:v.still>(v.two?1:2)&&g<near-.4&&(!v.shut||v.jam));if(!v.wb)v.back=0;else if(v.back<=0)v.back=ob0.spec?2.4:near-Math.max(0,g);if(v.back>0){if(this.rear(v))v.v=0;else v.back=0}else if((!ob0||v.cau&&g>1.5)&&!held&&!v.stop&&!v.hold&&v.still>(ob0?2:3)&&v.v<.5&&v.hit<=0&&this.rear(v)){v.v=0;v.back=1.4;v.cau=0;if(!ob0)v.still=1}   // the way is free but I am caught on something: back off and try again
    // how long have I really been here? (a metre to and fro does not count as getting on)
    v.que=held||v.stop===2||!!ob0&&!!ob0.spec&&!!ob0.que&&ob0.fx*v.fx+ob0.fz*v.fz>.4;   // in the queue for a junction: that is a wait like any other
    if(v.stop||v.que||Math.abs(v.x-v.sx0)+Math.abs(v.z-v.sz0)>3){v.stay=0;v.sx0=v.x;v.sz0=v.z}else v.stay+=dt;
    // blocked for good, by a thing or by those waiting for one: the last in the queue turns round first
    v.blk=!!ob0&&!v.stop&&!held&&!e.one&&(ob0.spec?ob0.blk&&v.still>1.5:!ob0.walker&&v.still>(ob0.player?9:4));if(v.blk&&v.v<.05&&v.still>3&&v.back<=0&&!v.gone&&!v.hold){let last=true;e.shutT=this.t+20;if(v.still<11)for(const w of cl)if(w.spec&&w.fx*v.fx+w.fz*v.fz>.5&&(w.x-v.x)*v.fx+(w.z-v.z)*v.fz<-1)last=false;if(last&&this.around180(v,e))return}
    // jammed in some other way (nose to nose, wedged beside somebody), or at the end of a road: do not stand there for ever, go back
    if(!v.gone&&v.v<.3&&!e.one&&(atEnd?v.still>1.5&&v.done&&!v.fd:v.stay>(v.hold?10:8)+(v.id%3)&&!!(ob0||v.hold||v.cau)&&!v.pace&&!v.line)){if(this.around180(v,e))return;if(v.v<.05&&v.back<=0&&ob0&&!ob0.spec&&this.rear(v)){v.v=0;v.back=1}}
    v.braking=v.acc<-.9&&v.v>.4||v.v<.4&&(held||v.stop===2||!!ob0&&g<4)}
  // (whoever has waited 5 s goes next) somebody comes towards me and between us the road is too narrow for both: one waits before it
  meet(v,a,v0,e,i0){v.hold=false;let h=1e9;for(const w of this.nb){if(!w.spec||w.fx*v.fx+w.fz*v.fz>-.6)continue;const dx=w.x-v.px,dz=w.z-v.pz,lo=dx*v.fx+dz*v.fz;if(lo<1||lo>36||Math.abs(dx*v.fz-dz*v.fx)>6)continue;const W=v.hw*2+w.hw*2+.5;let d1=-1,d2=0;for(let j=0;j<v.J&&v.ad[j]<lo;j++){const s=v.ai[j]&K;if(v.hi[s]-v.lo[s]<W){if(d1<0)d1=v.ad[j];d2=v.ad[j]}}if(d1<0)continue;
      const mine=d1-v.fo-1,his=lo-w.hl-d2-1;if(mine<.3||w.hold)continue;if(his>.3){const p=mine/Math.max(v.v,2),q=his/Math.max(w.v,2),a=v.held>5,b=w.held>5;if(a!==b?(a?q>1.2:p<=1.2):p<q-.4||p<=q+.4&&v.id<w.id)continue}h=Math.min(h,mine-(v.two?0:1.5))}
    if(h>1e8){v.held=Math.max(0,v.held-.05);return a}v.hold=true;v.held+=.1;{const s=v.ai[0]&K,q=v.ai[Math.min(v.J-1,1)]&K;v.want=Math.max(v.want,Math.min(v.hi[s],v.hi[q])-v.hw-.12)}return Math.min(a,this.idm(v,v0,Math.max(.1,h+(v.two?.4:1)),0))}
  // no way through at all: turn round slowly on the spot and go back
  around180(v,e){const i=Math.floor(v.u)&K,k=v.rk[i],d=-v.rd[i];if(e.one||v.stay<9&&!this.L.good[v.kind][e.id*2+(d<0?1:0)])return false;for(const w of this.nb){const D=Math.hypot(w.x-v.x,w.z-v.z);if(w.walker||D>v.hl+w.hl+.4)continue;if(w.spec&&!w.player&&!w.lump?D<(v.stay>12?v.hl*.8+w.hl*.5+.3:v.hl+.35+w.hl*.75):sat(v.x,v.z,v.fx,-v.fz,v.hl+.8,v.kind===2?v.hl:Math.max(v.hw,v.hl*.75),w.x,w.z,w.fx,-w.fz,w.hl,w.hw)<.08)return false}
    const f=v.turn0??=[0,0,0,0,0,0],x=v.x,z=v.z,h=v.h,y=v.y,yf=v.yf,yr=v.yr;const old={};for(const q in v){const a=v[q];old[q]=ArrayBuffer.isView(a)?a.slice():a}let ok=this.place(v,e,k,d,0,true);if(ok)for(const w of this.nb){if(w.walker||Math.abs(w.x-v.x)+Math.abs(w.z-v.z)>12)continue;const t=w.tt>0?w.turn0:null;if(sat(v.x,v.z,v.fx,-v.fz,v.hl,v.hw,w.x,w.z,w.fx,-w.fz,w.hl,w.hw)<.03||t&&Math.hypot(t[3]-v.x,t[4]-v.z)<v.hw+w.hw+.5){ok=false;break}}if(!ok){for(const q in old){const a=old[q];if(ArrayBuffer.isView(a))v[q].set(a);else v[q]=a}return false}v.y=y;v.yf=yf;v.yr=yr;f[0]=x;f[1]=z;f[2]=h;f[3]=v.x;f[4]=v.z;f[5]=wrap(v.h-h);if(Math.abs(f[5])>2.9)f[5]=-Math.abs(f[5]);v.tt=v.two?2.6:5;v.tl=v.tt;v.tw=0;v.que=false;this.pose(v);return true}
  pose(v){const f=v.turn0,q=1-v.tt/v.tl,t=q*q*(3-2*q);v.x=f[0]+(f[3]-f[0])*t;v.z=f[1]+(f[4]-f[1])*t;v.h=f[2]+f[5]*t;v.fx=Math.sin(v.h);v.fz=Math.cos(v.h);const b=v.spec.base/2;v.px=v.x+v.fx*b;v.pz=v.z+v.fz*b;v.bx=v.x-v.fx*b;v.bz=v.z-v.fz*b;v.c=v.fx;v.n=-v.fz;if(v.tr)this.pull(v)}
  // is there room to back up a bit?
  rear(v){if(v.u<4||v.head-v.u>K-12)return false;for(const o of this.nb){const dx=o.x-v.x,dz=o.z-v.z,lo=dx*v.fx+dz*v.fz,la=Math.abs(dx*v.fz-dz*v.fx),c=Math.abs(o.fx*v.fx+o.fz*v.fz),q=Math.sqrt(Math.max(0,1-c*c));if(lo<0&&lo>-(v.hl+o.hl*c+o.hw*q+.45+Math.max(0,o.v)*1.2)&&la<v.hw+o.hw*c+o.hl*q+.1)return false}return true}
  // the roundabout: one road at a time is waved in, for a few seconds, the one that waited longest next
  turn(v,e){const Q=this.gate??={cur:-1,end:0,t0:0,ask:new Map,key:new Map,grp:-1};let q=Q.ask.get(e.id);if(!q)Q.ask.set(e.id,q={from:this.t,last:0,node:v.node});if(this.t-q.last>1)q.from=this.t;q.last=this.t;return Q.cur===e.id&&this.t<Q.end}
  // roads that come into the ring side by side count as one place
  place1(n){const K1=this.gate.key;let id=K1.get(n);if(id===undefined){const N=this.L.g.nodes,a=N[n];id=n;for(const f of this.L.g.edges)if(f.ring)for(const m of[f.a,f.b])if(m<id&&Math.hypot(N[m].x-a.x,N[m].z-a.z)<8)id=m;K1.set(n,id)}return id}
  wave(){const Q=this.gate;if(!Q)return;const t=this.t,c=Q.ask.get(Q.cur);let best=-1,old=1e9,n=0;for(const[id,q]of Q.ask)if(t-q.last<.6&&id!==Q.cur){n++;if(q.from<old){old=q.from;best=id}}const more=c&&t-c.last<.6;
    if(t<Q.end){if(more&&Q.end<Q.t0+9&&Q.end-t<.3&&(!n||t-old<10))Q.end=t+.5;else if(n&&!more&&Q.end-t>1)Q.end=t+.4;return}if(!n&&!more){Q.cur=Q.grp=-1;return}
    // nobody else waits: go on. otherwise first let the place clear, with those going round held back
    if(!n){Q.end=t+1.2;Q.t0=t;return}const q=Q.ask.get(best);if(c)c.from=t;Q.cur=-1;Q.grp=this.place1(q.node);if(Q.next!==best){Q.next=best;Q.since=t}
    const N=this.L.g.nodes[q.node];let busy=false;for(const w of this.list){if(w.go<0||w.go<w.u-24)continue;const dx=N.x-w.x,dz=N.z-w.z;if(dx*dx+dz*dz<81&&(w.v>.3||dx*w.fx+dz*w.fz>-3)){busy=true;break}}if(busy&&t<Q.since+3)return;Q.cur=best;Q.next=-1;Q.t0=t;Q.end=t+4.5;q.from=t}
  // no room beyond the junction (or no more room on the roundabout): wait before it
  full(v,j,s,e){const L=this.L,to=L.g.edges[v.ed[v.ai[Math.min(v.J-1,j+3)]&K]];if(to.ring&&!e.ring){if(!this.turn(v,e))return true;if(v.wait<2.1)v.wait=2.1}
    if(v.wait>25)return false;const a=v.ad[j]+3,b=a+v.spec.len+5;for(let q=j;q<v.J&&v.ad[q]<b;q++){if(v.ad[q]<a)continue;const i=v.ai[q]&K,x=v.ax[q]+v.lx[i]*v.want,z=v.az[q]+v.lz[i]*v.want;for(const w of this.nb)if(w.spec&&w.v<.5&&w.node!==v.node&&Math.abs(w.x-x)+Math.abs(w.z-z)<2.6&&w.fx*v.lz[i]*-1+w.fz*v.lx[i]>.3)return true}return false}
  // would I meet somebody with priority if I went now?
  busy(v,j0,node,e,turn,minor,hw){const late=v.wait>2,ac=v.spec.acc*(v.two?.42:.46)*.85;let from=j0;while(from>0&&v.ad[j0]-v.ad[from]<hw+1)from--;
    for(const w of this.nb){if(!w.J)continue;let pr=false;if(w.player)pr=w.v>.8;else{const we=this.L.g.edges[w.ed[Math.floor(w.u)&K]];if(w.v<.15&&(w.stop||w.hit>0||w.node===node&&w.go<0))continue;const same=w.node===node;if(we.rank>e.rank)pr=true;else if(we.rank===e.rank&&same)pr=w.go>=0&&w.go>=w.u-1||(turn<-.6&&w.nodeD<v.nodeD+14&&w.fx*v.fx+w.fz*v.fz<-.7)||w.nodeD<v.nodeD-1.5||Math.abs(w.nodeD-v.nodeD)<=1.5&&w.id<v.id;else if(same&&w.go>=w.u-1)pr=true}if(!pr)continue;
      // when would I be at each point of my way through, and is he anywhere near it then?
      const lo=late?w.v*.95:Math.max(0,w.v*.8-.3),up=w.v*1.1+(late?.2:.8),mg=v.hw+w.hw+.45,ex=w.hl+(late?.3:1);for(let j=from;j<v.J&&v.ad[j]<v.ad[j0]+(e.one?8:11);j++){const s=v.ai[j]&K,d=v.ad[j],x=v.ax[j]+v.lx[s]*v.want,z=v.az[j]+v.lz[s]*v.want,t1=(Math.sqrt(v.v*v.v+2*ac*Math.max(0,d-1))-v.v)/ac,t2=(Math.sqrt(v.v*v.v+2*ac*(d+v.spec.len+1.5))-v.v)/ac,D1=lo*t1-ex,D2=up*t2+ex,wo=w.player?0:w.want;
        for(let q=0;q<w.J-1;q++){const a=w.ad[q],b=w.ad[q+1];if(b<D1)continue;if(a>D2)break;const sl=b-a||1,tx=(w.ax[q+1]-w.ax[q])/sl,tz=(w.az[q+1]-w.az[q])/sl,dx=x-w.ax[q]-tz*wo,dz=z-w.az[q]+tx*wo,f=dx*tx+dz*tz;if(f<-1||f>sl+1)continue;if(Math.abs(dx*tz-dz*tx)<mg)return true}}}
    return false}
  move(v,dt){if(v.tt>0){v.v=0;v.acc=0;if(v.tw<3)for(const w of v.near)if(w.v>.3&&!w.walker&&sat(v.x,v.z,v.fx,-v.fz,v.hl,v.hw,w.x,w.z,w.fx,-w.fz,w.hl,w.hw)<.9){v.tw+=dt;return}const t0=v.tt;v.tt=Math.max(0,v.tt-dt);this.pose(v);if(v.tw<4.5)for(const w of v.near){if(w.walker||w.gone||sat(v.x,v.z,v.fx,-v.fz,v.hl,v.hw,w.x,w.z,w.fx,-w.fz,w.hl,w.hw)>-.05)continue;v.tt=t0;this.pose(v);v.tw+=dt;return}v.spin=(v.spin+dt*.8)%1000;return}
    if(v.back>0&&v.v<.05){const q=.9*dt,u=v.u;v.back-=q;v.v=0;v.offV=0;v.u-=q/v.sl[Math.floor(v.u)&K];v.spin-=q;if(!this.step(v)){v.u=u;v.back=0}else if(v.back>0)return;v.back=0}
    v.v=Math.max(0,v.v+v.acc*dt);if(v.v<.02&&v.acc<=0){v.v=0;v.offV=0;return}const nS=v.nS;let i=Math.floor(v.u);v.u+=v.v*dt/v.sl[i&K];v.spin=(v.spin+v.v*dt)%1000;while(v.head-nS-1<v.u+25)if(!this.emit(v))break;const end=v.head-nS-1.02;if(v.u>end){v.u=end;v.over=true;const f=this.G.camera.focus;if(!this.G.world.within(v.px,v.pz,24)||this.hidden(v.x,v.z,Math.hypot(v.x-f.x,v.z-f.z)))v.gone=true;else if(v.still>4)this.leave(v,99);v.v=0;return}
    if(v.done&&!v.fd&&v.u>end-7){const s=v.head-nS-1&K;if(!this.G.world.within(v.sx[s],v.sz[s],22))v.fd=-1}
    const lm=Math.min(SIDE[v.kind]+(v.two?.3:0),v.v*(v.v>3?.85:v.two?1.15:.95)),t=clamp((v.want-v.off)*2.2,-lm,lm);v.offV+=(t-v.offV)*Math.min(1,7*dt);const u0=v.u-v.v*dt/v.sl[i&K],o0=v.off,h=v.h;v.off+=clamp(v.offV,-lm,lm)*dt;
    if(!this.step(v)){
      // touching: slide off sideways if there is room, else go straight on, else stand
      const w=this.hitBy,a=i&K,sd=(w.x-v.x)*v.lx[a]+(w.z-v.z)*v.lz[a]>0?-1:1,q=o0+sd*Math.min(.6,.15+v.v*.35)*dt;v.off=clamp(q,Math.min(o0,v.lo[a]+v.hw),Math.max(o0,v.hi[a]-v.hw));
      if(!this.step(v)){v.off=o0;if(!this.step(v)){v.u=u0;v.off=o0+sd*.35*dt;if(v.off<v.lo[a]+v.hw&&sd<0||v.off>v.hi[a]-v.hw&&sd>0||!this.step(v))v.off=o0;v.v=Math.min(v.v,.25);v.offV=0;v.cau=1;return}}v.offV=0;v.v=Math.min(v.v,2.2)}v.yaw=(v.yaw||0)+(wrap(v.h-h)/dt-(v.yaw||0))*Math.min(1,6*dt)}
  // put the vehicle where u and off say, its back following its front. false (and nothing changed) if that would push it into something
  step(v){const o=v.at(v.u,v.off,this.tmp),b=v.spec.base,dx=o.x-v.bx,dz=o.z-v.bz,d=Math.hypot(dx,dz)||1,fx=dx/d,fz=dz/d,x=o.x-fx*b/2,z=o.z-fz*b/2,N=v.near,tl=.05-Math.min(.25,v.knot*.06);
    for(let i=0;i<N.length;i++){const w=N[i];if(w.gone||w.fd<0)continue;const tol=w.spec?((w.x-v.x)*fx+(w.z-v.z)*fz<-.2?Math.min(tl,-.1):tl):v.stay>8?(v.stay>12?-.35:-.2):(w.x-v.x)*fx+(w.z-v.z)*fz<-.2?-.04:.05,q=sat(x,z,fx,-fz,v.hl,v.hw,w.x,w.z,w.fx,-w.fz,w.hl,w.hw);if(q>=tol)continue;const q0=sat(v.x,v.z,v.fx,-v.fz,v.hl,v.hw,w.x,w.z,w.fx,-w.fz,w.hl,w.hw);if(q<q0-1e-5&&(w.spec||q0>-.15)){this.hitBy=w;return false}}
    v.px=o.x;v.pz=o.z;v.fx=fx;v.fz=fz;v.bx=o.x-fx*b;v.bz=o.z-fz*b;v.h=Math.atan2(fx,fz);this.sit(v);return true}
  tick(dt){if(!this.on)return;this.t+=dt;while(this.spots.length&&this.t-this.spots[0].t>22)this.spots.shift();const l=this.list,L=this.L,f=this.G.camera.focus,k=this.tk=(this.tk|0)+1;if(!this.known||k%120===0||Math.hypot(f.x-this.kx,f.z-this.kz)>12){this.known=L.measure(f.x,f.z,this.seeded?6:60,this.R*1.2);if(this.known){this.kx=f.x;this.kz=f.z}}this.meNow();if(k%6===0){this.others();this.wave()}if(k%15===0)this.manage();
    const m=this.me,slow=this.G.q.low;for(let i=0;i<l.length;i++){const v=l[i];if(v.loose)continue;if((k+v.id)%(slow?8:6)===0){const lazy=slow&&v.still<2&&v.nodeD>26&&!v.stop&&(!v.seen||v.dq>4900);if(!lazy)this.think(v,slow?.1333:.1);else if((k+v.id)%16===0)this.think(v,.2667)}this.move(v,dt);
      // the player ran into it, or it into the player
      if(v.calm>0)v.calm-=dt;if(v.angry>0)v.angry=Math.max(0,v.angry-dt);if(m.on&&v.hit<=0&&!this.G.player.spec){   // vehicles against vehicles: crash.js
        const dx=m.x-v.x,dz=m.z-v.z;if(dx*dx+dz*dz<(v.hl+m.hl+.5)**2&&Math.abs(m.y-v.y)<2.5){const a=Math.abs(dx*v.fx+dz*v.fz),c=Math.abs(dx*v.fz-dz*v.fx),co=Math.abs(m.fx*v.fx+m.fz*v.fz),si=Math.abs(m.fx*v.fz-m.fz*v.fx);if(a<v.hl+co*m.hl+si*m.hw+.06&&c<v.hw+si*m.hl+co*m.hw+.06&&(m.v>.7||v.v>1.2&&v.calm<=0)){v.calm=6;v.hit=rnd(1.1,1.9);v.jolt=Math.min(1,.3+m.v*.09);v.v*=.2;this.G.emit('horn',v);v.honkT=rnd(4,9)}}}}
    for(let i=l.length;i--;){const v=l[i];if(v.fd){v.fade+=v.fd*dt*1.1;if(v.fade>=1){v.fade=1;v.fd=0}else if(v.fade<=0){this.drop(v);continue}}if(v.gone)this.drop(v)}}
  // ---- drawing
  frame(dt){const D=this.draw;if(!this.on||!D?.ready)return;const G=this.G,w=G.world,low=G.q.low;this.view();D.fleet.tick(dt);D.begin();const cf=this.cf,cx=this.cx,cz=this.cz,cs=this.cosA,back=low?-9:-34;
    for(const v of this.list){const dx=v.x-cx,dz=v.z-cz,d=Math.sqrt(dx*dx+dz*dz),fr=dx*cf.x+dz*cf.z;const far=d>this.R*1.1;v.dq=d*d;v.seen=!far&&!(d>12&&(fr<back||low&&fr<d*(cs-.12)-v.hl));if(!v.seen&&(this.tk+v.id)%10)continue;
      const b=v.spec.base/2,yf=w.height(v.x+v.fx*b,v.z+v.fz*b,v.yf+.45),yr=w.height(v.x-v.fx*b,v.z-v.fz*b,v.yr+.45);if(yf!==null)v.yf=Math.abs(yf-v.yf)>.8?yf:v.yf+(yf-v.yf)*Math.min(1,14*dt);if(yr!==null)v.yr=Math.abs(yr-v.yr)>.8?yr:v.yr+(yr-v.yr)*Math.min(1,14*dt);v.y=(v.yf+v.yr)/2;if(!v.two&&(v.sqT>0||v.tip)){const l=w.height(v.x+v.fz*v.hw,v.z-v.fx*v.hw,v.y+.45),r=w.height(v.x-v.fz*v.hw,v.z+v.fx*v.hw,v.y+.45);let t=l===null||r===null||Math.abs(l-r)>.35?0:Math.atan2(l-r,v.hw*2);v.tip+=(t-v.tip)*Math.min(1,8*dt);if(Math.abs(v.tip)<.002&&!t)v.tip=0;v.y+=Math.abs(Math.sin(v.tip))*v.hw*.5}   // two wheels up on the verge
      v.drawn=this.tk;if(!v.seen)continue;
      v.dive+=(clamp(v.acc,-5,4)*(v.two?.004:v.kind===1?.008:.004)-v.dive)*Math.min(1,5*dt);const la=v.v*(v.yaw||0);let roll=v.two?-Math.atan(la/9.8):la*.012;roll=clamp(roll,-.6,.6);const s=G.time*(v.two?9:6.5)+v.id*2.1,m=Math.min(1,v.v/9);if(v.jolt>0){v.jolt-=dt*.9;roll+=Math.sin(s*2.4)*.05*Math.max(0,v.jolt)}
      v.roll+=(roll-v.roll)*Math.min(1,8*dt);v.pitch=Math.atan2(v.yf-v.yr,b*2)+v.dive+Math.sin(s)*.0022*m;v.bob=Math.sin(s*1.31)*.006*m;if(v.tip)v.roll+=(v.tip-v.roll)*Math.min(1,dt*20)*.6;if(v.lie||v.lift){v.roll=v.lie;v.bob=v.lift}D.put(v,d);if(v.tr){const t=v.tr;stand(t,w,v.y,v.pitch,dt);t.bob=v.bob*.6;t.fade=v.fade;D.put(t,d)}}
    G.rivals?.draw(D,dt);D.end()}
}
export {Vehicle};
