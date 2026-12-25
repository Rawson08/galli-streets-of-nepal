// Moves over an edge, written down in the edge's own frame: y = 0 is the top, z = 0 the edge, +z is away from the drop. The hands therefore stay on the edge while the body travels.
import {HIP,HAND,FOOT} from './puppet.js';
import {move,play} from './keys.js';
const clamp=(x,a,b)=>x<a?a:x>b?b:x,ease=k=>k<=0?0:k>=1?1:k*k*(3-2*k),TOP={f:[0,.02,1],pa:[0,-1,0]};
export const K={
  // from hanging (or from any lower start inside it) up on the top
  up:move([[0,{hip:[0,-1.13,-.27],body:[.05,0,0],sp:[-.08,0,0],head:[-.35,0,0],h:[.21,.035,-.03],e:[.7,-.8,-.5],...TOP,g:.25,cl:.35,a:[.12,-1.86,-.2],k:[.35,.2,1],fp:-.45,fy:.2,toe:0}],
    [.24,{hip:[0,-.74,-.3],body:[.16,0,0],sp:[.02,0,0],head:[-.2,0,0],e:[.9,-.6,-.6],cl:.15,aL:[.13,-1.18,-.2],aR:[-.12,-1.5,-.2],fpL:-.5,fpR:.3}],
    [.44,{hip:[0,-.3,-.27],body:[.5,0,0],sp:[.22,0,0],head:[.1,0,0],h:[.23,.05,-.0],e:[.8,.5,-.8],cl:0,aL:[.14,-.86,-.22],aR:[-.12,-1.06,-.3],fpL:.2,fpR:.8}],
    [.62,{hip:[.02,.06,-.12],body:[.72,0,.08],sp:[.25,0,0],head:[.15,0,0],e:[.8,.3,-.9],aL:[.17,.11,.12],aR:[-.1,-.62,-.32],kL:[.7,.5,1],kR:[-.2,-.3,1],fpL:.1,fpR:1}],
    [.8,{hip:[.02,.5,.18],body:[.55,0,.02],sp:[.2,0,0],head:[.1,0,0],h:[.27,.36,.34],e:[.7,-.3,-1],f:[0,-.6,.8],pa:[-.8,-.3,-.3],aL:[.13,.102,.16],aR:[-.11,.12,.02],k:[.2,.1,1],fpL:0,fpR:.75}],
    [1,{hip:[0,.885,.42],body:[.04,0,0],sp:[.05,0,0],head:[0,0,0],h:[.26,.87,.47],e:[.6,-.3,-1],f:[0,-1,.2],pa:[-1,0,0],a:[.11,.102,.42],k:[.12,0,1],fp:0,fy:.15,g:.35,toe:1}]])};
export class Act{
  constructor(M){this.M=M;this.on=null}
  // e: the point on the edge and the way over it {x,y,z,h}. from: 0..1 where in the move to begin. sec: how long the rest takes
  start(name,e,sec,from=0,end=.42){const P=this.M.pl,p=P.pos;this.on={name,K:K[name],e:{...e},t:0,T:sec,from,x:p.x,y:p.y,z:p.z,h:P.h,X:e.x+Math.sin(e.h)*end,Y:e.y,Z:e.z+Math.cos(e.h)*end};this.M.busy=true;this.M.cut(.16);P.air=false;P.airT=0;P.vx=P.vz=P.vy=P.v=0;return true}
  // 60 times a second, instead of walking
  tick(dt,c){const A=this.on,P=this.M.pl,p=P.pos;A.t+=dt;const k=clamp(A.t/A.T,0,1),y=ease(k/.72),s=ease((k-.12)/.88);let d=A.e.h-A.h;d=Math.atan2(Math.sin(d),Math.cos(d));P.h=A.h+d*ease(k/.3);p.x=A.x+(A.X-A.x)*s;p.z=A.z+(A.Z-A.z)*s;p.y=A.y+(A.Y-A.y)*y;P.lastG=p.y;P.alt=0;P.v=P.vx=P.vz=P.vy=0;if(k>=1)this.end(c)}
  end(c){const P=this.M.pl;this.on=null;this.M.busy=false;P.pos.y=P.support(P.pos.x,P.pos.z,P.pos.y+.3,P.near.world);P.roof=P.onRoof;P.lastG=P.pos.y;P.air=false;P.airT=0;
    // a thumb that still points on carries the speed on
    if(c&&c.y>.7){const v=2.4;P.vx=Math.sin(P.h)*v;P.vz=Math.cos(P.h)*v;P.v=v}}
  draw(p){const A=this.on,V=this.M.pl.vis,H=this.M.pl.visH,k=Math.min(1,(A.t+this.M.pl.lag-1/60)/A.T);play(A.K,A.from+(1-A.from)*k,p);const dx=A.e.x-V.x,dz=A.e.z-V.z,s=Math.sin(H),c=Math.cos(H),X=dx*c-dz*s,Z=dx*s+dz*c,Y=A.e.y-V.y;for(const o of[HIP,HAND,HAND+3,FOOT,FOOT+3]){p[o]+=X;p[o+1]+=Y;p[o+2]+=Z}}
}
