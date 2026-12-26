// Where people may walk. Every road has two walking lines, one on each side: beside a wide road the line runs on the verge or pavement where the tarmac ends,
// in a small lane along its edge. A strip between two carriageways is never a walking line. Worked out only where somebody needs it, then remembered.
const STEP=4,NONE=0,NEW=-1;
import {likes} from './school_run.js';
export class Ways{
  constructor(P){this.P=P;this.g=P.G.graph;this.w=P.w;this.o={x:0,z:0,h:0};this.big=[];const o=this.o;for(const e of this.g.edges)if(e.w>=7)for(let s=2;s<e.len;s+=4){this.g.at(e,s,1,0,o);this.big.push({e,x:o.x,z:o.z,fx:Math.sin(o.h),fz:Math.cos(o.h)})}}
  // tarmac on all sides: the middle of something wide
  wide(x,z,r=3){const w=this.w;for(let i=0;i<8;i++)if(!w.isPaved(x+Math.cos(i*.785)*r,z+Math.sin(i*.785)*r))return false;return w.isPaved(x,z)}
  cell(e,i,side){const n=Math.floor(e.len/STEP)+2;if(i<0||i>=n)return NONE;const t=e.ways??={'1':new Float32Array(n).fill(NEW),'-1':new Float32Array(n).fill(NEW)},c=t[side];if(c[i]!==NEW)return c[i];const v=this.find(e,Math.min(e.len,i*STEP),side);if(v===null)return NONE;return c[i]=v}
  find(e,s,side){if(e.o1&&side<0)return NONE;/* that is the island */const w=this.w,m=this.g.at(e,s,1,0,this.o),mx=m.x,mz=m.z,fx=Math.sin(m.h),fz=Math.cos(m.h),nx=fz*side,nz=-fx*side,y0=w.height(mx,mz),half=Math.max(e.w,3)/2;if(y0===null)return null;
    // a bridge: the tarmac reaches to where it goes down. The line runs on the footpath inside the railing
    if(w.isPaved(mx,mz)){let d=0;for(let o=Math.max(1.2,half*.6);o<half+6;o+=.35){const on=w.isPaved(mx+nx*o,mz+nz*o),O=on?o:o+.6,h=w.height(mx+nx*O,mz+nz*O);if(h!==null&&h<y0-1.6){d=o;break}if(!on)break}if(d){const free=o=>this.P.ok(mx+nx*o,mz+nz*o,y0)!==null;for(let o=d-.7;o>half*.5;o-=.1)if(free(o)){let i=o;while(o-i<1.6&&free(i-.1))i-=.1;/* the middle of the footpath */(e.deck??=new Set).add(Math.round(s/STEP)*side);return(o+i)/2}return NONE}}
    if(e.w<7){for(let o=half+.9;o>half-.75;o-=.35){const x=mx+nx*o,z=mz+nz*o;if(this.P.ok(x,z,y0)!==null&&!this.wide(x,z))return o}return NONE}
    // another road of the same direction further out on this side: this is the middle strip
    for(const b of this.big){if(b.e===e)continue;const dx=b.x-mx,dz=b.z-mz;if(dx*dx+dz*dz>1300||Math.abs(dx*fx+dz*fz)>4.5||Math.abs(b.fx*fx+b.fz*fz)<.6)continue;const l=dx*nx+dz*nz;if(l>1&&l<34)return NONE}
    for(let o=half*.6;o<26;o+=.5){if(w.isPaved(mx+nx*o,mz+nz*o)||w.isPaved(mx+nx*(o+.8),mz+nz*(o+.8)))continue;for(const a of[1,.5,1.7,2.5,.1,-.5]){const x=mx+nx*(o+a),z=mz+nz*(o+a);if(this.P.ok(x,z,y0)!==null)return o+a}return NONE}return NONE}
  // how far out the line is, s metres along; 0 = there is none here
  off(e,s,side){const a=Math.max(0,Math.min(e.len,s))/STEP,i=a|0,u=this.cell(e,i,side),v=this.cell(e,i+1,side);if(!u||!v||Math.abs(u-v)>5)return a-i<.5?u||v:v||u;if(this.deck(e,s,side))return Math.min(u,v);/* already inside the railing where it begins */return u+(v-u)*(a-i)}
  // on a bridge here? one behind the other then, between the railings
  deck(e,s,side){return!!e.deck&&(e.deck.has(Math.round(s/STEP)*side)||e.deck.has(Math.round(s/STEP+1)*side)||e.deck.has(Math.round(s/STEP-1)*side))}
  // the longest stretch of tarmac on a straight way, or -1 when something solid stands in it
  run(ax,az,bx,bz,y){const w=this.w,L=Math.hypot(bx-ax,bz-az),n=Math.max(1,Math.ceil(L/.75)),q=this.q??={x:0,z:0};let r=0,m=0;for(let i=0;i<=n;i++){const x=ax+(bx-ax)*i/n,z=az+(bz-az)*i/n;if(w.isPaved(x,z)){r+=L/n;if(r>m)m=r}else r=0;if(i&&i<n&&i%2===0){if(w.inside(x,y+.8,z))return-1;if(L>9){q.x=x;q.z=z;w.collide(q,.2,y+.5);if(Math.hypot(q.x-x,q.z-z)>.25&&!this.moving(x,z))return-1}}}return m}
  moving(x,z){for(const o of this.w.movers)if(Math.abs(o.x-x)<7&&Math.abs(o.z-z)<7)return true;return false}
  // the first good place on edge e, going away from node n
  first(e,n,side){const d=e.a===n?1:-1,N=Math.floor(e.len/STEP)+1,m=e.w<7?7:8;for(let j=0;j<Math.min(N,m);j++){const i=d>0?j:N-1-j,v=this.cell(e,i,side);if(v){const s=Math.min(e.len,i*STEP),p=this.g.at(e,s,1,v*side,this.o);return{e,s,side,dir:d,x:p.x,z:p.z}}}return null}
  // from the end of one line to the start of another
  next(p,crossers){const g=this.g,n0=g.nodes[p.dir>0?p.e.b:p.e.a],hx=Math.sin(p.h),hz=Math.cos(p.h),E=[];for(const e of n0.e){if(e.main&&e!==p.e)E.push([e,n0.id]);if(e.len<26)for(const f of g.nodes[e.a===n0.id?e.b:e.a].e)if(f.main&&f!==e&&f!==p.e&&E.length<9)E.push([f,e.a===n0.id?e.b:e.a])}
    let T=0,b=null;for(const[e,n]of E)for(const side of[1,-1]){const c=this.first(e,n,side);if(!c)continue;const D=Math.hypot(c.x-p.x,c.z-p.z);if(D>48||D<.3)continue;const r=this.run(p.x,p.z,c.x,c.z,p.gy);const u=p.goal?likes(p.goal,g,p,c):1,ok=u>1;/* on the way to school also over the wide road, or a group on the wrong side turns round at the junction */if(r<0||r>8&&!ok&&(crossers>1||p.kid))continue;const a=((c.x-p.x)*hx+(c.z-p.z)*hz)/D;let k=(1.25+a)/(1+D/10)*(r>8&&!ok?.16:1)*(e.w>=7?1.5:1)*u;T+=k;if(Math.random()*T<k){b=c;c.run=r}}return b}
  // the nearest good place from anywhere
  home(p){let bd=900,b=null;for(const s of this.P.near){const d=(s.x-p.x)**2+(s.z-p.z)**2;if(d>900)continue;for(const side of[1,-1]){const v=this.off(s.e,s.s,side);if(!v)continue;const q=this.g.at(s.e,s.s,1,v*side,this.o),k=(q.x-p.x)**2+(q.z-p.z)**2;if(k<bd){bd=k;b={e:s.e,s:s.s,side,dir:Math.random()<.5?1:-1,x:q.x,z:q.z}}}}if(b)b.run=0;return b}
}
