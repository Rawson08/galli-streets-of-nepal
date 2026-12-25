// Vehicles in the Tinau and going backwards.  usage: PORT=8420 node tools/water.mjs [folder for pictures]
import {chromium} from 'playwright-core';import {mkdirSync} from 'node:fs';const out=process.argv[2];if(out)mkdirSync(out,{recursive:true});let bad=0;const ok=(n,c,x='')=>{if(!c)bad++;console.log(c?'PASS':'FAIL',n,x)};
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});try{const p=await b.newPage({viewport:{width:844,height:390}});p.on('pageerror',e=>ok('page error',false,e.message));await p.addInitScript(()=>{localStorage.galli=JSON.stringify({toured:true,tricks:true,volume:0})});await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=low&touch&film=0`);await p.waitForFunction(()=>window.__people,null,{timeout:90000});
await p.evaluate(async()=>{const g=window.g=__galli,G=window.G=g.G,P=window.P=G.player,W=window.W=G.world,R=window.R=G.river;g.begin();await new Promise(r=>setTimeout(r,300));g.stop();G.traffic.density=0;G.traffic.list.length=0;W.movers.clear();
  window.at=async(x,z)=>{for(let i=0;i<300;i++){W.update(x,z,true);await new Promise(r=>setTimeout(r,15));if(W.tileAt(x,z)&&i>30)break}};
  window.put=(t,x,z,h,v=0)=>{if(P.wreck)P.leave();P.setMode('walk');P.place(x,z,h);P.pos.y=P.lastG=W.height(x,z);P.setMode(t);P.v=v;P.old.copy(P.pos)};
  window.sim=(sec,f,each)=>{for(let i=0;i<sec*60;i++){P.step(1/60,{x:0,y:0,gas:0,brake:0,hand:false,run:false,cam:0,...f(i/60)});R.tick(1/60);each?.(i/60)}};
  await at(-300,-80);
  // the deepest and a shallow place with room round them
  let D=[-9],S=null;for(let z=-150;z<20;z+=1.5)for(let x=-345;x<-260;x+=1.5){const d=R.depth(x,z);if(!W.tileAt(x,z)||W.collide({x,z},4,(W.height(x,z)??0)+.5))continue;if(Math.abs(W.height(x,z)-R.bed(x,z))>.15)continue;if(d>D[0]&&d<1.5)D=[d,x,z];if(d>.15&&d<.24&&!S)S=[d,x,z]}window.D=D;window.S=S});
console.log('deep, shallow',await p.evaluate(()=>[D,S].map(a=>a?.map(v=>+v.toFixed(2)))));
for(const t of['bike','scooter','Pulsar135','AutoRickshaw','Swift','Scorpio','HiAce','IndianBus','Tata2515']){const r=await p.evaluate(t=>{const o={};put(t,S[1],S[2],0,3);sim(2,()=>({gas:1}));o.shallow=!P.wet.stalled;
   // the best of eight ways out, holding Go only: it must always get out
   o.stall=false;let best=null;for(let a=0;a<8;a++){put(t,D[1],D[2],a*.785);let T=0,dry=0;for(;T<60&&!dry;T++){sim(1,()=>({gas:1}));o.stall||=P.wet.stalled;if(R.depth(P.pos.x,P.pos.z)<.05)dry=T+1}if(dry&&(!best||dry<best))best=dry;if(best)break}o.out=best;
   // then the engine comes back when Go is tapped
   if(P.wet.stalled)sim(6,s=>({gas:s%.8<.4?1:0}));o.back=!P.wet.stalled;
   // deep water at speed
   put(t,D[1],D[2],0,9);let m=0;sim(1.5,()=>({gas:1}));o.v=P.v;o.mode=P.mode;return o},t);ok(`${t}: gets out holding Go, engine comes back`,r.out&&r.back,JSON.stringify(r))}
// backwards on the road
const rv=await p.evaluate(async()=>{const o=[];P.setMode('walk');G.spawn();await at(P.pos.x,P.pos.z);const X=P.pos.x,Z=P.pos.z,H=P.h;for(const t of['bike','scooter','AutoRickshaw','Swift','IndianBus']){put(t,X,Z,H,6);let stop=0,back=0,cam=0;sim(4,()=>({brake:1}),s=>{G.camera.frame(1/60);if(!stop&&P.v<.3)stop=s;if(!back&&P.v<-1)back=s;cam=P.looking});o.push([t,'stops',+stop.toFixed(2),'backwards after',+(back-stop).toFixed(2),'speed',+P.v.toFixed(1),'looks back',cam])}
  // going back, the camera stays behind and stick right moves the rear to the right of the picture, however long he has been going back
  put('Swift',X,Z,H);sim(1.6,()=>({brake:1}),()=>G.camera.frame(1/60));const a=P.h;for(let i=0;i<60;i++)G.camera.frame(1/60);const c=G.cam.matrixWorld.elements,rx=c[0],rz=c[2],x=P.pos.x,z=P.pos.z,f=[-Math.sin(a),-Math.cos(a)];sim(1.2,()=>({brake:1,x:1}));const m=(P.pos.x-x)*rx+(P.pos.z-z)*rz;return{o,look:P.looking,m}});
for(const q of rv.o)ok('reverse '+q.join(' '),q[4]<.75&&q[6]<-1.5);ok('going back, no turned camera, stick right goes right in the picture',!rv.look&&rv.m>.1,rv.m.toFixed(2));
if(out){const shot=async(n,f)=>{await p.evaluate(f);await p.evaluate(()=>{G.camera.first=true;for(let i=0;i<30;i++){P.lag=0;G.camera.frame(1/60);G.life.puffs.tick(1/60)}G.life.puffs.frame();R.frame(1/60);g.stream(true);g.draw()});await p.screenshot({path:`${out}/${n}.png`})};
  await p.evaluate(()=>at(D[1],D[2]));for(const t of['scooter','Swift','IndianBus'])await shot('deep_'+t,`put('${t}',D[1],D[2],2);sim(2.5,()=>({gas:1}),()=>G.life.puffs.tick(1/60))`);await shot('back',`G.spawn();P.setMode('Swift');sim(2,()=>({brake:1}));G.camera.yaw=0;for(let i=0;i<90;i++)G.camera.frame(1/60)`);await shot('back_scooter',`G.spawn();P.setMode('scooter');sim(1.2,()=>({brake:1}))`)}
}finally{await b.close()}console.log(bad?bad+' FAILED':'ALL PASSED');
