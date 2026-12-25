// As look.mjs, for checking trees: a view may have a fifth item, the time of day ("dusk", 12, 21 ...)
// heights are above the ground. "@" as position: the riding view with [yaw,pitch,zoom] and optional [x,z,h] as fourth item.
import {chromium} from 'playwright-core';import fs from 'fs';
const [,,out,q,views,sc='2',settle='0']=process.argv;fs.mkdirSync(out,{recursive:true});const ph=q.includes('touch');
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}),p=await b.newPage(ph?{viewport:{width:844,height:390},deviceScaleFactor:+sc,hasTouch:true,isMobile:true}:{viewport:{width:1280,height:720}});
p.on('console',m=>['error','warning'].includes(m.type())&&console.log('PAGE',m.text().slice(0,900)));p.on('pageerror',e=>console.log('ERR',e.message.slice(0,400)));
try{await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?check&`+q);await p.waitForFunction(()=>window.__ready||document.querySelector('#go').textContent.startsWith('Could'),null,{timeout:45000});
await p.evaluate(()=>__galli.begin());await p.waitForFunction(()=>window.__people,null,{timeout:40000}).catch(()=>console.log('NOT ALL LOADED'));await p.addStyleTag({content:'body>*:not(canvas){display:none!important}'});await p.evaluate(()=>__galli.stop());
for(const[n,c,a,s,tm]of JSON.parse(views)){
 const i=await p.evaluate(async([c,a,s,settle,tm])=>{if(tm)__galli.G.setTime(tm);const g=__galli,W=g.world,G=g.G;if(G.setTime&&window.__tod===undefined)window.__tod=1;let fx,fz;if(c==='@'){if(s){g.player.place(s[0],s[1],s[2])}fx=g.player.pos.x;fz=g.player.pos.z}else{fx=c[0];fz=c[2]}
  const v3=new G.THREE.Vector3,sv=(x,z,f)=>{g.cam.getWorldDirection(v3);const h=Math.atan2(v3.x,v3.z);W.update(x,z,f,Math.max(0,g.cam.position.y-(W.ground(g.cam.position.x,g.cam.position.z)??0)),h);g.light.frame(g.R,g.cam,{x,y:W.ground(x,z)??0,z},h,Math.max(0,g.cam.position.y-(W.ground(g.cam.position.x,g.cam.position.z)??0)))};const up=()=>{if(c==='@'){g.look(...a);G.camera.first=true;g.view(.016)}else{const y=(x,z)=>W.height(x,z)??W.ground?.(x,z)??0;g.cam.position.set(c[0],y(c[0],c[2])+c[1],c[2]);g.cam.lookAt(a[0],y(a[0],a[2])+a[1],a[2]);g.cam.updateMatrixWorld()}sv(fx,fz,false);};
  for(let i=0;i<150;i++){up();await new Promise(r=>setTimeout(r,30));if(i>8&&!W.pending.size)break}
  if(c!=='@'){g.player.place(fx,fz,0);g.player.root.visible=false}   // the houses built by hand load round the player
  for(let i=0;i<+settle*8;i++){G.landmarks?.frame?.(.1);await new Promise(r=>setTimeout(r,130))}for(let i=0;i<4;i++){up();W.trees?.update(.5);G.crowd?.update?.(1/30,g.player.pos)}sv(fx,fz,true);if(c==='@'&&s){g.tick(1/60);up()}
  W.trees?.update(.5);g.draw();W.trees?.update(.5);for(let i=0;i<40;i++)W.grass?.update(0);g.draw();const r=g.R.info;return{calls:r.render.calls,tris:Math.round(r.render.triangles/1e3)+'k',tiles:W.tiles.size,geo:r.memory.geometries,tex:r.memory.textures}},[c,a,s,+settle,tm]);
 await p.screenshot({path:`${out}/${n}.png`});console.log(n,JSON.stringify(i))}}finally{await b.close()}
