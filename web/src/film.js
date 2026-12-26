// The camera flights: the slow one behind the title, and the opening after Start. Everything a director may want to move is data, right here.
// x = east, y = height, z = south, in metres. tools/film_check.mjs flies both through the whole town and says where they come too near to something.
import * as THREE from 'three';
import {Vehicle} from './traffic.js';
// ---- where the player waits: left edge of the highway just north of Traffic Chowk, facing the crossing and the low sun
const HIGHWAY={x:259.4,z:-66,h:-.183,y:16};   // where the opening flight ends
// with the start page the ride begins in Amarpath: shops on both sides, bunting, the hills ahead. hour = its golden hour: the lane is narrow, half an hour earlier the sun still reaches the upper floors
export const START=globalThis.__title?{x:73,z:-140,h:-3.05,y:17.5,hour:16.5}:HIGHWAY;
// ---- title: a closed loop. p = camera, l = what it looks at. V = metres per second
export const TITLE=[
  {p:[-98,62,-322],l:[-235,18,-640]},{p:[-142,56,-352],l:[-240,16,-640]},{p:[-190,48,-392],l:[-245,14,-640]},{p:[-222,42,-436],l:[-262,18,-650]},
  {p:[-200,48,-474],l:[-440,30,-520]},{p:[-146,58,-468],l:[-420,6,-300]},{p:[-96,66,-424],l:[-335,0,-215]},{p:[-74,68,-368],l:[-345,14,-330]}],TITLE_V=5.5;
// ---- opening: x, y, z, speed there (m/s). It starts from wherever the title camera is
export const OPEN=[
  [-256,12.6,-386,88],     // down to the river
  [-284,8.9,-322,90],      // a metre and a half above the water, into the sun
  [-306,8.7,-262,86],      // under the bridge, between two piers
  [-315,11,-216,86],
  [-290,27,-164,104,'hold'],     // up and round over the gravel. 'hold': waits hereabouts if the highway has not loaded yet
  [-228,38,-138,138],
  [-125,45,-140,185],      // across the roofs of the old town
  [10,46,-168,210],
  [135,45,-206,185],
  [222,39,-222,130],
  [266,27,-194,80],        // down on to the highway
  [269,20.2,-158,56],
  [264,19.4,-127,46],      // between the bus and the truck
  [261.5,19,-101,32],
  [260.2,18.3,-75,7]];
const PASS=[264,-127],BIG=[['IndianBus',2.75,3],['Tata2515',-2.35,-1]];   // [type, metres left of the middle of the road, metres ahead of the camera when it is at PASS]
const PACE=8.6,STAGE=[-285,-235];   // speed of those two; people and traffic gather round the bridge first
const SHORT=3.9;                    // seconds of the end that later visits see
const clamp=(x,a,b)=>x<a?a:x>b?b:x,ease=k=>{k=clamp(k,0,1);return k*k*(3-2*k)},HZ=60,N=9;   // a table row: x y z, forward xyz, roll, speed, flag
const calm=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;

