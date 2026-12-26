// Walks about the school row west of the Tinau bridge at 60 and 20 pictures a second: road, platform, steps to every shop, foot bridge, both flights of stairs, gate and court; and against its walls from outside.
// usage: PORT=8420 node tools/school_test.mjs [tier]   last line ALL PASSED or n FAILED
import {chromium} from 'playwright-core';import {addNear} from './near.mjs';
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:320,height:200}});p.on('pageerror',e=>console.log('FAIL page',e.message));
try{await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=${process.argv[2]||'low'}&film=0`);await p.waitForFunction(()=>window.__ready,null,{timeout:60000});await addNear(p);
const r=await p.evaluate(async()=>{const g=__galli,W=g.world,P=g.player,out=[];g.stop();g.begin();P.animate=()=>{};for(let i=0;i<400&&!g.G.moves;i++)await new Promise(r=>setTimeout(r,25));await near(-588,-250,150);for(let i=0;i<400&&g.G.landmarks.places.school.st!==2;i++)await new Promise(r=>setTimeout(r,25));W.movers.clear();
 const f=(o,a)=>(u,v)=>[o[0]+u*Math.cos(a)-v*Math.sin(a),o[1]+u*Math.sin(a)+v*Math.cos(a)],A=f([-629,-258],Math.PI/30),B=f([-533,-268],Math.PI/18),bay=4.844,ways={};
 ways['road, foot bridge, platform to the west end']=[A(46.6,-23.5),A(46.6,-20),A(46.6,-3),A(30,-2.9),A(2.5,-2.9)];
 for(let i=0;i<10;i++){const u=15.51+i*bay+2.42;ways['up to shop '+i+' and down']=[A(u,-3),A(u,1),A(u,-3)]}
 for(const u of[3.05,8.05,13.05])ways['small bridge '+u]=[A(u,-3),A(u,1.2)];
 ways['stairs from the lane up']=[B(3.4,13),B(3.4,10),B(3.4,-3)];ways['gate and court']=[A(39.9,37),A(39.9,30),A(39.9,14),A(20,14.5)];
 for(const[k,R]of Object.entries({...ways}))if(!/down/.test(k))ways[k+', back']=[...R].reverse();
 const go=(R,hz,max=60)=>{P.setMode('walk');P.place(R[0][0],R[0][1],0);let i=1,t=0,jump=0;const y0=P.pos.y;let hi=y0,lo=y0;for(;t<max&&i<R.length;t+=1/hz){const[x,z]=R[i],d=Math.hypot(x-P.pos.x,z-P.pos.z);if(d<.4){i++;continue}const c=g.ctl,a=Math.atan2(x-P.pos.x,z-P.pos.z);c.cam=0;c.x=-Math.sin(a);c.y=Math.cos(a);c.run=c.jump=c.hand=false;c.gas=c.brake=0;const y=P.pos.y;P.step(1/hz,c);jump=Math.max(jump,Math.abs(P.pos.y-y));hi=Math.max(hi,P.pos.y);lo=Math.min(lo,P.pos.y)}return{ok:i>=R.length,i,t,jump,hi,lo}};
 for(const hz of[60,20])for(const[k,R]of Object.entries(ways)){const q=go(R,hz);out.push(`${q.ok&&q.jump<.35?'ok  ':'FAIL'} ${hz}/s ${k}: ${q.i}/${R.length} in ${q.t.toFixed(0)} s, heights ${q.lo.toFixed(1)} to ${q.hi.toFixed(1)}, biggest jump ${(q.jump*100).toFixed(0)} cm, at ${P.pos.x.toFixed(1)},${P.pos.z.toFixed(1)}`)}
 // walls hold: from outside straight at them for 5 s
 for(const[k,a,b]of[['shop front',A(40,-1),A(40,8)],['court side',A(30,15),A(30,5)],['west gable',A(-3,7),A(6,7)],['grey block, road side',A(68.5,-20),A(68.5,-10)],['pattern house',A(80,-13),A(80,0)],['school wall',A(25,35),A(25,29)],['gate post',A(42.95,35),A(42.95,30)]]){go([a,b],60,5);const l=Math.hypot(b[0]-a[0],b[1]-a[1]),s=((P.pos.x-a[0])*(b[0]-a[0])+(P.pos.z-a[1])*(b[1]-a[1]))/l;out.push(`${s<l-1?'ok  ':'FAIL'} ${k} holds: came ${s.toFixed(1)} of ${l.toFixed(1)} m`)}
 return out});console.log(r.join('\n'));const n=r.filter(l=>l.startsWith('FAIL')).length;console.log(n?n+' FAILED':'ALL PASSED')}finally{await b.close()}
