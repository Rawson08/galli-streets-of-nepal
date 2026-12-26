// What a picture costs at ten places: script time by part (own time, without what it calls), draws, triangles, and with TIMES=1 also the graphics chip and the real picture times.
// The game's own loop is stepped with a steady 1/60 s while the camera turns once round, so two versions do the same work and other programs on the PC disturb little.
// usage: PORT=.. [TIMES=1] node tools/speed.mjs phone|low|mid|high|laptop [out.json] [place,place] [pictures, 480]
//   phone = a good phone, low = a weak one, high = 1920 x 1080 with everything. TIMES=1 needs a quiet PC.
import {chromium} from 'playwright-core';import {writeFileSync} from 'fs';
const [,,mode='phone',out,only,N='480']=process.argv,T=!!process.env.TIMES,ph=mode==='phone'||mode==='low';
export const PLACES=[['Traffic Chowk',236,-18],['Amarpath',72.8,-54],['vegetable market',-46,-18],['Purano Buspark',0,2],['new bus park',93,796],['mall inside',410,890.5,1],['bridge',-300,-246],['school row',-575,-280],['Hospital Line',143,491],['hill from helicopter',-593,-786,2]];
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-gpu-vsync','--disable-frame-rate-limit']});
try{const p=await b.newPage(ph?{viewport:{width:932,height:430},deviceScaleFactor:2,hasTouch:true,isMobile:true}:{viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message.slice(0,300)));
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?film=0&time=golden&${{phone:'q=low&touch&phone=strong',low:'q=low&touch&phone=weak',mid:'q=mid',high:'q=high'}[mode]}${process.env.QUERY||''}`);await p.waitForFunction(()=>window.__people,null,{timeout:150000});await p.evaluate(()=>{const S=__galli.speed;S.goal=9;S.bad=0});   // a busy PC must not make the game lower its own quality while it is measured
await p.waitForTimeout(3000);
await p.evaluate(()=>{const g=__galli,G=g.G,W=g.world,R=g.R;G.ui.set.toured=true;G.jobs.save.d.first=1;G.jobs.events.wait=1e9;g.begin();G.weather.rainWait=1e9;
 const set=R.setAnimationLoop.bind(R);let F;R.setAnimationLoop=f=>{if(f)F=f;set(null)};g.run();R.setAnimationLoop=set;window.FRAME=F;window.CLOCK=performance.now();
 // own time of every part: what it calls and is timed itself is taken off
 const S=window.PART={},st=[];const wrap=(o,k,n)=>{const f=o?.[k];if(typeof f!=='function')return;S[n]=[];S[n].s=0;o[k]=function(...a){const t=performance.now(),e=[0];st.push(e);try{return f.apply(this,a)}finally{st.pop();const d=performance.now()-t;S[n].s+=d-e[0];if(st.length)st[st.length-1][0]+=d}}};
 wrap(G.input,'tick','input tick');wrap(G.player,'step','player step');for(const k of['weather','traffic','crowd','tracks','life','landmarks','drains','gates','rides','heli','jobs','sound','ui','mall','signs','moves'])for(const f of['tick','frame'])wrap(G[k],f,k+' '+f);
 wrap(W.river,'tick','river tick');wrap(W.river,'frame','river frame');wrap(G.camera,'frame','camera');wrap(G.player,'frame','player frame');wrap(g.light,'frame','light');wrap(W,'update','world update');wrap(W,'place','parked things');wrap(W.trees,'update','trees');if(W.grass)wrap(W.grass,'update','grass');wrap(W,'townNear','town');wrap(g.lamps,'frame','lamps');wrap(G.cockpit,'before','mirror');wrap(R,'render','drawing');wrap(R.shadowMap,'render','shadow drawing');
 R.info.autoReset=false});
const P=PLACES.filter(q=>!only||only.split(',').some(o=>q[0].toLowerCase().includes(o.toLowerCase()))),all={};
for(const pl of P){const r=await p.evaluate(async([[name,x,z,kind],N,T])=>{const g=__galli,G=g.G,W=g.world,R=g.R,P=g.player,S=PART,wait=ms=>new Promise(r=>setTimeout(r,ms)),gl=R.getContext(),X=T&&gl.getExtension('EXT_disjoint_timer_query_webgl2');
 if(P.aloft||P.spec)P.setMode('walk');if(P.spec?.kind==='heli')G.heli.off?.();g.world.at=[x,z];
 const hold=()=>{if(kind===2){const H=G.heli;P.pos.set(x,215,z);H.last=[x,z];H.spool=1;H.down=false;H.hp=1;H.fail=0;H.vx=H.vy=H.vz=0;H.agl=150}};
 if(kind===2){P.place(87.6,527,3);for(let i=0;i<120;i++){FRAME(CLOCK+=1000/60);await wait(5)}P.enter(G.heli.rec);await wait(1500);hold()}else P.place(x,z,0);
 if(kind===1){await wait(100);for(let i=0;i<400&&!G.mall.in;i++){P.place(436,895.9,0);FRAME(CLOCK+=1000/60);await wait(20)}P.place(x,z,0);P.pos.set(x,G.mall.plan.F[0],z);P.lastG=P.pos.y}
 // until everything near has come
 let calm=0,n=0;for(;n<1500&&calm<60;n++){hold();FRAME(CLOCK+=1000/60);if(n%3===0)await wait(8);const M=G.landmarks,busy=W.pending.size||g.waiting||Object.values(M.places||{}).some(q=>q.d<M.far&&!q.full);calm=busy?0:calm+1}
 const Q=[],cpu=[],tr=[],dr=[];for(const k in S)S[k].length=0;const y0=G.camera.yaw;
 for(let i=0;i<N;i++){hold();g.look(i/N*6.2832,.12);if(kind===2)P.h=i/N*6.2832;for(const k in S)S[k].s=0;R.info.reset();let q;if(X&&i%2){q=gl.createQuery();gl.beginQuery(X.TIME_ELAPSED_EXT,q)}const t=performance.now();FRAME(CLOCK+=1000/60);cpu.push(performance.now()-t);if(q){gl.endQuery(X.TIME_ELAPSED_EXT);Q.push(q)}for(const k in S)S[k].push(S[k].s);tr.push(R.info.render.triangles);dr.push(R.info.render.calls);if(i%2===0||X)await new Promise(r=>requestAnimationFrame(r))}
 const st=a=>{const s=[...a].sort((x,y)=>x-y),n=s.length;return{med:s[n>>1],p99:s[Math.min(n-1,Math.floor(n*.99))],max:s[n-1],mean:s.slice(0,Math.ceil(n*.95)).reduce((x,y)=>x+y,0)/Math.ceil(n*.95)}};
 const o={settle:n,cut:g.speed.cut,effects:g.best,cpu:st(cpu),tri:st(tr),draws:st(dr),part:Object.fromEntries(Object.entries(S).map(([k,a])=>[k,st(a)])),geo:R.info.memory.geometries,tex:R.info.memory.textures,heap:performance.memory?.usedJSHeapSize/1048576|0,people:G.crowd.list?.length,cars:G.traffic.list.length,at:[P.pos.x,P.pos.y,P.pos.z].map(v=>+v.toFixed(1))};
 if(X){await wait(300);const L=[];for(const q of Q){for(let k=0;k<100&&!gl.getQueryParameter(q,gl.QUERY_RESULT_AVAILABLE);k++)await wait(2);L.push(gl.getQueryParameter(q,gl.QUERY_RESULT)/1e6);gl.deleteQuery(q)}o.gpu=st(L);
  const I=[];let l=performance.now();for(let i=0;i<150;i++){hold();g.look(i/150*6.2832,.12);FRAME(CLOCK+=1000/60);await new Promise(r=>requestAnimationFrame(r));const t=performance.now();I.push(t-l);l=t}o.real=st(I)}return o},[pl,+N,T]).catch(e=>({err:e.message.slice(0,300)}));
 all[pl[0]]=r;if(r.err){console.log(pl[0],r.err);continue}const f=v=>v.toFixed(2),top=Object.entries(r.part).sort((a,b)=>b[1].mean-a[1].mean).slice(0,9).map(([k,v])=>`${k} ${f(v.mean)}/${f(v.p99)}`).join(', ');
 console.log(`${mode} ${pl[0]}: script ${f(r.cpu.med)} worst1% ${f(r.cpu.p99)} | draws ${r.draws.med}/${r.draws.max} tri ${f(r.tri.med/1e6)}/${f(r.tri.max/1e6)}M${r.gpu?` | chip ${f(r.gpu.med)}/${f(r.gpu.p99)} real ${f(r.real.med)}/${f(r.real.p99)}`:''} | people ${r.people} cars ${r.cars} settle ${r.settle} cut ${r.cut} effects ${r.effects} at ${r.at}\n    ${top}`);await p.screenshot(process.env.SHOT?{path:`${process.env.SHOT}_${mode}_${pl[0].replace(/ /g,'_')}.jpg`,type:'jpeg'}:{}).catch(()=>{})}
if(out)writeFileSync(out,JSON.stringify(all))}finally{await b.close()}
