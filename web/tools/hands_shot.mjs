// Pictures of horn and gears. PORT=8420 node tools/hands_shot.mjs out=build/hs Swift:in:horn:.4 Pulsar135:out:gear:.3 ...   (type : in|out|bare (driver's place still on its way) : action : seconds after it starts)
import {chromium} from 'playwright-core';
import fs from 'node:fs';
const a=process.argv.slice(2),out=(a.find(x=>x.startsWith('out='))||'out=build/hs').slice(4),q=(a.find(x=>x.startsWith('q='))||'q=high').slice(2),time=(a.find(x=>x.startsWith('time='))||'time=10').slice(5),L=a.filter(x=>x.includes(':'));fs.mkdirSync(out,{recursive:true});for(const f of fs.readdirSync(out))if(f.endsWith('.jpg'))fs.renameSync(out+'/'+f,'build/old/galli_web_agents/driving/'+Date.now()+f);
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:960,height:600}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.text().startsWith('INFO'))console.log(m.text());if(m.type()==='error'&&!/Failed to load/.test(m.text()))console.log('CON',m.text().slice(0,300))});
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=${q}&film=0&time=${time}`);await p.waitForFunction(()=>window.__people&&window.__galli?.G.moves,null,{timeout:120000});
await p.evaluate(()=>{const g=window.__galli,G=g.G;g.stop();g.begin();const J=G.jobs;J.save.d.first=1;J.events.wait=1e9;window.g=g;window.G=G;G.traffic.setAmount?.(0);document.querySelector('#hud').style.display='none'});
let i=0;for(const s of L){const[type,view,act,t,yaw,pit,far]=s.split(':');const r=await p.evaluate(async([type,view,act,t,yaw,pit,far])=>{
  const P=G.player,H=G.hands,run=n=>{for(let i=0;i<n;i++){g.tick(1/60);g.view(1/60)}};if(P.spec)P.setMode('walk');const bare=view==='bare'||view==='tall';if(bare){view='in';if(!G.cockpit.keep)G.cockpit.keep=[G.cockpit.load,G.cockpit.kits];G.cockpit.kits=new Map;G.cockpit.load=async()=>{}}else if(G.cockpit.keep){[G.cockpit.load,G.cockpit.kits]=G.cockpit.keep;G.cockpit.keep=null}const o=[-130,-380];P.place(o[0],o[1],P.h);G.spawn();P.enter(type);G.ui.setView(view==='in'?'first':'chase');g.setBot(c=>{c.y=window.gasY??0});window.gasY=0;
  for(let i=0;i<400;i++){run(i<80?2:0);g.stream(true);await new Promise(r=>setTimeout(r,25));if(i>40&&(view!=='in'||G.cockpit.on||bare&&P.veh?.ready))break}
  if(P.type!==type)return'not in '+type;window.run=run;const S0=P.spec;
  if(act==='gear'){window.gasY=1;let n=0;while(n++<900&&!(G.sound.dt.shiftT>0))run(1)}
  if(act==='horn')H?.press(true);if(act==='rev'){window.gasY=-1;run(20)}if(act.startsWith('do='))(0,eval)(act.slice(3));
  run(Math.round(+t*60));g.stream(true);console.log('INFO',type,act,'cockpit',G.cockpit.on,'mode',P.mode,'v',P.v.toFixed(1),'pitch',P.pitch.toFixed(2),'gear',G.sound.dt.gear,'sk',H.sk?.toFixed(2),'view',G.camera.view);
  if(view!=='in'){const c=g.cam,s=P.spec||S0,h=P.visH+(+(yaw||.9)),d=+far||(s.two?2.6:s.len>6?9:4.2),k=G.cockpit;const Z=s.seat?.h?.[0]||0,up=(s.seat?.h?.[1]||.9)+.25,x=P.vis.x+Math.sin(P.visH)*Z,z=P.vis.z+Math.cos(P.visH)*Z;c.position.set(x+Math.sin(h)*d,P.vis.y+up+(+(pit||.35)),z+Math.cos(h)*d);c.lookAt(x,P.vis.y+up,z);c.fov=38;c.updateProjectionMatrix();c.updateMatrixWorld();g.see.b.w=0}
  else if(yaw){G.camera.yaw=+yaw;G.camera.pit=+pit||0;G.camera.idle=0;g.view(.001)}
  G.traffic.frame(.001);g.draw();const u=g.R.domElement.toDataURL('image/jpeg',.9);if(H)H.press(false);window.gasY=0;run(10);return u},[type,view,act,t,yaw,pit,far]);
  if(!r.startsWith('data')){console.log(s,r);continue}const f=`${out}/${String(i++).padStart(2,'0')}_${type}_${view}_${act.replace(/[^a-z]/gi,'').slice(0,10)}.jpg`;fs.writeFileSync(f,Buffer.from(r.split(',')[1],'base64'));console.log(f)}
await b.close();
