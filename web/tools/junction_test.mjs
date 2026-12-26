// Every junction and island of the map: traffic and people for 5 minutes each in fast time. Measures who drives through whom, through poles, trees, walls, over islands and kerbs, who stands still over 30 s, and people standing on the carriageway (more than 0.9 m in from its edge: without a footway people wait and walk along the edge).
// Stations lie so that each junction is within 80 m of one; everything found is put down to the nearest junction.
// usage: PORT=8420 node tools/junction_test.mjs [seconds=300] [tier=low]
//   ONLY=x,z[,radius] only the stations near a place   PART=1/4 a quarter of the map   PIC=6 pictures from above of the worst six (build/junctions/)   OUT=file.json (build/junctions.json)
//   BASE=file.json compare with an earlier run. The last line: ALL PASSED or n places with faults
import {chromium} from 'playwright-core';import {addNear} from './near.mjs';import fs from 'fs';
const sec=+(process.argv[2]||300),q=process.argv[3]||'low',E=process.env,only=E.ONLY?.split(',').map(Number),[pt,pn]=(E.PART||'1/1').split('/').map(Number),OUT=E.OUT||`build/junctions${pn>1?'_'+pt:''}.json`;
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});let p;const J=new Map;let bad=0;
const open=async()=>{await p?.close();p=await b.newPage({viewport:{width:900,height:600}});p.on('pageerror',e=>{bad++;console.log('ERR',e.message.slice(0,300))});await p.goto(`http://127.0.0.1:${E.PORT||8420}/?q=${q}&film=0`);await p.waitForFunction(()=>window.__people&&__galli.G.traffic?.on,null,{timeout:120000});await addNear(p);
 return p.evaluate(()=>{const g=__galli,G=g.G,W=g.world,gr=G.graph,T=G.traffic;g.begin();g.stop();G.ui.endTour?.();G.setTime(11);
  // junctions: three roads or more, nodes nearer than 16 m to each other are one place
  const N=[];for(const n of gr.nodes){const e=n.e.filter(e=>e.main);if(e.length<3||!W.within(n.x,n.z,20))continue;const w=Math.max(...e.map(e=>e.w)),o=N.find(o=>Math.hypot(o.x-n.x,o.z-n.z)<(o.w>=7||w>=7?26:14));if(o){o.w=Math.max(o.w,w);continue}N.push({x:+n.x.toFixed(1),z:+n.z.toFixed(1),w,ring:e.some(x=>x.ring)})}
  window.JN=N.sort((a,b)=>b.w-a.w);const S=[];const left=new Set(N);while(left.size){let best=null,k=0;for(const n of left){let c=0;for(const m of left)if(Math.hypot(m.x-n.x,m.z-n.z)<80)c++;if(c>k){k=c;best=n}}const mem=[...left].filter(m=>Math.hypot(m.x-best.x,m.z-best.z)<80);for(const m of mem)left.delete(m);S.push([best.x,best.z,mem.length])}
  const sat=(a,b)=>{let m=9;for(const[u,w]of[[a,b],[b,a]])for(const[ax,az,e]of[[u.fx,u.fz,u.hl],[u.fz,-u.fx,u.hw]]){const d=Math.abs((w.x-u.x)*ax+(w.z-u.z)*az),r=Math.abs(w.fx*ax+w.fz*az)*w.hl+Math.abs(w.fz*ax-w.fx*az)*w.hw;m=Math.min(m,e+r-d)}return m};
  // is there something solid at body height? (W.inside also says yes up to 0.9 m above a low wall)
  const S3=(x,y,z)=>{for(const t of W.near(x,z))for(const b of t.polys){if(!b||b.h<1||b.y+b.h<y+.45||b.y>y+1.3||x<b.x0||x>b.x1||z<b.z0||z>b.z1)continue;const v=b.v;let c=false;for(let i=0,j=v.length-2;i<v.length;j=i,i+=2)if((v[i+1]>z)!==(v[j+1]>z)&&x<(v[j]-v[i])*(z-v[i+1])/(v[j+1]-v[i+1])+v[i])c=!c;if(c)return b}return null};
  window.station=async(X,Z,sec)=>{const P=G.player,C=G.crowd,L=T.L;await near(X,Z,200);W.movers.clear();P.setMode('walk');P.place(X,Z,0);P.setMode('chute');P.v=0;P.pos.y=(W.height(X,Z)??0)+60;P.root.visible=false;G.camera.focus={x:X,y:0,z:Z};G.film=null;
   g.cam.position.set(X,P.pos.y+30,Z);g.cam.lookAt(X,0,Z+.1);g.cam.updateMatrixWorld();for(const v of[...T.list])T.take(v);for(const c of[...C.list])C.drop(c);T.seeded=C.seeded=false;T.ax=undefined;T.known=false;for(let i=0;i<400&&!L.measure(X,Z,60,T.R*1.2);i++);G.life.settle?.(4000);
   const out={},at=(k,x,z,d=0,t='')=>{let b=null,m=1e9;for(const n of JN){const D=(n.x-x)**2+(n.z-z)**2;if(D<m){m=D;b=n}}if(m>3600)return;const id=b.x+','+b.z,o=out[id]??={};const r=o[k]??={n:0,worst:0,at:''};if(k!=='people'||d===5)r.n++;if(d>=r.worst){r.worst=d;r.at=x.toFixed(0)+','+z.toFixed(0)+' '+t}};
   T.gave=[];const pairs=new Map,solid=new Map,anc=new Map,ppl=new Map,thru={};let ms=0;
   for(let s=0;s<sec*60;s++){const t0=performance.now();T.tick(1/60);if(s%2===0)C.tick(1/30);ms+=performance.now()-t0;G.time+=1/60;if(s%600===0)await new Promise(r=>setTimeout(r));if(s<600||s%6)continue;const A=T.list;
    for(let i=0;i<A.length;i++){const a=A[i];if(!(Math.hypot(a.x-X,a.z-Z)<110))continue;
     for(let j=i+1;j<A.length;j++){const c=A[j];if(Math.abs(a.x-c.x)>12||Math.abs(a.z-c.z)>12||Math.abs(a.y-c.y)>2.5)continue;const d=sat(a,c);if(d>.12){const k=a.id<c.id?a.id+'_'+c.id:c.id+'_'+a.id;if(!pairs.has(k)){pairs.set(k,1);at('cars',a.x,a.z,d,a.type+'/'+c.type+' '+d.toFixed(2)+' m deep')}}}
     // walls, poles and trees
     const cs=[[1,1],[1,-1],[-1,1],[-1,-1]].map(([f,r])=>[a.x+a.fx*a.hl*.95*f+a.fz*a.hw*.95*r,a.z+a.fz*a.hl*.95*f-a.fx*a.hw*.95*r]),once=(k,...q)=>{const id=a.id+k;if(!solid.has(id)){solid.set(id,1);at(k,...q)}};
     for(const[x,z]of cs)if(S3(x,a.y,z))once('wall',x,z,1,a.type);
     for(const t of W.near(a.x,a.z))for(const o of t.obj){if(Math.abs(o.x-a.x)>8||Math.abs(o.z-a.z)>8||Math.abs(o.y-a.y)>2.5||W.taken.has(o.id))continue;const n=W.obj[o.k];if(!n.half)continue;const post=n.tall||n.name==='pole',H=post?[.12,.12]:n.half,d=sat(a,{x:o.x,z:o.z,fx:o.c,fz:-o.n,hl:H[0]*(o.s||1),hw:H[1]*(o.s||1)});if(d>(post?.04:.12))once(post?'pole':'parked',o.x,o.z,d,a.type+' through '+n.name+' '+d.toFixed(2)+' m')}
     // islands and kerbs: a corner of the body well over ground that is higher than under the wheels in the middle
     {const y=W.height(a.x,a.z,a.y+1);let up=0;for(const[x,z]of cs){const h=W.height(x,z,a.y+1),m=W.height((x+a.x)/2,(z+a.z)/2,a.y+1);if(y!==null&&h!==null&&m!==null&&h-m>.1&&!W.isPaved(x,z)&&Math.abs(m-y)<.07)up=Math.max(up,h-m)}if(up)once('kerb',a.x,a.z,up,a.type+' '+(up*100).toFixed(0)+' cm')}
     // does it get on? not 3 m further in 30 s
     if(!a.stop){const q=anc.get(a.id);if(!q||Math.hypot(a.x-q[0],a.z-q[1])>3)anc.set(a.id,[a.x,a.z,s]);else{const t=(s-q[2])/60;if(t>30){const e=L.g.edges[a.ed[Math.floor(a.u)&63]];q[4]??={};q[4].t=t;q[4].i=a.type+' edge '+e.id+' '+e.c+e.w+' by '+(a.by?.type||(a.by?'thing':'nothing'))+(a.shut?' shut':'')}}if(q&&q[4]&&(Math.hypot(a.x-q[0],a.z-q[1])>3||s>sec*60-12||!A.includes(a))){at('jam',q[0],q[1],q[4].t,q[4].i+' '+q[4].t.toFixed(0)+' s')}}else anc.delete(a.id)}
    // people who stand on a wide road and are not crossing it
    if(s%60===0)for(const c of C.list){if(Math.hypot(c.x-X,c.z-Z)>100||c.on===false)continue;const st=c.v<.15&&!/cross|flee|gape|help|cheer/.test(c.state)&&W.isPaved(c.x,c.z);let on=false;if(st){const n=gr.nearest(c.x,c.z);on=n&&n.e.w>=5&&n.d<(n.e.c==='trunk'&&n.e.w>=14?(n.e.w>16?8.5:12):n.e.w)/2-.9}if(!on){ppl.delete(c);continue}const t=(ppl.get(c)||0)+1;ppl.set(c,t);if(t>=5)at('people',c.x,c.z,t,c.who+' '+c.state+' '+(c.act||'')+(c.post?' post':''))}
   }
   // knots the game had to loosen by letting a vehicle go
   for(let i=0;i<T.gave.length;i+=2)at('gave',T.gave[i],T.gave[i+1],1,'');T.gave=null;
   // jams that still stand at the end count too
   for(const[id,q]of anc)if(q[4]&&!q[5]&&T.list.some(a=>a.id===id&&Math.hypot(a.x-q[0],a.z-q[1])<=3)&&(sec*60-q[2])/60>30){const t=(sec*60-q[2])/60;at('jam',q[0],q[1],t,q[4].i+' '+t.toFixed(0)+' s, to the end')}
   return{out,ms:ms/sec/60,n:T.list.length,people:C.list.length}};
  window.above=async(x,z)=>{await near(x,z,130);T.density;const y=W.height(x,z)??0;g.cam.position.set(x+3,y+42,z+16);g.cam.lookAt(x,y,z);g.cam.updateMatrixWorld(true);G.camera.focus={x,y,z};W.update(x,z,true);W.dirty=true;for(let i=0;i<30;i++){G.life.frame(1/30);await new Promise(r=>setTimeout(r,15))}T.frame?.(1/30);C0();g.draw();g.draw()};const C0=()=>G.crowd.frame(1/30);
  return{N:JN,S}})};
