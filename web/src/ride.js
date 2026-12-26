// Riding along as a passenger. Wave down an e-rickshaw, sit in the back, be driven through the real traffic, get off where you like.
// The vehicle stays an ordinary one of traffic.js: v.hire (below) only says where it turns and where it pulls over. The player stays "on foot" for the
// rest of the game; player.carry moves him, player.posing makes him sit (as on the tube), player.seated = the vehicle he sits in
// (player.aboard, which others set too on the roof of a bus, only takes him out of the traffic's way).
import {THREEW,CAB} from './poses.js';
import {SPECS} from './specs.js';
import {Vehicle} from './traffic.js';
import {Heap} from './graph.js';
import {LIST} from './landmarks_list.js';
const K=63,INF=1e9,clamp=(x,a,b)=>x<a?a:x>b?b:x,wrap=a=>a-6.283185*Math.round(a/6.283185),pick=a=>a[Math.random()*a.length|0],ease=k=>k<=0?0:k>=1?1:k*k*(3-2*k),$=s=>document.querySelector(s),esc=s=>String(s).replace(/[<&"]/g,c=>({'<':'&lt;','&':'&amp;','"':'&quot;'})[c]);
// One line per vehicle that takes passengers. flat = rupees for just riding along, base and km = for a place, on = can be waved down.
// The seats come from poses.js. Next ones: put on:true, look at the pictures of the seats, give them stands of their own.
export const HIRE={
  ERick:{on:true,flat:20,base:15,km:5,most:40},ERick2:{on:true,flat:20,base:15,km:5,most:40},ERick3:{on:true,flat:20,base:15,km:5,most:40},
  AutoRickshaw:{flat:50,base:40,km:20,most:150},TukTuk:{flat:20,base:15,km:5,most:40},HiAce:{flat:25,base:20,km:5,most:50},IndianBus:{flat:25,base:20,km:5,most:50},MidiBus:{flat:25,base:20,km:5,most:50}};
// where some of them wait
const STANDS=[[243,-37],[78,760],[0,2],[88,510],[422,886]];
const MORE=[{id:'buspark_old',name:'Purano Buspark',ne:'पुरानो बसपार्क',x:0,z:2}];
const SAY={
  stop:['Aaunus, aaunus! Come, come!','Kaha jane? Where to?','Basnus, thau cha! Sit, there is space.','La, aaunus! Mind your head.'],
  loop:['La, jau! Off we go. Say it when you want to get off.','Ghumna jane? Just for the ride? Ramro!','Basnus, basnus. The battery is full, and so am I.'],
  to:['La, hunchha! {to} it is.','{to}? Chito pugchha. We will be there soon.','{to}, hajur. Hold the bar!'],
  talk:['Yo gadi le petrol khadaina. This one drinks no petrol. Only tea, for me.','Aaja ramro din cha. It is a good day today.','Bistarai, bistarai. Slowly we go, but we go.','Eight people fit in here. Nine, if they are friends.','Mero gadi, mero raja. My rickshaw is my king.','Jam ma pani hasnu parchha. In a jam too, one must smile.','The horn is for hello, hajur. Mostly.','Chiya khane bela bhayo. It is tea time. It is always tea time.'],
  rain:['Pani paryo! It rains. We have a roof, the motorbikes do not.'],night:['Rati shanta hunchha. At night it is quiet. I like it.'],
  bye:['Dhanyabad! Feri bhetaula. See you again!','La, ramrari janus! Go well.','Bistarai orlanus. Step down slowly. Bye bye!'],
  poor:['Paisa chaina? No money? Kehi chaina! Bring me a smile next time.','Empty pocket? Mine too, hajur. Janus, janus! Today is free.','Arko choti! Next time. Money comes, money goes.'],
  stuck:['Aiya, this jam has no end. Walking is quicker, hajur. No fare!','The rickshaw wants a rest. So do I. This one is free, hajur.'],
  fall:['Oho! Everybody fine? Good. The rickshaw is only tired. No fare!'],
  near:['La, pugyo! Here we are.','Aaipugyo! We have arrived.'],
  went:['The driver did not see you. Try the next one.']};
const seats=t=>{const w=THREEW[t],c=CAB[t],o=[];if(w?.n){const two=!!w.face,m=two?w.n/2:w.n;for(let i=0;i<w.n;i++){const j=i%m;o.push({x:two?(j-(m-1)/2)*(m>2?w.w:w.w*2):i?-.27:.27,z:i>=m?w.face[0]:w.bench[0],y:w.bench[1],f:i>=m,fl:w.floor??Math.max(.42,w.bench[1]-.38)})}}else if(c?.rows)for(const[z,x]of c.rows)o.push({x,z,y:(c.oy||0)+c.h[1],f:false,fl:c.fl??(c.oy||0)+.3});return o};

// what the driver of one vehicle has been asked to do; traffic.js asks choose() at a junction and think() ten times a second
class Hire{
  constructor(R,v,st){this.born=R.T.t;this.R=R;this.v=v;this.st=st;this.si=-1;this.halt=false;this.aim=null;this.t=0;this.q=0;this.go=0;this.age=0;this.D=null;v.hire=this;this.was=v.kept;v.kept=true}
  free(){const v=this.v;if(v.hire!==this)return;v.hire=null;v.kept=this.was;if(v.stop){v.stop=2;v.stopT=Math.min(v.stopT,1.2)}else v.stopT=20+Math.random()*30}
  // towards the place: always the way from where it is nearest
  choose(v,o,g){const D=this.D;if(!D)return null;let b=null,m=INF;for(const x of o){if(!g[x.i])continue;const c=D[x.i]+(x.e.shutT>this.R.T.t?160:0);if(c<m){m=c;b=x}}return b}
  pull(aim){this.halt=true;this.aim=aim||null;this.si=-1;this.q=0;this.slow=0;this.roll=0}
  start(){if(this.v.stop===2)this.go=.01;this.halt=false;this.si=-1}
  // path index of the place to go to, once it is on the path
  seen(){const v=this.v,A=this.at;if(!A)return-1;for(let i=Math.floor(v.u)+1;i<v.head-v.nS;i++){const s=i&K;if(v.ed[s]===A.e.id&&Math.abs(v.rk[s]-A.k)<=1&&(!A.d||v.rd[s]===A.d))return i}return-1}
  think(v,a,dt,w){const R=this.R;if(v.age<this.age)this.si=-1;this.age=v.age;
    if(v.stop===2){this.t+=dt;v.blink=-1;if(!this.go)return-3;v.blink=1;this.go+=dt;if(R.T.sideClear(v,-1,1.4)||this.go>7){v.stop=0;this.go=0;this.halt=false;this.t=0;v.blink=1}return-3}
    if(this.at&&!this.halt&&!this.pass){const j=this.seen();if(j>=0)this.pull(()=>j)}
    if(!this.halt)return a;if(this.si<v.u-1)this.s0=this.si=R.spot(v,this.aim?.()??-1);if(this.si<0){this.slow+=dt;if(this.slow>.3)a=Math.min(a,(3.2-v.v)*.8);return a}
    const D=R.along(v,this.si),off=Math.abs(v.off-w);this.roll+=dt;
    // not at the side yet: a little further, rather than stand in the middle of the road
    if(D<4&&off>.8&&this.roll<16&&!v.inJ){const n=R.spot(v,this.si+3);if(n>this.si&&n<this.s0+10){this.si=n;return Math.min(a,(2.4-v.v)*1.5)}}
    if(off>2)a=Math.min(a,(4.2-v.v)*.9);v.stop=D<45?1:0;if(v.stop)v.blink=-1;a=Math.min(a,(Math.sqrt(2.3*Math.max(0,D-.3))-v.v)*2.4);
    if(v.v<.25){this.q+=dt;if(D<1.7||this.q>2.5&&!v.inJ&&off<.8||this.q>12&&!v.inJ){v.stop=2;this.t=0;this.go=0}}else if(v.v>.8)this.q=0;return a}
}
export class Rides{
  constructor(G){this.G=G;this.H=null;this.me=null;this.ot=0;this.st=0;this.stands=[];this.cand=null;this.gone=0;this.carry=(dt,c)=>this.step(dt,c);this.pose=(p,dt)=>this.sit(p,dt);
    const css=document.createElement('style');css.textContent='body.aboard #pads,body.aboard #stick{display:none!important}body.aboard.touch #hud #acts{bottom:calc(var(--b) + 12px)}.fare{display:grid;gap:0}.fare p{margin:0 0 8px}';document.head.append(css);
    G.on('jobstart',()=>this.end());G.on('exit',()=>{this.ot=.6});
    G.on('begin',()=>{G.ui.rideBody=()=>this.list();$('#sheet')?.addEventListener('click',e=>{const b=e.target.closest('[data-ride]');if(!b)return;const id=b.dataset.ride;G.ui.close();if(id==='map')G.ui.open('map');else if(id==='loop')this.loop();else this.to(this.places().find(p=>p.id===id))})})}
  get T(){return this.G.traffic}
  get on(){return!!this.G.player.seated}
  places(){if(this.pl)return this.pl;const m=new Map;for(const p of[...this.G.places||[],...LIST,...MORE])if(p.id!=='helipad'&&!m.has(p.id))m.set(p.id,{id:p.id,name:p.name,ne:p.ne,x:p.x,z:p.z});return this.pl=[...m.values()]}
  // ---- roads. a way = edge + direction, numbered as in lanes.js
  ways(){const L=this.T.L;if(this.pre)return L;const n=L.next.length,P=this.pre=Array.from({length:n},()=>[]);for(let i=0;i<n;i++)for(const o of L.next[i]||[])P[o.i].push(i);return L}
  cost(i){const e=this.T.L.g.edges[i>>1];return e.len*(e.w<4.5?2.4:e.w<6?1.4:1)+4}
  // roads from which one gets everywhere and back again (some lanes in the map data hang on the rest by one end only)
loose(){for(const _ of this.loose_());return this.net}
  // the long sums are done in small pieces (yield), one per step, so that no picture has to wait for them
  *loose_(){if(this.net)return;const L=this.ways();yield;const g=L.good[1],n=L.next.length,go=function*(i0,f){const s=new Uint8Array(n),q=[i0];let c=1;s[i0]=1;while(q.length){const i=q.pop();if(f){for(const j of f[i])if(g[j]&&!s[j]){s[j]=1;q.push(j)}}else if(L.next[i])for(const o of L.next[i])if(g[o.i]&&!s[o.i]){s[o.i]=1;q.push(o.i)}if(++c%200===0)yield}return[s,c]};
    for(const e of L.live.filter(e=>e.main&&e.one&&!e.ring&&g[e.id*2]).sort((a,b)=>b.len-a.len).slice(0,8)){const[o,c]=yield*go(e.id*2);if(c<n*.3)continue;const[r]=yield*go(e.id*2,this.pre),N=new Uint8Array(n);for(let i=0;i<n;i++)N[i]=r[i]&o[i];return this.net=N}this.net=g}
  // the row of road nearest to a place where a car may go
  row(x,z){const L=this.ways(),g=this.loose();let b=null,m=INF;for(const e of L.live){if(e.x0===undefined)L.g.box2(e);if(!e.main||e.ring||!g[e.id*2]&&!g[e.id*2+1]||x<e.x0-m||x>e.x1+m||z<e.z0-m||z>e.z1+m)continue;const cut=Math.min(5,e.rows/2-.5|0);for(let k=cut;k<e.rows-cut;k++){const d=Math.hypot(e.X[k]-x,e.Z[k]-z)+(e.w<5?14:0);if(d<m){m=d;b={e,k}}}}return b}
  // cost from the start of every way to that row (towards = the way there), or from a vehicle to every way (from)
  table(A,kind=0){const g=this.table_(A,kind);for(;;){const r=g.next();if(r.done)return r.value}}
  *table_(A,kind=0){const L=this.ways(),g=L.good[kind],n=L.next.length,D=new Float32Array(n).fill(INF),Q=new Heap,done=new Uint8Array(n);for(const d of[0,1]){const i=A.e.id*2+d;if(g[i]&&(!A.d||A.d===(d?-1:1))){D[i]=(d?A.e.rows-1-A.k:A.k)*A.e.step;Q.put(i,D[i])}}
    for(let c=1;;c++){if(c%120===0)yield;const i=Q.take();if(i<0)break;if(done[i])continue;done[i]=1;for(const j of this.pre[i]){if(!g[j])continue;const c=D[i]+this.cost(j);if(c<D[j]){D[j]=c;Q.put(j,c)}}}return D}
  from(v){const L=this.ways(),g=L.good[v.kind],n=L.next.length,D=new Float32Array(n).fill(INF),Q=new Heap,done=new Uint8Array(n),i0=v.ge.id*2+(v.gd<0?1:0);for(const o of L.next[i0]||[])if(g[o.i]){D[o.i]=this.left(v);Q.put(o.i,D[o.i])}
    for(;;){const i=Q.take();if(i<0)break;if(done[i])continue;done[i]=1;const c=D[i]+L.g.edges[i>>1].len;for(const o of L.next[i]||[])if(g[o.i]&&c<D[o.i]){D[o.i]=c;Q.put(o.i,c)}}return D}
  // metres of path and road before the next junction it has not chosen at yet
  left(v){let d=0;for(let i=Math.floor(v.u);i<v.head-v.nS-1;i++)d+=v.sl[i&K];return d+Math.max(0,v.ge.rows-v.gk+v.nS)*v.ge.step}
  metres(F,A){let m=INF;for(const d of[0,1]){const i=A.e.id*2+d;if(F[i]<INF)m=Math.min(m,F[i]+(d?A.e.rows-1-A.k:A.k)*A.e.step)}return m}
  // metres still to go
  togo(h=this.H){const j=h.seen();if(j>=0)return this.along(h.v,j);if(!h.F||(h.ft=(h.ft||0)-1)<0){h.F=this.from(h.v);h.ft=20}return this.metres(h.F,h.at)}
  along(v,i){const a=Math.floor(v.u);if(i<=a)return i<a?-1:0;let d=v.sl[a&K]*(1-(v.u-a));for(let k=a+1;k<i;k++)d+=v.sl[k&K];return d}
  // where to pull over: near path index `aim` (or as soon as it can stop), not at a junction, best where the road is wide
  spot(v,aim){const i0=Math.floor(v.u),end=v.head-v.nS-2,need=v.v*v.v/2+1;let b=-1,m=INF,d=v.sl[i0&K]*(1-(v.u-i0));const bad=i=>{for(let k=Math.max(i0-3,i-4);k<=Math.min(i+4,v.head);k++)if(v.nd[k&K])return true;return false};for(let i=i0+1;i<end;i++){const s=i&K,e=this.T.L.g.edges[v.ed[s]],w=v.hi[s]-v.hw*2;if(d>=need&&!e.ring&&!bad(i)){const c=(aim>=0?Math.abs(i-aim)*2:d*.6)+(e.one||w>1.9?0:(1.9-w)*7);if(c<m){m=c;b=i}}d+=v.sl[s]}return b}
  // ---- who is there to be waved down
  offer(){const G=this.G,p=G.player,T=this.T;if(!T?.on||p.mode!=='walk'||p.air||p.carry||p.posing||p.seated||G.camera.mode==='free'||G.jobs?.active||G.jobs?.hold>0||G.ui?.steps&&!G.ui.quietTip||p.swim>.5||p.stun>0)return null;let b=null,m=INF;const x=p.pos.x,z=p.pos.z;
    for(const v of T.list){if(!HIRE[v.type]?.on||v.loose||v.gone||v.fd||v.fade<1||v.tt>0||v.lie||v.hire&&v.hire.free_===undefined||Math.abs(v.y-p.pos.y)>2.5)continue;const dx=x-v.x,dz=z-v.z,d=Math.hypot(dx,dz);if(d>25||d>=m)continue;const lo=dx*v.fx+dz*v.fz;if(v.v>.6&&lo<-5)continue;const r=G.crowd?.rides.get(v);if(!r||r.length>=1+this.seats(v).length)continue;
      if(v.v>.6&&!this.meets(v,15))continue;m=d;b=v}return b}
  seats(v){return(this.sc??={})[v.type]??=seats(v.type)}
  taken(v){return(this.G.crowd?.rides.get(v)||[]).slice(1)}
  empty(v){const r=this.taken(v),me=this.me?.v===v?this.me.s:null;return this.seats(v).filter(s=>s!==me&&!r.some(a=>!!a.face===s.f&&Math.abs(a.ox-s.x)<.2))}
  // does the way it has chosen so far lead past him?
  meets(v,r){const P=this.G.player.pos,i=this.close(v);return i>=0&&Math.hypot(v.sx[i&K]-P.x,v.sz[i&K]-P.z)<=r}
  close(v){const p=this.G.player.pos;let b=-1,m=INF;for(let i=Math.floor(v.u);i<v.head-v.nS-1;i++){const s=i&K,d=(v.sx[s]-p.x)**2+(v.sz[s]-p.z)**2;if(d<m){m=d;b=i}}return b}
  hail(v=this.offer()||this.cand/* what the button was offered for a moment ago */){if(!v||this.H||v.gone||v.loose||v.hire&&v.hire.free_===undefined)return false;const p=this.G.player,h=v.hire||new Hire(this,v,'come');this.stands=this.stands.filter(q=>q!==h);h.st='come';h.pass=0;h.free_=undefined;h.at=h.D=null;h.wt=0;h.go=0;this.H=h;if(v.stop!==2)h.pull(()=>this.close(v));p.h+=wrap(Math.atan2(v.x-p.pos.x,v.z-p.pos.z)-p.h)*.9;this.G.moves?.ride.gesture('wave');this.show();return true}
  // ---- the driver talks
  line(k,o={}){const l=typeof k==='string'?SAY[k]:k;if(!l?.length)return;let t=pick(l);if(l.length>1)while(t===this.lastL)t=pick(l);this.lastL=t;this.G.jobs?.hud.say('Driver: '+t.replace('{to}',o.to||''),o.s||4)}
  // ---- boards: never more than two
  show(){this.boards();this.G.ui?.fits?.()}
  boards(){const u=this.G.ui,h=this.H,on=this.on,me=this.me;document.body.classList.toggle('aboard',on);if(!u?.action)return;const c=this.cand;if(!h){u.action('rideoff',null);return u.action('ride',c?'Ride along':null,()=>this.hail(),'car')}
    if(!on){u.action('ride',null);return u.action('rideoff',me?null:'Never mind',()=>this.end(),'x')}const busy=h.st==='off'||me?.a==='down';
    if(busy||me?.a==='up'){u.action('ride',null);return u.action('rideoff',busy?'Pulling over':null,()=>{},'out')}
    if(h.place&&!h.lp)u.action('ride','Arrive now',()=>this.skip(),'fast');else u.action('ride','Where to?',()=>u.open('ride'),'map');u.action('rideoff','Get off',()=>this.off(),'out')}
  task(){const h=this.H,J=this.G.jobs;if(!J||J.active)return;if(!this.on||!h?.place)return this.tk&&(this.tk=0,J.hud.objective(null));this.tk=1;const m=h.at?this.togo():INF,far=m>=INF?'':m<950?Math.max(10,Math.round(m/10)*10)+' m':(m/1000).toFixed(1)+' km';J.hud.objective(h.lp?{title:'Riding along',sub:`Rs ${h.fare} · next stop: ${h.place.name}`}:{title:h.place.name,sub:`Rs ${h.fare}${far?' · '+far+' to go':''}`})}
  // ---- where to
  fare(v,m){const f=HIRE[v.type]||HIRE.ERick;return Math.min(f.most,f.base+f.km*Math.ceil(m/1000))}
  far(m){return m<950?Math.max(10,Math.round(m/10)*10)+' m':(m/1000).toFixed(1)+' km'}
  list(){const h=this.H;if(!h||!this.on)return'<p>First wave down an e-rickshaw.</p>';const F=this.from(h.v),l=[];for(const p of this.places()){const A=p.row??=this.row(p.x,p.z),m=A?this.metres(F,A):INF;if(m<INF&&m>120&&Math.hypot(p.x-h.v.x,p.z-h.v.z)>90)l.push([m,p])}l.sort((a,b)=>a[0]-b[0]);
    // eight are enough: the near ones, and the best known further away
    const best=['traffic_chowk','bus_park','buspark_old','hospital','bhatbhateni','golpark'],top=l.slice(0,8);for(const q of l.slice(8))if(best.includes(q[1].id)){const i=top.findLastIndex(t=>!best.includes(t[1].id));if(i<0)break;top.splice(i,1);top.push(q)}
    return`<div class="row job"><div class="jt"><b>Just ride along</b><small>From stop to stop, as long as you like</small></div><button class="big" data-ride="loop">Rs ${(HIRE[h.v.type]||HIRE.ERick).flat}</button></div>`+top.map(([m,p])=>`<div class="row job"><div class="jt"><b>${esc(p.name)}</b><small>${this.far(m)}</small></div><button class="big" data-ride="${p.id}">Rs ${this.fare(h.v,m)}</button></div>`).join('')+'<div class="row job"><div class="jt"><b>Somewhere else</b><small>Touch any place on the map</small></div><button class="big" data-ride="map">Map</button></div>'}
  // p: {name,x,z}. false when no road goes there
  to(p,quiet){const h=this.H;if(!h||!p||!this.on)return false;const F=this.from(h.v);let A=p.row||this.row(p.x,p.z),m=A?this.metres(F,A):INF;if(m>=INF){/* a lane turned out too narrow meanwhile: look again */this.net=null;A=p.row=this.row(p.x,p.z);m=A?this.metres(F,A):INF}if(m>=INF)return this.no();h.at=A;h.D=this.table(A,h.v.kind);h.F=null;h.place={id:p.id,name:p.name==='This spot'?'your place on the map':p.name,ne:p.ne,x:p.x,z:p.z};h.lp=false;h.fare=this.fare(h.v,m);h.st='ride';h.start();if(!quiet)this.line('to',{to:h.place.name[0].toUpperCase()+h.place.name.slice(1)});this.show();this.task();return true}
  no(){this.G.ui?.say('No road goes there for a rickshaw. Pick another place.',3);return false}
  // round the town, from one known place to the next
  loop(quiet){const h=this.H;if(!h||!this.on)return;const F=this.from(h.v),l=[];for(const p of this.places()){const A=p.row??=this.row(p.x,p.z),m=A?this.metres(F,A):INF;if(m>250&&m<1700&&p.id!==h.was_&&A.e.w>=5)l.push([m,p,A])}h.fare=(HIRE[h.v.type]||HIRE.ERick).flat;const q=l.length?pick(l):null;h.lp=true;h.st='ride';h.start();if(q){h.was_=h.place?.id;h.at=q[2];h.D=this.table(q[2],h.v.kind);h.F=null;h.place={...q[1]}}else{h.at=h.D=null;h.place={name:'the next corner'}}if(!quiet)this.line('loop');this.show();this.task()}
  // ---- getting off
  off(){const h=this.H;if(!h||!this.on||this.me.a!=='sit'||h.st==='off')return false;h.st='off';h.tries=0;h.at=null;if(h.v.stop===2)h.t=9;else h.pull();this.show();return true}
  pay(){const h=this.H,J=this.G.jobs,f=h.fare||0;if(!J||!f||h.paid)return;h.paid=1;if(J.money<f)return this.line('poor',{s:5});J.pay(-f);this.G.sound?.acts?.play?.('coins',h.v,.5,1);this.line('bye');this.G.ui?.say?.(`Rs ${f}. `+(this.lastL||''),4)}
  // a free place on the ground beside it, the left side first
  door(v,all){const w=this.G.world,s=v.spec,z=this.doorZ(v),y=v.y;for(const[a,o]of[[1,z],[1,z-.7],[1,z+1.2],...(all?[[-1,z],[0,-s.len/2-.6]]:[])]){const X=a*(v.hw+.42),x=v.x+v.fz*X+v.fx*o,Z=v.z-v.fx*X+v.fz*o,q={x,z:Z},g=w.height(x,Z,y+.6);if(g===null||Math.abs(g-y)>.7||w.cliff(x,Z,g)||w.inside(x,g+.8,Z)||w.collide(q,.3,g+.5))continue;if(this.G.river?.depth?.(x,Z)>.2)continue;let ok=true;for(const o of this.T.list)if(o!==v&&Math.abs(o.x-x)+Math.abs(o.z-Z)<9){const dx=x-o.x,dz=Z-o.z,al=dx*o.fx+dz*o.fz,la=Math.abs(dx*o.fz-dz*o.fx);if(la<o.hw+.45&&al>-o.hl-.4&&al<o.hl+.5+o.v*1.4)ok=false}if(ok)return{x,z:Z,y:g,a}}return null}
  doorZ(v){const w=THREEW[v.type];return w?.face?(w.face[0]+w.bench[0])/2:w?.bench?w.bench[0]+.35:0}
  // at once, with the picture dark for a moment: paid, and beside the road there
  async skip(){const h=this.H,G=this.G;if(!h?.at||!this.on)return;const{e,k}=h.at,D=h.D,L=this.T.L,g=L.good[1],a=e.id*2,F=this.from(h.v),d=!g[a+1]||g[a]&&F[a]<=F[a+1]?1:-1,H=Math.atan2(e.TX[k]*d,e.TZ[k]*d),pl=h.place;this.pay();this.end();G.crowd&&(this.ot=2);return G.ui.travel({name:pl.name[0].toUpperCase()+pl.name.slice(1),ne:pl.ne,x:pl.x,z:pl.z,road:{x:e.X[k],z:e.Z[k],h:H,e:{w:(e.w/2+.5)/.22}}})}
  // everything back as it was. at = where he stands then
  end(at){const p=this.G.player,h=this.H,me=this.me;this.H=null;this.me=null;this.cand=null;this.ot=.5;if(h)h.free();if(p.carry===this.carry)p.carry=null;if(p.posing===this.pose){p.posing=null;p.rider.blend(.35)}if(p.seated){p.seated=p.aboard=null;p.eye=null;p.tilt.rotation.set(0,0,0);if(this.G.sound?.rad?.left?.ride)this.G.sound.rad.left=null}
    if(at){p.place(at.x,at.z,at.h??p.h);if(this.G.camera)this.G.camera.first=false}this.show();this.task()}
  // out beside it now, wherever that is: another vehicle was picked, or it is gone
  bail(k){const v=this.H?.v,p=this.G.player;if(!v||!this.on)return this.end();let q=this.door(v,true);if(!q){const n=this.G.graph.nearest(p.pos.x,p.pos.z);if(n){const o=n.e.w/2+.4;q={x:n.x+Math.cos(n.h)*o,z:n.z-Math.sin(n.h)*o}}}if(k)this.line(k,{s:5});this.end(q)}
  // ---- sixty times a second instead of walking: to the door, up, sitting, down
  walkTo(v){const p=this.G.player,dx=p.pos.x-v.x,dz=p.pos.z-v.z,la=dx*v.fz-dz*v.fx;this.me={v,a:'walk',side:la<-v.hw?-1:1,t:0,x:p.pos.x,z:p.pos.z,s:null};p.carry=this.carry;this.show()}
  up(v,by){const p=this.G.player,l=this.empty(v);if(!l.length){this.G.ui?.say('Full! Try the next one.',2.5);return this.end()}const s=l.filter(s=>!s.f).sort((a,b)=>Math.abs(b.x)-Math.abs(a.x)||b.x-a.x)[0]||l[0];this.me={v,a:by==='sit'?'sit':'up',s,t:0,x:p.pos.x,y:p.pos.y,z:p.pos.z,h:p.h,ho:p.h};p.carry=this.carry;p.posing=this.pose;p.seated=p.aboard=v;p.v=p.vx=p.vz=p.vy=0;p.accel=0;p.eye=[(s.f?-s.z:s.z)+.13,s.y+.83,s.f?s.x:-s.x];p.rider.blend(.45);this.G.camera.yaw=wrap(this.G.camera.heading-v.h);this.G.camera.camH=v.h;const h=this.H;h.st='board';h.bt=0;this.G.emit('board',v);this.show()}
  step(dt,c){const p=this.G.player,me=this.me,P=p.pos;if(!me)return void(p.carry=null);p.air=false;p.airT=0;p.vy=0;const v=me.v;
    if(me.a==='walk'){if(Math.hypot(c.x,c.y)>.35||v.stop!==2||me.t>9){p.carry=null;this.me=null;if(this.H)this.H.wait=1;return this.show()}me.t+=dt;const w=this.G.world,dx=P.x-v.x,dz=P.z-v.z,la=dx*v.fz-dz*v.fx,al=dx*v.fx+dz*v.fz,Z=this.doorZ(v),X=me.side*(v.hw+.42),far=Math.abs(al)>v.hl-.2&&Math.abs(la)<v.hw+.3,tx=far?me.side*(v.hw+.75):X,tz=far?Math.sign(al)*(v.hl+.35):Z,ex=tx-la,ez=tz-al,d=Math.hypot(ex,ez),gx=(ex*v.fz+ez*v.fx)/(d||1),gz=(-ex*v.fx+ez*v.fz)/(d||1),sp=Math.min(d>5?3.6:1.9,p.v+7*dt);if(!far&&d<.3)return this.up(v);
      p.h+=wrap(Math.atan2(gx,gz)-p.h)*Math.min(1,9*dt);P.x+=gx*sp*dt;P.z+=gz*sp*dt;w.collide(P,.28,P.y+.5);const g=p.support(P.x,P.z,P.y+.5);if(g>-900){P.y+=(g-P.y)*Math.min(1,18*dt);p.lastG=P.y}p.v=sp;p.vx=gx*sp;p.vz=gz*sp;return}
    if(Math.hypot(P.x-me.lx,P.z-me.lz)>3.5)return this.end();   // put somewhere else by another part of the game
    p.v=0;this.follow();me.lx=P.x;me.lz=P.z}
  // his place in the world, from the vehicle
  follow(){const p=this.G.player,me=this.me,v=me.v,s=me.s,P=p.pos,h=v.h+(s.f?Math.PI:0);let x=v.x+v.fz*s.x+v.fx*s.z,z=v.z-v.fx*s.x+v.fz*s.z,y=v.y,k=1;if(me.a==='up')k=ease(me.t/.8);else if(me.a==='down')k=1-ease(me.t/.7);const q=me.a==='down'?me.to:me;if(k<1){x=q.x+(x-q.x)*k;z=q.z+(z-q.z)*k;y=q.y+(y-q.y)*k}P.set(x,y,z);p.lastG=y;p.h=k<1?q.h+wrap(h-q.h)*k:h;me.k=k}
  // the sitting body: the root of the player's figure is put on the vehicle, the hips on the seat
  root(p){const me=this.me,v=me.v,s=me.s,k=me.k??1,f=s.f?-1:1,h=v.h+(s.f?Math.PI:0),hx=f*s.x,hz=f*s.z,r=p.root;let x=v.x,y=v.y+(v.bob||0),z=v.z,H=h;if(k<1){const q=me.a==='down'?me.to:me,S=Math.sin(q.h),C=Math.cos(q.h);x=(q.x-S*hz-C*hx)*(1-k)+x*k;z=(q.z-C*hz+S*hx)*(1-k)+z*k;y=(q.y??y)*(1-k)+y*k;H=q.h+wrap(h-q.h)*k}r.position.set(x,y,z);r.rotation.y=H;p.tilt.rotation.set(-(v.pitch||0)*f*k,0,(v.roll||0)*f*k,'YXZ')}
  sit(p,dt){const me=this.me;if(!me||me.a==='walk')return false;const R=p.rider,s=me.s,f=s.f?-1:1,x=f*s.x,z=f*s.z,y=s.y+.095,t=this.G.time,sw=clamp((me.v.yaw||0)*me.v.v*.02,-.12,.12);p.vis.copy(p.pos);p.visH=p.h;this.root(p);R.hip.set(x,y,z);R.lean=[-.08,.02,.03,.03,.04,.02];R.knee.set(.15,.6,1);R.elbow.set(.55,-1,-.35);R.wrist.set(-.15,-.4,.9);R.grip=.3;R.toe=0;R.look=Math.sin(t*.23)*.5+Math.sin(t*.61)*.2;
    const sit=this.G.camera.view==='first'?0:sw;R.lean[1]+=Math.abs(sit)*.2;R.hand.L.set(x+.13,y+.13,z+.32);R.hand.R.set(x-.13,y+.13,z+.32);const F=(s.fl??.4)+.1;R.foot.L.set(x+.11,F,z+.46);R.foot.R.set(x-.11,F,z+.46);R.pose(dt);return true}
  // ---- passengers get on and off at the stops
  swapSeats(v){const C=this.G.crowd,r=C?.rides.get(v);if(!r)return;let n=0;for(let i=r.length-1;i>0&&n<2;i--)if(Math.random()<.45){const a=r[i],q=this.door(v);if(!q)break;const p=C.make(a.who,q.x+v.fx*(n*.8-.4),q.y,q.z+v.fz*(n*.8-.4),v.h+1.57);p.a.top=a.top;p.a.low=a.low;p.a.gear=a.gear;p.a.look=a.look;p.scale=a.look.size;p.state='stare';p.by=true;p.t=1+Math.random()*2;p.stand=true;p.a.play('idle');a.free();r.splice(i,1);n++}
    // who walks past close by may want to come along
    if(r.length-1<(this.G.q.low?2:4)&&this.empty(v).length>1)for(const p of[...C.list]){if(p.by||p.state!=='walk'||p.grp||/boy|girl/.test(p.who)||(p.x-v.x)**2+(p.z-v.z)**2>16)continue;const s=pick(this.empty(v)),th=THREEW[v.type];if(!s||!th?.bench)break;const a=C.actors.add(C.idx[p.who]??0,{top:p.a.top,low:p.a.low,look:p.a.look});a.gear=(p.a.gear||[]).filter(g=>/topi|beanie|scarf|skull/.test(g[0]));a.ride='back';a.ox=s.x;a.oz=s.f?s.z+th.bench[0]:0;a.face=s.f;a.size=.94;a.oy=(th.bench[1]+.09)*.06;a.shade=0;a.who=p.who;r.push(a);C.drop(p);break}}
  // ---- once per step, after the traffic
  tick(dt){const G=this.G,p=G.player,T=this.T;if(!G.started||!T?.on)return;const h=this.H;if(this.job){if(this.job.next().done)this.job=null}else if((this.st-=dt)<0){this.st=1.5;this.job=this.waiting()}
    if(!h){if((this.ot-=dt)<0){this.ot=.25;const c=this.offer();if(!!c!==!!this.cand){this.cand=c;this.show()}else this.cand=c}return}
    const v=h.v,me=this.me;if(v.gone||!T.list.includes(v)){if(this.on)this.bail('stuck');else{this.end();if(p.mode==='walk')this.line('went')}return}
    if(!this.on){if(p.mode!=='walk'||G.jobs?.active||G.camera.mode==='free'){return this.end()}h.wt+=dt;const d=Math.hypot(p.pos.x-v.x,p.pos.z-v.z);if(d>60||v.loose||h.wt>(v.stop===2?60:30)){this.end();return this.line('went')}if(v.stop!==2)return;if(!h.said){h.said=1;h.wt=0;this.line('stop',{s:3})}if(me)return;const dx=p.pos.x-v.x,dz=p.pos.z-v.z,la=Math.abs(dx*v.fz-dz*v.fx)-v.hw,al=Math.abs(dx*v.fx+dz*v.fz)-v.hl;if(!p.air&&!p.carry&&(h.wait?Math.max(la,al)<.75:d<12&&!this.wall(v)))return h.wait?this.up(v):this.walkTo(v);if(!h.told&&h.wt>1.5){h.told=1;G.ui?.say('He waits for you. Walk to the e-rickshaw.',3)}return}
    if(p.mode!=='walk'||p.carry!==this.carry)return this.end();
    me.t+=dt;if(me.a!=='walk')this.follow(),me.lx=p.pos.x,me.lz=p.pos.z;
    if(v.loose&&Math.abs(v.lie||0)>.6)return this.bail('fall');
    if(me.a==='up'){if(me.t>.85){me.a='sit';me.t=0;h.bt=0;this.show()}return}
    if(me.a==='down'){if(me.t>=.7){const q=me.to;this.end({x:q.x,z:q.z,h:q.h})}return}
    // seated
    if(h.st==='board'){if((h.bt+=dt)>.5){this.music(v);this.loop();if(!h.met){h.met=1;G.ui?.say(`${G.touch?'Drag':'Move the mouse'} to look around. Rs ${h.fare} wherever you get off.`,4)}}return}
    if(v.stop===2){h.still=0;if(h.st==='off'){if(h.t>.35){const q=this.door(v,h.tries>0);if(q){this.pay();this.me={...me,a:'down',t:0,to:{...q,h:v.h+(q.a<0?-1.57:1.57)}};p.rider.blend(.5);return this.show()}if(++h.tries>3)return this.bail();h.t=0;h.start();h.next=3}}
      else if(h.place&&h.halt){if(!h.lp){if(h.t>.4){h.st='off';h.t=9;this.line('near',{s:3});this.show()}}else if(h.t>1&&!h.sw){h.sw=1;this.swapSeats(v)}else if(h.t>4.5){h.sw=0;this.loop(true)}}}
    else if(h.next>0){if((h.next-=dt)<=0)h.pull()}
    // held up for long: first it squeezes through, then it is put past the knot, and in the end one walks
    const q=h.p0??=[v.x,v.z];if(Math.hypot(v.x-q[0],v.z-q[1])>5||v.stop===2){q[0]=v.x;q[1]=v.z;h.still=0}else h.still=(h.still||0)+dt;if(h.still>14&&!v.loose)v.knot=Math.max(v.knot,5);if(h.still>28&&!v.loose&&!h.jt){h.jt=1;this.past(v)}if(h.still>50)return this.bail('stuck');if(h.still<5)h.jt=0;
    if((this.lt=(this.lt||0)-dt)<0){this.lt=.5;this.task();const r=G.sound?.rad;if(r?.left?.ride)Object.assign(r.left,{x:v.x,z:v.z,t:G.time})}
    if((h.say=(h.say??22+Math.random()*10)-dt)<0){h.say=34+Math.random()*26;const wet=(G.weather?.rain||0)>.2;this.line(wet&&!h.wet?(h.wet=1,'rain'):G.night>.6&&!h.dark?(h.dark=1,'night'):'talk')}}
  // a wall, fence or railing between him and the vehicle?
  wall(v){const p=this.G.player.pos,w=this.G.world,dx=v.x-p.x,dz=v.z-p.z,d=Math.hypot(dx,dz)||1;for(let s=.5;s<d;s+=.4){const q={x:p.x+dx/d*s,z:p.z+dz/d*s},ex=q.x-v.x,ez=q.z-v.z;if(Math.abs(ex*v.fx+ez*v.fz)<v.hl+.5&&Math.abs(ex*v.fz-ez*v.fx)<v.hw+.5)return false;if(w.collide(q,.2,p.y+.5)||Math.abs((w.height(q.x,q.z,p.y+.6)??p.y)-p.y)>.8)return true}return false}
  // every third one has the radio on (sound.js plays it like the radio of a vehicle one has left)
  music(v){const r=this.G.sound?.rad;if(!r||v.id%3||this.G.sound.st<0||r.left)return;r.left={ride:1,x:v.x,z:v.z,key:v.id%2?'dohori':'radio2',t:this.G.time}}
  // on the path a little further on, past what holds it up, the picture dark for a moment
  async past(v){const T=this.T,c=this.G.jobs?.hud;c?.curtain(true);await new Promise(r=>setTimeout(r,260));if(this.H?.v===v&&!v.gone&&!v.loose){const L=T.L.g.edges,P=[];for(let i=Math.floor(v.u)+5;i<v.head-v.nS-1;i++)P.push([L[v.ed[i&K]],v.rk[i&K],v.rd[i&K]]);for(const[e,k,d]of P)if(this.put(v,e,k,d,.4)){this.H.si=-1;this.H.F=null;if(this.H.halt&&this.H.at)this.H.halt=false;break}if(this.me)this.follow(),this.me.lx=this.G.player.pos.x,this.me.lz=this.G.player.pos.z}c?.curtain(false)}
  // put a vehicle on a row of road; everything as before when there is no room
  put(v,e,k,d,sp){const T=this.T,old={};for(const q in v){const a=v[q];old[q]=ArrayBuffer.isView(a)?a.slice():a}const i=T.list.indexOf(v);if(i>=0)T.list.splice(i,1);const ok=T.place(v,e,k,d,sp);if(i>=0)T.list.push(v);if(!ok)for(const q in old){const a=old[q];if(ArrayBuffer.isView(a))v[q].set(a);else v[q]=a}else{v.id=old.id;v.stop=0}return ok}
  bring(type,e,k,d,sp){const T=this.T,v=new Vehicle(type);v.met(1,T.list);if(!this.put(v,e,k,d,sp))return null;T.list.push(v);this.G.world.movers.add(v);T.stats.spawn++;return v}
  kinds(){const S=this.T.draw?.sets||{},L=this.T.draw?.fleet.list;return Object.keys(HIRE).filter(t=>HIRE[t].on&&S[t]?.lod.length&&(!L||L.has(t)))}
  // ---- the stands: one waits there at the side for a minute or two, then drives on
  *waiting(){const T=this.T,G=this.G,f=G.camera.focus;for(let i=this.stands.length;i--;){const h=this.stands[i],v=h.v;if(v.gone||v.hire!==h){this.stands.splice(i,1);continue}if(v.loose||h.st==='pass'&&(T.t-h.born>50||this.on||h.seen()>=0&&this.along(v,h.seen())<4)||v.stop===2&&h.t>h.until||Math.hypot(v.x-f.x,v.z-f.z)>T.R*1.05||v.still>9){this.stands.splice(i,1);h.free()}}
    if(T.density<.6||!T.seeded||G.jobs?.active)return;yield*this.loose_();yield*this.passing();yield;const near=this.sd??=STANDS.map(([x,z])=>({x,z,next:0}));for(const s of near){const d=Math.hypot(s.x-f.x,s.z-f.z);if(d>T.R*.92||T.t<s.next||this.stands.some(h=>h.s===s))continue;if(!s.at)yield;const q=s.at??=this.bay(s);if(!q)continue;const X=q.e.X[q.k],Z=q.e.Z[q.k],dd=Math.hypot(X-f.x,Z-f.z);if(dd<30||!T.hidden(X,Z,dd)&&dd<150){/* in view: it comes by road */s.next=T.t+8;const h=yield*this.send(q,'stand');if(h){h.s=s;h.until=70+Math.random()*70;s.next=T.t+25;return}continue}const t=pick(this.kinds());if(!t)return;const v=this.bring(t,q.e,q.k,q.d,.3);s.next=T.t+(v?25:6);if(!v)continue;const h=new Hire(this,v,'stand');h.s=s;h.free_=1;h.until=70+Math.random()*70;const i=Math.floor(v.u)+3;h.pull(()=>i);this.stands.push(h);return}}
  // who stands by the road does not wait for ever: if none is about, one comes along from somewhere out of sight
  *passing(){const T=this.T,G=this.G,p=G.player,P=p.pos;if(this.H||p.mode!=='walk'||p.air||p.v>4||G.camera.mode==='free'||T.t<(this.pn||0))return;this.pn=T.t+3;this.pd='one';if(this.stands.some(h=>h.st==='pass'))return;for(const v of T.list)if(HIRE[v.type]?.on&&!v.loose&&this.empty(v).length&&Math.hypot(v.x-P.x,v.z-P.z)<70&&(v.stop===2&&Math.hypot(v.x-P.x,v.z-P.z)<25||(P.x-v.x)*v.fx+(P.z-v.z)*v.fz>0&&this.meets(v,13)))return;this.pd='far';const A=this.row(P.x,P.z);if(!A||Math.hypot(A.e.X[A.k]-P.x,A.e.Z[A.k]-P.z)>14)return;this.pd='place';const h=yield*this.send(A,'pass');if(h){h.pass=1;this.pn=T.t+12}}
  // one from out of sight that drives to row A by itself
  *send(A,st){const T=this.T,G=this.G,P=G.player.pos,t=pick(this.kinds()),D=t&&(yield*this.table_(A)),g=this.net;if(!D)return null;yield;const I=T.around();if(!I.length)return null;yield;
    // the shortest way of some that are out of sight; the next best when there is no room
    const C=[];for(let i=(Math.random()*5|0)*2;i<I.length;i+=10){const e=T.L.g.edges[I[i]],k=I[i+1],x=e.X[k],z=e.Z[k],d=Math.hypot(x-G.camera.focus.x,z-G.camera.focus.z);if(d<40||e.ring||e.L[k]!==e.L[k]||k<4||k>e.rows-5)continue;for(const q of[1,-1]){const w=e.id*2+(q<0?1:0),c=e===A.e&&(!A.d||A.d===q)&&q*(A.k-k)>0?q*(A.k-k)*e.step:D[w]<INF&&e!==A.e?D[w]+(q>0?e.rows-1-k:k)*e.step-this.cost(w):INF;if(g[w]&&c>30&&c<T.R*3)C.push([c,e,k,q,x,z,d])}}C.sort((a,b)=>a[0]-b[0]);this.pd='place '+C.length+' of '+I.length/2;yield;
    let n=0;for(const[,e,k,q,x,z,d]of C){if(!T.hidden(x,z,d)&&!(d>50&&T.behind(x,z,P.y))&&d<T.R*.85)continue;if(++n>6||this.H&&st==='pass')break;if(n>1)yield;const v=this.bring(t,e,k,q,.9);if(!v)continue;const h=new Hire(this,v,st);h.free_=1;h.at=A;h.D=D;h.until=0;this.stands.push(h);return h}return null}
  // a wide piece of road near the stand, with free metres at the left, away from junctions
  bay(s){const L=this.T.L,g=L.good[1],I=L.rowsNear(s.x,s.z,75);let b=null,m=INF,open=0;for(let i=0;i<I.length;i+=2){const e=L.g.edges[I[i]],k=I[i+1];if(e.ring||e.rank<1.9||e.rows<14||k<6||k>e.rows-7)continue;const D=Math.hypot(e.X[k]-s.x,e.Z[k]-s.z);if(D>75)continue;for(const d of e.one?[1]:[1,-1]){if(!g[e.id*2+(d<0?1:0)])continue;const A=d>0?e.L:e.R;let w=99;for(let q=k-1;q<=k+3;q++){const c=A[d>0?q:2*k-q];if(!(c===c)){w=NaN;break}w=Math.min(w,c)}if(!(w===w)){open++;continue}if(w<(e.one?5.5:3.7))continue;const c=D-Math.min(w,8)*4;if(c<m){m=c;b={e,k,d}}}}return b||(open?undefined:null)}
  // after the traffic has been put in its place for this picture: he sits exactly where it is
  frame(){const p=this.G.player;if(p.seated&&this.me&&!this.G.replay?.on&&p.mode==='walk')this.root(p)}
  // ---- kept over a reload (ui.js remember)
  save(){const h=this.H;if(!this.on||!h)return null;return{type:h.v.type,h:+h.v.h.toFixed(3),lp:h.lp!==false,to:h.lp===false&&h.place?{id:h.place.id,name:h.place.name,ne:h.place.ne,x:h.place.x,z:h.place.z}:null}}
  async back(s){const G=this.G,p=G.player,T=this.T,x=p.pos.x,z=p.pos.z,wait=()=>new Promise(r=>setTimeout(r,150));for(let i=0;i<90;i++){if(p.mode!=='walk'||this.H||Math.hypot(p.pos.x-x,p.pos.z-z)>4)return;if(T.on&&T.seeded&&G.crowd?.on){const L=this.kinds(),t=L.includes(s.type)?s.type:L[0],r=t&&this.row(x,z);if(r){const I=[0,1,-1,2,-2,4,-4,6,-6,9,-9];for(const o of I){const k=r.k+o;if(k<1||k>r.e.rows-2)continue;const d=(r.e.TX[k]*Math.sin(s.h)+r.e.TZ[k]*Math.cos(s.h))<0?-1:1;if(!T.L.good[1][r.e.id*2+(d<0?1:0)])continue;T.me.x=1e6;const v=this.bring(t,r.e,k,d,0);if(!v)continue;this.H=new Hire(this,v,'ride');v.fade=1;p.pos.set(v.x,v.y,v.z);this.up(v,'sit');this.H.met=1;this.follow();this.me.lx=p.pos.x;this.me.lz=p.pos.z;if(!s.to||!this.to(s.to,true))this.loop(true);G.camera.reset();G.camera.first=true;return true}}}await wait()}
    // no room for it just now: he stands at the side of the road
    const n=G.graph.nearest(x,z);if(n){const o=n.e.w/2+.5;p.place(n.x+Math.cos(n.h)*o,n.z-Math.sin(n.h)*o,n.h)}G.ui?.say('The e-rickshaw drove on. The next one comes soon.',4)}
}
