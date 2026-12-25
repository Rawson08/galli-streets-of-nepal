// The picture must never be wiped: a change of sharpness or window size right after drawing showed the blue page for one frame.
// Looks at the canvas at the end of every frame while the sharpness and the window change. usage: PORT=.. node tools/blank_test.mjs
import {chromium} from 'playwright-core';
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});let bad=0;
try{await Promise.all([['q=low&touch',1],['q=high',0]].map(async([q,touch])=>{const p=await b.newPage({viewport:{width:844,height:390},deviceScaleFactor:2,hasTouch:!!touch,isMobile:!!touch});p.on('pageerror',e=>{bad++;console.log('ERR',e.message)});
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?film=0&`+q);await p.waitForFunction(()=>window.__people,null,{timeout:60000});await p.evaluate(()=>{const g=__galli;g.begin();const cv=g.G.canvas,c=document.createElement('canvas');c.width=c.height=4;const x=c.getContext('2d',{willReadFrequently:true});const B=window.B={frames:0,blank:0,sizes:new Set,on:true};
 const look=()=>{x.clearRect(0,0,4,4);x.drawImage(cv,0,0,4,4);const d=x.getImageData(0,0,4,4).data;let a=0,s=0;for(let i=0;i<64;i+=4){a+=d[i+3];s+=d[i]+d[i+1]+d[i+2]}B.frames++;B.sizes.add(cv.width+'x'+cv.height);if(a<16*250||s<60)B.blank++;if(B.on)requestAnimationFrame(look)};requestAnimationFrame(look)});
// slow, then fast, as on a phone that gets warm
for(let i=0;i<8;i++){await p.evaluate(slow=>{const S=__galli.speed;S.wait=0;S.raised=false;S.ft=slow?4:2.5;S.n=slow?100:180;S.bad=slow?1:0;S.good=slow?0:4},i%4<3);await p.waitForTimeout(500);if(i===3||i===6){await p.setViewportSize({width:i===3?390:844,height:i===3?844:390});await p.waitForTimeout(400)}}
const r=await p.evaluate(()=>{B.on=false;return{frames:B.frames,blank:B.blank,sizes:[...B.sizes]}});const ok=r.blank===0&&r.sizes.length>=4;if(!ok)bad++;console.log(ok?'ok  ':'FAIL',q,JSON.stringify(r));await p.close()}))}finally{await b.close()}
process.exitCode=bad?1:0;