let {N,S}=await open();if(only)S=S.filter(s=>Math.hypot(s[0]-only[0],s[1]-only[1])<(only[2]||40));S=S.filter((s,i)=>i%pn===pt-1);console.log(N.length,'junctions,',S.length,'stations');
const t0=Date.now();for(let i=0;i<S.length;i++){if(i&&i%12===0)await open();const[x,z]=S[i];let r;try{r=await p.evaluate(a=>station(...a),[x,z,sec])}catch(e){console.log('station',x,z,e.message.slice(0,120));await open();try{r=await p.evaluate(a=>station(...a),[x,z,sec])}catch(e){bad++;continue}}
 for(const id in r.out){const o=J.get(id)??J.set(id,{}).get(id);for(const k in r.out[id]){const a=r.out[id][k],c=o[k];if(!c||a.worst>c.worst)o[k]={...a,n:Math.max(a.n,c?.n||0)};else c.n=Math.max(c.n,a.n)}}
 fs.writeFileSync(OUT,JSON.stringify([...J],null,0));if(E.V)console.log(`${i+1}/${S.length} ${x},${z} ${r.n} vehicles ${r.people} people ${r.ms.toFixed(2)} ms ${JSON.stringify(r.out)}`)}
const W8={wall:6,pole:6,jam:4,gave:2,cars:1,kerb:1.5,parked:1,people:1},score=o=>Object.entries(o).reduce((a,[k,v])=>a+W8[k]*Math.min(v.n,12)*(k==='cars'?.5+v.worst:k==='jam'?.5+v.worst/60:1),0),R=[...J].map(([id,o])=>({id,o,s:score(o)})).sort((a,b)=>b.s-a.s);
const T={};for(const{o}of R)for(const k in o){const t=T[k]??={places:0,n:0,worst:0};t.places++;t.n+=o[k].n;t.worst=Math.max(t.worst,o[k].worst)}
for(const{id,o,s}of R.slice(0,+E.TOP||60))console.log(s.toFixed(1).padStart(6),id.padEnd(16),Object.entries(o).map(([k,v])=>`${k} ${v.n} (${v.at})`).join('; '));
console.log('total',JSON.stringify(T),((Date.now()-t0)/60000).toFixed(1)+' min');
if(E.BASE){const B=new Map(JSON.parse(fs.readFileSync(E.BASE,'utf8')));const q={};for(const[,o]of B)for(const k in o)q[k]=(q[k]||0)+o[k].n;console.log('before',JSON.stringify(q))}
if(+E.PIC){fs.mkdirSync('build/junctions',{recursive:true});for(const{id}of R.slice(0,+E.PIC)){await p.evaluate(a=>above(...a),id.split(',').map(Number));await p.screenshot({path:`build/junctions/${id}.jpg`,type:'jpeg',quality:86})}}
await b.close();const f=R.filter(r=>r.o.wall||r.o.pole||r.o.jam||r.o.kerb||r.o.cars?.worst>.3||r.o.people).length;console.log(f||bad?f+' places with faults'+(bad?', '+bad+' page errors':''):'ALL PASSED');process.exit(f||bad?1:0);