// A smooth flight through points [x,y,z,speed], as a table with 60 rows a second
export function flight(P){const n=P.length,T=[0],D=[];for(let i=1;i<n;i++){const l=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1],P[i][2]-P[i-1][2]);T.push(T[i-1]+2*l/(P[i][3]+P[i-1][3]))}
  // the direction at each point leans towards the nearer neighbour, so that long and short legs meet without a swing
  for(let i=0;i<n;i++){const a=P[Math.max(0,i-1)],b=P[i],c=P[Math.min(n-1,i+1)],u=b.map((v,k)=>k<3?v-a[k]:0),w=c.map((v,k)=>k<3?v-b[k]:0),lu=Math.hypot(u[0],u[1],u[2])||1e9,lw=Math.hypot(w[0],w[1],w[2])||1e9,d=[0,1,2].map(k=>u[k]/lu/lu+w[k]/lw/lw),l=Math.hypot(...d)||1;D.push(d.map(x=>x/l*b[3]))}
  const m=Math.ceil(T[n-1]*HZ)+1,O=new Float32Array(m*N);let i=0;for(let r=0;r<m;r++){const t=Math.min(T[n-1],r/HZ);while(i<n-2&&t>T[i+1])i++;const h=T[i+1]-T[i],s=(t-T[i])/h,s2=s*s,s3=s2*s;for(let k=0;k<3;k++)O[r*N+k]=(2*s3-3*s2+1)*P[i][k]+(s3-2*s2+s)*h*D[i][k]+(3*s2-2*s3)*P[i+1][k]+(s3-s2)*h*D[i+1][k]}
  const at=(r,k)=>O[clamp(r,0,m-1)*N+k],soft=(k,R,times)=>{for(let q=0;q<times;q++){const v=new Float32Array(m);for(let r=0;r<m;r++){const w=Math.min(R,r,m-1-r);let s=0;for(let j=-w;j<=w;j++)s+=O[(r+j)*N+k];v[r]=s/(2*w+1)}for(let r=0;r<m;r++)O[r*N+k]=v[r]}};
  for(const k of[0,1,2])soft(k,8,2);
  for(let r=0;r<m;r++){const e=Math.min(26,m-1-r),b=e<8?r-8:r;let x=at(b+Math.max(8,e),0)-at(b,0),y=at(b+Math.max(8,e),1)-at(b,1),z=at(b+Math.max(8,e),2)-at(b,2);const l=Math.hypot(x,y,z)||1;O[r*N+3]=x/l;O[r*N+4]=y/l;O[r*N+5]=z/l;O[r*N+7]=Math.hypot(at(r+2,0)-at(r-2,0),at(r+2,1)-at(r-2,1),at(r+2,2)-at(r-2,2))*HZ/Math.max(1,Math.min(m-1,r+2)-Math.max(0,r-2))}
  for(let r=0;r<m;r++){const y=at(r,4);O[r*N+4]=(y>0?y*.25:y)-.2*ease((at(r,1)-13)/22)}   // from high up, more town and less sky
  for(const k of[3,4,5])soft(k,9,2);
  // it leans into its turns, like everything that flies
  for(let r=0;r<m;r++){const j=8,a=clamp(r-j,0,m-1),b=clamp(r+j,0,m-1),d=Math.atan2(at(b,3),at(b,5))-Math.atan2(at(a,3),at(a,5));O[r*N+6]=clamp(-(d-6.283185*Math.round(d/6.283185))/Math.max(1,b-a)*HZ*.34,-.42,.42)}soft(6,14,2);soft(7,8,1);
  return{table:O,rows:m,time:T[n-1],T}}
// a point of a table at time t -> o {x y z fx fy fz roll v}
export function sample(F,t,o){const r=clamp(t*HZ,0,F.rows-1.001),i=r|0,f=r-i,a=i*N,O=F.table,q=k=>O[a+k]+(O[a+N+k]-O[a+k])*f;o.x=q(0);o.y=q(1);o.z=q(2);o.fx=q(3);o.fy=q(4);o.fz=q(5);o.roll=q(6);o.v=q(7);return o}
// the title loop at time t -> o
const loop=(k,u)=>{const n=TITLE.length,i=Math.floor(u),t=u-i,q=j=>TITLE[((i+j)%n+n)%n][k],a=q(-1),b=q(0),c=q(1),d=q(2);return[0,1,2].map(m=>.5*(2*b[m]+(c[m]-a[m])*t+(2*a[m]-5*b[m]+4*c[m]-d[m])*t*t+(3*b[m]-a[m]-3*c[m]+d[m])*t*t*t))};
const LEN=(()=>{const L=[0];for(let i=1;i<=TITLE.length*20;i++){const a=loop('p',(i-1)/20),b=loop('p',i/20);L.push(L[i-1]+Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2]))}return L})();
export const TITLE_TIME=LEN[LEN.length-1]/TITLE_V;
export function title(t,o){const s=((t/TITLE_TIME%1)+1)%1*LEN[LEN.length-1];let i=1;while(i<LEN.length-1&&LEN[i]<s)i++;const u=(i-1+(s-LEN[i-1])/(LEN[i]-LEN[i-1]))/20,p=loop('p',u),l=loop('l',u),x=l[0]-p[0],y=l[1]-p[1],z=l[2]-p[2],d=Math.hypot(x,y,z);o.x=p[0];o.y=p[1];o.z=p[2];o.fx=x/d;o.fy=y/d;o.fz=z/d;o.roll=0;o.v=TITLE_V;return o}

