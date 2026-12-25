// How long landmarks take. node tools/landmarks_load.mjs start  (phone, 9 Mbps, 6x slower CPU: what they load in the first 15 s)
//                          node tools/landmarks_load.mjs jump   (arrive somewhere: when are all near ones in, how often are street tiles built)
import {chromium} from 'playwright-core';
const U=`http://127.0.0.1:${process.env.PORT||8420}/`,what=process.argv[2]||'jump',slow=+(process.argv[3]||(what==='start'?6:1));
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{const c=await b.newContext({viewport:{width:800,height:360},deviceScaleFactor:2,hasTouch:true,isMobile:true}),p=await c.newPage(),d=await c.newCDPSession(p);p.on('pageerror',e=>console.log('ERR',e.message));
 await p.addInitScript(()=>{localStorage.galli=JSON.stringify({toured:true,volume:0});window.__long=[];new PerformanceObserver(l=>{for(const e of l.getEntries())__long.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({entryTypes:['longtask']})});
 await d.send('Network.enable');const R=new Map;let t0=0;
 d.on('Network.requestWillBeSent',e=>{t0||=e.timestamp;R.set(e.requestId,{u:e.request.url.replace(U,''),a:e.timestamp-t0})});d.on('Network.loadingFinished',e=>{const r=R.get(e.requestId);if(r){r.b=e.timestamp-t0;r.k=e.encodedDataLength}});
 if(what==='start')await d.send('Network.emulateNetworkConditions',{offline:false,latency:170,downloadThroughput:9e6/8,uploadThroughput:1.5e6/8});
 await d.send('Emulation.setCPUThrottlingRate',{rate:slow});const T=Date.now();await p.goto(U+'?film=0',{waitUntil:'commit'});await p.waitForFunction(()=>window.__ready,null,{timeout:120000});const ready=(Date.now()-T)/1000;
 if(what==='start'){await p.waitForTimeout(Math.max(0,15000-(Date.now()-T)));const L=[...R.values()].filter(r=>r.a<15);console.log('ready',ready.toFixed(1),'s; all until 15 s',L.length,'files',(L.reduce((s,r)=>s+(r.k||0),0)/1e6).toFixed(2),'MB');
  for(const r of L.sort((x,y)=>x.a-y.a))console.log(/data\/[hnm]\//.test(r.u)?'LANDMARK':'        ',r.a.toFixed(1),'-',r.b?.toFixed(1)??'open',Math.round((r.k||0)/1024)+' KB',r.u.slice(0,70));
  console.log('long tasks',JSON.stringify(await p.evaluate(()=>__long.filter(x=>x[1]>120&&x[0]<16000))));
 }else{await p.tap('#go').catch(()=>{});await p.waitForFunction(()=>window.__galli?.G?.landmarks?.ready,null,{timeout:90000});await p.waitForTimeout(3000);
  for(const[n,x,z]of[['Amarpath',72,-54],['Hatbazar',29,-500],['Golpark',314,-1122],['Traffic Chowk',236,-18],['Bus Park',93,740]])console.log(n,JSON.stringify(await p.evaluate(async([x,z])=>{const G=__galli.G,L=G.landmarks,W=G.world,P=G.player,t0=performance.now(),adds={};if(!W.__add){W.__add=W.add;W.add=function(d){window.__adds[d.key]=(window.__adds[d.key]||0)+1;return this.__add(d)}}window.__adds=adds;
   P.place?P.place(x,z,0):Object.assign(P.pos,{x,z});let first=0,all=0,n=0,fr=0,worst=0,l=t0,on=true;const near=()=>Object.values(L.places).filter(q=>q.st===2||q.d<L.far);
   const tick=t=>{fr++;worst=Math.max(worst,t-l);l=t;if(on)requestAnimationFrame(tick)};requestAnimationFrame(tick);await new Promise(r=>setTimeout(r,400));
   while(performance.now()-t0<20000){const q=near(),c=q.filter(q=>q.st===2).length;if(c!==n){n=c;all=performance.now()-t0;first||=all}await new Promise(r=>setTimeout(r,50))}on=false;
   return{near:near().length,in:n,first_s:+(first/1000).toFixed(1),all_s:+(all/1000).toFixed(1),fps:Math.round(fr/20),worst_ms:Math.round(worst),tiles_built:Object.keys(adds).length,built_again:Object.values(adds).reduce((s,v)=>s+v-1,0)}},[x,z])))}
}finally{await b.close()}
