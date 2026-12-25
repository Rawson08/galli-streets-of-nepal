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
    if(d<L){g.at(this.e,this.a+d,1,r,o);x=o.x;z=o.z;h=o.h}else if(d<L+A||d>=2*L+A){const far=d<L+A,f=(d-(far?L:2*L+A))/r;g.at(this.e,this.a+(far?L:0),1,0,o);const H=o.h+(far?0:Math.PI),s=Math.sin(H),c=Math.cos(H);x=o.x+(s*Math.sin(f)+c*Math.cos(f))*r;z=o.z+(c*Math.sin(f)-s*Math.cos(f))*r;h=H-f;v.bend=true}
    else{g.at(this.e,this.a+L-(d-L-A),1,-r,o);x=o.x;z=o.z;h=o.h+Math.PI}
    const dh=dt===1?wrap(h-v.h):wrap(h-v.h)*Math.min(1,dt*7);v.h=wrap(v.h+dh);v.yaw=dt===1?0:v.yaw+(dh/dt-v.yaw)*Math.min(1,dt*6);v.x=x;v.z=z;v.fx=Math.sin(v.h);v.fz=Math.cos(v.h);const b=v.box;b.x=x;b.z=z;b.y=v.y??0;b.c=v.fx;b.n=-v.fz;b.v=v.v}
  // is somebody or something right ahead?
  ahead(v){const G=this.G,see=(x,z,r)=>{const dx=x-v.x,dz=z-v.z,a=dx*v.fx+dz*v.fz;return a>.2&&a<2.6+r&&Math.abs(dx*v.fz-dz*v.fx)<.45+r*.6},p=G.player.pos;if(see(p.x,p.z,.6))return true;for(const w of G.traffic?.list||[])if(Math.abs(w.x-v.x)<9&&see(w.x,w.z,w.hl||1))return true;for(const w of G.crowd.list)if(Math.abs(w.x-v.x)<4&&see(w.x,w.z,.1))return true;return false}
  tick(dt){const G=this.G,L=this.list,f=G.camera?.focus||G.player.pos;this.t-=dt;if(!L.length){if(this.t<0){this.t=4;const h=NOW(G);if(h>6.5&&h<18.5&&G.crowd.density>0)this.begin(!G.crowd.seeded||!G.started)}return}
    this.left-=dt;if(this.t<0){this.t=.7;let far=true,seen=false;for(const v of L){const d=Math.hypot(v.x-f.x,v.z-f.z);if(d<G.crowd.R*1.15)far=false;if(!G.crowd.hidden(v.x,v.y??0,v.z))seen=true}if(far||this.left<0&&!seen){this.drop();return}}
    for(let i=0;i<L.length;i++){const v=L[i];if((v.think-=1)<0||v.think===undefined||v.think!==v.think){v.think=8;v.stopped=this.ahead(v)}let to=v.stopped?0:v.bend?1.5:v.top;if(i){const w=L[i-1],gap=w.d-v.d;to=Math.min(to,Math.max(0,w.v+(gap-2.3)*.9))}else if(L[L.length-1].d<v.d-6)to=Math.min(to,1.3);/* one behind the other, the first waits for the rest */v.acc=Math.max(-4,Math.min(1.2,(to-v.v)*2));v.v=Math.max(0,v.v+v.acc*dt);v.spin+=v.v*dt;v.d+=v.v*dt;if(v.v>.02)this.place(v,dt)}}
  draw(D,dt){Rivals.prototype.show.call(this,D,dt)}
}
