// The camera behind the player. It keeps clear of walls by swinging round them, comes closer softly when there is no room, and has its own ways in the air.
import * as THREE from 'three';
import {Nearby} from './nearby.js';
import {SEE,solid} from './see.js';
import {pit as PIT} from './pit.js';
import {mall} from './mall_plan.js';import {wear} from './wear_plan.js';
const P2=Math.PI*2,clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),wrap=a=>((a+Math.PI)%P2+P2)%P2-Math.PI,damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt)),TURN=[0,.2,-.2,.42,-.42,.68,-.68,.98,-.98,1.35,-1.35,1.75,-1.75],v=new THREE.Vector3,q=new THREE.Quaternion;
export class Chase{
  constructor(G,C){this.G=G;this.C=C;const w=G.world;this.near=new Nearby(w,14);this.slide=0;this.want=0;this.d=0;this.lift=0;this.roll=0;this.down=0;for(const m of[w.solid,w.water,w.skyMat,w.farMat])solid(m)}
  clear(){this.slide=this.want=this.lift=0}
  // stop hiding things in front of the player
  off(){SEE.b.w=0}
  // room behind the player at this angle, in metres along the line of sight
  room(a,pit,D,r){const t=this.C.tgt,c=Math.cos(pit);const M=this.G.moves,k=this.near.cast(t.x,t.y,t.z,-Math.sin(a),-Math.cos(a),Math.tan(pit),D*c,r);return(M?.climb.s?M.holds.clear(t.x,t.y,t.z,-Math.sin(a),-Math.cos(a),Math.tan(pit),k):k)/c}
  frame(dt,s,m,v0,port,wide){const C=this.C,G=this.G,{player:pl,world,cam,ctl,started}=G,p=pl.vis,walk=m==='walk',air=s?.kind==='heli'&&this.G.heli.agl>16,sky=m==='fall'||m==='chute'||air,first=C.first,tgt=C.tgt;
    const far=C.view==='far'?1.65:1,fast=s?clamp(v0/s.top,0,1):0,len=s?.len||0,low=m==='chute'?clamp(1-pl.alt/40,0,1):0,rush=m==='fall'?clamp(-pl.vy/70,0,1):0;
    const wet=this.wet=damp(this.wet||0,walk&&pl.swim>.5?1:0,2,dt);/* a swimmer is only a head and two arms: nearer, and from above */const base=!started?6.5:!s?m==='chute'?11.5-3*low:m==='fall'?3.9+rush*1.5:3.9-1.1*wet:s.two?4.2+fast*1.7:s.kind==='heli'?11.5+fast*3:len*.62+3+fast*2,D=base*C.zoom*(port?1.22:1)*far;
    const ty=!s?m==='chute'?2.6-1.2*low:m==='fall'?.35:1.42:s.two?1.3:s.hgt*.62+.55;C.ty=first?ty:damp(C.ty,ty,5,dt);C.pull=damp(C.pull,s?clamp((pl.accel||0)*.06,-.45,.65):0,3,dt);tgt.set(p.x,p.y+C.ty,p.z);
    const want=D+C.pull,a0=C.camH+C.yaw,half=len/2+.55;let pit=C.pit+.2*wet,k,dir=C.dir;
    if(sky){this.clear();const g=pl.alt;if(!air&&g<40&&pl.known){this.near.at(p.x,p.z,dt,18);k=Math.max(2,this.room(a0,pit,want,.4))}else k=want;this.d=first?k:damp(this.d,k,k<this.d?9:2.2,dt)}
    else{const N=this.near.at(p.x,p.z,dt,want+1.5),gap=N.gap(tgt.x,tgt.z,tgt.y),soft=clamp(gap*.62,.12,.45),hard=Math.min(soft,.27),need=s?Math.max(half+.5,want*.6):2.1;
      // someone who has just turned the view gets the view he asked for: the swing becomes his own
      if(ctl.dragging||C.idle<.6){C.yaw=wrap(C.yaw+this.slide);this.slide=this.want=0}
      else{const up=G.moves?.climb.s?.4:1;/* climbing, any free side will do */let best=-9,bw=0;for(const o of TURN){if(!started&&o)break;const r=this.room(a0+o,pit,want,soft)/want,e=r-.17*up*Math.abs(o)-.1*Math.abs(o-this.want)-1.6*Math.max(0,Math.min(.8,need/want*1.15)-r);if(e>best){best=e;bw=o}if(!o&&r>.995&&Math.abs(this.want)<.01)break}this.want=bw}
      const tight=clamp(1.5-this.d/need,0,1),step=wrap(this.want-this.slide)*(1-Math.exp(-(first?1e3:2.8+3.5*tight)*dt)),most=(1.5+1.9*tight)*dt;this.slide+=first?step:clamp(step,-most,most);
      // standing still on foot, the swing is simply where the camera now is
      if(walk&&v0<.3&&Math.abs(this.slide)>.001){const f=this.slide*(1-Math.exp(-4*dt));C.camH+=f;this.slide-=f;this.want=wrap(this.want-f)}
      const a=a0+this.slide;pit+=this.lift;k=this.room(a,pit,want,soft);const side=Math.min(this.room(a+.12,pit,want,soft),this.room(a-.12,pit,want,soft));k=Math.min(k,k*.45+side*.55);
      // no room at all: a little higher, never up on the roofs
      this.lift=first?0:damp(this.lift,clamp((need-k)/need,0,1)*(s&&!s.two?.75:.3),2.2,dt);
      this.d=first?k:damp(this.d,k,k<this.d?7:this.d<need?6.5:2.2,dt);this.d=clamp(Math.min(this.d,this.room(a,pit,want,hard)),.55,want);
      // never inside a bus or a van
      this.d=this.boxes(a,pit,s?half:1);C.d=this.d}
    const a=a0+this.slide,c=Math.cos(pit);dir.set(-Math.sin(a)*c,Math.sin(pit),-Math.cos(a)*c);cam.position.copy(tgt).addScaledVector(dir,this.d);
    const g=world.height(cam.position.x,cam.position.z,p.y+.5);if(g!==null){const y=Math.max(g,pl.roof?p.y:-1e4)+(walk?.32:.45);if(cam.position.y<y)cam.position.y=y}
    PIT.eye(cam.position,tgt);mall.eye(cam.position,tgt);wear.eye(cam.position,tgt);const j=C.shake*C.shake*.16;if(j)cam.position.y+=Math.sin(C.t*61)*j;
    cam.up.set(0,1,0);
    if(m==='fall'){// the wind shakes the camera, the ground stays in the picture
      const t=C.t,n=.012+.05*rush*rush;cam.position.x+=(Math.sin(t*23)+Math.sin(t*37+1))*n*.5;cam.position.y+=(Math.sin(t*29+2)+Math.sin(t*41))*n*.5;cam.lookAt(tgt);this.roll=damp(this.roll,-pl.bank*.2,3,dt);cam.rotateZ(this.roll+(Math.sin(t*19)+Math.sin(t*31+.7))*.0035*rush);cam.rotateX(Math.sin(t*27)*.004*rush)}
    else{cam.lookAt(tgt);this.roll=damp(this.roll,m==='chute'?-pl.bank*.14:0,3,dt);if(Math.abs(this.roll)>1e-4)cam.rotateZ(this.roll)}
    C.lens(wide,dt);this.look(s,half,m)}
  // big boxes the camera must not end up in
  boxes(a,pit,half){let d=this.d;const t=this.C.tgt,w=this.G.world,c=Math.cos(pit),dx=-Math.sin(a)*c,dz=-Math.cos(a)*c,dy=Math.sin(pit),go=(o,hx,hz,hy,pad=.45)=>{const x=t.x-o.x,z=t.z-o.z;if(x*x+z*z>400)return;const lx=x*o.c-z*o.n,lz=x*o.n+z*o.c,ux=dx*o.c-dz*o.n,uz=dx*o.n+dz*o.c,px=hx+pad,pz=hz+pad;if(Math.abs(lx+ux*d)>px||Math.abs(lz+uz*d)>pz||t.y+dy*d>o.y+hy+.4)return;if(Math.abs(lx)<px&&Math.abs(lz)<pz)return;let k0=0;for(const[l,u,h]of[[lx,ux,px],[lz,uz,pz]])if(Math.abs(u)>1e-5)k0=Math.max(k0,(-Math.sign(u)*h-l)/u);if(k0>half&&k0<d)d=k0};
    for(const o of this.near.big)if(!w.taken.has(o.id)){const h=w.obj[o.k].half;go(o,h[0],h[1],h[2])}for(const o of w.extra){const h=w.obj[o.k].half;if(h&&h[0]>2)go(o,h[0],h[1],h[2])}for(const o of w.movers)if(!o.skip&&o.spec?.kind==='car')go(o,o.hx,o.hz,(o.spec.hgt||1.5)-.35,.2);else if(!o.skip&&o.hx>2)go(o,o.hx,o.hz,o.hy?o.hy*2:o.hx>3.5?3:2.2);return d}
  // the clearing between camera and player
  look(s,half,m){const{cam}=this.G;if(m==='fall'||m==='chute'&&this.G.player.alt>25||this.G.player.spec?.kind==='heli'&&this.G.heli.agl>16||!this.G.started)return this.off();v.copy(this.C.tgt).sub(cam.position).applyQuaternion(q.copy(cam.quaternion).invert());const D=v.length(),A=SEE.a,B=SEE.b;A.x=v.x;A.y=v.y;A.z=v.z;A.w=Math.max(.15,D-(s?s.two?1.02:half+.35:m==='chute'?1.4:.5));B.x=s?s.two?.72:Math.max(.95,s.wid*.55):.55;B.y=Math.min(.55,A.w);B.w=1}
}
