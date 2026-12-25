// Where the one very long picture after the start of a cold phone comes from: a processor profile of it, with the time of every part of the frame.
// PORT=8534 node tools/freeze.mjs [cpu=6] [mbit=10] [secs=25] [runs=1] [drop=0: never let the game drop its picture effects] [type=Swift] [first=1: driver's place at once] [trace=1: also what the graphics process does]
import {chromium} from 'playwright-core';
const A=Object.fromEntries(process.argv.slice(2).map(a=>a.split('='))),cpu=+(A.cpu||6),mbit=+(A.mbit||10),secs=+(A.secs||25);
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-gpu-shader-disk-cache']});
for(let r=0;r<+(A.runs||1);r++){const c=await b.newContext({viewport:{width:932,height:430},deviceScaleFactor:2,hasTouch:true,isMobile:true}),p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));const s=await c.newCDPSession(p);await s.send('Network.enable');await s.send('Network.setCacheDisabled',{cacheDisabled:true});await s.send('Network.emulateNetworkConditions',{offline:false,latency:40,downloadThroughput:mbit*125000,uploadThroughput:250000});await s.send('Emulation.setCPUThrottlingRate',{rate:cpu});
 await p.goto(`http://127.0.0.1:${process.env.PORT||8534}/?q=low&touch&film=0`,{timeout:240000});await p.waitForFunction(()=>window.__galli?.G?.ready&&window.__galli.G.cockpit&&window.__galli.G.ui,null,{timeout:240000,polling:50});
 if(A.trace)await b.startTracing(p,{categories:['gpu','gpu.angle','viz','toplevel','disabled-by-default-gpu.service','disabled-by-default-gpu.angle','blink.user_timing']});
 await s.send('Profiler.enable');await s.send('Profiler.setSamplingInterval',{interval:2000});await s.send('Profiler.start');
 const o=await p.evaluate(async([secs,drop,type,first])=>{const g=__galli,G=g.G,P=G.player,R=g.R,gl=R.getContext(),wait=ms=>new Promise(r=>setTimeout(r,ms)),t0=performance.now(),ev=[],say=(n,t=performance.now())=>(performance.mark('Q '+n),ev.push(((t-t0)/1000).toFixed(2)+' '+n));
   if(!drop)g.speed.goal=9;
   // every WebGL call that holds the page up
   const proto=Object.getPrototypeOf(gl);for(const k of Object.getOwnPropertyNames(proto)){const d=Object.getOwnPropertyDescriptor(proto,k);if(typeof d.value!=='function')continue;const f=d.value;gl[k]=function(...a){const t=performance.now(),q=f.apply(gl,a),e=performance.now()-t;if(e>120)say('GL '+k+' '+e.toFixed(0)+' ms',t);return q}}
   const dr=R.render;R.render=function(...a){const t=performance.now();const q=dr.apply(R,a),e=performance.now()-t;if(e>300)say('render '+(a[0].type)+' '+e.toFixed(0)+' ms target '+(R.getRenderTarget()?'yes':'canvas'),t);return q};
   let best=g.best;g.begin();G.jobs.save.d.first=1;G.jobs.events.wait=1e9;let last=performance.now();const f=()=>{const q=performance.now();if(q-last>700)say('LONG PICTURE '+(q-last).toFixed(0),last);last=q;if(g.best!==best){best=g.best;say('effects now '+best)}requestAnimationFrame(f)};requestAnimationFrame(f);
   P.place(-130,-380,P.h);let n=0;while(P.type!==type&&n++<300){P.enter(type);if(P.type!==type)await wait(100)}say('in '+P.type);if(first)G.ui.setView('first');await wait(secs*1000);say('programs '+R.info.programs.length+' downs '+g.speed.downs+' effects '+g.best);return ev},[secs,A.drop!=='0',A.type||'Swift',!!A.first]);
 const {profile:q}=await s.send('Profiler.stop'),N=new Map(q.nodes.map(n=>[n.id,n])),up=new Map;for(const n of q.nodes)for(const k of n.children||[])up.set(k,n.id);
 // the longest stretch between two samples of the same node, and what stands above it
 const runsOf=[];let cur=null,len=0,at=0,t=0;q.samples.forEach((id,i)=>{const d=q.timeDeltas[i]/1000;t+=d;if(id===cur)len+=d;else{if(cur!==null)runsOf.push([len,cur,at]);cur=id;len=d;at=t}});runsOf.push([len,cur,at]);
 const name=id=>{const L=[];for(let k=id;k&&L.length<9;k=up.get(k)){const f=N.get(k).callFrame;L.push((f.functionName||'?')+':'+f.lineNumber+':'+f.columnNumber)}return L.join(' < ')};
 // the longest stretch without a rest: which functions it is made of (time with everything they call)
 {const S=[];let t=0,beg=null;q.samples.forEach((id,i)=>{t+=q.timeDeltas[i]/1000;const idle=/^\(idle|^\(program/.test(N.get(id).callFrame.functionName);const top=(()=>{let k=id;while(up.has(k)&&N.get(up.get(k)).callFrame.functionName!=='(root)')k=up.get(k);return k})();S.push([t,id,q.timeDeltas[i]/1000,idle?null:top])});
  let best=[0,0,0],i=0;while(i<S.length){let j=i;while(j+1<S.length&&S[j+1][3]===S[i][3]&&S[i][3]!==null)j++;if(S[j][0]-S[i][0]>best[0])best=[S[j][0]-S[i][0],i,j];i=j+1}
  const M={};for(let i=best[1];i<=best[2];i++){const seen=new Set;for(let k=S[i][1];k;k=up.get(k)){const f=N.get(k).callFrame,n=f.functionName+':'+f.lineNumber+':'+f.columnNumber;if(seen.has(n))continue;seen.add(n);M[n]=(M[n]||0)+S[i][2]}}
  console.log('longest stretch '+best[0].toFixed(0)+' ms: '+Object.entries(M).sort((a,b)=>b[1]-a[1]).slice(0,22).map(([n,v])=>n+' '+v.toFixed(0)).join(' | '))}
 console.log(`run ${r+1}\n  `+o.join('\n  '));runsOf.filter(x=>!/^\(idle/.test(N.get(x[1]).callFrame.functionName)).sort((x,y)=>y[0]-x[0]).slice(0,6).forEach(x=>console.log('  held '+x[0].toFixed(0)+' ms at '+(x[2]/1000).toFixed(1)+' in '+name(x[1])));
 if(A.trace){const T=JSON.parse((await b.stopTracing()).toString()).traceEvents,pn={},tn={};for(const e of T)if(e.ph==='M'){if(e.name==='process_name')pn[e.pid]=e.args.name;if(e.name==='thread_name')tn[e.pid+'/'+e.tid]=e.args.name}
  const m=T.find(e=>/^Q in /.test(e.name)),z=m?m.ts:0;console.log('  -- marks (0 = got in)');for(const e of T)if(/^Q (LONG|in)/.test(e.name))console.log('   '+((e.ts-z)/1e6).toFixed(2)+' '+e.name);
  // begin/end pairs count as well
  const S={},L=[];for(const e of T.sort((x,y)=>x.ts-y.ts)){const k=e.pid+'/'+e.tid;if(e.ph==='X')L.push([e.dur/1000,e.ts,e.name,k,e.args]);else if(e.ph==='B')(S[k]??=[]).push(e);else if(e.ph==='E'){const o=S[k]?.pop();if(o)L.push([(e.ts-o.ts)/1000,o.ts,o.name,k,o.args])}}
  const G=L.filter(x=>x[0]>150).sort((x,y)=>y[0]-x[0]).slice(0,60).sort((x,y)=>x[1]-y[1]);console.log('  -- long pieces');for(const x of G)console.log('   '+((x[1]-z)/1e6).toFixed(2)+' '+x[0].toFixed(0)+' ms '+x[2]+' ['+(pn[x[3].split('/')[0]]||'')+'/'+(tn[x[3]]||'')+'] '+JSON.stringify(x[4]||{}).slice(0,110))}
 await c.close()}
await b.close();
