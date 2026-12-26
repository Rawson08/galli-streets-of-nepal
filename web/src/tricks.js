// Balance on two wheels: wheelies, stoppies, standing on the pegs, and falling off.
// player.wheel = angle of the bike about its wheels: above 0 the front wheel is up, below 0 the rear one. ctl.body = the rider's weight: 1 = pulled back, -1 = up on the pegs and forward.
import * as THREE from 'three';
import {Vehicles} from './vehicles.js';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt));
const TIP=.87,OVER=1.3,NOSE=.8,FLIP=1.2;   // where it balances, and where it is too late, on the rear and on the front wheel
export class Tricks{
  constructor(p){this.p=p;this.clear()}
  clear(){this.w=0;this.stand=0;this.flown=0;this.back=this.fwd=0;this.p.wheel=0}
  // 60 times a second, only on two wheels. Returns true when the rider has just fallen off
  step(dt,c,air){const p=this.p,s=p.spec,cyc=s.kind==='cycle',V=p.v,b=clamp(c.body||0,-1,1),up=Math.max(0,b),dn=Math.max(0,-b),gas=c.gas||0,brake=c.brake||0;let w=p.wheel||0;
    this.stand=damp(this.stand,dn>.2||cyc&&c.run&&gas>0&&V>3?1:0,9,dt);
    if(air){this.flown+=dt;this.w=damp(this.w,b*1.9-(b?0:w*.8),5,dt);w+=this.w*dt}
    else{const landed=this.flown;this.flown=0;if(landed>.25&&Math.abs(w)>1){p.wheel=w;return this.fall(w>0?'back':'over')}
      if(w>0||w===0&&up>.1&&gas>.3&&V>(cyc?1.2:1.5)){
        const near=1-Math.min(1,Math.abs(w-TIP)/.3),go=V>.6?gas*(1-.45*Math.min(1,V/s.top)**2):0,pw=cyc?1.1:1.15+s.acc*.08;   // strong engines lift more
        this.w+=((cyc?4.3:4)*up*(p.pair?1.15:1)+(p.pair&&up?.5:0)+(pw-(up?0:.8))*go-4*Math.sin(TIP-w)-7*brake-4.5*dn-(2.6+2.2*near)*this.w)*dt;w+=this.w*dt;
        if(w<=0){if(this.w<-1.1)this.thud(-this.w);w=0;this.w=0}else if(w>OVER){p.wheel=w;return this.fall('back')}}
      else if(w<0||dn>.25&&brake>.3&&V>3.5){let y=-w,r=-this.w;
        r+=((V>.8?5*brake*dn:0)-3.5*Math.sin(NOSE-y)-5*up-3.4*r)*dt;y+=r*dt;
        if(y<=0){if(r<-1)this.thud(-r);y=0;r=0}else if(y>FLIP){p.wheel=-y;return this.fall('over')}w=y?-y:0;this.w=-r}
      else this.w=0}
    p.wheel=w;this.back=Math.max(up*.6,clamp(w/.45,0,1));this.fwd=Math.max(clamp(-w/.3,0,1),dn*brake*.7);return false}
  thud(k){const p=this.p;p.heaveV-=.18*k;p.G.camera?.jolt?.(Math.min(.4,.1*k));p.G.sound?.shot?.('hit2',Math.min(.4,.12*k),1.4)}
  fall(kind){this.p.throwOff(kind);return true}
  // the pose, once per picture
  pose(R){const q=R.ride;q.stand=this.stand;q.back=this.back;q.fwd=this.fwd;q.tumble=0}
}
// The bike after its rider has left it: it slides, lies there, and he goes and picks it up by himself unless you walk away.
export class Wreck{
  constructor(p,kind){const s=p.spec,G=p.G;this.p=p;this.type=p.type;this.fit=p.fit;this.s=s;this.dmg={dmg:p.dmg.s,own:p.dmg.own};this.x=p.pos.x;this.y=p.pos.y;this.z=p.pos.z;this.h=p.h;this.v=kind==='back'?p.v*.9:p.v*(kind==='side'?.7:.45);this.roll=p.lean||0;this.side=this.roll<0?-1:this.roll>0?1:Math.random()<.5?1:-1;this.nose=p.wheel||0;this.spin=(Math.random()-.5)*2;this.w=0;this.t=0;this.up=0;this.left=false;
    const o=this.o=new THREE.Group;o.rotation.order='YXZ';this.veh=p.veh;p.scene.add(o)}
  take(){this.o.add(this.veh.body,this.veh.wheels);this.draw()}
  step(dt){const p=this.p,W=p.w;this.t+=dt;if(this.v){this.v-=Math.sign(this.v)*Math.min(Math.abs(this.v),(this.t<.25?2:7)*dt);this.h+=this.spin*Math.min(1,Math.abs(this.v)/4)*dt;const x=this.x,z=this.z,q={x:x+Math.sin(this.h0??=this.h)*this.v*dt,z:z+Math.cos(this.h0)*this.v*dt},g=W.height(q.x,q.z,this.y+.4);
        if(g===null||g<this.y-.7||W.cliff(q.x,q.z,this.y)>W.cliff(x,z,this.y)||W.inside(q.x,this.y+.5,q.z))this.v=0;else{if(W.collide(q,.35,this.y+.5))this.v*=.5;this.x=q.x;this.z=q.z;this.y=damp(this.y,g,18,dt)}}
    this.w+=(this.side*4-this.w*1.5)*dt*3;this.roll=clamp(this.roll+this.w*dt,-1.38,1.38);if(Math.abs(this.roll)>=1.38)this.w*=-.22;this.nose=damp(this.nose,0,5,dt);this.draw()}
  draw(){const o=this.o,k=Math.min(1,Math.abs(this.roll)/1.38);o.position.set(this.x,this.y+this.s.wid*.33*k*k+Math.abs(Math.sin(this.nose))*this.s.base*.5,this.z);o.rotation.set(-this.nose,this.h,this.roll)}
  // what the walker does by himself: returns the controls, or null once he is on the bike again
  fetch(c,dt){const p=this.p;const U=p.G.ui;/* before the first job is paid he is back on it 3 s after the fall at the latest, whatever is pressed */const easy=!!p.G.traffic?.novice;if(easy&&this.t>2.8&&!p.air){p.remount();return null}if(p.tumble>0||p.stun>0||p.air||this.left&&!this.job)return c;const m=Math.hypot(c.x,c.y),D=Math.hypot(this.x-p.pos.x,this.z-p.pos.z);
    // push the stick and he goes where you want; let go for two seconds, or tap the board, and he fetches his bike
    if(m<=.3)this.sent=false;/* a stick or key still held from before does not call him back from his bike */if(!easy&&(m>.3&&!this.sent||c.jump)){this.idle=0;this.go=false;this.free=true;this.up=0}else this.idle=(this.idle||0)+dt;U?.action?.('_bike',D>2?'Get on: '+this.s.label:null,()=>{this.go=this.sent=true;if(Math.hypot(this.x-p.pos.x,this.z-p.pos.z)>30)p.remount()},this.s.kind==='cycle'?'cycle':'in');
    if(this.free&&!this.go&&(this.idle<2||D>14))return c;this.up+=dt;
    const dx=this.x-p.pos.x,dz=this.z-p.pos.z,d=Math.hypot(dx,dz);if(d<1.05||this.up>(this.go?9:4)){p.remount();return null}
    const q=this.c||={x:0,y:0,gas:0,brake:0,hand:false,jump:false,run:false,up:0,cam:0};q.cam=Math.atan2(dx,dz);q.y=d>2.5?.95:.7;return q}
  // in the middle of a job a rider is never left without his vehicle
  get job(){const a=this.p.G.jobs?.active;return!!a&&a.vehicle!==false}
  gone(){this.o.removeFromParent();this.p.G.ui?.action?.('_bike',null)}
}
