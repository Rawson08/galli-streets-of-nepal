// Pictures of the helicopter: on the pad, starting, near, cockpit, look-down, over the river, high above Traffic Chowk, dusk. PORT=8420 node tools/heli_shots.mjs <out folder> [query] [names,with,commas]
import {chromium} from 'playwright-core';import fs from 'fs';const[,,out='build/heli',q='q=low&touch',only]=process.argv,want=only?.split(',');fs.mkdirSync(out,{recursive:true});const ph=q.includes('touch');
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{const p=await b.newPage(ph?{viewport:{width:844,height:390},deviceScaleFactor:2,hasTouch:true,isMobile:true}:{viewport:{width:1280,height:720}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>/error/i.test(m.type())&&console.log(m.text().slice(0,300)));
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?film=0&check&`+q);await p.waitForFunction(()=>window.__people,null,{timeout:90000});
await p.evaluate(async()=>{const g=__galli,G=g.G;PADX=85;PADZ=527;C={};G.settings.toured=true;G.ui.set.toured=true;document.head.insertAdjacentHTML('beforeend','<style>#card{display:none!important}</style>');G.jobs.save.d.first=1;g.begin();window.H=G.heli;const t=G.input.tick.bind(G.input);G.input.tick=(...a)=>{t(...a);Object.assign(G.ctl,C)};window.S=async(n,c)=>{C=c||{};const t0=performance.now();while(performance.now()-t0<n*16.7)await new Promise(r=>setTimeout(r,20));C={}};
 window.open_=async(x,z)=>{for(let i=0;i<200;i++){if([[0,0],[60,0],[-60,0],[0,60],[0,-60]].every(([a,b])=>g.world.tileAt(x+a,z+b)))break;await new Promise(r=>setTimeout(r,50))}await S(50)};
 window.at=async(x,z,agl,h=0,v=0)=>{const pl=G.player;G.camera.free(false);if(!H.flying){pl.place(87.6,527,3.1);await open_(87,527);pl.enter(H.rec)}H.spool=1;H.down=false;H.hp=1;const put=()=>{const y=G.world.ground(x,z)??8;pl.pos.set(x,y+agl,z);pl.old.copy(pl.pos);pl.h=pl.oldH=h;H.last=[x,z];H.vx=Math.sin(h)*v;H.vz=Math.cos(h)*v;H.vy=0;H.agl=agl};put();G.camera.first=true;await open_(x,z);put();G.camera.first=true}});
const V={pad:async()=>p.evaluate(async()=>{const G=__galli.G;if(H.flying)G.player.exit();G.camera.free(false);G.player.place(PADX+8,PADZ+8,-2.4);await open_(PADX,PADZ)}),
 side:async()=>{await p.evaluate(async()=>{const G=__galli.G,c=G.camera;c.free(true);c.fly.set(PADX+8.5,H.rec.y+2.2,PADZ+1.5);c.fh=-1.67;c.fp=-.07;await S(20)})},
 near:async()=>p.evaluate(async()=>{const c=__galli.G.camera;c.free(true);c.fly.set(PADX+4.6,20,PADZ);while(!H.n)await S(10);await S(60);const f=()=>{c.fly.set(PADX+4.6,H.rec.y+1.8,PADZ+1.6);c.fh=-1.85;c.fp=-.05};f();await S(30);f();await S(10)}),
 front:async()=>{await p.evaluate(async()=>{const c=__galli.G.camera;c.free(true);c.fly.set(PADX+4.6,H.rec.y+1.9,PADZ-6.4);c.fh=-.62;c.fp=-.05;await S(20)})},
 top:async()=>{await p.evaluate(async()=>{const c=__galli.G.camera;c.free(true);c.fly.set(PADX+7,H.rec.y+8,PADZ+9);c.fh=-2.5;c.fp=-.6;await S(20);})},
 sit:async()=>p.evaluate(async()=>{const G=__galli.G;G.camera.free(false);G.player.place(PADX+2.6,PADZ,3.1);await S(10);G.player.enter(H.rec);await S(200)}),
 lift:async()=>p.evaluate(async()=>{await S(120,{up:1});await S(30,{})}),
 chase:async()=>p.evaluate(async()=>{await at(20,430,38,2.9,20);await S(140,{y:1})}),
 bank:async()=>p.evaluate(async()=>{await S(70,{y:1,x:1})}),
 cockpit:async()=>p.evaluate(async()=>{const G=__galli.G;await at(60,480,45,3.0,20);while(G.camera.view!=='first')G.camera.nextView();await S(90,{y:.6})}),
 down:async()=>p.evaluate(async()=>{const G=__galli.G;await at(PADX+2,PADZ+3,16,3.1);while(G.camera.view!=='down')G.camera.nextView();await S(60,{})}),
 river:async()=>p.evaluate(async()=>{const G=__galli.G;await at(-300,-120,5,2.9);while(G.camera.view!=='chase')G.camera.nextView();await S(150,{})}),
 high:async()=>p.evaluate(async()=>{const G=__galli.G;while(G.camera.view!=='chase')G.camera.nextView();await at(232,60,150,3.14,30);await S(90,{y:.8})}),
 top400:async()=>p.evaluate(async()=>{await at(100,200,390,3.0,40);await S(60,{y:1})}),
 street:async()=>p.evaluate(async()=>{await at(232,-20,7,1.2);await S(160,{})}),
 roof:async()=>p.evaluate(async()=>{await at(92.4,-220,22,1.2);await S(420,{up:-1});await S(30,{})})};
for(const k of want||Object.keys(V)){try{await V[k]();await p.screenshot({path:`${out}/${k}.jpg`,type:'jpeg',quality:86});console.log(k,JSON.stringify(await p.evaluate(()=>({fly:H.flying,agl:+H.agl.toFixed(1),down:H.down,hp:+H.hp.toFixed(2),v:+__galli.G.player.v.toFixed(1),spool:+H.spool.toFixed(2),calls:__galli.R?.info?.render.calls,puffs:__galli.G.life.puffs.mesh.geometry.instanceCount,wash:+H.wash.toFixed(2),disc:H.disc.visible,tris:__galli.R?.info?.render.triangles}))))}catch(e){console.log(k,'FAILED',e.message.slice(0,300))}}
}finally{await b.close()}
