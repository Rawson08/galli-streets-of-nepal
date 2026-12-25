// Where can a bicycle, a car and a bus not get through? Walks along every road in the square, side to side, and writes the tight spots
// to public/data/jobs.json so that jobs never send anybody there.
// Also finds the best line along each road, both ways, round parked vehicles and stalls: the arrows on the road follow it. Run again after the map or the parked vehicles change.  usage: PORT=8420 node tools/jobs_pinch.mjs
import {chromium} from 'playwright-core';import {addNear} from './near.mjs';import fs from 'fs';
const part=process.argv[2]==='join'?-1:+(process.argv[2]||0),parts=+(process.argv[3]||1);let r;
if(part>=0){const b=await chromium.launch({channel:'chrome',headless:true}),p=await b.newPage({viewport:{width:320,height:200}});p.setDefaultTimeout(0);p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT||8420}/?q=low&film=0`);await p.waitForFunction(()=>window.__people,null,{timeout:60000});
await addNear(p);r=await p.evaluate(async([part,parts])=>{const g=__galli,W=g.world,mid=e=>e.pts[e.pts.length>>1],sq=e=>Math.floor(mid(e)[0]/256)*100+(Math.floor(mid(e)[1]/256)*(Math.floor(mid(e)[0]/256)&1?-1:1)),E=[...g.G.graph.edges].sort((a,b)=>sq(a)-sq(b)||a.id-b.id).filter((e,i,l)=>i>=l.length*part/parts&&i<l.length*(part+1)/parts),come=e=>{let x=0,z=0,r=0;for(const p of e.pts){x+=p[0]/e.pts.length;z+=p[1]/e.pts.length}for(const p of e.pts)r=Math.max(r,Math.hypot(p[0]-x,p[1]-z));return near(x,z,Math.min(225,r+12),24)};g.stop();
  const {lane}=window.__nav,out={tiles:W.tiles.size,m:0,pinch:[],line:{}},R=[.36,.95,1.32],q={},St=.3;
  for(const e of E){if(!e.main||e.pts.some(p=>!W.within(p[0],p[1],12)))continue;await come(e);out.m+=e.len;
    R.forEach((r,c)=>{const half=Math.max(e.w/2+1.2-r,.3),n=Math.round(half/St)*2+1;let open=new Uint8Array(n).fill(1);
      for(let s=.5;s<e.len;s+=.5){const now=new Uint8Array(n);let any=false;for(let i=0;i<n;i++){g.G.graph.at(e,s,1,(i-(n-1)/2)*St,q);const y=W.height(q.x,q.z);if(y===null)continue;const t={x:q.x,z:q.z};now[i]=W.collide(t,r,y+.5)?0:1}
        // spread sideways through what is open here, from what was open one step back
        const nx=new Uint8Array(n);for(let i=0;i<n;i++)if(now[i]&&(open[i]||open[i-1]||open[i+1]))nx[i]=1;for(let i=1;i<n;i++)if(now[i]&&nx[i-1])nx[i]=1;for(let i=n-2;i>=0;i--)if(now[i]&&nx[i+1])nx[i]=1;any=nx.some(v=>v);
        if(any)open=nx;else{const m=g.G.graph.at(e,s);const near=out.pinch.find(p=>p[2]<=c&&Math.hypot(p[0]-m.x,p[1]-m.z)<4);if(!near)out.pinch.push([Math.round(m.x*10)/10,Math.round(m.z*10)/10,c]);open=now.some(v=>v)?now:new Uint8Array(n).fill(1)}}})}
  // the line: cheapest walk through a grid (steps of 3 m along, .3 m across)
  const free=(x,z,r,y)=>{const t={x,z};return!W.collide(t,r,y)};for(const e of E){if(!e.main||e.len<4||e.pts.some(p=>!W.within(p[0],p[1],12)))continue;await come(e);const S=Math.max(2,Math.round(e.len/3)+1),ds=e.len/(S-1),half=Math.max(1.2,(e.c==='trunk'&&e.w>16?8.5:e.w)/2+.3),n=Math.round(half/.3)*2+1,soft=new Float32Array(S*n);
    for(let i=0;i<S;i++)for(let j=0;j<n;j++){g.G.graph.at(e,i*ds,1,(j-(n-1)/2)*.3,q);const y=W.height(q.x,q.z);soft[i*n+j]=y===null?40:!free(q.x,q.z,.5,y+.5)?40:!free(q.x,q.z,1.15,y+.5)?5:0;if(i<S-1&&soft[i*n+j]<40){g.G.graph.at(e,(i+.5)*ds,1,(j-(n-1)/2)*.3,q);if(!free(q.x,q.z,.5,(W.height(q.x,q.z)??y)+.5))soft[i*n+j]+=40}}
    for(const d of[1,-1]){const want=d*lane(e),C=new Float32Array(S*n).fill(1e9),B=new Int16Array(S*n),c0=(i,j)=>soft[i*n+j]+.5*Math.abs((j-(n-1)/2)*.3-want);for(let j=0;j<n;j++)C[j]=c0(0,j);for(let i=1;i<S;i++)for(let j=0;j<n;j++){let b=1e9,k=j;for(let o=-5;o<=5;o++){const m=j+o;if(m<0||m>=n)continue;const v=C[(i-1)*n+m]+Math.abs(o)*.3*1.1+(Math.abs(o)>3?1:0);if(v<b){b=v;k=m}}C[i*n+j]=b+c0(i,j);B[i*n+j]=k}
      let j=0;for(let k=1;k<n;k++)if(C[(S-1)*n+k]<C[(S-1)*n+j])j=k;const U=[];for(let i=S-1;i>=0;i--){U.unshift(Math.round((j-(n-1)/2)*3));j=B[i*n+j]}if(U.some(u=>Math.abs(u/10-want)>.35))out.line[window.__nav.key(e)+(d>0?'+':'-')]=U}}
  return out},[part,parts]);
await b.close();fs.mkdirSync('build/pinch',{recursive:true});fs.writeFileSync(`build/pinch/${part}.json`,JSON.stringify(r));console.log('part',part,'done');if(parts>1)process.exit()}
else{r={tiles:0,m:0,pinch:[],line:{}};for(let i=0;i<parts;i++){const q=JSON.parse(fs.readFileSync(`build/pinch/${i}.json`));r.m+=q.m;r.pinch.push(...q.pinch);Object.assign(r.line,q.line)}}
const n=[0,1,2].map(c=>r.pinch.filter(p=>p[2]===c).length);console.log('tiles',r.tiles,'metres of road',r.m|0,'blocked for a bicycle',n[0],'a car',n[1],'a bus',n[2]);
const f='public/data/jobs.json',o=fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{};o.pinch=r.pinch;o.line=r.line;console.log('roads with their own line',Object.keys(r.line).length);fs.writeFileSync(f,JSON.stringify(o));
