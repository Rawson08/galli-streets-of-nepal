// On foot in deep water: over about 1.2 m the player floats, crawls or treads water, the current carries him, and he can wade out at any bank.
// Sets on G.player for moves.js, sound.js and others: swim 0/1, swimV (m/s over the water), wade (m of water at the feet), water (height of the surface), under (m the head is below it), rapid 0..1.
// Also brings vehicles that were left in deep water back to the bank.
const clamp=(v,a,b)=>v<a?a:v>b?b:v,sm=(a,b,v)=>{v=clamp((v-a)/(b-a),0,1);return v*v*(3-2*v)},wrap=a=>((a+Math.PI)%6.28319+6.28319)%6.28319-Math.PI,F={x:0,z:0};
export const DEEP=1.2,SHALLOW=1.05,DRAFT=1.35;
export class Swim{
  constructor(R){this.R=R;this.on=false;this.t=0;this.dry=0;this.wet=new WeakMap;this.st=(dt,c)=>this.step(dt,c);this.ps=(p,dt)=>this.pose(p,dt)}
  attach(G){this.G=G;G.on('land',e=>{if(this.R.depth(e.x,e.z)>DEEP&&!this.G.player.spec){this.start(e.speed||4);this.dry=.3}});G.on('stroke',e=>{if(this.on)this.R.splash(e.x,e.z,.05+.10*(e.force??1),this.vx,this.vz,0,'swim');})}
  // v = how fast he came down
  start(v=0){const G=this.G,p=G.player,R=this.R;if(this.on||p.spec||p.carry)return;const vx=p.vx||0,vz=p.vz||0;if(p.mode!=='walk')p.setMode('walk');const k=v>12?.35:.6;this.vx=vx*k;this.vz=vz*k;this.on=true;p.air=false;p.airT=0;p.vy=p.v=0;p.roof=false;p.tumble=p.stun=0;p.carry=this.st;p.posing=this.ps;p.swim=1;p.swimV=0;this.breath=7;this.down=0;G.ui?.label?.('bJump','Dive');this.x=p.pos.x;this.z=p.pos.z;this.u=Math.max(0,R.surf(this.x,this.z)-DRAFT-p.pos.y);this.w=v>2?Math.min(4.2,.9+v*.14):0;this.pt=0;this.push=0;p.rider?.blend?.(.3);
    if(v>2){const s=clamp(v/8,.35,3.4);R.splash(this.x,this.z,s,vx*.3,vz*.3,1,'body');G.camera?.jolt?.(Math.min(.8,v*.03))}}
  stop(){const p=this.G.player;if(!this.on)return;this.on=false;p.swim=p.swimV=p.under=p.rapid=0;this.G.ui?.label?.('bJump','Jump');if(p.carry===this.st)p.carry=null;if(p.posing===this.ps){p.posing=null;p.rider?.blend?.(.35)}}
  // every tick, before anything else of the river
  tick(dt){const G=this.G,p=G.player,R=this.R,x=p.pos.x,z=p.pos.z,d=R.depth(x,z),foot=!p.spec&&(p.mode==='walk'||p.mode==='fall'||p.mode==='chute');this.t+=dt;if(this.dry>0){this.dry-=dt;if(this.on)p.tumble=p.stun=0}
    p.water=d>0?R.surf(x,z):null;p.wade=d>0&&foot?clamp(p.water-p.pos.y,0,d):0;
    if(this.on){if(!foot||p.mode!=='walk'||p.carry!==this.st||Math.hypot(x-this.x,z-this.z)>3&&!G.moves?.busy)this.stop()}
    else if(foot&&!p.carry&&!G.moves?.busy&&d>DEEP&&G.camera?.mode!=='free'){if(p.air){if(p.pos.y<p.water-.25)this.start(Math.max(0,-p.vy))}else if(p.wade>DEEP)this.start(0)}
    if((this.vt=(this.vt||0)-dt)<0){this.vt=1;this.rescue();this.warn(p,d)}}
  // in a storm no ford can be ridden: say so at the bank, with the way to the bridge
  warn(p,d){const R=this.R,s=p.spec,x=p.pos.x,z=p.pos.z;this.said=Math.max(0,(this.said||0)-1);if(!s||this.said||R.rise<.12||d>.6||d<-3||!R.has(x,z)||p.pos.y>R.surf(x,z)+3)return;const a=Math.sin(p.h),b=Math.cos(p.h);let m=d;for(let i=3;i<14;i+=3)m=Math.max(m,R.depth(x+a*i,z+b*i));if(m<.5)return;
    this.said=90;const q=z+243;this.G.ui?.say?.(`The Tinau is too high to ride through. ${Math.abs(q)<40?'Take the bridge right here.':`Take the bridge, ${Math.round(Math.abs(q)/50)*50} m ${q>0?'north':'south'}.`}`,5)}
  // in place of walking
  step(dt,c){const G=this.G,p=G.player,R=this.R,W=p.near.world;if(G.moves?.busy){G.moves.drive?.(dt,c);this.x=p.pos.x;this.z=p.pos.z;if(!G.moves.busy)this.stop();return}if(Math.hypot(p.pos.x-this.x,p.pos.z-this.z)>3)return this.stop();   // put somewhere else: the map, a job
    if(!W.tileAt(this.x,this.z))return;const f=R.flow(this.x,this.z,F),fx=f.x,fz=f.z,fs=Math.hypot(fx,fz),m=Math.min(1,Math.hypot(c.x,c.y));let rx=this.vx-fx,rz=this.vz-fz;
    // jump = dive: under as long as it is held and the breath lasts
    this.push=Math.max(0,this.push-dt*1.4);if(c.jump&&!this.was&&this.push<=0&&this.breath>1){this.push=1;if(R.depth(this.x,this.z)>1.7){this.w=Math.max(this.w,2.6);this.down=.5;R.splash(this.x,this.z,.35,this.vx,this.vz,.5,'body')}}this.was=c.jump;this.down=Math.max(0,this.down-dt);const dn=(c.jump||this.down>0)&&this.u>.05&&!this.spent;if(this.breath<=0)this.spent=true;else if(!c.jump)this.spent=false;this.breath=dn?this.breath-dt:Math.min(7,this.breath+dt*2);const sp=m<.06?0:(c.run?1.75:.55+.85*m)+this.push*.7,k=1-Math.exp(-(m<.06?1.1:2.4)*dt);let a=p.h;if(m>=.06){a=c.cam+Math.atan2(-c.x,c.y);p.h+=wrap(a-p.h)*(1-Math.exp(-4.5*dt))}
    rx+=(Math.sin(a)*sp-rx)*k;rz+=(Math.cos(a)*sp-rz)*k;this.vx=rx+fx;this.vz=rz+fz;const V=Math.hypot(rx,rz),P={x:this.x+this.vx*dt,z:this.z+this.vz*dt},s=R.surf(this.x,this.z),n=W.collide(P,.32,s-.25);if(n){const q=this.vx*n.x+this.vz*n.z;if(q<0){this.vx-=q*n.x;this.vz-=q*n.z}}
    this.x=P.x;this.z=P.z;const s1=R.surf(P.x,P.z),b=R.bed(P.x,P.z);
    // down after a jump, and up again like a cork
    this.w+=((dn?1.15-this.u:-this.u)*5-this.w*2.6)*dt;this.u=Math.max(0,this.u+this.w*dt);const most=Math.max(0,s1-DRAFT-b-.05);if(this.u>most){this.u=most;this.w=Math.min(0,this.w)}if(this.u<=0&&this.w<0)this.w=0;
    const y=Math.max(b,s1-DRAFT-this.u+.03*Math.sin(this.t*1.9));p.pos.set(P.x,y,P.z);p.lastG=y;p.v=p.vy=0;p.vx=this.vx;p.vz=this.vz;p.air=false;p.roof=false;p.alt=0;p.swimV=V;p.under=Math.max(0,this.u-.2);p.rapid=sm(1.3,2.2,fs)*(1-.5*m);if(p.under>.3&&(this.bub=(this.bub||0)-dt)<0){this.bub=.22+Math.random()*.25;R.splash(P.x+(Math.random()-.5)*.5,P.z+(Math.random()-.5)*.5,.07+Math.random()*.06,this.vx,this.vz,0,'swim')}   // bubbles show where he is
    
    if(!G.moves?.swims){const o=this.pt;this.pt+=dt*(2.2+V*2.6);if(V>.45&&Math.floor(o/3.1416)!==Math.floor(this.pt/3.1416)){const q=Math.floor(this.pt/3.1416)&1?.3:-.3;R.splash(P.x+Math.sin(p.h)*.75+Math.cos(p.h)*q,P.z+Math.cos(p.h)*.75-Math.sin(p.h)*q,.09,this.vx,this.vz,0,'swim')}}
    const C=G.camera;if(C&&C.view!=='first'&&m>.06&&!G.ctl.dragging&&C.idle>1.2){const e=wrap(p.h-C.camH-C.yaw);if(Math.abs(e)<2.2)C.camH+=e*Math.min(1,.55*dt)}
    if(s1-b<SHALLOW&&this.u<.15){this.stop();p.pos.y=p.lastG=b}}
  // plain swimming, until moves.js draws it
  pose(p,dt){if(this.G.moves?.swims)return false;const R=p.rider,H=R.hand,E=R.foot,T=p.tilt,o=this.pt,l=this.la=(this.la||0)+(sm(.35,.9,p.swimV)-(this.la||0))*Math.min(1,dt*4),x=1.32*l,py=1.17,q=Math.sin(o),w=Math.cos(o);T.rotation.set(x,0,0,'YXZ');T.position.set(0,py-py*Math.cos(x),-py*Math.sin(x)*.4);p.susp.rotation.set(0,q*.28*l,0);
    R.hip.set(0,.95,0);R.lean=[.04-.05*l,-.05*l,-.05*l,-.05*l,-.2*l,-.35*l];R.grip=.1;R.toe=l*1.1;R.knee.set(.2,.1,1);R.elbow.set(.9,-.5,-.4);R.wrist.set(0,.3+.7*l,.7*(1-l));
    const mix=(a,b)=>a+(b-a)*l;H.L.set(mix(.48+.1*q,.2),mix(1.2,1.45+.52*w),mix(.3+.12*w,.05-.42*q));H.R.set(-mix(.48+.1*q,.2),mix(1.2,1.45-.52*w),mix(.3+.12*w,.05+.42*q));
    const k=Math.sin(o*2.4)*.12;E.L.set(.12,mix(.2+.1*q,.12),mix(.12+.16*w,k));E.R.set(-.12,mix(.2-.1*q,.12),mix(.12-.16*w,-k));R.pose(dt);return true}
  // the nearest dry place with room for something of this size
  bank(x,z,r=1,far=60){const R=this.R,W=this.G.world;for(let q=1;q<far;q+=1.5)for(let k=0;k<24;k++){const a=k*.2618,X=x+Math.sin(a)*q,Z=z+Math.cos(a)*q;if(R.depth(X,Z)>-.25||R.has(X,Z)&&R.depth(X,Z)<-1.6)continue;const y=W.height(X,Z);if(y===null)continue;const P={x:X,z:Z};W.collide(P,r,y+.5);if(Math.hypot(P.x-X,P.z-Z)<.05&&Math.abs((W.height(X+.8,Z)??y)-(W.height(X-.8,Z)??y))<.7&&Math.abs((W.height(X,Z+.8)??y)-(W.height(X,Z-.8)??y))<.7)return{x:X,y,z:Z}}return null}
  // a vehicle left in deep water turns up on the bank: when nobody looks, or after a while anyway
  rescue(){const G=this.G,W=G.world,R=this.R,p=G.player.pos,L=W.extra;if(!L)return;for(const o of L){if(o.x>-48||!String(o.id).startsWith('left')||R.depth(o.x,o.z)<.9){if(this.wet.has(o))this.wet.delete(o);continue}const t=(this.wet.get(o)||0)+1;this.wet.set(o,t);const h=G.camera?.heading??0,dx=o.x-p.x,dz=o.z-p.z,seen=Math.hypot(dx,dz)<70&&dx*Math.sin(h)+dz*Math.cos(h)>-3;if(t<4||seen&&t<14)continue;
      const b=this.bank(o.x,o.z,1.3);if(!b)continue;o.x=b.x;o.y=b.y;o.z=b.z;W.dirty=true;this.wet.delete(o);G.emit('washed',o);if(Math.hypot(b.x-p.x,b.z-p.z)<90)G.ui?.say?.('Some boys pulled your ride out of the river. It is on the bank.',4)}}
}
