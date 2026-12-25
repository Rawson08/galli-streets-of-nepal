// The stick in every vehicle (real touches), wheelies, stoppies, standing, jumps and falls.  usage: PORT=8420 node tools/tricks.mjs [folder for pictures]
import {chromium} from 'playwright-core';import {mkdirSync} from 'node:fs';
const out=process.argv[2];if(out)mkdirSync(out,{recursive:true});let bad=0;const ok=(n,c,x='')=>{if(!c)bad++;console.log(c?'PASS':'FAIL',n,x)};
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{const c=await b.newContext({viewport:{width:844,height:390},hasTouch:true,isMobile:true}),p=await c.newPage();p.on('pageerror',e=>ok('page error',false,e.message));
await p.addInitScript(()=>{localStorage.galli=JSON.stringify({toured:true,tricks:true,volume:0})});
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=low&touch&film=0`);await p.waitForFunction(()=>window.__people,null,{timeout:90000});await p.tap('#go');const d=await c.newCDPSession(p),T=(t,...l)=>d.send('Input.dispatchTouchEvent',{type:t,touchPoints:l.map(([x,y,id])=>({x,y,id}))});
await p.evaluate(()=>{const g=__galli,G=g.G,P=G.player;g.stop();G.traffic.setAmount?.(0);G.traffic.density=0;G.traffic.list.length=0;G.world.movers.clear?.();window.g=g;window.G=G;window.P=P;
  // a long straight: the way nothing gets in the way
  let e=null;for(const q of G.graph.edges||[])if(q.w>=7&&(!e||q.len>e.len))e=q;
  window.home=(t,v=0)=>{if(P.wreck)P.leave();P.setMode('walk');G.spawn();P.setMode(t);P.v=v};
  window.rel=()=>{const w=G.world;w.collide0??=w.collide};
  // flat empty road for the sums: no walls, no slope
  const N=P.near.world,W=G.world;window.flat=on=>{G.crash.player=on?()=>false:G.crash.constructor.prototype.player;if(on){for(const o of[N,W,P.near.solid]){o.collide=()=>null;o.inside=()=>false;o.cliff=()=>0;o.isPaved=()=>true;o.height=()=>50}P.pos.y=P.lastG=50}else{for(const k of['collide','inside','cliff','isPaved','height']){delete N[k];delete W[k];delete P.near.solid[k]}}};
  window.sim=(sec,f,hz=60)=>{const log={max:0,min:0,v:0,spill:null,x:P.pos.x,z:P.pos.z};const h=o=>log.spill=o.kind;(window.hs??=[]).push(h);if(!window.hk){window.hk=1;G.on('spill',o=>window.hs.at(-1)(o))}for(let i=0;i<sec*60;i++){const q={x:0,y:0,gas:0,brake:0,hand:false,jump:false,run:false,up:0,cam:0,body:0,...f(i/60)};P.step(1/60,q);log.max=Math.max(log.max,P.wheel);log.min=Math.min(log.min,P.wheel);if(log.spill)break}log.d=Math.hypot(P.pos.x-log.x,P.pos.z-log.z);log.v=P.v;log.w=P.wheel;return log}});
// ---- the stick
const types=await p.evaluate(()=>Object.keys(__galli.G.ui&&{})&&['bike','scooter','Pulsar135','RX100','Swift','Scorpio','HiAce','AutoRickshaw','TukTuk','IndianBus','Tata2515']);
const read=()=>p.evaluate(()=>{G.input.tick(1/60);const c=G.ctl;return{x:c.x,g:c.gas,b:c.brake,o:c.body,y:c.y,two:!!P.spec.two}});
for(const t of types){await p.evaluate(t=>home(t),t);await T('touchStart',[150,250,1]);let bads=[],two;for(const[dx,dy]of[[0,-20],[0,-50],[0,-90],[0,60],[0,100]]){await T('touchMove',[150+dx,250+dy,1]);const q=await read();two=q.two;if(q.g||q.b||q.y||q.x||!q.two&&q.o)bads.push([dx,dy,q])}await T('touchEnd');
  // the same sideways push with the thumb high, level and low must steer the same
  const xs=[];for(const dy of[0,-45,-80,70]){await T('touchStart',[150,250,1]);await T('touchMove',[185,250+dy,1]);xs.push(+(await read()).x.toFixed(3));await T('touchEnd')}
  let diag=0;for(const[dx,dy]of[[40,-30],[-40,30],[45,-45],[50,20]]){await T('touchStart',[150,250,1]);await T('touchMove',[150+dx,250+dy,1]);diag=Math.max(diag,Math.abs((await read()).o));await T('touchEnd')}
  ok(`${t}: stick up/down is never gas or brake, steering not weakened, slanted steering is no trick`,!bads.length&&new Set(xs).size===1&&xs[0]>.3&&!diag,JSON.stringify([bads,xs,diag]))}
await p.evaluate(()=>home('scooter'));await T('touchStart',[150,250,1]);await T('touchMove',[150,195,1]);let q=await read();await T('touchMove',[190,205,1]);const q2=await read();await T('touchMove',[150,300,1]);const q3=await read();await T('touchEnd');const q4=await read();ok('scooter: up pulls back, holds while steering, down stands, letting go stops',q.o>.7&&q2.o>.4&&q2.x>.3&&q3.o<-.5&&!q4.o,[q.o,q2.o,q2.x,q3.o,q4.o].map(v=>v.toFixed(2)).join(' '));
// ---- balance
const R=await p.evaluate(()=>{const r={};flat(true);const hold=t=>({gas:P.wheel>.75?0:1,brake:P.wheel>.95?.5:0,body:P.wheel<.45?1:0});
  for(const t of['bike','scooter','Pulsar135','RX100']){const v=t==='bike'?4:8,o=r[t]={};const S=()=>{home(t,v);P.pos.y=P.lastG=50;P.old.copy(P.pos)};
    S();o.none=sim(3,()=>({gas:1}));S();o.start=sim(.8,()=>({gas:1,body:1}));S();o.over=sim(6,()=>({gas:1,body:1}));S();o.hold=sim(8,hold);o.held=o.hold.w;o.down=sim(1.2,()=>({brake:.6}));
    S();P.v=t==='bike'?8:13;o.plain=sim(2,()=>({brake:1}));S();P.v=t==='bike'?8:13;o.stop=sim(4,()=>({brake:P.wheel<-.4?0:1,body:-1}));o.stop.w=sim(1.5,()=>({})).w;S();P.v=t==='bike'?11:18;o.flip=sim(5,()=>({brake:1,body:-1}));S();o.stand=sim(1,()=>({gas:1,body:-1}));o.st=P.tricks.stand}
  // falling: back on the bike by himself, never stuck
  r.back=[];for(const k of['back','over'])for(const v of[3,9,16]){home('scooter',v);P.pos.y=P.lastG=50;P.throwOff(k);let t=0,off=P.mode==='walk';for(;t<12&&P.mode==='walk';t+=1/60)P.step(1/60,{x:0,y:0,gas:0,brake:0,cam:0});r.back.push([k,v,off,P.mode,+t.toFixed(1),P.wreck?1:0])}
  // walking away leaves a parked bike
  home('scooter',6);P.pos.y=P.lastG=50;const n=G.world.extra.length;P.throwOff('back');for(let i=0;i<60*20&&P.wreck;i++)P.step(1/60,{x:0,y:P.stun>0?0:1,gas:0,brake:0,cam:3,run:true});r.away=[P.mode,G.world.extra.length-n,!!P.wreck];
  // in the air
  home('scooter',12);P.pos.y=60;P.lastG=50;P.vy=5;sim(.6,()=>({body:1}));r.air=P.wheel;flat(false);return r});
for(const t in R)if(R[t].start){const o=R[t];ok(`${t}: gas alone keeps the wheel down`,!o.none.max&&!o.none.spill);ok(`${t}: stick up lifts it`,o.start.max>.15&&!o.start.spill,o.start.max.toFixed(2));ok(`${t}: too long falls backwards`,o.over.spill==='back');ok(`${t}: can be held for 8 s`,!o.hold.spill&&o.held>.15,`${o.held.toFixed(2)} rad, ${o.hold.d.toFixed(0)} m`);ok(`${t}: brake brings it down`,!o.down.spill&&!o.down.w,o.down.w);ok(`${t}: brake alone is no stoppie`,!o.plain.min);ok(`${t}: stand and brake lifts the rear`,o.stop.min<-.15&&!o.stop.spill&&!o.stop.w,o.stop.min.toFixed(2));ok(`${t}: too much goes over the bars`,o.flip.spill==='over',o.flip.min.toFixed(2));ok(`${t}: stands`,o.st>.9&&!o.stand.min)}
ok('after a fall he picks the bike up by himself',R.back.every(r=>r[2]&&r[3]==='scooter'&&r[4]<6&&!r[5]),JSON.stringify(R.back));ok('walking away leaves it parked',R.away[0]==='walk'&&R.away[1]===1&&!R.away[2],JSON.stringify(R.away));ok('stick tips the bike in the air',R.air>.3,R.air.toFixed(2));
if(out){const pic=async(n,f)=>{await p.evaluate(f);await p.evaluate(()=>{G.camera.first=true;G.camera.view='chase';G.ctl.dragging=true;for(let i=0;i<20;i++){G.camera.yaw=1.45;G.camera.pit=.1;G.camera.zoom=.62;G.camera.idle=0;G.camera.frame(1/60)}g.stream(true);g.draw()});await p.screenshot({path:`${out}/${n}.png`})};
  for(const t of['scooter','Pulsar135','bike']){await pic(t+'_wheelie',`home('${t}',${t==='bike'?4:8});sim(4,()=>({gas:P.wheel>.7?0:1,body:P.wheel<.5?1:0}))`);await pic(t+'_stoppie',`home('${t}',${t==='bike'?8:12});sim(.9,()=>({brake:1,body:-1}))`);await pic(t+'_stand',`home('${t}',6);sim(1,()=>({gas:.5,body:-1}))`)}
  for(const s of[.25,.6,1.1,2])await pic('over_'+s,`home('scooter',9);P.throwOff('over');sim(${s},()=>({}))`)}
}finally{await b.close()}console.log(bad?bad+' FAILED':'ALL PASSED');
