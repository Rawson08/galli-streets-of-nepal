// The driver's hands and feet beside the steering: horn, gears, clutch. What is where comes from controls.js.
// tick = 60 times a second with the driving; ride() bends the rider's pose seen from outside; inside() moves the arms and levers of the driver's place (cockpit.js).
import * as THREE from 'three';
import {Honk} from './honk.js';
import {Doors} from './doors.js';
import {Switches} from './switches.js';
import {boxOf} from './drivetrain.js';
import {controls,KITS,GATE,BACK} from './controls.js';
const TURN=new THREE.Matrix4().set(1,0,0,0, 0,0,1,0, 0,-1,0,0, 0,0,0,1);   // as in cockpit.js
const V=(...a)=>new THREE.Vector3(...a),damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt)),ease=k=>k*k*(3-2*k),v1=V(),v2=V(),v3=V(),X=V(),Y=V(),Z=V(),q1=new THREE.Quaternion,q2=new THREE.Quaternion,m1=new THREE.Matrix4,e1=new THREE.Euler;
export class Hands{
  constructor(P){this.p=P;this.G=P.G;const G=this.G;this.honk=new Honk(G);this.sw=new Switches(this);this.doors=new Doors(G);this.t=0;this.on=false;this.downT=-9;this.upT=9;this.taps=0;this.flash=0;
    // each 0..1: hk = hand at the horn, hp = pressing it, sk = hand at the lever, cl = clutch, fk = left foot at the lever or pedal, tw = left grip turned
    this.hk=this.hp=this.sk=this.cl=this.fk=this.tw=0;this.gx=this.gy=0;this.busy=0;this.dir=1;this.was={g:0,s:0,back:false};this.L={w:0};this.R={w:0};this.wL=V();this.wR=V();this.thumb=0;
    G.on('horn',v=>{if(!v||v===P)this.press()});/* the conductor of a bus taps on the body: once for stop, twice for go */const tap=(at,g=.8)=>setTimeout(()=>G.sound?.shot?.('thud',g,1.7),at);G.on('pickup',k=>{if(k==='bus'){tap(500);tap(720)}});this.stopTap=()=>tap(0,.7);
    G.on('mode',()=>{this.on=false;this.busy=0;this.was.g=0;this.was.back=false});
    G.on('settings',(k,v)=>{if(!k||k==='manual')this.manual=!!(k?v:v?.manual)});this.manual=!!G.settings?.manual}
  get c(){return controls(this.p.type)}
  get dt(){return this.G.sound?.dt}
  // is an old auto under him, with a rubber bulb? The number plate decides, so it stays the same one
  get horn(){const c=this.c;return c.horn}
  // can he change gears in this one?
  get geared(){const s=this.p.spec;return !!s&&!!boxOf(this.p.type)?.[1]}
  // what the gear display shows
  get sign(){const D=this.dt;if(!D||!this.geared)return'';return this.p.v<-.25?'R':D.shiftT>0?'-':''+(D.gear+1)}
  // ---- horn
  held(){const I=this.G.input,k=I?.keys,h=I?.hold;return !!(k&&(k.KeyG||k.KeyH)||h?._horn||(I?.gpWas&8))||this.pin}
  // pin: held by a script (the tests)
  press(pin){if(pin===false){this.pin=false;return}const s=this.p.spec;if(!s||s.kind==='heli')return;if(pin){this.pin=true;if(!this.on)return this.G.emit('horn')}const t=this.t;if(t-this.downT<.42&&s.kind!=='cycle')this.wink();this.on=true;this.downT=t}
  wink(){this.flash=.55;this.G.emit('flash')}
  // ---- gears by hand
  shift(d){const D=this.dt;if(!D||!this.manual||!D.R||!this.p.spec)return;D.ask=d}
  tick(dt){this.t+=dt;this.honk.tick(dt);this.sw.tick(dt);this.doors.tick(dt);const p=this.p,s=p.spec,D=this.dt,W=this.was,up=(k,v)=>this[k]=damp(this[k],v,v>this[k]?16:11,dt);this.flash=Math.max(0,this.flash-dt);if(!s||s.kind==='heli'){this.on=false;return}
    const bus=s.kind==='bus'||s.kind==='van'?this.G.jobs?.goal:null,inn=!!(bus?.in>0);if(inn&&!this.inn&&bus.wait>1)this.stopTap();if(inn!==this.inn)this.doors.board(inn&&Math.abs(p.v)<1.2);this.inn=inn;
    // the engine starts: he kicks or presses, the body shakes until it runs
    const st=D&&D.E&&!D.E.elec&&!D.dead&&s.kind!=='cycle'&&D.t<D.wait;this.ks=damp(this.ks||0,st&&this.c.kick==='kick'&&D.t%.42<.24?1:0,20,dt);if(st&&D.t>.12){p.srV+=Math.sin(this.t*61)*(s.two?.5:.30)*dt*14;this.shake=.35}else if(this.shake>0){this.shake-=dt;p.srV+=Math.sin(this.t*48)*this.shake*dt*10}
    const c=this.c;if(this.on&&t_(this)&&!this.held()){this.on=false;this.G.sound?.horns?.off()}
    const pulse=this.on&&(c.horn==='bulb'||c.horn==='bell')?((this.t-this.downT)%(c.horn==='bell'?.36:.54))<(c.horn==='bell'?.16:.27):this.on;up('hk',this.on?1:0);this.hp=damp(this.hp,pulse&&this.hk>.45?1:0,pulse?30:18,dt);
    if(!D)return;D.manual=this.manual;const T=D.shiftT>0,g=D.gear,back=p.v<-.25;
    if(T&&!W.s){this.dir=D.dir;this.busy=.42;/* the push goes away: he nods, and is pressed back when it returns */p.spV+=(s.two?.12:s.len>6?.2:.17)*(D.dir>0?1:.45)*(this.manual?1.25:1)}if(!T&&W.s){p.spV-=(s.two?.1:.13)*(this.G.ctl.gas>.1?1:.3);this.busy=.38}W.s=T;
    if(back!==W.back){W.back=back;this.busy=.7}this.busy-=dt;const lever=c.shift&&D.E&&!D.E.elec,at=lever&&(T||this.busy>0||D.soon>0);
    up('sk',at&&c.shift==='stick'?1:0);this.cl=damp(this.cl,lever&&(T||back!==W.b2&&this.busy>.35)?1:0,T?32:14,dt);W.b2=this.busy>.35?W.b2:back;this.fk=damp(this.fk,at&&c.shift!=='twist'?1:0,14,dt);this.tw=damp(this.tw,T&&c.shift==='twist'?this.dir:0,T?22:9,dt);
    const still=Math.abs(p.v)<.3&&!(this.G.ctl.gas>.05),G=back?BACK:still&&g===0?[0,0]:GATE[Math.min(g,4)],u=T?1-D.shiftT/D.T:1,mid=T&&u<.45;this.gx=damp(this.gx,mid?this.gx*.5+G[0]*.5:G[0],15,dt);this.gy=damp(this.gy,mid?0:G[1],T?24:12,dt)}
  // ---- seen from outside. H, F = hands and feet in the world, S = the frame they are given in
  ride(R,S,s){const c=this.c,H=R.hand,F=R.foot,p=this.p,at=(q,x,y,z)=>S.localToWorld(q.set(x,y,z)),seat=s.seat;const G=R.grips,Wr=R.wrists;G.L=G.R=null;Wr.L=Wr.R=null;R.thumb=0;if(s.kind==='heli'||p.tricks?.stand>.5&&s.two&&this.hk<.02&&this.fk<.02)return;
    const hk=ease(this.hk),hp=this.hp;this.wear(s,S);
    if(hk>.01){if(c.horn==='bell'&&p.b){const b=p.b;b.gL.localToWorld(v1.set(-.04,.05,.085));H.L.lerp(v1,hk);G.L=.75;R.thumb=hk*(.3+.7*hp)}
      else if(c.horn==='thumb'){/* the thumb reaches in from the grip: the hand turns a little about the bar */R.thumb=hk*(.4+.6*hp);at(v1,-.022*hk,-.004*hp,-.006*hk);at(v2,0,0,0);H.L.add(v1.sub(v2));G.L=1-.3*hk;R.elbowL=.35*hk}
      else if(c.horn==='bulb'){at(v1,seat.g[2]-.105,seat.g[1]+.085,seat.g[0]-.10);H.L.lerp(v1,hk);G.L=1-.45*hk+.45*hp*hk;Wr.L=this.wL.set(-.3,-.35,1)}
      else if(c.horn==='cord'){at(v1,-(seat.h[2]-.24),seat.h[1]+1.0-.07*hp,seat.h[0]+.32);H.L.lerp(v1,hk);G.L=1.05;Wr.L=this.wL.set(-.05,.55,.8)}
      else{const o=p.veh?.helm;if(o)o.parent.localToWorld(v1.copy(o.position));else at(v1,-(seat.h[2]),seat.g[1],seat.g[0]);at(v2,0,.02,-.085+.03*hp);at(X,0,0,0);v1.add(v2).sub(X);H.R.lerp(v1,hk);G.R=1-.8*hk;Wr.R=this.wR.set(.1,.75,.75)}}
    const sk=ease(this.sk)*(1-(c.horn==='cord'?hk:0));if(sk>.01&&seat){const big=s.len>6,x=c.knob;if(x)at(v1,-x[2],x[1],x[0]);else at(v1,-(big?seat.h[2]-.33:Math.max(0,seat.h[2]-.33)),seat.h[1]+(big?.22:.14),seat.h[0]+(big?.36:.30));at(v2,-this.gx*.035,0,this.gy*.045);at(X,0,0,0);v1.add(v2).sub(X);H.L.lerp(v1,sk);G.L=1-.25*sk;Wr.L=this.wL.set(-.05,-.5*sk-.05,1)}
    const w=this.sw;
    // hand brake: the left hand goes down between the seats and pulls
    if(w.hb>.02&&seat&&!s.two){at(v1,-Math.max(0,seat.h[2]-.30),seat.h[1]+.02+.10*w.hb,seat.h[0]+.12);H.L.lerp(v1,ease(w.hb));G.L=1.1;Wr.L=this.wL.set(0,.1,1)}
    // the window is down: his elbow lies on the door
    if(w.win>.02&&seat){R.elbowR=1.6*w.win;R.elbowU=1.15*w.win}
    // a cyclist shows with his arm where he goes, the other hand holds on
    if(s.kind==='cycle'){this.arm=damp(this.arm||0,w.blink,9,1/60);const k=Math.abs(this.arm);if(k>.02&&hk<.3){const q=this.arm>0?'L':'R',m=this.arm>0?1:-1;at(v1,m*.82,1.36,-.02);H[q].lerp(v1,ease(Math.min(1,k)));G[q]=1-.75*k;const W=q==='L'?this.wL:this.wR;Wr[q]=W.set(1*k,-.1,.35*(1-k)+.05)}}
    if(this.ks>.01&&s.two){at(v1,-.10*this.ks,.16-.34*this.ks,-.10*this.ks);at(v2,0,0,0);F.R.add(v1.sub(v2))}
    // feet: the left one taps the lever of a motorbike, or goes down on the clutch
    if(c.shift==='foot'&&this.fk>.01&&!(p.still>.5)){const u=this.cl;at(v1,0,(this.dir>0?-.03+.07*u:.035-.06*u)*this.fk,.085*this.fk);at(v2,0,0,0);F.L.add(v1.sub(v2));if(G.L===null)G.L=1}
    else if(c.shift==='stick'&&seat){at(v1,0,-.035*this.cl+.05*(1-this.cl)*this.fk,.075*this.cl);at(v2,0,0,0);F.L.add(v1.sub(v2))}
    if(!s.two&&seat){const b=this.G.ctl.brake>.05&&p.v>.3?1:0;this.fb=damp(this.fb||0,b,14,1/60);at(v1,.075*this.fb,.02*this.fb,(this.G.ctl.gas>.05?.03:0)*(1-this.fb)+.02*this.fb);at(v2,0,0,0);F.R.add(v1.sub(v2))}
    if(this.cl>.02&&(c.shift==='foot'||c.shift==='twist')){/* fingers on the clutch lever */G.L=(G.L??1)*(1-.35*Math.sin(Math.min(1,this.cl)*Math.PI))}
    if(Math.abs(this.tw)>.01)Wr.L=this.wL.set(-.05,-.15-.55*this.tw,1)}
  squash(o){const q=this.hp*ease(this.hk);o.scale.set(1-.05*q,1-.42*q,1+.12*q)}
  // an old auto wears its horn outside as well
  wear(s,S){const c=this.c,on=c.horn==='bulb'&&s.seat&&!this.G.cockpit?.on;if(on&&!this.own){const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.42,metalness:.35});this.own=new THREE.Group;this.own.rotation.y=-Math.PI/2;this.own.add(new THREE.Mesh(join(horn_()),m),new THREE.Mesh(join(ball_()),m));S.add(this.own)}if(!this.own)return;this.own.visible=on;if(on){const g=s.seat.g;this.own.position.set(g[2]-.115,g[1]+.05,g[0]);this.squash(this.own.children[1])}}
  // ---- in the driver's place. Pieces of its model that move are cut out of it once
  fit(kit,k,mat){const D=KITS[k.name=kit]||{};k.parts={};for(const n in D.parts||{}){const[from,a,b,o]=D.parts[n],m=k.scene.getObjectByName(from);const g=m&&piece(m,(p,q)=>[0,1,2].every(i=>p[i]>=a[i]&&q[i]<=b[i]));if(!g)continue;const h=new THREE.Group;h.position.fromArray(o);const q=new THREE.Mesh(g,m.material);q.position.set(-o[0],-o[1],-o[2]);q.frustumCulled=false;q.renderOrder=-3;q.receiveShadow=true;h.add(q);m.parent.add(h);k.parts[n]=h}
    this.sw.fit(k,k.scene);
    if(D.cord)k.parts.cord=cord(D,mat,k);
    if(D.bulb&&k.steer){const b=k.scene.getObjectByName('base'),at=D.bulb;k.parts.horn=hang(k,join(horn_(),b),mat,k.steer,at);k.parts.ball=hang(k,join(ball_(),b),mat,k.steer,at)}}
  inside(k,s){const c=this.c,D=KITS[k.name]||{},L=this.L,R=this.R,st=k.parts?.stick;L.w=R.w=0;L.tw=0;if(st)st.rotation.set(this.gx*.10,0,-this.gy*.12);
    this.sw.inside(k);const cord=k.parts?.cord;if(cord){cord.visible=c.horn==='cord';cord.position.y=-.075*this.hp*this.hk}
    const hk=ease(this.hk),ball=k.parts?.ball,on=(q,p,Y_,Z_)=>{const m=q.m??=new THREE.Matrix4;Y.copy(Y_);Z.copy(Z_).addScaledVector(Y,-Y.dot(Z_)).normalize();X.crossVectors(Y,Z);m.makeBasis(X,Y,Z);m.setPosition(p)};this.thumb=0;
    if(ball){k.parts.horn.visible=ball.visible=c.horn==='bulb';this.squash(ball)}
    if(hk>.01){if(c.horn==='thumb')this.thumb=hk*(.45+.55*this.hp);else if(c.horn==='bell'){/* the hand slides along the bar to the bell */this.thumb=hk*(.3+.7*this.hp);L.w=hk;const m=L.m??=new THREE.Matrix4,g=k.gL;g.updateMatrix();m.copy(g.parent.matrix).multiply(g.matrix).multiply(TURN);m.elements[12]+=m.elements[0]*-.078+.03;m.elements[13]+=m.elements[1]*-.078+.008;m.elements[14]+=m.elements[2]*-.078}
      else if(c.horn==='bulb'&&ball){L.w=hk;v1.set(-.058,.0,0);ball.parent.localToWorld(v1);k.scene.worldToLocal(v1);on(L,v1,v2.set(-.35,.95,-.1).normalize(),v3.set(1,.2,.15))}
      
      else if(c.horn==='palm'&&k.steer){/* flat on the middle of the wheel, fingers up */const S=k.steer;Y.set(0,1,0).applyQuaternion(S.userData.q);Z.set(0,1,0).addScaledVector(Y,-Y.y).normalize();Z.z-=.25;Z.addScaledVector(Y,-Y.dot(Z)).normalize();X.crossVectors(Y,Z);R.w=hk;R.m??=new THREE.Matrix4;R.m.makeBasis(X,Y,Z);v1.copy(S.position).addScaledVector(Y,.022-.024*this.hp).addScaledVector(Z,.066);R.m.setPosition(v1)}
      else if(c.horn==='cord'&&D.cord){L.w=hk;const m=L.m??=new THREE.Matrix4;X.set(0,-1,0);Y.set(-.35,0,-1).normalize();Z.crossVectors(X,Y);m.makeBasis(X,Y,Z);m.setPosition(D.cord[0],D.cord[1]-.075*this.hp+.004,D.cord[2])}}
    if(this.sk>.01&&D.knob&&!(L.w>0)){L.w=ease(this.sk);const m=L.m??=new THREE.Matrix4;v1.fromArray(D.knob);if(st){st.updateMatrix();v1.sub(st.position).applyQuaternion(st.quaternion).add(st.position)}X.set(.1,.1,-1).normalize();Y.set(-.25,1,.1);Y.addScaledVector(X,-X.dot(Y)).normalize();Z.crossVectors(X,Y);m.makeBasis(X,Y,Z);m.setPosition(v1.addScaledVector(Y,.012))}
    const hb=this.sw.hb;if(hb>.02&&k.name==='car'&&!(L.w>.5&&this.hk>.1)){L.w=Math.max(L.w,ease(hb));const m=L.m??=new THREE.Matrix4;X.set(-.95,-.25-.3*hb,0).normalize();Y.set(-.2,1,-.25);Y.addScaledVector(X,-X.dot(Y)).normalize();Z.crossVectors(X,Y);m.makeBasis(X,Y,Z);m.setPosition(.23,.60+.07*hb,-.02)}
    L.tw=this.tw*.55+(this.cl*(c.shift==='foot'?.12:0))}
}
// at least a moment, so that a tap can be seen and heard
const t_=h=>h.t-h.downT>.15;
// the triangles of a mesh that hang together and pass a test become a mesh of their own (the same points, another index). ok gets the corners of each loose piece, seen through m if given
export function piece(o,ok,m){const g=o.geometry,P=g.attributes.position,I=g.index.array,n=P.count,F=new Int32Array(n),v=new THREE.Vector3,find=i=>{while(F[i]!==i)i=F[i]=F[F[i]];return i},W=new Float32Array(n*3),at=new Map;for(let i=0;i<n;i++){F[i]=i;v.fromBufferAttribute(P,i);if(m)v.applyMatrix4(m);const a=m?[v.z,v.y,-v.x]:[v.x,v.y,v.z];W.set(a,i*3);const k=Math.round(a[0]*1e3)+','+Math.round(a[1]*1e3)+','+Math.round(a[2]*1e3),q=at.get(k);if(q===undefined)at.set(k,i);else F[i]=find(q)}
  for(let i=0;i<I.length;i+=3){const x=find(I[i]);F[find(I[i+1])]=x;F[find(I[i+2])]=x}const C=new Map;for(let i=0;i<I.length;i++){const r=find(I[i]);let c=C.get(r);if(!c)C.set(r,c=[[9,9,9],[-9,-9,-9]]);for(let k=0;k<3;k++){const x=W[I[i]*3+k];if(x<c[0][k])c[0][k]=x;if(x>c[1][k])c[1][k]=x}}
  const T=new Set;for(const[r,c]of C)if(ok(c[0],c[1]))T.add(r);if(!T.size)return null;const A=[],B=[];for(let i=0;i<I.length;i+=3)(T.has(find(I[i]))?B:A).push(I[i],I[i+1],I[i+2]);g.setIndex(A);const h=new THREE.BufferGeometry;for(const k in g.attributes)h.setAttribute(k,g.attributes[k]);h.setIndex(B);return h}
