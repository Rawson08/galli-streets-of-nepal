// Rain and roofs: pictures from covered places in heavy rain, and what the height picture says there (it must know a roof above the head, and none in the open).
// usage: PORT=8420 node tools/roof_shots.mjs [folder] [low,high]
import {chromium} from 'playwright-core';import fs from 'fs';import {spawnSync} from 'child_process';
const out=process.argv[2]||'build/roofs',QS=(process.argv[3]||'high,low').split(','),D=JSON.parse(fs.readFileSync(new URL('../src/pit_data.json',import.meta.url)));fs.mkdirSync(out,{recursive:true});let bad=0;
// name, words, x, z, height of the floor (null = street), yaw, pitch, a roof above? (null = only a picture)
const Z=(D.ramp[2]+D.ramp[3])/2,V=[['1_park','Car park, from the ramp into the hall',423,Z,D.f,-1.4,0,true],['2_ramp','Ramp, looking out',430,Z,'ramp',1.57,.06,true],['3_mouth','Mouth of the ramp, from outside',449,Z,null,-1.57,-.08,false],
 ['4_sheds','Bus park, under a shed',78,752,null,1.2,.05,true],['5_bridge','Under the bridge','bridge',0,'low',0,0,true],['6_balcony','Lane under a balcony',-215.6,26,null,.1,-.1,null],['7_open','Highway in the open',12,75,null,3,-.05,false]];
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{for(const q of QS){const low=q==='low',c=await b.newContext(low?{viewport:{width:844,height:390},hasTouch:true,isMobile:true,deviceScaleFactor:2}:{viewport:{width:1600,height:740}}),p=await c.newPage(),pics=[];p.setDefaultTimeout(120000);p.on('pageerror',e=>{bad++;console.log('ERR',e.message.slice(0,300))});p.on('console',m=>{if(m.type()==='error'){bad++;console.log(m.text().slice(0,900))}});
 await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?check&film=0&q=${q}${low?'&touch':''}`);await p.waitForFunction(()=>window.__people);await p.addStyleTag({content:'body>*:not(canvas){display:none!important}'});await p.evaluate(()=>{const g=__galli;g.begin();g.stop();g.G.jobs.began=0;g.G.setTime(14);g.G.weather.choose('rain')});
 for(const[n,words,x,z,floor,yaw,pitch,roof]of V){const r=await p.evaluate(async([x,z,floor,yaw,pitch])=>{const g=__galli,G=g.G,W=g.world,P=g.player,LM=G.landmarks,wait=t=>new Promise(r=>setTimeout(r,t));
   if(x==='bridge'){const o=LM.places.bridge;x=o.x;z=o.z}
   const load=async()=>{P.place(x,z,yaw);for(let i=0;i<260&&(i<10||W.pending.size||W.townWait);i++){g.stream();await wait(20)}for(let k=0;k<90;k++){g.tick(1/30);g.view(1/30);LM.frame(1/60);await wait(3)}for(let k=0;k<200&&LM.sorted().some(q=>!q.full&&q.d<LM.far);k++){for(let j=0;j<30;j++)LM.frame(1/60);await wait(15)}};await load();
   // the place under the deck with the most room above the ground
   if(floor==='low'){let best=0,X=x,Zz=z;for(let a=-70;a<=70;a+=3)for(let c=-70;c<=70;c+=3){const t=W.height(x+a,z+c),u=W.height(x+a,z+c,-20);if(t!==null&&u!==null&&t-u>best&&t-u<14&&!(G.world.river?.depth?.(x+a,z+c)>.05)){best=t-u;X=x+a;Zz=z+c}}x=X;z=Zz;await load();floor=W.height(x,z,-20)}
   else if(floor==='ramp')floor=W.height(x,z,0);else if(floor===null)floor=W.height(x,z)??W.ground(x,z);
   for(let i=0;i<900;i++){G.weather.tick(1/30);G.weather.strike=1e9}
   P.place(x-Math.sin(yaw)*2.2,z-Math.cos(yaw)*2.2,yaw);P.pos.y=floor;const cam=()=>{const e=floor+1.6;g.cam.position.set(x,e,z);g.cam.fov=65;g.cam.updateProjectionMatrix();g.cam.lookAt(x+Math.sin(yaw)*Math.cos(pitch),e+Math.sin(pitch),z+Math.cos(yaw)*Math.cos(pitch));g.cam.updateMatrixWorld()};
   for(let i=0;i<130;i++){cam();G.weather.tick(1/60);G.weather.frame(1/60);await wait(8)}
   g.view(1/60);cam();W.river?.frame(1/60);W.river?.frame(1/60);g.light.frame(g.R,g.cam,{x,y:floor,z},yaw,0);g.stream(true);for(const o of[G.traffic,G.crowd,G.life,G.trees,G.weather])o?.frame?.(1/60);for(const v of[...G.traffic.list,...G.crowd.list])if(Math.hypot(v.x-x,v.z-z)<4)v.x+=600;cam();G.weather.frame(1/60);g.shine?.();g.draw();
   return{x:+x.toFixed(1),z:+z.toFixed(1),floor:+floor.toFixed(2),some:/* the ground is not in the height picture: -60 = open sky. An empty picture proves nothing */(()=>{let n=0;for(let a=-32;a<=32;a+=2)for(let c=-32;c<=32;c+=2)if((G.weather.roofs?.at(x+a,z+c)??-60)>-50)n++;return n})(),roof:G.weather.roofs?.at(x,z)??null,shelter:+G.weather.shelter.toFixed(2)}},[x,z,floor,yaw,pitch]);
  const f=`${out}/${q}_${n}.jpg`;await p.screenshot({path:f,type:'jpeg',quality:92});pics.push(`${f}=${words}, ${low?'phone':'high'}`);
  const has=r.roof===null||!r.some?null:r.roof>r.floor+1.7,ok=has!==null&&(roof===null||has===roof);if(!ok)bad++;console.log(ok?'ok  ':'BAD ',q,n,JSON.stringify(r))}
 await c.close();console.log(spawnSync('python3',['tools/views20.py',`${out}/${q}.jpg`,'2',...pics],{encoding:'utf8'}).stderr||`${out}/${q}.jpg`)}}
finally{await b.close();console.log(bad?'FAILED '+bad:'ALL PASSED')}
