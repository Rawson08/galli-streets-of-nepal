// The camera: follows the player (near, far, or from the driver's place), or flies free as a drone.
import * as THREE from 'three';
import {Chase} from './chase.js';
import {Film} from './film.js';
import {Drone} from './drone.js';
const P2=Math.PI*2,clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),wrap=a=>((a+Math.PI)%P2+P2)%P2-Math.PI,damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt)),VIEWS=['chase','far','first'],SKY=['chase','far','down','first'];
export class Camera{
  constructor(G){this.G=G;this.mode='chase';this.view='chase';this.yaw=0;this.pit=.2;this.zoom=1;this.idle=9;this.camH=0;this.first=true;this.d=0;this.pull=0;this.fov=0;this.shake=0;this.t=0;this.tgt=new THREE.Vector3;this.dir=new THREE.Vector3;this.at=new THREE.Vector3;this.fly=new THREE.Vector3;this.fv=new THREE.Vector3;this.fh=0;this.fp=0;this.ty=0;
    // focus = the place the world is loaded around (the player, or the free camera)
    this.chase=new Chase(G,this);this.focus=G.player.pos;G.on('mode',m=>{this.idle=9;if(m==='fall'||m==='chute')this.pit=m==='fall'?.95:.35;else if(this.last==='fall'||this.last==='chute')this.pit=.2;this.last=m});this.film=G.film=new Film(G,this)}
  // dx,dy in screen pixels
  look(dx,dy){if(this.mode==='free'){this.fh-=dx*.0045;this.fp=clamp(this.fp-dy*.004,-1.5,1.3);return}this.yaw=wrap(this.yaw-dx*.0055);this.pit=clamp(this.pit+dy*.004,-.35,1.35);this.idle=0}
  wheel(d){if(this.mode==='free')return;this.zoom=clamp(this.zoom*(1+d*.001),.5,3)}
  reset(){this.yaw=0;this.pit=this.G.player.mode==='fall'?.95:.2;this.idle=9;this.chase.clear()}
  jolt(k){this.shake=Math.max(this.shake,k)}
  nextView(){const L=this.G.heli?.flying?SKY:VIEWS;this.view=L[(L.indexOf(this.view)+1)%L.length];this.first=true;this.yaw=0;this.pit=this.view==='first'?L===SKY?.13:.03:.2;this.G.emit('view',this.view);return this.view}
  get heading(){return this.mode==='free'?this.fh:this.camH+this.yaw}
  // ---- drone
  free(on){const G=this.G;on=on===undefined?this.mode!=='free':!!on;if(on===(this.mode==='free'))return on;if(on){const c=G.cam.position;this.fh=this.heading;this.fp=-.15;this.fly.copy(c);this.fly.y+=1.5;this.fv.set(0,0,0);this.mode='free';this.focus=this.fly;this.hideHead(false)}else{this.craft?.stop();this.mode='chase';this.focus=G.player.pos;this.first=true;this.reset()}G.emit('camera',this.mode);return on}
  // put the player where the drone is: on the ground, or skydiving when it is high up
  dropHere(){if(this.mode!=='free')return false;const G=this.G,p=G.player,w=G.world,{x,y,z}=this.fly,h=this.fh,g=p.support(x,z,y+.3);if(g<-900)return false;if(y-g>25){p.skydive(x,z,y-(w.height(x,z)??g));p.h=h}else{if(p.spec)p.park();p.setMode('walk');const q={x,z},hit=w.collide(q,.35,g+.5);p.place(q.x,q.z,h);if(!hit&&p.onRoof){p.pos.y=p.lastG=g;p.roof=true}p.old.copy(p.pos)}this.free(false);this.camH=h;return true}
  // the drone the player can launch (drone.js) flies with this same camera
  launch(){this.kite??=new Drone(this.G,this);this.kite.launch();return this.kite}
  drone(dt){if(this.craft)return this.craft.frame(dt);const G=this.G,{world:w,ctl:c,cam}=this.G,p=this.fly,g0=w.height(p.x,p.z),alt=Math.max(0,p.y-(g0??0)),sp=(c.run?46:15)*(1+Math.min(alt,500)/110),ch=Math.cos(this.fp),fx=Math.sin(this.fh)*ch,fy=Math.sin(this.fp),fz=Math.cos(this.fh)*ch,k=1-Math.exp(-4.5*dt),v=this.fv;
    v.x+=((fx*c.y-Math.cos(this.fh)*c.x)*sp-v.x)*k;v.y+=((fy*c.y+(c.up||0)*.7)*sp-v.y)*k;v.z+=((fz*c.y+Math.sin(this.fh)*c.x)*sp-v.z)*k;const n=Math.max(1,Math.ceil(v.length()*dt/.6)),B=w.bounds,free=(x,y,z)=>!w.inside(x,y-.4,z);
    for(let i=0;i<n;i++){const s=dt/n,nx=clamp(p.x+v.x*s,B.x0+8,B.x1-8),ny=p.y+v.y*s,nz=clamp(p.z+v.z*s,B.z0+8,B.z1-8);if(free(nx,ny,nz))p.set(nx,ny,nz);else if((G.ctl.up||0)>.3)p.y=ny;else if(free(nx,p.y,nz))p.set(nx,p.y,nz);else if(free(nx,p.y,p.z))p.x=nx;else if(free(p.x,p.y,nz))p.z=nz;else if(!free(p.x,p.y,p.z))p.y+=8*s}
    const g=w.height(p.x,p.z,p.y);p.y=clamp(p.y,g===null?p.y:g+1.3,(g0??0)+1200);cam.up.set(0,1,0);cam.position.copy(p);this.at.set(p.x+fx,p.y+fy,p.z+fz);cam.lookAt(this.at);this.lens(62,dt)}
  lens(add,dt){const{cam}=this.G,f=innerWidth<innerHeight?74:60,want=add>40?f+2:f+add;this.fov=this.fov?damp(this.fov,want,3.5,dt):want;if(Math.abs(cam.fov-this.fov)>.05){cam.fov=this.fov;cam.updateProjectionMatrix()}}
  hideHead(on){const h=this.G.player.rider.j.head;if(on!==this.headless){this.headless=on;h.scale.setScalar(on?.001:1)}const o=this.G.player.outfit,s=this.G.player.spec;/* his scarf would fill the picture there */if(o)o.first=!!(on&&s?.eye&&!s.two)}
  frame(dt){this.t+=dt;this.G.player.frame(dt);this.chase.off();if(this.cine)return this.cine.frame(dt);if(this.film.on)return this.film.frame(dt);if(this.mode==='free'){this.G.cockpit?.hide();return this.drone(dt)}this.follow(dt)}
  // behind the player, or in the driver's place
  follow(dt){const G=this.G,{player:pl,ctl,started}=G,A=pl.seated,s=pl.spec||A?.spec,m=pl.mode,walk=m==='walk'&&!A/* a passenger: ride.js */,sky=m==='fall'||m==='chute',v=Math.abs(A?A.v:pl.v),port=innerWidth<innerHeight,h=A&&this.view!=='first'?A.h:pl.visH;this.idle+=dt;
    if(!started)this.yaw+=dt*.12;else if(!ctl.dragging&&this.idle>(A?7:1.5)&&!walk&&(v>1||s?.kind==='heli')){this.yaw*=Math.exp(-2.4*dt);if(this.view!=='first')this.pit=damp(this.pit,m==='fall'?1.02+.22*clamp(pl.dive,-1,1):m==='chute'?.42-.2*clamp(1-pl.alt/30,0,1):s?.kind==='heli'?G.heli.pit:.2,sky?1.4:.9,dt)}
    // behind the vehicle, looking a little into the turn; on foot it drifts round behind you as you go
    if(!(walk&&started)||this.first&&!walk){const lead=started?clamp(pl.r*.16,-.2,.2)*(s?1:0):0,d=wrap(h+lead-this.camH);this.camH+=this.first?d:d*(1-Math.exp(-(started?this.view==='first'?14:sky?3.2:s?.two?4.6:4:9)*dt))}
    else if(this.first)this.camH=h-this.yaw;else if(!ctl.dragging&&this.idle>1.2&&v>1.2){const d=wrap(h-this.camH-this.yaw);if(Math.abs(d)<2.2)this.camH+=d*Math.min(1,.75*Math.min(v/4,1.2)*dt)}
    this.shake=Math.max(0,this.shake-dt*2.2);const wide=sky?m==='fall'?6+22*clamp(-pl.vy/75,0,1)**1.5:6:s?14*Math.min(1,(v/26)**1.3)+(pl.boost||0):v>4?3:0;
    if(this.view==='first'&&started&&!(m==='fall'))return this.inside(dt,wide);this.G.cockpit?.hide();this.hideHead(false);if(this.show>0)this.arrive(dt);if(this.view==='down'&&this.G.heli?.flying)return this.below(dt);this.chase.frame(dt,s,m,v,port,wide);this.first=false}
  // the first three seconds: from low at his side round behind him. Any key or touch ends it at once
  come(){if(this.view==='first'||matchMedia('(prefers-reduced-motion:reduce)').matches)return;this.show=1;const end=()=>{for(const e of['pointerdown','keydown','touchstart','wheel'])removeEventListener(e,end,true);if(this.show>0)this.show=Math.min(this.show,.001)};this.ended=end;for(const e of['pointerdown','keydown','touchstart','wheel'])addEventListener(e,end,true)}
  arrive(dt){const quick=this.show<=.001;if(quick){const k=Math.exp(-9*dt);this.yaw*=k;this.pit=.2+(this.pit-.2)*k;this.zoom=1+(this.zoom-1)*k;if(Math.abs(this.yaw)<.02){this.show=0;this.zoom=1}return}
    this.show-=dt/3;if(this.show<=.001){this.ended();this.show=0;this.yaw=0;this.pit=.2;this.zoom=1;return}const k=this.show*this.show*(3-2*this.show);this.idle=0;this.yaw=1.3*k;this.pit=.2-.17*k;this.zoom=1-.22*k}
  // straight down over the rotor, for landing: ahead is up in the picture
  below(dt){const{player:p,cam}=this.G,h=p.visH,H=17+Math.min(9,this.G.heli.agl*.25),s=Math.sin(h),c=Math.cos(h);cam.position.set(p.vis.x-s*4.5,p.vis.y+H,p.vis.z-c*4.5);this.camH=h;this.at.set(p.vis.x+s*1.2,p.vis.y,p.vis.z+c*1.2);cam.up.set(s,0,c);cam.lookAt(this.at);cam.up.set(0,1,0);this.lens(2,dt);this.first=false}
  // from the driver's place, or over the bonnet
  inside(dt,wide){if(this.G.cockpit?.view(this,dt,wide)){this.hideHead(false);return}const{player:pl,cam}=this.G,s=pl.spec,E=this.G.moves?.climb.eye(dt),a=this.heading+(E?.a||0),p=cam.position,pit=this.pit+(E?.p||0),q=Math.cos(pit);const fly=s?.kind==='heli';if(!s||s.two||fly||s.eye){const e=s?.eye||pl.eye||[.14,pl.mode==='chute'?1.66:1.64,0];p.set(-e[2],e[1]+(E?.u||0),e[0]-(E?.b||0));pl.susp.localToWorld(p);this.hideHead(true)}else{const L=s.len/2;p.set(0,s.kind==='car'||s.kind==='van'?s.hgt*.7+.12:s.kind==='auto'?1.25:s.hgt*.66,s.kind==='car'?L*.42:L+.12);pl.susp.localToWorld(p);this.hideHead(false)}
    const roll=s?.two?pl.lean*.45:fly?pl.roll*.85:s?pl.roll*.5+pl.sr*.6:0;p.y+=Math.sin(this.t*61)*this.shake*this.shake*.1;this.at.set(p.x+Math.sin(a)*q,p.y-Math.sin(pit+(s?.kind==='tractor'?.3:s?.kind==='auto'&&s.eye?.31:0))-(s?pl.pitch*.6:0),p.z+Math.cos(a)*q);cam.up.set(0,1,0);cam.lookAt(this.at);cam.rotateZ(-roll);this.lens(fly&&wide<41?wide+10:wide,dt);this.first=false;this.d=0}
}
