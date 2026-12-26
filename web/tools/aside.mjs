// Parked vehicles and poles that stand in the way on the roads of the jobs: finds a free place beside the road for each and writes src/aside.json,
// which the worker reads (src/aside.js). The places come from tools/stuck_test.mjs. Houses, landmark walls and trees are only listed.
// usage: PORT=8420 node tools/aside.mjs stuck1.json [stuck2.json ..]        old entries stay
import {chromium} from 'playwright-core';import fs from 'fs';import {addNear} from './near.mjs';
const F='src/aside.json',old=fs.existsSync(F)?JSON.parse(fs.readFileSync(F)):[],spots=[];
for(const f of process.argv.slice(2))for(const q of JSON.parse(fs.readFileSync(f)))for(const e of q.all){let n=0;for(const o of e.what)if(o.obj&&o.obj!=='grown'&&!o.obj.startsWith('tree')){spots.push({x:o.at[0],z:o.at[1],name:o.obj,r:1.2});n++}else if(o.extra){spots.push({x:e.x,z:e.z,name:o.extra,r:26});n++}}
const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']});
try{const p=await b.newPage({viewport:{width:320,height:200}});p.setDefaultTimeout(0);p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=low&film=0`);await p.waitForFunction(()=>window.__people&&__galli.G.jobs?.ready,null,{timeout:90000});await p.evaluate(()=>{__galli.stop();window.__w=__galli.world});await addNear(p);
 const r=await p.evaluate(async spots=>{const g=__galli,G=g.G,W=g.world,nav=G.jobs.nav,out=[],done=new Set,sq=new Map;W.movers.clear();for(const s of spots){const k=Math.floor(s.x/100)+'_'+Math.floor(s.z/100);(sq.get(k)||sq.set(k,[]).get(k)).push(s)}
  for(const L of sq.values()){await near(L[0].x,L[0].z,190);
   for(const s of L){const P=[];for(const t of W.near(s.x,s.z))for(const o of t.obj){const d=Math.hypot(o.x-s.x,o.z-s.z);if(d<s.r&&W.obj[o.k].name===s.name&&!done.has(o.id))P.push([d,o])}P.sort((a,b)=>a[0]-b[0]);
    for(const[,o]of P){const h=W.obj[o.k].half,pole=s.name==='pole';if(!h)continue;const hx=h[0]*o.s,hz=h[1]*o.s,e=nav.near(o.x,o.z,0);if(!e||e.d>12)continue;
     // place beside the road: across = signed distance from its middle
     const ext=(e,q)=>{const nx=Math.cos(e.h),nz=-Math.sin(e.h);return hx*Math.abs(nx*q.c-nz*q.n)+hz*Math.abs(nx*q.n+nz*q.c)},wide=e=>(e.c==='trunk'&&e.w>=14?(e.w>16?8.5:12):e.w)/2,half=wide(e.e),a=ext(e,o);
     if(e.d-a>half+(pole?.3:-.35))continue;   // it does not stand in the lane
     done.add(o.id);const m=nav.g.at(e.e,e.s,1,0),nx=Math.cos(m.h),nz=-Math.sin(m.h),side=Math.sign((o.x-m.x)*nx+(o.z-m.z)*nz)||1;let best=null,bs=1e9;W.taken.add(o.id);
     for(const more of pole?[.45,.7,1]:[.15,.4,.8,1.3])for(const al of pole?[0,1,-1,2,-2,3,-3]:[0,2,-2,4,-4,6,-6,9,-9,12,-12])for(const sd of[side,-side]){const S=e.s+al;if(S<1.5||S>e.e.len-1.5)continue;const c=nav.g.at(e.e,S,1,0),X=Math.cos(c.h),Z=-Math.sin(c.h),turn=c.h-m.h,q={r:o.r+turn};q.c=Math.cos(q.r);q.n=Math.sin(q.r);const A=ext({h:c.h},q),D=half+A+more;q.x=c.x+X*sd*D;q.z=c.z+Z*sd*D;const y=W.height(q.x,q.z);if(y===null||Math.abs(y-o.y)>.8||W.cliff(q.x,q.z,y))continue;
        // free of walls and of everything that stands there, not on another road
        const R=Math.min(hx,hz)+.12,n=Math.max(1,Math.ceil(hx/Math.max(.2,hz)));let bad=false;for(let i=0;i<n&&!bad;i++){const f=n>1?(hx-R+.1)*(1-2*i/(n-1)):0,t={x:q.x+q.c*f,z:q.z-q.n*f},g0=W.height(t.x,t.z);if(g0===null||Math.abs(g0-y)>.45||W.inside(t.x,y+1,t.z)||W.collide(t,R,y+.5))bad=true;
          for(const u of nav.all){if(u===e.e||bad||q.x<u.x0-9||q.x>u.x1+9||q.z<u.z0-9||q.z>u.z1+9)continue;for(let k=1;k<u.pts.length;k++){const[ax,az]=u.pts[k-1],[bx,bz]=u.pts[k],l=(bx-ax)**2+(bz-az)**2||1,v=Math.max(0,Math.min(1,((t.x-ax)*(bx-ax)+(t.z-az)*(bz-az))/l));if(Math.hypot(t.x-ax-(bx-ax)*v,t.z-az-(bz-az)*v)<wide(u)+R-.1){bad=true;break}}}}
        if(bad)continue;const cost=Math.hypot(q.x-o.x,q.z-o.z)+(sd!==side?3:0);if(cost<bs){bs=cost;best={x:q.x,z:q.z,turn,y}}}
     W.taken.delete(o.id);const from=[+o.x.toFixed(2),+o.z.toFixed(2)];if(best){o.x=best.x;o.z=best.z;o.r+=best.turn;o.c=Math.cos(o.r);o.n=Math.sin(o.r)}
     out.push({name:s.name,from,road:e.e.w,lane:+(half-(e.d-a)).toFixed(2),to:best&&[+best.x.toFixed(2),+best.z.toFixed(2),+best.turn.toFixed(3)]})}}
  }return out},spots);
 for(const q of r)console.log(`${q.name} ${q.from}  ${q.lane} m into a road of ${q.road} m  ->  ${q.to?q.to.slice(0,2):q.name==='pole'?'NO PLACE':'taken away'}`);
 for(const q of r)if((q.to||q.name!=='pole')&&!old.some(o=>Math.hypot(o[0]-q.from[0],o[1]-q.from[1])<.2))old.push([...q.from,...q.to||[]]);old.sort((a,b)=>a[0]-b[0]);fs.writeFileSync(F,'[\n'+old.map(o=>JSON.stringify(o)).join(',\n')+'\n]\n');console.log(r.length,'things in the lane,',r.filter(q=>q.to).length,'get a place; list has',old.length)}finally{await b.close()}