// the opening, starting from where the title camera is at time t
const from=t=>{const o=title(t,{}),q=OPEN[0],L=Math.hypot(q[0]-o.x,q[1]-o.y,q[2]-o.z);return flight([[o.x,o.y,o.z,clamp(L/1.3-q[3],8,60)],...OPEN])};

const CSS=`#film{position:fixed;inset:0;z-index:4;pointer-events:none;overflow:hidden;color:#fffdf6}#film i{position:absolute;left:0;right:0;height:max(7.5vh,24px);background:#0b0a12;transition:transform .9s cubic-bezier(.4,0,.2,1)}#film .u{top:0;transform:translateY(-101%)}#film .d{bottom:0;transform:translateY(101%)}.film #film i{transform:none}
#film h2{position:absolute;left:0;right:0;top:50%;margin:0;transform:translateY(-54%);text-align:center;font:400 clamp(72px,23vmin,220px)/1.05 var(--sign);opacity:0;text-shadow:0 2px 30px #2a140088,0 2px 6px #2a140099}#film h2 b{display:block;font-weight:400}#film h2 small{display:block;font-size:.27em;letter-spacing:.42em;margin:.1em -.42em 0 0}#film h2.on{animation:filmname 3.1s both}@keyframes filmname{0%{opacity:0;transform:translateY(-54%) scale(1.12)}22%,68%{opacity:1}100%{opacity:0;transform:translateY(-54%) scale(1)}}
#film p{position:absolute;right:calc(var(--r) + 4px);bottom:calc(max(7.5vh,24px) + 10px);margin:0;font:600 14px/1 var(--sign);opacity:0;transition:opacity .5s;text-shadow:0 1px 4px #000a}.film #film p.on{opacity:.85}#film s{position:absolute;inset:0;background:#0b0a12;opacity:0}#film s.on{animation:filmdip .55s both}@keyframes filmdip{0%,25%{opacity:1}100%{opacity:0}}
.film #hud{opacity:0!important;visibility:hidden!important;transition:none!important}`;
export class Film{
  constructor(G,cam){this.G=G;this.c=cam;this.lib={from,title,sample,flight,TITLE_TIME};this.on='title';this.tt=0;this.t=0;this.rate=1;this.o={};this.q={};this.eye={x:0,y:0,z:0};this.eyeY=0;this.speed=0;this.stage={x:STAGE[0],y:10,z:STAGE[1]};this.after=[];this.near=START;this.m=new THREE.Matrix4;this.v=new THREE.Vector3;this.w=new THREE.Vector3;this.a=new THREE.Quaternion;this.b=new THREE.Quaternion;this.p0=new THREE.Vector3;this.qa=new THREE.Quaternion;
    const st=document.createElement('style');st.textContent=CSS;document.head.append(st);const d=this.dom=document.createElement('div');d.id='film';d.innerHTML='<i class="u"></i><i class="d"></i><h2><b lang="ne">बुटवल</b><small>Butwal</small></h2><p></p><s></s>';document.body.append(d);d.querySelector('p').textContent=G.touch?'Tap to skip':'Press any key to skip';
    G.spawn=()=>this.place();this.place();G.world.keep=this.path(START);G.on('begin',()=>this.begin());
    const skip=e=>{if(this.on==='open'&&this.t>.35)this.skip()};addEventListener('pointerdown',skip,true);addEventListener('keydown',skip,true)}
  // tiles that the flight needs, in the order in which they matter
  path(){const k=[{x:START.x,z:START.z-20,r:135,d:20}];for(const p of OPEN)if(p[1]<36)k.push({x:p[0],z:p[2],r:p[0]>0?70:50,d:60+k.length});return k}
  place(){const G=this.G,p=G.player,w=G.world,g=w.ground(START.x,START.z)??START.y,q={x:START.x,z:START.z};this.placed=!!w.tileAt(START.x,START.z);p.pos.y=g;if(this.placed)w.collide(q,.7,(w.height(q.x,q.z)??g)+.5);p.place(q.x,q.z,START.h);this.c.reset()}
  // fn is called when the opening is over, or at once if there is none
  then(fn){this.on==='open'?this.after.push(fn):fn()}
  begin(){const G=this.G,e=window.event;let seen=false;try{seen=!!localStorage.galliFilm}catch(x){}
    // a script that starts the game (tests), a page that was thrown away, or somebody who does not want movement: straight to the player
    if(globalThis.__title||!(e&&e.isTrusted||this.force)||G.ui?.saved?.()||calm()||/[?&]film=0/.test(location.search))return this.end();
    this.open(seen&&!this.force);try{localStorage.galliFilm=1}catch(x){}}
  open(short){const G=this.G,o=title(this.tt,this.o);this.F=from(this.tt);this.end_=this.F.time;this.short=short;const T=this.F.T;this.hold=T[OPEN.findIndex(p=>p[4]==='hold')+1];this.over=this.hold+.3;this.pass=T[OPEN.findIndex(p=>p[0]===PASS[0])+1];
    this.on='open';this.t=short?this.end_-SHORT:0;this.from=short?-9:1.7;this.lookQ(this.o,this.qa);this.rate=1;this.cast=null;this.done={};document.body.classList.add('film');G.input.lock(true);if(short)this.dip();else this.dom.querySelector('h2').classList.add('on');this.tip=setTimeout(()=>this.dom.querySelector('p').classList.add('on'),900)}
  dip(){const s=this.dom.querySelector('s');s.classList.remove('on');void s.offsetWidth;s.classList.add('on')}
  skip(){this.dip();this.end();this.c.first=true}
  end(){const G=this.G,was=this.on;if(!was)return;this.on=this.near=null;this.speed=0;this.plain(false);delete G.traffic.seed;delete G.crowd.seed;clearTimeout(this.tip);this.c.focus=this.c.mode==='free'?this.c.fly:G.player.pos;G.world.keep=null;document.body.classList.remove('film');this.dom.querySelector('h2').classList.remove('on');this.dom.querySelector('p').classList.remove('on');for(const v of this.cast||[])v.line=v.pace=undefined;this.cast=null;if(!this.placed)this.place();if(was==='open')G.input.lock(false);this.sound(0);for(const f of this.after.splice(0))f();G.emit('filmend')}
  // ---- 60 times a second, before anything else moves: from where people and traffic see the camera
  tick(dt){const G=this.G;if(!this.placed&&G.world.tileAt(START.x,START.z)){const p=G.player.pos;if(Math.hypot(p.x-START.x,p.z-START.z)<3)this.place();this.placed=true}if(!this.on)return;
    if(this.on==='open'&&this.t>this.over||this.short&&this.on==='open'){this.stage.x=START.x+8;this.stage.z=START.z-50}
    this.c.focus=this.stage;this.fill();
    if(this.on==='open'&&!this.cast&&this.t>this.over+.4&&this.t<this.pass-.6)this.call();
    // once the title is up, look at the highway's lanes ahead of time, a few a tick
    if(this.on==='title'&&G.traffic.on&&this.placed&&!this.lanes&&(this.n=(this.n|0)+1)%2===0)this.lanes=G.traffic.L.measure(START.x+8,START.z-50,3,G.traffic.R*1.2)}
  // a new place needs new people and traffic: a few every tick instead of all in one picture
  fill(){const T=this.G.traffic,C=this.G.crowd;if(this.on!=='open')return;
    if(!T.seed.film){T.seed=()=>{T.view();T.meNow();T.want=T.target();T.seeded=true;T.last.x=this.stage.x;T.last.z=this.stage.z;this.cars=T.want*4};T.seed.film=1;C.seed=()=>{C.around();C.moved=true;C.lx=this.stage.x;C.lz=this.stage.z;C.seeded=true;this.folk=C.want()*5};C.seed.film=1}
    for(let i=0;i<2;i++)if(this.cars>0&&T.on){this.cars--;if(T.list.length<T.want)T.one(true)}
    for(let i=0;i<2;i++)if(this.folk>0&&C.on){this.folk--;if(C.list.length<C.want())C.one(true)}}
  // at flying speed nobody sees blades of grass and window frames, and placing them takes longer than a picture lasts
  plain(on){const W=this.G.world;if(on===!!this.bare)return;this.bare=on;if(on){W.dress=()=>{if(W.grass)W.grass.count=0;W.rd.value=-1;for(const k in W.parts)W.parts[k].visible=false}}else{delete W.dress;W.dirty=true}}
  // ---- the bus and the truck
  call(){const G=this.G,T=G.traffic,left=this.pass-this.t;if(!T.on||!T.known||!T.seeded)return;const mine=[];for(const[type,line,ahead]of BIG){const v=new Vehicle(type),dist=PACE*left-ahead,z=PASS[1]-dist*Math.cos(START.h),x=PASS[0]+dist*Math.sin(-START.h),n=G.graph.nearest(x,z);if(!n||!n.e.one)return;v.line=line;v.pace=PACE;
      for(const b of T.list.slice())if(!mine.includes(b)){const a=(b.x-n.x)*Math.sin(n.h)+(b.z-n.z)*Math.cos(n.h),c=Math.abs((b.x-n.x)*Math.cos(n.h)-(b.z-n.z)*Math.sin(n.h));if(c<7&&a>-22&&(a<30||b.kind===2&&a<150))T.take(b)}
      if(!T.place(v,n.e,Math.round(n.s/n.e.step),1,1)){this.why='no room for '+type;continue}v.v=PACE;v.off=v.want=clamp(line,v.oa,v.ob);v.stopT=99;v.clearT=1;T.list.push(v);G.world.movers.add(v);mine.push(v)}
    if(mine.length)this.cast=mine}
  // ---- once per picture
  lookQ(o,q){this.v.set(0,0,0);this.w.set(-o.fx,-o.fy,-o.fz);this.m.lookAt(this.w,this.v,THREE.Object3D.DEFAULT_UP);return q.setFromRotationMatrix(this.m)}
  frame(dt){const G=this.G,c=this.c,cam=G.cam,o=this.o,base=innerWidth<innerHeight?74:60;let fov=base;
    if(this.on==='title'){this.plain(true);if(!calm())this.tt+=dt;title(this.tt,o);this.lookQ(o,cam.quaternion);cam.position.set(o.x,o.y,o.z);fov=base-4;c.camH=G.player.h;this.warm()}
    else{const far=!G.world.tileAt(START.x,START.z);this.rate+=((far&&this.t>this.hold?.12:1)-this.rate)*Math.min(1,4*dt);this.t+=dt*this.rate;const t=this.t,left=this.end_-t;if(left<=0){c.first=false;c.fov=cam.fov;this.end();return c.follow(dt)}
      sample(this.F,t,o);this.speed=o.v*this.rate;this.plain(o.v>44&&left>1.4);const k=ease((1.9-left)/1.9);
      if(k>0||left<2.2){c.follow(dt);this.p0.copy(cam.position);this.b.copy(cam.quaternion);if(k<.95)c.hideHead(false)}else c.first=true;
      this.lookQ(o,cam.quaternion);this.a.setFromAxisAngle(this.v.set(0,0,1),-o.roll);cam.quaternion.multiply(this.a);
      if(this.from>0&&t<this.from){this.a.copy(cam.quaternion);cam.quaternion.copy(this.qa).slerp(this.a,ease(t/this.from))}
      // air is never quite still
      const j=Math.min(1,o.v/80)*.0035*(1-k);this.a.set(Math.sin(t*23)*j,Math.sin(t*17+1)*j,Math.sin(t*29+2)*j,1).normalize();cam.quaternion.multiply(this.a);
      cam.position.set(o.x,o.y,o.z);if(k>0){cam.position.lerp(this.p0,k);cam.quaternion.slerp(this.b,k)}
      fov=base+28*ease(o.v/130)*(1-k)+(k>0?(c.fov-base)*k:0);this.cues(t)}
    if(Math.abs(cam.fov-fov)>.02){cam.fov=fov;cam.updateProjectionMatrix()}
    this.eyeY=cam.position.y;const e=this.eye;e.x=cam.position.x;e.z=cam.position.z;e.y=G.world.ground(e.x,e.z)??10;c.focus=e;this.sound(this.speed)}
  // phones: while the title is up, look at the highway in a corner of four pixels, a slice at a time, so that everything there is in the graphics memory before the flight arrives
  warm(){const G=this.G,R=G.R,Y=G.ready;if(!G.q.low||!Y||!window.__people||!this.placed||(this.wn=(this.wn|0)+1)%18||this.wn>18*42)return;const i=this.wn/18%14,near=i<7,cam=this.wc??=new THREE.PerspectiveCamera(52,1,.2,260),W=G.world,a=near?i*.9:START.h+(i-10)*.45,x=near?START.x:268,z=near?START.z:-170,y=(W.ground(x,z)??16)+(near?2:9),on=[];
    cam.position.set(x,y,z);cam.lookAt(x+Math.sin(a)*10,y-(near?.5:3),z+Math.cos(a)*10);for(const t of W.tiles.values())if(W.tileDist(t.tx,t.tz,START.x,START.z-50)<120)for(const m of t.near)if(!m.visible){m.visible=true;on.push(m)}
    const s=R.shadowMap,u=s.autoUpdate,was=Y.on;R.getViewport(this.vp??=new THREE.Vector4);s.autoUpdate=false;Y.on=true;try{R.setViewport(0,0,2,2);R.render(G.scene,cam)}finally{Y.on=was;s.autoUpdate=u;R.setViewport(this.vp);for(const m of on)m.visible=false}}
  cues(t){const T=this.F.T,d=this.done,at=(k,s,g,f)=>{if(!d[k]&&t>s-.12&&t<s+.5){d[k]=1;this.whoosh(g,f)}};at('dive',T[1],.5,500);at('bridge',T[3],.9,320);at('roofs',T[8],.45,700);at('pass',this.pass,.95,260)}
  // ---- wind that follows the speed, and the rush of things going by
  sound(v){const S=this.G.sound,a=S?.ac;if(!a||!S.live||!S.noise)return;if(!this.wind){const g=S.g_(0,S.sum),f=S.f_('bandpass',400,.5,g),s=a.createBufferSource();s.buffer=this.hiss(a);s.loop=true;s.connect(f);s.start();this.wind={g,f}}const k=clamp(v/130,0,1);this.wind.g.gain.setTargetAtTime(v?.05+.55*k:0,a.currentTime,.12);this.wind.f.frequency.setTargetAtTime(280+900*k,a.currentTime,.12)}
  hiss(a){if(this.nb)return this.nb;const n=a.sampleRate*2|0,b=a.createBuffer(1,n,a.sampleRate),d=b.getChannelData(0);let q=0;for(let i=0;i<n;i++){q=.9*q+(Math.random()*2-1)*.35;d[i]=q}for(let i=0;i<2000;i++)d[i]=d[i]*i/2000+d[n-2000+i]*(1-i/2000);return this.nb=b}
  whoosh(g,hz){const S=this.G.sound,a=S?.ac;if(!a||!S.live)return;const t=a.currentTime,G=S.g_(0,S.sfx),f=S.f_('bandpass',hz*2.2,.8,G),s=a.createBufferSource();s.buffer=this.hiss(a);s.connect(f);G.gain.setValueAtTime(.001,t);G.gain.exponentialRampToValueAtTime(g,t+.14);G.gain.exponentialRampToValueAtTime(.001,t+.7);f.frequency.setValueAtTime(hz*2.6,t);f.frequency.exponentialRampToValueAtTime(hz*.6,t+.6);s.start(t,Math.random());s.stop(t+.75);s.onended=()=>{G.disconnect();f.disconnect()}}
}
