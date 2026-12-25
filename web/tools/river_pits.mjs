// Compares the ground with and without the river: it may not leave single deep pits (in the deck of a bridge above all). usage: node tools/river_pits.mjs
import {chromium} from 'playwright-core';import {addNear} from './near.mjs';
const b=await chromium.launch({channel:'chrome',headless:true}),got=[];
for(const river of[0,1]){const p=await b.newPage({viewport:{width:320,height:200}});p.on('pageerror',e=>river&&console.log('ERR',e.message));if(!river)await p.route('**/data/river/**',r=>r.abort());
 await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=low&film=0`);await p.waitForFunction(()=>window.__ready,null,{timeout:45000});await addNear(p);
 got.push(await p.evaluate(async()=>{const W=__galli.world,o={},B=W.bounds;__galli.stop();for(const k in W.w.tiles){const[a,b]=k.split('_').map(Number);if(a>1||a<-6)continue;await near(a*128+64,b*128+64,10);const t=W.tiles.get(k);if(!t)continue;const h=[],pv=[];for(let j=0;j<128;j++)for(let i=0;i<128;i++){h.push(t.height[j*129+i]/50+t.yb);pv.push(W.isPaved(a*128+i+.5,b*128+j+.5)?1:0)}o[k]=[h,pv]}return o}));await p.close()}
await b.close();
// a pit: at least three of the four neighbours stand 45 cm higher, and they did not without the river
const pit=(h,i)=>{const x=i%128,y=i>>7;if(!x||!y||x===127||y===127)return 0;const d=[h[i-1],h[i+1],h[i-128],h[i+128]].map(v=>v-h[i]).sort((a,b)=>b-a);return d[2]};let m=0;const bad=[];
for(const k in got[0]){if(!got[1][k])continue;const[a,c]=k.split('_').map(Number),h0=got[0][k][0],h1=got[1][k][0];for(let i=0;i<h1.length;i++){m++;const d=pit(h1,i);if(d>.45&&pit(h0,i)<.3)bad.push([a*128+i%128,c*128+(i>>7),+d.toFixed(1)])}}
console.log('places looked at',m,'pits made by the river',bad.length);for(const q of bad.slice(0,25))console.log(`(${q[0]},${q[1]}) ${q[2]} m deep`);process.exitCode=bad.length?1:0;
