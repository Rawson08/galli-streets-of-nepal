// The wholesale vegetable market behind the old bus park, by the hour: loading, weighing and selling in the early morning, fewer loads by day, shut and empty at night.
// Goods join the props of the street life (life.js), vehicles the parked things of the map, people the scenes of the crowd. market_data.json: [thing, x, z, heading, hours], hours = 1 morning + 2 day + 4 night.
import D from './market_data.json';
import {B,CLOTH} from './life_props.js';
import {NOW} from './looks.js';
const E=Math.PI/2,W=-E,S=Math.PI,X=-58,Z=48,T=128;
export const hours=h=>h>=5.5&&h<9.5?1:h>=9.5&&h<19?2:4;
const inside=(v,x,z)=>{let c=false;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2)if((v[i+1]>z)!==(v[j+1]>z)&&x<(v[j]-v[i])*(z-v[i+1])/(v[j+1]-v[i+1])+v[i])c=!c;return c};
// the swept fronts of the supermarket and the restaurants beside it: no weeds at the walls
export const swept=(x,z)=>x>424&&x<448&&z>798&&z<912;
export const floor=(x,z)=>x>-112&&x<-12&&z>-34&&z<140&&inside(D.area,x,z);
// ---- the things of the market
const TARP={col:0x2b62a6,rough:.8},crate=(b,x,y,z,c,w=.52,d=.36,h=.28)=>{b.box(x-w/2,y,z-d/2,w,h,d,{col:c,rough:.6},null,'fklrt');for(const k of[.09,.18])b.box(x-w/2+.05,y+k,z+d/2,w-.1,.045,.004,{col:0x1a1b1d,rough:.7},null,'f')},CC=[0xb23a30,0x2b5b94,0x3b7a46,0xcf8a2c];
const pile=(cell,w=2.1,d=1.4,h=.55)=>b=>{b.quad([-w*.6,.02,d*.64],[w*.6,.02,d*.64],[w*.6,.02,-d*.64],[-w*.6,.02,-d*.64],{...TARP,n:[0,1,0]});b.heap(-w/2,.02,-d/2,w,d,h,cell,{},5)};
const sack=(b,x,y,z,k=1,c=0xffffff)=>b.lathe(x,y,z,[[.17*k,0],[.24*k,.1],[.245*k,.42],[.2*k,.62],[.05,.7],[.1,.78]],7,{cell:'sack',rough:.95,col:c},false);
const MADE={
 mcauli:pile('h_cauli'),mpotato:pile('h_potato',2,1.4,.5),monion:pile('h_onion',1.9,1.4,.48),mtomato:pile('h_tomato',1.7,1.2,.36),
 mradish:b=>{pile('basketveg',1.8,1.3,.4)(b);for(let i=0;i<4;i++)b.lathe(-.7+i*.46,.0,.98,[[.16,0],[.24,.24],[.2,.25]],8,{cell:'basket',rough:.95},false),b.heap(-.9+i*.46,.2,.78,.4,.4,.14,['h_tomato','basketveg','h_onion','h_potato'][i],{},3)},
 mban:b=>{b.box(-.9,0,-.5,1.8,.1,1,{cell:'crate',rough:.9});for(let i=0;i<4;i++)b.heap(-.9+(i%2)*.9,.1,-.5+(i>>1)*.5,.9,.52,.4,'h_banana',{},4)},
 mcrates:b=>{for(let i=0;i<4;i++)for(let r=0;r<2+(i%2);r++){const x=-.84+i*.56;crate(b,x,r*.3,0,CC[(i+r)%4]);if(r===1+i%2)b.heap(x-.24,r*.3+.24,-.16,.48,.32,.12,['h_tomato','h_tomato','h_apple','h_orange'][i],{},3)}for(let i=0;i<3;i++){crate(b,-.56+i*.56,0,.5,CC[(i+2)%4]);b.heap(-.8+i*.56,.24,.34,.48,.32,.1,['h_tomato','basketveg','h_tomato'][i],{},3)}},
 mstack:b=>{for(let i=0;i<3;i++)for(let r=0;r<4+(i*2+1)%3;r++)crate(b,-.58+i*.58,r*.3,(r%2)*.03,CC[(i*3+(r>>1))%4])},
 msacks:b=>{for(let i=0;i<7;i++)sack(b,-.78+(i%4)*.5+(i>3?.25:0),0,i>3?.3:-.22,1,i%3?0xffffff:0xe9ddc0);sack(b,-.3,.62,-.2,1,0xe2d6bc);sack(b,.3,.62,-.2)},
 mscale:b=>{b.box(-.3,.05,-.24,.6,.07,.62,{col:0x9aa0a4,rough:.4});for(const x of[-.24,.2])for(const z of[-.18,.3])b.box(x,0,z,.05,.05,.05,{col:0x222326},null,'fklr');b.tube([0,.1,-.26],[0,1.02,-.26],.03,{col:0x6d7478,rough:.4},6);b.box(-.17,1.0,-.33,.34,.22,.12,{col:0x2f5f9a,rough:.5},null,'fklrt');b.box(-.12,1.07,-.21,.24,.09,.004,{col:0x7fe08a,glow:.5,rough:.4},null,'f');sack(b,0,.12,.1,.95)},
 mpack:b=>{b.box(-1,0,-.6,2,.5,1.2,{col:0x2b5a94,rough:.85,kind:CLOTH},null,'fklrt');b.box(-.7,.5,-.4,1.3,.22,.8,{col:0x2f6aa8,rough:.85,kind:CLOTH},null,'fklrt');for(const x of[-.6,0,.6])b.box(x-.015,.0,.6,.03,.5,.01,{col:0xd8c89a},null,'f')},
};
const made={},geo=n=>made[n]??=(()=>{const b=new B;if(n.startsWith('shut')){const[,w,h]=n.split('_').map(Number),k=Math.round(h/.13);for(let i=0;i<k;i++){const y=h*i/k,e=h/k;b.quad([-w/2,y,.02],[w/2,y,.02],[w/2,y+e*.8,.045],[-w/2,y+e*.8,.045],{col:0x3d7a58,rough:.6});b.quad([-w/2,y+e*.8,.045],[w/2,y+e*.8,.045],[w/2,y+e,.02],[-w/2,y+e,.02],{col:0x2a5a40,rough:.6})}}else MADE[n](b);const g=b.bake();g.big=0;return g})();
const HALF={mcauli:[1.05,.7,.5],mpotato:[1,.7,.45],monion:[.95,.7,.45],mtomato:[.85,.6,.35],mradish:[.9,1,.4],mban:[.9,.5,.5],mcrates:[1.1,.4,.9],mstack:[.86,.2,1.8],msacks:[1,.5,1],mscale:[.3,.35,1.1],mpack:[1,.6,.7]};
// at night the open stalls are shut too, all but one in nine
const ALL=D.items.map(([n,x,z,h,m,s])=>({n,x,z,h,m,s:s||1})).concat(D.items.filter((q,i)=>/^m(cauli|potato|onion|msacks)/.test(q[0])&&i%3===0).map(([,x,z,h])=>({n:'mpack',x,z,h,m:4,s:1})),D.shut.filter((q,i)=>i%9!==4).map(([x,y,z,h,w,H])=>({n:'shut_'+w+'_'+H,x,y,z,h,m:4,s:1,free:1})));
const KEY=o=>Math.floor(o.x/T)+'_'+Math.floor(o.z/T),BY=new Map;for(const o of ALL){const k=KEY(o);BY.has(k)?BY.get(k).push(o):BY.set(k,[o])}
const CARS=D.cars.map(([n,x,z,h,m],i)=>({n,x,z,h,m,i}));
// ---- change of the hour. While somebody stands there it waits until nobody looks, but not longer than half an hour of the day
let now=0,seen=0,late=0;const inPool=new Map,inTile=new WeakMap;
export const part=()=>now;
export function market(L){const G=L.G,w=G.world,h=NOW(G),p=hours(h),f=G.camera?.focus||G.player.pos,d=Math.hypot(f.x-X,f.z-Z);
  if(p!==now){if(!now||d>150||Math.abs(h-seen)>.5||Math.abs(h-late)>.5)now=p}else late=h;seen=h;if(d>420)return;
  for(const[k,l]of BY){const e=L.done.get(k);if(!e||inPool.get(k)===now)continue;const t=w.tiles.get(k);if(!t)continue;inPool.set(k,now);const old=new Set;
    for(const o of l){if(o.it){old.add(o.it);o.it=null}}if(old.size){for(const P of L.pools[0].values()){const n=P.items.filter(i=>!old.has(i));if(n.length!==P.items.length){P.items=n;P.v++;P.stale=true}}const keep=q=>!old.has(q.it);e.polys=e.polys.filter(keep);t.polys=t.polys.filter(keep)}
    for(const o of l){if(!(o.m&now))continue;const y=o.y??w.height(o.x,o.z);if(y===null)continue;const g=/^m|^shut/.test(o.n)?geo(o.n):L.geo[L.id[o.n]],a=E-o.h,it=o.it={g,x:o.x,y:o.free?y:y+.05,z:o.z,a,s:o.s,t:[1,1,1]};L.add(it);
      const H=o.free?null:HALF[o.n]||(g.half?[...g.half,1]:null);if(H){const q={...L.boxPoly(o.x,y,o.z,H[0]*o.s,H[1]*o.s,H[2],a),it};e.polys.push(q);t.polys.push(q)}}}
  for(const t of w.tiles.values()){if(inTile.get(t)===now)continue;const l=CARS.filter(c=>Math.floor(c.x/T)===t.tx&&Math.floor(c.z/T)===t.tz);if(!l.length){inTile.set(t,now);continue}if(!t.obj)continue;inTile.set(t,now);t.obj=t.obj.filter(o=>o.market===undefined);
    for(const c of l){if(!(c.m&now))continue;const k=w.obj.findIndex(o=>o.name===c.n),y=w.height(c.x,c.z);if(k<0||y===null){G.yardLost?.push([c.n,c.x,c.z]);continue}const r=c.h+(/Bus|Pulsar|Apache/.test(c.n)?E:-E);t.obj.push({id:'market:'+c.i+':'+now,market:c.m,k,x:c.x,y,z:c.z,r,s:1,c:Math.cos(r),n:Math.sin(r)})}w.dirty=true}}
