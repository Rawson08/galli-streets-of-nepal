// Do plants hide the player? Puts them behind bushes and low trees near the start, in the riding view, and compares the picture with thinning off and on.
// node tools/trees_hide.mjs <outdir> [q=low&touch] [how many places]
import {chromium} from 'playwright-core';import fs from 'fs';
const [,,out,q='q=low&touch',N='6']=process.argv;fs.mkdirSync(out,{recursive:true});const ph=q.includes('touch');
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{const p=await b.newPage(ph?{viewport:{width:844,height:390},hasTouch:true,isMobile:true}:{viewport:{width:1280,height:720}});p.on('pageerror',e=>console.log('ERR',e.message.slice(0,300)));
p.on('console',m=>m.type()==='error'&&console.log('PAGE',m.text().slice(0,600)));
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?check&`+q);await p.waitForFunction(()=>window.__ready,null,{timeout:90000});await p.evaluate(()=>__galli.begin());
await p.waitForFunction(()=>__galli.world.trees.ready&&__galli.G.life?.rc,null,{timeout:90000});await p.addStyleTag({content:'body>*:not(canvas){display:none!important}'});await p.evaluate(()=>__galli.stop());
for(let n=0;n<+N;n++){const r=await p.evaluate(async([n,N])=>{const g=__galli,W=g.world,G=g.G,T=W.trees,s=g.player.pos;window.__at0??={x:s.x,z:s.z};const names=[...T.names.KINDS,...T.names.SMALL];
  const all=T.list.filter(o=>['shrub','weed','mango','hedge'].includes(names[o.k])&&Math.hypot(o.x-__at0.x,o.z-__at0.z)<140&&G.life.road(o.x,o.z)<7);if(!all.length)return{none:1};
  const o=all[Math.floor(n*all.length/N)%all.length];g.player.place(o.x+.1,o.z+1.8,0);g.look(0,.2);for(let i=0;i<40;i++){g.render();await new Promise(r=>setTimeout(r,20))}return{kind:names[o.k],x:o.x,z:o.z,dz:g.cam.position.z-g.player.pos.z,view:G.camera.view}},[n,+N]);
 for(const on of[0,1]){await p.evaluate(on=>{const g=__galli,T=g.world.trees;g.look(0,.2);g.render();T.update(.016);if(!on)T.who.value.w=0;g.draw()},on);await p.screenshot({path:`${out}/${n}_${on?'after':'before'}.jpg`,quality:85})}console.log(n,JSON.stringify(r))}}finally{await b.close()}
