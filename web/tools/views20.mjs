// The same 20 pictures every round: place, hour, weather and camera never change, so two rounds can be laid side by side. Half of the places were drawn by lot.
// usage: PORT=8420 node ../slot.mjs node tools/views20.mjs [folder] [names or all] [high,low]     sheets: high.jpg, low.jpg in build/views/<date-hour>/ ; two rounds beside each other: python3 tools/views20.py <old> <new>
import {chromium} from 'playwright-core';import fs from 'fs';import {spawnSync} from 'child_process';
const now=new Date,z2=n=>String(n).padStart(2,'0'),out=process.argv[2]||`build/views/${now.getFullYear()}-${z2(now.getMonth()+1)}-${z2(now.getDate())}-${z2(now.getHours())}${z2(now.getMinutes())}`,only=process.argv[3]&&process.argv[3]!=='all'?process.argv[3].split(','):null,QS=(process.argv[4]||'high,low').split(',');
// name, what it is, hour, weather, x, z, direction (0 = south, 1.57 = east), metres to the right of the middle of the road, eye height, up or down
export const V=[
 ['01_chowk','Traffic Chowk, noon',12,'clear',6,42,3.0,5,1.65,.05],
 ['02_highway','Highway, late afternoon',16.5,'clear',246,-18,-.17,8,1.65,.04],
 ['03_shops','Shop street, morning',9,'clear',107,-322,1.76,1.5,1.65,.1],
 ['04_lane','Narrow lane, noon',12,'clear',-215,26,.1,.5,1.65,.08],
 ['05_side','Side street, afternoon',15,'clear',402,58,1.59,1.5,1.65,.06],
 ['06_north','Northern edge, morning',8,'clear',31,-1105,1.32,1,1.65,.04],
 ['07_east','Eastern housing, noon',12.5,'clear',841,-607,-.8,1,1.65,.04],
 ['08_far_se','Far south east, afternoon',15,'clear',860,809,1.1,1,1.65,.04],
 ['09_far_sw','Far south west, noon',13,'clear',-849,893,1.05,1,1.65,.04],
 ['10_lane_n','Lane by the northern houses, evening',17,'clear',-39,-929,-1.62,.5,1.65,.06],
 ['11_junction','Edge of a junction, noon',12,'clear',258,506,1.0,3.5,1.65,-.08],
 ['12_south','Highway south, morning',7.5,'clear',139,849,-3.13,6,1.65,.03],
 ['13_plots','Between houses and empty ground, noon',12,'clear',310,-206,1.6,2.5,1.65,.02],
 ['14_back','Back walls of a block, afternoon',14.5,'clear',222,-116,-1.3,2,1.65,.1],
 ['15_night_road','Highway at night',20,'clear',333,-560,2.98,8,1.65,.04],
 ['16_night_lane','Side street at night',20.5,'clear',61,337,1.8,1,1.65,.06],
 ['17_dusk','Junction at dusk',18.2,'clear',160,446,-.14,5,1.65,.05],
 ['18_rain','Street in the rain',14,'rain',-79,466,-.37,1,1.65,.05],
 ['19_storm','Highway in a storm',16,'storm',378,-853,.05,8,1.65,.05],
 ['20_roofs','Over the roofs, afternoon',15.5,'clear',203,150,2.6,0,26,-.28],
 // four more for light and air, only when asked for by name (L1,L2 ..)
 ['L1_amarpath','Amarpath 16:40, towards the sun',16.667,'clear',74,-50,-.02,-.8,1.65,.05],['L2_mist','Traffic Chowk 6:30, mist',6.5,'clear',12,75,3.0,5,1.65,.05],['L3_rain_night','Traffic Chowk 20:00, rain',20,'rain',12,75,3.0,5,1.65,.02],['L4_lane','Side lane, noon',12,'clear',-215,26,.1,.5,1.65,.08]];