// ---- who is there. [x, z, heading, what, hours, more]
const VEG=['Taja sabji! Taja!','Kauli lini ho? Aaja ko taja!','Golbheda, golbheda!','Aalu pyaj, thok bhau ma!','K dinu? Sasto cha!'],FRUIT=['Kera, syau! Mitho cha!','Aanp lini ho?','Kera darjan ma sasto!'],MEN=['halfshirt','uncle','shirt','tshirt','kurta'],WOM=['sari','kurti','blouse','sari2'];
// who walks to and fro in the busy hours: [from x, z, to x, z, with what]: porters with a sack on the head or a doko on the back, buyers with a shopping bag from heap to heap
const WALK=[[-59.0,54.2,-57.8,43,'sack'],[-59.0,43.8,-57.6,27,'sack'],[-68.5,21.5,-72.3,13,'doko'],[-51.8,78.4,-54.2,71,'sack'],[-64.6,6.6,-64.2,21,'sack'],[-59.0,49.0,-61.7,63.4,'doko'],[-52.4,31.8,-64.5,36.5,'sack'],[-59.0,38.6,-63.7,43,'sack'],[-52.2,71.0,-55.8,65,'doko'],[-73.2,1.3,-63.6,5,'shop'],[-76.5,10.7,-75.0,16.3,'shop'],[-64.7,39.1,-65.9,43,'doko'],[-63.5,1.4,-71.8,5,'shop'],[-76.1,1.9,-66.3,3,'shop'],[-62.7,51.5,-65.9,41,'shop'],[-70.0,1.7,-77.9,1,'doko'],[-66.9,1.1,-73.8,3,'shop'],[-74.2,19.2,-74.1,9,'shop'],[-50.5,70.9,-54.2,65,'shop'],[-78.1,5.0,-70.2,13,'doko'],[-54.3,8.1,-58.3,11,'shop'],[-54.0,13.0,-53.6,23,'shop'],[-53.6,18.5,-57.7,23,'shop'],[-70.4,33.1,-68.9,38.8,'doko'],[-75.8,13.4,-72.2,9,'shop'],[-54.9,11.3,-53.7,17,'shop'],[-81.9,2.2,-72.1,3,'shop'],[-69.6,36.0,-71.8,29,'doko'],[-73.5,21.9,-72.3,27,'shop'],[-66.6,46.9,-64.3,41,'shop'],[-53.4,21.6,-53.6,15,'shop'],[-62.1,57.0,-63.3,48.4,'doko'],[-80,-18.6,-72,-16.4,'shop'],[-48,-16.4,-64,-16.4,'sack'],[-92,-16.4,-84,-18.6,'shop'],[-80,-16.4,-64,-18.6,'doko'],[-72,-18.6,-60,-16.4,'shop'],[-60,-18.6,-44,-18.6,'sack'],[-68,-16.4,-76,-18.6,'shop'],[-32,-18.6,-24,-16.4,'doko'],[-28,-16.4,-40,-16.4,'shop'],[-31.8,68,-31.8,84,'shop'],[-29.8,76,-31.8,64,'sack'],[-31.8,88,-30.6,96,'shop'],[-31.8,100,-29.8,108,'shop'],[-29.8,84,-30.6,68,'sack'],[-31.8,44,-31.8,60,'shop'],[-29.8,104,-29.8,92,'shop'],[-29.8,88,-30.6,100,'sack'],[-31.8,52,-29.8,64,'shop']];
// the way through the yard stays free
const WAY=[-41.1,-18.3,-45.6,-13.2,-47.4,-7.5,-49.6,-3.0,-53.0,0.2,-59.8,2.3,-62.1,12.0,-62.3,14.0,-60.6,38.0,-60.0,62.0,-57.4,72.0,-52.2,87.0,-49.6,94.5,-47.9,101.0,-47.5,106.0,-45.6,117.5,-45.8,123.0,-42.5,128.0,-32.8,143.3],free=(x,z)=>{for(let i=0;i+3<WAY.length;i+=2){const a=WAY[i],b=WAY[i+1],c=WAY[i+2]-a,d=WAY[i+3]-b,t=Math.max(0,Math.min(1,((x-a)*c+(z-b)*d)/(c*c+d*d)));if(Math.hypot(a+c*t-x,b+d*t-z)<1.9)return false}return true};
const FOLK=[];
{const near=D.items.filter(q=>/^m(cauli|potato|onion|tomato|radish|crates|ban)/.test(q[0])),R=i=>Math.abs(Math.sin(i*127.1+3)*43758.5)%1;near.forEach(([n,x,z,h,m],i)=>{const s=Math.sin(h),c=Math.cos(h),o=(u,v)=>[x+c*u+s*v,z-s*u+c*v];
   {const[a,b]=o(1.35,.1);FOLK.push([a,b,h+.3-R(i)*.5,i%4?'sit2':'sit',i%2?1:m,{who:i%3?WOM:MEN,sell:/ban/.test(n)?FRUIT:VEG}])}
   {const[a,b]=o(-.5+R(i+9)*.5,1.35);FOLK.push([a,b,h+S+R(i+4)*.6-.3,['look','talk','idle2','iBehind','fold'][i%5],i%3===2||i%2?1:m,{who:i%2?MEN:WOM,bag:i%4===0}])}
   // a second buyer beside the first, now and then with a doko on the back
   if(i%3!==1){const[a,b]=o(.55+R(i+5)*.3,1.5+R(i+2)*.3);FOLK.push([a,b,h+S+.5-R(i+7)*.6,['talk','look','iBehind','idle2'][i%4],1,{who:i%2?WOM:MEN,bag:i%5===0,doko:i%7===2}])}});
 D.items.filter(q=>q[0]==='mscale').forEach(([,x,z,h,m],i)=>FOLK.push([x+Math.sin(h+.7)*.85,z+Math.cos(h+.7)*.85,h+.7+S,'idle2',m,{who:MEN}],[x+Math.sin(h-1.2)*.95,z+Math.cos(h-1.2)*.95,h-1.2+S,'text',i%2?1:m,{who:MEN,phone:1}]));
 // carriers between the vehicles and the stalls: a full load on the head one way, empty hands back
 WALK.forEach(([a,b,c,d,k],i)=>FOLK.push([a,b,0,'haul',1,{who:k!=='shop'||i%2?MEN:WOM,haul:[a,b,c,d,k]}]));
 // greens sold from the ground along the market road
 for(const[x,z,h,i]of[[-57.6,-19.9,.2,0],[-59,-20,-.1,1],[-70.4,-19.4,.1,2],[-78.6,-18.4,0,3],[-55.4,-15.7,3.2,0],[-61.6,-15.5,3.1,3],[-67.8,-15.2,3.2,1],[-73.6,-15,3.05,2]])FOLK.push([x,z,h,'sit2',i<2?3:1,{who:WOM,sell:VEG,tray:'veg'}]);
 // round the gate: people who talk, wait for a load, look at the greens
 for(const[x,z,h,a,w,b]of[[-45.7,-5.2,-1.2,'talk',0],[-46.7,-5.7,.9,'fold',0],[-46.1,-3.6,-2.2,'look',1,1],[-52.6,-15.9,-.9,'idle2',0],[-53.5,-16.6,1.3,'talk',1,1],[-55.2,-17.2,0,'look',1,1],[-61.9,-17,.2,'talk',0],[-60.9,-17.2,-.3,'look',1,1],[-67.6,-16.7,0,'iBehind',0],[-73.4,-16.5,.1,'look',1,1],[-44.2,-15.8,-.6,'wait',0],[-43.2,-16.4,-1.4,'talk',0],[-50.9,-1.2,.6,'text',0],[-55.6,-1.4,.3,'talk',1],[-56.5,-.9,1.4,'fold',0]])FOLK.push([x,z,h,a,1,{who:w?WOM:MEN,bag:b}]);
 FOLK.push([-47.2,-9.2,2.9,'idle',7,{who:['uncle'],guard:1}],[-46.2,-15.6,1.2,'talk',3,{who:MEN}],[-45.4,-15.2,-2,'fold',3,{who:MEN}],[-33.2,11,-1.4,'look',3,{who:WOM,bag:1}],[-32.6,46,-1.5,'talk',3,{who:WOM,bag:1}],[-31.6,63,-1.5,'idle2',1,{who:MEN}],[-64,-14.6,2.8,'wait',1,{who:MEN}],[-54.6,-14.9,-.4,'look',3,{who:WOM,bag:1}])}
