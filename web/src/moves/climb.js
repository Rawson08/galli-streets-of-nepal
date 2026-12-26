// Climbing: over low walls, up on ledges, hanging and going along them, up pipes and ladders, and down again. One state at a time, 60 times a second.
import {HIP,BODY,SPINE,HEAD,HAND,ELB,FING,PALM,GRIP,CLAV,FOOT,KNEE,FP,FY,TOE,CHEST} from './puppet.js';
import {move,play,mirror} from './keys.js';
import {K} from './act.js';
const clamp=(x,a,b)=>x<a?a:x>b?b:x,ease=k=>k<=0?0:k>=1?1:k*k*(3-2*k),wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt)),mix=(a,b,k)=>a+(b-a)*k;
// how he hangs: feet below the edge, body before it
export const HY=1.96,HZ=.3;
const VAULT=move([[0,{hip:[0,-.12,-.55],body:[.35,0,0],sp:[.1,0,0],head:[.05,0,0],hL:[.24,.05,-.02],hR:[-.38,.18,-.2],eL:[.8,.3,-.6],eR:[-.8,-.4,-.6],fL:[-.2,0,1],paL:[0,-1,0],g:.2,gR:.4,aL:[.1,-.72,-.8],aR:[-.1,-.45,-.35],k:[.1,.2,1],fpL:.8,fpR:0,toe:0}],
  [.42,{hip:[-.12,.42,.02],body:[.42,-.1,.42],sp:[.15,0,-.2],head:[.05,0,-.15],hL:[.26,.05,.04],eL:[.9,-.2,-.5],hR:[-.62,.62,.12],eR:[-.8,-.3,-.5],aL:[-.12,.2,-.32],aR:[-.42,.28,.38],kL:[-.3,.5,1],kR:[-.5,.6,.8],fpL:.7,fpR:.1}],
  [.72,{hip:[-.04,.28,.6],body:[.18,0,.12],sp:[.1,0,0],head:[.1,0,0],hL:[.3,.32,.3],fL:[0,-.5,.8],hR:[-.44,.42,.62],aL:[.02,-.12,.42],aR:[-.16,-.38,.86],kL:[.1,.4,1],kR:[-.1,.2,1],fpL:.6,fpR:-.15}],
  [1,{hip:[0,-.08,1.1],body:[.16,0,0],sp:[.12,0,0],h:[.3,-.02,1.2],e:[.6,-.4,-.7],f:[0,-.7,.7],pa:[-1,0,0],aL:[.1,-.72,.86],aR:[-.1,-.86,1.2],k:[.1,0,1],fpL:.6,fpR:0,toe:1}]]);
