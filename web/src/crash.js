// What happens when things run into each other: every vehicle, parked thing and light street thing is a flat box with a mass.
// The player hits boxes here; walls, poles and trees stay with player.js. Whatever is hit hard enough becomes a loose body for a while: it slides, spins, tips over, gets put back up.
import {parkNo} from './fleet.js';
import * as THREE from 'three';
import {ROW} from './cells.js';
import {KG} from './smash.js';
// the roof of a cart that was hit: racked over, one corner down. B = [direction in the cart's own axes, speed]
const bent=(B,x,y,z)=>{const u=Math.max(0,y-1.05),k=Math.min(1,B[2]/11),s=x*B[0]+z*B[1];return[x+B[0]*u*.38*k,y-u*(.12*k+Math.max(0,s)*.34*k),z+B[1]*u*.38*k]};
import {SPECS} from './specs.js';
import {LEAF} from './world.js';
import {Nearby} from './nearby.js';
import {Vehicles} from './vehicles.js';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),wrap=a=>a-Math.round(a/6.28318531)*6.28318531,rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],M=new THREE.Matrix4,M2=new THREE.Matrix4,E=new THREE.Euler(0,0,0,'YXZ'),Q=new THREE.Quaternion,V=new THREE.Vector3,ONE=new THREE.Vector3(1,1,1);
// kg of the things on the pavement that can be knocked over (what is not in the list stands fast)
const CART=/^(momo|juice|tea|panipuri|chatpate|fruitcart|vegcart)$/;
const PROP={sacks:70,ricebags:80,fruitstep:55,vegstep:55,fridge:60,cylinders:40,jars20:35,buckets:8,pots:18,news:10,tyres:28,pipes:22,rack:16,aframe:9,suitcases:16,bagstand:12,balls:9,fans:14,foldtable:26,crates:38,stools:9,bench:20,teaset:18,panipuri:90,momo:90,juice:110,tea:90,fruitcart:105,chatpate:75,vegcart:105,flowers:55,newsstand:60,bin:12,potA:12,potB:12,potC:12,potP:15};
const WOOD=/tree|step|bench|cart|news|flowers|teaset|sacks|rice/,GRUMBLE=['Oi! Eyes on the road, bhai!','Arre! My new paint!','Hya, who gave you a licence?','Bistarai, dai! Slowly!','Look what you did! Aba ke garne?','Horn is free, bhai. Use it!'],UP=['Ek, dui, tin... and back on its wheels!','Everybody push! Haiste... hoste!'];
// two turned boxes: how deep, which way (from b to a) and where they touch
const H={n:0,x:0,z:0,nx:0,nz:0,d:0};
export function touch(a,b){const dx=a.x-b.x,dz=a.z-b.z,R=a.hl+a.hw+b.hl+b.hw;if(dx*dx+dz*dz>R*R)return null;const as=Math.sin(a.h),ac=Math.cos(a.h),bs=Math.sin(b.h),bc=Math.cos(b.h);let best=1e9;
  for(let i=0;i<4;i++){const x=i===0?as:i===1?ac:i===2?bs:bc,z=i===0?ac:i===1?-as:i===2?bc:-bs,p=dx*x+dz*z,o=a.hl*Math.abs(as*x+ac*z)+a.hw*Math.abs(ac*x-as*z)+b.hl*Math.abs(bs*x+bc*z)+b.hw*Math.abs(bc*x-bs*z)-Math.abs(p);if(o<=0)return null;if(o<best){best=o;const s=p<0?-1:1;H.nx=x*s;H.nz=z*s}}
  let n=0,X=0,Z=0;for(let k=0;k<2;k++){const p=k?b:a,q=k?a:b,ps=k?bs:as,pc=k?bc:ac,qs=k?as:bs,qc=k?ac:bc;for(let i=0;i<4;i++){const l=i&1?p.hl:-p.hl,w=i&2?p.hw:-p.hw,x=p.x+ps*l+pc*w,z=p.z+pc*l-ps*w,ex=x-q.x,ez=z-q.z;if(Math.abs(ex*qs+ez*qc)<q.hl+.02&&Math.abs(ex*qc-ez*qs)<q.hw+.02){X+=x;Z+=z;n++}}}
  if(n){H.x=X/n;H.z=Z/n}else{const t=a.hl/(a.hl+b.hl);H.x=a.x-dx*t;H.z=a.z-dz*t}H.d=best;return H}
// momentum: changes both speeds and turns, returns how hard (closing speed), 0 when they already part. e = bounce, mu = rubbing
export function knock(a,b,h,e=.18,mu=.35){const ax=h.x-a.x,az=h.z-a.z,bx=h.x-b.x,bz=h.z-b.z,ia=a.pin>0?0:1/a.m,ib=b.pin>0?0:1/b.m,ja=a.pin>0?0:1/a.I,jb=b.pin>0?0:1/b.I;if(ia+ib===0)return 0;
  const rx=a.vx+a.w*az-b.vx-b.w*bz,rz=a.vz-a.w*ax-b.vz+b.w*bx,vn=rx*h.nx+rz*h.nz;if(vn>=0)return 0;const push=(nx,nz,J)=>{a.vx+=nx*J*ia;a.vz+=nz*J*ia;a.w+=(az*nx-ax*nz)*J*ja;b.vx-=nx*J*ib;b.vz-=nz*J*ib;b.w-=(bz*nx-bx*nz)*J*jb},kk=(nx,nz)=>ia+ib+(az*nx-ax*nz)**2*ja+(bz*nx-bx*nz)**2*jb;
  const J=-(1+(vn<-2?e:0))*vn/kk(h.nx,h.nz);push(h.nx,h.nz,J);const tx=-h.nz,tz=h.nx,vt=rx*tx+rz*tz;push(tx,tz,clamp(-vt/kk(tx,tz),-mu*J,mu*J));H.vt=Math.abs(vt);H.J=J;return-vn}