if(process.argv[1]?.endsWith('views20.mjs')){fs.mkdirSync(out,{recursive:true});const T0=Date.now(),b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{for(const q of QS){const low=q==='low',c=await b.newContext(low?{viewport:{width:844,height:390},hasTouch:true,isMobile:true,deviceScaleFactor:2}:{viewport:{width:1600,height:740}}),p=await c.newPage();p.setDefaultTimeout(120000);p.on('pageerror',e=>console.log('ERR',e.message.slice(0,300)));
 await p.addInitScript(()=>{let s=20251225;Math.random=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}});
 await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?check&film=0&q=${q}${low?'&touch':''}`);await p.waitForFunction(()=>window.__people);await p.addStyleTag({content:'body>*:not(canvas){display:none!important}'});await p.evaluate(()=>{const g=__galli;g.begin();g.stop();g.G.jobs.began=0});const pics=[];
 for(const[n,words,h,w,x,z,yaw,side,eye,pitch]of V){if(only?!only.some(o=>n.startsWith(o)):n[0]==='L')continue;const t=Date.now(),r=await p.evaluate(async([h,w,x,z,yaw,side,eye,pitch,MIST])=>{const g=__galli,G=g.G,W=g.world,P=g.player,wait=t=>new Promise(r=>setTimeout(r,t));if(P.spec)P.setMode('walk');if(g.light){g.light.misty=MIST;g.light.hour=0}G.setTime(h);if(G.weather.mode!==w||G.weather.auto)G.weather.choose(w);
   const m=G.graph.nearest(x,z,false),mx=m?.x??x,mz=m?.z??z,cx=mx-Math.cos(yaw)*side,cz=mz+Math.sin(yaw)*side,bx=cx-Math.sin(yaw)*2.2,bz=cz-Math.cos(yaw)*2.2;
   const cam=()=>{const y=W.height(cx,cz,(W.ground(cx,cz)??0)+2)??W.ground(cx,cz)??0;g.cam.position.set(cx,y+eye,cz);g.cam.fov=60;g.cam.updateProjectionMatrix();g.cam.lookAt(cx+Math.sin(yaw)*Math.cos(pitch),y+eye+Math.sin(pitch),cz+Math.cos(yaw)*Math.cos(pitch));g.cam.updateMatrixWorld()};
   P.place(bx,bz,yaw);G.camera.view='first';for(let i=0;i<260&&(i<10||W.pending.size||W.townWait);i++){g.stream();await wait(20)}G.life?.settle?.(9000);P.place(bx,bz,yaw);
   if(G.weather.mode!=='clear'||G.weather.wet>0||w!=='clear')for(let i=0;i<900;i++){G.weather.tick(1/30);G.weather.strike=1e9}
   const LM=G.landmarks;for(let k=0;k<90;k++){g.tick(1/30);g.view(1/30);if(k%10===0){g.stream();for(let j=0;j<20;j++)LM?.frame?.(1/60);await wait(5)}}for(let k=0;k<200&&(LM?.sorted?.()||[]).some(q=>!q.full&&q.d<LM.far);k++){for(let j=0;j<30;j++)LM.frame(1/60);await wait(15)}
   P.place(bx,bz,yaw);const hide=P.root||P.group;g.tick(1/60);g.view(1/60);cam();if(g.see)g.see.b.w=0;const y0=W.ground(cx,cz)??0,at={x:cx,y:y0,z:cz};W.river?.frame(1/60);W.river?.frame(1/60);g.light.frame(g.R,g.cam,at,yaw,eye>9?eye:0);g.stream(true);for(const v of G.traffic?.list||[])if(Math.hypot(v.x-cx,v.z-cz)<13){v.x+=600;v.v=0}for(const v of G.crowd?.list||[])if(Math.hypot(v.x-cx,v.z-cz)<1.6)v.x+=600;for(const o of[G.traffic,G.crowd,G.life,G.trees,G.weather])o?.frame?.(1/60);cam();g.shine?.();g.R.info.autoReset=false;g.R.info.reset();g.draw();const I=g.R.info.render;return[I.calls,(I.triangles/1e6).toFixed(2)]},[h,w,x,z,yaw,side,eye,pitch,+(process.env.MIST??1)]);
  const f=`${out}/${q}_${n}.jpg`;await p.screenshot({path:f,type:'jpeg',quality:92});pics.push(`${f}=${words}, ${low?'phone':'high'}  (${r[0]} draws, ${r[1]}M)`);console.log(q,n,r.join(' '),Date.now()-t,'ms')}
 await c.close();if(pics.length>1)console.log(spawnSync('python3',['tools/views20.py',`${out}/${q}.jpg`,'4',...pics],{encoding:'utf8'}).stderr||`${out}/${q}.jpg`)}}
finally{await b.close();console.log(((Date.now()-T0)/1000|0)+' s in all')}}
