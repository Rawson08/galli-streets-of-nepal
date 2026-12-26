// The river from the bank, from the bridge and from above, at noon, at dusk and in rain; and whether the water lies over its bank anywhere.
// usage: PORT=8420 node tools/river_look.mjs <folder> <low|mid|high>
import {chromium} from 'playwright-core';import fs from 'fs';
const [,,out='build/river',Q='high']=process.argv,only=process.argv[4],low=Q==='low';fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{const p=await b.newPage(low?{viewport:{width:844,height:390},deviceScaleFactor:2,hasTouch:true,isMobile:true}:{viewport:{width:1280,height:640}});p.setDefaultTimeout(120000);p.on('pageerror',e=>console.log('ERR',e.message.slice(0,300)));p.on('console',m=>m.type()==='error'&&console.log('PAGE',m.text().slice(0,400)));
 await p.addInitScript(()=>{let s=12345;Math.random=()=>(s=s*16807%2147483647)/2147483647});
 await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?film=0&q=${low?'low&touch':Q}`);await p.waitForFunction(()=>window.__people&&window.__loaded&&__galli.world.trees.ready);
 await p.addStyleTag({content:'body>*:not(canvas):not(#lb){visibility:hidden!important}#lb{position:fixed;left:8px;top:8px;background:#000c;color:#fff;font:16px sans-serif;padding:4px 8px;z-index:99}'});
 await p.evaluate(async()=>{const g=__galli,G=g.G,W=g.world;g.begin();g.stop();const d=document.createElement('div');d.id='lb';document.body.append(d);window.nap=t=>new Promise(r=>setTimeout(r,t));if(G.jobs)G.jobs.began=0;
  // a place on the map, metres above the ground there, and the point looked at
  window.look=async(name,c,a)=>{const P=G.player,y=(x,z)=>W.ground(x,z)??0;document.querySelector('#lb').textContent=name;if(P.spec)P.setMode('walk');P.place(c[0],c[2],0);
   const Y=y(c[0],c[2])+c[1],T=[a[0],y(a[0],a[2])+a[1],a[2]],h=Math.atan2(a[0]-c[0],a[2]-c[2]),put=()=>{g.cam.position.set(c[0],Y,c[2]);g.cam.lookAt(...T);g.cam.updateMatrixWorld()};
   let q=0;for(let k=0;k<400&&q<20;k++){put();W.update(c[0],c[2],false,c[1],h);W.river.frame(1/60);await nap(25);q=W.pending.size||W.townWait||W.river.busy||W.soils?.busy||W.trees.busy?0:q+1}
   for(let k=0;k<6;k++){put();W.update(c[0],c[2],true,c[1],h);g.light.frame(g.R,g.cam,{x:c[0],y:y(c[0],c[2]),z:c[2]},h,c[1]);G.weather.frame(1/60);put();W.river.frame(1/60)}g.draw();g.draw();return{calls:g.R.info.render.calls,rain:+(G.weather.rain||0).toFixed(2),rise:+W.river.rise.toFixed(2)}}});
 for(const[t,hour,w]of[['noon',12.5,'clear'],['dusk',17.6,'clear'],['rain',14,'rain']]){if(only&&only!==t)continue;await p.evaluate(async([hour,w])=>{const g=__galli,G=g.G;G.setTime(hour);G.weather.choose(w);G.player.place(-262,-230,0);for(let k=0;k<(w==='rain'?900:60);k++){g.tick(1/15);G.weather.frame(1/15);G.weather.strike=1e9;G.world.river.frame(1/15);if(!(k%15)){g.view(1/15);await nap(1)}}},[hour,w]);
  for(const[n,c,a]of[['bank',[-275.2,1.65,-239.1],[-290,-2,-170]],['wide',[-250,3,-60],[-280,0,160]],['flat',[-275.2,1.65,-239.1],[-275,0,40]],['bridge',[-262,9,-262],[-275,-2,-190]],['above',[-300,55,-300],[-280,0,-180]]]){const i=await p.evaluate(([n,c,a])=>look(n,c,a),[`BROWSER ${Q} - river ${n}, ${t}`,c,a]);await p.screenshot({path:`${out}/${Q}_${t}_${n}.jpg`,type:'jpeg',quality:88,scale:'css'});console.log(t,n,JSON.stringify(i))}}
 // water drawn where the ground of the town is lower than it and no river bed is under it
 console.log('over the bank',JSON.stringify(await p.evaluate(()=>{const W=__galli.world,r=W.river,o={wet:0,edge:0,worst:0};for(let z=-420;z<260;z++)for(let x=-500;x<-50;x++){if(!(r.depth(x,z)>0))continue;o.wet++;const s=r.surf(x,z);for(const[i,j]of[[1,0],[-1,0],[0,1],[0,-1]])if(!r.has(x+i,z+j)){const g=W.ground(x+i,z+j);if(g!=null&&g<s-.05){o.edge++;(o.all??=[]).push([x,z,+(s-g).toFixed(2)]);if(s-g>o.worst){o.worst=+(s-g).toFixed(2);o.at=[x,z]}}break}}return o})));
}finally{await b.close()}