const part=(a,b,h)=>{const ia=a.pin>0?0:1/a.m,ib=b.pin>0?0:1/b.m,s=ia+ib;if(!s)return;const d=Math.min(h.d,.4)*.9;a.x+=h.nx*d*ia/s;a.z+=h.nz*d*ia/s;b.x-=h.nx*d*ib/s;b.z-=h.nz*d*ib/s};
// a box on wheels that rocks, falls on its side or roof and is put back up. a = angle, + leans right
export class Roll{
  constructor(s){this.set(s)}
  set(s){this.a=this.w=this.t=0;this.up=0;this.two=!!s.two;const y=s.hgt*.4,x=s.wid*.5;this.x=x;this.y=y;this.r=1.33*(x*x+y*y);this.wid=s.wid;this.hgt=s.hgt;
    // wc = the push that just tips it over; need = how fast it has to be thrown sideways for that (m/s)
    this.wc=Math.sqrt(19.6*(Math.hypot(x,y)-y)/this.r);this.need=s.kind==='auto'?15:s.len>6?11.5:12.8;this.kerb=s.kind==='auto'?6.5:s.len>6?9:8}
  // it was thrown sideways with this speed (+ = to the left)
  // by = height of what hit it: a low nose goes in under a tall body and lifts it, so less is needed
  trip(vl,by=this.hgt,need=this.need/(1+1.85*Math.max(0,1-by/this.hgt))){if(this.two){if(Math.abs(vl)>.6&&Math.abs(this.a)<1)this.w-=Math.sign(vl)*(1.5+Math.abs(vl)*.4)}else{/* below that it only rocks; several touches of one crash do not add up */const k=Math.abs(vl)/need,w=k<.2||k<1&&Math.abs(this.a)>.1?0:k<1?this.wc*.9*Math.sqrt(k):this.wc*Math.min(1.45,1.12+(k-1)*.5);if(w>-this.w*Math.sign(vl))this.w=-Math.sign(vl)*w}}
  // its wheels catch on a kerb or on landing while it slides sideways (u, + = to the left): the body goes on
  slide(u){if(!this.two&&!this.a&&Math.abs(u)>this.kerb*.5)this.trip(-u,this.hgt,this.kerb)}
  get lying(){return Math.abs(this.a)>.5}
  // returns true when it bangs onto a side
  step(dt,wait=1.7){if(!this.a&&!this.w)return false;let bang=false;if(this.up>0){this.up=Math.max(0,this.up-dt);const k=1-this.up/this.T;this.a=this.a0*(1-k*k*(3-2*k));this.w=0;if(!this.up)this.a=this.t=0;return false}
    if(this.two&&Math.abs(this.a)>=1.36&&!this.w)bang=false;   // lies still
    else if(this.two){this.w+=((Math.sign(this.a||this.w))*4-this.w*1.5)*3*dt;this.a+=this.w*dt;if(Math.abs(this.a)>1.36){this.a=Math.sign(this.a)*1.36;bang=Math.abs(this.w)>1;this.w*=-.2;if(Math.abs(this.w)<.5)this.w=0}}
    else{const s=Math.sin(this.a),c=Math.cos(this.a),a0=this.a,q0=Math.floor(a0/1.5708);this.w-=9.8/this.r*(this.x*c*Math.sign(s||this.w)-this.y*s*Math.sign(c))*dt;this.a+=this.w*dt;const q=this.a/1.5708,n=Math.round(q);
      // a flat side meets the ground
      if(a0&&Math.floor(q)!==q0){bang=n!==0&&Math.abs(this.w)>.8;this.w*=.45;if(Math.abs(this.w)<.4){this.a=n*1.5708;this.w=0}}
      if(Math.abs(this.a)>3.1416){this.a=Math.sign(this.a)*3.1416;bang=Math.abs(this.w)>.8;this.w*=-.2}}
    if(this.lying&&Math.abs(this.w)<.6){this.t+=dt;if(this.t>wait)this.lift(this.two?.8:1.1)}else this.t=0;return bang}
  lift(T){this.a0=this.a;this.up=this.T=T}
  // how far the body has to rise so that its lowest corner touches the ground
  get rise(){const s=Math.sin(this.a),c=Math.cos(this.a);if(this.two)return this.wid*.33*(this.a/1.36)**2;const x=this.wid/2;return-Math.min(-x*Math.abs(s),-x*Math.abs(s)+this.hgt*c)}
}
export class Crash{
  constructor(p){this.p=p;this.G=p.G;this.w=p.w;p.w.crash=this;this.list=[];this.fly=[];this.down=[];this.marks=null;this.near=new Nearby(p.w,18);this.me={x:0,z:0,h:0,vx:0,vz:0,w:0,m:1,I:1,hl:1,hw:1,pin:0,me:true};this.tmp={};this.q={x:0,z:0};this.honk=[];this.t=0;this.said=-99;this.scr=0;this.roll=new Roll(SPECS.bike);this.n=0;
    // people with their hands on it (people.js): it comes up sooner
    p.G.on('helpers',o=>{if(!o?.n)return;const k=o.key||this.roll,k2=1+.5*Math.min(3,o.n);if(k===this.roll)k.t+=k2;else if(k.loose)k.loose.roll.t+=k2;else if(this.w.extra.includes(k))k.lieT=(k.lieT||0)+k2*3})}
  // everything on four or three wheels that lies on its side or roof, for people who want to help. stand = where, on the side of the roof: it turns away from them
  get lying(){const L=[],add=(key,x,y,z,h,R,s,me)=>{if(s.two||Math.abs(R.a)<.5)return;const d=Math.sign(Math.sin(R.a)*(Math.abs(Math.sin(R.a))>.2?1:0)||1),q=s.wid/2*Math.abs(Math.cos(R.a))+s.hgt*Math.abs(Math.sin(R.a))+.35;L.push({key,me:!!me,x,y,z,h,a:R.a,len:s.len,up:R.up>0,stand:{x:x-Math.cos(h)*d*q,z:z+Math.sin(h)*d*q,h:h+d*Math.PI/2}})},p=this.p;if(p.spec)add(this.roll,p.pos.x,p.pos.y,p.pos.z,p.h,this.roll,p.spec,1);for(const b of this.list)if(b.v)add(b.v,b.x,b.v.y,b.z,b.h,b.roll,b.v.spec);for(const o of this.w.extra)if(Math.abs(o.tip||0)>.5){const s=SPECS[Vehicles.type(this.w.obj[o.k].name)];if(s)add(o,o.x,o.y,o.z,o.r+Math.PI/2,o.body?.roll||{a:o.tip,up:0},s)}return L}
  tall(b){return(b.me?this.p.spec:b.v?.spec||(b.o&&SPECS[Vehicles.type(this.w.obj[b.o.k].name)]))?.hgt}
  mass(type){return SPECS[type]?.mass||200}
  clear(){this.roll.set(this.p.spec||SPECS.bike)}
  // ---- the player drives into things. Called once per step from drive(), after he has moved. true = he is off his bike
  player(dt){const p=this.p,s=p.spec,A=this.me,G=this.G,W=this.w,f=Math.sin(p.h),e=Math.cos(p.h),lat=p.u+p.lrear*p.r;A.x=p.pos.x;A.z=p.pos.z;A.h=p.h;A.vx=f*p.v+e*lat;A.vz=e*p.v-f*lat;A.w=p.r;A.m=s.mass+(s.two?70:0);A.I=A.m*p.k2;A.hl=s.len/2;A.hw=s.two?.3:s.wid/2;const vx=A.vx,vz=A.vz,x0=A.x,z0=A.z,w0=A.w;const lean=!s.two&&(this.gasNow>.2)&&Math.abs(p.v)<1.2&&(this.anyT=(this.any?.15:(this.anyT||0)-dt))>0;this.push=lean?(this.push||0)+dt:Math.max(0,(this.push||0)-dt*2);
    let hard=0,nx=0,nz=0,big=0,what=null,hx=0,hz=0,any=false,hold=0;
    const test=(b,y)=>{if(Math.abs(y-p.pos.y)>2)return null;const h=touch(A,b);if(!h)return null;const n=knock(A,b,h);any=true;const lb=(b.x-A.x)*e-(b.z-A.z)*f,ah=(b.x-A.x)*f+(b.z-A.z)*e;if(ah>0)hold=lb||.01;if(n>hard){hard=n;nx=h.nx;nz=h.nz;hx=h.x;hz=h.z;what={...b};/* b may be the one box all of them share */big=Math.hypot(A.vx-vx,A.vz-vz)}if(n>.4&&H.vt>3.5)this.scrape(h.x,p.pos.y+.5,h.z,H.vt,dt);return n||.01};
    // traffic
    for(const v of G.traffic?.list||[]){if(v.fade<.5||v.gone)continue;const r=s.len/2+v.hl+.4,dx=v.x-A.x,dz=v.z-A.z;if(dx*dx+dz*dz>r*r)continue;const b=v.loose||this.asBody(v);if(test(b,v.y)){if(v.loose){if(this.push>.3&&!(b.pin>0))this.shove(b,1.1);part(A,b,H);this.sync(b)}else this.hitCar(v,b,A,true)}}
    // loose, parked and left vehicles, then what stands on the pavement
    const go=o=>{const dx=o.x-A.x,dz=o.z-A.z;if(Math.abs(dx)+Math.abs(dz)>s.len/2+8||!this.light(o))return;const r=s.len/2+W.obj[o.k].half[0]+.4;if(dx*dx+dz*dz>r*r)return;const b=o.body||this.asRec(o);if(test(b,o.y))this.hitRec(o,b,A)};
    for(let i=W.extra.length;i--;)go(W.extra[i]);const N=p.near;for(let i=N.recs.length;i--;)if(!W.taken.has(N.recs[i].id))go(N.recs[i]);
    for(let i=N.props.length;i--;){const b=N.props[i];if(b.h<0)continue;const q=b.box,dx=q.x-A.x,dz=q.z-A.z,r=s.len/2+1.3;if(dx*dx+dz*dz>r*r)continue;q.vx=q.vz=q.w=q.pin=0;if(test(q,b.y)){if(this.push>.3)this.shove(q,1.6);if(Math.hypot(q.vx,q.vz)>.5||s.len>6)this.launch(b,q);else{q.pin=1;part(A,q,H)}}}
    this.any=any;if(!any){if(this.push<=0)this.way=0;return false}
    // nose against something that will not go: it works its way round, to the free side or where he steers
    if(hold&&this.push>.3){const k=Math.abs(p.input)>.35?Math.sign(p.input):this.way||(hold>0?-1:1);this.way=k;const d=k*1.4*dt;A.x+=e*d;A.z-=f*d;p.h+=k*.4*dt}
p.pos.x=A.x;p.pos.z=A.z;p.v=A.vx*f+A.vz*e;p.r=clamp(A.w,-6,6);p.u=A.vx*e-A.vz*f-p.lrear*p.r;if(!s.two&&big>1.2)p.spinT=Math.min(1.1,big*.16);
    const dl=(A.vx-vx)*e-(A.vz-vz)*f;if(!s.two&&Math.abs(dl)>1.5)this.roll.trip(dl);
    if(hard>1&&big>.25)this.bang({x:hx,y:p.pos.y+.6,z:hz,nx,nz,hard:Math.min(hard,big*2.2),other:what,...this.met(what)});
    return this.fall(big,(vx-A.vx)*f+(vz-A.vz)*e,A)}
  // until his first job is paid a beginner stays on his bike: a bump stops him, it does not throw him off
  soft(v){return v<11&&!!this.G.traffic?.novice}
  // does the rider stay on? dv = how much the hit changed his speed, along = how much of it ahead
  fall(dv,along,A){const p=this.p,s=p.spec;if(this.soft(dv))return false;if(!s.two||dv<(s.kind==='cycle'?3.6:4.4))return false;const f=Math.sin(p.h),e=Math.cos(p.h);if(along>dv*.6){p.v=Math.min(14,along);p.throwOff('over');return true}p.throwOff('side',A.vx,A.vz);return true}
  // the player ran into something that never moves (told by player.js). true = he is off his bike
  wall(x,z,nx,nz,hard,side){const p=this.p,s=p.spec;if(side>3.5&&!s.two)this.scrape(x-nx*p.R,p.pos.y+.55,z-nz*p.R,side,1/60,nx,nz);if(hard<2.4)return false;if(!s.two&&hard>5){/* sideways against something low, a kerb or a block: over it goes */const l=nz*Math.sin(p.h)-nx*Math.cos(p.h);if(Math.abs(l)>.75&&!this.near.solid.collide({x:p.pos.x-nx*.5,z:p.pos.z-nz*.5},s.wid/2,p.pos.y+.75))this.roll.slide(l*hard)}if(p.bumpT<=0||hard>6)this.bang({x:x-nx*p.R,y:p.pos.y+.6,z:z-nz*p.R,nx,nz,hard,other:null});if(!s.two&&hard>4)p.spinT=Math.min(.8,hard*.07);
    // only a really hard hit, straight on, throws him over a bridge rail
    if(s.two&&!this.soft(hard)&&hard>(s.kind==='cycle'?4.6:5.6)){this.over=hard>10.5;const a=-(nx*Math.sin(p.h)+nz*Math.cos(p.h));if(a>.55){p.v=Math.min(11,hard*.8);p.throwOff('over')}else p.throwOff('side',nx*2.5+Math.sin(p.h)*p.v*.7,nz*2.5+Math.cos(p.h)*p.v*.7);return true}return false}
  // noise, sparks, shaking, the news for everybody else
  // the vehicle itself that was hit: a parked one that was pushed goes on as a copy
  met(b){const o=b?.v||b?.o;return{who:!o||o.spec?o:this.w.extra.find(q=>q.id==='p'+o.id)||o}}
  bang(o){const G=this.G,p=this.p,k=clamp(o.hard/13,0,1),b=o.other,type=b?.v?.type||b?.o?.type||'',mat=!b?this.wood?'wood':'wall':b.prop?WOOD.test(b.name)?'wood':'plastic':'metal';if(this.t-(this.last??-9)<.12&&k<(this.lk||0)*1.3)return;this.last=this.t;this.lk=k;
    if(p.bumpT<=0){p.bumpT=.35;G.emit('bump',o.hard)}G.camera?.jolt?.(Math.min(1,k*1.2));G.emit('crash',{x:o.x,y:o.y,z:o.z,nx:o.nx,nz:o.nz,force:k,hard:o.hard,material:mat,type,by:p.type,player:true,who:o.who});if(mat!=='plastic'&&mat!=='wood'&&o.hard>3)G.life?.puff?.(o.x,o.y,o.z,'spark',Math.min(14,o.hard*1.5|0));if(o.hard>5)G.life?.puff?.(o.x,o.y-.3,o.z,'dust',5);this.stir(o.x,o.z,k,b?.v)}
  scrape(x,y,z,v,dt,nx,nz){this.scr-=dt;if(this.scr>0)return;this.scr=.07;const G=this.G;G.life?.puff?.(x,y,z,'spark',2);G.emit('scrape',{x,y,z,speed:v,force:clamp(v/15,.1,1)});if(nx!==undefined&&this.p.type!=='bike')this.mark(x,y,z,nx,nz)}
  // a streak of paint on the wall
  mark(x,y,z,nx,nz){const n=this.G.q.low?40:90;let m=this.marks;if(!m){m=this.marks=new THREE.InstancedMesh(new THREE.PlaneGeometry(.75,.05),new THREE.MeshStandardMaterial({color:0xb8b2a6,roughness:.7,transparent:true,opacity:.55,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3}),n);m.count=0;m.frustumCulled=false;this.p.scene.add(m)}
    M.makeRotationY(Math.atan2(nx,nz)).setPosition(x+nx*.03,y+rnd(-.16,.16),z+nz*.03);m.setMatrixAt(this.mi=((this.mi??-1)+1)%n,M);m.count=Math.max(m.count,this.mi+1);m.instanceMatrix.needsUpdate=true}
  // the drivers near a crash brake, hoot and grumble
  stir(x,z,k,who){if(k<.2)return;let n=0;for(const v of this.G.traffic?.list||[]){if(v===who||v.loose||v.pace||v.line)continue;const dx=x-v.x,dz=z-v.z,d=Math.hypot(dx,dz);if(d<26&&d>1&&(dx*v.fx+dz*v.fz)/d>.5&&v.v>1){v.hit=Math.max(v.hit,rnd(.5,1.3)*(.6+k))}if(d<34&&n<3&&v.type!=='bike'&&Math.random()<.35+k*.5){n++;this.honk.push({t:this.t+rnd(.5,2.4),v})}}}
  // ---- traffic
  asBody(v){const b=this.tmp,m=this.mass(v.type)+(v.two?70:0);b.x=v.x;b.z=v.z;b.h=v.h;b.vx=v.fx*v.v;b.vz=v.fz*v.v;b.w=0;b.m=m;b.hl=v.hl;b.hw=v.two?.3:v.hw;b.I=m*(v.two?.5:v.spec.len**2/9);b.pin=v.pace||v.line?1:0;b.v=v;b.o=null;b.prop=false;return b}
  hitCar(v,b,A,mine){const dx=b.vx-v.fx*v.v,dz=b.vz-v.fz*v.v,dv=Math.hypot(dx,dz);
    if(!b.pin&&dv>(v.kind===2?.5:.7)){const n=this.loosen(v,b);n.roll.trip(dx*v.fz-dz*v.fx,this.tall(A));part(A,n,H);this.sync(n)}else{const p0=b.pin;b.pin=1;part(A,b,H);b.pin=p0;if(!b.pin&&dv>.05){v.v=Math.max(0,b.vx*v.fx+b.vz*v.fz);v.jolt=Math.max(v.jolt,Math.min(1,dv));if(v.hit<=0&&!(v.calm>0)&&dv>.15){v.hit=rnd(.8,1.5);v.calm=6;this.G.emit('horn',v)}}}
    if(mine&&dv>.5&&!(v.calm>0&&v.angry)){v.angry=6;v.calm=6;this.honk.push({t:this.t+rnd(.4,.9),v});if(this.t-this.said>9&&dv>1){this.said=this.t;this.honk.push({t:this.t+1.1,say:pick(GRUMBLE)})}}}
  loosen(v,b0){const b={...b0,v,roll:new Roll(v.spec),t:0,still:0,y:v.y,tries:0};b.pin=0;v.loose=b;v.J=0;v.go=-1;v.inJ=false;v.offV=0;v.acc=0;v.tt=0;v.back=0;v.stop=0;v.hold=false;v.hit=1;this.list.push(b);return b}
  sync(b){const v=b.v;if(!v)return;const f=Math.sin(b.h),e=Math.cos(b.h),q=v.spec.base/2;v.x=b.x;v.z=b.z;v.h=b.h;v.fx=f;v.fz=e;v.c=f;v.n=-e;v.v=Math.max(0,b.vx*f+b.vz*e);v.px=b.x+f*q;v.pz=b.z+e*q;v.bx=b.x-f*q;v.bz=b.z-e*q;if(v.tr)this.G.traffic.pull(v)}
  // back to the road, on the side it came from; false = no room there yet
  home(b){const v=b.v,T=this.G.traffic,g=T.L.g,K=v.ed.length-1;let e=g.edges[v.ed[Math.floor(v.u)&K]],d=v.rd[Math.floor(v.u)&K]||1,k=0,m=1e9;const look=(q,i)=>{const D=(q.X[i]-b.x)**2+(q.Z[i]-b.z)**2+(q===e?0:9);if(D<m&&T.L.good[v.kind][q.id*2+(d<0?1:0)]){m=D;k=i;return q}};let to=null;
    if(e)for(let i=0;i<e.rows;i++)to=look(e,i)||to;if(m>150)for(let a=-2;a<3;a++)for(let c=-2;c<3;c++){const l=T.L.grid.get(((b.x>>3)+a)+','+((b.z>>3)+c));if(l)for(let i=0;i<l.length;i+=2)to=look(l[i],l[i+1])||to}
    if(!to||m>900)return false;e=to;if((e.TX[k]*v.fx+e.TZ[k]*v.fz)*d<-.5&&!e.one&&T.L.good[v.kind][e.id*2+(d>0?1:0)])d=-d;const x=b.x,z=b.z,h=b.h,y=v.y,yf=v.yf,yr=v.yr,back=()=>{v.loose=b;v.gone=false;v.J=0;this.sync(b);v.y=y;v.yf=yf;v.yr=yr};if(!T.place(v,e,k,d,0,true)){back();return false}const X=v.x,Z=v.z,Hh=v.h;
    for(const w of T.list)if(w!==v&&Math.hypot(w.x-X,w.z-Z)<v.hl+w.hl*.8+.3){back();return false}const p=this.p;if(Math.hypot(p.pos.x-X,p.pos.z-Z)<v.hl+(p.spec?p.spec.len/2:.5)+.4){back();return false}
    const f=v.turn0??=[0,0,0,0,0,0];f[0]=x;f[1]=z;f[2]=h;f[3]=X;f[4]=Z;f[5]=wrap(Hh-h);v.y=y;v.yf=yf;v.yr=yr;v.loose=null;v.lie=0;v.lift=0;v.calm=5;v.angry=0;v.tl=v.tt=clamp(Math.hypot(X-x,Z-z)*.6+Math.abs(f[5])*1.6,.4,6);T.pose(v);return true}
  // ---- parked and left vehicles
  light(o){const b=this.w.obj[o.k];if(b.mv===undefined)b.mv=!!b.half&&b.name!=='pole'&&!LEAF.has(b.name)&&!!SPECS[Vehicles.type(b.name)];return b.mv}
  asRec(o){const w=this.w.obj[o.k],type=Vehicles.type(w.name),s=SPECS[type],b=this.tmp,m=s.mass;b.x=o.x;b.z=o.z;b.h=o.r+Math.PI/2;b.vx=b.vz=b.w=b.pin=0;b.m=m;b.hl=w.half[0]*o.s;b.hw=s.two?.32:w.half[1]*o.s;b.I=m*(s.two?.5:s.len**2/9);b.v=null;b.o=o;b.prop=false;return b}
  // leaning on something with the gas on moves it, if it is not much heavier
  shove(b,v){const k=Math.min(1,1.6*this.me.m/b.m);if(k<.45)return;b.vx-=H.nx*v*k;b.vz-=H.nz*v*k}
  hitRec(o,b,A){if(A.me&&this.push>.3&&!(b.pin>0))this.shove(b,1.1);const dv=Math.hypot(b.vx,b.vz);if(!o.body){if(dv<.12){b.pin=1;part(A,b,H);return}b=this.free(o,b)}const f=Math.sin(b.h),e=Math.cos(b.h);if(dv>.4)b.roll.trip(b.vx*e-b.vz*f,this.tall(A));part(A,b,H);b.still=0;this.write(b)}
  free(o,b0){const W=this.w,type=Vehicles.type(W.obj[o.k].name);if(!W.extra.includes(o)){W.taken.add(o.id);o={...o,id:'p'+o.id,no:parkNo(o),type,pushed:true};W.extra.push(o);if(W.extra.length>40){const i=W.extra.findIndex(q=>!q.body&&q!==o&&q.pushed);if(i>=0)W.extra.splice(i,1)}W.dirty=true}else if(!o.body)W.dirty=true;const b={...b0,o,roll:new Roll(SPECS[type]),t:0,still:0};b.pin=0;b.roll.a=o.tip||0;b.roll.keep=true;o.body=b;this.list.push(b);return b}
  // the record, and its place in the picture
  write(b){const o=b.o,a=b.roll.a;o.x=b.x;o.z=b.z;o.r=b.h-Math.PI/2;o.c=Math.cos(o.r);o.n=Math.sin(o.r);o.tip=a;const s=o.s,c=Math.cos(a),n=Math.sin(a),y=o.y+b.roll.rise,m=o.m||=new Array(16);m[0]=o.c*s;m[1]=0;m[2]=-o.n*s;m[4]=o.n*n*s;m[5]=c*s;m[6]=o.c*n*s;m[8]=o.n*c*s;m[9]=-n*s;m[10]=o.c*c*s;m[3]=m[7]=m[11]=0;m[12]=o.x;m[13]=y;m[14]=o.z;m[15]=1;this.w.plateOn(o);
    if(o.set)for(const I of o.set){if(o.i>=I.count)continue;M.fromArray(m);I.setMatrixAt(o.i,M2.multiplyMatrices(M,I.userData.x));I.instanceMatrix.addUpdateRange(o.i*16,16);I.instanceMatrix.needsUpdate=true}
    const sh=o.sh>=0&&this.G.world.bikeSh;if(sh&&o.sh<sh.count){/* its shadow on phones */M.fromArray(m);sh.setMatrixAt(o.sh,M2.multiplyMatrices(M,sh.userData.x));sh.instanceMatrix.needsUpdate=true}}
  // ---- light things on the pavement: they fly, fall over and lie there until you are far away
  prop(b){if(b.kg===undefined){const l=this.G.life,n=this.names??=Object.fromEntries(Object.entries(l.id).map(([n,i])=>[i,n])),name=b.it.g.nm||n[l.geo.indexOf(b.it.g)];b.it.pb=b;b.kg=PROP[name?.replace(/^aframe\d/,'aframe')]||KG[name]||0;if(b.kg){const v=b.v,x=(v[0]+v[2]+v[4]+v[6])/4,z=(v[1]+v[3]+v[5]+v[7])/4,g=b.it.g.half||[Math.hypot(v[2]-v[0],v[3]-v[1])/2,Math.hypot(v[4]-v[2],v[5]-v[3])/2],h=Math.PI/2-b.it.a;b.box={x,z,h,hl:g[1],hw:g[0],m:b.kg,I:b.kg*(g[0]**2+g[1]**2)/3,vx:0,vz:0,w:0,pin:0,prop:true,name}}}return b.kg>0}
  launch(b,q){if(this.p.smash.hit(b,q))return;const l=this.G.life,i=b.it;if(this.fly.length>(this.G.q.low?3:6))this.rest(this.fly[0]);b.h0=b.h;b.h=-9;i.off=true;this.slot(i,true);
    const g=l.alloc(i.g.n,i.g.ni);l.write(g,{x:0,z:0},0,0,{g:i.g,x:0,y:0,z:0,a:Math.PI/2,s:i.s,t:i.t});if(i.bend){const P=g.attributes.position,A=P.array;for(let a=0;a<A.length;a+=3){const q=bent(i.bend,A[a]/i.s,A[a+1]/i.s,A[a+2]/i.s);A[a]=q[0]*i.s;A[a+1]=q[1]*i.s;A[a+2]=q[2]*i.s}}const m=new THREE.Mesh(g,l.mats[i.g.big?1:0]);m.castShadow=!!this.G.q.shadow;m.receiveShadow=true;/* as it stood there: else it needs another shader and is gone for a moment */m.frustumCulled=false;m.matrixAutoUpdate=false;this.p.scene.add(m);const v=Math.hypot(q.vx,q.vz),k=Math.min(1,14/(v||1));
    const o={b,i,m,x:i.x,y:i.y+.02,z:i.z,vx:q.vx*k,vz:q.vz*k,vy:clamp(v*.22,.6,3.6)*Math.min(1,45/b.kg+.35)*(b.kg>60?.3:1),h:Math.PI/2-i.a,w:clamp(q.w,-5,5),a:0,aw:0,n:0,H:b.h0,W:q.hw*.9,t:0,x0:i.x,z0:i.z};const f=Math.atan2(o.vx,o.vz);o.ax=wrap(f);if(CART.test(q.name)){/* a cart goes over its long side, whichever lies nearer to the way it was hit, and hardly turns */const t=q.h+(q.hl>q.hw?Math.PI/2:0),k=Math.cos(o.ax-t)<0?Math.PI:0;o.ax=wrap(t+k);o.W=Math.min(q.hl,q.hw)*.9;o.w*=.25}o.aw=clamp(v*.75,1.4,7);this.fly.push(o);this.pose(o);this.G.emit('part',{x:o.x,y:o.y,z:o.z,kind:WOOD.test(q.name)?'wood':q.name==='pots'||/^pot/.test(q.name)?'pot':'thing',force:clamp(v/10,.1,1)});if(q.name==='pots'||/^pot[A-P]/.test(q.name))this.G.life.puff(o.x,o.y+.3,o.z,'dust',5)}
  // it topples about the edge that lies ahead, in the direction it was hit
  pose(o){V.set(Math.cos(o.ax),0,-Math.sin(o.ax));Q.setFromAxisAngle(V,o.a);E.set(0,o.h,0);const c=Math.cos(o.a),s=Math.sin(o.a),up=Math.max(0,o.W*s,o.W*s-o.H*c);M.compose(ONE.clone().set(0,0,0),Q,ONE);M2.makeRotationFromEuler(E);M.multiply(M2);M.setPosition(o.x,o.y+up,o.z);o.m.matrix.copy(M);o.m.matrixWorldNeedsUpdate=true}
  air(o,dt){const W=this.w;o.t+=dt;o.vy-=9.8*dt;const x=o.x+o.vx*dt,z=o.z+o.vz*dt,g=W.height(x,z,o.y+.5);if(g===null||W.inside(x,o.y+.5,z)||g>o.y+.7){o.vx*=-.3;o.vz*=-.3}else{o.x=x;o.z=z}const G=W.height(o.x,o.z,o.y+.5)??o.y;o.y+=o.vy*dt;o.h+=o.w*dt;if(o.a<1.57){o.a+=o.aw*dt;if(o.a>=1.57){o.a=1.57;o.aw=0}}if(o.y<=G){o.y=G;if(o.vy<-1.5){o.vy*=-.25;this.G.life.puff(o.x,o.y+.1,o.z,'dust',2)}else o.vy=0;if(o.a<.75&&o.t>.15)o.aw-=6*dt;else o.aw=Math.max(o.aw,3.5);if(o.a<0){o.a=0;o.aw=0}const k=Math.max(0,1-5*dt);o.vx*=k;o.vz*=k;o.w*=k}this.pose(o);return o.t>.6&&Math.hypot(o.vx,o.vz)<.08&&o.y<=G+.01&&(o.a===0||o.a>=1.57)||o.t>7}
  // lies still: into the big mesh of its neighbourhood, so it costs nothing any more
  rest(o){const i=this.fly.indexOf(o);if(i>=0)this.fly.splice(i,1);o.i.off=o.m.matrix.clone();o.m.removeFromParent();o.m.geometry.dispose();o.m=null;this.slot(o.i);this.down.push(o)}
  cell(i){const l=this.G.life;for(const e of l.pools[i.g.big?1:0].values())if(Math.abs(e.x-i.x)<e.r+3&&Math.abs(e.z-i.z)<e.r+3&&e.items.includes(i))return e;return null}
  slot(i){const e=this.cell(i);if(!e)return;e.v++;if(!e.mesh||e.stale)return;let vo=0,io=0,ok=false;for(const q of e.mesh.items){if(q===i){ok=true;break}vo+=q.g.n;io+=q.g.ni}const g=e.mesh.geometry;if(!ok||vo+i.g.n>g.attributes.position.count){e.stale=true;return}
    // baked in metres on the side, then into the mesh's own whole-number steps; its square grows to hold where the thing lies now
    const n=i.g.n,P=new Float32Array(n*3),N=g.attributes.normal.array,m=e.mesh,f=1/m.scale.x,y0=m.position.y,A=g.attributes.position.array,w=g.attributes.position.itemSize,C=m.cells,row=(()=>{for(let r=0;r<C.length;r+=ROW)if(io>=C[r]&&io<C[r]+C[r+1])return r;return -1})();
    this.bake({attributes:{position:{array:P},normal:{array:N.subarray(vo*4,(vo+n)*4)}}},e,0,i);for(let v=0;v<n*3;v++){const c=v%3,q=Math.round((c===1?P[v]-y0:P[v])*f);if(Math.abs(q)>32767){e.stale=true;return}A[(vo+(v/3|0))*w+c]=q;if(row>=0){if(q-1<C[row+2+c])C[row+2+c]=q-1;if(q+1>C[row+5+c])C[row+5+c]=q+1}}
    for(const[n,k]of[['position',w],['normal',4]]){const a=g.attributes[n];a.addUpdateRange(vo*k,i.g.n*k);a.needsUpdate=true}}
  back(o){const q=this.p.pos;this.p.smash?.sweep(o.b,Math.hypot(o.x0-q.x,o.z0-q.z)>60);o.b.h=o.b.h0;o.i.off=false;o.i.bend=null;const e=this.cell(o.i);if(e){e.v++;if(e.mesh)e.stale=true}}
  // called by life.js too when it builds that mesh again
  bake(g,o,vo,i){const P=g.attributes.position.array,N=g.attributes.normal.array,G=i.g,m=i.off;for(let v=0;v<G.n;v++){const a=v*3,w=(vo+v)*3,q=(vo+v)*4;if(m===true){P[w]=i.x-o.x;P[w+1]=i.y;P[w+2]=i.z-o.z;continue}if(!m){return}const e=m.elements,B=i.bend?bent(i.bend,G.pos[a],G.pos[a+1],G.pos[a+2]):null,x=(B?B[0]:G.pos[a])*i.s,y=(B?B[1]:G.pos[a+1])*i.s,z=(B?B[2]:G.pos[a+2])*i.s,X=G.nor[a],Y=G.nor[a+1],Z=G.nor[a+2];P[w]=e[0]*x+e[4]*y+e[8]*z+e[12]-o.x;P[w+1]=e[1]*x+e[5]*y+e[9]*z+e[13];P[w+2]=e[2]*x+e[6]*y+e[10]*z+e[14]-o.z;N[q]=(e[0]*X+e[4]*Y+e[8]*Z)*127;N[q+1]=(e[1]*X+e[5]*Y+e[9]*Z)*127;N[q+2]=(e[2]*X+e[6]*Y+e[10]*Z)*127}}
  // ---- once per step: everything that is loose
  tick(dt){this.t+=dt;const p=this.p,G=this.G,W=this.w,L=this.list;p.tow.tick(dt);p.fell.tick(dt);p.smash.tick(dt);if(p.spec){const r=this.roll;if(r.a||r.w){const was=r.lying;if(r.step(dt,p.spec.two?1.7:4.5)){G.emit('bump',5);G.camera?.jolt?.(.6);G.emit('crash',{x:p.pos.x,y:p.pos.y,z:p.pos.z,nx:0,nz:0,force:.45,hard:5,material:'wall',by:p.type,roof:true,player:true})}if(r.up===r.T&&r.up)G.emit('say',pick(UP),3)}}
    for(let i=this.honk.length;i--;){const h=this.honk[i];if(this.t<h.t)continue;this.honk.splice(i,1);if(h.say)G.emit('say',h.say,2.6);else if(!h.v.gone)G.emit('horn',h.v)}
    for(let i=this.fly.length;i--;)if(this.air(this.fly[i],dt))this.rest(this.fly[i]);
    if(this.down.length&&(this.n=(this.n+1)%60)===0)for(let i=this.down.length;i--;){const o=this.down[i];if(Math.hypot(o.x0-p.pos.x,o.z0-p.pos.z)<75)continue;this.down.splice(i,1);this.back(o)}
    if((this.lieT=(this.lieT||0)-dt)<0){this.lieT=.5;for(const o of W.extra)if(Math.abs(o.tip||0)>.5)this.upright(o)}
    if(!L.length)return;let near=L[0];for(const b of L)if(Math.abs(b.x-p.pos.x)+Math.abs(b.z-p.pos.z)<18){near=p.pos;break}this.near.at(near.x,near.z,dt);for(let i=L.length;i--;){const b=L[i];if(b.v?.gone||b.o&&!W.extra.includes(b.o)){this.drop(b,i);continue}this.move(b,dt)}
    this.k=(this.k|0)+1;for(let i=0;i<L.length;i++)if((i+this.k&1)===0&&Math.hypot(L[i].vx,L[i].vz)>.3)this.chain(L[i],i);
    for(let i=L.length;i--;){const b=L[i];if(b.v){this.sync(b);b.v.lie=b.roll.a;b.v.lift=b.roll.rise;if(b.still>1.3&&!b.roll.a&&!b.roll.w){b.still=.4;if(this.home(b))this.drop(b,i);else if(++b.tries>12){b.v.loose=null;b.v.lie=0;L.splice(i,1);G.traffic.leave(b.v,99)}}}else{this.write(b);if(b.still>.5&&!b.roll.w&&!b.roll.up){L.splice(i,1);b.o.body=null;b.o.set=null;W.dirty=true}}}}
  // what lies on its side or roof is not left there: put right while nobody looks, or people push it up again
  upright(o){const G=this.G,p=this.p.pos,s=SPECS[Vehicles.type(this.w.obj[o.k].name)],dx=o.x-p.x,dz=o.z-p.z,d=Math.hypot(dx,dz),c=G.cam.matrixWorld.elements,seen=d<14||d<60&&-(o.x-c[12])*c[8]-(o.z-c[14])*c[10]>0;o.lieT=(o.lieT||0)+.5;if(o.body?.roll.up)return;if(!seen){if((o.out=(o.out||0)+.5)<3)return;o.tip=o.lieT=o.out=0;const b=o.body;if(b){b.roll.a=b.roll.w=0;this.write(b)}else this.w.dirty=true;return}
    o.out=0;if(s.two||o.lieT<8||o.body&&Math.hypot(o.body.vx,o.body.vz)>.2)return;o.lieT=0;const b=this.free(o,this.asRec(o));b.roll.w=0;b.roll.lift(1.5);b.still=0;if(d<30)G.emit('say',pick(UP),3)}
  drop(b,i){this.list.splice(i,1);if(b.v){b.v.loose=null;b.v.lie=0}if(b.o)b.o.body=null}
  move(b,dt){const W=this.w,S=this.near.solid,p=this.p,two=b.v?b.v.two:b.hw<.4,V=Math.hypot(b.vx,b.vz);if(b.pin>0)b.pin-=dt;b.t+=dt;const f=Math.sin(b.h),e=Math.cos(b.h);let v=b.vx*f+b.vz*e,u=b.vx*e-b.vz*f;const lie=Math.abs(b.roll.a)>.7,kv=(lie?5:b.v?4.5:b.tow?.35:2.6)*dt,ku=(lie?5:7)*dt;v-=clamp(v,-kv,kv);u-=clamp(u,-ku,ku);b.w-=clamp(b.w,-3.2*dt,3.2*dt);b.w*=Math.exp(-1.2*dt);b.vx=f*v+e*u;b.vz=e*v-f*u;
    // a car standing across its direction of travel turns into it
    const x=b.x,z=b.z,y=b.o?b.o.y:b.v.y;if(V>.01||b.w){b.h+=b.w*dt;b.x+=b.vx*dt;b.z+=b.vz*dt;const g=W.height(b.x,b.z,y+.45);if(g===null||Math.abs(g-y)>.6||W.cliff(b.x,b.z,g)>W.cliff(x,z,y)){b.x=x;b.z=z;b.vx=b.vz=0;b.w*=.5;b.pin=.2}else if(Math.hypot(b.x-this.near.x,b.z-this.near.z)>this.near.R){b.x=x;b.z=z;b.vx=b.vz=b.w=0}   // too far off to know its walls: it just stops
      if(b.o&&g!==null&&Math.abs(g-y)<=.6)b.o.y+=(g-b.o.y)*Math.min(1,16*dt);
      if(S){const r=Math.min(b.hw,b.hl)*.95,n=b.hl>3?3:2;for(let i=0;i<n;i++){const o=(b.hl-r)*(1-2*i/(n-1)),q=this.q;q.x=b.x+Math.sin(b.h)*o;q.z=b.z+Math.cos(b.h)*o;const X=q.x,Z=q.z;if(!S.collide(q,r,y+.5))continue;const dx=q.x-X,dz=q.z-Z,l=Math.hypot(dx,dz);if(l<1e-5)continue;const nx=dx/l,nz=dz/l,rx=X-b.x-nx*r,rz=Z-b.z-nz*r,vn=(b.vx+b.w*rz)*nx+(b.vz-b.w*rx)*nz,a=rz*nx-rx*nz,k=1/b.m+a*a/b.I;b.x+=Math.sign(dx)*Math.min(Math.abs(dx),.3);b.z+=Math.sign(dz)*Math.min(Math.abs(dz),.3);b.pin=.12;if(vn<0){const J=-1.15*vn/k;b.vx+=nx*J/b.m;b.vz+=nz*J/b.m;b.w+=a*J/b.I;if(vn<-3)this.G.life?.puff?.(X-nx*r,y+.5,Z-nz*r,'spark',5),this.G.emit('crash',{x:X,y:y+.5,z:Z,nx,nz,force:clamp(-vn/13,0,1),hard:-vn,material:'wall',type:b.v?.type||b.o?.type,player:false})}}}}
    if(S)this.rails(b,S,y,dt);
    if(b.roll.keep&&b.roll.lying)b.roll.t=0;b.roll.step(dt,b.v?(b.roll.two?1.6:4.5):2.4);b.still=V<.12&&Math.abs(b.w)<.1?b.still+dt:0}
  // railings and other thin low walls: the whole body, tilted as it is, stays on its own side. What leans over the top may do so
  rails(b,S,y,dt){const R=b.roll,c=Math.cos(R.a),n=Math.sin(R.a),up=R.rise,f=Math.sin(b.h),e=Math.cos(b.h),w=R.two&&!R.a?b.hw:R.wid/2,reach=b.hl+R.hgt+.3;let sx=0,sz=0,m=0,end=null;for(const L of S.near(b.x,b.z))for(const q of L.polys){if(q.h>1.6||q.v.length!==8||q.x0>b.x+reach||q.x1<b.x-reach||q.z0>b.z+reach||q.z1<b.z-reach)continue;let B=q.thin;if(B===undefined){const v=q.v,a=Math.hypot(v[2]-v[0],v[3]-v[1]),d=Math.hypot(v[4]-v[2],v[5]-v[3]),i=a>d?0:2;B=q.thin=Math.min(a,d)>.5?null:{x:(v[0]+v[2]+v[4]+v[6])/4,z:(v[1]+v[3]+v[5]+v[7])/4,h:Math.atan2(v[i+2]-v[i],v[i+3]-v[i+1]),hl:Math.max(a,d)/2,hw:Math.min(a,d)/2,vx:0,vz:0,w:0,pin:1,m:1,I:1}}if(!B)continue;
      // how far the body reaches to the right and left below the top of the railing
      const T=q.y+q.h-y;if(T<.1)continue;let lo=9,hi=-9,pr=0,ph=0;for(let i=0;i<5;i++){const X=i===1||i===2?w:-w,Y=i===2||i===3?R.hgt:0,rr=X*c+Y*n,h=Y*c-X*n+up;if(i&&(h<T)!==(ph<T)){const x=pr+(rr-pr)*(T-ph)/(h-ph);lo=Math.min(lo,x);hi=Math.max(hi,x)}if(h<T){lo=Math.min(lo,rr);hi=Math.max(hi,rr)}pr=rr;ph=h}if(hi<=lo)continue;
      const o=(lo+hi)/2,A=this.lean_||={};A.x=b.x-e*o;A.z=b.z+f*o;A.h=b.h;A.hl=b.hl;A.hw=(hi-lo)/2+.03;const h=touch(A,B);if(!h)continue;
      // out on the side where the wheels are, or past the end of the row
      let nx=Math.cos(B.h),nz=-Math.sin(B.h),d=h.d;if(Math.abs(h.nx*nx+h.nz*nz)>.7||d>.35){const k=(b.x-B.x)*nx+(b.z-B.z)*nz<0?-1:1;nx*=k;nz*=k;const as=Math.sin(b.h),ac=Math.cos(b.h);d=A.hl*Math.abs(as*nx+ac*nz)+A.hw*Math.abs(ac*nx-as*nz)+B.hw-((A.x-B.x)*nx+(A.z-B.z)*nz)}else{/* the end of a panel: only if no panel stands across */if(!end||d>end[2])end=[h.nx,h.nz,d];continue}
      const rx=h.x-b.x,rz=h.z-b.z,vn=(b.vx+b.w*rz)*nx+(b.vz-b.w*rx)*nz;if(vn<0){const a=rz*nx-rx*nz,J=-1.1*vn/(1/b.m+a*a/b.I);b.vx+=nx*J/b.m;b.vz+=nz*J/b.m;b.w+=a*J/b.I;if(vn<-3){this.G.life?.puff?.(h.x,y+.7,h.z,'spark',5);this.G.emit('crash',{x:h.x,y:y+.7,z:h.z,nx,nz,force:clamp(-vn/13,0,1),hard:-vn,material:'metal',type:b.v?.type||b.o?.type,player:false})}}
      // several panels of one row push the same way: only the deepest counts
      if(sx*nx+sz*nz<-.2){/* railings on both sides and no room to lie: up again */if(R.lying&&!R.up)R.lift(.6)}if(d>m){m=d;sx=nx;sz=nz}}if(!m&&end){[sx,sz,m]=end;const v=b.vx*sx+b.vz*sz;if(v<0){b.vx-=sx*v;b.vz-=sz*v}}if(m>0){const k=Math.min(m,.02+7*dt);b.x+=sx*k;b.z+=sz*k;b.pin=.12;b.still=0}}
  // a loose thing runs into others: rows of parked bikes go down like dominoes
  chain(a,n){const W=this.w,G=this.G;if(this.list.length>14)return;const fin=(b,k)=>{if(k>2.5)G.emit('crash',{x:H.x,y:(a.o||a.v).y+.5,z:H.z,nx:H.nx,nz:H.nz,force:clamp(k/13,0,1),hard:k,material:'metal',type:a.v?.type||a.o?.type,player:false})};
    for(const b of this.list)if(b!==a){const h=touch(a,b);if(h){const k=knock(a,b,h);part(a,b,h);if(k>.8)b.roll.trip(b.vx*Math.cos(b.h)-b.vz*Math.sin(b.h),this.tall(a));b.still=0;fin(b,k)}}
    for(const v of G.traffic?.list||[]){if(v.loose||v===a.v||v.fade<.5||Math.abs(v.x-a.x)+Math.abs(v.z-a.z)>14)continue;const b=this.asBody(v),h=touch(a,b);if(h){const k=knock(a,b,h);this.hitCar(v,b,a,false);fin(b,k)}}
    const go=o=>{if(o.body||!this.light(o)||Math.abs(o.x-a.x)+Math.abs(o.z-a.z)>a.hl+4)return;const b=this.asRec(o),h=touch(a,b);if(h){const k=knock(a,b,h);if(k){this.hitRec(o,b,a);fin(b,k)}}};
    for(let i=W.extra.length;i--;)go(W.extra[i]);for(const o of this.near.recs)if(!W.taken.has(o.id))go(o);this.p.smash.slide(a,touch,knock)}
}
