// What a tractor pulls, and the bed of the tipper. A trolley has one axle: its drawbar hangs on the pin of the tractor, its wheels roll after that and cut every corner a little.
import * as THREE from 'three';
import {SPECS} from './specs.js';
import {touch} from './crash.js';
import {look} from './fleetlooks.js';
const clamp=(x,a,b)=>x<a?a:x>b?b:x,wrap=a=>a-Math.round(a/6.28318531)*6.28318531,damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt)),T='Trolley';
// metres from the middle of the tractor back to its pin; along the trolley: eye of the drawbar, axle; how far it may fold (rad); the box that is solid: middle and half length
export const PIN=1.637,PINY=.523,EYE=1.736,AXLE=-.625,ARM=EYE-AXLE,FOLD=1.12,MID=-.43,HL=1.38,HW=.96;
// everything that has to be known of one trolley: ax,az = middle of its axle on the ground
export const lay=(o,x,z,h)=>{o.h=h;const s=Math.sin(h),c=Math.cos(h);o.ax=x-s*(PIN+ARM);o.az=z-c*(PIN+ARM);o.spin=0;o.yA=undefined;return o};
// the tractor stands at x,z and looks along h
export function follow(o,x,z,h){const X=x-Math.sin(h)*PIN,Z=z-Math.cos(h)*PIN,a=wrap(Math.atan2(X-o.ax,Z-o.az)-h),t=h+clamp(a,-FOLD,FOLD),s=Math.sin(t),c=Math.cos(t),ax=X-s*ARM,az=Z-c*ARM;o.spin=(o.spin+(ax-o.ax)*s+(az-o.az)*c)%1000;o.ax=ax;o.az=az;o.h=t;o.fx=s;o.fz=c;o.x=X-s*EYE;o.z=Z-c*EYE;return o}
// on the ground: wheels on the road, the drawbar at the height of the pin. y = ground under the tractor, p = its slope (nose up +)
export function stand(o,w,y,p,dt=0){const g=w.height(o.ax,o.az,(o.yA??y)+.6)??o.yA??y;o.yA=o.yA===undefined||Math.abs(g-o.yA)>.8||!dt?g:o.yA+(g-o.yA)*Math.min(1,14*dt);const e=y+Math.sin(-p)*PIN;o.pitch=Math.atan2(e-o.yA,ARM);const e0=w.height(o.ax+o.fz*.7,o.az-o.fx*.7,o.yA+.5),e1=w.height(o.ax-o.fz*.7,o.az+o.fx*.7,o.yA+.5),r=e0===null||e1===null||Math.abs(e0-e1)>.5?0:Math.atan2(e0-e1,1.4);o.roll=dt?damp(o.roll||0,r,9,dt):r;o.y=o.yA-Math.sin(o.pitch)*AXLE;return o}
// the solid part as a box for all who look out for vehicles
export function box(o,b){b.x=o.x+o.fx*MID;b.z=o.z+o.fz*MID;b.y=o.y;b.h=o.h;b.fx=o.fx;b.fz=o.fz;b.c=o.fx;b.n=-o.fz;return b}
// ---- behind a tractor of the traffic. To everybody else it is a part of the vehicle (queues, right of way), only standing elsewhere
export function hang(v){const own={writable:true,configurable:true,enumerable:true},mk=o=>{const t=Object.create(v);for(const k in o)Object.defineProperty(t,k,{...own,value:o[k]});return t},t=v.tr=mk({type:T,spec:SPECS[T],x:0,y:0,z:0,h:0,fx:0,fz:1,ax:0,az:0,yA:undefined,spin:0,pitch:0,roll:0,bob:0,gone:false,size:1,blink:0,suit:null,pr:0,pg:0,pb:0});const k=t.suit=look(T,v.no,'trailer');[t.pr,t.pg,t.pb]=k.paint;t.of=v;t.box=mk({type:T,spec:SPECS[T],own:v,hl:HL,hw:HW,hx:HL,hz:HW,J:0,x:0,y:0,z:0,h:0,fx:0,fz:1,c:0,n:0});lay(t,v.x,v.z,v.h);follow(t,v.x,v.z,v.h);t.y=v.y;return t}
// ---- the player's
const q={x:0,z:0},A2={hl:HL,hw:HW},B={},SM={};
export class Haul{
  constructor(p){this.p=p;this.G=p.G;this.on=false;this.o={spin:0,pitch:0,roll:0,x:0,y:0,z:0,h:0};this.bx={x:0,y:0,z:0,hx:HL,hz:HW,hl:HL,hw:HW,v:0,trolley:true};this.beds=new Set;this.say=0}
  // the player gets on a tractor: rec = the one from the street or the traffic, null = picked from the list
  take(rec){this.off();this.want=false;const p=this.p;if(p.type!=='Tractor')return;const o=this.o;o.no=p.no;if(rec?.tr){const t=rec.tr;o.ax=t.ax;o.az=t.az;o.spin=t.spin;o.yA=t.yA;this.show();return}
    if(rec){const X=p.pos.x-Math.sin(p.h)*PIN,Z=p.pos.z-Math.cos(p.h)*PIN;for(const e of p.w.extra)if(e.type===T&&!(Math.abs(e.tip||0)>.3)){const h=e.r+Math.PI/2,s=Math.sin(h),c=Math.cos(h);if(Math.hypot(e.x+s*EYE-X,e.z+c*EYE-Z)<1.1&&Math.abs(wrap(h-p.h))<FOLD+.1){this.hook(e);return}}return}
    this.want=!this.fresh()}
  // a new one straight behind; not where something stands (tried again as he drives on)
  fresh(){const p=this.p;if(!this.room())return false;lay(this.o,p.pos.x,p.pos.z,p.h);this.show();return true}
  hook(e){const w=this.p.w,o=this.o,h=e.r+Math.PI/2;w.extra.splice(w.extra.indexOf(e),1);w.dirty=true;o.ax=e.x+Math.sin(h)*AXLE;o.az=e.z+Math.cos(h)*AXLE;o.spin=0;o.yA=undefined;o.no=e.no??0;this.show()}
  // is there room for it straight behind?
  room(){const p=this.p,s=Math.sin(p.h),c=Math.cos(p.h);for(const d of[2.6,3.6,4.8]){q.x=p.pos.x-s*d;q.z=p.pos.z-c*d;const g=p.w.height(q.x,q.z,p.pos.y+.6);if(g===null||Math.abs(g-p.pos.y)>.7||p.w.inside(q.x,g+.6,q.z)||p.w.collide(q,HW,g+.5))return false}return true}
  show(){const p=this.p,o=this.o;this.on=true;follow(o,p.pos.x,p.pos.z,p.h);o.yA=undefined;stand(o,p.w,p.pos.y,p.pitch);const v=this.v=p.cars.get(T);if(!this.g){const g=this.g=new THREE.Group;g.rotation.order='YXZ';p.scene.add(g)}this.g.clear();this.g.add(v.body,v.wheels);this.g.visible=true;v.body.children.find(k=>k.name==='plates')?.set.renumber(T,o.no);p.cars.number(v,o.no);p.w.movers.add(box(o,this.bx))}
  off(){if(!this.on)return;this.on=false;this.g.visible=false;this.p.w.movers.delete(this.bx)}
  // he gets off: the trolley stays there, still on its pin, as a thing of the street
  put(){if(!this.on)return;const o=this.o,w=this.p.w,k=w.kOf(T);this.off();if(k===undefined)return;const r=o.h-Math.PI/2;w.extra.push({k,id:'trolley'+(this.n=(this.n||0)+1),type:T,x:o.x,y:o.yA,z:o.z,r,s:1,c:Math.cos(r),n:Math.sin(r),no:o.no});w.dirty=true}
  // once per step, after the tractor has moved. x0,z0,h0 = where it was
  step(dt,x0,z0,h0){this.bed();if(!this.on){this.find(dt);return}const p=this.p,P=p.pos,o=this.o,S=p.near.solid;if(p.type!=='Tractor')return this.off();if(Math.hypot(P.x-x0,P.z-z0)>3||Math.hypot(P.x-o.x,P.z-o.z)>6)lay(o,P.x,P.z,p.h);const ax=o.ax,az=o.az,sp=o.spin;follow(o,P.x,P.z,p.h);
    // walls, poles and parked things push it aside; where it cannot give way the tractor stands
    let hit=0;for(let it=0;it<3;it++){let any=false;for(const d of[.45,-.45,-1.3]){q.x=o.x+o.fx*d;q.z=o.z+o.fz*d;const X=q.x,Z=q.z;if(!S.collide(q,.86,o.y+.55))continue;const dx=q.x-X,dz=q.z-Z,l=Math.hypot(dx,dz);if(l<1e-4)continue;any=true;hit=Math.max(hit,l);const k=Math.min(1,.25/l);o.ax+=dx*k*1.3;o.az+=dz*k*1.3}
      if(it<2)for(const b of this.others()){const h=touch(box(o,A2),b);if(!h||h.d<.02)continue;any=true;hit=Math.max(hit,h.d);const k=Math.min(.25,h.d);o.ax+=h.nx*k;o.az+=h.nz*k;if(b.of&&!(b.of.calm>0)&&Math.abs(p.v)>.6){b.of.calm=6;b.of.hit=Math.max(b.of.hit,1);b.of.jolt=.4;this.G.emit('horn',b.of)}}
      if(!any)break;follow(o,P.x,P.z,p.h);if(it===2){/* still stuck: back to where both were */P.x=x0;P.z=z0;p.h=h0;p.u=p.r=0;o.ax=ax;o.az=az;o.spin=sp;follow(o,x0,z0,h0);if(Math.abs(p.v)>1.2)this.G.emit('bump',Math.min(5,Math.abs(p.v)));p.v*=.25}}
    if(hit)p.v-=clamp(p.v,-3*dt,3*dt);
    this.bend=wrap(o.h-p.h);this.say-=dt;if(p.v<-.2&&Math.abs(this.bend)>FOLD-.06&&this.say<0){this.say=14;this.G.emit('say','The trolley has folded. Go forward a little to straighten it.',3)}box(o,this.bx).v=Math.abs(p.v)}
  // vehicles close to the trolley
  *others(){const o=this.o,C=this.p.crash;for(const v of this.G.traffic?.list||[]){const dx=v.x-o.x,dz=v.z-o.z;if(dx*dx+dz*dz<(v.hl+2.4)**2&&!v.loose){B.x=v.x;B.z=v.z;B.h=v.h;B.hl=v.hl;B.hw=v.hw;B.of=v;yield B}}for(const e of this.p.w.extra){const dx=e.x-o.x,dz=e.z-o.z;if(dx*dx+dz*dz<64&&C.light(e)){const h=this.p.w.obj[e.k].half;B.x=e.x;B.z=e.z;B.h=e.r+Math.PI/2;B.hl=h[0];B.hw=h[1];B.of=null;yield B}}}
  // an empty pin and a trolley close behind it: hang it on
  find(dt){const p=this.p;if((this.ft=(this.ft||0)-dt)>0)return;this.ft=.3;if(this.want){if(p.type!=='Tractor')this.want=false;else if(this.fresh()){this.want=false;return}}let e=null;if(p.type==='Tractor'&&Math.abs(p.v)<1){const X=p.pos.x-Math.sin(p.h)*PIN,Z=p.pos.z-Math.cos(p.h)*PIN;for(const t of p.w.extra)if(t.type===T&&!(Math.abs(t.tip||0)>.3)&&!t.body){const h=t.r+Math.PI/2;if(Math.hypot(t.x+Math.sin(h)*EYE-X,t.z+Math.cos(h)*EYE-Z)<1.3&&Math.abs(wrap(h-p.h))<FOLD)e=t}}
    if(e!==(this.seen||null)){this.seen=e;this.G.ui?.action?.('trolley',e?'Hang on the trolley':null,()=>{const t=this.seen;this.seen=null;this.G.ui.action('trolley',null);if(t&&p.w.extra.includes(t)&&p.type==='Tractor')this.hook(t)},'rope')}}
  // ---- once per picture
  frame(dt){for(const v of this.beds)this.swing(v,dt);if(!this.on)return;const p=this.p,o=this.o,g=this.g,v=this.v;if(this.G.replay?.on)return;
    // between two steps: the same rule from the smoothed place of the tractor
    const s=SM;s.ax=o.ax;s.az=o.az;s.spin=0;follow(s,p.vis.x,p.vis.z,p.visH);s.yA=o.yA;s.roll=o.roll;stand(s,p.near.world,p.vis.y,p.pitch,dt);o.yA=s.yA;o.roll=s.roll;o.y=s.y;o.pitch=s.pitch;g.position.set(s.x,s.y,s.z);g.rotation.set(-s.pitch,s.h,s.roll);
    v.body.position.y=p.heave*.5;for(const w of v.spin)w.o.rotation.z=-o.spin/w.r}
  // ---- the bed of the tipper
  can(){const p=this.p;return!!p.spec?.tips}
  bed(){const p=this.p,v=p.veh,act=(l,f)=>{if(this.act!==l){this.act=l;this.G.ui?.action?.('tip',l||null,f,'up')}};if(!this.can())return this.act?act(''):0;const up=!!v.bedTo;act(up?'Lower the bed':Math.abs(p.v)<.6?'Tip the bed':'',()=>this.tip());
    if(up&&Math.abs(p.v)>1.6){v.bedTo=0;this.G.emit('say','The bed comes down while you drive.',2.5)}}
  tip(){const p=this.p,v=p.veh;if(!this.can())return false;if(!v.bedTo&&Math.abs(p.v)>.6){this.G.emit('say','Stop first, then tip.',2);return false}v.bedTo=v.bedTo?0:1;this.beds.add(v);this.G.emit('tip',v.bedTo);return true}
  swing(v,dt){const N=v.nodes;if(!N)return;const p=this.p,mine=p.veh===v&&p.type===v.type;if(!mine)v.bedTo=0;const b=v.bed||0,to=v.bedTo?1:0;v.bed=clamp(b+Math.sign(to-b)*dt/(to?5.5:4),0,1);const e=v.bed*v.bed*(3-2*v.bed),a=e*.66;if(N.tip)N.tip.rotation.z=a;if(N.gate)N.gate.rotation.z=-clamp((v.bed-.18)/.5,0,1)*.97;
    // the ram between frame and bed: from its foot to the pin under the floor
    if(N.hoist&&N.tip){const t=N.tip.position,s=Math.sin(a),c=Math.cos(a),x=t.x+4.241*c-.038*s-N.hoist.position.x,y=t.y+4.241*s+.038*c-N.hoist.position.y;N.hoist.rotation.z=-Math.atan2(x,y);N.hoist.scale.y=Math.hypot(x,y)/.47}
    if(mine&&v.bed!==b){const G=this.G,P=p.pos;if(to&&v.bed>.4&&Math.random()<dt*14)G.life?.puff?.(P.x-Math.sin(p.h)*4.1,P.y+.9-.5*Math.random(),P.z-Math.cos(p.h)*4.1,'dust',2);}
    if(!v.bed&&!to)this.beds.delete(v)}
}
