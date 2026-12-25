// Plants give way. Bushes bend and are pressed flat, young trees snap at the foot, middle ones come down only before something heavy or fast, big ones stand and only shake.
// What counts is the height of each single plant (its kind and its size). A tree that lies there can be pushed and driven over, is carried off the road after a while and is back when nobody looks.
// Drawn by trees.js in the place the plant always had: tl = {a,dx,dz: how far it leans and where to; ox,oy,oz: how far its foot has moved; f: how flat it is}
import {KINDS,SMALL,SPREAD} from './trees_kinds.js';
import {touch} from './crash.js';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],ALL=[...KINDS,...SMALL],SOFT=new Set(['boug','hedge','shrub','kans','ball','thuja','weed']),HEAVY=2800;
const HOLY=['fulbari','buddha','temple','mandir','masjid','obelisk','fort','hospital'],CALL=['Arre, the tree!','Baba! Mind the branches!','That tree gave good shade, bhai.','Who drives like that? A whole tree!'],LIFT=['Haiste... hoste! Off the road with it.','Ek, dui, tin... carry it to the side!'];
// height above the ground at which it stops, how hard it is to break (J at 4 m, 8 m)
const E4=.5*1200*3.2**2,E8=.5*1200*13**2;
export class Fell{
  constructor(p){this.p=p;this.G=p.G;this.w=p.w;p.w.logs=[];this.near=[];this.move=new Set;this.down=[];this.x=this.z=1e9;this.t=0;this.n=0;this.rt=0;this.box={x:0,z:0,h:0,hl:1,hw:1}}
  get T(){return this.w.trees}
  // height and half width of one plant, and what it is: 0 only rustles, 1 bush, 2 young, 3 middle, 4 stands
  size(p){if(p.H)return p;const g=this.T.sets?.[p.k]?.geometry,n=ALL[p.k];if(g&&!g.boundingBox)g.computeBoundingBox();const b=g?.boundingBox;p.H=(b?b.max.y:6)*p.s*p.q;p.w=(SPREAD[n]||(b?Math.min(b.max.x-b.min.x,b.max.z-b.min.z)/2:.6))*p.s;
    p.c=n==='creeper'||n==='clump'?0:SOFT.has(n)?1:n==='peepal'?4:n==='banana'||p.H<=4.5?2:p.H<=8?3:4;if(p.c===2||p.c===3){const L=this.G.landmarks?.places,k=L&&HOLY.some(i=>L[i]&&Math.hypot(L[i].x-p.x,L[i].z-p.z)<L[i].R);if(k)p.c=4}return p}
  posts(p){const W=this.w,L=[];for(const t of W.near(p.x,p.z))for(const o of t.obj)if(o.id==='g'+p.i||W.obj[o.k].name.startsWith('tree_')&&Math.abs(o.x-p.x)<.3&&Math.abs(o.z-p.z)<.3)L.push(o);return L}
  look(x,z){if(--this.n>0&&(x-this.x)**2+(z-this.z)**2<9)return;this.n=20;this.x=x;this.z=z;const T=this.T,L=this.near,R=22;L.length=0;if(!T?.ready)return;const add=p=>{if(!p.gone&&Math.abs(p.x-x)<R&&Math.abs(p.z-z)<R)L.push(this.size(p))};
    for(let a=Math.floor((x-R)/32);a<=Math.floor((x+R)/32);a++)for(let b=Math.floor((z-R)/32);b<=Math.floor((z+R)/32);b++){const l=T.cells.get((a+500)*1000+b+500);if(l)for(const p of l)add(p)}for(const t of this.w.near(x,z))for(const o of t.obj)if(o.pl)add(o.pl)}
  // speed (m/s) from which this vehicle brings it down
  need(p,s,M){if(p.c===2){if(s.two)return s.kind==='cycle'?99:7*clamp(p.H/4,.55,1.15);return M>=HEAVY?.02:5.5*clamp(Math.sqrt(1200/M),.75,1.7)*clamp(p.H/4,.55,1.1)}
    return p.c!==3||s.two?99:M>=HEAVY?7*clamp(Math.sqrt(6000/M),.7,1.25)*clamp(p.H/8,.6,1):16.7*clamp(Math.sqrt(1200/M),.8,1.7)*clamp(p.H/8,.65,1)}
  // ---- once per step of driving, after he has moved and before walls are asked. true = he is off his bike
  drive(dt){const P=this.p,s=P.spec,A=this.p.crash.me;P.crash.wood=false;if(!this.T?.ready||P.aloft)return false;const q=P.pos,f=Math.sin(P.h),e=Math.cos(P.h),lat=P.u||0;this.look(q.x,q.z);const M=s.mass+(s.two?70:0),hl=s.len/2,hw=s.two?.32:s.wid/2,V=Math.hypot(P.v,lat),sg=P.v<0?-1:1,ux=V>.05?(f*P.v+e*lat)/V:f*sg,uz=V>.05?(e*P.v-f*lat)/V:e*sg;let off=false;
    for(const p of this.near){if(p.down||p.gone)continue;const dx=p.x-q.x,dz=p.z-q.z,al=dx*f+dz*e,la=dx*e-dz*f,a=Math.max(0,Math.abs(al)-hl),b=Math.max(0,Math.abs(la)-hw),d=Math.hypot(a,b);if(d>p.w+.4&&d>1||Math.abs(p.y-q.y)>1.6)continue;
      if(p.c<2){if(p.c&&d<p.w*.75)this.press(p,ux,uz,V,M,s,b,dt);else if(d<p.w+.25&&V>1.5)this.shake(p,ux,uz,.07,V*.05,2);continue}
      const r=p.r??=Math.max(.28*p.s,...this.posts(p).map(o=>.35*o.s*1.42+Math.hypot(o.x-p.x,o.z-p.z)))+.1;let down=false;
      // a truck that keeps pushing gets a middle one down in the end
      if(p.c===3&&M>=HEAVY&&d<r+.4&&b<.2&&P.crash.gasNow>.2&&V<2.5){p.push=this.t-(p.pushT??-9)<.4?(p.push||0)+dt:0;p.pushT=this.t;p.lean=Math.max(p.lean||0,p.push*.12);this.tilt(p);this.move.add(p);down=p.push>1.1}
      if(d>r&&!down){if(d<Math.min(p.w,1)&&V>2.5&&p.H<5)this.shake(p,ux,uz,.02,.2,1);continue}
      // from which side: ahead or behind, or along his flank
      const side=d>0?b>a:hl-al*sg>V*dt+.35&&hw-Math.abs(la)<.2,vn=side?Math.abs(lat*Math.sign(la)>0?lat:0):al*sg>0?Math.abs(P.v):0;if(vn<this.need(p,s,M)&&!down){P.crash.wood=true;if(vn>.8){this.shake(p,ux,uz,clamp(vn*.011,.01,.13)*(p.c===4?.35:1),clamp(vn/9,.15,1),clamp(vn*2.2,3,20));if(p.c===3)p.lean=Math.min(.2,(p.lean||0)+vn*M*1.2e-6);if(vn>4)this.birds(p)}continue}
      if(this.fall(p,ux,uz,Math.max(vn,.6))){const v0=P.v,E=p.c===2?E4*(p.H/4)**2:E8*(p.H/8)**2;P.v=sg*Math.sqrt(Math.max(.12*v0*v0,v0*v0-2*E/M));const hard=p.c===2?clamp(vn*.34,1.2,3.4)*(M>=HEAVY?.6:1):vn*(M>=HEAVY?.45:.75);P.crash.bang({x:p.x,y:q.y+.6,z:p.z,nx:-ux,nz:-uz,hard,other:{prop:true,name:'tree'}});
        if(s.two){if(vn>10){P.throwOff('side',f*P.v,e*P.v);off=true;break}const k=Math.random()<.5?1:-1;P.v=v0*.5;P.r+=k*2.6;P.input+=k*.9}}}
    if(off)return true;
    // over or against one that lies there
    if(this.down.length){A.x=q.x;A.z=q.z;A.h=P.h;A.hl=hl;A.hw=hw;for(const p of this.down){const g=p.log;if(g.a<1||Math.abs(p.tl.oy+p.y-q.y)>1.6)continue;const h=touch(A,this.boxOf(p));if(!h){g.in=0;continue}const two=s.two,mid=p.c===3,c=two?mid?4:1.8:M<HEAVY?mid?2.6:.7:mid?.5:.15;if(V>.3){P.v*=Math.exp(-c*dt);const k=Math.min(1,(mid?3:7)*dt)*Math.min(1,M/600);g.vx+=(ux*V*.8-g.vx)*k;g.vz+=(uz*V*.8-g.vz)*k;const s2=(h.x-g.cx)*g.dz-(h.z-g.cz)*g.dx,w=clamp((ux*g.dz-uz*g.dx)*Math.sign(s2||0)*0+((h.x-g.cx)*g.dx+(h.z-g.cz)*g.dz)*(ux*g.dz-uz*g.dx)*.5,-1.2,1.2);g.wy+=(w-g.wy)*k;g.quiet=0;this.move.add(p)}
        if(!g.in&&V>1.5){this.G.emit('bump',clamp(V*.35,1.5,5));P.spV-=clamp(V*.03,.05,.35);this.sound('rustle',p.x,p.z,.5);this.leaves(p,6);if(two&&V>6){const k=Math.random()<.5?1:-1;P.r+=k*1.6;P.input+=k*.6}}g.in=1}}
    return false}
  boxOf(p){const g=p.log,B=this.box;B.x=g.cx;B.z=g.cz;B.h=Math.atan2(g.dx,g.dz);B.hl=p.H*.43;B.hw=Math.min(.9,.15+p.w*.3);return B}
  // ---- on foot: how much of his speed is left
  walk(){const P=this.p,q=P.pos;if(!this.T?.ready||P.air)return 1;this.look(q.x,q.z);let k=1;const v=Math.hypot(P.vx,P.vz),ux=v>.1?P.vx/v:0,uz=v>.1?P.vz/v:0;
    for(const p of this.near){if(p.gone||Math.abs(p.y-q.y)>1.4)continue;const dx=p.x-q.x,dz=p.z-q.z,d=Math.hypot(dx,dz);if(p.down){const g=p.log,al=clamp((q.x-g.x)*g.dx+(q.z-g.z)*g.dz,0,p.H*.9);if(g.a>1&&Math.hypot(q.x-g.x-g.dx*al,q.z-g.z-g.dz*al)<.35+p.w*.3*al/p.H)k=Math.min(k,.6);continue}
      if(p.c===1&&d<p.w*.8+.1){k=Math.min(k,p.H<.6?.8:.52);if(v>.4){const t=this.tilt(p);t.to=Math.max(t.to||0,.34);t.dx=ux;t.dz=uz;this.move.add(p);this.brush(p,.35,1)}}else if(d<Math.min(p.w,.6)+.15&&v>1&&p.H<4.5&&p.c<4)this.shake(p,ux,uz,.02,.14,Math.random()<.3?1:0)}return k}
  tilt(p){return p.tl||(p.tl={a:0,dx:1,dz:0,ox:0,oy:0,oz:0,f:0,to:0,amp:0,ph:0})}
  brush(p,g,n){if(this.t<(p.rt||0))return false;p.rt=this.t+.4+Math.random()*.2;this.sound('rustle',p.x,p.z,g);if(n)this.leaves(p,n);return true}
  shake(p,ux,uz,amp,g,n){if(this.t<(p.st||0))return;p.st=this.t+.5;const t=this.tilt(p);if(t.a<.05){t.dx=ux;t.dz=uz}t.amp=Math.max(t.amp,amp);t.ph=0;this.move.add(p);this.brush(p,clamp(g,.1,1),n)}
  // a vehicle in a bush: b = how far beside the wheels its middle is
  press(p,ux,uz,V,M,s,b,dt){const P=this.p,t=this.tilt(p);if(V>.2){t.dx=ux;t.dz=uz}t.to=Math.max(t.to,b>0?.5:1.15*clamp(M/250,.55,1));if(b<=0&&V>.3)t.f=Math.max(t.f,Math.min(1,t.f+dt*6)*(s.two?.55:1));this.move.add(p);if(V>.5){P.v*=Math.exp(-(s.two?1.25:M<HEAVY?.4:.06)*Math.min(1,p.H/1.1+.2)*dt);this.brush(p,clamp(.25+V*.05,.2,.9),clamp(V*1.2,3,10)|0)}}
  // ---- it comes down in the direction u
  fall(p,ux,uz,v){const W=this.w,T=this.T,c=rnd(-.22,.22),dx=ux*Math.cos(c)+uz*Math.sin(c),dz=uz*Math.cos(c)-ux*Math.sin(c);if(this.down.length>=(this.G.q.low?5:9)){const o=this.down.filter(o=>o.log.quiet>2).sort((a,b)=>Math.hypot(b.x-this.x,b.z-this.z)-Math.hypot(a.x-this.x,a.z-this.z))[0];if(!o)return false;this.grow(o)}
    // what stops the player there: the map's own trunk or the one trees.js put up
    p.ids=this.posts(p).map(o=>o.id);for(const d of p.ids)W.taken.add(d)
    const t=this.tilt(p);t.dx=dx;t.dz=dz;t.a=Math.max(.05,t.a);p.down=1;p.log={x:p.x,z:p.z,dx,dz,a:t.a,w:clamp(v*.55/p.H*2,.5,2.6),vx:dx*v*.16,vz:dz*v*.16,wy:0,t:0,quiet:0,end:1.45,cx:p.x,cz:p.z};this.rest(p);this.down.push(p);this.move.add(p);T.card(p);
    this.sound('crack',p.x,p.z,p.c===3?1:.7);this.brush(p,1,0);this.leaves(p,p.c===3?22:14);this.birds(p);this.G.emit('treefall',p);const G=this.G,o={x:p.x+dx*p.H*.5,y:p.y,z:p.z+dz*p.H*.5,force:.45,hard:3,material:'wood',player:false};G.crowd?.shock?.(o);if(this.t>(this.said||0)&&(G.crowd?.list||[]).some(q=>Math.hypot(q.x-p.x,q.z-p.z)<16)){this.said=this.t+12;G.emit('say',pick(CALL),2.6)}return true}
  // how far it can lie down here: on the slope of the ground, or against a wall
  rest(p){const g=p.log,W=this.w,y0=W.height(g.x,g.z,p.y+.6)??p.y,L=p.H*.8,y1=W.height(g.x+g.dx*L,g.z+g.dz*L,y0+1)??y0;let end=Math.PI/2-Math.atan2(clamp(y1-y0,-1.5,1.5),L)-Math.asin(clamp(p.w*.32/p.H,0,.4));for(let d=.6;d<p.H*.95;d+=.5)if(W.inside(g.x+g.dx*d,y0+1.2,g.z+g.dz*d)){end=Math.min(end,Math.asin(clamp(d/p.H,.1,1)));break}g.end=clamp(end,.12,1.75);g.y=y0;g.cx=g.x+g.dx*p.H*.45;g.cz=g.z+g.dz*p.H*.45}
  // new = it comes up again before his eyes
  grow(p,young){const i=this.down.indexOf(p);if(i>=0)this.down.splice(i,1);for(const d of p.ids||[])this.w.taken.delete(d);p.ids=null;p.down=0;p.log=p.tl=null;p.lean=0;this.move.delete(p);if(young){this.tilt(p).g=.04;this.move.add(p)}this.T.card(p);this.T.pose(p);this.jam()}
  // the list the drivers look at: those that lie still on or near a road
  jam(){const L=this.w.logs;L.length=0;for(const p of this.down){const g=p.log;if(g.a<1||g.quiet<.4||g.free)continue;const o=p.jam||={half:[0,0],x:0,z:0,c:1,n:0,s:1};o.half[0]=p.H*.46;o.half[1]=p.c===3?.55:.4;o.x=g.cx;o.z=g.cz;o.c=g.dx;o.n=-g.dz;o.y=g.y;L.push(o)}}
  // ---- once per step
  tick(dt){this.t+=dt;if(this.t>(this.mk||4)&&!this.buf?.crack){/* both sounds are made ahead, one at a time, not at the moment they are needed */const S=this.G.sound;this.mk=this.t+1.5;if(S?.live&&S.ac)(this.buf||={})[this.buf.rustle?'crack':'rustle']=this.make(S.ac,this.buf.rustle?'crack':'rustle')}if(this.move.size)for(const p of this.move)if(this.sway(p,dt))this.move.delete(p);
    if((this.k=(this.k|0)+1)%30===0&&this.down.length){const q=this.p.pos,G=this.G,c=G.cam.matrixWorld.elements;for(const p of[...this.down]){const g=p.log,d=Math.hypot(g.x-q.x,g.z-q.z);g.t+=.5;const seen=d<9||d<60&&-(g.x-c[12])*c[8]-(g.z-c[14])*c[10]>-2;
        if(d>95||g.t>150&&(!seen||d>45)){this.grow(p);continue}if(g.t>240&&d>6&&!(G.traffic?.list||[]).some(v=>Math.hypot(v.x-p.x,v.z-p.z)<v.hl+1.5)){this.grow(p,true);continue}
        if(g.a>=1&&!g.free&&!g.haul&&g.t>(p.c===3?32:22)&&g.quiet>1&&this.w.isPaved(g.cx,g.cz)){/* carried to the side */let best=null;for(const s of[1,-1])for(let k=1;k<15;k+=.5){const x=g.cx+g.dz*s*k,z=g.cz-g.dx*s*k;if(this.w.inside(x,g.y+.6,z)||Math.abs((this.w.height(x,z,g.y+.5)??99)-g.y)>.6)break;if(!this.w.isPaved(x,z)){if(!best||k<best.k)best={s,k};break}}if(best){g.haul=best.k+.5;g.hs=best.s;this.move.add(p);if(d<35)G.emit('say',pick(LIFT),3)}else if(g.t>45)g.free=1}}this.jam()}
    if(this.k%8===0){const H=this.G.heli;if(H?.flying&&!H.down){const q=this.p.pos;this.look(q.x,q.z);for(const p of this.near)if(!p.down&&p.c>1&&Math.hypot(p.x-q.x,p.z-q.z)<p.w+5.2&&Math.abs(p.y+p.H*.7-q.y-2.6)<p.H*.35+.6){this.brush(p,.7,3);this.shake(p,1,0,.03,.4,2)}}}}
  // one picture of its movement; true = still again
  sway(p,dt){const t=p.tl;if(!t)return true;const g=p.log;let still=false;
    if(g){if(g.a<g.end-.001||g.w>0){g.w+=1.5*9.8/p.H*Math.sin(Math.max(.06,g.a))*dt;g.a+=g.w*dt;if(g.a>=g.end){g.a=g.end;const w=g.w;g.w=0;if(w>.7){g.w=-w*.16;g.a-=.002;if(!g.hit){g.hit=1;const x=g.cx,z=g.cz,k=clamp(p.H/8,.3,1);this.sound('thud',x,z,k);this.brush({x,z,H:p.H,w:p.w,y:g.y},.8,0);this.leaves(p,p.c===3?16:9);this.G.life?.puff?.(x,g.y+.2,z,'dust',5);if(Math.hypot(x-this.p.pos.x,z-this.p.pos.z)<12)this.G.camera?.jolt?.(.25*k)}}}else if(g.w<0){/* a small bounce */}}
      if(g.haul>0){const d=Math.min(g.haul,.9*dt);g.haul-=d;g.x+=g.dz*g.hs*d;g.z-=g.dx*g.hs*d;g.quiet=0;if(g.haul<=0)g.free=0;this.rest(p);g.a=Math.min(g.a,g.end)}
      const V=Math.hypot(g.vx,g.vz);if(V>.02||Math.abs(g.wy)>.02){const x=g.x+g.vx*dt,z=g.z+g.vz*dt,cx=x+g.dx*p.H*.45,cz=z+g.dz*p.H*.45,y=this.w.height(cx,cz,g.y+.6);if(y===null||Math.abs(y-g.y)>.9||this.w.inside(cx,y+.6,cz)||this.w.inside(x,g.y+.6,z)){g.vx=g.vz=g.wy=0}else{const c=Math.cos(g.wy*dt),s=Math.sin(g.wy*dt),X=g.dx*c+g.dz*s,Z=g.dz*c-g.dx*s;/* it turns about its middle */g.x=cx-X*p.H*.45;g.z=cz-Z*p.H*.45;g.dx=X;g.dz=Z;const a=g.a>=g.end-.01;this.rest(p);if(a)g.a=g.end}const k=Math.max(0,1-5*dt/Math.max(V,.01));g.vx*=k;g.vz*=k;g.wy*=Math.exp(-4*dt);g.quiet=0}else{g.vx=g.vz=g.wy=0;g.quiet+=dt}
      t.a=g.a;t.dx=g.dx;t.dz=g.dz;t.ox=g.x-p.x;t.oz=g.z-p.z;t.oy=g.y-p.y+Math.sin(g.a)*.06;still=g.quiet>1&&g.a>=g.end-.003&&!(g.haul>0)}
    else{const lean=p.lean||0;if(p.lean)p.lean=lean<.004?0:lean*Math.exp(-dt/40);t.amp*=Math.exp(-2.1*dt);t.ph+=dt*clamp(16/Math.sqrt(p.H+1),4,11);t.b=t.b||0;t.b+=((t.to||0)-t.b)*Math.min(1,(t.to>t.b?14:2.6)*dt);if(!t.to||t.b>t.to-.05)t.to=t.f>.3?Math.min(1,t.f*.9):0;if(t.g<1)t.g=Math.min(1,t.g+dt/5);t.f=t.f>.003?t.f*Math.exp(-dt/22):0;t.a=lean+t.b+t.amp*Math.sin(t.ph);if(t.amp<.002&&t.b<.004&&!t.f&&!lean&&!(t.g<1)){p.tl=null;still=true}}
    this.T.pose(p);return still}
  leaves(p,n){const l=this.G.life;if(!l?.puff)return;const g=p.log,a=g?g.a:0,s=Math.sin(a),c=Math.cos(a),k=this.G.q.low?.6:1;for(let i=0;i<n*k;i++){const h=p.H*rnd(p.H<2?.2:.45,.95),r=p.w*rnd(-.7,.7),r2=p.w*rnd(-.7,.7),x=g?g.x:p.x,z=g?g.z:p.z,y=g?g.y:p.y,X=g?g.dx:0,Z=g?g.dz:0;l.puff(x+X*h*s+r,y+Math.max(.25,h*c+Math.abs(r)*s),z+Z*h*s+r2,Math.random()<.8?'green':'leaf',1)}}
  birds(p){const b=this.G.life?.birds;if(b&&p.H>3){b.fear=[p.x,p.z,26];setTimeout(()=>b.fear=null,500)}}
  // ---- sounds made here once: leaves that rub, wood that breaks. The thud is the game's own
  sound(k,x,z,g){const S=this.G.sound;if(!S?.live||!S.ac||!S.at)return;if(k==='thud'){const o=S.at(x,z,14,90);S.shot('thud',.95*g*o.g*1.4,rnd(.5,.62),o.p);S.hit?.('wood',{x,z},.4*g,.6);return}if(k==='rustle'){if(this.t<this.rt)return;this.rt=this.t+.07}const o=S.at(x,z,k==='crack'?16:8,80);if(o.g<.03)return;
    const B=(this.buf||={})[k]||=this.make(S.ac,k),a=S.ac,n=a.createBufferSource(),G=a.createGain(),p=S.pan?.(o.p*.7,S.sfx);n.buffer=B;n.playbackRate.value=rnd(.8,1.2);G.gain.value=(k==='crack'?1.1:.55)*g*Math.min(1,o.g*1.4);n.connect(G);G.connect(p||S.sfx);n.onended=()=>{n.disconnect();G.disconnect();p?.disconnect?.()};n.start(0,k==='rustle'?Math.random()*.5:0,k==='rustle'?.45+.5*g:undefined)}
  make(a,k){const r=24000,n=(k==='rustle'?1.5:.7)*r|0,b=a.createBuffer(1,n,r),d=b.getChannelData(0),grain=(t0,len,amp,hp,lp)=>{let x1=0,y=0,l=0;const m=Math.min(n,(t0+len*3.5)*r|0);for(let i=t0*r|0;i<m;i++){const w=Math.random()*2-1;y=hp*(y+w-x1);x1=w;l+=(y-l)*lp;d[i]+=l*amp*Math.exp(-(i/r-t0)/len)*Math.min(1,(i/r-t0)*2500)}};
    if(k==='rustle'){for(let i=0;i<150;i++)grain(Math.random()*1.35,rnd(.004,.028),rnd(.05,.4)*(Math.random()<.1?1.8:1),.86,rnd(.35,.9));for(let i=n*.8|0;i<n;i++)d[i]*=(n-i)/(n*.2);for(let i=0;i<r*.03;i++)d[i]*=i/(r*.03)}
    else{let t=0;for(let i=0;i<13;i++){grain(t,rnd(.003,.016),rnd(.35,1)*(i<2?1.5:1-.05*i),.7,rnd(.25,.6));t+=rnd(.008,.055)}grain(0,.05,1.2,.3,.08)}
    let m=0;for(let i=0;i<n;i++)m=Math.max(m,Math.abs(d[i]));for(let i=0;i<n;i++)d[i]*=.8/m;return b}
}
