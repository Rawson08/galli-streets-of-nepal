// Do all hand-built places really come? Cold start, a ride and a jump to each: its pack must be loaded and DRAWN in time, and its walls must stop the player from the first moment he is there.
// Places without a pack of their own (Golpark, Hatbazar ..) are checked by their map houses. usage: PORT=8420 node tools/places_test.mjs   -> last line "ALL PASSED" or "FAILED", exit code 0 or 1
import {chromium} from 'playwright-core';import fs from 'fs';
const COLD=12,JUMP=8,FAR=100;   // seconds after a cold start and after a jump; metres at which a place must stand on a ride
const need=['data/h/','data/n/','data/m/','data/r/'].flatMap(d=>Object.keys(JSON.parse(fs.readFileSync(new URL('../public/'+d+'index.json',import.meta.url))).places));
const bad=[],t0=Date.now(),b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
const say=(ok,s)=>{console.log((ok?'ok      ':'FAILED  ')+s);if(!ok)bad.push(s)};
try{const p=await b.newPage({viewport:{width:844,height:390},hasTouch:true});p.on('pageerror',e=>say(false,'page error '+e.message.slice(0,200)));p.on('console',m=>/^landmark /.test(m.text())&&say(false,m.text().slice(0,200)));
if(process.env.BREAK==='pack')await p.route('**/data/n/n5.bin',r=>r.fulfill({status:404,body:''}));   // BREAK=pack or BREAK=walls: the test must then fail
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=low&touch&film=0`);await p.waitForFunction(()=>window.__people,null,{timeout:80000});
await p.evaluate(()=>{const g=__galli,G=g.G,P=g.player,W=g.world,M=G.landmarks;g.begin();window.T={sleep:s=>new Promise(r=>setTimeout(r,s*1e3)),frame:()=>new Promise(requestAnimationFrame),
 // seconds until the pack of a place is loaded and one of its large shapes went through the graphics chip; -1 = never
 async drawn(id,max,t=performance.now()){const q=M.places[id];let hit=false;while((performance.now()-t)/1e3<max){if(q.st===2&&q.m)for(const o of q.m)if(!o.userData.c.l&&!o.__see){o.__see=1;const f=o.onAfterRender;o.onAfterRender=function(...a){hit=true;return f.apply(this,a)}}if(hit&&q.full)return(performance.now()-t)/1e3;P.h+=.03;if(G.camera.yaw!==undefined)G.camera.yaw+=.03;await T.frame()}return -1},
 async ground(x,z,max){const t=performance.now();while((performance.now()-t)/1e3<max){if(W.tileAt(x,z))return(performance.now()-t)/1e3;await T.frame()}return -1},
 // walks into the nearest walls from outside, up to three of them; every one must hold
 walls(x,z,r){const C=[];for(let i=-2;i<3;i++)for(let j=-2;j<3;j++)for(const t of W.near(x+i*40,z+j*40))for(const b of t.polys||[])if(b&&b.h>3.5&&!C.some(c=>c.b===b))C.push({b,d:Math.hypot((b.x0+b.x1)/2-x,(b.z0+b.z1)/2-z)});C.sort((a,b)=>a.d-b.d);let n=0,through=0;const step=P.step;
  for(const{b,d}of C){if(n>=3||d>r)break;const v=b.v;let best=null;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2){const ax=v[j],az=v[j+1],l=Math.hypot(v[i]-ax,v[i+1]-az);if(l<2.5)continue;for(const s of[1,-1]){const nx=s*(v[i+1]-az)/l,nz=-s*(v[i]-ax)/l,mx=(ax+v[i])/2,mz=(az+v[i+1])/2,gy=W.height(mx+nx*1.6,mz+nz*1.6);if(W.inside(mx-nx*.5,gy+.6,mz-nz*.5)&&!W.inside(mx+nx*1.6,gy+.6,mz+nz*1.6)&&!W.inside(mx+nx*.7,gy+.6,mz+nz*.7)&&gy<b.y+1.2&&gy>b.y-1.2)best={nx,nz,mx,mz}}}if(!best)continue;n++;
   P.setMode('walk');const h=Math.atan2(-best.nx,-best.nz);P.place(best.mx+best.nx*1.6,best.mz+best.nz*1.6,h);for(let i=0;i<110;i++)step.call(P,1/60,{x:0,y:1,gas:0,brake:0,run:false,cam:h});if((P.pos.x-best.mx)*best.nx+(P.pos.z-best.mz)*best.nz<-.4&&P.pos.y<b.y+b.h-1)through++}return{n,through}}}});
if(process.env.BREAK==='walls')await p.evaluate(()=>{const w=__galli.world;w.collide=()=>null;__galli.player.near.world.collide=()=>null});
// 1. cold: from the first picture straight to the lanes
{const r=await p.evaluate(async s=>{__galli.player.place(-976,255,0);return[await T.drawn('n1',s),await T.drawn('n2',s)]},COLD);say(r[0]>=0&&r[1]>=0,`cold start in the lanes: n1 ${r[0].toFixed(1)} s, then n2 ${r[1].toFixed(1)} s`)}
// 2. a ride at 60 km/h from the east: the blocks must stand before he is near
{const r=await p.evaluate(async FAR=>{const g=__galli,G=g.G,P=g.player,W=g.world,M=G.landmarks;P.place(200,-600,0);for(let i=0;i<80&&M.places.n5.st;i++)await T.sleep(.1);const gone=!M.places.n5.st;const A=[-320,-210];P.place(A[0],A[1],0);await T.ground(A[0],A[1],8),B=[-850,60],l=Math.hypot(B[0]-A[0],B[1]-A[1]);let s=0,at=-1;const old=P.step;P.setMode('Swift');P.step=function(dt){s=Math.min(l,s+16.7*dt);this.pos.x=A[0]+(B[0]-A[0])*s/l;this.pos.z=A[1]+(B[1]-A[1])*s/l;this.h=Math.atan2(B[0]-A[0],B[1]-A[1]);this.v=16.7;this.pos.y=W.height(this.pos.x,this.pos.z,this.pos.y+2)??this.pos.y;this.lastG=this.pos.y};
  while(s<l-1&&at<0){const q=M.places.n5;if(at<0&&q.st===2&&q.m.some(o=>!o.userData.c.l&&o.visible))at=q.d;await T.frame()}delete P.step;P.setMode('walk');return{gone,at:at<0?at:Math.max(0,at)}},FAR);say(r.gone&&r.at>=FAR,`ride at 60 km/h: n5 stood when its edge was still ${r.at.toFixed(0)} m away`+(r.gone?'':' (it was never unloaded: nothing tested)'))}
// 3. a jump to each
const L=await p.evaluate(()=>{const M=__galli.G.landmarks,o=Object.values(M.places).map(q=>[q.id,q.x,q.z,Math.min(q.R,60)]);for(const c of M.list)if(!Object.values(M.places).some(q=>Math.hypot(q.x-c.x,q.z-c.z)<q.R))o.push(['map:'+c.id,c.x,c.z,90]);return o});
for(const id of need)if(!L.some(q=>q[0]===id))say(false,id+' is in the pack but the game does not know it');
// far from one to the next, so that each has to come anew
L.sort((a,b)=>a[1]-b[1]);const half=L.length+1>>1,O=[];for(let i=0;i<half;i++){O.push(L[i]);if(L[i+half])O.push(L[i+half])}
for(const[id,x,z,r]of O){const q=await p.evaluate(async([id,x,z,r,max])=>{const P=__galli.player,own=!id.startsWith('map:'),was=own&&__galli.G.landmarks.places[id].st;P.setMode('walk');const t0=performance.now();P.place(x,z,0);const g=await T.ground(x,z,max);if(g<0)return{g};const w=T.walls(x,z,r);P.place(x,z,0);return{g,w,was,d:own?await T.drawn(id,max,t0):0}},[id,x,z,r,JUMP]);
 say(q.g>=0&&q.d>=0&&q.w&&!q.w.through,`${id}: ground ${q.g.toFixed(1)} s, `+(id.startsWith('map:')?'map houses':`drawn ${q.d===undefined?'-':q.d.toFixed(1)} s${q.was?' (was still loaded)':''}`)+`, walls ${q.w?q.w.n?q.w.n-q.w.through+' of '+q.w.n+' hold':'none near to test':'-'}`);if((id.startsWith('map:')||/^n\d/.test(id))&&q.w&&!q.w.n)say(false,id+': no wall found to test')}
}catch(e){say(false,e.message.slice(0,300))}finally{await b.close()}
console.log(Math.round((Date.now()-t0)/1e3)+' s');console.log(bad.length?'FAILED '+bad.length:'ALL PASSED');process.exit(bad.length?1:0);