export class Climb{
  constructor(M){this.M=M;this.G=M.G;this.H=M.holds;this.s=null;this.cool=0;this.push=0;this.label='Jump';this.lt=0;this.t=0}
  get P(){return this.M.pl}
  go(s,cut=.16){this.s=s;this.t=0;this.M.busy=true;this.M.cut(cut)}
  stop(cool=.3){this.s=null;this.M.busy=false;this.cool=cool;const P=this.P;P.airT=1;P.alt=P.alt||0;P.lastG=P.pos.y}
  // where the thumb points in the world, and how much
  aim(c){const m=Math.min(1,Math.hypot(c.x,c.y)),a=c.cam+Math.atan2(-c.x,c.y);return{m,a,x:Math.sin(a),z:Math.cos(a)}}
  emit(n,e,force,surface='ledge'){this.G.emit(n,{x:e.x,y:e.y,z:e.z,surface,force})}
  // ---- start of something. true = he is taken over
  begin(dt,c){const P=this.P,p=P.pos;this.cool-=dt;if(!P.air||c.jump&&!P.wasJump&&this.cool<=0)this.left=null;if(P.stun>0||P.tumble>0||P.swim>.5||P.carry_||this.cool>0)return false;const j=c.jump&&!P.wasJump,A=this.aim(c),v=Math.hypot(P.vx,P.vz),dx=A.m>.25?A.x:Math.sin(P.h),dz=A.m>.25?A.z:Math.cos(P.h);if(j)this.jt=.16;else this.jt=(this.jt||0)-dt;
    if(!P.air){const g=P.lastG??p.y;if(this.jt>0){const pi=this.H.pipe(p.x,p.z,dx,dz,p.y);if(pi)return this.onPipe(pi,c);this.gap=null;if(this.atEdge(A,v)&&this.over(A)){P.wasJump=c.jump;this.jt=0;return true}if(this.gap){P.wasJump=c.jump;this.jt=0;this.L=this.gap;this.from={x:p.x,y:p.y,z:p.z,h:P.h};this.T=.42+this.L.d*.085+Math.max(0,p.y-this.L.y)*.05;this.go('fly',.14);return true}
        if(this.bonnet(dx,dz,v)){P.wasJump=c.jump;this.jt=0;return true}
        const bus=this.M.ride.near(p.x,p.z);if(bus){P.wasJump=c.jump;this.jt=0;this.M.ride.board(bus);this.T=.95;this.k0=0;this.go('board');return true}
        const low=this.H.find(p.x,p.z,dx,dz,p.y+.5,p.y+1.62,1.15);if(low&&!this.steps(low)){P.wasJump=c.jump;this.jt=0;return this.overLow(low,v)}
        const e=this.H.find(p.x,p.z,dx,dz,p.y+1.62,p.y+3.6,1.15);if(e){P.wasJump=c.jump;this.jt=0;return this.leap(e)}}
      // a low wall in the way: at a run he takes it, at a walk he climbs up when he keeps pushing
      if(A.m>.55){const run=v>3.4;let e=(run||v<1.2)&&(this.ft=(this.ft||0)-dt)<0?this.H.find(p.x,p.z,dx,dz,p.y+.5,p.y+1.45,run?.55+v*.12:.55,.7):null;if(e&&this.steps(e))e=null;if((run||v<1.2)&&this.ft<0)this.ft=run?.03:.08;if(e&&run)return this.overLow(e,v);if(run&&this.ft===.03&&this.bonnet(dx,dz,v))return true;if(e)this.push+=.08;else if(this.ft===.08)this.push=0;if(this.push>.3){this.push=0;return this.overLow(e||this.H.find(p.x,p.z,dx,dz,p.y+.5,p.y+1.45,.6,.7),0)}}else this.push=0;
      return false}
    // in the air: hands close on an edge he moves or points at
    if(P.vy<0){const b=this.M.ride.over(p.x,p.z,p.y);if(b){this.M.ride.land(b);this.go('ride',.25);this.emit('land',p,.5,'metal');return true}}
    // a drainpipe in front of him: he takes hold of it on the way up or down, but not of the one he just leapt from
    if(P.vy>-11){const f=A.m>.25||v<1,pi=this.H.pipe(p.x,p.z,f?dx:P.vx/v,f?dz:P.vz/v,p.y,A.m>.25||v>1?1.02:.8);if(pi&&pi!==this.left)return this.onPipe(pi,c)}
    if(P.vy<2.6){const d=A.m>.25?[A.x,A.z]:v>1.5?[P.vx/v,P.vz/v]:null;if(!d)return false;const e=this.H.find(p.x,p.z,d[0],d[1],p.y+.7,p.y+2.42,.72);if(e)return this.catch_(e)}return false}
  // stairs on the way to that edge: he simply walks up
  steps(e){const P=this.P,p=P.pos,r=P.onRoof,dx=e.x-p.x,dz=e.z-p.z,l=Math.hypot(dx,dz)||1;let n=false;for(let d=0;d<l-.04&&!n;d+=.1){const g=P.support(p.x+dx/l*d,p.z+dz/l*d,e.y-.04,P.near.world)-p.y;n=g>.08&&g<.45}P.onRoof=r;return n}
  atEdge(A,v){const P=this.P;this.gap=null;if(v>1.6||A.m<.3||!(P.roof||P.pos.y-(this.G.world.height(P.pos.x,P.pos.z)??0)>1))return false;const r=P.onRoof,g=P.support(P.pos.x+A.x*.75,P.pos.z+A.z*.75,P.pos.y+.55,P.near.world);P.onRoof=r;if(g>=P.pos.y-1.9)return false;this.gap=this.across(A);return !this.gap}
  // another roof he can jump to that way: how far, or 0
  across(A){const P=this.P,p=P.pos,r=P.onRoof,W=P.near.world,at=d=>P.support(p.x+A.x*d,p.z+A.z*d,p.y+1,W);const f=this.H.find(p.x+A.x*.95,p.z+A.z*.95,-A.x,-A.z,p.y+.3,p.y+1.2,1.4),R=f?.thin?f:null,s=R||p;/* over a railing he steps up on it first */let d=.6,hit=null;for(;d<5.2&&!hit;d+=.3){const g=at(d);if(g<p.y-3.3||g>p.y-1&&d<1&&g<p.y+.3||g<p.y-1.5&&g-(W.height(p.x+A.x*d,p.z+A.z*d)??-99)<1.6/* the street is no place to leap to: that is what hanging is for */)continue;const e=d+.55,q=at(e);if(Math.abs(q-g)>.4)continue;const L={x:p.x+A.x*e,y:q,z:p.z+A.z*e,d:e,h:A.a,r:R};let free=!W.inside(L.x,q+1.2,L.z)&&!this.H.block(L.x,L.z,q+.5,.25);for(let k=.15;free&&k<1;k+=.14){const x=mix(s.x,L.x,k),z=mix(s.z,L.z,k),y=this.arc(s.y,q,k);if(W.inside(x,y+.35,z)&&P.support(x,z,y+4,W)>y+.2)free=false}if(free)hit=L}P.onRoof=r;return hit}
  arc(a,b,k){return mix(a,b,k)+4*k*(1-k)*(1.05+Math.max(0,a-b)*.18)}
  // a leap the game has chosen arrives: he flies along a planned curve
  fly_(dt,c,j,p,P){const F=this.from,L=this.L,y=p.y,r=L.r;if(r){const k=clamp(this.t/.3,0,1);p.x=mix(F.x,r.x,ease(k));p.z=mix(F.z,r.z,ease(k));p.y=mix(F.y,r.y+.02,Math.sin(k*Math.PI/2));this.turn(L.h,k*2);if(k>=1){L.r=null;this.from={x:p.x,y:p.y,z:p.z,h:P.h};this.t=0;this.emit('step',p,.6,'ledge')}return}const k=clamp(this.t/this.T,0,1);p.x=mix(F.x,L.x,k);p.z=mix(F.z,L.z,k);p.y=this.arc(F.y,L.y,k);this.turn(L.h,k*4);P.vy=(p.y-y)/dt;if(k>=1){const v=clamp(L.d/this.T,2,5);p.y=L.y;this.stop(.1);P.air=true;P.vx=Math.sin(L.h)*v;P.vz=Math.cos(L.h)*v;P.vy=-(2.5+Math.max(0,F.y-L.y)*1.2);P.touch(L.y,true)}}
  // from the top down to hanging: the edge behind his feet, seen from outside
  over(A){const P=this.P,p=P.pos,e=this.H.find(p.x+A.x*.95,p.z+A.z*.95,-A.x,-A.z,p.y-.3,p.y+1.1,1.4);if(!e)return false;const W=P.near.world,r=P.onRoof,g=P.support(e.x-e.nx*HZ,e.z-e.nz*HZ,e.y-.6,W);P.onRoof=r;if(e.y-g<2)return false;this.e=e;this.from={x:p.x,y:p.y,z:p.z,h:P.h};this.T=.72;this.go('down');this.emit('grab',e,.3);return true}
  overLow(e,v){if(!e)return false;const P=this.P,p=P.pos,W=P.near.world,up=e.y-p.y;this.e=e;this.from={x:p.x,y:p.y,z:p.z,h:P.h};if(v>2.6&&up<1.3){const x=e.x+e.nx*1.12,z=e.z+e.nz*1.12,r=P.onRoof,g=P.support(x,z,p.y+.55,W),c={x,z};P.onRoof=r;if(g>p.y-1.6&&g<p.y+.4&&!W.inside(x,g+.8,z)&&!W.collide(c,.25,g+.5)){this.to={x,y:g,z};this.sp=v;this.T=clamp(1.5/v,.3,.46);this.go('vault',.1);this.emit('grab',e,.5);return true}}
    if(!e.stand)return false;return this.pull(e,up<1?.42:.36,up<1?.5:.6)}
  pull(e,from=0,T=.95){this.e=e;const P=this.P,p=P.pos;this.from={x:p.x,y:p.y,z:p.z,h:P.h};this.k0=from;this.T=T;const n=e.thin?.62:.42;this.to={x:e.x+e.nx*n,y:e.floor,z:e.z+e.nz*n};if(P.near.world.inside(this.to.x,e.floor+1.2,this.to.z))return false;this.go('up');this.emit('grab',e,.5);return true}
  leap(e){const P=this.P,p=P.pos,up=e.y-p.y;this.e=e;this.from={x:p.x,y:p.y,z:p.z,h:P.h};this.T=up>2.7?.55:.34;this.kick=up>2.7;this.go('leap',.12);return true}
  catch_(e){const P=this.P,p=P.pos,r=P.onRoof,g=P.support(e.x-e.nx*HZ,e.z-e.nz*HZ,p.y+.4,P.near.world);P.onRoof=r;this.emit('grab',e,clamp(-P.vy/8,.3,1));if(e.y-p.y<1.5||e.y-g<HY+.1)return e.stand?this.pull(e,.2,.72):false;this.e=e;this.from={x:p.x,y:p.y,z:p.z,h:P.h};this.T=.16;this.sw=clamp(-P.vy/9,0,.5);this.go('leap',.1);return true}
  onPipe(p,c){const P=this.P;this.knows(1);P.wasJump=c.jump;this.jt=0;this.p=p;this.y=P.pos.y+.05;this.from={x:P.pos.x,y:P.pos.y,z:P.pos.z,h:P.h};this.go('pipe',.2);this.ph=0;this.ev=1;this.emit('grab',{x:p.x,y:P.pos.y+1.6,z:p.z},.4,p.ladder?'ladder':'pipe');return true}
  hang(e){if(this.s!=='hop')this.keep=null;this.e=e;this.go('hang',.12);this.ph=0;this.swing=this.sw||0;this.sw=0;this.rest=.12;this.w=0}
  // ---- every step
  tick(dt,c){const P=this.P,p=P.pos,j=c.jump&&!P.wasJump;P.wasJump=c.jump;this.t+=dt;if(this.t>dt*1.5&&(p.x-this.lx)**2+(p.z-this.lz)**2>4){this.stop(0);return}P.vx=P.vz=P.vy=P.v=0;P.air=false;P.alt=0;const f=this[this.s+'_'];f.call(this,dt,c,j,p,P);this.lx=p.x;this.lz=p.z;if(this.s)P.lastG=p.y}
  at(e){return[e.x-e.nx*HZ,e.y-HY,e.z-e.nz*HZ]}
  turn(h,k){const P=this.P;P.h=this.from.h+wrap(h-this.from.h)*ease(k)}
  leap_(dt,c,j,p,P){const e=this.e,F=this.from,k=clamp(this.t/this.T,0,1),[x,y,z]=this.at(e),q=ease(k);p.x=mix(F.x,x,q);p.z=mix(F.z,z,q);p.y=mix(F.y,y,Math.sin(k*Math.PI/2));this.turn(e.h,k*2);if(k>=1){if(!(e.stand&&e.y-this.floorBelow(e)<HY+.05&&this.pull(e,.12,.8)))this.hang(e);this.emit('grab',e,.5)}}
  floorBelow(e){const P=this.P,r=P.onRoof,g=P.support(e.x-e.nx*HZ,e.z-e.nz*HZ,e.y-.8,P.near.world);P.onRoof=r;return g}
  vault_(dt,c,j,p,P){const F=this.from,T=this.to,k=clamp(this.t/this.T,0,1);p.x=mix(F.x,T.x,k);p.z=mix(F.z,T.z,k);p.y=mix(F.y,T.y,k)+0;this.turn(this.e.h,k*2.5);if(k>=1){this.stop(.12);P.air=false;P.airT=0;P.vx=Math.sin(P.h)*this.sp;P.vz=Math.cos(P.h)*this.sp;P.v=this.sp;P.roof=false;this.emit('step',{x:p.x,y:p.y,z:p.z},.7,'tar')}}
  up_(dt,c,j,p,P){const F=this.from,T=this.to,e=this.e,k=clamp(this.t/this.T,0,1),s=ease((k-.12)/.88);p.x=mix(F.x,T.x,s);p.z=mix(F.z,T.z,s);p.y=e.thin?mix(mix(F.y,e.y,ease(k/.7)),T.y,ease((k-.72)/.28)):mix(F.y,T.y,ease(k/.72));this.turn(e.h,k*3);if(k>=1){this.stop(.1);p.y=P.support(p.x,p.z,p.y+.3,P.near.world);P.roof=P.onRoof;P.lastG=p.y;P.air=false;P.airT=0;if(c.y>.7||Math.hypot(c.x,c.y)>.7){P.vx=Math.sin(P.h)*2.4;P.vz=Math.cos(P.h)*2.4}this.G.emit('climbed',{y:p.y,e})}}
  down_(dt,c,j,p,P){const F=this.from,e=this.e,k=clamp(this.t/this.T,0,1),[x,y,z]=this.at(e),s=ease(k/.7);p.x=mix(F.x,x,s);p.z=mix(F.z,z,s);p.y=e.thin?mix(mix(F.y,e.y,ease(k/.35)),y,ease((k-.35)/.65)):mix(F.y,y,ease((k-.2)/.8));this.turn(e.h,k*1.6);if(k>=1)this.hang(e)}
  hop_(dt,c,j,p,P){this.leap_(dt,c,j,p,P)}
  // up the side of a bus, which may be moving, and riding on it
  board_(dt,c,j,p,P){const R=this.M.ride,v=R.v,k=clamp(this.t/this.T,0,1);if(!v||v.gone){this.e=null;this.letGo();return}const e=this.e=R.edge(v,R.side,R.al),w=v.spec.wid/2,s=ease((k-.12)/.88),y=ease(k/.72);this.to={y:e.y};R.put(mix(R.lx,R.side*(w-.48),s),mix(R.ly,v.spec.hgt,y),mix(R.lz,R.al,s));this.from??={h:P.h};if(this.t<=dt*1.5)this.from.h=P.h;this.turn(e.h,k*3);if(k>=1){R.lx=R.side*(w-.48);R.lz=R.al;this.go('ride',.3)}}
  ride_(dt,c,j,p,P){const R=this.M.ride,v=R.v;P.aboard=v;if(!v||v.gone){P.aboard=null;this.e=null;this.letGo();return}const w=Math.max(0,v.spec.wid/2-.5),s=1-Math.exp(-2.5*dt);R.lx+=(clamp(R.lx,-w,w)-R.lx)*s;R.put(R.lx,v.spec.hgt,R.lz);P.h=wrap(P.h+wrap(v.h-P.h)*Math.min(1,4*dt));if(j&&this.t>.3){const A=this.aim(c),b=A.m>.3?A.a:v.h+Math.PI/2;P.aboard=null;R.v=null;this.stop(.5);const la=Math.sin(b-v.h),need=v.spec.wid/2+.75-Math.sign(la)*R.lx,u=Math.abs(la)>.5?clamp(need/.5/Math.abs(la),3.4,6):3.4;/* clear of the side he points at */P.vx=Math.sin(v.h)*v.v+Math.sin(b)*u;P.vz=Math.cos(v.h)*v.v+Math.cos(b)*u;P.vy=3.2;P.air=true;P.h=b}}
  above(e){return this.H.find(e.x-e.nx*.3,e.z-e.nz*.3,e.nx,e.nz,e.y+.35,e.y+3.05,1.35,.8)}
  hang_(dt,c,j,p,P){let e=this.e;const A=this.aim(c);let into=A.x*e.nx+A.z*e.nz,side=A.x*e.nz-A.z*e.nx;this.rest-=dt;
    // round a corner the thumb still points the old way: he goes on the same way until it moves
    if(this.keep){if(A.m<.3||Math.abs(wrap(Math.atan2(c.x,c.y)-this.keep.a))>.45)this.keep=null;else{into=0;side=this.keep.d*A.m}}this.swing*=Math.exp(-3*dt);let w=0;
    if(this.rest<0){if((j||A.m>.45&&into>.6)){if(e.stand&&this.pull(e,0,.95))return;if((this.nt=(this.nt||0)-dt)<0||j){this.nt=.25;const u=this.above(e);if(u){this.from={x:p.x,y:p.y,z:p.z,h:P.h};this.e=u;this.T=u.y-e.y>1.4?.6:.42;this.kick=true;this.go('hop',.14);return}}if(j){this.kickOff(3.2,3.6);return}}
      if(A.m>.5&&into<-.62){this.letGo();return}
      // stick to the side: hand over hand, round corners too. side>0 is his left
      if(A.m>.3&&Math.abs(side)>.5){const d=Math.sign(side)*.95*A.m*dt,q=e.b||1,sd=((e.bx-e.ax)*e.nz-(e.bz-e.az)*e.nx)>0?1:-1,n=this.H.along(e,d*sd);if(n&&Math.abs(n.y-e.y)<.95&&n.y-this.floorBelow(n)>HY){if(n.corner){this.keep={a:Math.atan2(c.x,c.y),d:Math.sign(side)};this.from={x:p.x,y:p.y,z:p.z,h:P.h};this.e=n;this.T=.42;this.kick=false;this.go('hop',.3);return}if(Math.abs(n.y-e.y)>.05){this.from={x:p.x,y:p.y,z:p.z,h:P.h};this.e=n;this.T=.3;this.kick=false;this.go('hop',.2);return}this.e=e=n;w=Math.sign(side);const o=this.ph;this.ph+=Math.abs(d)/.52;if((this.ph*2|0)!==(o*2|0))this.emit('grab',e,.15)}}}
    this.w=damp(this.w,w,10,dt);const[x,y,z]=this.at(e);p.x=x;p.y=y;p.z=z;P.h=e.h;if(e.y-this.floorBelow(e)<HY-.1)this.letGo()}
  letGo(){this.keep=null;const P=this.P,e=this.e;this.stop(.45);P.air=true;P.vy=-.3;P.vx=-(e?.nx||0)*.5;P.vz=-(e?.nz||0)*.5;this.emit('drop',P.pos,.2)}
  kickOff(back,up){const P=this.P,e=this.e;this.stop(.4);P.h=wrap(e.h+Math.PI);P.vx=-e.nx*back;P.vz=-e.nz*back;P.vy=up;P.air=true;this.M.cut(.25);this.emit('grab',e,.6,'kick')}
  pipe_(dt,c,j,p,P){const q=this.p,A=this.aim(c),into=A.x*q.nx+A.z*q.nz,k=clamp(this.t/.22,0,1);let v=A.m>.25?clamp(Math.abs(into)>.35?into*A.m:0,-1,1)*(into<0?2.6:1.9):0;if(k<1)v=0;if(v)this.ev=v;const o=this.ph;this.y+=v*dt;this.ph+=v*dt/.72;if((this.ph*2|0)!==(o*2|0))this.emit('grab',{x:q.x,y:p.y+1.5,z:q.z},.2,q.ladder?'ladder':'pipe');const z=ease(k);p.x=mix(this.from.x,q.x-q.nx*.36,z);p.z=mix(this.from.z,q.z-q.nz*.36,z);p.y=this.y;this.turn(q.h,k);
    if(j&&k>=1){this.left=q;this.e={...q,y:p.y};this.kickOff(3.2,3);return}
    if(v<0&&this.y<=q.y0+.05){this.y=q.y0;p.y=q.y0;this.stop(.3);P.air=false;P.airT=0;return}
    const y1=(q.o?q.o.top:q.y1)-HY+(q.o&&q.o.top-q.y1>.3?0:.25);if(this.y>y1){this.y=y1;if(v>0){const e=this.H.end(q);if(e&&this.pull(e,e.thin?0:.14,e.thin?1.15:.9))return}}}
  // how often he has climbed a pipe, up to 3: after that nobody has to tell him how
  knows(add=0){if(this.kn===undefined)try{this.kn=+localStorage.galliPipe||0}catch(e){this.kn=0}if(add&&this.kn<3){this.kn++;try{localStorage.galliPipe=this.kn}catch(e){}}return this.kn>=3}
  // through his own eyes: the head leans back from the wall and looks where he is going, past the corner next to the pipe
  eye(dt){const E=this.E??={b:0,u:0,p:0,a:0},S=this.s,q=this.p;let b=0,u=0,p=0,a=0;if(S==='pipe'){const f=q.s>q.l/2?1:-1,dx=(q.bx-q.ax)*f,dz=(q.bz-q.az)*f;b=.34;p=this.ev<0?.55:-.42;a=.62*Math.sign(dx*Math.cos(q.h)-dz*Math.sin(q.h))}else if(S==='hang'||S==='hop'||S==='leap'){b=.24;p=-.3;a=.35*(this.w||0)}else if(S==='up'){b=.1;p=-.05}for(const[k,v]of[['b',b],['p',p],['a',a],['u',u]])E[k]=damp(E[k],v,6,dt);return E}
  // ---- pictures
  draw(p,dt){const P=this.P,V=P.vis,H=P.visH,s=Math.sin(H),c=Math.cos(H),T=t=>clamp((this.t-1/60+P.lag)/t,0,1),S=this.s,e=this.e,L=this.M.loco,put=(ox,oy,oz)=>{const dx=ox-V.x,dz=oz-V.z,X=dx*c-dz*s,Z=dx*s+dz*c,Y=oy-V.y;for(const o of[HIP,HAND,HAND+3,FOOT,FOOT+3]){p[o]+=X;p[o+1]+=Y;p[o+2]+=Z}};
    if(S==='pipe')return this.drawPipe(p,dt);if(S==='ride')return this.M.ride.sit(p,dt);if(S==='fly')return this.M.loco.air(p,dt);const X=this['draw_'+S];if(X)return X.call(this,p,dt);const k=T(this.T);
    if(S==='up'||S==='board'){play(K.up,this.k0+(1-this.k0)*k,p);const d=e.thin?ease((k-.72)/.28):0;put(e.x+e.nx*.2*d,e.y+(this.to.y-e.y)*d,e.z+e.nz*.2*d)}
    else if(S==='vault'){play(VAULT,k,p);const d=ease((k-.55)/.45),y=this.to.y+.96-e.y;put(e.x,e.y,e.z);for(const o of[HIP,HAND,HAND+3,FOOT,FOOT+3])p[o+1]+=(y)*d*(o===HIP||o>=FOOT?1:.6);for(const o of[FOOT,FOOT+3])p[o+1]=Math.max(p[o+1],this.to.y+.1-V.y-(1-d)*2)}
    else if(S==='down'){play(K.up,1-k*.999,p);const d=e.thin?1-ease(k/.35):0;put(e.x+e.nx*.2*d,e.y+(this.from.y-e.y)*d,e.z+e.nz*.2*d)}
    else{play(K.up,0,p);const h=S==='hang';if(!h){const b=Math.sin(Math.PI*k),r=1-ease(k/.75),hop=S==='hop';
        // on the way: legs push, hands reach ahead of him
        put(V.x+s*HZ,V.y+HY,V.z+c*HZ);p[HIP+1]+=.06*b;for(const i of[0,1]){const m=i*3;if(!hop){p[HAND+m+1]-=.75*r;p[HAND+m+2]-=.12*r}else p[HAND+m+1]+=.18*b*(i?1:.6);p[FOOT+m+1]+=(i?.55:.25)*b*(this.kick?1:.5);p[FOOT+m+2]+=.06*b}p[BODY]+=.1*b}
      else{put(e.x,e.y,e.z);const w=this.w,q=this.ph*Math.PI*2,t=(this.st=(this.st||0)+dt),br=Math.sin(t*1.8)*.012,sg=this.swing*Math.sin(this.t*6.5);p[HIP+1]+=br;p[HIP+2]+=sg*.35;p[FOOT+2]-=.0-sg*.7;p[FOOT+5]+=sg*.7;p[HIP]+=.05*Math.sin(q)*w;p[BODY+2]+=.07*Math.sin(q)*w;
        for(const i of[0,1]){const u=((this.ph+(i?.5:0))%1+1)%1,m=i*3,x=u<.5?mix(.13,-.13,u*2):mix(-.13,.13,ease((u-.5)*2));p[HAND+m]+=x*w;if(u>.5)p[HAND+m+1]+=.07*Math.sin((u-.5)*2*Math.PI)*Math.abs(w);p[FOOT+m]-=x*w*.9;if(u<.5)p[FOOT+m+1]+=.06*Math.sin(u*2*Math.PI)*Math.abs(w)}}
      L.look(p,dt,.7);p[HEAD]-=h?.1:.45}}
  drawPipe(p,dt){const P=this.P,q=this.p,z=.36-(q.ladder?.12:.085),w=q.ladder?.17:.03;p[HIP]=0;p[HIP+1]=.84;p[HIP+2]=-.15;p[BODY]=.02;p[BODY+1]=.06*Math.sin(this.ph*6.283);p[BODY+2]=.05*Math.cos(this.ph*6.283);p[SPINE]=.05;p[SPINE+1]=-p[BODY+1]*1.4;p[SPINE+2]=-p[BODY+2];
    // hands and feet stay where they hold while he goes past them, one of each side in turn
    for(const i of[0,1]){const m=i?-1:1,o=i*3,g=(ph,at,rise)=>{const u=((ph%1)+1)%1;return u<.62?[at+rise*(.5-u/.62),0]:[at+rise*(-.5+ease((u-.62)/.38)),Math.sin((u-.62)/.38*Math.PI)]},[hy,hl]=g(this.ph+(i?.5:0),1.55,.45),[fy,fl]=g(this.ph+(i?0:.5),.42,.45);p[HAND+o]=m*w;p[HAND+o+1]=hy;p[HAND+o+2]=z-.035-.07*hl;p[ELB+o]=m*.8;p[ELB+o+1]=-.8;p[ELB+o+2]=-.35;p[FING+o]=q.ladder?0:-m*.55;p[FING+o+1]=q.ladder?.3:.35;p[FING+o+2]=.8;p[PALM+o]=q.ladder?0:-m*.8;p[PALM+o+1]=q.ladder?-.8:0;p[PALM+o+2]=q.ladder?.4:.5;p[GRIP+i]=.95-.5*hl;p[CLAV+i]=.15;p[CHEST+i]=0;
      p[FOOT+o]=m*(q.ladder?.12:.1);p[FOOT+o+1]=fy;p[FOOT+o+2]=q.ladder?.1:.215-.08*fl;p[KNEE+o]=m*.2;p[KNEE+o+1]=.6;p[KNEE+o+2]=1;p[FP+i]=q.ladder?0:-1.0+.4*fl;p[FY+i]=m*.1;p[TOE+i]=0}
    this.M.loco.look(p,dt,.6);p[HEAD]-=.25}
  // what the one button would do now
  frame(dt){if((this.lt-=dt)>0)return;this.lt=.12;const G=this.G,P=this.P;if(P.mode!=='walk'||G.camera.mode==='free'){return}let t='Jump';if(this.s==='hang')t=this.e.stand||this.above(this.e)?'Climb':'Leap';else if(this.s==='pipe')t='Leap';else if(!this.s&&!P.air&&!(P.swim>.5)){const c=G.ctl,A=this.aim(c),v=Math.hypot(P.vx,P.vz),dx=A.m>.25?A.x:Math.sin(P.h),dz=A.m>.25?A.z:Math.cos(P.h);const pi=this.H.pipe(P.pos.x,P.pos.z,dx,dz,P.pos.y);if(pi&&!this.knows()&&!((this.hT||0)>performance.now())&&G.ui?.screen?.part('tips')!==false){this.hT=performance.now()+12e3;this.told=1;G.ui?.say?.((G.touch?'Tap Climb: up the ':'Space: climb the ')+(pi.ladder?'ladder':'pipe'),3)}if(pi||this.M.ride.near(P.pos.x,P.pos.z)||this.H.find(P.pos.x,P.pos.z,dx,dz,P.pos.y+.5,P.pos.y+3.6,.95))t='Climb';else if(this.atEdge(A,v))t='Drop';else if(this.gap)t='Leap'}
    if(t!==this.label){this.label=t;G.ui?.label?.('bJump',t)}if(t==='Climb'&&!this.told&&!G.jobs?.active){this.told=1;try{if(!localStorage.galliClimb){localStorage.galliClimb=1;G.ui?.say?.(G.touch?'Tap Climb. Hanging: stick up to pull up, down to let go.':'Space climbs. Hanging: W to pull up, S to let go.',5)}}catch(e){}}}
}
