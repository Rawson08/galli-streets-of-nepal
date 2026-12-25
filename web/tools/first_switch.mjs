// How long the first change into the driver's place takes: a fresh page for every vehicle, the way it is on a phone network.
// PORT=8420 node tools/first_switch.mjs [phone|pc] [soon=ms after getting in]      gives: ms until the driver's place shows, slowest picture on the way, pictures over 50 ms, new shaders built meanwhile
import {chromium} from 'playwright-core';
const phone=process.argv[2]!=='pc',soon=+(process.argv[3]||300),start=+(process.env.START||5000),T=(process.env.TYPES||'Pulsar135,Swift,AutoRickshaw,IndianBus,Tata2515').split(',');
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-gpu-shader-disk-cache']});
for(const t of T){const c=await b.newContext(phone?{viewport:{width:932,height:430},deviceScaleFactor:2,hasTouch:true,isMobile:true}:{viewport:{width:1600,height:900}}),p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=${phone?'low&touch':'high'}&film=0`);await p.waitForFunction(()=>window.__people&&window.__galli?.G.moves,null,{timeout:150000});
const s0=phone&&process.env.EARLY;
if(phone){const s=await c.newCDPSession(p);await s.send('Network.enable');await s.send('Network.emulateNetworkConditions',{offline:false,latency:60,downloadThroughput:1.5e6,uploadThroughput:5e5});await s.send('Emulation.setCPUThrottlingRate',{rate:4})}
console.log(phone?'phone':'pc',t,await p.evaluate(async([t,soon,start])=>{const g=__galli,G=g.G,R=g.R,K=G.cockpit,P=G.player,wait=ms=>new Promise(r=>setTimeout(r,ms));g.begin();G.jobs.save.d.first=1;G.jobs.events.wait=1e9;P.place(-130,-380,P.h);G.ui.setView('chase');await wait(start);
  const gl=R.getContext(),n0=()=>R.info.programs.length;P.enter(t);for(let i=0;i<400&&!P.veh?.ready;i++)await wait(25);await wait(soon);
  const go=async()=>{const F=[];let last=performance.now(),run=true,shown=0;const t0=last,n=n0();const f=()=>{const q=performance.now();F.push(q-last);last=q;if(run)requestAnimationFrame(f)};requestAnimationFrame(f);G.ui.setView('first');for(let i=0;i<1500&&!(K.on&&K.settled);i++)await wait(10);shown=performance.now()-t0;await wait(1500);run=false;return`shown after ${shown.toFixed(0)} ms, slowest picture ${Math.max(...F).toFixed(0)} ms, over 50 ms: ${F.filter(q=>q>50).length} of ${F.length}, new shaders ${n0()-n}`};
  const a=await go();G.ui.setView('chase');await wait(1500);const b=await go();return'\n   first: '+a+'\n   again: '+b},[t,soon,start]));await c.close()}
await b.close();
