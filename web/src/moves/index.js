// Everything the player does on foot beyond plain walking: this part is fetched after the start (public/moves.js) and becomes G.moves.
import {Puppet,N,HIP,BODY,SPINE,HEAD,HAND,FOOT,FP,stand} from './puppet.js';
import {Loco} from './loco.js';
import {roll,getUp,rollC,upC} from './falls.js';
import {Swim} from './swim.js';
import {Act} from './act.js';
import {Holds} from './holds.js';import {Umbrella} from './umbrella.js';
import {Climb} from './climb.js';
import {Ride} from './ride.js';
import {Clips} from './clips.js';
import {More} from './more.js';
const TURNS=[BODY,BODY+1,BODY+2,HEAD,HEAD+1,HEAD+2,FP,FP+1,FP+2,FP+3],PI=Math.PI,wrap=a=>((a+PI)%(2*PI)+2*PI)%(2*PI)-PI;
export default class Moves{
  constructor(G){this.G=G;this.pl=G.player;this.pup=new Puppet(this.pl.rider);this.clips=new Clips('data/moves.bin');this.loco=new Loco(this);this.swim=new Swim(this);this.act=new Act(this);this.holds=new Holds(this);this.climb=new Climb(this);this.ride=new Ride(this);this.more=new More(this);this.umb=new Umbrella(this);this.swims=true;this.tp=stand();this.cur=this.pup.p;this.off=new Float32Array(N);this.fade=this.fade0=this.asked=0;this.state='';this.hands=0;this.busy=false;this.head=false;G.on('land',i=>{this.hit=i.speed});/* other clothes on a body of another build: its measures are taken again */G.on('build',()=>{const c=this.pup.p;this.pup=new Puppet(this.pl.rider);this.pup.p.set(c);this.cur=this.pup.p;this.cut(.2)});G.on('mode',()=>{this.act.on=this.climb.s=this.pl.aboard=null;this.busy=false})}
  // three turns say the same thing in two ways: take the one that is nearer to b, or he would spin on his way there
  same(c,b,o){const x=wrap(PI-c[o]),y=wrap(c[o+1]+PI),z=wrap(c[o+2]+PI),d=(u,v,w)=>Math.abs(wrap(u-b[o]))+Math.abs(wrap(v-b[o+1]))+Math.abs(wrap(w-b[o+2]));if(d(x,y,z)<d(c[o],c[o+1],c[o+2])){c[o]=x;c[o+1]=y;c[o+2]=z}}
  // the pose now becomes the pose to come within sec seconds, without a jump
  cut(sec){this.asked=Math.max(this.asked,sec)}
  step(f,v){this.G.emit('step',{x:f.x,y:f.y,z:f.z,foot:f.i,speed:v,surface:this.surface(f),force:Math.min(1,.25+v/8)})}
  surface(f){const w=this.G.world,r=this.G.river;return this.pl.roof?'roof':(this.pl.wade||0)>.02||r?.has?.(f.x,f.z)&&r.depth(f.x,f.z)>.02?'water':w.isPaved(f.x,f.z)?'tar':'dirt'}
  // the first thing player.walk asks: true = this part moves him now
  drive(dt,c){if(this.act.on){this.act.tick(dt,c);return true}const C=this.climb;if(C.s||C.begin(dt,c)){if(C.s)C.tick(dt,c);return true}return false}
  // in the water, pushing against a bank, a rock or a wall that can be climbed
  bank(c){const P=this.pl,m=Math.hypot(c.x,c.y);if(m<.35)return false;const a=c.cam+Math.atan2(-c.x,c.y),s=Math.sin(a),q=Math.cos(a),W=P.near.world,wy=Number.isFinite(P.water)?P.water:P.pos.y+1.35,roof=P.onRoof;let hit=null;
    for(let d=.15;d<=.95;d+=.08){const g=P.support(P.pos.x+s*d,P.pos.z+q*d,wy+1.35,W);if(g>wy-.3){const g2=P.support(P.pos.x+s*(d+.45),P.pos.z+q*(d+.45),wy+1.6,W);if(g2>g-.4&&g2<g+.55&&!W.inside(P.pos.x+s*(d+.45),g2+1,P.pos.z+q*(d+.45)))hit={x:P.pos.x+s*(d-.03),y:Math.max(g,g2),z:P.pos.z+q*(d-.03),h:a};break}}P.onRoof=roof;if(!hit)return false;
    const up=hit.y-wy;this.G.emit('grab',{x:hit.x,y:hit.y,z:hit.z,surface:'bank',force:.4});return this.act.start('up',hit,up>.7?.85:.7,up>.7?.12:up>.2?.26:.36)}
  // is there water to dive into under the way he flies?
  deep(){const P=this.pl,R=this.G.river;if(!R?.depth)return false;const t=Math.min(1.6,(P.vy+Math.sqrt(P.vy*P.vy+25*Math.max(.2,P.alt)))/12.5),x=P.pos.x+P.vx*t,z=P.pos.z+P.vz*t;const d=R.has(x,z)&&P.alt>.9?R.depth(x,z):0;return d>1.2&&d}
  // called by player.animate for every picture on foot; true = drawn. was: did we draw the last one?
  animate(dt,was){const P=this.pl,R=P.rider,L=this.loco,p=this.tp;let s_='';if(P.mode!=='walk'&&!(P.mode==='fall'&&P.high<=60))return false;const air=P.air||P.mode==='fall';if(air&&(this.dT=(this.dT||0)-dt)<0){this.dT=.1;const d=this.deep();if(d&&!this.dv)this.head=d>1.8&&Math.hypot(P.vx,P.vz)>.8;this.dv=d}if(!air)this.dv=false;
    const K=this.clips,job=P.posing&&this.G.jobs?.street?.busy;if(this.landT>0&&((this.landT-=dt)<=0||air||P.v>.6||Math.hypot(this.G.ctl.x,this.G.ctl.y)>.25))this.landT=0;
    const s=this.act.on?'act':this.climb.s?this.climb.s:P.swim>.5?'swim':P.tumble>0?'roll':P.stun>0?'up':air?this.dv?'dive':'air':job?'job':this.landT>0?'land':'walk',old=this.state;
    if(!was||s!==old){if(s==='roll'){this.T0=Math.max(.3,P.tumble);this.flat=P.stun>P.tumble+.2;this.back=this.flat&&!!P.wreck&&this.spill==='back';this.landT=0}else if(s==='up')this.T0=Math.max(.5,P.stun);else if(s==='job')this.jT=0}
    if(!was){R.blend(.2);this.pup.take();R.act.idle?.setEffectiveWeight(0);R.look=0;this.fade=this.asked=0;L.old=null;this.state=s}
    else if(s!==old){if(s==='air'){L.lead=L.ph<.5?1:0;this.cut(.16)}else if(s==='roll')this.cut(.09);else if(s==='up')this.cut(.2);else if(s==='swim')this.cut(old==='walk'?.6:.35);else if(s==='job')this.cut(.3);else if(s==='act')this.cut(.16);else if(s==='dive')this.cut(.2);else if(old==='swim'){this.cut(.5);L.old=null}else if(old==='air'||old==='dive'){const h=this.hit||4;L.land(h);if(h>4.4&&P.v<.8&&s==='walk'&&K.has('land')&&!P.roof){this.landT=.95;this.T0=.95;s_='land'}this.hit=0;this.cut(.12)}else{if(s==='walk')L.from(this.cur);this.cut(old==='land'?.3:.24)}this.state=s_||s}
    if(this.state==='land'){L.still=0;K.at('land',.1+(1-this.landT/this.T0)*.95,p);L.look(p,dt,.6);return this.end(was,dt)}
    if(s==='walk'){L.walk(p,dt);this.swim.after(p,dt);this.ride.gestures(p,dt);this.ride.legBack(p);this.ride.carOut(p);this.more.box(p,dt);this.more.pushing(p,dt);this.umb.pose(p,dt)}else if(s==='air'){L.air(p,dt);this.umb.pose(p,dt)}else{if(s!=='sit'||!this.climb.soft||this.climb.t>this.climb.T)L.old=null;L.still=0;if(s==='swim')this.swim.draw(p,dt);else if(s==='dive')this.swim.dive(p,dt,this.head);else if(s==='act')this.act.draw(p);else if(this.climb.s)this.climb.draw(p,dt);else if(s==='job')this.seat(p,job,this.jT+=dt);else if(s==='roll'){const k=1-P.tumble/this.T0;K.has('roll')?rollC(K,p,k,this.flat,this.back):roll(p,k)}else{const k=1-P.stun/this.T0;K.has('getup')?upC(K,p,k):getUp(p,k)}}
    return this.end(was,dt)}
  end(was,dt){if(!was)this.cur.set(this.tp);this.show(dt);return true}
  // on a bench or a chair behind him: down, and then he sits. b.back = how far behind his feet it is
  seat(p,b,t){const K=this.clips,A=K.t.sitIn,e=k=>k<=0?0:k>=1?1:k*k*(3-2*k),z=Math.max(0,(b.back||.6)-.27);if(t<A.T)K.at('sitIn',t,p);else{K.at('sit',t,p);const k=e((t-A.T)/.4);if(k<1){const q=this.tq??=new Float32Array(N);K.at('sitIn',A.T,q);for(let i=0;i<N;i++)p[i]=q[i]+(p[i]-q[i])*k}}
    const h=e((t-.1)/.5);for(const o of[HIP,HAND,HAND+3])p[o+2]-=z*h;for(const i of[0,1]){const k=(t-(i?.22:.02))/.26;p[FOOT+i*3+2]-=z*e(k);if(k>0&&k<1)p[FOOT+i*3+1]+=.07*Math.sin(PI*k)}p[HEAD+1]+=Math.sin(t*.45)*.5*e((t-1.5)/1.5)}
  show(dt){const p=this.tp,c=this.cur,o=this.off;if(this.asked){for(const i of[BODY,SPINE,HEAD])this.same(c,p,i);for(let i=0;i<N;i++)o[i]=c[i]-p[i];for(const i of TURNS)o[i]=wrap(o[i]);this.fade=this.fade0=this.asked;this.asked=0}
    if(this.fade>0){this.fade-=dt;const k=Math.max(0,this.fade/this.fade0),w=k*k*k*(k*(6*k-15)+10);for(let i=0;i<N;i++)c[i]=p[i]+o[i]*w}else c.set(p);
    this.pup.apply(c);this.umb.show();this.pl.rider.mixIn(dt)}
  tick(dt){const P=this.pl,C=this.G.camera;/* seen through his own eyes, standing: the feet step round after the look */if(C.view==='first'&&C.mode!=='free'&&P.mode==='walk'&&!P.air&&P.v<.1&&!this.busy&&!this.climb.s&&!(P.stun>0)){const d=wrap(C.heading-P.h);if(Math.abs(d)>.9)this.round=true;if(this.round){P.h+=Math.max(-3.6,Math.min(3.6,d*6))*dt;if(Math.abs(d)<.12)this.round=false}}else this.round=false;this.more.tick(dt);this.umb.tick(dt);if(P.mode==='walk'||P.mode==='fall')this.holds.tick();if(P.roof&&P.mode==='walk'&&!this.busy&&P.v>.1){const b=this.holds.block(P.pos.x,P.pos.z,P.pos.y+.4,.28);if(b){P.pos.x+=b.x;P.pos.z+=b.z}}if(this.climb.s&&C.mode!=='free'&&!this.G.ctl.dragging&&C.idle>1&&C.view!=='first')C.camH+=wrap(P.h-C.camH-C.yaw)*Math.min(1,1.4*dt);if(P.mode==='walk'&&P.swim>.5&&!this.busy&&this.G.camera.mode!=='free'&&(this.bT=(this.bT||0)-dt)<0){this.bT=.1;this.bank(this.G.ctl)}}
  frame(dt){this.climb.frame(dt)}
}
