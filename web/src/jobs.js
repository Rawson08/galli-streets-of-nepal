// Things to do: jobs, races, challenges, money. This file runs one job at a time and all that jobs share
// (target ring, way there, timer, money, passengers' feelings). The jobs themselves are in src/jobs/.
import {Nav,sizeOf,lane,wide,key,oneway} from './jobs/nav.js';
import {Draw} from './jobs/draw.js';
import {Hud} from './jobs/hud.js';
import {Save,LEVELS} from './jobs/save.js';
import {Street} from './jobs/street.js';
import {Panel,tune} from './jobs/panel.js';
import {KINDS,SHOPS,offersFor} from './jobs/kinds.js';
import {Fun} from './jobs/fun.js';
import {Gear} from './jobs/gear.js';
import {Caller} from './jobs/first.js';
import {Finds} from './jobs/finds.js';
import {Events} from './jobs/events.js';
import {Friend} from './jobs/friend.js';
import {Fit} from './jobs/fit.js';
import {GasShop,Lean} from './jobs/gas.js';
import {gun} from './world.js';
import {SPECS} from './specs.js';
import {COL} from './jobs/lines.js';
const wrap=a=>((a+Math.PI)%6.28319+6.28319)%6.28319-Math.PI;
window.__nav={lane,key};   // for tools/jobs_pinch.mjs
const j_air=J=>J.air();
export class Jobs{
  constructor(G){this.G=G;this.save=new Save(G);this.nav=new Nav(G.graph,G.world);this.draw=new Draw(G,this);this.hud=new Hud(G);this.active=null;this.markers=[];this.route=null;this.offers=[];this.goal=null;this.path=null;this.t=0;this.hold=0;this.feel={v:0,dv:0,h:0,lat:0,brake:0,turn:0,near:null};this.slow=0;this.stuck=0;this.givers=[];this.nearG=null;this.shops=[];this.quiet=0;this.dirty=true;
    this.finds=new Finds(this);this.events=new Events(this);this.friend=new Friend(this);this.fit=new Fit(this);this.gasShop=new GasShop(this);this.lean=new Lean(this);this.panel=new Panel(this);this.street=new Street(this);this.fun=new Fun(this);this.gear=new Gear(this);this.caller=new Caller(this);tune(this.save.d.up,this.save.d);
    this.save.log.changed=()=>{tune(this.save.d.up,this.save.d);this.painted=null;this.finds.sync();this.gear.wear();G.wardrobe?.sync()};
    G.on('bump',v=>{this.feel.bump=v;this.active?.bump?.(v)});G.on('land',i=>this.active?.land?.(i));G.on('begin',()=>{this.quiet=0;const go=()=>{this.quiet=0;this.began=performance.now();this.t0=this.t};G.film?G.film.then(go):go()});G.on('mode',()=>{this.dirty=true;this.painted=null});
    this.setGivers()}
  get money(){return this.save.d.money}
  get level(){return{n:this.save.level,name:LEVELS[this.save.level][0],xp:this.save.d.xp,from:LEVELS[this.save.level][1],to:LEVELS[this.save.level+1]?.[1]??null}}
  async load(){try{const j=await fetch('data/jobs.json').then(r=>r.json());this.nav.line=j.line||{};this.nav.pinch(j.pinch||[])}catch(e){console.warn('jobs.json',e)}try{this.nav.bits=await gun('free.bin')}catch(e){console.warn('free.bin',e)}this.setGivers();await this.draw.load();await this.fun.build();this.gear.wear();this.ready=true;this.dirty=true}
  // the first job starts by itself, a moment after the game does. Test tools run the clock faster than real time: not for them
  hello(){if(this.save.d.first||!this.ready||!this.began)return;const a=this.t-this.t0,r=(performance.now()-this.began)/1000;if(a>45){this.began=0;return}if(a>1.6&&r>1.3&&!this.active&&this.hold<=0&&!this.air()&&this.G.camera.mode!=='free'&&!this.panel.open){this.began=0;this.start('first')}}
  // ---- where jobs start
  setGivers(){const n=this.nav,put=(x,z,dir)=>{const q=n.near(x,z),d=dir||1,p=n.P(q.e,q.s,d);return{x:p.x,z:p.z,h:p.h,e:q.e,s:q.s,dir:d}};
    this.shops=SHOPS.map(s=>{const p=put(s.x,s.z,s.dir),q=n.P(p.e,p.s,p.dir,wide(p.e)/2+1.5);return{...s,...p,sx:q.x,sz:q.z,sh:p.h+Math.PI/2,name:s.name}});
    this.givers=KINDS.filter(k=>k.at).map(k=>({...put(...k.at(this)),...(k.spot&&{x:k.spot[0],z:k.spot[1]}),kind:k,id:k.id,color:k.color||COL.job,icon:k.icon,label:k.title}));for(const s of this.shops)this.givers.push({...s,id:'momo_'+s.id,kind:KINDS.find(k=>k.id==='momo'),color:COL.job,icon:'🥟',label:'Momo run: '+s.name});
    this.draw.stalls(this.shops);this.refresh()}
  refresh(){this.offers=offersFor(this);this.dirty=true}
  // ---- the player
  kind(){const p=this.G.player;return p.mode==='bike'?'cycle':p.mode==='scooter'?'moto':p.mode==='drive'?p.spec?.kind||'car':p.mode==='walk'?'walk':p.mode}
  size(){return sizeOf(this.kind())}
  air(){const p=this.G.player,m=p.mode;return m==='fall'||m==='chute'||!!p.aloft||!!p.seated}
  chase(){const c=this.G.camera;if(c.mode==='free'){if(typeof this.G.ui?.free==='function')this.G.ui.free(false);else c.free?.(false)}}
  // sit on something that fits: keep what the player has if it is one of kinds
  ride(kinds,type,force){const p=this.G.player,k=this.kind();if(!force&&kinds.includes(k))return true;this.chase();
    // a job taken inside the store starts on the road before its doors, never between the shelves
    if(this.G.mall?.plan.in(p.pos.x,p.pos.y+.3,p.pos.z))p.place(434,895.9,1.57);if(this.G.wearshop?.in(p.pos))p.place(71.5,-163,1.51);
    try{if(typeof p.enter==='function'){return p.enter(type)&&(kinds.includes(this.kind())||force)}else if(type==='bike'||type==='scooter'){if(this.G.ui)this.G.ui.ride=type;p.setMode(type);p.v=0;return true}}catch(e){console.warn('enter',type,e)}
    if(this.kind()==='walk'){p.setMode('scooter');if(this.G.ui)this.G.ui.ride='scooter'}return kinds.includes(this.kind())}
  // put the player somewhere far away: dark for a moment while the streets there load
  async jump(x,z,h){const G=this.G,p=G.player,W=G.world,id=this.jumping=(this.jumping||0)+1;this.hud.curtain(true);this.at=null;this.hold=99;await new Promise(r=>setTimeout(r,260));if(id!==this.jumping)return;const to=this.to=W.destination={x,z},t0=Date.now();while(id===this.jumping&&Date.now()-t0<7000){if([[0,0],[40,0],[-40,0],[0,40],[0,-40]].every(([a,b])=>!W.within(x+a,z+b,7)||W.height(x+a,z+b)!==null))break;await new Promise(r=>setTimeout(r,60))}
    if(id!==this.jumping)return;if(W.destination===to)W.destination=null;this.to=null;const q={x,z};W.collide(q,.5,(W.height(x,z)??p.pos.y)+.5);
    if(W.height(q.x,q.z)===null){this.hold=0;this.hud.curtain(false);this.stop(false);return this.hud.say('Could not load that street. Try again.')}p.place(q.x,q.z,h);if(G.camera){G.camera.reset?.();G.camera.first=true}this.at=[q.x,q.z];this.hold=.25;this.hud.curtain(false)}
  // ---- running a job
  start(kind,opt={}){this.friend.leave('job');if(this.active)this.stop(false,true);this.hud.result(null);this.hud.action('again',null);this.hud.action('job',null);this.nearG=null;this.events.clear();this.caller.clear();this.street.end();const K=typeof kind==='string'?KINDS.find(k=>k.id===kind):kind;if(!K)return;this.chase();if(!K.heli&&!K.drop&&this.G.heli?.flying){const p=this.G.player;p.park();p.setMode('walk');this.toRoad()}else if(this.air()&&!K.drop&&!K.heli)this.toRoad();
    const j=this.active=new K.run(this,K,opt);j.K=K;j.opt=opt;{const T=this.G.traffic;if(T&&T.density!==undefined){j.dens=T.density;T.density*=K.course?.35:.6}}this.hud.action('stop',j.stopLabel||'Stop',()=>this.cancel());this.G.emit('jobstart',j.id||K.id);j.begin();this.dirty=true;return j}
  cancel(){const j=this.active;if(!j)return;if(j.quit?.())return;this.stop(false);this.hud.say('Stopped. No hard feelings.',2.5)}
  stop(ok,quiet){const j=this.active;if(!j)return;this.active=null;this.jam=false;this.jumping=(this.jumping||0)+1;if(this.to&&this.G.world.destination===this.to)this.G.world.destination=null;this.to=this.at=null;this.hud.curtain(false);if(j.dens!==undefined&&this.G.traffic)this.G.traffic.density=j.dens;j.end?.();this.go(null);this.hud.objective(null);this.hud.action('stop',null);for(const a of['reset','next','photo'])this.hud.action(a,null);this.draw.carry(null);this.draw.noPillion();this.draw.noRider();this.draw.gatesAt([]);for(const p of[...this.draw.people])if(!p.event)this.draw.leave(p);this.hold=0;this.quiet=0;this.G.emit('jobend',!!ok);this.refresh();this.dirty=true}
  // the end of a job, with a card. r: {title,lines,money,xp,again}
  finish(ok,r){const j=this.active;if(!j)return;const d=this.save.d,lines=[...(r.lines||[])];let money=Math.round((r.money||0)*(ok&&this.street.has('lucky')?1.2:1));this.caller.after();if(ok){d.n[j.K.id]=(d.n[j.K.id]||0)+1;d.done++;const b=this.save.today();if(b){money+=b;lines.push(d.streak>1?`First job today, ${d.streak} days in a row: Rs ${b}`:`First job today: Rs ${b}`)}}
    const again=r.again||(()=>this.start(j.K,j.opt)),l0=this.save.level;this.stop(ok);const all=money+(r.paid||0);d.xp+=Math.round(r.xp??(ok?20+all*.3:5));if(money)this.pay(money);else this.save.put();const l=this.save.level;if(l>l0){lines.push(`You are now: ${LEVELS[l][0]}`);const n=KINDS.filter(k=>k.level===l).map(k=>k.title);if(n.length)lines.push(n.length>2?`${n.length} new jobs on the map`:'New: '+n.join(', '));this.G.emit('level',l)}this.refresh();
    {const g=this.gear.goal();if(g&&ok)lines.push(d.money>=g[0]?`You can buy the ${g[1].toLowerCase()} in the garage`:`Rs ${g[0]-d.money} more buys the ${g[1].toLowerCase()}`);while(lines.length>4)lines.splice(1,1)}
    if(!this.hud.has('result')){this.hud.action('again','Again',()=>{this.hud.result(null);again()});this.againT=14}this.hud.result({title:r.title,lines,money:all,ok,medal:r.stars==null?r.medal:undefined,stars:r.stars,again:()=>{this.hud.action('again',null);again()},close:()=>{}});return true}
  pay(n){n=Math.round(n);if(!n)return;const d=this.save.d;d.money=Math.max(0,d.money+n);this.save.put();this.G.emit('money',d.money,n)}
  // ---- target. to = answer of nav.route(), or {x,z}; o: {r,color,icon,label,maxV,wait,beam,on(goal)}
  go(to,o={}){this.path=null;this.route=null;this.goal=null;this.dirty=true;this.offT=0;if(!to)return;const e=to.end||to,g=this.goal={r:5.5,color:COL.go,icon:'📍',label:'',maxV:4.5,wait:.35,beam:26,way:true,...o,x:e.x,z:e.z,h:e.h,e:e.e,s:e.s,dir:e.dir,in:0,y:null};if(e.e&&o.side!==false){const q=this.nav.P(e.e,e.s,e.dir,wide(e.e)/2+.8);g.sx=q.x;g.sz=q.z}if(to.pts&&g.way)this.setPath(to);return g}
  get names(){return LEVELS.map(l=>l[0])}
  setPath(r){const cum=[0];for(let i=1;i<r.pts.length;i++)cum.push(cum[i-1]+Math.hypot(r.pts[i][0]-r.pts[i-1][0],r.pts[i][1]-r.pts[i-1][1]));this.path={pts:r.pts,cum,i:0,d:0,off:0};this.route=r.pts}
  // way from the player to a place, for what the player is driving
  way(b){const p=this.G.player.pos,h=this.G.player.h;return this.nav.route({x:p.x,z:p.z,h},b,Math.min(this.size(),1))||this.nav.route({x:p.x,z:p.z},b,0)}
  follow(){const P=this.path,p=this.G.player.pos;if(!P)return;let best=1e9,bi=P.i,bd=P.d;for(let i=Math.max(0,P.i-2);i+1<P.pts.length&&P.cum[i]<P.d+70;i++){const a=P.pts[i],b=P.pts[i+1],dx=b[0]-a[0],dz=b[1]-a[1],l2=dx*dx+dz*dz||1,t=Math.max(0,Math.min(1,((p.x-a[0])*dx+(p.z-a[1])*dz)/l2)),d=Math.hypot(p.x-a[0]-dx*t,p.z-a[1]-dz*t);if(d<best-.01){best=d;bi=i;bd=P.cum[i]+t*Math.sqrt(l2)}}P.i=bi;P.d=bd;P.off=best;
    if(best>16&&this.goal&&!this.goal.fixed&&!this.air()&&(this.offT+=.1)>1){this.offT=0;const r=this.way(this.goal);if(r)this.setPath(r);return}if(best<=16)this.offT=0;this.route=[[p.x,p.z],...P.pts.slice(bi+1)]}
  get togo(){return this.path?Math.max(0,this.path.cum[this.path.cum.length-1]-this.path.d):this.goal?Math.hypot(this.goal.x-this.G.player.pos.x,this.goal.z-this.G.player.pos.z):0}
  // once the street there is loaded: move the ring off anything in the way
  settle(g){const W=this.G.world;if(g.y!==null&&g.y!==undefined)return;const me=this.G.player.pos.y,y=W.height(g.x,g.z,me);if(y===null)return;g.y=y;if(g.fixed)return;let q={x:g.x,z:g.z};for(let k=0;k<6;k++){const t={x:q.x,z:q.z};W.collide(t,.75,y+.5);if(Math.hypot(t.x-q.x,t.z-q.z)<1.6){q=t;break}if(!g.e)break;g.s=Math.max(3,Math.min(g.e.len-3,g.s-g.dir*4));const n=this.nav.P(g.e,g.s,g.dir);q={x:n.x,z:n.z}}g.x=q.x;g.z=q.z;g.y=W.height(g.x,g.z,me)??y;this.dirty=true}
  person(g){if(g.sx===undefined||g.y===null)return null;const W=this.G.world;let q={x:g.sx,z:g.sz};W.collide(q,.35,(W.height(q.x,q.z,this.G.player.pos.y)??g.y)+.5);if(Math.hypot(q.x-g.sx,q.z-g.sz)>2||W.inside(q.x,g.y+1,q.z)){const n=this.nav.P(g.e,g.s,g.dir,wide(g.e)/2-.3);q={x:n.x,z:n.z};W.collide(q,.35,g.y+.5)}return this.draw.stand(q.x,q.z,Math.atan2(g.x-q.x,g.z-q.z))}
  // what a passenger feels
  sense(dt){const p=this.G.player,F=this.feel,v=Math.abs(p.v),a=(v-F.v)/dt;F.v=v;F.dv+=(a-F.dv)*Math.min(1,dt*9);const w=wrap(p.h-F.h)/dt;F.h=p.h;if(Math.abs(w)<9)F.lat+=(v*w-F.lat)*Math.min(1,dt*7);F.near=null;
    if((this.nearT=(this.nearT||0)-dt)<0&&v>6&&p.mode!=='walk'&&p.spec?.kind!=='heli'&&!this.air()){const L=this.G.traffic?.list;if(L)for(let i=0;i<L.length;i++){const o=L[i],dx=o.x-p.pos.x,dz=o.z-p.pos.z;if(dx*dx+dz*dz>30)continue;const s=Math.sin(p.h),c=Math.cos(p.h),side=Math.abs(dx*c-dz*s)-(o.spec?.wid||1.6)/2-(p.spec?.wid||.7)/2,al=Math.abs(dx*s+dz*c),rel=Math.hypot(s*v-Math.sin(o.h)*(o.v||0),c*v-Math.cos(o.h)*(o.v||0));if(side<.75&&al<(o.spec?.len||3)/2&&rel>5&&F.bump===undefined){this.nearT=1.6;F.near=o;this.save.d.near++;this.G.emit('nearmiss',o);if(!this.active?.soft){this.fun.add('Close one!',3)}break}}}}
  tick(dt){const G=this.G,p=G.player;if(!G.started||!p)return;this.t+=dt;if(this.hold>0&&this.hold<90){this.hold-=dt}if(this.hold>0){p.v=p.vy=0;if('u'in p)p.u=p.r=0;if(this.hold>90)return;if(this.at){p.pos.x=this.at[0];p.pos.z=this.at[1]}}
    this.sense(dt);const j=this.active,g=this.goal;if(j){j.tick?.(this.jam&&!j.K.course?dt*.2:dt);if(this.active===j&&this.goal===g&&g)this.check(g,dt)}else{this.quiet+=dt;this.hello();if(!this.active){this.idle(dt);if(this.quiet>2)this.caller.tick(dt)}}this.gasShop.tick(dt);this.lean.tick(dt);this.fun.tick(dt);this.feel.bump=undefined;this.finds.tick(dt);this.street?.tick(dt);this.friend.tick(dt);this.fit.tick();
    if((this.slow-=dt)<0){this.slow=.1;if(this.path)this.follow();if(j)this.help()}
    if(this.painted!==p.veh&&p.veh?.ready!==false){this.painted=p.veh;this.panel.paint()}
    if(this.legT&&!this.street.has('strong'))this.legs(false);
    if(this.againT>0&&(this.againT-=dt)<=0)this.hud.action('again',null)}
  check(g,dt){const p=this.G.player;this.settle(g);if(g.y===null)return;const d=Math.hypot(p.pos.x-g.x,p.pos.z-g.z);
    // under a foot bridge or on it: the place lies on the level where the player comes along
    if(d<45&&!g.fixed){const y=this.G.world.height(g.x,g.z,p.pos.y);if(y!==null&&Math.abs(y-g.y)>1.5){g.y=y;this.dirty=true}}
    if(!g.who&&g.person&&d<140)g.who=this.person(g)||true;if(d>g.r||Math.abs(p.pos.y-g.y)>5){g.in=0;g.told=false;return}
    if(Math.abs(p.v)>g.maxV){if(!g.told&&g.maxV<20){g.told=true;this.hud.say('Slow down and stop in the ring',1.5)}g.in=0;return}g.in+=dt;if(g.in>=g.wait)g.on?.(g)}
  // stuck against something during a job: offer the road back
  // jam: held up by standing traffic. The clock of a job nearly stops then: it is not the player's fault
  help(){const p=this.G.player,k=2+(p.spec?.len||2)/2;this.jam=Math.abs(p.v)<1.5&&!this.air()&&(this.G.traffic?.list||[]).some(v=>Math.abs(v.v)<1.2&&Math.hypot(v.x-p.pos.x-Math.sin(p.h)*k,v.z-p.pos.z-Math.cos(p.h)*k)<5);const jam=this.stuck>2.4&&this.jam,push=p.spec?.kind!=='heli'&&this.G.ctl.gas>.3&&Math.abs(p.v)<.5&&!this.air()&&this.hold<=0;this.stuck=push?this.stuck+.1:Math.max(0,this.stuck-.05);if(this.stuck>2.5)this.hud.action('reset',jam?'Go past the jam':'Back to the road',()=>{this.stuck=0;this.hud.action('reset',null);this.toRoad()});else if(this.stuck<=0)this.hud.action('reset',null)}
  toRoad(){const p=this.G.player,W=this.G.world;let q=null;if(this.path){const P=this.path,L=this.G.traffic?.list||[],hl=(p.spec?.len||1.8)/2,at=d=>{let i=1;while(i<P.pts.length-1&&P.cum[i]<d)i++;const a=P.pts[i-1],b=P.pts[i],t=Math.max(0,Math.min(1,(d-P.cum[i-1])/(P.cum[i]-P.cum[i-1]||1)));return{x:a[0]+(b[0]-a[0])*t,z:a[1]+(b[1]-a[1])*t,h:Math.atan2(b[0]-a[0],b[1]-a[1])}};q=at(P.d);
    // a jam ahead: come out in front of it
    for(let d=P.d;d<Math.min(P.d+48,P.cum[P.cum.length-1]);d+=3){const o=at(d);if(!L.some(v=>Math.hypot(v.x-o.x,v.z-o.z)<(v.spec?.len||4)/2+hl+.8)){q=o;break}}}else{const n=this.nav.near(p.pos.x,p.pos.z,Math.min(1,this.size())),d=Math.cos(p.h-n.h)<0?-1:1;q=this.nav.P(n.e,n.s,d)}const c={x:q.x,z:q.z};W.collide(c,.6,(W.height(q.x,q.z,p.pos.y)??p.pos.y)+.5);p.place(c.x,c.z,q.h)}
  // no job: is the player near a place where one starts?
  idle(dt){if((this.idT=(this.idT||0)-dt)>0)return;this.idT=.25;const p=this.G.player;this.events.tick(.25);let best=null,bd=9;if(!this.air())for(const g of this.givers){const d=Math.hypot(g.x-p.pos.x,g.z-p.pos.z);if(d<bd&&!this.locked(g.kind)){bd=d;best=g}}
    if(best!==this.nearG){this.nearG=best;if(best)this.hud.action('job',best.kind.id==='panel'?best.kind.title:'Start: '+(best.kind.short||best.kind.title),()=>this.start(best.kind,{shop:best.id.startsWith('momo_')?best:null}));else this.hud.action('job',null);this.dirty=true}}
  // cycling is quicker for a while after something good to eat
  legs(on){tune(this.save.d.up,this.save.d);if(on){const s=SPECS.bike;s.top*=1.13;s.fast*=1.13;s.acc*=1.25}this.legT=on}
  locked(k){return(k.level||0)>this.save.level}
  frame(dt){const G=this.G;if(!G.player)return;const p=G.player.pos;if((this.drT=(this.drT||0)-dt)<0){this.drT=.12;this.rings();const j=this.active,on=this.path&&G.started&&!this.air()&&!j?.noTrail&&G.camera.mode!=='free';this.draw.trail(on?this.path.pts:null,on?this.path.cum:null,on?this.path.d:0)}
    this.active?.frame?.(dt);const g=this.goal;if(g){let x=g.x,z=g.z,y=g.y??p.y;const P=this.path;if(P&&!this.air()&&this.togo>22){let i=P.i+1;while(i<P.pts.length-1&&P.cum[i]<P.d+14)i++;x=P.pts[i][0];z=P.pts[i][1];y=p.y}this.draw.point(x,y,z,!this.hud.has('objective')&&G.camera.mode!=='free'&&Math.hypot(g.x-p.x,g.z-p.z)>g.r&&(!P||j_air(this)||Math.abs(wrap(Math.atan2(x-p.x,z-p.z)-G.camera.heading))>.6))}else this.draw.point(0,0,0,false);
    this.finds.frame?.(dt);this.draw.frame(dt);this.friend.frame(dt);this.fun.frame(dt);this.gear.frame(dt)}
  // rings and map markers: rebuilt eight times a second at most
  rings(){const p=this.G.player.pos,W=this.G.world,L=[],mk=[],g=this.goal,j=this.active;
    if(g){if(g.y!==null&&g.ring!==false)L.push({x:g.x,y:g.y,z:g.z,r:g.r,color:g.color,beam:g.beam,pulse:true});mk.push({x:g.x,z:g.z,icon:g.icon,color:g.color,label:g.label,id:'goal'})}
    if(j){if(j.rings)j.rings(L,mk)}else{for(const s of this.givers){const d=Math.hypot(s.x-p.x,s.z-p.z),lock=this.locked(s.kind);mk.push({x:s.x,z:s.z,icon:s.icon,color:lock?'#7c8a85':s.color,label:lock?`${s.label} (opens at: ${LEVELS[s.kind.level][0]})`:s.label,id:s.id});if(d<220&&!lock&&d<(this.G.ui?.screen?.reach??1e9)){const y=W.height(s.x,s.z);if(y!==null)L.push({x:s.x,y,z:s.z,r:3,color:s.color,beam:d<130?9:14})}}if((this.G.ui?.screen?.reach??1)>0)this.events.rings(L,mk)}this.fun.rings(L);
    this.finds.rings(L,mk);this.draw.ringsAt(L);this.markers=mk}
}