export function folk(C){const G=C.G,out=[],c=G.cam.position,fresh=!C.seeded||!G.started,p=now||hours(NOW(G)),late=p===2&&NOW(G)>=16.5;FOLK.forEach(([x,z,h,act,m,o],i)=>{if(!(m&p)||late&&i%3||!free(x,z))return;const y=C.w.height(x,z);if(y===null||C.w.collide({x,z},.2,y+.5)){G.yardLost?.push(['folk',act,x,z]);return}
   out.push({x,z,y,h,act:act==='haul'?'idle':act,who:o.who,market:m,haul:o.haul,stool:/^sit/.test(act)?-.04:undefined,tray:o.tray,call:o.sell,gear:o.doko?[['doko',[1,1,1]]]:o.phone?[['phone',[1,1,1]]]:o.guard?[['stick',[1,1,1]],['beanie',[.12,.1,.08]]]:o.bag?[['bag',[.5,.3,.1]]]:undefined,now:fresh||Math.hypot(x-c.x,z-c.z)>40})});return out}
// the nearest places are filled first, however many there are; on a phone nobody further than 58 m
function near(C,T){const L=T.plan,f=C.G.camera.focus;if(!L||(f.x-(T.fx??1e9))**2+(f.z-T.fz)**2<64)return;T.fx=f.x;T.fz=f.z;const low=C.G.q.low;for(const k of L){k.d=(k.x-f.x)**2+(k.z-f.z)**2;k.off=low&&k.d>3364}L.sort((a,b)=>a.d-b.d);if(low)for(let i=C.list.length;i--;){const q=C.list[i],k=q.post;if(k?.off&&!q.a.seen){C.posted?.delete(k);C.drop(q)}}}
// the crowd asks this before it looks at the plan: at another hour there is another one, and those who have nothing to do there any more walk off
export function turn(C,T){const p=now||hours(NOW(C.G));near(C,T);if(T.part===p)return;T.part=p;if(!T.plan)return;T.plan=null;for(const q of[...C.list]){const k=q.post;if(!k||k.market===undefined)continue;C.posted?.delete(k);if(!q.a.seen||q.stool!==undefined&&!(k.market&p)){C.drop(q);continue}q.post=null;q.call=null;q.haul=null;q.a.gear=q.a.gear.filter(g=>g[0]!=='bundle');q.act=null;q.stand=false;C.settle(q)}}
