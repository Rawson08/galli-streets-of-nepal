// Two or three children on bicycles in a quiet lane, there and back again. Small bicycles, drawn with the traffic (like rivals.js); another lane and other children each time.
import {Vehicle} from './traffic.js';
import {Rivals} from './rivals.js';
import {NOW} from './looks.js';
const rnd=(a,b)=>a+Math.random()*(b-a),wrap=a=>a-6.283185*Math.round(a/6.283185),PAINT=[[.45,.02,.03],[.02,.12,.4],[.03,.3,.12],[.5,.22,.02],[.35,.05,.3],[.05,.05,.06]];
export class KidBikes{
  constructor(G){this.G=G;this.list=[];this.t=1;this.o={};this.q={}}
  // a lane fit for playing: narrow, no through traffic, long enough, not steep, and out of sight when they begin
  begin(first){const G=this.G,C=G.crowd,N=C.near;if(!N.length)return;for(let i=0;i<10;i++){const n=N[Math.random()*N.length|0],e=n.e;if(e.w>5.5||e.len<38||!/residential|service|living|unclass/.test(e.c)||e===this.last)continue;const L=Math.min(e.len-5,90),a=rnd(2.5,e.len-L-2.5),r=Math.min(.8,e.w/2-1);if(r<.45)continue;
      let ok=true,y0=null;for(let k=0;k<=8&&ok;k++){const p=G.graph.at(e,a+L*k/8,1,0,this.q),y=G.world.height(p.x,p.z);if(y===null||y0!==null&&Math.abs(y-y0)>L/8*.1||!first&&!C.hidden(p.x,y,p.z))ok=false;y0=y}if(!ok)continue;
      this.e=this.last=e;this.a=a;this.L=L;this.r=r;this.left=rnd(70,160);const m=2+(Math.random()<.4?1:0),d=Math.random()*(2*L);
      for(let j=0;j<m;j++){const v=new Vehicle('bike');v.who=Math.random()<.6?'boy':'girl';v.riders=1;v.size=.85;v.fade=1;v.lane2=j%2?-.22:.2;const c=PAINT[Math.random()*PAINT.length|0];v.pr=c[0];v.pg=c[1];v.pb=c[2];v.d=d-j*2.1;v.top=rnd(2.2,2.7);v.v=2;v.y=v.yf=v.yr=null;v.yaw=0;v.box={x:0,y:0,z:0,c:1,n:0,hx:.75,hz:.28,v:0,life:1};this.place(v,1);this.list.push(v);G.world.movers.add(v.box)}return}}
  drop(){for(const v of this.list)this.G.world.movers.delete(v.box);this.list.length=0;this.t=rnd(6,20)}
  // two straight legs joined by half circles, d metres along the round
  place(v,dt){const g=this.G.graph,L=this.L,r=this.r+v.lane2*.5,A=Math.PI*r,T=2*L+2*A;let d=v.d%T;if(d<0)d+=T;const o=this.o;let h,x,z;v.bend=false;
    if(d<L){v.leg=1;v.left=L-d;g.at(this.e,this.a+d,1,r+(v.sh||0),o);x=o.x;z=o.z;h=o.h}else if(d<L+A||d>=2*L+A){const far=d<L+A,f=(d-(far?L:2*L+A))/r;g.at(this.e,this.a+(far?L:0),1,0,o);const H=o.h+(far?0:Math.PI),s=Math.sin(H),c=Math.cos(H);x=o.x+(s*Math.sin(f)+c*Math.cos(f))*r;z=o.z+(c*Math.sin(f)-s*Math.cos(f))*r;h=H-f;v.bend=true;v.leg=0}
    else{v.leg=-1;v.left=2*L+A-d;g.at(this.e,this.a+L-(d-L-A),1,-r-(v.sh||0),o);x=o.x;z=o.z;h=o.h+Math.PI}
    if(v.ss)h+=Math.max(-.5,Math.min(.5,Math.atan2(v.ss,Math.max(1,v.v))))*v.leg;const dh=dt===1?wrap(h-v.h):wrap(h-v.h)*Math.min(1,dt*7);v.h=wrap(v.h+dh);v.yaw=dt===1?0:v.yaw+(dh/dt-v.yaw)*Math.min(1,dt*6);v.x=x;v.z=z;v.fx=Math.sin(v.h);v.fz=Math.cos(v.h);const b=v.box;b.x=x;b.z=z;b.y=v.y??0;b.c=v.fx;b.n=-v.fz;b.v=v.v}
  // a car, a bus or a motorcycle that comes along the lane, from ahead or behind (the player's as well): the children go to the edge and wait there until it is past
  coming(v){const G=this.G,L=this.list;if(G.player.riding&&this.nears(G.player.pos,G.player.h,Math.abs(G.player.v||0),L))return true;for(const w of G.traffic?.list||[])if(w.type!=='bike'&&Math.abs(w.x-v.x)<60&&this.nears(w,w.h,w.v,L))return true;return false}
  nears(w,h,s,L){const fx=Math.sin(h),fz=Math.cos(h);for(const v of L){const dx=v.x-w.x,dz=v.z-w.z,d=dx*dx+dz*dz;if(d>2500)continue;const a=dx*fx+dz*fz,l=Math.abs(dx*fz-dz*fx);if(s>.6&&a>-3.5&&a<14+s*4&&l<3.2+a*.12||d<36&&s>.15&&a>-3.5)return true}return false}
  // how far a child can go to the side here: the edge of the lane, a little more if there is room
  room(v){const e=this.e,g=this.G.graph,W=this.G.world,sd=v.leg;const p=g.at(e,this.at(v),1,0,this.q),x0=p.x,z0=p.z,h=p.h,y=W.height(x0,z0);for(let o=e.w/2+.45;o>this.r+.1;o-=.15){const x=x0+Math.cos(h)*o*sd,z=z0-Math.sin(h)*o*sd,Y=W.height(x,z);if(Y===null||y!==null&&Math.abs(Y-y)>.25||W.inside(x,Y+1,z))continue;const t=this.t2??={x:0,z:0};t.x=x;t.z=z;W.collide(t,.42,Y+.5);if(Math.hypot(t.x-x,t.z-z)<.05||this.own(t.x-x,t.z-z,x,z))return o-this.r-v.lane2*.5}return 0}
  own(a,b,x,z){for(const v of this.list)if(Math.hypot(v.x-x,v.z-z)<1.4)return true;return false}
  at(v){const L=this.L,A=Math.PI*(this.r+v.lane2*.5),T=2*L+2*A,d=((v.d%T)+T)%T;return d<L?this.a+d:this.a+L-(d-L-A)}
  // is somebody or something right ahead?
  ahead(v){const G=this.G,see=(x,z,r)=>{const dx=x-v.x,dz=z-v.z,a=dx*v.fx+dz*v.fz;return a>.2&&a<2.6+r&&Math.abs(dx*v.fz-dz*v.fx)<.45+r*.6},p=G.player.pos;if(see(p.x,p.z,.6))return true;for(const w of G.traffic?.list||[])if(Math.abs(w.x-v.x)<9&&see(w.x,w.z,w.hl||1))return true;for(const w of G.crowd.list)if(Math.abs(w.x-v.x)<4&&see(w.x,w.z,.1))return true;return false}
  tick(dt){const G=this.G,L=this.list,f=G.camera?.focus||G.player.pos;this.t-=dt;if(!L.length){if(this.t<0){this.t=4;const h=NOW(G);if(h>6.5&&h<18.2&&G.crowd.density>0)this.begin(!G.crowd.seeded||!G.started)}return}
    this.left-=dt;if(this.t<0){this.t=.7;let far=true,seen=false;for(const v of L){const d=Math.hypot(v.x-f.x,v.z-f.z);if(d<G.crowd.R*1.15)far=false;if(!G.crowd.hidden(v.x,v.y??0,v.z))seen=true}if(far||this.left<0&&!seen){this.drop();return}}
    if((this.look=(this.look||0)-dt)<0){this.look=.12;let c=false;for(const v of L)if(this.coming(v)){c=true;break}if(c){this.aside=1.2;for(const v of L)if(v.leg&&v.want===undefined)v.want=Math.max(0,this.room(v))}}
    this.aside=(this.aside||0)-dt;const wait=this.aside>0;if(!wait)for(const v of L)v.want=undefined;
    for(let i=0;i<L.length;i++){const v=L[i];if((v.think-=1)<0||v.think===undefined||v.think!==v.think){v.think=8;v.stopped=this.ahead(v)}let to=v.stopped?0:v.bend?1.5:v.top;if(i){const w=L[i-1],gap=w.d-v.d;to=Math.min(to,Math.max(0,w.v+(gap-2.3)*.9))}else if(L[L.length-1].d<v.d-6)to=Math.min(to,1.3);/* one behind the other, the first waits for the rest */{/* to the side, stop there; back again when the lane is free. Nobody begins to turn round meanwhile */const g=v.leg?v.want??0:0,s=v.sh||0,dd=g-s;v.ss=0;if(v.leg){if(Math.abs(dd)>.01){const k=Math.sign(dd)*Math.min(Math.abs(dd)/dt,wait?1.25:.6);v.sh=s+k*dt;v.ss=k}if(wait)to=dd>.12&&v.left>1.2?Math.min(to,1.5):0;else if(v.sh>.03&&v.left<1.5)to=0;if(!v.v&&v.ss)this.place(v,dt)}else v.sh=0;if(wait&&!v.leg&&!v.stopped)to=Math.max(to,2.4)}v.acc=Math.max(wait?-6:-4,Math.min(1.2,(to-v.v)*2));v.v=Math.max(0,v.v+v.acc*dt);v.spin+=v.v*dt;v.d+=v.v*dt;if(v.v>.02)this.place(v,dt)}}
  draw(D,dt){Rivals.prototype.show.call(this,D,dt)}
}
