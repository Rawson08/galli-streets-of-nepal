// minutes of street life without drawing: where do people get stuck, stand in walls or in the road? PORT=8420 node tools/people_sim.mjs <query> <seconds>
import {chromium} from 'playwright-core';const[,,q='q=low',sec='90']=process.argv,b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:640,height:360}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?`+q);await p.waitForFunction(()=>window.__people,null,{timeout:80000});
console.log(await p.evaluate(async sec=>{const g=__galli,G=g.G,C=G.crowd,W=g.world;g.begin();g.stop();g.player.place(222,-34,.8);for(let i=0;i<150;i++){W.update(222,-34);if(i%3===0)G.life.frame(.05);await new Promise(r=>setTimeout(r,20))}
 const ev={};for(const e of['scare','greet','bump','bang'])G.on(e,a=>{ev[e]=(ev[e]||0)+1;if(e==='greet')ev.text=a.text});
 const N={n:0,wall:0,road:0,roadStill:0,car:0,slide:0,over:0,jump:0,stuck:0},last=new Map,bad=[];const run=(s,f)=>{for(let i=0;i<s*60;i++){f?.(i);g.tick(1/60);if(i%4===0){g.view(1/15);for(const q of[G.traffic,C,G.life])q.frame(1/15)}if(i%30===0){const L=C.list;for(const q of L){N.n++;if(W.inside(q.x,q.y+1,q.z)){N.wall++;if(bad.length<8)bad.push([q.who,q.act,q.state,!!q.post,q.x.toFixed(1),q.z.toFixed(1)])}if(C.onRoad(q.x,q.z,0)){N.road++;if((q.v||0)<.1&&q.state!=='flee'&&!q.post)N.roadStill++}
   for(const v of G.traffic.list){const dx=q.x-v.x,dz=q.z-v.z;if(Math.abs(dx*v.fx+dz*v.fz)<v.hl-.1&&Math.abs(dx*v.fz-dz*v.fx)<v.hw-.1&&Math.abs(q.y-v.y)<1.5)N.car++}
   const o=last.get(q.id??q),d=o?Math.hypot(q.x-o[0],q.z-o[1]):0;if(o&&d>4)N.jump++;if(o&&q.state==='walk'&&d<.05)N.stuck++;last.set(q.id??q,[q.x,q.z])}
   for(let a=0;a<L.length;a++)for(let c=a+1;c<L.length;c++)if((L[a].x-L[c].x)**2+(L[a].z-L[c].z)**2<.09&&Math.abs(L[a].y-L[c].y)<1)N.over++}}};
 run(sec);const A={...N};const cnt=[C.list.length,C.want()];
 // ride through at speed on the motorbike
 const ent=G.player.enter('Pulsar135');let min=99,hit=0;const near=[];g.setBot(c=>{c.y=.8;c.x=0});run(25,i=>{const P=g.player.pos;if(i%20===0){let k=0;for(const q of C.list)if(Math.hypot(q.x-P.x,q.z-P.z)<45)k++;near.push(k)}});
 return JSON.stringify({ent,A,bad,cnt,ev,ride:[g.player.pos.x|0,g.player.pos.z|0,g.player.v.toFixed(1)],near:near.filter((_,i)=>i%8===0),cnt2:C.list.length,after:N},null,0)},+sec));await b.close();
