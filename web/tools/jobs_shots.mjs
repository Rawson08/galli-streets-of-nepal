// Pictures of the jobs at each stage, on a phone and on a computer.  usage: PORT=8420 node tools/jobs_shots.mjs <folder> [phone|desk] [scene,scene]
import {chromium} from 'playwright-core';import fs from 'fs';
const out=process.argv[2]||'build/js',ph=(process.argv[3]||'phone')==='phone',only=process.argv[4]?.split(',');fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}),p=await b.newPage(ph?{viewport:{width:844,height:390},deviceScaleFactor:2,hasTouch:true,isMobile:true}:{viewport:{width:1280,height:720}});p.on('pageerror',e=>console.log('ERR',e.message,(e.stack||'').split('\n')[1]));p.on('console',m=>m.type()==='error'&&console.log('PAGE',m.text().slice(0,200)));
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?${ph?'q=low&touch':'q=mid'}`);await p.waitForFunction(()=>window.__people,null,{timeout:60000});await p.evaluate(()=>{const g=__galli;window.foot=async(k,s)=>{const G=g.G,J=G.jobs,P=G.player,S=J.street;P.exit?P.exit():0;P.setMode('walk');S.end();S.used=new Map;await go(.3);const get=()=>k==='birds'?G.life.birds.spots.find(q=>q.on&&!q.up):k==='hi'?G.crowd.list?.find(q=>q.state==='still'||q.state==='walk'):G.life.list.find(q=>q.kind===k);let o=get();for(const c of[[232,-22],[73,-96],[151,340],[-300,-240],[221,440],[17,-13],[-120,0],[160,100]]){if(o)break;await J.jump(c[0],c[1],0);for(let i=0;i<70&&!(o=get());i++)await go(.15)}if(!o)return console.error('no '+k);const d=k==='birds'?6:k==='hi'?1.5:.1,h=o.h??0;await J.jump(o.x-Math.sin(h)*d,o.z-Math.cos(h)*d,h);if(k==='birds'||k==='hi')P.h=Math.atan2(o.x-P.pos.x,o.z-P.pos.z);await go(.6);const a=J.hud.acts.get('talk');if(!a)return console.error('no action '+k+' '+Math.hypot(o.x-P.pos.x,o.z-P.pos.z).toFixed(1));window.lab=a.label;a.fn();await go(s);g.look(k==='citybench'||k==='busstop'?.6:2.5,.12,.55);g.view(.016);G.jobs.frame(.016);g.draw()};g.begin();g.stop();window.go=async(s,until,ctl)=>{const G=g.G,J=G.jobs,P=G.player;g.setBot(ctl||(c=>{c.x=c.y=0}));for(let k=0;k<s*60;k++){while(J.hold>90){G.world.update(P.pos.x,P.pos.z);await new Promise(r=>setTimeout(r,30));g.tick(1/60)}g.tick(1/60);if(k%6===0){g.view(.1);G.world.update(P.pos.x,P.pos.z);for(const q of[G.traffic,G.crowd,G.life,G.jobs,G.ui])q?.frame?.(.1)}if(until?.())break;if(k%60===0)await new Promise(r=>setTimeout(r,10))}for(let i=0;i<60&&G.world.pending.size;i++){G.world.update(P.pos.x,P.pos.z);await new Promise(r=>setTimeout(r,30))}g.view(.05);G.world.update(P.pos.x,P.pos.z,true);for(const q of[G.traffic,G.crowd,G.life,G.jobs,G.ui])q?.frame?.(.13);g.draw();g.draw()};
  window.near=d=>{const J=g.G.jobs,A=J.path,P=g.player;if(!A)return;const L=A.cum.at(-1),t=Math.max(0,L-d);let i=1;while(i<A.cum.length-1&&A.cum[i]<t)i++;const a=A.pts[i-1],q=A.pts[i],f=(t-A.cum[i-1])/(A.cum[i]-A.cum[i-1]||1);return J.jump(a[0]+(q[0]-a[0])*f,a[1]+(q[1]-a[1])*f,Math.atan2(q[0]-a[0],q[1]-a[1])).then(()=>{A.d=t;A.i=i-1})}});
const S={
  start:'await go(1)',
  // on foot: walk up to one of each and do it
  street_tea:"await foot('tea',2)",street_momo:"await foot('momo',.7)",street_bench:"await foot('citybench',2.5)",street_bus:"await foot('busstop',2.5)",street_bell:"await foot('shrine',1)",street_paper:"await foot('newsstand',2)",street_birds:"await foot('birds',.4)",street_hi:"await foot('hi',.8)",
  found:"J.save.d.found=[];const q=J.street.list()[1],n=G.graph.nearest(q.x,q.z);await J.jump(n.x,n.z,n.h);await go(1.2)",
  shop:"J.start('momo');await near(28);await go(1.5)",
  momo:"J.start('momo');J.active.load();await go(.5);P.v=8;await go(1.2,null,c=>{c.x=0;c.y=.5})",
  customer:"J.start('momo');J.active.load();await near(13);await go(.8)",
  result:"J.start('momo');J.active.load();J.active.i=2;J.active.heats=[88,74];J.active.drop();await go(.6)",
  wait:"J.start('ride');await near(12);await go(.8)",
  pillion:"J.start('ride');J.active.board({});await go(1.5,null,c=>{c.x=0;c.y=.7});g.look(.9,.18,.8);g.view(.016);g.draw()",
  race:"J.start('r_amar');await go(1.9)",
  gate:"J.start('r_ring2');await go(4.2);await go(5,null,c=>{c.x=0;c.y=1})",
  bus:"J.start('bus');await go(.4);await near(24);await go(1)",
  goat:"const e=J.events.make('goat');J.start('ev_goat',{end:e});const q=J.active.g;await J.jump(q.x-Math.sin(q.h)*9*q.dir,q.z-Math.cos(q.h)*9*q.dir,q.h+(q.dir<0?Math.PI:0));await go(.7)",
  goatride:"J.start('ev_goat',{end:J.events.make('goat')});J.draw.carry('goat');J.active.stage=1;J.go(J.way(J.active.home));await go(1.2,null,c=>{c.x=0;c.y=.7});J.draw.frame(.01);g.look(1,.16,.8);g.view(.016);g.draw()",
  kite:"const k=J.finds.left.find(k=>!k.roof),n=J.nav.near(k.x,k.z);const q=J.nav.P(n.e,Math.max(2,n.s-9),1);await J.jump(q.x,q.z,q.h);await go(.6)",
  photo:"J.start('photo');await go(1)",
  sky:"J.start('s_chowk');await go(5);",
  event:"J.events.ev=null;const e=J.events.make('goat');await J.jump(e.x-Math.sin(e.h)*14,e.z-Math.cos(e.h)*14,e.h);await go(1.5)",
  ramp:"const r=J.fun.ramps[1];await J.jump(r.x-r.fx*11,r.z-r.fz*11,r.h);await go(1)",
  jump:"const r=J.fun.ramps[1];await J.jump(r.x-r.fx*11,r.z-r.fz*11,r.h);await go(.8);P.v=9;await go(1.55,null,c=>{c.x=0;c.y=1;c.gas=1});g.look(.7,.1,.8);g.view(.016);g.draw()",
  wheelie:"P.v=9;let i=0;await go(1.2,null,c=>{c.x=0;c.y=1;c.gas=1;c.body=J.fun.w<.5?1:0});g.look(1.2,.1,.75);g.view(.016);g.draw()",
  coins:"P.v=7;J.fun.ride=999;await go(2,null,c=>{c.x=0;c.y=.6;c.gas=.6})",
  menu:"J.save.d.money=310;await go(.2);G.ui.open('menu')",
  call:"G.ui.close?.();J.save.d.first=1;J.caller.now();J.quiet=9;await go(3)",
  pads:"J.save.d.first=1;await J.jump(151,60,0);P.skydive(151,40,260);await go(3)",
  prop:"J.gear.give('top','prop');J.gear.give('helmet','gold');J.gear.give('tail','kite');P.v=6;await go(2,null,c=>{c.x=0;c.y=.7;c.gas=.6});g.look(2.5,.12,.62);g.view(.016);g.draw()",
  horns:"J.gear.give('top','horns');J.gear.give('helmet','night');J.gear.give('tail','petals');P.v=6;await go(2,null,c=>{c.x=0;c.y=.7;c.gas=.6});g.look(2.5,.12,.62);g.view(.016);g.draw()",
  mohawk:"J.gear.give('top','mohawk');J.gear.give('helmet','pink');P.v=6;await go(1,null,c=>{c.x=0;c.y=.7;c.gas=.6});g.look(2.2,.12,.62);g.view(.016);g.draw()",
  crown:"J.gear.give('top','crown');J.gear.give('helmet','gold');J.gear.give('tail','kite');P.v=6;await go(2,null,c=>{c.x=0;c.y=.7;c.gas=.6});g.look(.4,.1,1);g.view(.016);g.draw()",
  garage:"J.save.d.money=1840;J.save.d.xp=500;J.refresh();J.panel.show();await go(.1)",
  trophies:"J.panel.tab='Trophies';J.panel.show();await go(.1)",cards:"J.panel.tab='Postcards';J.save.d.photos={bridge:3};J.panel.show();await go(.1)"};
for(const n in S){if(only&&!only.includes(n))continue;const r=await p.evaluate(async code=>{const g=__galli,G=g.G,J=G.jobs,P=G.player;try{J.panel.hide();if(J.active)J.stop(false,true);J.hud.result(null);J.events.clear();J.save.d.first=1;if(G.ui.steps)G.ui.endTour();if(P.mode==='fall'||P.mode==='chute')G.spawn();P.enter?P.enter('scooter'):P.setMode('scooter');G.camera.reset();G.camera.zoom=1;await (new (Object.getPrototypeOf(async function(){}).constructor)('J','G','P','g',code))(J,G,P,g);const i=G.R.info.render;return'calls '+i.calls+' tris '+i.triangles}catch(e){return'ERR '+e.stack}},S[n]);await p.waitForTimeout(120);await p.screenshot({path:`${out}/${n}.png`});console.log(n,r)}
await b.close();