// small things made here: geometry and colour of each piece, joined to one mesh. For the driver's place (kit) with its own attributes, else with plain vertex colours
function join(L,kit){const p=[],n=[],c=[],I=[],u=[],m=[],g=new THREE.BufferGeometry;let U=[.5,.5];if(kit){const a=kit.geometry.attributes.uv,M=kit.geometry.attributes._m;for(let i=0;i<M.count;i++)if(Math.round(M.getW(i)*15)===0){U=[a.getX(i),a.getY(i)];break}}
  for(const[q,col,r=.6,metal=0,kd=0]of L){const o=p.length/3;p.push(...q.attributes.position.array);n.push(...q.attributes.normal.array);for(let j=0;j<q.attributes.position.count;j++){if(kit){u.push(...U);c.push(...col.map(Math.sqrt),1);m.push(r,metal,0,kd/15)}else c.push(...col)}for(const i of q.index.array)I.push(i+o)}
  const F=(k,a,z)=>g.setAttribute(k,new THREE.Float32BufferAttribute(a,z));F('position',p,3);F('normal',n,3);if(kit){F('uv',u,2);F('_c',c,4);F('_m',m,4)}else F('color',c,3);g.setIndex(I);return g}
const hang=(k,g,mat,par,at)=>{const o=new THREE.Mesh(g,mat),w=new THREE.Group,h=new THREE.Group;o.frustumCulled=false;o.renderOrder=-3;h.position.set(...at);w.add(o);h.add(w);par.add(h);return w};
// the pull cord of a bus: a string from the roof with a wooden grip and a red tassel
function cord(D,mat,k){const[x,y,z]=D.cord,H=D.roof-y;return hang(k,join([[new THREE.CylinderGeometry(.004,.004,H,5).translate(0,H/2,0),[.75,.70,.55]],[new THREE.CylinderGeometry(.013,.015,.09,10),[.55,.30,.12]],[new THREE.ConeGeometry(.024,.08,8).translate(0,-.085,0),[.80,.10,.14]]],k.scene.getObjectByName('base')),mat,k.scene,[x,y,z])}
// a horn with a rubber ball: brass trumpet ahead (+x), ball towards the driver. The ball is what is squeezed
const horn_=()=>{const tin=[.72,.50,.16],a=[[0,.007],[.05,.009],[.09,.016],[.115,.030],[.125,.040]].map(([y,r])=>new THREE.Vector2(r,y));return[[new THREE.LatheGeometry(a,18).rotateZ(-Math.PI/2),tin,.28,.9],[new THREE.TorusGeometry(.024,.0065,8,20).rotateX(Math.PI/2).translate(.022,-.012,0),tin,.28,.9],[new THREE.CylinderGeometry(.011,.011,.02,10).rotateZ(Math.PI/2).translate(-.008,0,0),tin,.3,.9]]},
  ball_=()=>[[new THREE.SphereGeometry(.034,16,12).scale(1.35,1,1).translate(-.058,0,0),[.022,.02,.02],.55,0,6]];
