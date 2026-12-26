// The scarf from the side: on the scooter at 40 km/h (three moments), in the river treading water and swimming; and what it costs. PORT=8420 node tools/scarf_shots.mjs <out folder> [query]
import fs from 'fs';import {open,at} from './_mv.mjs';
const out=process.argv[2],q=process.argv[3]||'q=high&time=11';fs.mkdirSync(out,{recursive:true});const {b,p}=await open({q,w:900,h:640});
try{await p.addStyleTag({content:'body>*:not(canvas){display:none!important}'});await at(p,6,0);
await p.evaluate(()=>{G.jobs.save.d.first=1;G.settings.toured=true;window.C={x:0,y:0};g.setBot(c=>Object.assign(c,{gas:0,brake:0,...C}));window.go=async(n,f)=>{for(let i=0;i<n;i++){g.tick(1/60);g.view(1/60);G.river.frame(1/60);g.stream();if(i%10===0)await new Promise(r=>setTimeout(r,4));if(f&&f())return i}return n};
 // the camera beside him: side in metres to his right, d = how far, up, what it looks at
 window.pic=(side,back,up,look,fov=30)=>{const K=g.cam,V=P.rider.j.head.getWorldPosition(new G.THREE.Vector3),h=P.visH,s=Math.sin(h),c=Math.cos(h);K.clearViewOffset?.();K.up.set(0,1,0);K.position.set(V.x-c*side-s*back,V.y+up,V.z+s*side-c*back);K.fov=fov;K.near=.05;K.aspect=900/640;K.updateProjectionMatrix();K.lookAt(V.x,V.y+look,V.z);K.updateMatrixWorld();for(let i=0;i<3;i++){g.see.b.w=0;g.draw()}return G.canvas.toDataURL('image/jpeg',.92)}});
const save=async(n,...a)=>fs.writeFileSync(`${out}/${n}.jpg`,Buffer.from((await p.evaluate(a=>pic(...a),a)).split(',')[1],'base64'));
// scooter
const ride=await p.evaluate(async()=>{const out=[];if(G.traffic)G.traffic.density=0;const E=[...G.graph.edges].filter(e=>e.len>170).map(e=>({e,a:G.graph.at(e,6,1,1.7),b:G.graph.at(e,e.len-6,1,1.7)})).filter(q=>Math.hypot(q.a.x-q.b.x,q.a.z-q.b.z)>(q.e.len-12)*.997).sort((p,q)=>Math.hypot(p.a.x,p.a.z)-Math.hypot(q.a.x,q.a.z)).slice(0,8);
 for(const{a}of E){for(let i=0;i<200;i++){W.update(a.x,a.z,true,0,0);await new Promise(r=>setTimeout(r,40));if(i>5&&!W.pending.size)break}P.setMode('walk');P.place(a.x,a.z,a.h);P.setMode('scooter');P.place(a.x,a.z,a.h);C.y=1;await go(600,()=>P.v>11.2);const v=P.v;C.y=.3;out.push([a.x|0,a.z|0,+(v*3.6).toFixed(0)]);if(v>11)return{ok:1,out}}return{out}});
console.log('scooter, roads tried [x,z,km/h]',JSON.stringify(ride));if(!ride.ok)throw Error('he never reached 40 km/h: no pictures');
for(const k of[1,2,3]){await save('scooter_'+k,2.4,.45,.05,-.25);console.log('picture',k,'km/h',await p.evaluate(()=>(P.v*3.6).toFixed(0)));await p.evaluate(()=>go(8))}
// cost of the outfit for one picture
console.log('ms a picture for all he wears, riding:',await p.evaluate(()=>{const n=4000;C.y=1;P.outfit.wind=.9;const t=performance.now();for(let i=0;i<n;i++)P.outfit.frame(1/60,P);return((performance.now()-t)/n).toFixed(4)}));
// river
await p.evaluate(async()=>{const R=G.river;C.y=0;let d=[0];P.exit?.();P.setMode('walk');P.place(-307,-60,0);for(let i=0;i<240;i++){W.update(P.pos.x,P.pos.z);await new Promise(r=>setTimeout(r,25));if(i>40&&!W.pending.size&&R.data!==null)break}for(let z=-120;z<120;z+=2)for(let x=-400;x<-200;x+=2){const e=R.depth(x,z);if(e>d[0])d=[e,x,z]}window.D=d;P.place(d[1],d[2],0);for(let i=0;i<120;i++){W.update(P.pos.x,P.pos.z);await new Promise(r=>setTimeout(r,25));if(i>20&&!W.pending.size)break}});
console.log('river depth, swim',await p.evaluate(async()=>{await go(170);return D[0].toFixed(2)+' '+P.swim}));console.log('ms a picture, treading water:',await p.evaluate(()=>{const n=4000,t=performance.now();for(let i=0;i<n;i++)P.outfit.frame(1/60,P);return((performance.now()-t)/n).toFixed(4)}));await save('river_tread_side',1.9,-.2,.35,-.12);await save('river_tread_near',.8,-1.3,.35,-.12);await save('river_tread_back',.8,1.4,.4,-.12);
await p.evaluate(async()=>{Object.assign(C,{y:1,run:true});await go(75);return P.swim}).then(v=>console.log('crawl, swim',v));await save('river_crawl',2.4,.3,.7,-.1);
}catch(e){console.log('ERR',e.message.slice(0,900))}await b.close();
